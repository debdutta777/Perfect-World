#include "PerfectWorldCityAcceptance.h"

#include "Camera/CameraActor.h"
#include "Camera/CameraComponent.h"
#include "CityFrame.h"
#include "Commands.h"
#include "DynamicRHI.h"
#include "Engine/World.h"
#include "GameFramework/CharacterMovementComponent.h"
#include "GameFramework/PlayerController.h"
#include "GenericPlatform/GenericPlatformInputDeviceMapper.h"
#include "HAL/PlatformMemory.h"
#include "Misc/App.h"
#include "Misc/FileHelper.h"
#include "PerfectWorldCityRoute.h"
#include "PerfectWorldCitySubsystem.h"
#include "PerfectWorldLaneBlocks.h"
#include "PerfectWorldLaneLifeSubsystem.h"
#include "PerfectWorldPlayerCharacter.h"
#include "RHIStats.h"
#include "RenderTimer.h"
#include "Tasks/Task.h"
#if WITH_EDITOR
#include "AssetCompilingManager.h"
#endif

namespace
{
using PWAcceptance::FStepDef;
using PWAcceptance::FStepOutcome;
using PWAcceptance::FStepRuntime;

constexpr double CaPointToleranceCm = 60.0;
constexpr double CaLegSeconds = 420.0;     // 1.05 km at 4 m/s is 265 s in all
constexpr double CaSettleSeconds = 1500.0;  // the first load, also on a cold disk beside other work
constexpr double CaSampleSeconds = 5.0;
const TCHAR* const CaGhat = TEXT("Batala Ghat");
/** The tour of city_four_tiles: the tiles of the first measurement, whatever else is installed. */
constexpr PWCity::FTileKey CaTour[] = {{29, 15}, {30, 15}, {29, 16}, {30, 16}};

/** An uncooked game first builds textures, meshes and shaders in the background and shows black or empty surfaces until then. */
bool CaArtBuilt()
{
#if WITH_EDITOR
    return FAssetCompilingManager::Get().GetNumRemainingAssets() == 0;
#else
    return true;
#endif
}

// ------------------------------------------------------------------ measuring

struct FCaFrames
{
    TArray<float> Frame;
    double Game = 0.0;
    double Render = 0.0;
    double Gpu = 0.0;
    int32 WorstDraws = 0;
    int64 WorstPrimitives = 0;
    float Longest = 0.0f;
    int32 LongestNumber = 0;
    FString LongestText;

    void Add()
    {
        Frame.Add(static_cast<float>((FApp::GetCurrentTime() - FApp::GetLastTime()) * 1000.0));
        const bool bLonger = Frame.Last() > Longest;
        Longest = FMath::Max(Longest, Frame.Last());
        if (bLonger || Frame.Num() == LongestNumber + 1)
        {
            // Which thread was it? The counters of some threads arrive one frame late, so the larger of two frames counts.
            LongestNumber = bLonger ? Frame.Num() : LongestNumber;
            LongestText = bLonger ? FString() : LongestText + TEXT(" / ");
            LongestText += FString::Printf(TEXT("frame %d, game %.0f, render %.0f, GPU %.0f"), Frame.Num(), FPlatformTime::ToMilliseconds(GGameThreadTime),
                                          FPlatformTime::ToMilliseconds(GRenderThreadTime), FPlatformTime::ToMilliseconds(RHIGetGPUFrameCycles()));
        }
        Game += FPlatformTime::ToMilliseconds(GGameThreadTime);
        Render += FPlatformTime::ToMilliseconds(GRenderThreadTime);
        Gpu += FPlatformTime::ToMilliseconds(RHIGetGPUFrameCycles());
        WorstDraws = FMath::Max(WorstDraws, GNumDrawCallsRHI[0]);
        WorstPrimitives = FMath::Max<int64>(WorstPrimitives, GNumPrimitivesDrawnRHI[0]);
    }

    float At(const double Part) const
    {
        TArray<float> Sorted = Frame;
        Sorted.Sort();
        return Sorted.IsEmpty() ? 0.0f : Sorted[FMath::Clamp(FMath::FloorToInt32(Part * (Sorted.Num() - 1)), 0, Sorted.Num() - 1)];
    }

    FString Text() const
    {
        const double Count = FMath::Max(1, Frame.Num());
        return FString::Printf(TEXT("%d frames: median %.1f, 95%% %.1f, worst %.1f ms (%s); game %.1f, render %.1f, GPU %.1f ms on average; at most %d draw calls, %lld triangles"),
                               Frame.Num(), At(0.5), At(0.95), At(1.0), *LongestText, Game / Count, Render / Count, Gpu / Count, WorstDraws, WorstPrimitives);
    }
};

struct FCaMemory
{
    double UsedMb = 0.0;
    double TexturesMb = 0.0;

    static FCaMemory Now()
    {
        FCaMemory Out;
        Out.UsedMb = static_cast<double>(FPlatformMemory::GetStats().UsedPhysical) / 1048576.0;
        FTextureMemoryStats Textures;
        RHIGetTextureMemoryStats(Textures);
        Out.TexturesMb = static_cast<double>(Textures.StreamingMemorySize + Textures.NonStreamingMemorySize) / 1048576.0;
        return Out;
    }
};

FString CaStreamText(const PWCity::FStreamStats& Stats)
{
    return FString::Printf(TEXT("city: %d tiles, %d mesh parts, %lld triangles, %.1f MB of buffers, %d collision parts; %d jobs, worst %.0f ms on the worker; worst publish %.2f ms, "
                                "%d of %d publishing frames over the budget, %d forced waits"),
                           Stats.LiveTiles, Stats.LiveMeshes, Stats.Triangles, static_cast<double>(Stats.MeshBytes) / 1048576.0, Stats.LiveCells, Stats.Jobs, Stats.WorstJobMs,
                           Stats.WorstPublishMs, Stats.OverBudgetFrames, Stats.PublishFrames, Stats.ForcedWaits);
}

// ------------------------------------------------------------------ steps both scenarios use

/** What the steps of one run hand to each other. */
struct FCaRun
{
    PWCity::FWalkRoute Route;
    int32 Next = 0;
    int32 Bridge = INDEX_NONE;
    FCaFrames Walk;
    UE::Tasks::TTask<PWCity::FWalkRoute> Planning;
    bool bPlanning = false;
    TWeakObjectPtr<ACameraActor> Camera;
    TArray<FString> Rows;
};
using FCaRunRef = TSharedRef<FCaRun>;

FStepDef CaStep(const FString& Name, const double Seconds, TFunction<FStepOutcome(UPWAcceptanceSubsystem&, FStepRuntime&, UPWCitySubsystem&)> Run)
{
    FStepDef Def;
    Def.Name = Name;
    Def.TimeoutSeconds = Seconds;
    Def.Run = [Run](UPWAcceptanceSubsystem& Sub, FStepRuntime& Rt) -> FStepOutcome
    {
        UPWCitySubsystem* const City = UPWCitySubsystem::Get(Sub.GetPlayWorld());
        if (City == nullptr || City->GetStreamer() == nullptr)
        {
            return FStepOutcome::Fail(TEXT("the city is not running: start with -PWCity and stage KolkataGeo/tiles"));
        }
        return Run(Sub, Rt, *City);
    };
    return Def;
}

FStepDef CaCityReady()
{
    return CaStep(TEXT("city_ready"), CaSettleSeconds, [](UPWAcceptanceSubsystem&, FStepRuntime& Rt, UPWCitySubsystem& City)
    {
        const PWCity::FCityStreamer& Streamer = *City.GetStreamer();
        Rt.Note = CaStreamText(Streamer.GetStats());
        if (Rt.Elapsed < 0.5 || !CaArtBuilt() || !Streamer.IsSettled(City.GetViewer(), City.GetFeet()))
        {
            return FStepOutcome::Wait();
        }
        if (!City.IsCreditShown())
        {
            return FStepOutcome::Fail(TEXT("the map credit is not on the screen"));
        }
        if (Streamer.GetStats().FailedTiles > 0)
        {
            return FStepOutcome::Fail(FString::Printf(TEXT("%d map tiles were refused; see the log"), Streamer.GetStats().FailedTiles));
        }
        return FStepOutcome::Pass(FString::Printf(TEXT("settled after %.1f s; %s; credit on screen"), Rt.Elapsed, *Rt.Note));
    });
}

void CaHoldRun(const UPWAcceptanceSubsystem& Sub, const bool bHold)
{
    if (APlayerController* const Controller = Sub.GetController())
    {
        // The Run key's default, through the same path as a real key press.
        const FInputDeviceId Device = IPlatformInputDeviceMapper::Get().GetDefaultInputDevice();
        Controller->InputKey(FInputKeyEventArgs(nullptr, Device, EKeys::LeftShift, bHold ? IE_Pressed : IE_Released, FPlatformTime::Cycles64()));
    }
}

// ------------------------------------------------------------------ the walk

/** Reads and builds the tiles once more for itself: the streamer has thrown the solids away after cooking them. */
PWCity::FWalkRoute CaPlan(const FString& Folder, const FString& GateFile, const TArray<PWCity::FTileKey>& Keys, const FVector2D& From, const FVector2D& To)
{
    std::vector<PerfectWorld::CityTileGatePlot> Gates;
    TArray<uint8> Bytes;
    if (FFileHelper::LoadFileToArray(Bytes, *GateFile, FILEREAD_Silent))
    {
        Gates = PerfectWorld::ReadCityTileGatePlots(std::string_view(reinterpret_cast<const char*>(Bytes.GetData()), static_cast<std::size_t>(Bytes.Num()))).Plots;
    }
    TMap<PWCity::FTileKey, PerfectWorld::CityPackTile> Packs;
    for (const PWCity::FTileKey& Key : Keys)
    {
        const FString File = Folder / UTF8_TO_TCHAR(PerfectWorld::CityPackTileFileName(Key.Column, Key.Row).c_str());
        if (FFileHelper::LoadFileToArray(Bytes, *File, FILEREAD_Silent))
        {
            PerfectWorld::CityPackReadResult Read = PerfectWorld::ReadCityPackTile(Bytes.GetData(), static_cast<std::size_t>(Bytes.Num()));
            if (Read.Tile)
            {
                Packs.Add(Key, MoveTemp(*Read.Tile));
            }
        }
    }
    std::vector<PerfectWorld::CityTile> Built;
    for (const PWCity::FTileKey& Key : Keys)
    {
        PerfectWorld::CityTileInput Input;
        for (int32 I = 0; I < 9; ++I)
        {
            Input.Around[static_cast<std::size_t>(I)] = Packs.Find(PWCity::FTileKey{Key.Column + I % 3 - 1, Key.Row + I / 3 - 1});
        }
        Input.Gates = &Gates;
        PerfectWorld::CityTileResult Result = PerfectWorld::BuildCityTile(Input);
        if (Result.Ok)
        {
            Built.push_back(MoveTemp(Result.Tile));
        }
    }
    std::vector<const PerfectWorld::CityTile*> Tiles;
    for (const PerfectWorld::CityTile& Tile : Built)
    {
        Tiles.push_back(&Tile);
    }
    return PWCity::FindWalk(Tiles, From.X, From.Y, To.X, To.Y);
}

FStepDef CaPlanRoute(const FCaRunRef& Run)
{
    return CaStep(TEXT("plan_route"), 120.0, [Run](UPWAcceptanceSubsystem&, FStepRuntime&, UPWCitySubsystem& City)
    {
        const PWCity::FCityStreamer& Streamer = *City.GetStreamer();
        if (!Run->bPlanning)
        {
            const PWCity::FMarker* const Ghat = Streamer.GetMarkers().FindByPredicate([](const PWCity::FMarker& Marker) { return Marker.Name == CaGhat; });
            if (Ghat == nullptr)
            {
                return FStepOutcome::Fail(TEXT("the map tiles have no Batala Ghat"));
            }
            const FVector Exit = PWCity::ExitPoint();
            const PWCity::FStreamerSettings Settings = PWCity::PlaySettings();
            // The played set may hold hundreds of tiles; the walk needs those between its two ends.
            const FBox2D Between(FVector2D(FMath::Min(Exit.X, Ghat->At.X), FMath::Min(Exit.Y, Ghat->At.Y)), FVector2D(FMath::Max(Exit.X, Ghat->At.X), FMath::Max(Exit.Y, Ghat->At.Y)));
            TArray<PWCity::FTileKey> Keys = Streamer.GetAvailable();
            Keys.RemoveAll([&Between](const PWCity::FTileKey& Key) { return !PWCity::TileBounds(Key).Intersect(Between); });
            if (Keys.Num() > 16)
            {
                return FStepOutcome::Fail(TEXT("more than 16 map tiles between the exit and the river"));
            }
            Run->bPlanning = true;
            Run->Planning = UE::Tasks::Launch(TEXT("PWCityPlanWalk"), [Settings, Keys = MoveTemp(Keys), From = FVector2D(Exit.X, Exit.Y + 100.0), To = FVector2D(Ghat->At.X, Ghat->At.Y)]()
            {
                return CaPlan(Settings.TileFolder, Settings.GateFile, Keys, From, To);
            });
            return FStepOutcome::Wait();
        }
        if (!Run->Planning.IsCompleted())
        {
            return FStepOutcome::Wait();
        }
        Run->Route = Run->Planning.GetResult();
        Run->Planning = {};
        Run->Bridge = Run->Route.MiddleOfFirstDeck(1000.0);
        const PWCity::FWalkRoute& Route = Run->Route;
        const FString Text = FString::Printf(TEXT("%.0f m in %d straight pieces, %.0f m on bridges, ends %.1f m from Batala Ghat"), Route.LengthCm / 100.0,
                                             static_cast<int32>(Route.Points.size()) - 1, Route.DeckCm / 100.0, Route.MissCm / 100.0);
        if (!Route.bFound || Route.MissCm > 300.0 || Run->Bridge == INDEX_NONE)
        {
            return FStepOutcome::Fail(TEXT("no way on foot over a bridge to the river: ") + Text);
        }
        return FStepOutcome::Pass(Text);
    });
}

FStepDef CaDeclaredStart()
{
    return CaStep(TEXT("declared_start_main_road"), 30.0, [](UPWAcceptanceSubsystem& Sub, FStepRuntime& Rt, UPWCitySubsystem&)
    {
        APerfectWorldPlayerCharacter* const Pawn = Sub.GetPawn();
        if (Pawn == nullptr)
        {
            return FStepOutcome::Fail(TEXT("no pawn"));
        }
        if (Rt.Phase == 0)
        {
            // On Main Road, 6 m inside the parcel: the only teleport. The opening itself is walked.
            const FVector Start = PWCity::ExitPoint() + FVector(0.0, -600.0, PWLane::GroundZ + PWPlayer::CapsuleHalfHeight + 5.0);
            if (!Pawn->TeleportTo(Start, FRotator(0.0, 90.0, 0.0)))
            {
                return FStepOutcome::Fail(TEXT("the declared start on Main Road was blocked"));
            }
            Pawn->GetCharacterMovement()->Velocity = FVector::ZeroVector;
            if (APlayerController* const Controller = Sub.GetController())
            {
                Controller->SetControlRotation(FRotator(0.0, 90.0, 0.0));
            }
            Rt.NextPhase();
        }
        if (Rt.InPhase() < 0.8 || !Pawn->GetCharacterMovement()->IsMovingOnGround())
        {
            return FStepOutcome::Wait();
        }
        return FStepOutcome::Pass(TEXT("standing on Main Road 6 m before the parcel's edge, looking south; the rest is walked"));
    });
}

FStepDef CaWalkTo(const FCaRunRef& Run, const FString& Name, const bool bOnlyToBridge)
{
    return CaStep(Name, CaLegSeconds, [Run, bOnlyToBridge](UPWAcceptanceSubsystem& Sub, FStepRuntime& Rt, UPWCitySubsystem& City)
    {
        const int32 Last = bOnlyToBridge ? Run->Bridge : static_cast<int32>(Run->Route.Points.size()) - 1;
        if (Rt.Phase == 0)
        {
            CaHoldRun(Sub, true);
            Rt.NextPhase();
        }
        Run->Walk.Add();
        if (City.GetFallThroughs() > 0)
        {
            CaHoldRun(Sub, false);
            return FStepOutcome::Fail(TEXT("the ground did not hold the player; see the log"));
        }
        while (Run->Next <= Last)
        {
            const PWCity::FWalkPoint& Point = Run->Route.Points[static_cast<std::size_t>(Run->Next)];
            const FStepOutcome Leg = Sub.TickWalk(FVector(Point.X, Point.Y, Point.Z), CaPointToleranceCm, Rt);
            if (Leg.State == PWAcceptance::EStepState::Running)
            {
                return Leg;
            }
            if (Leg.State == PWAcceptance::EStepState::Failed)
            {
                CaHoldRun(Sub, false);
                return FStepOutcome::Fail(FString::Printf(TEXT("piece %d of the way: %s"), Run->Next, *Leg.Detail));
            }
            ++Run->Next;
        }
        CaHoldRun(Sub, false);
        const FVector Here = City.GetFeet();
        return FStepOutcome::Pass(FString::Printf(TEXT("walked to (%.0f, %.0f, %.0f) in %.0f s; brought back %d times; %s"), Here.X, Here.Y, Here.Z, Rt.Elapsed, City.GetRescues(),
                                                  *Run->Walk.Text()));
    });
}

/** Turns to a compass bearing (90 is east) and takes the picture once the tiles round it are complete. */
void CaPicture(TArray<FStepDef>& Out, const FString& Name, const double Bearing)
{
    Out.Add(CaStep(Name + TEXT("_look"), CaSettleSeconds, [Bearing](UPWAcceptanceSubsystem& Sub, FStepRuntime& Rt, UPWCitySubsystem& City)
    {
        if (APlayerController* const Controller = Sub.GetController())
        {
            Controller->SetControlRotation(FRotator(-4.0, PerfectWorld::CityFrame::YawOfBearing(Bearing), 0.0));
        }
        if (Rt.Elapsed < 1.0 || !City.GetStreamer()->IsSettled(City.GetViewer(), City.GetFeet()))
        {
            return FStepOutcome::Wait();
        }
        return FStepOutcome::Pass(FString::Printf(TEXT("looking to %.0f degrees; %s"), Bearing, *CaStreamText(City.GetStreamer()->GetStats())));
    }));
    Out.Add(PWAcceptance::MakeShotStep(Name));
}

// ------------------------------------------------------------------ fixed cameras

bool CaPlaceCamera(UPWAcceptanceSubsystem& Sub, FCaRun& Run, const FVector& At, const FRotator& Look, const float Fov)
{
    APlayerController* const Controller = Sub.GetController();
    if (!Run.Camera.IsValid() && Controller != nullptr)
    {
        FActorSpawnParameters Spawn;
        Spawn.ObjectFlags |= RF_Transient;
        Run.Camera = Sub.GetPlayWorld()->SpawnActor<ACameraActor>(At, Look, Spawn);
    }
    if (!Run.Camera.IsValid() || Controller == nullptr)
    {
        return false;
    }
    UCameraComponent* const Lens = Run.Camera->GetCameraComponent();
    Lens->SetConstraintAspectRatio(false);
    Lens->SetFieldOfView(Fov);
    Run.Camera->SetActorLocationAndRotation(At, Look);
    if (Controller->GetViewTarget() != Run.Camera.Get())
    {
        Controller->SetViewTarget(Run.Camera.Get());
    }
    return true;
}

void CaDropCamera(UPWAcceptanceSubsystem& Sub, FCaRun& Run)
{
    if (APlayerController* const Controller = Sub.GetController())
    {
        Controller->SetViewTarget(Sub.GetPawn());
    }
    if (Run.Camera.IsValid())
    {
        Run.Camera->Destroy();
    }
}

/** Game centimetres, from the mapped streets. Turn is added to the direction From-To, so a street can show its houses at an angle. */
struct FCaView
{
    const TCHAR* Name;
    FVector2D From;
    FVector2D To;
    double Eye;       // above the ground or the water there; with bDeck above the bridge's deck
    double Turn;
    double Pitch;
    bool bDeck = false;
};

constexpr double CaDeckZ = -516.0; // the first bridge of the walk, where the player stood on it
const FCaView CaCanalWest{TEXT("canal_west"), {-21443, 29525}, {-30840, 26105}, 330.0, 0.0, -5.0, true};
const FCaView CaCanalEast{TEXT("canal_east"), {-21443, 29525}, {-12046, 32945}, 330.0, 0.0, -5.0, true};
const FCaView CaRiver{TEXT("ghat_river"), {-58264, 74348}, {-67661, 70928}, 260.0, 0.0, -3.0};
const FCaView CaRiverSouth{TEXT("ghat_downstream"), {-59400, 73900}, {-64500, 83900}, 320.0, 0.0, -4.0};
const FCaView CaFromWater{TEXT("town_from_river"), {-65000, 71900}, {-58264, 74348}, 300.0, 0.0, 1.0};
const FCaView CaLane{TEXT("narrow_lane"), {-109146, 236567}, {-107958, 233291}, 165.0, 4.0, 6.0};
const FCaView CaGhatLane{TEXT("ghat_lane"), {-59042, 85891}, {-55279, 88133}, 165.0, -4.0, 5.0};
const FCaView CaOldStreet{TEXT("old_street"), {-114078, 265769}, {-113704, 262990}, 165.0, 8.0, 6.0};
const FCaView CaOldHouses{TEXT("old_houses"), {-153572, 235083}, {-150631, 235853}, 165.0, 24.0, 12.0};
const FCaView CaSarani{TEXT("rabindra_sarani"), {-49194, 83877}, {-48323, 81448}, 165.0, -14.0, 5.0};

/** Goes there, waits until everything round the camera is loaded and the picture is calm, measures three seconds, and takes the picture. */
void CaView(TArray<FStepDef>& Out, const FCaRunRef& Run, const FCaView& View, const TCHAR* Ending = TEXT(""))
{
    const FString Name = FString(View.Name) + Ending;
    const TSharedRef<FCaFrames> Still = MakeShared<FCaFrames>();
    Out.Add(CaStep(Name + TEXT("_view"), CaSettleSeconds, [Run, View, Name, Still](UPWAcceptanceSubsystem& Sub, FStepRuntime& Rt, UPWCitySubsystem& City)
    {
        PWCity::FCityStreamer& Streamer = *City.GetStreamer();
        const bool bReady = Rt.InPhase() > 0.5 && CaArtBuilt() && Streamer.IsSettled(City.GetViewer(), City.GetFeet());
        Rt.Note = CaStreamText(Streamer.GetStats());
        if (Rt.Phase < 2)
        {
            double Ground = CaDeckZ;
            if (!View.bDeck)
            {
                PWCity::FSheetHit Land = Streamer.GroundAt(View.From.X, View.From.Y);
                const PWCity::FSheetHit Water = Streamer.WaterAt(View.From.X, View.From.Y);
                for (int32 Ring = 1; Ring <= 40 && !Land.bHit && !Water.bHit; ++Ring) // steps and works have no ground sheet: the nearest one round them
                {
                    const double Angle = Ring * 2.4;
                    Land = Streamer.GroundAt(View.From.X + FMath::Cos(Angle) * Ring * 30.0, View.From.Y + FMath::Sin(Angle) * Ring * 30.0);
                }
                if (Rt.Phase == 1 && !Land.bHit && !Water.bHit)
                {
                    return bReady && Rt.InPhase() > 3.0 ? FStepOutcome::Fail(TEXT("no ground under the camera")) : FStepOutcome::Wait();
                }
                Ground = FMath::Max(Land.bHit ? Land.Z : -640.0, Water.bHit ? Water.Z : -100000.0);
            }
            const FVector2D Way = View.To - View.From;
            const FRotator Look(View.Pitch, FMath::RadiansToDegrees(FMath::Atan2(Way.Y, Way.X)) + View.Turn, 0.0);
            if (!CaPlaceCamera(Sub, *Run, FVector(View.From, Ground + View.Eye), Look, 80.0f))
            {
                return FStepOutcome::Fail(TEXT("no camera could be made"));
            }
            if (Rt.Phase == 0 || bReady)
            {
                Rt.NextPhase();
            }
            return FStepOutcome::Wait();
        }
        if (Rt.Phase == 2)
        {
            if (bReady && Rt.InPhase() > 4.0)
            {
                Rt.NextPhase();
            }
            return FStepOutcome::Wait();
        }
        Still->Add();
        if (Rt.InPhase() < 3.0)
        {
            return FStepOutcome::Wait();
        }
        const double Count = FMath::Max(1, Still->Frame.Num());
        const FCaMemory Memory = FCaMemory::Now();
        Run->Rows.Add(FString::Printf(TEXT("%s,%.2f,%.2f,%.2f,%.2f,%.2f,%.2f,%d,%lld,%.0f,%.0f"), *Name, Still->At(0.5), Still->At(0.95), Still->At(1.0), Still->Game / Count,
                                      Still->Render / Count, Still->Gpu / Count, Still->WorstDraws, Still->WorstPrimitives, Memory.UsedMb, Memory.TexturesMb));
        return FStepOutcome::Pass(FString::Printf(TEXT("%s; memory %.0f MB, textures %.0f MB; %s"), *Still->Text(), Memory.UsedMb, Memory.TexturesMb, *Rt.Note));
    }));
    Out.Add(PWAcceptance::MakeShotStep(Name));
}

/** The life's own clock goes on to this time of the same day, through the same command as waiting in the game. */
FStepDef CaClockTo(const FString& Name, const int32 Hour, const int32 Minute)
{
    return CaStep(Name, 60.0, [Hour, Minute](UPWAcceptanceSubsystem& Sub, FStepRuntime& Rt, UPWCitySubsystem&)
    {
        UPWLaneLifeSubsystem* const Life = UPWLaneLifeSubsystem::Get(Sub.GetPlayWorld());
        if (Life == nullptr)
        {
            return FStepOutcome::Fail(TEXT("no life runs"));
        }
        const PerfectWorld::CalendarTime Date = PerfectWorld::GameClock::ToCalendar(Life->GetNow());
        const int64 Left = (Hour - Date.Hour) * 60 + Minute - Date.Minute;
        for (int32 Round = 0; Rt.Phase == 0 && Round < 64; ++Round)
        {
            const bool bDue = !PerfectWorld::IsWorldQuiescent(Life->GetWorldState());
            if (!bDue && Left <= 0)
            {
                Rt.NextPhase();
                break;
            }
            PerfectWorld::Command Command;
            Command.Source = bDue ? PerfectWorld::CommandSource::System : PerfectWorld::CommandSource::Player;
            Command.Payload = bDue ? PerfectWorld::CommandPayload(PerfectWorld::SettleDueEvents{}) : PerfectWorld::CommandPayload(PerfectWorld::AdvanceTime{Left});
            const auto Done = Life->SubmitSchoolCommand(Command);
            if (!Done.Accepted)
            {
                return FStepOutcome::Fail(TEXT("the clock was refused: ") + PWLaneLife::ToFString(Done.Why.Code));
            }
            if (!bDue)
            {
                return FStepOutcome::Wait(); // read the clock again
            }
        }
        return Rt.Phase == 0 || Rt.InPhase() < 2.0 ? FStepOutcome::Wait() : FStepOutcome::Pass(FString::Printf(TEXT("the clock shows %02d:%02d"), Date.Hour, Date.Minute));
    });
}

/** Writes the measurements of the fixed cameras and gives the picture back to the player. */
FStepDef CaViewReport(const FCaRunRef& Run)
{
    return CaStep(TEXT("view_report"), 10.0, [Run](UPWAcceptanceSubsystem& Sub, FStepRuntime&, UPWCitySubsystem&)
    {
        CaDropCamera(Sub, *Run);
        const FString Csv = TEXT("view,frame_median_ms,frame_p95_ms,frame_worst_ms,game_ms,render_ms,gpu_ms,draw_calls_max,triangles_drawn_max,process_mb,textures_mb\n")
                            + FString::Join(Run->Rows, TEXT("\n")) + TEXT("\n");
        const FString File = Sub.GetArgs().OutDir / TEXT("city_views.csv");
        return FFileHelper::SaveStringToFile(Csv, *File, FFileHelper::EEncodingOptions::ForceUTF8WithoutBOM) ? FStepOutcome::Pass(TEXT("measurements in ") + File)
                                                                                                         : FStepOutcome::Fail(TEXT("cannot write ") + File);
    });
}

// ------------------------------------------------------------------ the camera tour

/** Where the street-level picture of a tile is taken: the middle of the ground street nearest its centre. */
bool CaStreetView(const PWCity::FCityStreamer& Streamer, const PWCity::FTileKey& Wanted, FVector& OutAt, FRotator& OutLook)
{
    double Best = TNumericLimits<double>::Max();
    const FVector Origin = PWCity::TileOrigin(Wanted);
    Streamer.ForEachStreetTile([&](const PWCity::FTileKey& Key, const std::vector<PerfectWorld::CityTileStreet>& Streets)
    {
        if (!(Key == Wanted))
        {
            return;
        }
        for (const PerfectWorld::CityTileStreet& Street : Streets)
        {
            if (Street.OnDeck || Street.ClearCm < 300 || Street.Points.size() < 3)
            {
                continue;
            }
            const std::size_t I = Street.Points.size() / 2;
            const FVector A(Street.Points[I - 1].X, Street.Points[I - 1].Y, Street.Points[I - 1].Z);
            const FVector B(Street.Points[I].X, Street.Points[I].Y, Street.Points[I].Z);
            const double Distance = FVector2D::Distance(FVector2D(B.X, B.Y), FVector2D(PWCity::TileCm * 0.5, PWCity::TileCm * 0.5));
            if (Distance < Best)
            {
                Best = Distance;
                OutAt = Origin + B + FVector(0.0, 0.0, 160.0);
                OutLook = FRotator(4.0, (B - A).Rotation().Yaw, 0.0);
            }
        }
    });
    return Best < TNumericLimits<double>::Max();
}

FStepDef CaMeasure(const FCaRunRef& Run, const int32 Index, const bool bStreet, const FString& Name)
{
    const TSharedRef<FCaFrames> Moving = MakeShared<FCaFrames>();
    const TSharedRef<FCaFrames> Still = MakeShared<FCaFrames>();
    return CaStep(Name, CaSettleSeconds + CaSampleSeconds, [Run, Index, bStreet, Name, Moving, Still](UPWAcceptanceSubsystem& Sub, FStepRuntime& Rt, UPWCitySubsystem& City)
    {
        PWCity::FCityStreamer& Streamer = *City.GetStreamer();
        APlayerController* const Controller = Sub.GetController();
        const PWCity::FTileKey Key = CaTour[Index];
        if (!Streamer.GetAvailable().Contains(Key) || Controller == nullptr)
        {
            return FStepOutcome::Fail(FString::Printf(TEXT("there is no map tile %s, or no player"), *Key.ToString()));
        }
        if (Rt.Phase == 0)
        {
            const FVector Centre = PWCity::TileOrigin(Key) + FVector(PWCity::TileCm * 0.5, PWCity::TileCm * 0.5, 0.0);
            // 90 m up at the tile's southern edge, looking north-north-west over it: towards the river, with the sun behind.
            FVector At = Centre + FVector(PWCity::TileCm * 0.2, PWCity::TileCm * 0.55, 9000.0);
            FRotator Look = (Centre + FVector(0.0, 0.0, 500.0) - At).Rotation();
            if (bStreet && !CaStreetView(Streamer, Key, At, Look))
            {
                Look = FRotator(-12.0, -60.0, 0.0); // the river tile has no street: stay low over the shore
                At = Centre + FVector(0.0, 0.0, 1500.0);
            }
            if (!CaPlaceCamera(Sub, *Run, At, Look, 90.0f))
            {
                return FStepOutcome::Fail(TEXT("no camera could be made"));
            }
            Streamer.ResetTimings();
            Rt.NextPhase();
            return FStepOutcome::Wait();
        }
        if (Rt.Phase == 1)
        {
            Moving->Add();
            if (Rt.InPhase() < 2.0 || !Streamer.IsSettled(City.GetViewer(), City.GetFeet()))
            {
                Rt.Note = CaStreamText(Streamer.GetStats());
                return FStepOutcome::Wait();
            }
            Rt.NextPhase();
            return FStepOutcome::Wait();
        }
        Still->Add();
        if (Rt.InPhase() < CaSampleSeconds)
        {
            return FStepOutcome::Wait();
        }
        const FCaMemory Memory = FCaMemory::Now();
        const PWCity::FStreamStats& Stats = Streamer.GetStats();
        const double Count = FMath::Max(1, Still->Frame.Num());
        Run->Rows.Add(FString::Printf(TEXT("%s,%s,%.2f,%.2f,%.2f,%.2f,%.2f,%.2f,%d,%lld,%.2f,%.2f,%.0f,%.0f,%.0f,%.1f,%lld,%d,%d"), *Name, *Key.ToString(), Still->At(0.5), Still->At(0.95),
                                      Still->At(1.0), Still->Game / Count, Still->Render / Count, Still->Gpu / Count, Still->WorstDraws, Still->WorstPrimitives, Moving->At(1.0),
                                      Stats.WorstPublishMs, Stats.WorstJobMs, Memory.UsedMb, Memory.TexturesMb, static_cast<double>(Stats.MeshBytes) / 1048576.0, Stats.Triangles,
                                      Stats.LiveMeshes, Stats.LiveCells));
        return FStepOutcome::Pass(FString::Printf(TEXT("%s: %s; while loading: %s; memory %.0f MB, textures %.0f MB; %s"), *Key.ToString(), *Still->Text(), *Moving->Text(), Memory.UsedMb,
                                                  Memory.TexturesMb, *CaStreamText(Stats)));
    });
}
} // namespace

namespace PWAcceptance
{
void AppendCityWalkRiverSteps(TArray<FStepDef>& Out)
{
    const FCaRunRef Run = MakeShared<FCaRun>();
    Out.Add(MakeWorldReadyStep());
    Out.Add(MakeEnterWorldStep());
    Out.Add(CaCityReady());
    Out.Add(CaPlanRoute(Run));
    Out.Add(CaDeclaredStart());
    CaPicture(Out, TEXT("exit_main_road"), 180.0);
    Out.Add(CaWalkTo(Run, TEXT("walk_to_canal_bridge"), true));
    CaView(Out, Run, CaCanalWest);
    CaView(Out, Run, CaCanalEast);
    Out.Add(CaStep(TEXT("back_to_the_player"), 5.0, [Run](UPWAcceptanceSubsystem& Sub, FStepRuntime&, UPWCitySubsystem&)
    {
        CaDropCamera(Sub, *Run);
        return FStepOutcome::Pass(TEXT("the camera is the player's again"));
    }));
    Out.Add(CaWalkTo(Run, TEXT("walk_to_batala_ghat"), false));
    CaPicture(Out, TEXT("ghat_town"), 110.0);
    Out.Add(CaStep(TEXT("walk_report"), 5.0, [Run](UPWAcceptanceSubsystem&, FStepRuntime&, UPWCitySubsystem& City)
    {
        const FString Text = FString::Printf(TEXT("%d falls through the ground, brought back %d times; %s; %s"), City.GetFallThroughs(), City.GetRescues(), *Run->Walk.Text(),
                                             *CaStreamText(City.GetStreamer()->GetStats()));
        return City.GetFallThroughs() == 0 && City.GetRescues() == 0 ? FStepOutcome::Pass(Text) : FStepOutcome::Fail(Text);
    }));
    CaView(Out, Run, CaRiver);
    CaView(Out, Run, CaFromWater);
    CaView(Out, Run, CaGhatLane);
    Out.Add(CaClockTo(TEXT("clock_dusk"), 18, 10));
    CaView(Out, Run, CaRiver, TEXT("_dusk"));
    CaView(Out, Run, CaSarani, TEXT("_dusk"));
    Out.Add(CaViewReport(Run));
}

void AppendCityViewsSteps(TArray<FStepDef>& Out)
{
    const FCaRunRef Run = MakeShared<FCaRun>();
    Out.Add(MakeWorldReadyStep());
    Out.Add(MakeEnterWorldStep());
    Out.Add(CaCityReady());
    Out.Add(CaClockTo(TEXT("clock_morning"), 9, 10));
    for (const FCaView* View : {&CaCanalWest, &CaCanalEast, &CaRiver, &CaRiverSouth, &CaFromWater, &CaGhatLane, &CaSarani, &CaOldStreet, &CaOldHouses, &CaLane})
    {
        CaView(Out, Run, *View);
    }
    Out.Add(CaClockTo(TEXT("clock_dusk"), 17, 20)); // each picture takes about ten minutes of the life, a longer way up to an hour
    for (const FCaView* View : {&CaRiver, &CaSarani, &CaOldStreet, &CaOldHouses})
    {
        CaView(Out, Run, *View, TEXT("_dusk"));
    }
    Out.Add(CaClockTo(TEXT("clock_night"), 20, 15));
    for (const FCaView* View : {&CaLane, &CaOldStreet, &CaRiver})
    {
        CaView(Out, Run, *View, TEXT("_night"));
    }
    Out.Add(CaViewReport(Run));
}

void AppendCityFourTilesSteps(TArray<FStepDef>& Out)
{
    const FCaRunRef Run = MakeShared<FCaRun>();
    Out.Add(MakeWorldReadyStep());
    Out.Add(MakeEnterWorldStep());
    Out.Add(CaCityReady());
    for (int32 Tile = 0; Tile < static_cast<int32>(UE_ARRAY_COUNT(CaTour)); ++Tile)
    {
        for (const bool bStreet : {false, true})
        {
            const FString Name = FString::Printf(TEXT("tile_%d_%s"), Tile + 1, bStreet ? TEXT("street") : TEXT("high"));
            Out.Add(CaMeasure(Run, Tile, bStreet, Name + TEXT("_measure")));
            Out.Add(MakeShotStep(Name));
        }
    }
    Out.Add(CaStep(TEXT("tour_report"), 10.0, [Run](UPWAcceptanceSubsystem& Sub, FStepRuntime&, UPWCitySubsystem&)
    {
        CaDropCamera(Sub, *Run);
        FString Csv = TEXT("place,tile,frame_median_ms,frame_p95_ms,frame_worst_ms,game_ms,render_ms,gpu_ms,draw_calls_max,triangles_drawn_max,loading_frame_worst_ms,publish_worst_ms,"
                           "worker_job_worst_ms,process_mb,textures_mb,city_buffers_mb,city_triangles,city_mesh_parts,collision_parts\n");
        Csv += FString::Join(Run->Rows, TEXT("\n")) + TEXT("\n");
        const FString File = Sub.GetArgs().OutDir / TEXT("city_four_tiles.csv");
        return FFileHelper::SaveStringToFile(Csv, *File, FFileHelper::EEncodingOptions::ForceUTF8WithoutBOM) ? FStepOutcome::Pass(TEXT("measurements in ") + File)
                                                                                                         : FStepOutcome::Fail(TEXT("cannot write ") + File);
    }));
}
} // namespace PWAcceptance
