// The practice hall test mode: its tables of motion and its sounds are whole, its keys may share with walking keys and with nothing else,
// the body slides exactly as the core's own test students do, whole turns are played through the yard at several frame rates with nothing
// but what a player can press, reduced motion holds the camera still, and nothing of it is there unless it was asked for.
// Run in the editor under "PerfectWorld.Hall". The worlds never begin play and nothing is rendered: how it looks is for the scenarios.

#include "PerfectWorldHallYard.h"

#include "Misc/AutomationTest.h"

#if WITH_DEV_AUTOMATION_TESTS

#include "Engine/World.h"
#include "GameFramework/InputSettings.h"
#include "PerfectWorldHallEffects.h"
#include "PerfectWorldHallMode.h"
#include "PerfectWorldHallPawn.h"
#include "PerfectWorldKeyBindings.h"
#include "PerfectWorldLaneLifeSubsystem.h"
#include "PerfectWorldPresentationSettings.h"
#include "UI/PWWidgets.h"
#include "UI/SPWTitleScreen.h"

THIRD_PARTY_INCLUDES_START
#undef near
#undef far
#include "../../../Tests/HallBots.h"
THIRD_PARTY_INCLUDES_END

namespace PWHallTest
{
using namespace PerfectWorld;

constexpr EAutomationTestFlags Flags = EAutomationTestFlags::EditorContext | EAutomationTestFlags::ProductFilter;

struct FHtWorld
{
    UWorld* World = nullptr;
    APWHallYard* Yard = nullptr;
    FHtWorld()
    {
        World = UWorld::CreateWorld(EWorldType::Game, false);
        Yard = World != nullptr ? World->SpawnActor<APWHallYard>() : nullptr;
        if (Yard != nullptr) Yard->Prepare();
    }
    ~FHtWorld() { if (World != nullptr) World->DestroyWorld(false); }
    FHtWorld(const FHtWorld&) = delete;
    FHtWorld& operator=(const FHtWorld&) = delete;
};

/** A student who has a stick to walk with, a view to turn, and buttons. */
struct FHtStudent
{
    float Yaw = 0.0f;
    double Now = 0.0, PressedAt = -1.0, HoldFor = 0.0, FreeAt = 0.0;

    FPWHallPresses Press(const HallRun& Run, const bool bLamp, const float Delta)
    {
        Now += Delta;
        FPWHallPresses Out;
        if (!IsHallFighting(Run)) { PressedAt = -1.0; return Out; }
        const HallBots::Act Act = bLamp ? HallBots::Lampbearer(Run) : HallBots::Fighter(Run);
        const float Want = APWHallYard::ToYaw(Act.Move.Facing);
        Yaw = FRotator3f::NormalizeAxis(Yaw + FMath::Clamp(FMath::FindDeltaAngleDegrees(Yaw, Want), -720.0f * Delta, 720.0f * Delta));
        if (Act.Move.PaceMm > 0 || Act.Move.Dodge)
        {
            const float Off = FMath::DegreesToRadians(FMath::FindDeltaAngleDegrees(Yaw, APWHallYard::ToYaw(Act.Move.Dodge ? Act.Move.DodgeDeci : Act.Move.Heading)));
            Out.Move = FVector2D(FMath::Sin(Off), FMath::Cos(Off));
        }
        Out.bGuard = Act.Move.Guard;
        Out.bDodge = Act.Move.Dodge;
        Out.bTool = Act.Wedge;
        if (PressedAt >= 0.0)
        {
            Out.bAttack = Now - PressedAt < HoldFor;
            if (!Out.bAttack) { PressedAt = -1.0; FreeAt = Now + 0.1; }
        }
        else if ((Act.Move.Light || Act.Move.Heavy) && Now >= FreeAt)
        {
            int32 Left = 0;
            for (std::size_t I = 1; I <= Run.Fight.Definition.OpponentCount; ++I)
            {
                const CombatantState& A = Run.Fight.Fighters[I];
                Left = FMath::Max(Left, FMath::Max(static_cast<int32>(A.WeakTicksLeft), A.Phase == CombatPhase::Stagger ? A.PhaseLength - A.PhaseTick : 0));
            }
            PressedAt = Now;
            HoldFor = Act.Move.Heavy && Left > 40 ? 0.28 : 0.02;
            Out.bAttack = Out.bAttackStarted = true;
        }
        return Out;
    }
};

bool IsWhole(const FTransform& T) { return !T.ContainsNaN() && T.GetLocation().Size() < 5000.0; }
} // namespace PWHallTest

IMPLEMENT_SIMPLE_AUTOMATION_TEST(FHallMotionTest, "PerfectWorld.Hall.EveryClipGivesAWholePose", PWHallTest::Flags)
bool FHallMotionTest::RunTest(const FString& Parameters)
{
    using namespace PWHall;
    const TCHAR* const Clips[3][8] = {{TEXT("idle"), TEXT("run"), TEXT("tell"), TEXT("charge"), TEXT("skid"), TEXT("stagger"), TEXT("break"), nullptr},
        {TEXT("idle"), TEXT("walk"), TEXT("tell_swing"), TEXT("swing"), TEXT("recover"), TEXT("stagger"), TEXT("break"), nullptr},
        {TEXT("idle"), TEXT("tell"), TEXT("charge"), TEXT("brake"), TEXT("blinded"), TEXT("wedged"), TEXT("break"), nullptr}};
    TestEqual(TEXT("three beings"), MotionTables().RigCount, 3);
    for (int32 B = 0; B < 3; ++B)
    {
        const EBeing Being = static_cast<EBeing>(B);
        for (const TCHAR* Clip : Clips[B])
        {
            if (Clip == nullptr) break;
            const FMotionClip* Found = FindMotionClip(Being, Clip);
            if (!TestNotNull(FString::Printf(TEXT("being %d has the clip %s"), B, Clip), Found)) continue;
            bool bWhole = true;
            for (float T = 0.0f; T <= Found->Seconds * 1.5f; T += 0.07f)
            {
                FPose Pose;
                TArray<FTransform, TInlineAllocator<20>> Joints;
                bWhole &= SamplePose(Being, Clip, T, Pose);
                ComposePose(Being, Pose, Joints);
                bWhole &= Joints.Num() == MotionRig(Being).Joints;
                for (const FTransform& J : Joints) bWhole &= !J.ContainsNaN() && J.GetLocation().Size() < 600.0;
            }
            TestTrue(FString::Printf(TEXT("being %d, clip %s: every joint stays with the body"), B, Clip), bWhole);
        }
    }
    FPose None;
    TestFalse(TEXT("an unknown clip says so"), SamplePose(EBeing::Ram, TEXT("no_such_clip"), 0.0f, None));
    // The bamboo keeps its length and never turns inside out from one frame to the next while it can land.
    bool bSmooth = true;
    for (int32 Move = 0; Move < 4; ++Move)
    {
        FStaffPose Last = SwingPose(Move, 0.0f);
        for (float P = 0.02f; P <= 3.0f; P += 0.02f)
        {
            const FStaffPose Now = SwingPose(Move, P);
            bSmooth &= FMath::IsNearlyEqual(Now.Tip.Size(), 1.0, 0.001) && FVector::Dist(Now.Tip, Last.Tip) < 0.35 && FVector::Dist(Now.Centre, Last.Centre) < 12.0;
            Last = Now;
        }
        const FStaffPose A = SwingPose(Move, 1.05f), Z = SwingPose(Move, 1.95f);
        if (Move != 2) TestTrue(FString::Printf(TEXT("strike %d crosses the sight the way the rules sweep"), Move), Move == 1 ? A.Tip.Y < -0.3 && Z.Tip.Y > 0.3 : A.Tip.Y > 0.3 && Z.Tip.Y < -0.3);
    }
    TestTrue(TEXT("the strikes are smooth"), bSmooth);
    return true;
}

IMPLEMENT_SIMPLE_AUTOMATION_TEST(FHallSoundTest, "PerfectWorld.Hall.EverySoundIsMadeAndNoneIsCut", PWHallTest::Flags)
bool FHallSoundTest::RunTest(const FString& Parameters)
{
    for (int32 I = 0; I < static_cast<int32>(EPWHallSound::Count); ++I)
    {
        const TArray<int16>& Samples = PWHall::SoundSamples(static_cast<EPWHallSound>(I));
        int32 Peak = 0, Clipped = 0;
        for (const int16 S : Samples) { Peak = FMath::Max(Peak, FMath::Abs(static_cast<int32>(S))); Clipped += FMath::Abs(static_cast<int32>(S)) >= 32760 ? 1 : 0; }
        TestTrue(FString::Printf(TEXT("sound %d is between 0.03 and 4 seconds long"), I), Samples.Num() > PWHall::SoundRate * 3 / 100 && Samples.Num() < PWHall::SoundRate * 4);
        TestTrue(FString::Printf(TEXT("sound %d can be heard"), I), Peak > 3000);
        TestTrue(FString::Printf(TEXT("sound %d is not cut off"), I), Clipped < Samples.Num() / 200 + 1);
        TestTrue(FString::Printf(TEXT("sound %d ends quietly"), I), !Samples.IsEmpty() && FMath::Abs(static_cast<int32>(Samples.Last())) < 2500);
    }
    return true;
}

IMPLEMENT_SIMPLE_AUTOMATION_TEST(FHallMouseTest, "PerfectWorld.Hall.AHandsWidthOfMouseTurnsTheStudentRound", PWHallTest::Flags)
bool FHallMouseTest::RunTest(const FString& Parameters)
{
    // The engine scales the mouse before the hall sees it. An ordinary mouse gives 800 to 1600 counts an inch, so two inches must turn
    // somewhere between a quarter and a whole circle at the setting the game starts with.
    const UInputSettings* Settings = GetDefault<UInputSettings>();
    float Scale = 0.0f;
    for (const FInputAxisConfigEntry& Entry : Settings->AxisConfig) if (Entry.AxisKeyName == EKeys::MouseX.GetFName()) Scale = Entry.AxisProperties.Sensitivity;
    TestTrue(TEXT("the engine's own scale is known"), Scale > 0.0f);
    const float PerCount = APWHallPawn::MouseDegrees * Scale * (Settings->bEnableFOVScaling ? Settings->FOVScale * 88.0f : 1.0f);
    TestTrue(FString::Printf(TEXT("1600 counts turn %.0f degrees"), PerCount * 1600.0f), PerCount * 1600.0f > 90.0f && PerCount * 1600.0f < 360.0f);
    return true;
}

IMPLEMENT_SIMPLE_AUTOMATION_TEST(FHallKeysTest, "PerfectWorld.Hall.KeysShareOnlyWithWhatIsNeverReadBesideThem", PWHallTest::Flags)
bool FHallKeysTest::RunTest(const FString& Parameters)
{
    TestTrue(TEXT("strike and any click elsewhere"), KbShareKeys(EKbAction::FightAttack, EKbAction::Interact));
    TestTrue(TEXT("dodge and jump"), KbShareKeys(EKbAction::Jump, EKbAction::FightDodge));
    for (const EKbAction Used : {EKbAction::MoveForward, EKbAction::MoveBack, EKbAction::MoveLeft, EKbAction::MoveRight, EKbAction::Run, EKbAction::ToggleCamera, EKbAction::Pause})
    {
        TestFalse(TEXT("not with a key that the hall reads too"), KbShareKeys(EKbAction::FightDodge, Used));
        TestFalse(TEXT("nor the other way round"), KbShareKeys(Used, EKbAction::FightDodge));
    }
    TestFalse(TEXT("two of the fight never share"), KbShareKeys(EKbAction::FightAttack, EKbAction::FightGuard));
    TestFalse(TEXT("two of walking never share"), KbShareKeys(EKbAction::Jump, EKbAction::Interact));
    const FKbBindingSet Default;
    for (int32 A = 0; A < KbActionCount; ++A)
    {
        for (int32 D = 0; D < KbDeviceCount; ++D)
        {
            const FKey Key = Default.Get(static_cast<EKbAction>(A), static_cast<EKbDevice>(D));
            if (Key == EKeys::Gamepad_Left2D) continue; // the stick, which all four ways of walking share and nobody can change
            EKbAction Holder = EKbAction::Count;
            TestFalse(FString::Printf(TEXT("the default of %s collides with nothing"), KbInfo(static_cast<EKbAction>(A)).Id), Key.IsValid() && Default.FindHolder(static_cast<EKbAction>(A), static_cast<EKbDevice>(D), Key, Holder));
        }
    }
    TestEqual(TEXT("the left mouse button strikes"), Default.Get(EKbAction::FightAttack, EKbDevice::Keyboard), EKeys::LeftMouseButton);
    TestEqual(TEXT("but it cannot be given to walking"), FKbBindingSet::Judge(EKbAction::Jump, EKbDevice::Keyboard, EKeys::LeftMouseButton), EKbSetResult::NotAllowed);
    FKbBindingSet Changed;
    TestEqual(TEXT("a strike on F is taken"), Changed.Set(EKbAction::FightAttack, EKbDevice::Keyboard, EKeys::F, false), EKbSetResult::Applied);
    TestEqual(TEXT("a dodge on W is refused: the hall walks with it"), Changed.Set(EKbAction::FightDodge, EKbDevice::Keyboard, EKeys::W, false), EKbSetResult::Conflict);
    FKbBindingSet Read;
    TestTrue(TEXT("the change can be saved and read"), Read.FromText(Changed.ToText()) && Read == Changed);
    return true;
}

IMPLEMENT_SIMPLE_AUTOMATION_TEST(FHallSlideTest, "PerfectWorld.Hall.TheBodySlidesAsTheRulesTestStudentsDo", PWHallTest::Flags)
bool FHallSlideTest::RunTest(const FString& Parameters)
{
    using namespace PerfectWorld;
    FRandomStream Dice(4711);
    int32 Same = 0, Tried = 0, Stopped = 0;
    HallRun Run = StartHall(HallWay::Bamboo, CombatEnvelope(), 77);
    HallBots::Student Bot;
    for (int32 Tick = 0; Tick < 14000 && Run.Outcome == HallOutcome::Running; ++Tick)
    {
        const HallBots::Act Act = HallBots::Fighter(Run);
        for (int32 Extra = 0; Extra < 3; ++Extra)
        {
            // From where the bot stands, in any direction, into walls, bodies and the shut door.
            const CombatPoint From = Extra == 0 ? Bot.At : CombatPoint{Dice.RandRange(-7000, 6890), Dice.RandRange(-4500, 4500)};
            const CombatPoint Step{Dice.RandRange(-150, 150), Dice.RandRange(-150, 150)};
            const CombatPoint Next{From.XMm + Step.XMm, From.YMm + Step.YMm};
            CombatPoint Want = From;
            for (const CombatPoint To : {Next, CombatPoint{Next.XMm, From.YMm}, CombatPoint{From.XMm, Next.YMm}})
            {
                if (HallBots::HallFits(Run, From, To)) { Want = To; break; }
            }
            const CombatPoint Got = APWHallYard::SlideBody(Run, false, From, Step);
            ++Tried;
            Same += Got == Want ? 1 : 0;
            Stopped += Got == From ? 1 : 0;
        }
        const HallInput In = HallBots::InputFor(Run, Bot, Act);
        HallEvents Out;
        StepHall(Run, In, Out);
    }
    TestEqual(TEXT("every step ends where the test students' own would"), Same, Tried);
    TestTrue(TEXT("and some of them were stopped"), Stopped > 20);
    // Whoever has gone through the far door can come back between the fights.
    const HallRun Break = StartHall(HallWay::Bamboo, CombatEnvelope(), 1);
    TestEqual(TEXT("back out of the doorway"), APWHallYard::SlideBody(Break, false, {7000, 0}, {-80, 0}).XMm, 6920);
    TestEqual(TEXT("but not further out"), APWHallYard::SlideBody(Break, false, {6950, 0}, {40, 0}).XMm, 6950);
    return true;
}

IMPLEMENT_COMPLEX_AUTOMATION_TEST(FHallTurnTest, "PerfectWorld.Hall.AWholeTurnIsPlayedThroughTheYard", PWHallTest::Flags)
void FHallTurnTest::GetTests(TArray<FString>& OutNames, TArray<FString>& OutCommands) const
{
    for (const TCHAR* Way : {TEXT("bamboo"), TEXT("lamp")})
    {
        for (const TCHAR* Rate : {TEXT("30"), TEXT("60"), TEXT("144"), TEXT("uneven")})
        {
            OutNames.Add(FString::Printf(TEXT("%s_%s"), Way, Rate));
            OutCommands.Add(FString::Printf(TEXT("%s %s"), Way, Rate));
        }
    }
}
bool FHallTurnTest::RunTest(const FString& Parameters)
{
    using namespace PWHallTest;
    const bool bLamp = Parameters.Contains(TEXT("lamp")), bUneven = Parameters.Contains(TEXT("uneven"));
    const float Rate = Parameters.Contains(TEXT("144")) ? 144.0f : Parameters.Contains(TEXT("30")) ? 30.0f : 60.0f;
    FHtWorld W;
    if (!TestNotNull(TEXT("yard"), W.Yard)) return false;
    APWHallYard& Yard = *W.Yard;
    TestTrue(TEXT("it waits for the student"), Yard.IsReady());
    for (int32 I = 0; I < 60; ++I) Yard.Advance(1.0f / 60.0f, FPWHallPresses(), 0.0f);
    TestTrue(TEXT("however long"), Yard.IsReady() && Yard.GetRun().BreakTicks == HallBreakTicks);
    if (bLamp) Yard.SetWay(HallWay::Lamp);
    FPWHallPresses Begin;
    Begin.bAttack = Begin.bAttackStarted = true;
    Yard.Advance(1.0f / Rate, Begin, 0.0f);
    TestFalse(TEXT("the first strike begins it"), Yard.IsReady());

    FHtStudent Student;
    FRandomStream Dice(9);
    double Spent = 0.0;
    bool bWhole = true, bShares = true;
    int32 Frames = 0;
    FString Bad;
    while (Yard.GetRun().Outcome == HallOutcome::Running && Spent < 420.0)
    {
        const float Delta = bUneven ? Dice.FRandRange(0.005f, 0.045f) : 1.0f / Rate;
        Spent += Delta;
        const FPWHallPresses Presses = Student.Press(Yard.GetRun(), bLamp, Delta);
        Yard.Advance(Delta, Presses, Student.Yaw);
        if (++Frames % 5 != 0) continue;
        FPWHallView View;
        Yard.FillView(View);
        const auto Share = [](const float X) { return X >= -0.001f && X <= 1.001f; };
        bShares &= Share(View.Resolve) && Share(View.Breath) && Share(View.TellShare) && Share(View.OpenShare) && Share(View.ExitShare) && Share(View.LampReady) && Share(View.WedgeReady);
        for (const FPWHallFoeView& Foe : View.Foes) bShares &= Share(Foe.Resolve) && !Foe.Name.IsEmpty() && Foe.Latches <= Foe.LatchesMax;
        bShares &= !View.bTell || (!View.TellName.IsEmpty() && !View.TellAdvice.IsEmpty());
        for (const USceneComponent* Part : TInlineComponentArray<USceneComponent*>(&Yard))
        {
            if (!IsWhole(Part->GetComponentTransform())) { bWhole = false; Bad = Part->GetName(); }
        }
        bWhole &= !Yard.EyeNow().ContainsNaN() && Yard.EyeNow().Z > 30.0 && Yard.EyeNow().Z < 175.0;
    }
    const HallRun& Run = Yard.GetRun();
    AddInfo(FString::Printf(TEXT("%s: %.0f s, score %d, %d falls, %d hits taken, %d landed"), *Parameters, Spent, HallScoreOf(Run).Total, Run.Falls, Run.HitsTaken, Run.HitsLanded));
    TestEqual(TEXT("all four fights are done"), Run.Outcome, HallOutcome::Cleared);
    TestTrue(TEXT("the core calls the run valid"), IsHallValid(Run));
    TestTrue(TEXT("no fall, or one"), Run.Falls <= 1);
    if (bLamp) TestEqual(TEXT("not one strike"), Run.HitsLanded, 0);
    TestTrue(TEXT("everything shown stays in the room: ") + Bad, bWhole);
    TestTrue(TEXT("every share on the screen is one"), bShares);
    // The rules had their own time: fifty ticks a second, less the hit pauses, whatever the frame rate.
    TestTrue(TEXT("no tick was gained"), Yard.GetTicks() <= static_cast<uint32>((Spent + 1.1) * 50.0) + 2u);
    TestTrue(TEXT("and few were lost"), Yard.GetTicks() >= static_cast<uint32>(Spent * 50.0 * 0.90));

    // The card stays a moment, then a strike starts the next turn.
    for (int32 I = 0; I < 90; ++I) Yard.Advance(1.0f / 60.0f, FPWHallPresses(), 0.0f);
    Yard.Advance(1.0f / 60.0f, Begin, 0.0f);
    TestTrue(TEXT("once more, with the same tool"), Yard.IsReady() && Yard.GetRun().StagesCleared == 0 && Yard.GetRun().Way == (bLamp ? HallWay::Lamp : HallWay::Bamboo));
    return true;
}

IMPLEMENT_SIMPLE_AUTOMATION_TEST(FHallPauseTest, "PerfectWorld.Hall.TheMenuStopsTheYardAndAFallStartsTheFightAgain", PWHallTest::Flags)
bool FHallPauseTest::RunTest(const FString& Parameters)
{
    using namespace PWHallTest;
    FHtWorld W;
    if (!TestNotNull(TEXT("yard"), W.Yard)) return false;
    APWHallYard& Yard = *W.Yard;
    FPWHallPresses Begin;
    Begin.bAttack = Begin.bAttackStarted = true;
    Yard.Advance(0.02f, Begin, 0.0f);
    for (int32 I = 0; I < 200; ++I) Yard.Advance(0.02f, FPWHallPresses(), 0.0f);
    TestTrue(TEXT("the first fight is on"), IsHallFighting(Yard.GetRun()));
    const uint32 Before = Yard.GetTicks();
    const HallRun Held = Yard.GetRun();
    Yard.SetMenuOpen(true);
    for (int32 I = 0; I < 300; ++I) Yard.Advance(0.02f, FPWHallPresses(), 0.0f);
    TestTrue(TEXT("nothing moves behind the menu"), Yard.GetTicks() == Before && Yard.GetRun() == Held);
    Yard.SetMenuOpen(false);
    Yard.Advance(0.02f, FPWHallPresses(), 0.0f);
    TestTrue(TEXT("and no time is owed after it"), Yard.GetTicks() <= Before + 2);
    // Somebody who only stands there falls four times, and that ends the turn.
    for (int32 I = 0; I < 50 * 400 && Yard.GetRun().Outcome == HallOutcome::Running; ++I) Yard.Advance(0.02f, FPWHallPresses(), 0.0f);
    TestEqual(TEXT("four falls"), Yard.GetRun().Outcome, HallOutcome::FellOut);
    FPWHallView View;
    Yard.FillView(View);
    TestTrue(TEXT("the card knows"), View.State == FPWHallView::EState::Ended && View.Falls == HallFallLimit);
    return true;
}

IMPLEMENT_SIMPLE_AUTOMATION_TEST(FHallStillTest, "PerfectWorld.Hall.ReducedMotionHoldsTheCameraStill", PWHallTest::Flags)
bool FHallStillTest::RunTest(const FString& Parameters)
{
    PWHallTest::FHtWorld W;
    if (!TestNotNull(TEXT("world"), W.World)) return false;
    APWHallPawn* Pawn = W.World->SpawnActor<APWHallPawn>();
    if (!TestNotNull(TEXT("pawn"), Pawn)) return false;
    UPerfectWorldPresentationSettings& Settings = UPerfectWorldPresentationSettings::Get();
    const bool bWas = Settings.IsReducedMotion();
    const FVector Eye(0.0, 0.0, 158.0);
    const auto Wander = [&]()
    {
        double Most = 0.0;
        Pawn->Kick(FRotator(4.0, 4.0, 4.0), FVector(8.0, 8.0, 8.0));
        Pawn->Shake(1.0f);
        for (int32 I = 0; I < 40; ++I) { Pawn->PlaceCamera(Eye, 0.0f, 0.016f); Most = FMath::Max(Most, FVector::Dist(Pawn->CameraLocation(), Eye)); }
        return Most;
    };
    Settings.SetReducedMotion(true);
    TestTrue(TEXT("no kick and no shake under reduced motion"), Wander() < 0.01 && Pawn->ShakeNow() == 0.0f);
    Settings.SetReducedMotion(false);
    TestTrue(TEXT("some of both without it"), Wander() > 0.5);
    Settings.SetReducedMotion(bWas);
    // The third person's camera never leaves the room, wherever the student stands and looks.
    Pawn->SetFirstPerson(false);
    bool bInside = true;
    for (int32 I = 0; I < 400; ++I)
    {
        Pawn->SetView(I * 37.0f, -70.0f + (I * 13) % 140);
        const FVector At((I % 5 - 2) * 349.0, (I % 3 - 1) * 449.0, 158.0);
        Pawn->PlaceCamera(At, 0.0f, 0.1f);
        const FVector C = Pawn->CameraLocation();
        bInside &= FMath::Abs(C.X) < PWHall::RoomHalfX && FMath::Abs(C.Y) < PWHall::RoomHalfY && C.Z > 5.0 && C.Z < PWHall::RoomHeight;
    }
    TestTrue(TEXT("the camera stays inside the walls"), bInside);
    return true;
}

IMPLEMENT_SIMPLE_AUTOMATION_TEST(FHallEntryTest, "PerfectWorld.Hall.ItIsThereOnlyWhenAskedFor", PWHallTest::Flags)
bool FHallEntryTest::RunTest(const FString& Parameters)
{
    const bool bWas = PWHall::IsHallWanted();
    PWHall::SetWantedForTest(false);
    {
        UWorld* World = UWorld::CreateWorld(EWorldType::Game, false);
        TestNotNull(TEXT("an ordinary world has its lane services"), UPWLaneLifeSubsystem::Get(World));
        World->DestroyWorld(false);
    }
    PWHall::SetWantedForTest(true);
    {
        UWorld* World = UWorld::CreateWorld(EWorldType::Game, false);
        TestNull(TEXT("the hall's world has none, so no life can be touched"), UPWLaneLifeSubsystem::Get(World));
        World->DestroyWorld(false);
    }
    PWHall::SetWantedForTest(bWas);

    const PWTitleR5::FTitleSaves NoSaves;
    const auto Has = [&NoSaves](const bool bBound)
    {
        int32 Presses = 0;
        const TSharedRef<SPWTitleScreen> Title = bBound
            ? SNew(SPWTitleScreen, nullptr).Saves(&NoSaves).OnPracticeHall(FSimpleDelegate::CreateLambda([&Presses]() { ++Presses; }))
            : SNew(SPWTitleScreen, nullptr).Saves(&NoSaves);
        TFunction<bool(const TSharedRef<SWidget>&)> Find = [&Find](const TSharedRef<SWidget>& From)
        {
            if (From->GetTag() == FName(TEXT("TitlePracticeHall"))) return true;
            FChildren* Children = From->GetChildren();
            for (int32 I = 0; Children != nullptr && I < Children->Num(); ++I) if (Find(Children->GetChildAt(I))) return true;
            return false;
        };
        return Find(Title);
    };
    TestTrue(TEXT("the title offers the row when it is bound"), Has(true));
    TestFalse(TEXT("and does not otherwise"), Has(false));
    return true;
}

#endif // WITH_DEV_AUTOMATION_TESTS
