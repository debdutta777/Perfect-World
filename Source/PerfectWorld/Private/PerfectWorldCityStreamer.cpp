#include "PerfectWorldCityStreamer.h"

#include "Components/InstancedStaticMeshComponent.h"
#include "Components/StaticMeshComponent.h"
#include "Engine/StaticMesh.h"
#include "Engine/World.h"
#include "GameFramework/Actor.h"
#include "HAL/FileManager.h"
#include "HAL/PlatformTime.h"
#include "Materials/MaterialInstanceDynamic.h"
#include "Misc/CommandLine.h"
#include "Misc/FileHelper.h"
#include "Misc/PackageName.h"
#include "Misc/Parse.h"
#include "Misc/Paths.h"
#include "PerfectWorldArt.h"
#include "PerfectWorldCityCollision.h"
#include "PerfectWorldLaneBlocks.h"
#include "PerfectWorldSky.h"
#include "UObject/Package.h"

DEFINE_LOG_CATEGORY_STATIC(LogPWCity, Log, All);

namespace PWCity
{
/** Everything a worker needs, by value or by a pointer that nobody writes to. */
struct FCityStreamer::FJob
{
    FTileKey Key;
    ERing Ring = ERing::Far;
    /** The tile and its neighbours, row by row from the north-west; null where the map has no tile or it still has to be read. */
    FPackPtr Around[9];
    TArray<TPair<int32, FString>> ToRead; // place in Around, file
    TSharedPtr<const std::vector<PerfectWorld::CityTileGatePlot>, ESPMode::ThreadSafe> Gates;
    FMeshOptions Mesh;
    FDressingKitPtr Dress;
    TSharedPtr<std::atomic<bool>, ESPMode::ThreadSafe> Cancel;
};

struct FCityStreamer::FJobResult
{
    FTileKey Key;
    ERing Ring = ERing::Far;
    FString Error;    // the tile itself cannot be shown
    FString Warnings; // a neighbour is missing or damaged
    TArray<TPair<FTileKey, FPackPtr>> Read;
    TArray<FMeshBlock> Blocks;
    FDressingPlanPtr Dressing;
    TArray<FCellShapes> Cells; // near level: one for each part
    FMapSheetPtr Map;          // near level
    TSharedPtr<PerfectWorld::CityTile, ESPMode::ThreadSafe> Tile;
    double Ms = 0.0;
};

struct FCityStreamer::FTileRecord
{
    FTileKey Key;
    ERing Shown = ERing::None;
    TArray<TWeakObjectPtr<UPrimitiveComponent>> Meshes;
    int64 Vertices = 0;
    int64 Triangles = 0;
    int64 Bytes = 0;
    std::vector<PerfectWorld::CityTileStreet> Streets;

    // Only while the near level is loaded.
    TSharedPtr<PerfectWorld::CityTile, ESPMode::ThreadSafe> Near;
    FMapSheetPtr Map;
    TArray<FCellShapes> Cells;
    TArray<TWeakObjectPtr<UPrimitiveComponent>> CellComponents[PerfectWorld::CityTileCollision::Cells];
    uint64 LiveCells = 0;

    bool IsLive(const int32 Cell) const { return (LiveCells >> Cell & 1ull) != 0; }
};

namespace
{
constexpr int32 CsCells = PerfectWorld::CityTileCollision::Cells;
constexpr double CsPlanEverySeconds = 0.1;

double CsMs(const uint64 From)
{
    return FPlatformTime::ToMilliseconds64(FPlatformTime::Cycles64() - From);
}

FTileKey CsNeighbour(const FTileKey& Key, const int32 Place)
{
    return FTileKey{Key.Column + Place % 3 - 1, Key.Row + Place / 3 - 1};
}

UMaterialInterface* CsLoadMaterial(const TCHAR* Name, const TCHAR* Folder = TEXT("/Game/PW/Materials/"))
{
    const FString Package = FString(Folder) + Name;
    return FPackageName::DoesPackageExist(Package) ? LoadObject<UMaterialInterface>(nullptr, *(Package + TEXT(".") + Name), nullptr, LOAD_NoWarn | LOAD_Quiet) : nullptr;
}
} // namespace

FStreamerSettings DefaultSettings()
{
    FStreamerSettings Settings;
    const FString Project = FPaths::ConvertRelativePathToFull(FPaths::ProjectDir());
    Settings.TileFolder = Project / TEXT("KolkataGeo/tiles");
    Settings.GateFile = Project / TEXT("Data/Content/city_site/city_site.kolkata.json");
    if (!IFileManager::Get().FileExists(*Settings.GateFile))
    {
        Settings.GateFile += TEXT(".draft"); // the list of Gate sites is still a draft
    }
    return Settings;
}

FStreamerSettings PlaySettings()
{
    FStreamerSettings Settings = DefaultSettings();
    Settings.bHorizon = true;
    // From the ground the haze has closed after three kilometres; tiles beyond it are work that nobody sees.
    Settings.Policy.FarLoad = 360000.0;
    Settings.Policy.FarKeep = 380000.0;
    FString Folder;
    if (FParse::Value(FCommandLine::Get(), TEXT("PWCityTiles="), Folder) && !Folder.IsEmpty())
    {
        Settings.TileFolder = FPaths::ConvertRelativePathToFull(Folder);
        return Settings;
    }
    const FString Large = FPaths::GetPath(Settings.TileFolder) / TEXT("river_core");
    TArray<FString> Files;
    IFileManager::Get().FindFiles(Files, *(Large / TEXT("*.pwtile")), true, false);
    if (!Files.IsEmpty())
    {
        Settings.TileFolder = Large;
    }
    return Settings;
}

FCityStreamer::FCityStreamer(UWorld& InWorld, const FStreamerSettings& InSettings)
    : World(&InWorld), Settings(InSettings), Cancel(MakeShared<std::atomic<bool>, ESPMode::ThreadSafe>(false))
{
    TArray<FString> Files;
    IFileManager::Get().FindFiles(Files, *(Settings.TileFolder / TEXT("*.pwtile")), true, false);
    for (const FString& File : Files)
    {
        int32 Column = 0;
        int32 Row = 0;
        FString Left;
        FString Right;
        const FString Stem = FPaths::GetBaseFilename(File);
        if (Stem.StartsWith(TEXT("t")) && Stem.RightChop(1).Split(TEXT("_"), &Left, &Right) && LexTryParseString(Column, *Left) && LexTryParseString(Row, *Right))
        {
            Available.AddUnique(FTileKey{Column, Row});
        }
    }
    Available.Sort([](const FTileKey& A, const FTileKey& B) { return A.Row != B.Row ? A.Row < B.Row : A.Column < B.Column; });

    TArray<uint8> Bytes;
    if (FFileHelper::LoadFileToArray(Bytes, *Settings.GateFile, FILEREAD_Silent))
    {
        PerfectWorld::CityTileGatePlots Read =
            PerfectWorld::ReadCityTileGatePlots(std::string_view(reinterpret_cast<const char*>(Bytes.GetData()), static_cast<std::size_t>(Bytes.Num())));
        if (Read.Error.empty())
        {
            Gates = MakeShared<const std::vector<PerfectWorld::CityTileGatePlot>, ESPMode::ThreadSafe>(MoveTemp(Read.Plots));
        }
        else
        {
            UE_LOG(LogPWCity, Warning, TEXT("City: the Gate plots do not read (%hs); no plot is kept free."), Read.Error.c_str());
        }
    }
    else
    {
        UE_LOG(LogPWCity, Warning, TEXT("City: no Gate plots at %s; no plot is kept free."), *Settings.GateFile);
    }
    ResolveMaterials();
    if (Settings.bUseArt && PWArt::Enabled())
    {
        Dressing = MakeUnique<FCityDressing>(true);
    }
    UE_LOG(LogPWCity, Display, TEXT("City: %d map tiles in %s; facade material %s, ground material %s."), Available.Num(), *Settings.TileFolder,
           bFacadeMaterial ? TEXT("installed") : TEXT("missing, plain colours without windows"),
           bGroundMaterial ? TEXT("installed") : TEXT("missing"));
}

FCityStreamer::~FCityStreamer()
{
    Shutdown();
}

void FCityStreamer::ResolveMaterials()
{
    UMaterialInterface* Base = LoadObject<UMaterialInterface>(nullptr, TEXT("/Engine/BasicShapes/BasicShapeMaterial.BasicShapeMaterial"));
    const bool bArt = Settings.bUseArt && PWArt::Enabled();
    UMaterialInterface* const Facade = bArt ? CsLoadMaterial(TEXT("M_PW_CityFacade")) : nullptr;
    const TCHAR* const Surfaces = TEXT("/Game/PW/Surfaces/");
    UMaterialInterface* const Soil = bArt ? CsLoadMaterial(TEXT("MI_city_soil"), Surfaces) : nullptr;
    UMaterialInterface* const Road = bArt ? CsLoadMaterial(TEXT("MI_city_road"), Surfaces) : nullptr;
    UMaterialInterface* const Footpath = bArt ? CsLoadMaterial(TEXT("MI_city_footpath"), Surfaces) : nullptr;
    UMaterialInterface* const Concrete = bArt ? CsLoadMaterial(TEXT("MI_city_concrete"), Surfaces) : nullptr;
    UMaterialInterface* const Distant = bArt ? CsLoadMaterial(TEXT("M_PW_CityGroundFar")) : nullptr;
    UMaterialInterface* const Water = bArt ? CsLoadMaterial(TEXT("M_PW_CityWater")) : nullptr;
    bFacadeMaterial = Facade != nullptr;
    // All or none: the sections are merged for exactly this set.
    bGroundMaterial = Soil != nullptr && Road != nullptr && Footpath != nullptr && Concrete != nullptr && Distant != nullptr;
    for (int32 I = 0; I < SlotCount; ++I)
    {
        const ESlot Slot = static_cast<ESlot>(I);
        UMaterialInterface* Found = nullptr;
        switch (Slot)
        {
        case ESlot::PlasterPale:
        case ESlot::PlasterWarm:
        case ESlot::PlasterCool:
        case ESlot::PlasterBrick: Found = Facade; break;
        case ESlot::Earth:
        case ESlot::Grass: Found = bGroundMaterial ? Soil : nullptr; break; // painted by vertex colour
        case ESlot::Steel:
        case ESlot::Roof: Found = bGroundMaterial ? Concrete : nullptr; break;
        case ESlot::Distant: Found = Distant; break;
        case ESlot::Road: Found = bGroundMaterial ? Road : bArt ? PWArt::Surface(PWLane::ELaneColour::Asphalt) : nullptr; break;
        case ESlot::Footpath: Found = bGroundMaterial ? Footpath : bArt ? PWArt::Surface(PWLane::ELaneColour::Footpath) : nullptr; break;
        case ESlot::Concrete: Found = bGroundMaterial ? Concrete : bArt ? PWArt::Surface(PWLane::ELaneColour::Concrete) : nullptr; break;
        case ESlot::Water: Found = Water; break;
        default: break;
        }
        if (Found == nullptr && Base != nullptr)
        {
            UMaterialInstanceDynamic* Flat = UMaterialInstanceDynamic::Create(Base, GetTransientPackage());
            const FLinearColor Colour = FLinearColor::FromSRGBColor(SlotColour(Slot));
            Flat->SetVectorParameterValue(TEXT("Color"), Colour);
            Flat->SetVectorParameterValue(TEXT("BaseColor"), Colour);
            Found = Flat;
        }
        Paint[I].Reset(Found);
    }
}

// ------------------------------------------------------------------ worker

FCityStreamer::FResultPtr FCityStreamer::RunJob(const FJob& Job)
{
    TRACE_CPUPROFILER_EVENT_SCOPE(PWCity_Job);
    const uint64 Start = FPlatformTime::Cycles64();
    FResultPtr Result = MakeShared<FJobResult, ESPMode::ThreadSafe>();
    Result->Key = Job.Key;
    Result->Ring = Job.Ring;
    FPackPtr Around[9];
    for (int32 I = 0; I < 9; ++I)
    {
        Around[I] = Job.Around[I];
    }
    for (const TPair<int32, FString>& File : Job.ToRead)
    {
        TArray<uint8> Bytes;
        if (!FFileHelper::LoadFileToArray(Bytes, *File.Value, FILEREAD_Silent))
        {
            Result->Warnings += FString::Printf(TEXT("%s cannot be read; "), *File.Value);
            continue;
        }
        PerfectWorld::CityPackReadResult Read = PerfectWorld::ReadCityPackTile(Bytes.GetData(), static_cast<std::size_t>(Bytes.Num()));
        const FTileKey Wanted = CsNeighbour(Job.Key, File.Key);
        if (!Read.Tile || Read.Tile->Column != Wanted.Column || Read.Tile->Row != Wanted.Row)
        {
            Result->Warnings += FString::Printf(TEXT("%s is damaged or misnamed (%hs); "), *File.Value, Read.Error.c_str());
            continue;
        }
        Around[File.Key] = MakeShared<const PerfectWorld::CityPackTile, ESPMode::ThreadSafe>(MoveTemp(*Read.Tile));
        Result->Read.Emplace(Wanted, Around[File.Key]);
    }
    if (!Around[4].IsValid())
    {
        Result->Error = Result->Warnings.IsEmpty() ? FString(TEXT("no map tile")) : Result->Warnings;
        return Result;
    }
    if (Job.Cancel->load(std::memory_order_relaxed))
    {
        return Result;
    }

    PerfectWorld::CityTileInput Input;
    for (int32 I = 0; I < 9; ++I)
    {
        Input.Around[static_cast<std::size_t>(I)] = Around[I].Get();
    }
    Input.Gates = Job.Gates.Get();
    PerfectWorld::CityTileResult Built = PerfectWorld::BuildCityTile(Input);
    if (!Built.Ok)
    {
        Result->Error = FString::Printf(TEXT("the tile does not build: %hs"), Built.Error.c_str());
        return Result;
    }
    if (Job.Cancel->load(std::memory_order_relaxed))
    {
        return Result;
    }
    Result->Tile = MakeShared<PerfectWorld::CityTile, ESPMode::ThreadSafe>(MoveTemp(Built.Tile));
    PerfectWorld::CityTile& Tile = *Result->Tile;
    FMeshOptions Mesh = Job.Mesh;
    Mesh.Streets = &Tile.Streets;
    Result->Blocks = BuildMeshBlocks(Tile.Level(RingDetail(Job.Ring)), Mesh);
    if (Job.Ring == ERing::Near)
    {
        Result->Map = BuildMapSheet(Tile);
        Result->Cells.SetNum(CsCells);
        for (int32 Cell = 0; Cell < CsCells && !Job.Cancel->load(std::memory_order_relaxed); ++Cell)
        {
            Result->Cells[Cell] = CookCell(Tile, Cell);
        }
    }
    if (Job.Dress.IsValid() && Job.Ring != ERing::Far && !Job.Cancel->load(std::memory_order_relaxed))
    {
        Result->Dressing = PlanDressing(Tile, *Job.Dress, Job.Ring == ERing::Near);
    }
    // Keep what the game asks for later: the near ground and water sheets, streets and trees.
    for (std::size_t Level = 0; Level < Tile.Levels.size(); ++Level)
    {
        PerfectWorld::CityTileLevel Kept;
        if (Level == 0 && Job.Ring == ERing::Near)
        {
            Kept.Ground = MoveTemp(Tile.Levels[Level].Ground);
            Kept.Water = MoveTemp(Tile.Levels[Level].Water);
        }
        Tile.Levels[Level] = MoveTemp(Kept);
    }
    Tile.Collision.Solids = {};
    Tile.Collision.Points = {};
    Result->Ms = CsMs(Start);
    return Result;
}

FCityStreamer::FJob FCityStreamer::MakeJob(const FTileKey& Key, const ERing Ring) const
{
    FJob Job;
    Job.Key = Key;
    Job.Ring = Ring;
    Job.Gates = Gates;
    Job.Cancel = Cancel;
    Job.Dress = Dressing.IsValid() ? Dressing->GetKit() : nullptr;
    Job.Mesh.bFacadeMaterial = bFacadeMaterial;
    Job.Mesh.BlocksPerSide = Ring == ERing::Near ? 2 : 1;
    using EGroundSlots = FMeshOptions::EGroundSlots;
    Job.Mesh.GroundSlots = !bGroundMaterial ? EGroundSlots::All : Ring == ERing::Near ? EGroundSlots::Textured : EGroundSlots::One;
    for (int32 Place = 0; Place < 9; ++Place)
    {
        const FTileKey At = CsNeighbour(Key, Place);
        if (const FPackPtr* Known = Packs.Find(At))
        {
            Job.Around[Place] = *Known;
        }
        else if (Available.Contains(At))
        {
            Job.ToRead.Emplace(Place, Settings.TileFolder / UTF8_TO_TCHAR(PerfectWorld::CityPackTileFileName(At.Column, At.Row).c_str()));
        }
    }
    return Job;
}

// ------------------------------------------------------------------ game thread

void FCityStreamer::LaunchNext(const FVector& Viewer, const FVector& Feet)
{
    TMap<FTileKey, ERing> Now;
    for (const auto& Entry : Tiles)
    {
        Now.Add(Entry.Key, Entry.Value->Shown);
    }
    const TArray<FRingChange> Changes = PlanRings(Available, Now, {FVector2D(Viewer.X, Viewer.Y), FVector2D(Feet.X, Feet.Y)}, Settings.Policy);
    for (const FRingChange& Change : Changes)
    {
        if (Change.Wanted == ERing::None)
        {
            DropTile(Change.Key);
        }
        else if (Running.Num() < FMath::Max(1, Settings.WorkerJobs) && !IsRunning(Change.Key))
        {
            Running.Add({Change.Key, UE::Tasks::Launch(TEXT("PWCityTile"), [Job = MakeJob(Change.Key, Change.Wanted)]() { return RunJob(Job); },
                                                       UE::Tasks::ETaskPriority::BackgroundNormal)});
        }
    }
}

bool FCityStreamer::IsRunning(const FTileKey& Key) const
{
    return Running.ContainsByPredicate([&Key](const FRun& Run) { return Run.Key == Key; });
}

void FCityStreamer::Accept(const FResultPtr& Result)
{
    ++Stats.Jobs;
    Stats.LastJobMs = Result->Ms;
    Stats.WorstJobMs = FMath::Max(Stats.WorstJobMs, Result->Ms);
    for (const TPair<FTileKey, FPackPtr>& Read : Result->Read)
    {
        Packs.Add(Read.Key, Read.Value);
        if (!MarkedTiles.Contains(Read.Key))
        {
            MarkedTiles.Add(Read.Key);
            const FVector Origin = TileOrigin(Read.Key);
            for (const PerfectWorld::CityPackMarker& Marker : Read.Value->Markers)
            {
                const FString Name = Marker.Name < Read.Value->Names.size() ? FString(UTF8_TO_TCHAR(Read.Value->Names[Marker.Name].English.c_str())) : FString();
                Markers.Add({Marker.Kind, Origin + FVector(Marker.At.X, Marker.At.Y, 0.0), Name});
            }
        }
    }
    if (!Result->Error.IsEmpty() || !Result->Tile.IsValid())
    {
        ++Stats.FailedTiles;
        Available.Remove(Result->Key); // do not try for ever
        UE_LOG(LogPWCity, Error, TEXT("City: %s is left out: %s"), *Result->Key.ToString(), *Result->Error);
        return;
    }
    if (!Result->Warnings.IsEmpty())
    {
        UE_LOG(LogPWCity, Warning, TEXT("City: beside %s: %s"), *Result->Key.ToString(), *Result->Warnings);
    }
    TUniquePtr<FTileRecord>& Slot = Tiles.FindOrAdd(Result->Key);
    if (!Slot.IsValid())
    {
        Slot = MakeUnique<FTileRecord>();
        Slot->Key = Result->Key;
    }
    Slot->Streets = Result->Tile->Streets;
    if (Result->Ring == ERing::Near)
    {
        // The ground is there before the picture: the collision parts can go live from the next frame on.
        Slot->Near = Result->Tile;
        Slot->Map = Result->Map;
        Slot->Cells = MoveTemp(Result->Cells);
        for (const FCellShapes& Cell : Slot->Cells)
        {
            Stats.SolidsRefused += Cell.Refused;
        }
    }
    Pending = Result;
    NextBlock = 0;
    Prepared.Reset();

    // Forget packs that no shown tile touches.
    for (auto It = Packs.CreateIterator(); It; ++It)
    {
        bool bUsed = false;
        for (int32 Place = 0; Place < 9 && !bUsed; ++Place)
        {
            bUsed = Tiles.Contains(CsNeighbour(It.Key(), Place));
        }
        if (!bUsed)
        {
            It.RemoveCurrent();
        }
    }
}

bool FCityStreamer::AcceptFinished(const FTileKey* const Wanted)
{
    const int32 At = Running.IndexOfByPredicate([Wanted](const FRun& Run) { return Wanted != nullptr ? Run.Key == *Wanted : Run.Task.IsCompleted(); });
    if (At == INDEX_NONE)
    {
        return false;
    }
    const FResultPtr Result = Running[At].Task.GetResult(); // waits when it is not finished
    Running.RemoveAt(At);
    Accept(Result);
    return true;
}

AActor* FCityStreamer::EnsureActor()
{
    if (AActor* Actor = Root.Get())
    {
        return Actor;
    }
    UWorld* const At = World.Get();
    if (At == nullptr)
    {
        return nullptr;
    }
    FActorSpawnParameters Spawn;
    Spawn.ObjectFlags |= RF_Transient;
    Spawn.SpawnCollisionHandlingOverride = ESpawnActorCollisionHandlingMethod::AlwaysSpawn;
    AActor* const Actor = At->SpawnActor<AActor>(AActor::StaticClass(), FTransform::Identity, Spawn);
    if (Actor != nullptr)
    {
        USceneComponent* const Scene = NewObject<USceneComponent>(Actor, TEXT("City"));
        Scene->SetMobility(EComponentMobility::Static);
        Actor->SetRootComponent(Scene);
        Scene->RegisterComponent();
        Root = Actor;
    }
    return Actor;
}

bool FCityStreamer::PublishCell(FTileRecord& Tile, const int32 Cell)
{
    AActor* const Actor = EnsureActor();
    if (Actor == nullptr || !Tile.Cells.IsValidIndex(Cell) || Tile.IsLive(Cell))
    {
        return false;
    }
    const FBox2D Bounds = CellBounds(Tile.Key, Cell);
    const FVector Corner(Bounds.Min.X, Bounds.Min.Y, 0.0);
    const FCellShapes& Shapes = Tile.Cells[Cell];
    const auto Add = [&](TFunctionRef<void(UPWCityCollisionComponent&)> Fill)
    {
        UPWCityCollisionComponent* const Component = NewObject<UPWCityCollisionComponent>(Actor, NAME_None, RF_Transient);
        Component->SetupAttachment(Actor->GetRootComponent());
        Component->SetRelativeLocation(Corner);
        Fill(*Component);
        Component->RegisterComponent();
        Tile.CellComponents[Cell].Add(Component);
    };
    if (Shapes.Ground.IsValid())
    {
        Add([&](UPWCityCollisionComponent& Component) { Component.SetGround(Shapes.Ground, Shapes.Bounds); });
    }
    if (!Shapes.Solids.IsEmpty())
    {
        Add([&](UPWCityCollisionComponent& Component) { Component.SetSolids(Shapes.Solids, Shapes.Bounds); });
    }
    Tile.LiveCells |= 1ull << Cell; // also when the part is empty (inside the parcel)
    return true;
}

void FCityStreamer::DropMeshes(TArray<TWeakObjectPtr<UPrimitiveComponent>>& Meshes)
{
    for (const TWeakObjectPtr<UPrimitiveComponent>& Mesh : Meshes)
    {
        if (UPrimitiveComponent* const Component = Mesh.Get())
        {
            Component->DestroyComponent();
        }
    }
    Meshes.Reset();
}

void FCityStreamer::DropCell(FTileRecord& Tile, const int32 Cell)
{
    DropMeshes(Tile.CellComponents[Cell]);
    Tile.LiveCells &= ~(1ull << Cell);
}

void FCityStreamer::DropTile(const FTileKey& Key)
{
    TUniquePtr<FTileRecord> Tile;
    if (Tiles.RemoveAndCopyValue(Key, Tile) && Tile.IsValid())
    {
        DropMeshes(Tile->Meshes);
        for (int32 Cell = 0; Cell < CsCells; ++Cell)
        {
            DropCell(*Tile, Cell);
        }
    }
    if (Dressing.IsValid())
    {
        Dressing->DropTile(Key);
    }
    CountLive();
}

void FCityStreamer::AddTrees(const FJobResult& Result, TArray<TWeakObjectPtr<UPrimitiveComponent>>& Out)
{
    AActor* const Actor = EnsureActor();
    if (Actor == nullptr || (Dressing.IsValid() && Dressing->ReplacesTrees()) || Result.Ring == ERing::Far || Result.Tile->Trees.empty())
    {
        return;
    }
    const FVector Origin = TileOrigin(Result.Key);
    TArray<FTransform> Trunks;
    TArray<FTransform> Crowns;
    for (const PerfectWorld::CityTileTree& Tree : Result.Tile->Trees)
    {
        // The engine's cube and sphere are 100 cm wide.
        const double Height = FMath::Max(200, Tree.HeightCm);
        const double Crown = Height * (0.55 + 0.15 * static_cast<double>(Tree.Seed & 0xFFu) / 255.0);
        const FRotator Turn(0.0, static_cast<double>(Tree.Seed >> 8 & 0xFFFFu) / 65536.0 * 360.0, 0.0);
        const FVector Foot(Tree.At.X, Tree.At.Y, Tree.At.Z);
        const double Trunk = Height - Crown * 0.75;
        Trunks.Emplace(Turn, Foot + FVector(0.0, 0.0, Trunk * 0.5), FVector(0.28, 0.28, Trunk / 100.0));
        Crowns.Emplace(Turn, Foot + FVector(0.0, 0.0, Height - Crown * 0.42), FVector(Crown / 100.0, Crown / 100.0 * 0.92, Crown / 100.0 * 0.84));
    }
    const auto Add = [&](const TCHAR* Shape, const TArray<FTransform>& List, const PWLane::ELaneColour Colour)
    {
        UStaticMesh* const Mesh = LoadObject<UStaticMesh>(nullptr, Shape);
        if (Mesh == nullptr)
        {
            return;
        }
        UInstancedStaticMeshComponent* const Component = NewObject<UInstancedStaticMeshComponent>(Actor, NAME_None, RF_Transient);
        Component->SetStaticMesh(Mesh);
        Component->SetMobility(EComponentMobility::Static);
        Component->SetupAttachment(Actor->GetRootComponent());
        Component->SetRelativeLocation(Origin);
        Component->SetCollisionEnabled(ECollisionEnabled::NoCollision);
        Component->SetCanEverAffectNavigation(false);
        Component->SetCullDistances(60000, 75000);
        UMaterialInterface* Material = Settings.bUseArt ? PWArt::Surface(Colour) : nullptr;
        if (Material == nullptr)
        {
            if (UMaterialInterface* const Base = Mesh->GetMaterial(0))
            {
                UMaterialInstanceDynamic* const Flat = UMaterialInstanceDynamic::Create(Base, Component);
                Flat->SetVectorParameterValue(TEXT("Color"), PWLane::LaneTint(Colour));
                Material = Flat;
            }
        }
        Component->SetMaterial(0, Material);
        Component->AddInstances(List, false, false, false);
        Out.Add(Component);
    };
    Add(TEXT("/Engine/BasicShapes/Cube.Cube"), Trunks, PWLane::ELaneColour::Trunk);
    Add(TEXT("/Engine/BasicShapes/Sphere.Sphere"), Crowns, PWLane::ELaneColour::LeafDark);
}

UStaticMesh* FCityStreamer::MakeMesh(FMeshBlock& Block, AActor& Actor) const
{
    UStaticMesh* const Mesh = NewObject<UStaticMesh>(&Actor, NAME_None, RF_Transient);
    Mesh->NeverStream = true;
    Mesh->bSupportRayTracing = false;
    Mesh->bGenerateMeshDistanceField = false;
    TArray<FStaticMaterial> Materials;
    for (int32 Section = 0; Section < Block.Slots.Num(); ++Section)
    {
        const ESlot Slot = Block.Slots[Section];
        FStaticMaterial& Material = Materials.Emplace_GetRef(Paint[static_cast<int32>(Slot)].Get(), FName(SlotName(Slot)));
        // Texture streaming: the shared surfaces are laid out in metres, so one UV unit is 100 cm.
        Material.UVChannelData = FMeshUVChannelInfo(100.0f);
#if WITH_EDITOR
        Mesh->GetSectionInfoMap().Set(0, Section, FMeshSectionInfo(Section));
        FMeshSectionInfo Info = Mesh->GetSectionInfoMap().Get(0, Section);
        Info.bCastShadow = Block.Data->LODResources[0].Sections[Section].bCastShadow;
        Info.bEnableCollision = false;
        Mesh->GetSectionInfoMap().Set(0, Section, Info);
#endif
    }
    Mesh->SetStaticMaterials(Materials);
    Mesh->SetRenderData(MoveTemp(Block.Data));
    Mesh->InitResources();
    Mesh->CalculateExtendedBounds();
    return Mesh;
}

void FCityStreamer::AddHorizon()
{
    AActor* const Actor = EnsureActor();
    FMeshBlock Block = Actor != nullptr ? BuildHorizon(Available) : FMeshBlock();
    if (!Block.Data.IsValid())
    {
        return;
    }
    UStaticMeshComponent* const Component = NewObject<UStaticMeshComponent>(Actor, NAME_None, RF_Transient);
    Component->SetStaticMesh(MakeMesh(Block, *Actor));
    Component->SetMobility(EComponentMobility::Static);
    Component->SetupAttachment(Actor->GetRootComponent());
    Component->SetCollisionEnabled(ECollisionEnabled::NoCollision);
    Component->SetCanEverAffectNavigation(false);
    Component->SetGenerateOverlapEvents(false);
    Component->SetCastShadow(false);
    Component->RegisterComponent();
}

bool FCityStreamer::PublishBlock()
{
    if (!Pending.IsValid())
    {
        return false;
    }
    AActor* const Actor = EnsureActor();
    if (Actor == nullptr)
    {
        return false;
    }
    if (NextBlock < Pending->Blocks.Num())
    {
        // Step 1, once per block: buffers to the engine. Nothing is shown yet.
        FMeshBlock& Block = Pending->Blocks[NextBlock++];
        UStaticMesh* const Mesh = MakeMesh(Block, *Actor);
        UStaticMeshComponent* const Component = NewObject<UStaticMeshComponent>(Actor, NAME_None, RF_Transient);
        Component->SetStaticMesh(Mesh);
        Component->SetMobility(EComponentMobility::Static);
        Component->SetupAttachment(Actor->GetRootComponent());
        Component->SetRelativeLocation(TileOrigin(Pending->Key));
        Component->SetCollisionEnabled(ECollisionEnabled::NoCollision);
        Component->SetCanEverAffectNavigation(false);
        Component->SetGenerateOverlapEvents(false);
        Component->SetCastShadow(Pending->Ring != ERing::Far);
        Prepared.Add(Component);
        return true;
    }

    // Step 2, once per tile: show the new level and remove the old one in the same frame.
    const FResultPtr Done = Pending;
    Pending.Reset();
    AddTrees(*Done, Prepared);
    const TUniquePtr<FTileRecord>* const Found = Tiles.Find(Done->Key);
    if (Found == nullptr)
    {
        DropMeshes(Prepared); // the tile went out of range while it was prepared
        return true;
    }
    FTileRecord& Tile = **Found;
    for (const TWeakObjectPtr<UPrimitiveComponent>& Mesh : Prepared)
    {
        if (UPrimitiveComponent* const Component = Mesh.Get())
        {
            Component->RegisterComponent();
        }
    }
    DropMeshes(Tile.Meshes);
    Tile.Meshes = MoveTemp(Prepared);
    Prepared.Reset();
    Tile.Shown = Done->Ring;
    if (Dressing.IsValid())
    {
        Dressing->SetPlan(Done->Key, Done->Dressing);
    }
    Tile.Vertices = Tile.Triangles = Tile.Bytes = 0;
    for (const FMeshBlock& Block : Done->Blocks)
    {
        Tile.Vertices += Block.Vertices;
        Tile.Triangles += Block.Triangles;
        Tile.Bytes += Block.Bytes;
    }
    if (Done->Ring != ERing::Near)
    {
        for (int32 Cell = 0; Cell < CsCells; ++Cell)
        {
            DropCell(Tile, Cell);
        }
        Tile.Near.Reset();
        Tile.Map.Reset();
        Tile.Cells.Empty();
    }
    UE_LOG(LogPWCity, Verbose, TEXT("City: %s now %s: %lld triangles in %d parts, worker %.0f ms."), *Tile.Key.ToString(), RingName(Tile.Shown), Tile.Triangles,
           Tile.Meshes.Num(), Done->Ms);
    CountLive();
    return true;
}

bool FCityStreamer::PublishOne(const FVector& Feet)
{
    // Ground first, nearest first.
    const FVector2D At(Feet.X, Feet.Y);
    FTileRecord* BestTile = nullptr;
    int32 BestCell = INDEX_NONE;
    double BestDistance = TNumericLimits<double>::Max();
    for (const auto& Entry : Tiles)
    {
        FTileRecord& Tile = *Entry.Value;
        if (Tile.Cells.IsEmpty())
        {
            continue;
        }
        for (int32 Cell = 0; Cell < CsCells; ++Cell)
        {
            const bool bLive = Tile.IsLive(Cell);
            const double Distance = DistanceTo(CellBounds(Tile.Key, Cell), At);
            const bool bWanted = WantsCollision(Distance, bLive, Settings.Policy);
            if (bLive && !bWanted)
            {
                DropCell(Tile, Cell);
                return true;
            }
            if (!bLive && bWanted && Distance < BestDistance)
            {
                BestTile = &Tile;
                BestCell = Cell;
                BestDistance = Distance;
            }
        }
    }
    if (BestTile != nullptr && PublishCell(*BestTile, BestCell))
    {
        return true;
    }
    return PublishBlock();
}

void FCityStreamer::Tick(const FVector& Viewer, const FVector& Feet)
{
    if (bShutDown || !World.IsValid())
    {
        return;
    }
    TRACE_CPUPROFILER_EVENT_SCOPE(PWCity_Tick);
    if (Settings.bHorizon && !bHorizonDone)
    {
        bHorizonDone = true;
        AddHorizon();
    }
    const uint64 Start = FPlatformTime::Cycles64();
    if (!Pending.IsValid())
    {
        AcceptFinished();
    }
    bool bWorked = false;
    while (CsMs(Start) < Settings.PublishBudgetMs && PublishOne(Feet))
    {
        bWorked = true;
        if (!Pending.IsValid())
        {
            AcceptFinished();
        }
    }
    const double Now = FPlatformTime::Seconds();
    if (Running.Num() < FMath::Max(1, Settings.WorkerJobs) && !Pending.IsValid() && Now >= NextPlanSeconds)
    {
        NextPlanSeconds = Now + CsPlanEverySeconds;
        LaunchNext(Viewer, Feet);
    }
    const double Used = CsMs(Start);
    if (bWorked)
    {
        CountLive();
        ++Stats.PublishFrames;
        Stats.TotalPublishMs += Used;
        Stats.OverBudgetFrames += Used > Settings.PublishBudgetMs ? 1 : 0;
        Stats.WorstPublishMs = FMath::Max(Stats.WorstPublishMs, Used);
    }
    if (Dressing.IsValid())
    {
        const UPWSkySubsystem* const Sky = World->GetSubsystem<UPWSkySubsystem>();
        Dressing->Update(Root.Get(), Viewer, Sky != nullptr ? Sky->GetLampLight() : 0.0f);
    }
}

bool FCityStreamer::EnsureCollisionAt(const FVector& Point)
{
    FTileKey Key;
    if (bShutDown || !TileAt(Point.X, Point.Y, Key) || !Available.Contains(Key))
    {
        return false;
    }
    if (IsCellLive(Point))
    {
        return true;
    }
    const auto HasNear = [&]()
    {
        const TUniquePtr<FTileRecord>* const Found = Tiles.Find(Key);
        return Found != nullptr && !(*Found)->Cells.IsEmpty();
    };
    if (!HasNear())
    {
        ++Stats.ForcedWaits;
        const uint64 Start = FPlatformTime::Cycles64();
        while (PublishBlock()) // finish what is being handed over, the slot is needed
        {
        }
        AcceptFinished(&Key);
        if (!HasNear())
        {
            while (PublishBlock())
            {
            }
            Accept(RunJob(MakeJob(Key, ERing::Near)));
        }
        UE_LOG(LogPWCity, Warning, TEXT("City: the game waited %.0f ms for ground at %s."), CsMs(Start), *Key.ToString());
        if (!HasNear())
        {
            return false;
        }
    }
    FTileRecord& Tile = *Tiles.FindChecked(Key);
    const FVector2D At(Point.X, Point.Y);
    for (int32 Cell = 0; Cell < CsCells; ++Cell)
    {
        if (DistanceTo(CellBounds(Key, Cell), At) < 1000.0)
        {
            PublishCell(Tile, Cell);
        }
    }
    CountLive();
    return IsCellLive(Point);
}

bool FCityStreamer::IsCellLive(const FVector& Point) const
{
    FTileKey Key;
    const TUniquePtr<FTileRecord>* const Found = TileAt(Point.X, Point.Y, Key) ? Tiles.Find(Key) : nullptr;
    return Found != nullptr && (*Found)->IsLive(CellAt(Key, Point.X, Point.Y));
}

ERing FCityStreamer::ShownRing(const FTileKey& Key) const
{
    const TUniquePtr<FTileRecord>* const Found = Tiles.Find(Key);
    return Found != nullptr ? (*Found)->Shown : ERing::None;
}

bool FCityStreamer::IsSettled(const FVector& Viewer, const FVector& Feet) const
{
    if (!Running.IsEmpty() || Pending.IsValid() || (Dressing.IsValid() && !Dressing->IsSettled()))
    {
        return false;
    }
    TMap<FTileKey, ERing> Now;
    for (const auto& Entry : Tiles)
    {
        Now.Add(Entry.Key, Entry.Value->Shown);
        for (int32 Cell = 0; Cell < CsCells && !Entry.Value->Cells.IsEmpty(); ++Cell)
        {
            if (!Entry.Value->IsLive(Cell) && WantsCollision(DistanceTo(CellBounds(Entry.Key, Cell), FVector2D(Feet.X, Feet.Y)), false, Settings.Policy))
            {
                return false;
            }
        }
    }
    return PlanRings(Available, Now, {FVector2D(Viewer.X, Viewer.Y), FVector2D(Feet.X, Feet.Y)}, Settings.Policy).IsEmpty();
}

FSheetHit FCityStreamer::GroundAt(const double X, const double Y) const
{
    FTileKey Key;
    const TUniquePtr<FTileRecord>* const Found = TileAt(X, Y, Key) ? Tiles.Find(Key) : nullptr;
    if (Found == nullptr || !(*Found)->Near.IsValid())
    {
        return FSheetHit();
    }
    const PerfectWorld::CityTile& Tile = *(*Found)->Near;
    const FVector Origin = TileOrigin(Key);
    const int32 Cell = CellAt(Key, X, Y);
    return SheetAt(Tile.Level(PerfectWorld::CityTileDetail::Near).Ground, Tile.Collision.GroundFirst[Cell], Tile.Collision.GroundFirst[Cell + 1], X - Origin.X, Y - Origin.Y);
}

FSheetHit FCityStreamer::WaterAt(const double X, const double Y) const
{
    FTileKey Key;
    const TUniquePtr<FTileRecord>* const Found = TileAt(X, Y, Key) ? Tiles.Find(Key) : nullptr;
    if (Found == nullptr || !(*Found)->Near.IsValid())
    {
        return FSheetHit();
    }
    const FVector Origin = TileOrigin(Key);
    return SheetAt((*Found)->Near->Level(PerfectWorld::CityTileDetail::Near).Water, 0, MAX_uint32, X - Origin.X, Y - Origin.Y);
}

void FCityStreamer::ForEachStreetTile(TFunctionRef<void(const FTileKey&, const std::vector<PerfectWorld::CityTileStreet>&)> Visit) const
{
    for (const FTileKey& Key : Available) // a fixed order
    {
        if (const TUniquePtr<FTileRecord>* const Found = Tiles.Find(Key))
        {
            Visit(Key, (*Found)->Streets);
        }
    }
}

void FCityStreamer::ForEachMapSheet(TFunctionRef<void(const FTileKey&, const FMapSheet&)> Visit) const
{
    for (const auto& Entry : Tiles)
    {
        if (Entry.Value->Map.IsValid())
        {
            Visit(Entry.Key, *Entry.Value->Map);
        }
    }
}

void FCityStreamer::ResetTimings()
{
    Stats.WorstJobMs = Stats.WorstPublishMs = Stats.TotalPublishMs = 0.0;
    Stats.PublishFrames = Stats.OverBudgetFrames = Stats.ForcedWaits = 0;
}

void FCityStreamer::CountLive()
{
    Stats.LiveTiles = Tiles.Num();
    Stats.LiveMeshes = Stats.LiveCells = 0;
    Stats.Vertices = Stats.Triangles = Stats.MeshBytes = 0;
    for (const auto& Entry : Tiles)
    {
        const FTileRecord& Tile = *Entry.Value;
        Stats.LiveMeshes += Tile.Meshes.Num();
        Stats.LiveCells += static_cast<int32>(FMath::CountBits64(Tile.LiveCells));
        Stats.Vertices += Tile.Vertices;
        Stats.Triangles += Tile.Triangles;
        Stats.MeshBytes += Tile.Bytes;
    }
}

void FCityStreamer::Shutdown()
{
    if (bShutDown)
    {
        return;
    }
    bShutDown = true;
    Cancel->store(true, std::memory_order_relaxed);
    for (FRun& Run : Running)
    {
        Run.Task.Wait(); // it stops at its next step
    }
    Running.Empty();
    Pending.Reset();
    DropMeshes(Prepared);
    while (!Tiles.IsEmpty())
    {
        const FTileKey Key = Tiles.CreateConstIterator().Key();
        DropTile(Key);
    }
    Dressing.Reset();
    Packs.Empty();
    Markers.Empty();
    const UWorld* const At = World.Get();
    if (AActor* const Actor = Root.Get(); Actor != nullptr && At != nullptr && !At->bIsTearingDown)
    {
        Actor->Destroy();
    }
    Root.Reset();
    for (TStrongObjectPtr<UMaterialInterface>& Material : Paint)
    {
        Material.Reset();
    }
    UE_LOG(LogPWCity, Display, TEXT("City: closed after %d tile jobs (worst %.0f ms), worst publish %.2f ms, %d frames over budget, %d forced waits, %d solids refused."),
           Stats.Jobs, Stats.WorstJobMs, Stats.WorstPublishMs, Stats.OverBudgetFrames, Stats.ForcedWaits, Stats.SolidsRefused);
}
} // namespace PWCity
