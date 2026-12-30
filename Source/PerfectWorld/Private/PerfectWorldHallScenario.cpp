#include "PerfectWorldHallScenario.h"

#include "Engine/Engine.h"
#include "Engine/GameViewportClient.h"
#include "Engine/World.h"
#include "Framework/Application/SlateApplication.h"
#include "GameFramework/PlayerController.h"
#include "HAL/FileManager.h"
#include "HAL/PlatformTime.h"
#include "InputKeyEventArgs.h"
#include "PerfectWorldFrontEndHUD.h"
#include "PerfectWorldHallMode.h"
#include "PerfectWorldHallPawn.h"
#include "PerfectWorldHallYard.h"
#include "PerfectWorldKeyBindings.h"
#include "PerfectWorldPresentationSettings.h"
#include "UI/PWWidgets.h"
#include "UI/SPWHallHud.h"
#include "UnrealClient.h"

THIRD_PARTY_INCLUDES_START
#undef near
#undef far
// The core's own test students. They read only what a person can see; here their wishes are turned into keys, stick and mouse.
#include "../../../Tests/HallBots.h"
THIRD_PARTY_INCLUDES_END

namespace PWAcceptance
{
namespace
{
using namespace PerfectWorld;

APWHallYard* HsYard(const UPWAcceptanceSubsystem& Sub) { return PWHall::FindYard(Sub.GetPlayWorld()); }
APWHallPawn* HsPawn(const UPWAcceptanceSubsystem& Sub)
{
    const APlayerController* Player = Sub.GetController();
    return Player != nullptr ? Cast<APWHallPawn>(Player->GetPawn()) : nullptr;
}
SPWHallHud* HsWidget(const UPWAcceptanceSubsystem& Sub)
{
    const APlayerController* Player = Sub.GetController();
    const APWHallHUD* Hud = Player != nullptr ? Cast<APWHallHUD>(Player->GetHUD()) : nullptr;
    return Hud != nullptr ? Hud->GetWidget().Get() : nullptr;
}

/** Everything goes in at the game's viewport, where the operating system's events arrive as well. */
struct FHsHands
{
    bool bPad = false;
    TSet<FKey> Down;

    void Send(const FKey& Key, const EInputEvent Event, const float Amount = 1.0f) const
    {
        if (GEngine != nullptr && GEngine->GameViewport != nullptr)
        {
            GEngine->GameViewport->InputKey(FInputKeyEventArgs(GEngine->GameViewport->Viewport, FInputDeviceId::CreateFromInternalId(0), Key, Event, Amount, false, FPlatformTime::Cycles64()));
        }
    }
    void Hold(const FKey& Key, const bool bHold)
    {
        if (bHold == Down.Contains(Key)) return;
        if (bHold) { Down.Add(Key); Send(Key, IE_Pressed); }
        else { Down.Remove(Key); Send(Key, IE_Released, 0.0f); }
    }
    void Hold(const EKbAction Action, const bool bHold) { Hold(FKbBindingStore::Get().Current().Get(Action, bPad ? EKbDevice::Gamepad : EKbDevice::Keyboard), bHold); }
    void Axis(const FKey& Key, const float Value, const float Dt) const
    {
        if (GEngine != nullptr && GEngine->GameViewport != nullptr)
        {
            GEngine->GameViewport->InputAxis(FInputKeyEventArgs(GEngine->GameViewport->Viewport, FInputDeviceId::CreateFromInternalId(0), Key, Value, Dt, 1, FPlatformTime::Cycles64()));
        }
    }
    void LetGo()
    {
        for (const FKey& Key : Down.Array()) Send(Key, IE_Released, 0.0f);
        Down.Reset();
        if (bPad) for (const FKey& Key : {EKeys::Gamepad_LeftX, EKeys::Gamepad_LeftY, EKeys::Gamepad_RightX, EKeys::Gamepad_RightY}) Axis(Key, 0.0f, 0.016f);
    }
    /** Turns the view toward an angle, no faster than a hand can. */
    void Turn(const APWHallPawn& Pawn, const float WantYaw, const float WantPitch, const float Dt, const float Fastest) const
    {
        const float Yaw = FMath::FindDeltaAngleDegrees(Pawn.GetViewYaw(), WantYaw), Pitch = WantPitch - Pawn.GetViewPitch();
        if (bPad)
        {
            const float Most = APWHallPawn::StickDegrees * FMath::Max(Dt, 0.008f);
            Axis(EKeys::Gamepad_RightX, FMath::Clamp(Yaw / Most, -1.0f, 1.0f), Dt);
            Axis(EKeys::Gamepad_RightY, FMath::Clamp(Pitch / Most, -1.0f, 1.0f), Dt);
            return;
        }
        const float Limit = Fastest * Dt;
        if (FMath::Abs(Yaw) > 0.05f) Axis(EKeys::MouseX, FMath::Clamp(Yaw, -Limit, Limit) / Pawn.DegreesPerMouseCount(), Dt);
        if (FMath::Abs(Pitch) > 0.3f) Axis(EKeys::MouseY, FMath::Clamp(Pitch * 0.2f, -Limit, Limit) / Pawn.DegreesPerMouseCount(), Dt);
    }
    /** Walks toward a heading (the core's angle). With keys only eight ways are possible; the rest is returned, to be turned by. */
    float Walk(const APWHallPawn& Pawn, const int32 HeadingDeci, const bool bGo, const float Dt)
    {
        const float Off = bGo ? FMath::FindDeltaAngleDegrees(Pawn.GetViewYaw(), APWHallYard::ToYaw(HeadingDeci)) : 0.0f; // right is positive
        if (bPad)
        {
            Axis(EKeys::Gamepad_LeftX, bGo ? FMath::Sin(FMath::DegreesToRadians(Off)) : 0.0f, Dt);
            Axis(EKeys::Gamepad_LeftY, bGo ? FMath::Cos(FMath::DegreesToRadians(Off)) : 0.0f, Dt);
            return 0.0f;
        }
        const int32 Eighth = bGo ? FMath::RoundToInt32(Off / 45.0f) : 0; // -4..4
        const int32 Size = FMath::Abs(Eighth);
        Hold(EKbAction::MoveForward, bGo && Size <= 1);
        Hold(EKbAction::MoveBack, bGo && Size >= 3);
        Hold(EKbAction::MoveRight, bGo && Eighth >= 1 && Eighth <= 3);
        Hold(EKbAction::MoveLeft, bGo && Eighth <= -1 && Eighth >= -3);
        return bGo ? Off - Eighth * 45.0f : 0.0f;
    }
};

struct FHsRun
{
    FHsHands Hands;
    bool bLamp = false;
    double PressedAt = -1.0, HoldFor = 0.0, FreeAt = 0.0;
    double Now = 0.0;
    // Pictures: what was asked for, one after the other.
    TArray<FString> Asked;
    TSet<FString> Taken;
    FString Writing;
    double WritingSince = 0.0;
    int32 QuietFrames = 0;
    // Frame times in milliseconds, without the frames around a picture.
    TArray<float> Frames;
    double LastFrame = 0.0;
    int32 Hits = 0, Parries = 0, Hurt = 0, Weak = 0, Dodges = 0, Crashes = 0, Wedges = 0;
    double TellSince[3] = {-1.0, -1.0, -1.0};
    float Turned = 0.0f;
    int32 WaitShot = 0;
    FString NextShot;
    FString LastStage; // the fight that was last on, for what is seen just after it

    void Want(const UPWAcceptanceSubsystem&, const FString& Name) { if (!Taken.Contains(Name)) { Taken.Add(Name); Asked.Add(Name); } }
    /** The same, a few frames later, when the dust is up. */
    void WantSoon(const FString& Name, const int32 InFrames) { if (!Taken.Contains(Name) && NextShot.IsEmpty()) { NextShot = Name; WaitShot = InFrames; } }

    void Pictures(const UPWAcceptanceSubsystem& Sub)
    {
        const double Clock = FPlatformTime::Seconds();
        if (LastFrame > 0.0 && QuietFrames > 6 && Writing.IsEmpty() && Asked.IsEmpty()) Frames.Add(static_cast<float>((Clock - LastFrame) * 1000.0));
        LastFrame = Clock;
        ++QuietFrames;
        if (!NextShot.IsEmpty() && --WaitShot <= 0) { const FString Name = NextShot; NextShot.Reset(); Want(Sub, Name); }
        if (!Writing.IsEmpty())
        {
            QuietFrames = 0;
            const bool bThere = !FScreenshotRequest::IsScreenshotRequested() && IFileManager::Get().FileSize(*Writing) > 0;
            if (bThere || Clock - WritingSince > 8.0) Writing.Reset();
            else return;
        }
        if (Asked.IsEmpty()) return;
        FStepRuntime Shot;
        Sub.RequestShot(Asked[0], Shot);
        Asked.RemoveAt(0);
        Writing = Shot.ShotPath;
        WritingSince = Clock;
        QuietFrames = 0;
    }
    bool PicturesDone() const { return Asked.IsEmpty() && Writing.IsEmpty() && NextShot.IsEmpty(); }
    FString FrameWords() const
    {
        if (Frames.Num() < 10) return TEXT("too few frames measured");
        TArray<float> Sorted = Frames;
        Sorted.Sort();
        double Sum = 0.0;
        for (const float F : Sorted) Sum += F;
        const auto At = [&Sorted](const double Share) { return Sorted[FMath::Clamp(static_cast<int32>(Sorted.Num() * Share), 0, Sorted.Num() - 1)]; };
        return FString::Printf(TEXT("%d frames, mean %.1f ms, median %.1f, 95%% %.1f, 99%% %.1f, longest %.1f"), Sorted.Num(), Sum / Sorted.Num(), At(0.5), At(0.95), At(0.99), Sorted.Last());
    }
};

/** One frame of play: what the bot wishes, as keys. */
void HsPlay(const UPWAcceptanceSubsystem& Sub, FHsRun& R, const APWHallYard& Yard, const APWHallPawn& Pawn, const double Dt)
{
    R.Now += Dt;
    const HallRun& Run = Yard.GetRun();
    const float Step = static_cast<float>(Dt);
    if (!IsHallFighting(Run))
    {
        R.Hands.Hold(EKbAction::FightAttack, false);
        R.Hands.Hold(EKbAction::FightGuard, false);
        R.Hands.Hold(EKbAction::FightDodge, false);
        R.Hands.Hold(EKbAction::FightTool, false);
        R.PressedAt = -1.0;
        // Back toward the middle between two fights, looking at where the dust is.
        const CombatPoint At = Yard.GetBody();
        const bool bGo = Run.BreakTicks > 0 && (FMath::Abs(At.XMm) > 3200 || FMath::Abs(At.YMm) > 1500);
        R.Hands.Walk(Pawn, CombatFacing(At, {At.XMm > 0 ? 2500 : -2500, 0}), bGo, Step);
        if (!R.bLamp || !bGo) R.Hands.Turn(Pawn, At.XMm > 0 ? 180.0f : 0.0f, -4.0f, Step, 240.0f);
        return;
    }
    const HallBots::Act Act = R.bLamp ? HallBots::Lampbearer(Run) : HallBots::Fighter(Run);
    const CombatBots::Wish& W = Act.Move;
    const CombatFight& F = Run.Fight;

    const bool bMoves = W.PaceMm > 0 || W.Dodge;
    const float Rest = R.Hands.Walk(Pawn, W.Dodge ? W.DodgeDeci : W.Heading, bMoves, Step);
    R.Hands.Turn(Pawn, APWHallYard::ToYaw(W.Facing) + Rest, -7.0f, Step, 540.0f);
    R.Hands.Hold(EKbAction::FightDodge, W.Dodge);
    R.Hands.Hold(EKbAction::FightGuard, W.Guard);

    if (R.bLamp)
    {
        // The lamp once, in the last fight's first charge, to show it; the wedge does the work.
        R.Hands.Hold(EKbAction::FightTool, Act.Wedge);
        const std::size_t Who = CombatBots::Threat(F);
        const bool bShine = Run.Stage == HallStage::Runner && Run.FightTicks > 20 && Run.LampRest == 0 && Who != 0 && F.Fighters[Who].Phase == CombatPhase::Tell && F.Fighters[Who].PhaseTick > 26 && R.Turned < 1.0f;
        R.Hands.Hold(EKbAction::FightAttack, bShine);
        if (Run.LampRest > 0) R.Turned = 1.0f;
        return;
    }
    // A tap is a light strike; held for a quarter of a second it becomes a heavy one, so it must be begun in time.
    if (R.PressedAt >= 0.0)
    {
        const bool bHeld = R.Now - R.PressedAt < R.HoldFor;
        R.Hands.Hold(EKbAction::FightAttack, bHeld);
        if (!bHeld) { R.PressedAt = -1.0; R.FreeAt = R.Now + 0.12; }
        return;
    }
    const float Aim = FMath::Abs(FMath::FindDeltaAngleDegrees(Pawn.GetViewYaw(), APWHallYard::ToYaw(W.Facing)));
    if ((W.Light || W.Heavy) && R.Now >= R.FreeAt && Aim < 25.0f)
    {
        int32 Left = 0;
        for (std::size_t I = 1; I <= F.Definition.OpponentCount; ++I)
        {
            const CombatantState& A = F.Fighters[I];
            Left = FMath::Max(Left, FMath::Max(static_cast<int32>(A.WeakTicksLeft), A.Phase == CombatPhase::Stagger ? A.PhaseLength - A.PhaseTick : 0));
        }
        const bool bHeavy = W.Heavy && Left > 40;
        R.PressedAt = R.Now;
        R.HoldFor = bHeavy ? 0.30 : 0.03;
        R.Hands.Hold(EKbAction::FightAttack, true);
    }
}

/** Asks for pictures at the moments worth seeing. */
void HsWatch(const UPWAcceptanceSubsystem& Sub, FHsRun& R, const APWHallYard& Yard)
{
    using Kind = CombatEventKind;
    const HallRun& Run = Yard.GetRun();
    static const TCHAR* const Names[] = {TEXT("1_runner"), TEXT("2_ram"), TEXT("3_pair"), TEXT("4_roller")};
    if (IsHallFighting(Run) || R.LastStage.IsEmpty()) R.LastStage = Names[FMath::Clamp(static_cast<int32>(Run.Stage), 0, 3)];
    const FString Stage = R.LastStage;
    if (IsHallFighting(Run))
    {
        for (std::size_t I = 1; I <= Run.Fight.Definition.OpponentCount; ++I)
        {
            const CombatantState& A = Run.Fight.Fighters[I];
            const bool bLash = Run.Stage == HallStage::Roller && A.MoveIndex == 1;
            const FString Move = bLash ? TEXT("_lash") : TEXT("");
            if (A.Phase == CombatPhase::Tell && A.PhaseTick * 10 > A.PhaseLength * 7) R.Want(Sub, Stage + Move + TEXT("_tell"));
            if (A.Phase == CombatPhase::Active && (bLash ? A.PhaseTick >= 2 : A.PhaseTick >= (Run.Stage == HallStage::Ram ? 3 : 8))) R.Want(Sub, Stage + Move + TEXT("_strike"));
            if (A.WeakTicksLeft > 0 && A.PhaseTick > 12) R.Want(Sub, Stage + TEXT("_open"));
        }
        if (Run.Fight.Fighters[0].MoveIndex == 3 && Run.Fight.Fighters[0].Phase == CombatPhase::Tell && Run.Fight.Fighters[0].PhaseTick > 12) R.Want(Sub, TEXT("heavy_windup"));
        if (Run.LayTicks > 0 && Run.LayTicks < 10) R.Want(Sub, TEXT("wedge_lay"));
        if (Run.LampRest > HallLampRestTicks - 12 && Run.LampRest > 0) R.Want(Sub, TEXT("lamp_open"));
        if (IsCombatExitOpen(Run.Fight) && Run.Fight.BlindTicksLeft < 80) R.Want(Sub, Stage + TEXT("_door"));
    }
    const auto New = [&Yard](int32& Known, const Kind What) { const int32 Seen = Yard.EventCount(What); const bool bNew = Seen > Known; Known = Seen; return bNew; };
    if (New(R.Parries, Kind::Parried)) R.WantSoon(Stage + TEXT("_parry"), 2);
    if (New(R.Weak, Kind::WeakPointStruck)) R.WantSoon(Stage + TEXT("_hit"), 2);
    if (New(R.Crashes, Kind::Crashed)) R.WantSoon(Stage + TEXT("_crash"), 5);
    if (New(R.Wedges, Kind::Wedged)) R.WantSoon(Stage + TEXT("_wedged"), 6);
    if (New(R.Hits, Kind::Standby)) R.WantSoon(Stage + TEXT("_broken"), Run.Stage == HallStage::Runner ? 40 : 62);
    if (New(R.Hurt, Kind::Hit)) {}
}

FStepDef HsHallReady(const TSharedRef<FHsRun>& R)
{
    FStepDef Def;
    Def.Name = TEXT("hall_ready");
    Def.TimeoutSeconds = 120.0;
    Def.Run = [R](UPWAcceptanceSubsystem& Sub, FStepRuntime& Rt) -> FStepOutcome
    {
        const APWHallYard* Yard = HsYard(Sub);
        const APWHallPawn* Pawn = HsPawn(Sub);
        const SPWHallHud* Hud = HsWidget(Sub);
        Rt.Note = FString::Printf(TEXT("yard=%d pawn=%d interface=%d"), Yard != nullptr, Pawn != nullptr, Hud != nullptr);
        if (Yard == nullptr || Pawn == nullptr || Hud == nullptr || !Yard->IsReady()) return FStepOutcome::Wait();
        if (Rt.Phase == 0) { Rt.NextPhase(); return FStepOutcome::Wait(); }
        if (Rt.InPhase() < 4.0) return FStepOutcome::Wait(); // shaders, light
        if (Rt.Phase == 1) { R->Want(Sub, R->bLamp ? TEXT("0_ready_bamboo") : TEXT("0_ready")); Rt.NextPhase(); return FStepOutcome::Wait(); }
        R->Pictures(Sub);
        if (!R->PicturesDone() || Rt.InPhase() < 4.2) return FStepOutcome::Wait();
        return FStepOutcome::Pass(FString::Printf(TEXT("room built with %d kit pieces; runner %d, ram %d, roller %d kit parts; tools from the kit: %d"), Yard->GetRoom().KitPieces(),
            Yard->GetRig(0).KitParts(), Yard->GetRig(1).KitParts(), Yard->GetRig(2).KitParts(), Yard->GetFigure().HasKitTools()));
    };
    return Def;
}

/** Presses a key for a moment, then waits until Done says so. */
FStepDef HsPress(const TSharedRef<FHsRun>& R, const FString& Name, const EKbAction Action, TFunction<bool(UPWAcceptanceSubsystem&)> Done, const FString& Shot = FString())
{
    FStepDef Def;
    Def.Name = Name;
    Def.TimeoutSeconds = 12.0;
    Def.Run = [R, Action, Done, Shot](UPWAcceptanceSubsystem& Sub, FStepRuntime& Rt) -> FStepOutcome
    {
        if (Rt.Phase == 0) { R->Hands.Hold(Action, true); Rt.NextPhase(); return FStepOutcome::Wait(); }
        if (Rt.Phase == 1 && Rt.InPhase() > 0.08) { R->Hands.Hold(Action, false); Rt.NextPhase(); return FStepOutcome::Wait(); }
        if (Rt.Phase == 2 && Done(Sub)) { if (!Shot.IsEmpty()) R->WantSoon(Shot, 12); Rt.NextPhase(); }
        R->Pictures(Sub);
        return Rt.Phase == 3 && R->PicturesDone() ? FStepOutcome::Pass(TEXT("answered")) : FStepOutcome::Wait();
    };
    return Def;
}

FStepDef HsFight(const TSharedRef<FHsRun>& R, const FString& Name, const int32 Stage)
{
    FStepDef Def;
    Def.Name = Name;
    Def.TimeoutSeconds = 240.0;
    Def.Run = [R, Stage](UPWAcceptanceSubsystem& Sub, FStepRuntime& Rt) -> FStepOutcome
    {
        const APWHallYard* Yard = HsYard(Sub);
        const APWHallPawn* Pawn = HsPawn(Sub);
        if (Yard == nullptr || Pawn == nullptr) return FStepOutcome::Fail(TEXT("the yard is gone"));
        const HallRun& Run = Yard->GetRun();
        if (Rt.Phase == 0) { Rt.LastPos.X = Run.Falls; Rt.LastPos.Y = Run.HitsTaken; Rt.LastPos.Z = Run.FightTicks; Rt.NextPhase(); }
        HsPlay(Sub, *R, *Yard, *Pawn, FMath::Min(Rt.Dt, 0.1));
        HsWatch(Sub, *R, *Yard);
        R->Pictures(Sub);
        const CombatantState& A = Run.Fight.Fighters[1];
        Rt.Note = FString::Printf(TEXT("fight %d, tick %u, me (%d, %d) resolve %d, foe (%d, %d) phase %d resolve %d latches %d, falls %d, ways %d"), static_cast<int32>(Run.Stage) + 1, Run.FightTicks, Yard->GetBody().XMm, Yard->GetBody().YMm,
            Run.Fight.Fighters[0].ResolveMilli / 1000, A.Position.XMm, A.Position.YMm, static_cast<int32>(A.Phase), A.ResolveMilli / 1000, A.Latches, Run.Falls, static_cast<int32>(Run.Fight.Outcome));
        if (Run.StagesCleared > Stage)
        {
            // The last one breaks slowly; let it.
            if (Rt.Phase == 1) Rt.NextPhase();
            if (!R->PicturesDone() || Rt.InPhase() < 1.3) return FStepOutcome::Wait();
            return FStepOutcome::Pass(FString::Printf(TEXT("%s after %.1f s; %d falls, %d hits taken; %s"), Run.Fight.Outcome == CombatOutcome::Passed ? TEXT("passed") : TEXT("won"), (Run.FightTicks - Rt.LastPos.Z) * 0.02,
                static_cast<int32>(Run.Falls - Rt.LastPos.X), static_cast<int32>(Run.HitsTaken - Rt.LastPos.Y), *R->FrameWords()));
        }
        if (Run.Outcome != HallOutcome::Running) return FStepOutcome::Fail(TEXT("the turn ended early. ") + Rt.Note);
        return FStepOutcome::Wait();
    };
    return Def;
}

FStepDef HsEnd(const TSharedRef<FHsRun>& R)
{
    FStepDef Def;
    Def.Name = TEXT("score");
    Def.TimeoutSeconds = 20.0;
    Def.Run = [R](UPWAcceptanceSubsystem& Sub, FStepRuntime& Rt) -> FStepOutcome
    {
        const APWHallYard* Yard = HsYard(Sub);
        if (Yard == nullptr) return FStepOutcome::Fail(TEXT("the yard is gone"));
        if (Rt.Phase == 0) { R->Hands.LetGo(); Rt.NextPhase(); }
        if (Rt.Phase == 1 && Rt.InPhase() > 1.5) { R->Want(Sub, TEXT("5_score")); Rt.NextPhase(); }
        R->Pictures(Sub);
        if (Rt.Phase < 2 || !R->PicturesDone()) return FStepOutcome::Wait();
        const HallRun& Run = Yard->GetRun();
        const HallScore S = HallScoreOf(Run);
        if (Run.Outcome != HallOutcome::Cleared) return FStepOutcome::Fail(TEXT("the floor was not cleared"));
        if (R->bLamp && Run.HitsLanded != 0) return FStepOutcome::Fail(TEXT("a strike was made on the way without one"));
        return FStepOutcome::Pass(FString::Printf(TEXT("score %d (fights %d, team %d, control %d, time %d), %d falls, %d hits taken, %d landed; %s"), S.Total, S.Objective, S.Team, S.Control, S.Time, Run.Falls, Run.HitsTaken, Run.HitsLanded, *R->FrameWords()));
    };
    return Def;
}

/** Stands still, eyes on the mock-up, until four falls have ended the turn; then begins again with the strike key. */
FStepDef HsFalls(const TSharedRef<FHsRun>& R)
{
    FStepDef Def;
    Def.Name = TEXT("four_falls");
    Def.TimeoutSeconds = 200.0;
    Def.Run = [R](UPWAcceptanceSubsystem& Sub, FStepRuntime& Rt) -> FStepOutcome
    {
        const APWHallYard* Yard = HsYard(Sub);
        const APWHallPawn* Pawn = HsPawn(Sub);
        if (Yard == nullptr || Pawn == nullptr) return FStepOutcome::Fail(TEXT("the yard is gone"));
        const HallRun& Run = Yard->GetRun();
        Rt.Note = FString::Printf(TEXT("outcome %d, falls %d, hits taken %d"), static_cast<int32>(Run.Outcome), Run.Falls, Run.HitsTaken);
        R->Pictures(Sub);
        if (Rt.Phase == 0)
        {
            if (IsHallFighting(Run))
            {
                R->Hands.Turn(*Pawn, APWHallYard::ToYaw(CombatFacing(Yard->GetBody(), Run.Fight.Fighters[1].Position)), -4.0f, FMath::Min(static_cast<float>(Rt.Dt), 0.1f), 240.0f);
                if (Run.HitsTaken > 0) R->WantSoon(TEXT("hurt"), 3);
            }
            else if (Run.Falls > 0) R->WantSoon(TEXT("fallen"), 40);
            if (Run.Outcome == HallOutcome::Running) return FStepOutcome::Wait();
            if (Run.Outcome != HallOutcome::FellOut || Run.Falls != 4) return FStepOutcome::Fail(TEXT("not the end that was expected. ") + Rt.Note);
            Rt.NextPhase();
            return FStepOutcome::Wait();
        }
        if (Rt.Phase == 1 && Rt.InPhase() > 2.0) { R->Want(Sub, TEXT("fell_out")); Rt.NextPhase(); return FStepOutcome::Wait(); }
        if (Rt.Phase == 2 && R->PicturesDone()) { R->Hands.Hold(EKbAction::FightAttack, true); Rt.NextPhase(); return FStepOutcome::Wait(); }
        if (Rt.Phase == 3 && Rt.InPhase() > 0.08) { R->Hands.Hold(EKbAction::FightAttack, false); Rt.NextPhase(); return FStepOutcome::Wait(); }
        if (Rt.Phase == 4 && Run.Outcome == HallOutcome::Running && Run.Falls == 0) return FStepOutcome::Pass(TEXT("four falls ended the turn; the strike key began a new one"));
        return FStepOutcome::Wait();
    };
    return Def;
}

/** Opens the menu with its key, takes its picture, and closes it again through the interface. */
FStepDef HsMenu(const TSharedRef<FHsRun>& R)
{
    FStepDef Def;
    Def.Name = TEXT("menu");
    Def.TimeoutSeconds = 20.0;
    Def.Run = [R](UPWAcceptanceSubsystem& Sub, FStepRuntime& Rt) -> FStepOutcome
    {
        const APWHallYard* Yard = HsYard(Sub);
        if (Yard == nullptr) return FStepOutcome::Fail(TEXT("the yard is gone"));
        if (Rt.Phase == 0) { R->Hands.LetGo(); R->Hands.Hold(EKbAction::Pause, true); Rt.NextPhase(); return FStepOutcome::Wait(); }
        if (Rt.Phase == 1 && Yard->IsMenuOpen()) { R->Hands.Hold(EKbAction::Pause, false); R->WantSoon(TEXT("menu"), 20); Rt.NextPhase(); }
        R->Pictures(Sub);
        if (Rt.Phase == 2 && Rt.InPhase() > 0.5 && R->PicturesDone())
        {
            const FKey Escape = EKeys::Escape;
            FSlateApplication::Get().ProcessKeyDownEvent(FKeyEvent(Escape, FModifierKeysState(), 0, false, 0, 0));
            FSlateApplication::Get().ProcessKeyUpEvent(FKeyEvent(Escape, FModifierKeysState(), 0, false, 0, 0));
            Rt.NextPhase();
        }
        if (Rt.Phase == 3 && !Yard->IsMenuOpen()) return FStepOutcome::Pass(TEXT("the menu opened with its key and closed with Escape"));
        return FStepOutcome::Wait();
    };
    return Def;
}

TSharedPtr<SWidget> HsFindTag(const TSharedRef<SWidget>& From, const FName Tag)
{
    if (From->GetTag() == Tag) return From;
    FChildren* Children = From->GetChildren();
    for (int32 I = 0; Children != nullptr && I < Children->Num(); ++I)
    {
        if (const TSharedPtr<SWidget> Found = HsFindTag(Children->GetChildAt(I), Tag)) return Found;
    }
    return nullptr;
}

/** The title's own row, chosen with the keyboard as a player would. */
FStepDef HsTitle(const TSharedRef<FHsRun>& R)
{
    FStepDef Def;
    Def.Name = TEXT("title_row");
    Def.TimeoutSeconds = 30.0;
    Def.Run = [R](UPWAcceptanceSubsystem& Sub, FStepRuntime& Rt) -> FStepOutcome
    {
        R->Pictures(Sub);
        if (Rt.Phase == 0)
        {
            TSharedPtr<SWidget> Row;
            for (const TSharedRef<SWindow>& Window : FSlateApplication::Get().GetTopLevelWindows())
            {
                Row = HsFindTag(Window, FName(TEXT("TitlePracticeHall")));
                if (Row.IsValid()) break;
            }
            Rt.Note = TEXT("the row is not on the title");
            if (!Row.IsValid() || Rt.Elapsed < 2.0) return FStepOutcome::Wait();
            const TSharedPtr<SWidget> Button = PWUI::FindFirstFocusable(Row.ToSharedRef());
            if (!Button.IsValid()) return FStepOutcome::Fail(TEXT("the row cannot be chosen"));
            PWUI::CancelPendingFocus();
            FSlateApplication::Get().SetKeyboardFocus(Button, EFocusCause::Navigation);
            R->WantSoon(TEXT("title_row"), 10);
            Rt.NextPhase();
            return FStepOutcome::Wait();
        }
        if (Rt.Phase == 1 && Rt.InPhase() > 0.3 && R->PicturesDone())
        {
            FSlateApplication::Get().ProcessKeyDownEvent(FKeyEvent(EKeys::Enter, FModifierKeysState(), 0, false, 0, 0));
            FSlateApplication::Get().ProcessKeyUpEvent(FKeyEvent(EKeys::Enter, FModifierKeysState(), 0, false, 0, 0));
            Rt.NextPhase();
        }
        return Rt.Phase == 2 && PWHall::IsHallWanted() ? FStepOutcome::Pass(TEXT("chosen with Enter")) : FStepOutcome::Wait();
    };
    return Def;
}

FStepDef HsLeave(const TSharedRef<FHsRun>& R)
{
    FStepDef Def;
    Def.Name = TEXT("back_to_title");
    Def.TimeoutSeconds = 90.0;
    Def.Run = [R](UPWAcceptanceSubsystem& Sub, FStepRuntime& Rt) -> FStepOutcome
    {
        if (Rt.Phase == 0)
        {
            const APWHallYard* Yard = HsYard(Sub);
            if (Yard == nullptr) return FStepOutcome::Fail(TEXT("the yard is gone"));
            PWHall::Leave(*Yard); // what the menu's last row does
            Rt.NextPhase();
            return FStepOutcome::Wait();
        }
        const APerfectWorldFrontEndHUD* Hud = Sub.GetHud();
        return Hud != nullptr && Hud->IsMenuOpen() && Sub.GetPawn() != nullptr && HsYard(Sub) == nullptr ? FStepOutcome::Pass(TEXT("the title is up again, with the lane behind it")) : FStepOutcome::Wait();
    };
    return Def;
}

bool HsStarted(UPWAcceptanceSubsystem& Sub) { const APWHallYard* Yard = HsYard(Sub); return Yard != nullptr && !Yard->IsReady(); }
} // namespace

void AppendPracticeHallSteps(TArray<FStepDef>& OutSteps)
{
    const TSharedRef<FHsRun> R = MakeShared<FHsRun>();
    OutSteps.Add(MakeWorldReadyStep());
    OutSteps.Add(HsTitle(R));
    OutSteps.Add(HsHallReady(R));
    OutSteps.Add(HsPress(R, TEXT("begin"), EKbAction::FightAttack, HsStarted));
    OutSteps.Add(HsFight(R, TEXT("fight_1_runner"), 0));
    OutSteps.Add(HsFight(R, TEXT("fight_2_ram"), 1));
    OutSteps.Add(HsPress(R, TEXT("third_person"), EKbAction::ToggleCamera, [](UPWAcceptanceSubsystem& Sub) { const APWHallYard* Yard = HsYard(Sub); return Yard != nullptr && !Yard->IsFirstPerson(); }));
    OutSteps.Add(HsFight(R, TEXT("fight_3_pair"), 2));
    OutSteps.Add(HsPress(R, TEXT("first_person"), EKbAction::ToggleCamera, [](UPWAcceptanceSubsystem& Sub) { const APWHallYard* Yard = HsYard(Sub); return Yard != nullptr && Yard->IsFirstPerson(); }));
    OutSteps.Add(HsFight(R, TEXT("fight_4_roller"), 3));
    OutSteps.Add(HsEnd(R));
    OutSteps.Add(HsMenu(R));
    OutSteps.Add(HsLeave(R));
}

void AppendPracticeHallLampSteps(TArray<FStepDef>& OutSteps)
{
    const TSharedRef<FHsRun> R = MakeShared<FHsRun>();
    R->bLamp = R->Hands.bPad = true;
    OutSteps.Add(HsHallReady(R));
    OutSteps.Add(HsPress(R, TEXT("take_the_lamp"), EKbAction::FightTool, [](UPWAcceptanceSubsystem& Sub) { const APWHallYard* Yard = HsYard(Sub); return Yard != nullptr && Yard->GetRun().Way == HallWay::Lamp; }, TEXT("0_ready_lamp")));
    OutSteps.Add(HsPress(R, TEXT("begin"), EKbAction::FightAttack, HsStarted));
    OutSteps.Add(HsFight(R, TEXT("fight_1_runner"), 0));
    OutSteps.Add(HsFight(R, TEXT("fight_2_ram"), 1));
    OutSteps.Add(HsFight(R, TEXT("fight_3_pair"), 2));
    OutSteps.Add(HsFight(R, TEXT("fight_4_roller"), 3));
    OutSteps.Add(HsEnd(R));
}

void AppendPracticeHallFallsSteps(TArray<FStepDef>& OutSteps)
{
    const TSharedRef<FHsRun> R = MakeShared<FHsRun>();
    OutSteps.Add(HsHallReady(R));
    OutSteps.Add(HsPress(R, TEXT("begin"), EKbAction::FightAttack, HsStarted));
    OutSteps.Add(HsFalls(R));
}
} // namespace PWAcceptance
