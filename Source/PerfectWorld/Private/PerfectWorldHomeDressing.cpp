#include "PerfectWorldHomeDressing.h"

#include "Components/PointLightComponent.h"
#include "Components/PostProcessComponent.h"
#include "Components/RectLightComponent.h"
#include "Components/SpotLightComponent.h"
#include "Components/StaticMeshComponent.h"
#include "Engine/PointLight.h"
#include "Engine/World.h"
#include "EngineUtils.h"
#include "GameFramework/PlayerController.h"
#include "HAL/IConsoleManager.h"
#include "PerfectWorldArt.h"
#include "PerfectWorldLaneCareInterior.h"
#include "PerfectWorldLaneHomeDress.h"
#include "PerfectWorldLaneInteriors.h"
#include "PerfectWorldLaneLifeSubsystem.h"
#include "PerfectWorldSky.h"

namespace
{
TAutoConsoleVariable<int32> CVarHdHomeTier(TEXT("pw.Home.Tier"), 0,
                                           TEXT("Shows the family home as Household Resources rank 1 to 4 has it. 0: the rank of the life being lived. A picture only."));

constexpr double HdFanDegreesPerSecond = 620.0; // about a hundred turns a minute: the slow setting of a June morning
constexpr double HdFanSeenWithin = 1800.0;
constexpr float HdSunCandela = 480000.0f;       // about 11000 lux where it falls: sun returned by a pale house front, not the sun itself
constexpr double HdSunReach = 620.0;            // from the window out to where the light starts

/** A bedroom window of one of the homes, and where its patch of morning light is to fall (floor coordinates of the building). */
struct FHdWindow
{
    bool bCare;
    double U;
    double AimU;
    double AimV;
};
constexpr FHdWindow HdWindows[] = {{false, 300.0, 150.0, 690.0}, {true, 250.0, 205.0, 655.0}, {true, 620.0, 485.0, 690.0}};
constexpr double HdWindowV = 875.0;
constexpr double HdWindowMid = 142.0;

/** True for a ceiling lamp over the family's sleeping room or the dormitory. */
bool BedroomLamp(const FVector& At)
{
    const FVector Family = At - PWLane::FamilyHomeFrame().Origin;
    const FVector Care = At - PWLane::CareHomeFrame().Origin;
    return (Family.X > 25.0 && Family.X < 374.0 && -Family.Y > 443.0) || (Care.X > 25.0 && Care.X < 814.0 && -Care.Y > 513.0);
}

/** Every room window: the bedrooms' on the court (Into -1: the room is toward smaller V) and the street rooms' on the lane. */
struct FHdOpening
{
    bool bCare;
    double U;
    double V;
    double Into;
    float Lumens;
    double Mid = 158.0; // the middle of the panel above the floor
    float Wide = 90.0f;
    float Tall = 125.0f;
};
constexpr FHdOpening HdOpenings[] = {{false, 276.0, 850.0, -1.0, 13000.0f}, {true, 240.0, 852.0, -1.0, 14000.0f}, {true, 610.0, 852.0, -1.0, 14000.0f},
                                     {false, 170.0, 44.0, 1.0, 9000.0f},    {false, 450.0, 44.0, 1.0, 9000.0f},  {false, 880.0, 44.0, 1.0, 9000.0f},
                                     {true, 95.0, 44.0, 1.0, 9000.0f},      {true, 600.0, 44.0, 1.0, 9000.0f},   {true, 755.0, 44.0, 1.0, 9000.0f},
                                     {false, 560.0, 852.0, -1.0, 12000.0f},
                                     {false, 860.0, 850.0, -1.0, 5200.0f, 182.0, 50.0f, 54.0f},
                                     {true, 950.0, 850.0, -1.0, 5200.0f, 182.0, 50.0f, 54.0f}};
constexpr float HdLightsSeenWithin = 1900.0f;
} // namespace

APWHomeDressing::APWHomeDressing()
{
    PrimaryActorTick.bCanEverTick = true;
    PrimaryActorTick.TickGroup = TG_PostUpdateWork;
    USceneComponent* const Root = CreateDefaultSubobject<USceneComponent>(TEXT("Root"));
    Root->SetMobility(EComponentMobility::Movable);
    SetRootComponent(Root);
}

double APWHomeDressing::DayShare(const double SunElevation)
{
    return FMath::SmoothStep(-4.0, 9.0, SunElevation);
}

void APWHomeDressing::Build()
{
    using namespace PWLane;
    UWorld* const World = GetWorld();
    if (World == nullptr || !LampLumens.IsEmpty())
    {
        return;
    }

    // Pieces with no box of their own.
    TArray<PWArt::FPiece> Pieces;
    const auto Collect = [&Pieces](TConstArrayView<FHomeDressItem> Items, const FLaneFrame& Frame)
    {
        for (const FHomeDressItem& Item : Items)
        {
            const FVector Front = (Frame.U * Item.FrontU + Frame.V * Item.FrontV).GetSafeNormal();
            const PWArt::FPiece Piece = PWArt::PlacePieceAt(Item.Piece, Frame.Pt(Item.U, Item.V, HomeFloorW + Item.H), Front);
            if (Piece.IsSet() && Item.MinRank <= 0 && Item.MaxRank >= 4)
            {
                Pieces.Add(Piece);
            }
        }
    };
    Collect(FamilyDressItems(), FamilyHomeFrame());
    Collect(CareDressItems(), CareHomeFrame());
    TArray<const PWArt::FPiece*> Wanted;
    for (const PWArt::FPiece& Piece : Pieces)
    {
        Wanted.Add(&Piece);
    }
    AddPieceMeshes(*this, Wanted);
    BuildRanks();
    BuildClocks();

    // Fan blades, one component each so that they can turn. Each starts at its own angle and turns at a slightly different speed.
    if (UStaticMesh* const Mesh = PWArt::Piece(FName(TEXT("kit.home.ceiling_fan_blades"))))
    {
        const auto Hang = [this, Mesh](const TArray<FHomeFanSpec>& Fans, const FLaneFrame& Frame)
        {
            for (const FHomeFanSpec& Fan : Fans)
            {
                UStaticMeshComponent* const Blade = NewObject<UStaticMeshComponent>(this);
                Blade->SetMobility(EComponentMobility::Movable);
                Blade->SetStaticMesh(Mesh);
                Blade->SetCollisionEnabled(ECollisionEnabled::NoCollision);
                Blade->SetCanEverAffectNavigation(false);
                Blade->SetCastShadow(false); // a turning shadow would have every light of the room drawn again in every frame
                Blade->SetAffectDistanceFieldLighting(false);
                Blade->SetAffectDynamicIndirectLighting(false);
                Blade->SetupAttachment(GetRootComponent());
                Blade->SetWorldLocationAndRotation(Frame.Pt(Fan.U, Fan.V, HomeCeilingW), FRotator(0.0, 37.0 * Blades.Num(), 0.0));
                Blade->RegisterComponent();
                Blades.Add(Blade);
            }
        };
        Hang(HomeFanSpecs(), FamilyHomeFrame());
        Hang(CareFanSpecs(), CareHomeFrame());
    }

    // The ceiling lamps the lane has already hung in these two homes.
    TArray<FVector> Known;
    for (const FHomeLightSpec& Spec : HomeLightSpecs())
    {
        Known.Add(FamilyHomeFrame().Pt(Spec.U, Spec.V, 0.0));
    }
    for (const FHomeLightSpec& Spec : CareLightSpecs())
    {
        Known.Add(CareHomeFrame().Pt(Spec.U, Spec.V, 0.0));
    }
    for (TActorIterator<APointLight> It(World); It; ++It)
    {
        UPointLightComponent* const Lamp = Cast<UPointLightComponent>(It->GetLightComponent());
        const FVector At = It->GetActorLocation();
        if (Lamp != nullptr && At.Z > GroundZ && At.Z < GroundZ + StoreyHeight &&
            Known.ContainsByPredicate([&At](const FVector& Spot) { return FVector::DistSquared2D(Spot, At) < 1.0; }))
        {
            Lamps.Add(Lamp);
            LampLumens.Add(Lamp->Intensity);
            // A bedroom has its window: its lamp is out by day. The kitchen, washroom and entries keep a quarter of theirs.
            LampByDay.Add(BedroomLamp(At) ? 0.0f : 0.25f);
            Lamp->SetSourceRadius(9.0f);
            Lamp->MaxDrawDistance = HdLightsSeenWithin;
            Lamp->MaxDistanceFadeRange = 300.0f;
        }
    }

    // The little square lamps on the bedroom walls: lit from dusk.
    AddSmallLamp(FamilyHomeFrame().Pt(350.0, 780.0, HomeFloorW + 190.0), 240.0f, 330.0f, 0);
    AddSmallLamp(CareHomeFrame().Pt(355.0, 851.0, HomeFloorW + 189.0), 240.0f, 330.0f, 0);
    // The desk lamp of the children's home, the lamps over the street doors, and what better-off homes hang up.
    AddSmallLamp(CareHomeFrame().Pt(66.0, 338.0, HomeFloorW + 98.0), 160.0f, 190.0f, 0);
    AddSmallLamp(FamilyHomeFrame().Pt(700.0, -24.0, 246.0), 380.0f, 420.0f, 0);
    AddSmallLamp(CareHomeFrame().Pt(309.0, -24.0, 229.0), 380.0f, 420.0f, 0);
    AddSmallLamp(FamilyHomeFrame().Pt(360.0, 85.0, HomeFloorW + 184.0), 320.0f, 340.0f, 3);
    AddSmallLamp(FamilyHomeFrame().Pt(58.0, 102.0, HomeFloorW + 188.0), 150.0f, 260.0f, 4);
    AddSmallLamp(FamilyHomeFrame().Pt(58.0, 268.0, HomeFloorW + 188.0), 150.0f, 260.0f, 4);

    // The bedroom windows look north, where the sun itself never comes in; their morning light is what the pale house fronts
    // across the court send back. One narrow shadowed light for each window, so the frame, the grille and the curtain draw it.
    for (const FHdWindow& Window : HdWindows)
    {
        const FLaneFrame Frame = Window.bCare ? CareHomeFrame() : FamilyHomeFrame();
        const FVector Middle = Frame.Pt(Window.U, HdWindowV, HomeFloorW + HdWindowMid);
        const FVector Aim = Frame.Pt(Window.AimU, Window.AimV, HomeFloorW + 40.0);
        const FVector Way = (Aim - Middle).GetSafeNormal();
        USpotLightComponent* const Beam = NewObject<USpotLightComponent>(this);
        Beam->SetMobility(EComponentMobility::Movable);
        Beam->SetupAttachment(GetRootComponent());
        Beam->SetWorldLocationAndRotation(Middle - Way * HdSunReach, Way.Rotation());
        Beam->IntensityUnits = ELightUnits::Candelas;
        Beam->SetIntensity(0.0f);
        Beam->SetLightColor(FLinearColor(1.0f, 0.86f, 0.66f));
        Beam->SetAttenuationRadius(static_cast<float>(HdSunReach + 520.0));
        Beam->SetInnerConeAngle(8.5f);
        Beam->SetOuterConeAngle(11.5f);
        Beam->SetSourceRadius(2.5f);
        Beam->SetCastShadows(true);
        Beam->MaxDrawDistance = HdLightsSeenWithin;
        Beam->MaxDistanceFadeRange = 300.0f;
        Beam->SetVisibility(false);
        Beam->RegisterComponent();
        WindowSun.Add(Beam);
    }
    for (const FHdOpening& Opening : HdOpenings)
    {
        const FLaneFrame Frame = Opening.bCare ? CareHomeFrame() : FamilyHomeFrame();
        URectLightComponent* const Panel = NewObject<URectLightComponent>(this);
        Panel->SetMobility(EComponentMobility::Movable);
        Panel->SetupAttachment(GetRootComponent());
        const FVector Way = (Frame.V * Opening.Into - FVector::UpVector * 0.12).GetSafeNormal();
        Panel->SetWorldLocationAndRotation(Frame.Pt(Opening.U, Opening.V, HomeFloorW + Opening.Mid), Way.Rotation());
        Panel->IntensityUnits = ELightUnits::Lumens;
        Panel->SetIntensity(0.0f);
        Panel->SetLightColor(FLinearColor(0.93f, 0.97f, 1.0f));
        Panel->SetAttenuationRadius(720.0f);
        Panel->SetSourceWidth(Opening.Wide);
        Panel->SetSourceHeight(Opening.Tall);
        Panel->SetBarnDoorAngle(88.0f);
        Panel->SetBarnDoorLength(1.0f);
        Panel->SetSpecularScale(0.35f);
        Panel->SetCastShadows(true);
        Panel->MaxDrawDistance = 850.0f; // their soft shadows are the dear part of the picture: only the rooms about the player have them
        Panel->MaxDistanceFadeRange = 200.0f;
        Panel->SetVisibility(false);
        Panel->RegisterComponent();
        WindowSky.Add(Panel);
    }

    Indoors = NewObject<UPostProcessComponent>(this);
    Indoors->SetupAttachment(GetRootComponent());
    Indoors->bUnbound = true;
    Indoors->bEnabled = false;
    Indoors->BlendWeight = 0.0f;
    Indoors->Priority = 5.0f; // over the sky's own volume
    FPostProcessSettings& Eye = Indoors->Settings;
    Eye.bOverride_AutoExposureMinBrightness = true;
    Eye.bOverride_AutoExposureMaxBrightness = true;
    Eye.bOverride_LumenSkylightLeaking = true;
    Eye.bOverride_LumenSkylightLeakingTint = true;
    Eye.LumenSkylightLeakingTint = FLinearColor(1.0f, 0.96f, 0.90f); // sky light that has already met a pale wall
    Eye.bOverride_LumenFullSkylightLeakingDistance = true;
    Eye.LumenFullSkylightLeakingDistance = 90.0f; // these are small rooms
    Eye.bOverride_LocalExposureShadowContrastScale = true;
    Eye.LocalExposureShadowContrastScale = 0.72f;
    Eye.bOverride_LocalExposureHighlightContrastScale = true;
    Eye.LocalExposureHighlightContrastScale = 0.62f; // the court stays readable through the window
    Indoors->RegisterComponent();
    Light(30.0);
}

void APWHomeDressing::AddSmallLamp(const FVector& Spot, const float Lumens, const float Radius, const int32 MinRank)
{
    UPointLightComponent* const Lamp = NewObject<UPointLightComponent>(this);
    Lamp->SetMobility(EComponentMobility::Movable);
    Lamp->SetupAttachment(GetRootComponent());
    Lamp->SetWorldLocation(Spot);
    Lamp->IntensityUnits = ELightUnits::Lumens;
    Lamp->SetIntensity(0.0f);
    Lamp->SetLightColor(FLinearColor(1.0f, 0.76f, 0.50f));
    Lamp->SetAttenuationRadius(Radius);
    Lamp->SetSourceRadius(7.0f);
    Lamp->SetCastShadows(false); // it hangs in front of its own case, and is too weak to be seen through a wall
    Lamp->MaxDrawDistance = 1100.0f;
    Lamp->MaxDistanceFadeRange = 200.0f;
    Lamp->SetVisibility(false);
    Lamp->RegisterComponent();
    WallLamps.Add(Lamp);
    WallLampLumens.Add(Lumens);
    WallLampMinRank.Add(MinRank);
}

void APWHomeDressing::BuildRanks()
{
    const PWLane::FLaneFrame Frame = PWLane::FamilyHomeFrame();
    TMap<FIntPoint, TArray<PWArt::FPiece>> Sets;
    for (const PWLane::FHomeDressItem& Item : PWLane::FamilyDressItems())
    {
        const FVector Front = (Frame.U * Item.FrontU + Frame.V * Item.FrontV).GetSafeNormal();
        const PWArt::FPiece Piece = PWArt::PlacePieceAt(Item.Piece, Frame.Pt(Item.U, Item.V, PWLane::HomeFloorW + Item.H), Front);
        if (Piece.IsSet() && (Item.MinRank > 0 || Item.MaxRank < 4))
        {
            Sets.FindOrAdd(FIntPoint(Item.MinRank, Item.MaxRank)).Add(Piece);
        }
    }
    for (const TPair<FIntPoint, TArray<PWArt::FPiece>>& Set : Sets)
    {
        FActorSpawnParameters Params;
        Params.Owner = this;
        Params.ObjectFlags |= RF_Transient;
        Params.SpawnCollisionHandlingOverride = ESpawnActorCollisionHandlingMethod::AlwaysSpawn;
        AActor* const Holder = GetWorld()->SpawnActor<AActor>(FVector::ZeroVector, FRotator::ZeroRotator, Params);
        if (Holder == nullptr)
        {
            continue;
        }
        USceneComponent* const Root = NewObject<USceneComponent>(Holder, TEXT("Root"));
        Holder->SetRootComponent(Root);
        Root->RegisterComponent();
        TArray<const PWArt::FPiece*> Wanted;
        for (const PWArt::FPiece& Piece : Set.Value)
        {
            Wanted.Add(&Piece);
        }
        PWLane::AddPieceMeshes(*Holder, Wanted);
        Holder->SetActorHiddenInGame(true);
        RankSets.Add(Holder);
        RankSpans.Add(Set.Key);
    }
    ShowRank(LivedRank());
}

void APWHomeDressing::ShowRank(const int32 Rank)
{
    ShownRank = FMath::Clamp(Rank, 1, 4); // rank 0 grew up in the children's home; the house next door then shows its plainest dress
    for (int32 I = 0; I < RankSets.Num(); ++I)
    {
        if (AActor* const Set = RankSets[I])
        {
            Set->SetActorHiddenInGame(ShownRank < RankSpans[I].X || ShownRank > RankSpans[I].Y);
        }
    }
    if (ShownElevation > -999.0)
    {
        Light(ShownElevation);
    }
}

int32 APWHomeDressing::LivedRank() const
{
    if (const int32 Asked = CVarHdHomeTier.GetValueOnGameThread(); Asked > 0)
    {
        return FMath::Clamp(Asked, 1, 4);
    }
    const UWorld* const World = GetWorld();
    const UPWLaneLifeSubsystem* const Life = World != nullptr ? World->GetSubsystem<UPWLaneLifeSubsystem>() : nullptr;
    return Life != nullptr ? FMath::Clamp(static_cast<int32>(Life->GetWorldState().Commerce.Funding.HouseholdResourcesRank), 1, 4) : 1;
}

FVector2D APWHomeDressing::ClockHands(const int32 MinuteOfDay)
{
    return FVector2D(0.5 * (MinuteOfDay % 720), 6.0 * (MinuteOfDay % 60));
}

void APWHomeDressing::BuildClocks()
{
    UStaticMesh* const Hour = PWArt::Piece(FName(TEXT("kit.homeroom.clock_hour")));
    UStaticMesh* const Minute = PWArt::Piece(FName(TEXT("kit.homeroom.clock_minute")));
    if (Hour == nullptr || Minute == nullptr)
    {
        return;
    }
    for (const PWLane::FHomeClockSpot& Spot : PWLane::HomeClockSpots())
    {
        const FQuat Rest = FRotationMatrix::MakeFromYZ(Spot.Front, FVector::UpVector).ToQuat(); // a piece's front is the mesh's +Y
        for (UStaticMesh* const Mesh : {Hour, Minute})
        {
            UStaticMeshComponent* const Hand = NewObject<UStaticMeshComponent>(this);
            Hand->SetMobility(EComponentMobility::Movable);
            Hand->SetStaticMesh(Mesh);
            Hand->SetCollisionEnabled(ECollisionEnabled::NoCollision);
            Hand->SetCanEverAffectNavigation(false);
            Hand->SetCastShadow(false);
            Hand->SetupAttachment(GetRootComponent());
            Hand->SetWorldLocationAndRotation(Spot.At, Rest);
            Hand->RegisterComponent();
            (Mesh == Hour ? HourHands : MinuteHands).Add(Hand);
        }
        HandRest.Add(Rest);
    }
}

float APWHomeDressing::IndoorShare(const FVector& Eye)
{
    float Share = 0.0f;
    for (const bool bCare : {false, true})
    {
        const PWLane::FLaneFrame Frame = bCare ? PWLane::CareHomeFrame() : PWLane::FamilyHomeFrame();
        const FBox Room = Frame.Env(12.0, bCare ? 1088.0 : 988.0, 12.0, 888.0, PWLane::HomeFloorW, PWLane::HomeCeilingW);
        Share = FMath::Max(Share, 1.0f - static_cast<float>(FMath::Sqrt(Room.ComputeSquaredDistanceToPoint(Eye)) / 50.0));
    }
    return FMath::Max(0.0f, Share);
}

void APWHomeDressing::Light(const double SunElevation)
{
    ShownElevation = SunElevation;
    const double Day = DayShare(SunElevation);
    // Nobody leaves the lamps burning at full by day; what is left looks whiter beside the window.
    const FLinearColor Night(1.0f, 0.86f, 0.69f); // a warm white, so that green plaster stays green in the evening
    const FLinearColor ByDay(1.0f, 0.86f, 0.70f);
    for (int32 I = 0; I < Lamps.Num(); ++I)
    {
        if (UPointLightComponent* const Lamp = Lamps[I])
        {
            Lamp->SetIntensity(LampLumens[I] * static_cast<float>(FMath::Lerp(1.0, static_cast<double>(LampByDay[I]), Day)));
            Lamp->SetVisibility(LampByDay[I] > 0.0f || Day < 0.99);
            Lamp->SetLightColor(FMath::Lerp(Night, ByDay, static_cast<float>(Day)));
        }
    }
    for (int32 I = 0; I < WallLamps.Num(); ++I)
    {
        if (UPointLightComponent* const Lamp = WallLamps[I])
        {
            Lamp->SetIntensity(WallLampLumens[I] * static_cast<float>(1.0 - Day));
            Lamp->SetVisibility(Day < 0.99 && ShownRank >= WallLampMinRank[I]);
        }
    }
    for (int32 I = 0; I < WindowSky.Num(); ++I)
    {
        if (URectLightComponent* const Panel = WindowSky[I])
        {
            Panel->SetIntensity(HdOpenings[I].Lumens * static_cast<float>(Day));
        }
    }
    if (Indoors != nullptr)
    {
        FPostProcessSettings& Eye = Indoors->Settings;
        Eye.AutoExposureMinBrightness = static_cast<float>(FMath::Lerp(5.2, 10.0, Day));
        Eye.AutoExposureMaxBrightness = static_cast<float>(FMath::Lerp(6.6, 10.9, Day));
        Eye.LumenSkylightLeaking = static_cast<float>(FMath::Lerp(0.0, 0.034, Day));
    }
    // The court's fronts catch the sun once it is over the roofs; at noon it stands too high to be thrown indoors.
    const double Sun = FMath::SmoothStep(8.0, 24.0, SunElevation) * (1.0 - 0.8 * FMath::SmoothStep(48.0, 70.0, SunElevation));
    for (USpotLightComponent* const Beam : WindowSun)
    {
        if (Beam != nullptr)
        {
            Beam->SetIntensity(HdSunCandela * static_cast<float>(Sun));
        }
    }
}

void APWHomeDressing::Tick(const float DeltaSeconds)
{
    Super::Tick(DeltaSeconds);
    const UWorld* const World = GetWorld();
    if (World == nullptr)
    {
        return;
    }
    if (const UPWSkySubsystem* const Sky = World->GetSubsystem<UPWSkySubsystem>())
    {
        const double Elevation = Sky->GetSunElevation();
        if (FMath::Abs(Elevation - ShownElevation) > 0.2)
        {
            Light(Elevation);
        }
    }
    if (const int32 Rank = LivedRank(); Rank != ShownRank)
    {
        ShowRank(Rank);
    }
    const UPWLaneLifeSubsystem* const Life = World->GetSubsystem<UPWLaneLifeSubsystem>();
    if (const int32 Minute = Life != nullptr ? Life->GetMinuteOfDay() : ShownMinute; Minute != ShownMinute)
    {
        ShownMinute = Minute;
        const FVector2D Hands = ClockHands(Minute);
        for (int32 I = 0; I < HourHands.Num(); ++I)
        {
            // The dial looks along the mesh's +Y; seen from there, twelve to three is a turn about it.
            HourHands[I]->SetWorldRotation(HandRest[I] * FQuat(FVector(0.0, 1.0, 0.0), FMath::DegreesToRadians(Hands.X)));
            MinuteHands[I]->SetWorldRotation(HandRest[I] * FQuat(FVector(0.0, 1.0, 0.0), FMath::DegreesToRadians(Hands.Y)));
        }
    }
    const APlayerController* const Player = World->GetFirstPlayerController();
    const APawn* const Pawn = Player != nullptr ? Player->GetPawn() : nullptr;
    if (Player != nullptr && Indoors != nullptr)
    {
        FVector Eye;
        FRotator Turn;
        Player->GetPlayerViewPoint(Eye, Turn);
        const float Share = IndoorShare(Eye);
        Indoors->BlendWeight = Share;
        Indoors->bEnabled = Share > 0.0f;
        // Soft shadows are the dear part of the picture: only the windows of the half of the home one is in cast them. The two halves
        // meet at the partition behind the front rooms, whose doors are mostly shut.
        for (int32 I = 0; I < WindowSky.Num(); ++I)
        {
            const PWLane::FLaneFrame Frame = HdOpenings[I].bCare ? PWLane::CareHomeFrame() : PWLane::FamilyHomeFrame();
            const double Partition = HdOpenings[I].bCare ? PWLane::CareLayout::AcrossV : PWLane::HomeAcrossPartitionV;
            const double U = FVector::DotProduct(Eye - Frame.Origin, Frame.U);
            const double V = FVector::DotProduct(Eye - Frame.Origin, Frame.V);
            const bool bHere = U > -40.0 && U < (HdOpenings[I].bCare ? 1140.0 : 1040.0) && (V > Partition) == (HdOpenings[I].Into < 0.0);
            if (URectLightComponent* const Panel = WindowSky[I]; Panel != nullptr && Panel->GetVisibleFlag() != (bHere && Panel->Intensity > 1.0f))
            {
                Panel->SetVisibility(!Panel->GetVisibleFlag());
            }
        }
        for (int32 I = 0; I < WindowSun.Num(); ++I)
        {
            const FVector Window = (HdWindows[I].bCare ? PWLane::CareHomeFrame() : PWLane::FamilyHomeFrame()).Pt(HdWindows[I].U, HdWindowV, 0.0);
            const bool bNear = FVector::DistSquared2D(Eye, Window) < FMath::Square(650.0);
            if (USpotLightComponent* const Beam = WindowSun[I]; Beam != nullptr && Beam->GetVisibleFlag() != (bNear && Beam->Intensity > 1.0f))
            {
                Beam->SetVisibility(!Beam->GetVisibleFlag());
            }
        }
    }
    if (Pawn == nullptr)
    {
        return;
    }
    for (int32 I = 0; I < Blades.Num(); ++I)
    {
        UStaticMeshComponent* const Blade = Blades[I];
        if (Blade != nullptr && FVector::DistSquared(Blade->GetComponentLocation(), Pawn->GetActorLocation()) < FMath::Square(HdFanSeenWithin))
        {
            Blade->AddLocalRotation(FRotator(0.0, -HdFanDegreesPerSecond * (1.0 + 0.03 * (I % 3)) * DeltaSeconds, 0.0));
        }
    }
}
