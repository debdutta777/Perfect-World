#include "PerfectWorldPlaceLife.h"

#include "Components/BoxComponent.h"
#include "Components/CapsuleComponent.h"
#include "Components/SkeletalMeshComponent.h"
#include "Components/SpotLightComponent.h"
#include "Components/StaticMeshComponent.h"
#include "Engine/SkeletalMesh.h"
#include "Engine/StaticMesh.h"
#include "Engine/World.h"
#include "GameFramework/PlayerController.h"
#include "HAL/IConsoleManager.h"
#include "PerfectWorldPersonAnim.h"
#include "PerfectWorldPlaceMood.h"
#include "PerfectWorldPlayerCharacter.h"

DEFINE_LOG_CATEGORY_STATIC(LogPWPlaceLife, Log, All);

namespace
{
TAutoConsoleVariable<int32> CVarPeople(TEXT("pw.Place.People"), 34, TEXT("People in the street of a place."));
TAutoConsoleVariable<int32> CVarTraffic(TEXT("pw.Place.Traffic"), 1, TEXT("Moving taxis, buses and the tram of a place."));
constexpr double BodyRadius = 24.0;
constexpr double BodyHalf = 80.0;

/** Colours of cloth, linear: worn cotton in the sun, not toys. */
const FLinearColor Tops[] = {{0.72f, 0.72f, 0.70f}, {0.36f, 0.50f, 0.66f}, {0.62f, 0.54f, 0.40f}, {0.20f, 0.30f, 0.42f}, {0.48f, 0.20f, 0.16f}, {0.56f, 0.62f, 0.50f}, {0.70f, 0.60f, 0.62f}, {0.30f, 0.28f, 0.26f}};
const FLinearColor Sarees[] = {{0.60f, 0.24f, 0.08f}, {0.14f, 0.32f, 0.22f}, {0.70f, 0.66f, 0.54f}, {0.42f, 0.08f, 0.14f}, {0.10f, 0.20f, 0.42f}, {0.62f, 0.42f, 0.10f}};
const FLinearColor Lows[] = {{0.05f, 0.06f, 0.09f}, {0.16f, 0.14f, 0.11f}, {0.09f, 0.09f, 0.10f}, {0.30f, 0.26f, 0.19f}, {0.07f, 0.09f, 0.16f}};
const FLinearColor Accents[] = {{0.42f, 0.04f, 0.06f}, {0.05f, 0.18f, 0.12f}, {0.50f, 0.30f, 0.05f}, {0.16f, 0.05f, 0.20f}};
} // namespace

namespace PWPlaceLife
{
FVector2D FLine::Point(const double S, FVector2D* const OutWay) const
{
    const double Where = FMath::Clamp(S, 0.0, Length());
    const int32 I = FMath::Clamp(Algo::UpperBound(Run, Where) - 1, 0, At.Num() - 2);
    const double Step = FMath::Max(1.0, Run[I + 1] - Run[I]);
    if (OutWay != nullptr)
    {
        *OutWay = (At[I + 1] - At[I]).GetSafeNormal();
    }
    return FMath::Lerp(At[I], At[I + 1], (Where - Run[I]) / Step) + (At[I + 1] - At[I]).GetSafeNormal() * (S - Where);
}

bool FLine::OnRoad(const double S) const
{
    return bRoad.Num() == At.Num() && bRoad[FMath::Clamp(Algo::UpperBound(Run, S) - 1, 0, At.Num() - 1)];
}

bool Read(const FString& Text, FPlan& Out)
{
    TArray<FString> Rows;
    Text.ParseIntoArrayLines(Rows);
    for (const FString& Row : Rows)
    {
        TArray<FString> Words;
        Row.ParseIntoArrayWS(Words);
        if (Words.Num() == 0)
        {
            continue;
        }
        if (Words[0] == TEXT("stand") && Words.Num() == 4)
        {
            Out.Stays.Add({FString(), TEXT("stand"), FVector(FCString::Atod(*Words[1]), FCString::Atod(*Words[2]), 100.0), FCString::Atod(*Words[3])});
            continue;
        }
        if (Words[0] == TEXT("stay") && Words.Num() == 7)
        {
            Out.Stays.Add({Words[1], Words[2], FVector(FCString::Atod(*Words[3]), FCString::Atod(*Words[4]), FCString::Atod(*Words[5])), FCString::Atod(*Words[6])});
            continue;
        }
        if (Words[0] == TEXT("way") && Words.Num() == 4)
        {
            FLine* const Line = Out.Walks.FindByPredicate([&](const FLine& One) { return One.Name == Words[1]; });
            if (Line == nullptr)
            {
                return false;
            }
            Line->Z = FCString::Atod(*Words[2]);
            Line->Kind = Words[3];
            continue;
        }
        const bool bWalk = Words[0] == TEXT("walk");
        const int32 Step = bWalk ? 3 : 2;
        if ((!bWalk && Words[0] != TEXT("lane") && Words[0] != TEXT("tram")) || Words.Num() < 2 + Step * 2 || (Words.Num() - 2) % Step != 0)
        {
            return false;
        }
        FLine Line;
        Line.Name = Words[1];
        for (int32 I = 2; I < Words.Num(); I += Step)
        {
            const FVector2D P(FCString::Atod(*Words[I]), FCString::Atod(*Words[I + 1]));
            Line.Run.Add(Line.At.Num() > 0 ? Line.Run.Last() + FVector2D::Distance(P, Line.At.Last()) : 0.0);
            Line.At.Add(P);
            if (bWalk)
            {
                Line.bRoad.Add(Words[I + 2] == TEXT("1"));
            }
        }
        if (Words[0] == TEXT("tram"))
        {
            Out.Tram = MoveTemp(Line);
        }
        else
        {
            (bWalk ? Out.Walks : Out.Lanes).Add(MoveTemp(Line));
        }
    }
    return Out.Walks.Num() > 0;
}

double SpeedToStop(const double Gap, const double Brake)
{
    return Gap <= 0.0 ? 0.0 : FMath::Sqrt(2.0 * Brake * Gap);
}
} // namespace PWPlaceLife

APWPlaceLife::APWPlaceLife()
{
    PrimaryActorTick.bCanEverTick = true;
    PrimaryActorTick.TickGroup = TG_PrePhysics;
    SetRootComponent(CreateDefaultSubobject<USceneComponent>(TEXT("Root")));
}

void APWPlaceLife::BeginPlay()
{
    Super::BeginPlay();
    if (!PWPlaceLife::Read(Plan, Ways) || Moves == nullptr || Bodies.Num() == 0)
    {
        UE_LOG(LogPWPlaceLife, Warning, TEXT("PLACELIFE no people: ways %d, bodies %d, moves %d"), Ways.Walks.Num(), Bodies.Num(), Moves != nullptr ? 1 : 0);
        SetActorTickEnabled(false);
        return;
    }
    MakePeople();
    if (CVarTraffic.GetValueOnGameThread() != 0)
    {
        MakeTraffic();
    }
    UE_LOG(LogPWPlaceLife, Display, TEXT("PLACELIFE ready: %d people on %d ways, %d vehicles on %d lanes"), People.Num(), Ways.Walks.Num(), Fleet.Num(), Ways.Lanes.Num() + (Tram != nullptr ? 1 : 0));
}

int32 APWPlaceLife::BodyFor(const FString& Kind, const int32 Number) const
{
    const TCHAR* const Teachers[] = {TEXT("saree"), TEXT("kurta"), TEXT("salwar"), TEXT("office")};
    const FString Wanted = Kind == TEXT("pupil") ? (Number % 2 == 0 ? TEXT("schoolgirl") : TEXT("student")) : Kind == TEXT("runner") ? TEXT("student") : Kind == TEXT("teacher") ? Teachers[(Number / 2) % 4]
                           : Kind == TEXT("librarian") ? TEXT("saree") : Kind == TEXT("guard") ? TEXT("office") : Kind == TEXT("cook") ? TEXT("casual") : FString();
    for (int32 I = 0; !Wanted.IsEmpty() && I < Bodies.Num(); ++I)
    {
        if (GetNameSafe(Bodies[I]).EndsWith(Wanted))
        {
            return I;
        }
    }
    return 1 + Number % FMath::Max(1, Bodies.Num() - 1);
}

void APWPlaceLife::Dress(FPerson& Person, const int32 Body, const int32 Number, const FString& Kind)
{
    USkeletalMesh* const Shape = Bodies[Body % Bodies.Num()];
    UCapsuleComponent* const Capsule = NewObject<UCapsuleComponent>(this);
    Capsule->SetupAttachment(GetRootComponent());
    Capsule->SetMobility(EComponentMobility::Movable);
    Capsule->InitCapsuleSize(BodyRadius, BodyHalf);
    Capsule->SetCollisionEnabled(ECollisionEnabled::QueryAndPhysics);
    Capsule->SetCollisionObjectType(ECC_Pawn);
    Capsule->SetCollisionResponseToAllChannels(ECR_Ignore);
    Capsule->SetCollisionResponseToChannel(ECC_Pawn, ECR_Block);
    Capsule->CanCharacterStepUpOn = ECB_No;
    Capsule->SetCanEverAffectNavigation(false);
    Capsule->RegisterComponent();
    USkeletalMeshComponent* const Mesh = NewObject<USkeletalMeshComponent>(this);
    Mesh->SetupAttachment(Capsule);
    Mesh->SetRelativeLocationAndRotation(FVector(0.0, 0.0, -BodyHalf), FRotator(0.0, -90.0, 0.0));
    Mesh->SetCollisionEnabled(ECollisionEnabled::NoCollision);
    Mesh->SetGenerateOverlapEvents(false);
    Mesh->VisibilityBasedAnimTickOption = EVisibilityBasedAnimTickOption::OnlyTickPoseWhenRendered;
    Mesh->bEnableUpdateRateOptimizations = true;
    Mesh->bAffectDynamicIndirectLighting = false;
    Mesh->LDMaxDrawDistance = 16000.0f;
    Mesh->RegisterComponent();
    Person.Body = Capsule;
    Person.Mesh = Mesh;
    Person.Anim = UPWPersonAnim::Dress(*Mesh, Shape, Moves, static_cast<float>(Number) * 1.37f);
    Person.Size = Shape != nullptr ? static_cast<float>(FMath::Clamp(Shape->GetBounds().BoxExtent.Z * 2.0 / 181.0, 0.8, 1.05)) : 1.0f;
    const FString Name = GetNameSafe(Shape);
    const bool bSchool = Name.Contains(TEXT("school")) || Name.Contains(TEXT("student"));
    const bool bSaree = Name.Contains(TEXT("saree")) || Name.Contains(TEXT("salwar"));
    const bool bGuard = Kind == TEXT("guard");
    const FLinearColor Top = bGuard ? FLinearColor(0.10f, 0.19f, 0.20f) : bSchool ? (bUniform ? UniformTop : FLinearColor(0.74f, 0.75f, 0.76f)) : bSaree ? Sarees[(Number * 5 + 1) % UE_ARRAY_COUNT(Sarees)] : Tops[(Number * 3) % UE_ARRAY_COUNT(Tops)];
    const FLinearColor Low = bGuard ? FLinearColor(0.030f, 0.045f, 0.050f) : bSchool ? (bUniform ? UniformLow : FLinearColor(0.030f, 0.045f, 0.11f)) : Name.Contains(TEXT("kurta")) ? FLinearColor(0.62f, 0.60f, 0.55f) : Lows[(Number * 7 + 2) % UE_ARRAY_COUNT(Lows)];
    const FLinearColor Accent = bSchool && bUniform ? UniformAccent : Accents[Number % UE_ARRAY_COUNT(Accents)];
    const float Pattern = bSchool || bGuard || Name.Contains(TEXT("kurta")) ? 0.0f : static_cast<float>((Number * 11) % 4);
    Mesh->SetCustomPrimitiveDataVector4(0, FVector4(Top.R, Top.G, Top.B, Pattern));
    Mesh->SetCustomPrimitiveDataVector4(4, FVector4(Low.R, Low.G, Low.B, 1.0));
    Mesh->SetCustomPrimitiveDataVector4(8, FVector4(Accent.R, Accent.G, Accent.B, 1.0));
    Kept.Add(Capsule);
    Kept.Add(Mesh);
    Person.bUmbrella = Umbrella != nullptr && Number % 3 != 1 && !Person.bSits && !Person.bTrains;
    if (Person.bUmbrella)
    {
        UStaticMeshComponent* const Shade = NewObject<UStaticMeshComponent>(this);
        Shade->SetupAttachment(GetRootComponent());
        Shade->SetMobility(EComponentMobility::Movable);
        Shade->SetStaticMesh(Umbrella);
        Shade->SetCollisionEnabled(ECollisionEnabled::NoCollision);
        Shade->SetVisibility(false);
        Shade->RegisterComponent();
        const FLinearColor Cloth = Number % 4 == 0 ? FLinearColor(0.16f, 0.03f, 0.04f) : Number % 4 == 2 ? FLinearColor(0.03f, 0.06f, 0.14f) : FLinearColor(0.014f, 0.014f, 0.016f);
        Shade->SetCustomPrimitiveDataVector4(0, FVector4(Cloth.R, Cloth.G, Cloth.B, 1.0));
        Person.Shade = Shade;
        Kept.Add(Shade);
    }
}

void APWPlaceLife::MakePeople()
{
    const int32 Asked = CVarPeople.GetValueOnGameThread();
    const int32 Wanted = Asked <= 0 ? 0 : Walkers >= 0 ? FMath::Min(Ways.Stays.Num() + Walkers, 760) : FMath::Min(Asked, 60);
    FRandomStream Dice(27);
    double Whole = 0.0;
    for (const PWPlaceLife::FLine& Line : Ways.Walks)
    {
        Whole += Line.Length();
    }
    int32 Number = 0;
    for (const PWPlaceLife::FStay& Place : Ways.Stays)
    {
        if (Number >= Wanted)
        {
            return;
        }
        FPerson Person;
        Person.bSits = Place.Pose == TEXT("sit");
        Person.bTrains = Place.Pose == TEXT("train");
        Person.bTalks = Place.Pose == TEXT("talk") || (Person.bSits && Number % 3 == 0);
        Dress(Person, Place.Kind.IsEmpty() ? Number * 2 + 1 : BodyFor(Place.Kind, Number), Number, Place.Kind);
        Person.Mesh->SetCullDistance(Person.bSits ? 9000.0f : 14000.0f); // a full school: who is a few pixels high is left out
        const FVector2D At(Place.At);
        Person.Z = Person.WantZ = Person.bSits ? Place.At.Z : Ground(At, Place.At.Z);
        Person.Yaw = Place.Yaw;
        if (Person.bSits) // one sits lower than one stands: the eye sees over him and the camera does not meet an invisible head
        {
            Person.Body->SetCapsuleSize(BodyRadius, 62.0f);
            Person.Mesh->SetRelativeLocation(FVector(0.0, 0.0, -BodyHalf));
        }
        Person.Body->SetWorldLocationAndRotation(FVector(At, Person.Z + BodyHalf), FRotator(0.0, Person.Yaw, 0.0));
        People.Add(MoveTemp(Person));
        ++Number;
    }
    const int32 Walking = Wanted - Number;
    double Next = 0.0;
    int32 Line = 0;
    double Before = 0.0;
    for (int32 I = 0; I < Walking; ++I)
    {
        // Spread by length, with a little chance, some of them two by two.
        Next = Whole * (I + Dice.FRandRange(0.15f, 0.85f)) / Walking;
        while (Line < Ways.Walks.Num() - 1 && Next > Before + Ways.Walks[Line].Length())
        {
            Before += Ways.Walks[Line].Length();
            ++Line;
        }
        FPerson Person;
        const FString& Kind = Ways.Walks[Line].Kind;
        Dress(Person, Kind.IsEmpty() ? 1 + (Number * 5) % FMath::Max(1, Bodies.Num() - 1) : Kind == TEXT("pupil") && I % 6 == 5 ? BodyFor(TEXT("teacher"), Number) : BodyFor(Kind, Number), Number, Kind);
        Person.Line = Line;
        Person.S = FMath::Clamp(Next - Before, 50.0, Ways.Walks[Line].Length() - 50.0);
        while (Ways.Walks[Line].OnRoad(Person.S)) // nobody begins in the middle of the road
        {
            Person.S = FMath::Fmod(Person.S + 700.0, Ways.Walks[Line].Length());
        }
        Person.Sense = I % 2 == 0 ? 1 : -1;
        Person.Pace = Dice.FRandRange(98.0f, 138.0f) * Person.Size * (Kind == TEXT("runner") ? 2.7f : 1.0f);
        Person.Speed = Person.Pace;
        Person.Lane = Dice.FRandRange(8.0f, 42.0f);
        Person.Aside = -Person.Lane * Person.Sense;
        FVector2D Way;
        const FVector2D At = Ways.Walks[Line].Point(Person.S, &Way);
        Person.Z = Person.WantZ = Ground(At, Ways.Walks[Line].Z);
        Person.Yaw = FMath::RadiansToDegrees(FMath::Atan2(Way.Y, Way.X)) + (Person.Sense < 0 ? 180.0 : 0.0);
        Person.NextGround = Dice.FRandRange(0.0f, 0.2f);
        People.Add(MoveTemp(Person));
        ++Number;
    }
}

void APWPlaceLife::MakeTraffic()
{
    const auto Add = [&](const PWPlaceLife::FLine& Line, UStaticMesh* const Shape, const double S, const double Cruise, const bool bTram)
    {
        if (Shape == nullptr || Line.At.Num() < 2)
        {
            return;
        }
        const FBoxSphereBounds Size = Shape->GetBounds();
        FCar Car;
        Car.Line = &Line;
        Car.S = S;
        Car.Cruise = Cruise;
        Car.Speed = Cruise;
        Car.bTram = bTram;
        Car.Half = Size.BoxExtent.X;
        Car.Wide = Size.BoxExtent.Y;
        Car.Base = Size.BoxExtent.X * (bTram ? 0.55 : 0.58);
        Car.Body = NewObject<UBoxComponent>(this);
        Car.Body->SetupAttachment(GetRootComponent());
        Car.Body->SetMobility(EComponentMobility::Movable);
        Car.Body->InitBoxExtent(FVector(Size.BoxExtent.X * 0.98, FMath::Max(60.0, Size.BoxExtent.Y * 0.90), FMath::Min(Size.BoxExtent.Z, 170.0)));
        Car.Body->SetCollisionEnabled(ECollisionEnabled::QueryAndPhysics);
        Car.Body->SetCollisionObjectType(ECC_WorldDynamic);
        Car.Body->SetCollisionResponseToAllChannels(ECR_Ignore);
        Car.Body->SetCollisionResponseToChannel(ECC_Pawn, ECR_Block);
        Car.Body->SetCollisionResponseToChannel(ECC_Camera, ECR_Block);
        Car.Body->CanCharacterStepUpOn = ECB_No;
        Car.Body->SetCanEverAffectNavigation(false);
        Car.Body->RegisterComponent();
        Car.Mesh = NewObject<UStaticMeshComponent>(this);
        Car.Mesh->SetupAttachment(Car.Body);
        Car.Mesh->SetMobility(EComponentMobility::Movable);
        Car.Mesh->SetStaticMesh(Shape);
        Car.Mesh->SetCollisionEnabled(ECollisionEnabled::NoCollision);
        Car.Mesh->SetRelativeLocation(FVector(-Size.Origin.X, -Size.Origin.Y, -Car.Body->GetUnscaledBoxExtent().Z));
        Car.Mesh->RegisterComponent();
        Car.Lamp = NewObject<USpotLightComponent>(this);
        Car.Lamp->SetupAttachment(Car.Body);
        Car.Lamp->SetMobility(EComponentMobility::Movable);
        Car.Lamp->SetRelativeLocationAndRotation(FVector(Car.Half + 6.0, 0.0, 70.0 - Car.Body->GetUnscaledBoxExtent().Z), FRotator(-13.0, 0.0, 0.0));
        Car.Lamp->SetIntensityUnits(ELightUnits::Lumens);
        Car.Lamp->SetIntensity(1500.0f);
        Car.Lamp->SetUseTemperature(true);
        Car.Lamp->SetTemperature(3000.0f);
        Car.Lamp->SetAttenuationRadius(1500.0f);
        Car.Lamp->SetOuterConeAngle(26.0f);
        Car.Lamp->SetInnerConeAngle(8.0f);
        Car.Lamp->SetCastShadows(false);
        Car.Lamp->SetVisibility(false);
        Car.Lamp->RegisterComponent();
        Kept.Append({Car.Body.Get(), Car.Mesh.Get(), Car.Lamp.Get()});
        Car.At = Line.Point(S, &Car.Way);
        Fleet.Add(MoveTemp(Car));
    };
    FRandomStream Dice(9);
    for (const PWPlaceLife::FLine& Line : Ways.Lanes)
    {
        const int32 Count = 7;
        for (int32 I = 0; I < Count && Cars.Num() > 0; ++I)
        {
            const int32 Kind = I == 2 && Cars.Num() > 1 ? 1 : I == 5 && Cars.Num() > 3 ? 3 : I == 4 && Cars.Num() > 2 ? 2 : 0;
            Add(Line, Cars[Kind], Line.Length() * (I + Dice.FRandRange(0.2f, 0.7f)) / Count, Dice.FRandRange(560.0f, 720.0f) * (Kind == 3 ? 0.85 : 1.0), false);
        }
    }
    Add(Ways.Tram, Tram, Ways.Tram.Length() * 0.30, 330.0, true);
}

double APWPlaceLife::Ground(const FVector2D& At, const double From) const
{
    // The invisible solid set is the ground; bodies and vehicles are not of the static world.
    FHitResult Hit;
    const FCollisionQueryParams Query(SCENE_QUERY_STAT(PWPlaceLife), false, this);
    return GetWorld()->LineTraceSingleByObjectType(Hit, FVector(At, From + 70.0), FVector(At, From - 260.0), FCollisionObjectQueryParams(ECC_WorldStatic), Query) ? Hit.ImpactPoint.Z : RoadZ;
}

bool APWPlaceLife::IsRoadClear(const FVector2D& At, const FVector2D& Way) const
{
    for (const FCar& Car : Fleet)
    {
        for (const double Ahead : {0.0, 500.0, 1000.0})
        {
            const FVector2D Place = At + Way * Ahead;
            const FVector2D To = Place - Car.At;
            const double Along = FVector2D::DotProduct(To, Car.Way), Off = FMath::Abs(FVector2D::CrossProduct(Car.Way, To));
            if (Off < 340.0 && Along > -Car.Half - 60.0 && Along < Car.Half + 250.0 + Car.Speed * 2.6)
            {
                return false;
            }
        }
    }
    return true;
}

void APWPlaceLife::MovePeople(const float FrameSeconds, const FVector& Player, const bool bPlayer)
{
    // A full school has some six hundred people. Each pays only for what can be seen: who is out of sight rests, who stays is not moved again,
    // who walks far away is moved every fourth frame by four frames' way.
    ++Beat;
    Places.SetNumUninitialized(People.Num(), EAllowShrinking::No);
    for (int32 Number = 0; Number < People.Num(); ++Number)
    {
        Places[Number] = FVector2D(People[Number].Body->GetComponentLocation());
    }
    for (int32 Number = 0; Number < People.Num(); ++Number)
    {
        FPerson& Person = People[Number];
        const bool bStays = Person.Line == INDEX_NONE;
        if (bPlayer && (Number + Beat) % 16 == 0)
        {
            const double Away = FVector2D::DistSquared(FVector2D(Player), Places[Number]);
            Person.bFar = Away > FMath::Square(11000.0);
            const double Sight = bStays ? (Person.bSits ? 9500.0 : 14500.0) : 20000.0;
            if (const bool bRests = Away > FMath::Square(Sight); bRests != Person.bRests)
            {
                Person.bRests = bRests;
                Person.Mesh->SetComponentTickEnabled(!bRests);
            }
        }
        Person.Owed += FrameSeconds;
        if ((Person.bFar && (Number + Beat) % 4 != 0) || (bStays && Person.bPlaced && !bRain && !Person.bShaded))
        {
            continue;
        }
        const float DeltaSeconds = FMath::Min(Person.Owed, 0.2f);
        Person.Owed = 0.0f;
        PWPerson::FMotion Motion;
        Motion.Size = Person.Size;
        if (bRain && Person.bUmbrella && Clock >= Person.NextRoof)
        {
            Person.NextRoof = Clock + 0.4;
            Person.bDry = Mood.IsValid() && Mood->IsDry(Person.Body->GetComponentLocation());
        }
        const bool bShade = bRain && Person.bUmbrella && !Person.bDry; // nobody holds an umbrella in a room or under the veil
        Person.bShaded = bShade;
        Motion.Umbrella = bShade ? 1.0f : 0.0f;
        Motion.Sit = Person.bSits ? 1.0f : 0.0f;
        Motion.Train = Person.bTrains ? 1.0f : 0.0f;
        Motion.Talk = Person.bTalks && Motion.Umbrella < 0.5f ? 1.0f : 0.0f;
        FVector2D At(Places[Number]);
        if (Ways.Walks.IsValidIndex(Person.Line))
        {
            const PWPlaceLife::FLine& Line = Ways.Walks[Person.Line];
            FVector2D Way;
            Line.Point(Person.S, &Way);
            // A look a metre and a half ahead rounds the corners.
            FVector2D Soft;
            Line.Point(FMath::Clamp(Person.S + Person.Sense * 90.0, 0.0, Line.Length()), &Soft);
            Way = ((Way + Soft) * 0.5 * Person.Sense).GetSafeNormal();
            const FVector2D Right(-Way.Y, Way.X);
            double Limit = Person.Pace;
            double Lane = -Person.Lane; // to the left of one's own way
            const auto Meet = [&](const FVector2D& Other, const double Room, const bool bOnlySlower, const double OtherSpeed)
            {
                const FVector2D To = Other - At;
                const double Along = FVector2D::DotProduct(To, Way), Off = FVector2D::DotProduct(To, Right);
                if (Along < -20.0 || Along > 260.0 || FMath::Abs(Off) > Room + 25.0)
                {
                    return;
                }
                const double Side = Off > 0.0 ? -1.0 : 1.0; // pass on the free side
                Lane = FMath::Clamp(Person.Aside * Person.Sense + Side * (Room + 30.0 - FMath::Abs(Off)), -85.0, 85.0);
                if (Along > 0.0 && FMath::Abs(Off) < Room)
                {
                    Limit = FMath::Min(Limit, bOnlySlower ? FMath::Max(OtherSpeed, (Along - Room) * 1.2) : FMath::Max(0.0, (Along - Room) * 1.4));
                }
            };
            if (bPlayer && FMath::Abs(Player.Z - Person.Z - 80.0) < 150.0)
            {
                Meet(FVector2D(Player), 66.0, false, 0.0);
            }
            // Nobody is held up by a passer-by: who stands breast to breast steps aside briskly, and after two seconds lets the player through.
            const bool bClose = bPlayer && FVector2D::DistSquared(FVector2D(Player), At) < FMath::Square(Person.bLetsPass ? 105.0 : 82.0) && FMath::Abs(Player.Z - Person.Z - 80.0) < 150.0;
            Person.Held = bClose ? Person.Held + DeltaSeconds : 0.0;
            if (const bool bPass = bClose && Person.Held > 2.0; bPass != Person.bLetsPass)
            {
                Person.bLetsPass = bPass;
                Person.Body->SetCollisionResponseToChannel(ECC_Pawn, bPass ? ECR_Ignore : ECR_Block);
            }
            for (int32 Other = 0; Other < People.Num(); ++Other)
            {
                if (Other != Number)
                {
                    const FVector2D& There = Places[Other];
                    if (FVector2D::DistSquared(There, At) < 260.0 * 260.0)
                    {
                        Meet(There, 52.0, true, 25.0);
                    }
                }
            }
            if (!Line.OnRoad(Person.S) && (Line.OnRoad(Person.S + Person.Sense * 60.0) || Line.OnRoad(Person.S + Person.Sense * 110.0)) && !IsRoadClear(Line.Point(Person.S + Person.Sense * 200.0), Way))
            {
                Limit = 0.0;
            }
            Person.Speed = FMath::FInterpConstantTo(Person.Speed, Limit, DeltaSeconds, 260.0);
            Person.S += Person.Sense * Person.Speed * DeltaSeconds;
            if (Person.S <= 20.0 || Person.S >= Line.Length() - 20.0)
            {
                Person.S = FMath::Clamp(Person.S, 20.0, Line.Length() - 20.0);
                Person.Waited += DeltaSeconds; // a look round, then the way back
                Person.Speed = 0.0;
                if (Person.Waited > 2.5 + (Number % 5))
                {
                    Person.Waited = 0.0;
                    Person.Sense = -Person.Sense;
                }
            }
            Person.Aside = FMath::FInterpConstantTo(Person.Aside, Lane * Person.Sense, DeltaSeconds, 55.0 * FMath::Clamp(Person.Speed / 90.0, bClose ? 1.0 : 0.25, 1.0));
            FVector2D Line2;
            const FVector2D On = Line.Point(Person.S, &Line2);
            const FVector2D Goal = On + FVector2D(-Line2.Y, Line2.X) * Person.Aside;
            const FVector2D Moved = Person.NextGround > 0.0 || Clock > 0.5 ? (Goal - At) / FMath::Max(DeltaSeconds, 0.001f) : FVector2D::ZeroVector;
            At = Goal;
            const double WantYaw = Person.Speed > 12.0 && Moved.SizeSquared() < 400.0 * 400.0 ? FMath::RadiansToDegrees(FMath::Atan2(Way.Y * 2.0 + Moved.Y / FMath::Max(Person.Speed, 1.0), Way.X * 2.0 + Moved.X / FMath::Max(Person.Speed, 1.0))) : Person.Yaw;
            Person.Yaw += FMath::Clamp(FMath::FindDeltaAngleDegrees(Person.Yaw, WantYaw) * FMath::Min(1.0f, 5.0f * DeltaSeconds), -200.0 * DeltaSeconds, 200.0 * DeltaSeconds);
            Motion.Flow = FVector2f(static_cast<float>(Person.Speed), 0.0f);
            if (Clock >= Person.NextGround)
            {
                Person.NextGround = Clock + 0.12;
                Person.WantZ = Ground(At + Way * 8.0, Person.Z);
            }
            Person.Z = FMath::FInterpTo(Person.Z, Person.WantZ, DeltaSeconds, 9.0);
        }
        if (Person.Line != INDEX_NONE || !Person.bPlaced)
        {
            Person.Body->SetWorldLocationAndRotation(FVector(At, Person.Z + BodyHalf), FRotator(0.0, Person.Yaw, 0.0));
            Person.bPlaced = true;
        }
        if (UPWPersonAnim* const Anim = Person.Anim.Get())
        {
            Anim->Motion = Motion;
        }
        if (Person.Shade != nullptr)
        {
            if (Person.Shade->IsVisible() != bShade)
            {
                Person.Shade->SetVisibility(bShade);
            }
            if (bShade)
            {
                Person.Shade->SetWorldLocationAndRotation(Person.Mesh->GetSocketLocation(TEXT("middle_01_r")), FRotator(3.0, Person.Yaw + 180.0, 4.0));
            }
        }
    }
}

void APWPlaceLife::MoveTraffic(const float DeltaSeconds, const FVector& Player, const bool bPlayer)
{
    for (int32 Number = 0; Number < Fleet.Num(); ++Number)
    {
        FCar& Car = Fleet[Number];
        double Gap = 1.0e6;
        // Whoever is in the strip the car will drive through: points along its line, near ones first.
        const auto Look = [&](const FVector2D& Other, const double Radius)
        {
            const double Reach = Car.Half + 300.0 + Car.Speed * Car.Speed / 500.0;
            if (FVector2D::DistSquared(Other, Car.At) > FMath::Square(Reach + Radius + 200.0))
            {
                return;
            }
            for (double Ahead = Car.Half * 0.6; Ahead < Reach; Ahead += 60.0)
            {
                if (FVector2D::DistSquared(Car.Line->Point(Car.S + Ahead), Other) < FMath::Square(Radius + Car.Wide + 25.0))
                {
                    Gap = FMath::Min(Gap, Ahead - Car.Half - Radius);
                    return;
                }
            }
        };
        if (bPlayer)
        {
            Look(FVector2D(Player), 60.0);
        }
        for (const FPerson& Person : People)
        {
            if (Person.Z < -4.0) // only who has stepped down to the road
            {
                Look(FVector2D(Person.Body->GetComponentLocation()), 45.0);
            }
        }
        for (int32 Other = 0; Other < Fleet.Num(); ++Other)
        {
            const FCar& That = Fleet[Other];
            // The tram has the right of way; two of the same kind of road user give way to the one in front.
            if (Other == Number || (Car.bTram && FVector2D::DotProduct(That.Way, Car.Way) < 0.5 && That.Speed > 60.0))
            {
                continue;
            }
            const int32 Beads = FMath::Max(2, FMath::CeilToInt32(That.Half / That.Wide));
            for (int32 I = 0; I < Beads; ++I)
            {
                Look(That.At + That.Way * FMath::Lerp(-That.Half + That.Wide, That.Half - That.Wide, static_cast<double>(I) / (Beads - 1)), That.Wide);
            }
        }
        const double Room = Gap - 170.0;
        // Bends are taken slowly.
        FVector2D Soon;
        Car.Line->Point(Car.S + 500.0, &Soon);
        const double Bend = FMath::Clamp(1.0 - 1.6 * FMath::Abs(FVector2D::CrossProduct(Car.Way, Soon)), 0.42, 1.0);
        const double Want = FMath::Min(Car.Cruise * Bend, PWPlaceLife::SpeedToStop(Room, 260.0));
        Car.Speed = FMath::FInterpConstantTo(Car.Speed, Want, DeltaSeconds, Want < Car.Speed ? 620.0 : 130.0);
        Car.S += Car.Speed * DeltaSeconds;
        const double End = Car.Line->Length();
        if (Car.S > End)
        {
            // Back to the beginning, two hundred and more metres away, when that place is free.
            bool bFree = true;
            const FVector2D First = Car.Line->Point(0.0);
            for (int32 Other = 0; Other < Fleet.Num(); ++Other)
            {
                bFree &= Other == Number || FVector2D::Distance(Fleet[Other].At, First) > 1600.0;
            }
            if (bFree)
            {
                Car.S = 0.0;
            }
            Car.Body->SetVisibility(bFree, true);
        }
        const FVector2D Front = Car.Line->Point(Car.S + Car.Base), Back = Car.Line->Point(Car.S - Car.Base);
        Car.Way = (Front - Back).GetSafeNormal();
        Car.At = (Front + Back) * 0.5;
        Car.Body->SetWorldLocationAndRotation(FVector(Car.At, RoadZ + (Car.bTram ? 2.7 : 0.0) + Car.Body->GetUnscaledBoxExtent().Z), FRotator(0.0, FMath::RadiansToDegrees(FMath::Atan2(Car.Way.Y, Car.Way.X)), 0.0));
        const bool bLit = bNight && bPlayer && FVector2D::Distance(Car.At, FVector2D(Player)) < 6000.0;
        if (Car.Lamp->IsVisible() != bLit)
        {
            Car.Lamp->SetVisibility(bLit);
        }
    }
}

void APWPlaceLife::DressPlayer()
{
    const APlayerController* const Player = GetWorld()->GetFirstPlayerController();
    if (APerfectWorldPlayerCharacter* const Body = Player != nullptr ? Cast<APerfectWorldPlayerCharacter>(Player->GetPawn()) : nullptr)
    {
        Body->WearPerson(Bodies[0], Moves);
        if (USkeletalMeshComponent* const Mesh = Body->GetMesh())
        {
            const FLinearColor Top = bUniform ? UniformTop : FLinearColor(0.76f, 0.77f, 0.78f), Low = bUniform ? UniformLow : FLinearColor(0.030f, 0.042f, 0.095f), Accent = bUniform ? UniformAccent : FLinearColor(0.03f, 0.08f, 0.20f);
            Mesh->SetCustomPrimitiveDataVector4(0, FVector4(Top.R, Top.G, Top.B, 0.0));
            Mesh->SetCustomPrimitiveDataVector4(4, FVector4(Low.R, Low.G, Low.B, 1.0));
            Mesh->SetCustomPrimitiveDataVector4(8, FVector4(Accent.R, Accent.G, Accent.B, 1.0));
        }
        bPlayerDressed = true;
    }
}

void APWPlaceLife::Tick(const float DeltaSeconds)
{
    Super::Tick(DeltaSeconds);
    const float Step = FMath::Min(DeltaSeconds, 0.1f);
    Clock += Step;
    if (!bPlayerDressed)
    {
        DressPlayer();
    }
    bNight = bRain = PWPlaceMood::Mood() == 2;
    if (!Mood.IsValid())
    {
        Mood = APWPlaceMood::Get(GetWorld());
    }
    const APlayerController* const Player = GetWorld()->GetFirstPlayerController();
    const APawn* const Pawn = Player != nullptr ? Player->GetPawn() : nullptr;
    const FVector Where = Pawn != nullptr ? Pawn->GetActorLocation() : FVector::ZeroVector;
    MoveTraffic(Step, Where, Pawn != nullptr);
    MovePeople(Step, Where, Pawn != nullptr);
}
