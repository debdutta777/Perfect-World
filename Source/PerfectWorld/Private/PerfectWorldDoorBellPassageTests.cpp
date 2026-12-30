// The prompt between doors and bells in the tall flats' narrow passage, with the doors, walls and doorstep the lane really builds. Run in the
// editor under "PerfectWorld.DoorBell"; the bell itself and its placement are tested in PerfectWorldDoorBellTests.cpp.

#include "Misc/AutomationTest.h"

#if WITH_DEV_AUTOMATION_TESTS

#include "Components/BoxComponent.h"
#include "Engine/World.h"
#include "GameFramework/Actor.h"
#include "GameFramework/PlayerController.h"
#include "PerfectWorldDoorActor.h"
#include "PerfectWorldDoorBell.h"
#include "PerfectWorldInteractionComponent.h"
#include "PerfectWorldLaneLifeSubsystem.h"
#include "PerfectWorldLaneTallFlats.h"
#include "PerfectWorldNirmalBindings.h"
#include "PerfectWorldPlayerCharacter.h"
#include "PerfectWorldSahanaBindings.h"
#include "PerfectWorldSubrataBindings.h"

namespace PWDoorPassageTest
{
/** A throw-away game world with a physics scene; play never begins. */
struct FPassageWorld
{
    UWorld* World = UWorld::CreateWorld(EWorldType::Game, false);
    FPassageWorld() = default;
    ~FPassageWorld()
    {
        if (World != nullptr)
        {
            World->DestroyWorld(false);
        }
    }
    FPassageWorld(const FPassageWorld&) = delete;
    FPassageWorld& operator=(const FPassageWorld&) = delete;
};

/** The tall flats' ground floor passage as built, with a player on unit A's doorstep. The walls round it block sight; doors are hung on request. */
struct FDoorPassage
{
    FPassageWorld Holder;
    PWLane::FLaneBuilding Tall;
    PWLane::FLaneScene Scene;
    FVector Feet = FVector::ZeroVector;
    APerfectWorldPlayerCharacter* Player = nullptr;
    UPWInteractionComponent* Interaction = nullptr;

    bool Build()
    {
        if (Holder.World == nullptr || !PWLane::MakeSubrataBuilding(PWLane::SubrataTallFlatsId, Tall))
        {
            return false;
        }
        PWLane::BuildTallFlatsUpstairs(Scene, Tall);
        const FNpBindingProvider Provider = PWLane::NpNirmalBindings(Tall);
        const FNpAnchorBinding* Doorstep = Provider.Anchors.Find(FName(PWLane::NirmalDoorstepId));
        if (Doorstep == nullptr)
        {
            return false;
        }
        Feet = Doorstep->Feet.GetLocation();
        for (const FBox& Box : Scene.Blocks.BlockingBoxes())
        {
            if (Box.ComputeSquaredDistanceToPoint(Feet + FVector(0.0, 0.0, 100.0)) > FMath::Square(250.0))
            {
                continue;
            }
            AActor* Wall = Holder.World->SpawnActor<AActor>();
            UBoxComponent* Solid = NewObject<UBoxComponent>(Wall);
            Solid->SetMobility(EComponentMobility::Movable);
            Solid->SetBoxExtent(Box.GetExtent());
            Solid->SetCollisionEnabled(ECollisionEnabled::QueryOnly);
            Solid->SetCollisionResponseToAllChannels(ECR_Block);
            Wall->SetRootComponent(Solid);
            Solid->RegisterComponent();
            Wall->SetActorLocation(Box.GetCenter());
        }
        FActorSpawnParameters Spawn;
        Spawn.SpawnCollisionHandlingOverride = ESpawnActorCollisionHandlingMethod::AlwaysSpawn;
        Player = Holder.World->SpawnActor<APerfectWorldPlayerCharacter>(APerfectWorldPlayerCharacter::StaticClass(),
            FTransform(Feet + FVector(0.0, 0.0, PWPlayer::CapsuleHalfHeight + 2.0)), Spawn);
        Interaction = Player != nullptr ? Player->FindComponentByClass<UPWInteractionComponent>() : nullptr;
        return Interaction != nullptr;
    }

    const PWLane::FLaneDoorSpec* FindSpec(const TCHAR* Id) const
    {
        return Scene.Doors.FindByPredicate([Id](const PWLane::FLaneDoorSpec& Spec) { return Spec.Id == FName(Id); });
    }

    APWDoorActor* Hang(const PWLane::FLaneDoorSpec& Spec)
    {
        APWDoorActor* Door = Holder.World->SpawnActor<APWDoorActor>(APWDoorActor::StaticClass(), FTransform(FRotator(0.0, Spec.ClosedYaw, 0.0), Spec.Hinge));
        if (Door != nullptr)
        {
            Door->Configure(Spec.Id, static_cast<float>(Spec.PreferredSwing), Spec.bTwoWay);
            if (UPWLaneLifeSubsystem* Life = UPWLaneLifeSubsystem::Get(Door))
            {
                Life->RegisterDoor(*Door); // as BeginPlay does: the core hears where the leaf is, and the verbs follow the core
            }
        }
        return Door;
    }

    /** Swings a leaf to the end of its motion; false when it would not start or was stopped. */
    bool Swing(APWDoorActor& Door, const bool bOpen)
    {
        if (!Door.TryMoveTo(bOpen, Player))
        {
            return false;
        }
        for (int32 Frame = 0; Frame < 60 && Door.IsMoving(); ++Frame)
        {
            Door.Tick(0.05f);
            Look();
        }
        return !Door.IsMoving() && Door.IsOpen() == bOpen && (Door.GetOpenFraction() > 0.99f) == bOpen;
    }

    /** Where the save_restart walk leaves the visitor in front of unit A. */
    void StandAtUnitA() { Player->SetActorLocation(FVector(-750.0, 601.0, Player->GetActorLocation().Z)); }

    void Face(AController& Controller, const FVector& Point)
    {
        Controller.SetControlRotation(FRotator(0.0, (Point - Player->GetPawnViewLocation()).Rotation().Yaw, 0.0));
    }

    /** One targeting evaluation, long enough after the last for the list of interactables to be rebuilt. */
    AActor* Look()
    {
        Interaction->TickComponent(2.0f * PWInteraction::CandidateRefreshSeconds, LEVELTICK_All, &Interaction->PrimaryComponentTick);
        return Interaction->GetTarget();
    }
};
} // namespace PWDoorPassageTest

// The save_restart failure of 2026-12-29. In the tall flats' 130 cm passage both unit doors' bells are in the near zone of the doorstep.
// Once the faced door's own bell falls silent (the ring was answered), the prompt must go to that door and not to the bell on the wall
// behind the visitor, although a bell (12) outranks a door (10). The passage, doors, walls and doorstep are the built ones.
IMPLEMENT_SIMPLE_AUTOMATION_TEST(FPWDoorBellOppositeTest, "PerfectWorld.DoorBell.TheFacedDoorBeatsTheBellBehindTheVisitor",
                                 EAutomationTestFlags::EditorContext | EAutomationTestFlags::ProductFilter)
bool FPWDoorBellOppositeTest::RunTest(const FString& Parameters)
{
    using namespace PWDoorPassageTest;
    FDoorPassage Passage;
    if (!TestTrue(TEXT("the passage with a player on unit A's doorstep"), Passage.Build()))
    {
        return false;
    }
    const FVector Feet = Passage.Feet;
    const PWLane::FLaneDoorSpec* UnitA = Passage.FindSpec(PWLane::NirmalDoorId);
    const PWLane::FLaneDoorSpec* UnitB = Passage.FindSpec(PWLane::SahanaDoorId);
    if (!TestTrue(TEXT("both unit doors"), UnitA != nullptr && UnitB != nullptr))
    {
        return false;
    }

    // A pawn without a controller faces world +X, so the door on that side is the faced one; the passage is symmetrical.
    const bool bAAhead = UnitA->Hinge.X > UnitB->Hinge.X;
    const PWLane::FLaneDoorSpec& Ahead = bAAhead ? *UnitA : *UnitB;
    const PWLane::FLaneDoorSpec& Behind = bAAhead ? *UnitB : *UnitA;
    UPWInteractionComponent* Interaction = Passage.Interaction;
    APWDoorActor* BehindDoor = Passage.Hang(Behind);
    APWDoorBellActor* BehindBell = BehindDoor != nullptr ? PWDoorBell::SpawnBellFor(*BehindDoor) : nullptr;
    if (!TestNotNull(TEXT("the door behind and its bell"), BehindBell))
    {
        return false;
    }
    const auto Look = [&Passage]() { return Passage.Look(); };
    TestTrue(TEXT("the bell behind is inside the near zone, which is what made it a rival"),
             FVector::Dist2D(BehindBell->GetInteractionPoint(), Passage.Player->GetActorLocation()) < PWInteraction::NearZoneCm);
    TestTrue(TEXT("with nothing ahead, the near zone still offers the bell behind"), Look() == BehindBell);

    APWDoorActor* AheadDoor = Passage.Hang(Ahead);
    APWDoorBellActor* AheadBell = AheadDoor != nullptr ? PWDoorBell::SpawnBellFor(*AheadDoor) : nullptr;
    if (!TestNotNull(TEXT("the faced door's bell"), AheadBell))
    {
        return false;
    }
    for (const APWDoorBellActor* Bell : {BehindBell, AheadBell})
    {
        TestEqual(TEXT("each bell hangs on the passage wall, 65 cm from its middle, not in the air at the nominal point"),
                  FMath::Abs(FVector::DotProduct(Bell->GetActorLocation() - Feet, Passage.Tall.Frame.U)), 65.0, 1.0);
    }
    TestTrue(TEXT("before the ring the prompt is the faced door's bell"), Look() == AheadBell);
    AheadBell->Destroy(); // what an answered ring does to the prompt: this bell has nothing more to say
    TestTrue(TEXT("after it, the prompt is the faced door"), Look() == AheadDoor);
    TestEqual(TEXT("and offers to open it"), Interaction->GetPromptVerb().ToString(), FString(TEXT("Open")));
    TestTrue(TEXT("and stays there"), Look() == AheadDoor);
    Interaction->CycleTarget();
    TestTrue(TEXT("Tab still reaches what is behind"), Interaction->GetTarget() != AheadDoor);
    return true;
}

// The next step of the same run. The shared street door stands open, so its leaf's handle is beside the visitor, nearer than the handle of the
// flat's own leaf once that has swung inwards. The prompt moved to the street door while the flat's leaf was swinging (a moving door has no
// verb) and stayed: "Close" would have shut the wrong door.
IMPLEMENT_SIMPLE_AUTOMATION_TEST(FPWDoorOpenLeavesTest, "PerfectWorld.DoorBell.ClosingTheFlatFacedNotTheOpenStreetDoorBeside",
                                 EAutomationTestFlags::EditorContext | EAutomationTestFlags::ProductFilter)
bool FPWDoorOpenLeavesTest::RunTest(const FString& Parameters)
{
    using namespace PWDoorPassageTest;
    // Looking at the flat's open leaf, as a careful player does, and still looking where its closed handle was.
    for (const bool bTurnToLeaf : {true, false})
    {
        const FString Tag = bTurnToLeaf ? TEXT("facing the open leaf: ") : TEXT("not turning: ");
        FDoorPassage Passage;
        if (!TestTrue(*(Tag + TEXT("the passage")), Passage.Build()))
        {
            return false;
        }
        const PWLane::FLaneDoorSpec* Street = Passage.FindSpec(TEXT("door.nabapara.tall_flats_front"));
        const PWLane::FLaneDoorSpec* UnitA = Passage.FindSpec(PWLane::NirmalDoorId);
        const PWLane::FLaneDoorSpec* UnitB = Passage.FindSpec(PWLane::SahanaDoorId);
        APlayerController* Controller = Passage.Holder.World->SpawnActor<APlayerController>();
        if (!TestTrue(*(Tag + TEXT("three doors and a controller")), Street != nullptr && UnitA != nullptr && UnitB != nullptr && Controller != nullptr))
        {
            return false;
        }
        Controller->Possess(Passage.Player);
        const auto Face = [&Passage, Controller](const APWDoorActor& Door) { Passage.Face(*Controller, Door.GetInteractionPoint()); };
        APWDoorActor* StreetDoor = Passage.Hang(*Street);
        APWDoorActor* DoorA = Passage.Hang(*UnitA);
        APWDoorActor* DoorB = Passage.Hang(*UnitB);
        if (!TestTrue(*(Tag + TEXT("the doors hang")), StreetDoor != nullptr && DoorA != nullptr && DoorB != nullptr && PWDoorBell::SpawnBellFor(*DoorB) != nullptr))
        {
            return false;
        }
        // From the street, as the visitor came: this door swings away from whoever opens it, so its leaf ends up inside the passage.
        Passage.Player->SetActorLocation(FVector(-750.0, 370.0, Passage.Player->GetActorLocation().Z));
        if (!TestTrue(*(Tag + TEXT("the street door opens")), Passage.Swing(*StreetDoor, true)))
        {
            return false;
        }
        Passage.StandAtUnitA();
        Face(*DoorA);
        TestTrue(*(Tag + TEXT("before opening, the prompt is the flat's door")), Passage.Look() == DoorA);
        if (!TestTrue(*(Tag + TEXT("the leaf swings")), DoorA->TryMoveTo(true, Passage.Player)))
        {
            return false;
        }
        TestTrue(*(Tag + TEXT("while it swings it offers nothing")), Passage.Look() != DoorA);
        for (int32 Frame = 0; Frame < 60 && DoorA->IsMoving(); ++Frame)
        {
            DoorA->Tick(0.05f);
            Passage.Look();
        }
        TestTrue(*(Tag + TEXT("it settles open")), !DoorA->IsMoving() && DoorA->GetOpenFraction() > 0.99f);
        if (bTurnToLeaf)
        {
            Face(*DoorA);
        }
        TestTrue(*(Tag + TEXT("the prompt returns to the flat's door")), Passage.Look() == DoorA);
        TestEqual(*(Tag + TEXT("and offers to close it")), Passage.Interaction->GetPromptVerb().ToString(), FString(TEXT("Close")));
        Face(*StreetDoor);
        TestTrue(*(Tag + TEXT("looking at the street door offers that one")), Passage.Look() == StreetDoor);
        Face(*DoorA);
        TestTrue(*(Tag + TEXT("and looking back offers the flat's again")), Passage.Look() == DoorA);
    }
    return true;
}

// The homes_round5 failure of 2026-12-29: a visitor who has left (so the bell would ring again) looks back at the open leaf to close it, and
// got the bell beside it, because a bell outranks a door. While its door stands open the bell ranks with it, so the one looked at wins.
IMPLEMENT_SIMPLE_AUTOMATION_TEST(FPWDoorOwnBellOpenTest, "PerfectWorld.DoorBell.TheBellDoesNotHideItsOwnOpenDoor",
                                 EAutomationTestFlags::EditorContext | EAutomationTestFlags::ProductFilter)
bool FPWDoorOwnBellOpenTest::RunTest(const FString& Parameters)
{
    using namespace PWDoorPassageTest;
    FDoorPassage Passage;
    if (!TestTrue(TEXT("the passage"), Passage.Build()))
    {
        return false;
    }
    const PWLane::FLaneDoorSpec* UnitA = Passage.FindSpec(PWLane::NirmalDoorId);
    APlayerController* Controller = Passage.Holder.World->SpawnActor<APlayerController>();
    APWDoorActor* Door = UnitA != nullptr ? Passage.Hang(*UnitA) : nullptr;
    APWDoorBellActor* Bell = Door != nullptr ? PWDoorBell::SpawnBellFor(*Door) : nullptr;
    if (!TestTrue(TEXT("a controller, the door and its bell"), Controller != nullptr && Bell != nullptr))
    {
        return false;
    }
    Controller->Possess(Passage.Player);
    Passage.StandAtUnitA();
    Passage.Face(*Controller, Door->GetInteractionPoint());
    TestTrue(TEXT("a visitor facing the shut door is offered the bell"), Passage.Look() == Bell);
    if (!TestTrue(TEXT("the door opens"), Passage.Swing(*Door, true)))
    {
        return false;
    }
    Passage.Face(*Controller, Door->GetInteractionPoint());
    TestTrue(TEXT("looking at the open leaf offers the door"), Passage.Look() == Door);
    TestEqual(TEXT("to close it"), Passage.Interaction->GetPromptVerb().ToString(), FString(TEXT("Close")));
    Passage.Face(*Controller, Bell->GetInteractionPoint());
    TestTrue(TEXT("looking at the bell still offers the bell"), Passage.Look() == Bell);
    Passage.Face(*Controller, Door->GetInteractionPoint());
    TestTrue(TEXT("and back"), Passage.Look() == Door);
    TestTrue(TEXT("the door shuts"), Passage.Swing(*Door, false));
    Passage.Face(*Controller, Door->GetInteractionPoint());
    TestTrue(TEXT("and the bell comes first again"), Passage.Look() == Bell);
    return true;
}

#endif // WITH_DEV_AUTOMATION_TESTS
