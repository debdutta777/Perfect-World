#include "PerfectWorldCampusDevices.h"

#include "Components/BoxComponent.h"
#include "Components/StaticMeshComponent.h"
#include "Engine/StaticMesh.h"
#include "Engine/World.h"
#include "GameFramework/Pawn.h"
#include "GameFramework/PlayerController.h"
#include "InputCoreTypes.h"
#include "PerfectWorldInteractionComponent.h"

#define LOCTEXT_NAMESPACE "PerfectWorldCampus"

DEFINE_LOG_CATEGORY_STATIC(LogPWCampus, Log, All);

namespace PWCampus
{
constexpr double RideFast = 380.0;  // centimetres a second
constexpr double RidePull = 260.0;  // and a second again: soft for a standing body

EMove KindOf(const FString& Name)
{
    return Name == TEXT("circle") ? EMove::Circle : Name == TEXT("line") ? EMove::Line : Name == TEXT("bob") ? EMove::Bob : EMove::Spin;
}

FTransform PlaceAt(const FTransform& Home, const FMove& Move, const double Seconds)
{
    const double Yaw = Home.Rotator().Yaw;
    FVector At = Home.GetLocation();
    FQuat Turn = Home.GetRotation();
    const double Breath = Move.Kind == EMove::Bob ? FMath::Max(0.5, Move.Speed * 2.0) : 7.0;
    At.Z += Move.Lift * FMath::Sin(UE_DOUBLE_TWO_PI * Seconds / Breath + Move.Phase);
    if (Move.Kind == EMove::Spin)
    {
        // The axis leans and goes slowly round, and the thing turns on it.
        const double Angle = FMath::Fmod(Move.Speed * Seconds, 720.0);
        const FQuat Lean = FRotator(Move.Tilt.X, 0.0, Move.Tilt.Y).Quaternion();
        Turn = FRotator(0.0, Yaw + Angle * 0.5, 0.0).Quaternion() * Lean * FRotator(0.0, Angle * 0.5, 0.0).Quaternion();
    }
    else if (Move.Kind == EMove::Circle && Move.Radius > 1.0)
    {
        const double Angle = Move.Phase + Move.Speed * Seconds / Move.Radius;
        At += FVector(FMath::Cos(Angle), FMath::Sin(Angle), 0.0) * Move.Radius;
        Turn = FRotator(0.0, FMath::RadiansToDegrees(Angle) + 90.0, 0.0).Quaternion();
    }
    else if (Move.Kind == EMove::Line && Move.Radius > 1.0)
    {
        const double Whole = Move.Radius * 2.0;
        At += Turn.GetForwardVector() * (FMath::Fmod(Move.Phase * Whole + Move.Speed * Seconds, Whole) - Move.Radius);
    }
    return FTransform(Turn, At, Home.GetScale3D());
}

double Ride(const double Now, const double Goal, double& Velocity, const double DeltaSeconds)
{
    const double Left = Goal - Now;
    const double Want = FMath::Sign(Left) * FMath::Min(RideFast, FMath::Sqrt(2.0 * RidePull * FMath::Abs(Left)));
    Velocity = FMath::FInterpConstantTo(Velocity, Want, DeltaSeconds, FMath::Abs(Want) < FMath::Abs(Velocity) ? RidePull * 2.0 : RidePull);
    const double Step = Velocity * DeltaSeconds;
    if (FMath::Abs(Left) < 0.4 || (Step * Left > 0.0 && FMath::Abs(Step) >= FMath::Abs(Left)))
    {
        Velocity = 0.0;
        return Goal;
    }
    return Now + Step;
}

int32 NearestStop(const TArray<double>& Stops, const double Z)
{
    int32 Best = INDEX_NONE;
    for (int32 I = 0; I < Stops.Num(); ++I)
    {
        if (Best == INDEX_NONE || FMath::Abs(Stops[I] - Z) < FMath::Abs(Stops[Best] - Z))
        {
            Best = I;
        }
    }
    return Best;
}
} // namespace PWCampus

namespace
{
UStaticMeshComponent* CampusPiece(AActor& Owner, USceneComponent& Parent, UStaticMesh* const Mesh)
{
    UStaticMeshComponent* const Piece = NewObject<UStaticMeshComponent>(&Owner);
    Piece->SetupAttachment(&Parent);
    Piece->SetMobility(EComponentMobility::Movable);
    Piece->SetStaticMesh(Mesh);
    Piece->SetCollisionEnabled(ECollisionEnabled::NoCollision);
    Piece->bAffectDistanceFieldLighting = false; // what moves leaves no ghost in the light that is measured slowly
    Piece->RegisterComponent();
    return Piece;
}

UBoxComponent* CampusBox(AActor& Owner, USceneComponent& Parent, const FVector& Half, const FVector& At, const FRotator& Turn)
{
    UBoxComponent* const Box = NewObject<UBoxComponent>(&Owner);
    Box->SetupAttachment(&Parent);
    Box->SetMobility(EComponentMobility::Movable);
    Box->InitBoxExtent(Half);
    Box->SetRelativeLocationAndRotation(At, Turn);
    Box->SetCollisionEnabled(ECollisionEnabled::QueryAndPhysics);
    Box->SetCollisionObjectType(ECC_WorldDynamic);
    Box->SetCollisionResponseToAllChannels(ECR_Ignore);
    Box->SetCollisionResponseToChannel(ECC_Pawn, ECR_Block);
    Box->SetCanEverAffectNavigation(false);
    Box->RegisterComponent();
    return Box;
}
} // namespace

APWCampusMover::APWCampusMover()
{
    PrimaryActorTick.bCanEverTick = true;
    PrimaryActorTick.TickGroup = TG_PrePhysics;
    SetRootComponent(CreateDefaultSubobject<USceneComponent>(TEXT("Root")));
    GetRootComponent()->SetMobility(EComponentMobility::Movable);
}

void APWCampusMover::BeginPlay()
{
    Super::BeginPlay();
    Home = GetActorTransform();
    Move = {PWCampus::KindOf(Kind), Radius, Speed, Lift, Phase, Tilt};
    FBox Size(ForceInit);
    for (UStaticMesh* const Mesh : Art)
    {
        if (Mesh != nullptr)
        {
            UStaticMeshComponent* const Piece = CampusPiece(*this, *GetRootComponent(), Mesh);
            if (SeenCm > 0.0)
            {
                Piece->SetCullDistance(static_cast<float>(SeenCm));
            }
            Size += Mesh->GetBoundingBox();
        }
    }
    if (bSolid && Size.IsValid)
    {
        // A box a little smaller than the tile: two of them never catch a foot between them.
        const FVector Half = Size.GetExtent() * FVector(0.86, 0.86, 1.0);
        Body = CampusBox(*this, *GetRootComponent(), Half, Size.GetCenter(), FRotator::ZeroRotator);
    }
}

void APWCampusMover::Tick(const float DeltaSeconds)
{
    Super::Tick(DeltaSeconds);
    SetActorTransform(PWCampus::PlaceAt(Home, Move, GetWorld()->GetTimeSeconds()));
}

APWCampusLift::APWCampusLift()
{
    PrimaryActorTick.bCanEverTick = true;
    PrimaryActorTick.TickGroup = TG_PrePhysics; // before the rider's own step
    SetRootComponent(CreateDefaultSubobject<USceneComponent>(TEXT("Root")));
    GetRootComponent()->SetMobility(EComponentMobility::Movable);
}

void APWCampusLift::BeginPlay()
{
    Super::BeginPlay();
    if (Stops.Num() < 2)
    {
        UE_LOG(LogPWCampus, Warning, TEXT("CAMPUS %s has no floors"), *GetName());
        SetActorTickEnabled(false);
        return;
    }
    Goal = FMath::Clamp(Start, 0, Stops.Num() - 1);
    const FVector Middle(GetActorLocation().X, GetActorLocation().Y, 0.0);
    SetActorLocationAndRotation(FVector::ZeroVector, FRotator::ZeroRotator);
    Disc = NewObject<USceneComponent>(this);
    Disc->SetupAttachment(GetRootComponent());
    Disc->SetMobility(EComponentMobility::Movable);
    Disc->SetRelativeLocation(Middle + FVector(0.0, 0.0, Stops[Goal]));
    Disc->RegisterComponent();
    for (UStaticMesh* const Mesh : Art)
    {
        if (Mesh != nullptr)
        {
            CampusPiece(*this, *Disc, Mesh);
        }
    }
    // The floor one stands on: three crossed boxes are a round plate.
    for (int32 I = 0; I < 3; ++I)
    {
        CampusBox(*this, *Disc, FVector(Radius * 0.97, Radius * 0.56, 12.0), FVector(0.0, 0.0, -12.0), FRotator(0.0, 60.0 * I, 0.0));
    }
    // The rim: twelve panes, two and a half metres high; those before the gate open at a floor.
    const double ToGate = FMath::RadiansToDegrees(FMath::Atan2(Gate.Y - Middle.Y, Gate.X - Middle.X));
    for (int32 I = 0; I < 12; ++I)
    {
        const double Angle = ToGate + 15.0 + 30.0 * I;
        const FVector Out = FRotator(0.0, Angle, 0.0).Vector();
        UBoxComponent* const Pane = CampusBox(*this, *Disc, FVector(4.0, Radius * 0.28, 130.0), Out * (Radius + 2.0) + FVector(0.0, 0.0, 130.0), FRotator(0.0, Angle, 0.0));
        if (I == 0 || I == 11)
        {
            Mouth.Add(Pane);
        }
    }
    UStaticMesh* const Sheet = LoadObject<UStaticMesh>(nullptr, TEXT("/Engine/BasicShapes/Plane.Plane"));
    for (const double Z : Stops)
    {
        // A hand's breadth on the building's side of the edge, so that a closed gate never touches the disc. The gate looks from the disc to the building.
        const FRotator Face(0.0, ToGate - 90.0, 0.0);
        const FVector At = FVector(Gate.X, Gate.Y, Z) + Face.RotateVector(FVector(0.0, 14.0, 0.0));
        Gates.Add(CampusBox(*this, *GetRootComponent(), FVector(GateWide * 0.5 + 10.0, 5.0, 130.0), At + FVector(0.0, 0.0, 130.0), Face));
        if (Field != nullptr && Sheet != nullptr)
        {
            UStaticMeshComponent* const Curtain = CampusPiece(*this, *GetRootComponent(), Sheet);
            Curtain->SetMaterial(0, Field);
            Curtain->SetCastShadow(false);
            Curtain->SetCullDistance(6000.0f);
            Curtain->SetRelativeTransform(FTransform(FRotator(0.0, ToGate - 90.0, 90.0), At + FVector(0.0, 0.0, 62.0), FVector(GateWide * 0.01, 1.12, 1.0)));
            Curtains.Add(Curtain);
        }
    }
    OpenAt = Goal;
    ShutGates();
    UE_LOG(LogPWCampus, Display, TEXT("CAMPUS lift %s ready: %d floors, disc at %d"), *GetName(), Stops.Num(), Goal);
}

void APWCampusLift::ShutGates()
{
    for (int32 I = 0; I < Gates.Num(); ++I)
    {
        const bool bShut = I != OpenAt;
        Gates[I]->SetCollisionEnabled(bShut ? ECollisionEnabled::QueryAndPhysics : ECollisionEnabled::NoCollision);
        if (Curtains.IsValidIndex(I))
        {
            Curtains[I]->SetVisibility(bShut);
        }
    }
    for (UBoxComponent* const Pane : Mouth)
    {
        Pane->SetCollisionEnabled(OpenAt == INDEX_NONE ? ECollisionEnabled::QueryAndPhysics : ECollisionEnabled::NoCollision);
    }
}

bool APWCampusLift::IsAboard(const APawn& Pawn) const
{
    if (Disc == nullptr)
    {
        return false;
    }
    const FVector To = Pawn.GetActorLocation() - Disc->GetComponentLocation();
    return To.SizeSquared2D() < FMath::Square(Radius) && To.Z > 0.0 && To.Z < 260.0;
}

const APawn* APWCampusLift::Rider() const
{
    const APlayerController* const Player = GetWorld() != nullptr ? GetWorld()->GetFirstPlayerController() : nullptr;
    return Player != nullptr ? Player->GetPawn() : nullptr;
}

int32 APWCampusLift::GetStop() const
{
    return Disc != nullptr ? PWCampus::NearestStop(Stops, Disc->GetComponentLocation().Z) : INDEX_NONE;
}

void APWCampusLift::SendTo(const int32 Stop)
{
    if (Stops.IsValidIndex(Stop) && Stop != Goal)
    {
        Goal = Stop;
        OpenAt = INDEX_NONE;
        ShutGates();
    }
}

namespace
{
/** The way a rider asks for: down when he looks down, or when there is no floor above. */
int32 NextFloor(const APawn& By, const int32 From, const int32 Count)
{
    const double Pitch = FRotator::NormalizeAxis(By.GetControlRotation().Pitch);
    return Pitch < -28.0 ? (From > 0 ? From - 1 : From + 1) : From < Count - 1 ? From + 1 : From - 1;
}

FText FloorName(const int32 Stop, const int32 Count, const FString& Top)
{
    return Stop == 0 ? LOCTEXT("Ground", "the ground") : Stop == Count - 1 && !Top.IsEmpty() ? FText::FromString(Top) : FText::Format(LOCTEXT("Floor", "floor {0}"), Stop);
}
} // namespace

FText APWCampusLift::GetInteractionVerb(const APawn* const By) const
{
    if (By == nullptr || Disc == nullptr)
    {
        return FText::GetEmpty();
    }
    if (IsAboard(*By))
    {
        const int32 Next = NextFloor(*By, Goal, Stops.Num());
        return FText::Format(Next > Goal ? LOCTEXT("Up", "Ride up to {0}") : LOCTEXT("Down", "Ride down to {0}"), FloorName(Next, Stops.Num(), TopName));
    }
    const int32 Here = PWCampus::NearestStop(Stops, By->GetActorLocation().Z - 90.0);
    return Here == Goal ? FText::GetEmpty() : LOCTEXT("Call", "Call the lift disc");
}

FVector APWCampusLift::GetInteractionPoint() const
{
    const APawn* const Pawn = Rider();
    if (Pawn == nullptr || Disc == nullptr)
    {
        return GetActorLocation();
    }
    if (IsAboard(*Pawn))
    {
        // Anywhere one looks while standing on the disc.
        return Pawn->GetPawnViewLocation() + Pawn->GetControlRotation().Vector() * 90.0;
    }
    const int32 Here = PWCampus::NearestStop(Stops, Pawn->GetActorLocation().Z - 90.0);
    return FVector(Gate, Stops[Here] + 120.0);
}

void APWCampusLift::Interact(APawn* const By)
{
    if (By == nullptr || Disc == nullptr)
    {
        return;
    }
    UPWInteractionComponent* const Words = By->FindComponentByClass<UPWInteractionComponent>();
    if (IsAboard(*By))
    {
        SendTo(NextFloor(*By, Goal, Stops.Num()));
        if (Words != nullptr)
        {
            Words->ShowNotice(FText::Format(LOCTEXT("Riding", "The disc goes to {0}. E again: one floor farther. Look down and press E: down. Number keys 0 to {1}: choose a floor."), FloorName(Goal, Stops.Num(), TopName), Stops.Num() - 1));
        }
        return;
    }
    SendTo(PWCampus::NearestStop(Stops, By->GetActorLocation().Z - 90.0));
    if (Words != nullptr)
    {
        Words->ShowNotice(LOCTEXT("Coming", "The disc is on its way. The field opens when it is here."));
    }
}

void APWCampusLift::Tick(const float DeltaSeconds)
{
    Super::Tick(DeltaSeconds);
    if (Disc == nullptr)
    {
        return;
    }
    if (const APawn* const Pawn = Rider(); Pawn != nullptr && IsAboard(*Pawn))
    {
        static const FKey Digits[] = {EKeys::Zero, EKeys::One, EKeys::Two, EKeys::Three, EKeys::Four, EKeys::Five, EKeys::Six, EKeys::Seven, EKeys::Eight, EKeys::Nine};
        const APlayerController* const Player = GetWorld()->GetFirstPlayerController();
        for (int32 I = 0; I < UE_ARRAY_COUNT(Digits) && I < Stops.Num(); ++I)
        {
            if (Player->WasInputKeyJustPressed(Digits[I]))
            {
                SendTo(I);
            }
        }
    }
    const FVector At = Disc->GetComponentLocation();
    if (OpenAt == INDEX_NONE)
    {
        const double Z = PWCampus::Ride(At.Z, Stops[Goal], Velocity, FMath::Min(DeltaSeconds, 0.05f));
        Disc->SetWorldLocation(FVector(At.X, At.Y, Z));
        if (Z == Stops[Goal])
        {
            OpenAt = Goal;
            ShutGates();
        }
    }
}

#undef LOCTEXT_NAMESPACE
