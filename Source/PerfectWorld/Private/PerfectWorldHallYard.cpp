#include "PerfectWorldHallYard.h"

#include "Components/StaticMeshComponent.h"
#include "Engine/World.h"
#include "GameFramework/PlayerController.h"
#include "PerfectWorldArt.h"
#include "PerfectWorldHallEffects.h"
#include "PerfectWorldPresentationSettings.h"

#define LOCTEXT_NAMESPACE "PWHallYard"

using namespace PerfectWorld;
using PWHall::EBeing;
using PWHall::FBeingState;

namespace
{
constexpr int32 HyRunMm = 80, HySlowMm = 28; // a tick: the student's running and walking speed, as in the lane
constexpr double HyEye = 158.0;

bool HyNear(const CombatPoint A, const CombatPoint B, const int64 Mm)
{
    const int64 X = static_cast<int64>(A.XMm) - B.XMm, Y = static_cast<int64>(A.YMm) - B.YMm;
    return X * X + Y * Y <= Mm * Mm;
}
int64 HyApart(const CombatPoint A, const CombatPoint B)
{
    const int64 X = static_cast<int64>(A.XMm) - B.XMm, Y = static_cast<int64>(A.YMm) - B.YMm;
    return X * X + Y * Y;
}
float HyEase(const float X)
{
    const float C = FMath::Clamp(X, 0.0f, 1.0f);
    return C * C * (3.0f - 2.0f * C);
}
bool HyFits(const HallRun& Run, const bool bFree, const CombatPoint From, const CombatPoint To)
{
    if (bFree || !IsHallFighting(Run))
    {
        // Whoever has just gone through the door may come back in.
        return To.XMm >= -7000 && (To.XMm <= 6899 || (From.XMm > 6899 && To.XMm <= From.XMm)) && To.YMm >= -4500 && To.YMm <= 4500;
    }
    const CombatFight& F = Run.Fight;
    const EncounterDef& D = F.Definition;
    if (To.XMm < D.ArenaMin.XMm || To.XMm > D.ArenaMax.XMm || To.YMm < D.ArenaMin.YMm || To.YMm > D.ArenaMax.YMm)
    {
        return false;
    }
    if (D.HasExit && From.XMm < D.ExitXMm && To.XMm >= D.ExitXMm && !(IsCombatExitOpen(F) && To.YMm >= D.ExitMinYMm && To.YMm <= D.ExitMaxYMm))
    {
        return false;
    }
    for (std::size_t I = 1; I <= D.OpponentCount; ++I)
    {
        const CombatPoint At = F.Fighters[I].Position;
        if (CombatBodyOf(F, I) != 0 && HyNear(To, At, CombatBodyMm + CombatBodyOf(F, I)) && HyApart(To, At) <= HyApart(From, At))
        {
            return false;
        }
    }
    return true;
}
double HyChest(const int32 Rig) { return Rig == 0 ? 62.0 : Rig == 1 ? 96.0 : 100.0; }
} // namespace

int32 APWHallYard::WarningPermille = 1000;
float APWHallYard::TextScale = 1.0f;

APWHallYard::APWHallYard()
{
    PrimaryActorTick.bCanEverTick = true;
    PrimaryActorTick.TickGroup = TG_PostPhysics; // after the controller has read the keys and before the camera is used
    SetRootComponent(CreateDefaultSubobject<USceneComponent>(TEXT("Root")));
    Effects = CreateDefaultSubobject<UPWHallEffects>(TEXT("Effects"));
}

void APWHallYard::BeginPlay()
{
    Super::BeginPlay();
    Prepare();
}

void APWHallYard::Prepare()
{
    if (Room.IsBuilt())
    {
        return;
    }
    Room.Build(*this);
    for (int32 I = 0; I < 3; ++I)
    {
        Rigs[I].Build(*this, static_cast<EBeing>(I));
        Rigs[I].SetVisible(false);
    }
    Figure.Build(*this);
    Effects->Build();
    if (UStaticMesh* Mesh = PWArt::Piece(FName(TEXT("kit.practice.wedge"))))
    {
        UStaticMeshComponent* Part = PWHall::AddShape(*this, PWHall::EShape::Box, FTransform::Identity, nullptr);
        Part->SetStaticMesh(Mesh);
        LaidWedge = Part;
    }
    else
    {
        LaidWedge = PWHall::AddShape(*this, PWHall::EShape::Cone, FTransform::Identity, PWHall::Painted(*this, FColor(170, 128, 70)));
    }
    LaidWedge->SetVisibility(false);
    Restart();
}

void APWHallYard::Restart()
{
    const HallWay Way = Run.Outcome == HallOutcome::Invalid ? HallWay::Bamboo : Run.Way;
    CombatEnvelope Envelope;
    Envelope.TellPermille = WarningPermille;
    ++Turn;
    Run = StartHall(Way, Envelope, 0x5057ull * 1000003ull + Turn);
    Sampler = CombatSampler();
    Body = BodyWas = CombatPoint{-2500, 0};
    bReady = true;
    bBeginAsked = bFallen = bLock = false;
    LampAsked = WedgeAsked = 0;
    MessageLeft = HurtLeft = EndedFor = LampOpen = LampHold = 0.0f;
    PlayerPhase = CombatPhase::Idle;
    for (FFoe& Foe : Foes) Foe = FFoe();
    for (PWHall::FHallRig& Rig : Rigs) { Rig.Reset(); Rig.SetVisible(false); }
    Effects->Clear();
    if (Student.IsValid()) Student->SetView(0.0f, -4.0f);
    Room.SetRack(Way == HallWay::Lamp, Way == HallWay::Bamboo);
    Room.SetScoreText(TEXT("alone, four fights\nno fall is a shame"));
}

void APWHallYard::SetWay(const HallWay Way)
{
    if (ChooseHallWay(Run, Way))
    {
        Room.SetRack(Way == HallWay::Lamp, Way == HallWay::Bamboo);
        Effects->Play(EPWHallSound::Wood, EyeShown, 0.7f);
        Figure.Push(FVector(0.0, 0.0, -14.0));
    }
}

void APWHallYard::SetMenuOpen(const bool bOpen)
{
    bMenu = bOpen;
    if (Student.IsValid()) Student->SetPlayBlocked(bOpen);
}

bool APWHallYard::IsFirstPerson() const
{
    return !Student.IsValid() || Student->IsFirstPerson();
}

CombatPoint APWHallYard::SlideBody(const HallRun& Run, const bool bFree, const CombatPoint From, const CombatPoint Step)
{
    const CombatPoint Next{From.XMm + Step.XMm, From.YMm + Step.YMm};
    for (const CombatPoint To : {Next, CombatPoint{Next.XMm, From.YMm}, CombatPoint{From.XMm, Next.YMm}})
    {
        if (HyFits(Run, bFree, From, To)) return To;
    }
    return From;
}

void APWHallYard::Tick(const float DeltaSeconds)
{
    Super::Tick(DeltaSeconds);
    if (!Student.IsValid())
    {
        const APlayerController* Player = GetWorld()->GetFirstPlayerController();
        Student = Player != nullptr ? Cast<APWHallPawn>(Player->GetPawn()) : nullptr;
        if (Student.IsValid()) Student->SetView(0.0f, -4.0f);
    }
    const FPWHallPresses Presses = Student.IsValid() ? Student->TakePresses() : FPWHallPresses();
    if (Presses.bCamera && Student.IsValid()) Student->SetFirstPerson(!Student->IsFirstPerson());
    if (Presses.bLock) bLock = !bLock;
    // Keeping the eyes on it is a help for the hands, not for the fight: it turns the same view a mouse would.
    if (bLock && Student.IsValid() && !bMenu && IsHallFighting(Run))
    {
        const int32 Who = Watched();
        const FVector To = FoeCentre(Who) - FVector(0.0, 0.0, Foes[Who].Rig == 0 ? 0.0 : 15.0) - Student->CameraLocation();
        if (Foes[Who].Rig >= 0 && !Foes[Who].bBroken) Student->PullView(static_cast<float>(To.Rotation().Yaw), FMath::Clamp(static_cast<float>(To.Rotation().Pitch), -24.0f, 12.0f), 9.0f, DeltaSeconds);
    }
    Advance(DeltaSeconds, Presses, Student.IsValid() ? Student->GetViewYaw() : 0.0f);
}

int32 APWHallYard::Watched() const
{
    // The one that threatens, else the one that lies open, else the next.
    const CombatFight& F = Run.Fight;
    int32 Best = FMath::Clamp(static_cast<int32>(F.NextOpponent) - 1, 0, 1);
    for (std::size_t I = 1; I <= F.Definition.OpponentCount; ++I) if (F.Fighters[I].WeakTicksLeft > 0) Best = static_cast<int32>(I) - 1;
    for (std::size_t I = 1; I <= F.Definition.OpponentCount; ++I)
    {
        if (F.Fighters[I].Phase == CombatPhase::Tell || F.Fighters[I].Phase == CombatPhase::Active) Best = static_cast<int32>(I) - 1;
    }
    if (F.Fighters[static_cast<std::size_t>(Best) + 1].Phase == CombatPhase::Standby && F.Definition.OpponentCount == 2) Best = 1 - Best;
    return Best;
}

FVector APWHallYard::FoeCentre(const int32 Who) const
{
    const FFoe& Foe = Foes[FMath::Clamp(Who, 0, 1)];
    return ToRoom(Foe.Is, HyChest(Foe.Rig));
}

void APWHallYard::Advance(const float DeltaSeconds, const FPWHallPresses& Presses, const float ViewYaw)
{
    const float Delta = FMath::Clamp(DeltaSeconds, 0.0f, 0.1f);
    if (bMenu)
    {
        // Everything stands still behind the menu, and the time that passes is not owed to the fight.
        MsLeft = 0.0f;
    }
    else
    {
        Seconds += Delta;
        if (Run.Outcome != HallOutcome::Running && !bReady)
        {
            EndedFor += Delta;
            if (EndedFor > 1.0f && Presses.bAttackStarted) { Restart(); return; }
        }
        else if (bReady && Presses.bAttackStarted)
        {
            bBeginAsked = true;
            Effects->Play(EPWHallSound::Bell, ToRoom({6800, 0}, 300.0), 0.9f);
        }
        const bool bLamp = Run.Way == HallWay::Lamp;
        if (Presses.bTool)
        {
            if (Run.BreakTicks > 0) SetWay(bLamp ? HallWay::Bamboo : HallWay::Lamp);
            else if (bLamp && IsHallFighting(Run)) WedgeAsked = CombatBufferTicks;
        }
        if (Presses.bAttackStarted && bLamp && IsHallFighting(Run)) LampAsked = CombatBufferTicks;

        CombatControls Controls;
        Controls.AttackHeld = Presses.bAttack && !bLamp && !bReady && IsHallFighting(Run);
        Controls.Guard = Presses.bGuard;
        Controls.Dodge = Presses.bDodge && IsHallFighting(Run);
        // Without a direction the dodge goes back, away from what one looks at.
        const FVector2D Way = Presses.Move.SizeSquared() > 0.04 ? Presses.Move : FVector2D(0.0, -1.0);
        Controls.DodgeDeci = ToDeci(ViewYaw + static_cast<float>(FMath::RadiansToDegrees(FMath::Atan2(Way.X, Way.Y))));
        MsLeft += Delta * 1000.0f;
        const uint32 Whole = static_cast<uint32>(FMath::Max(0.0f, MsLeft));
        MsLeft -= static_cast<float>(Whole);
        QueueCombatFrame(Sampler, Whole, Controls);
        HallInput Input;
        while (TakeCombatTick(Sampler, Input.Body))
        {
            StepOnce(Input, Presses, ViewYaw);
            Input = HallInput();
        }
        if (bBeginAsked) { bBeginAsked = false; bReady = false; }
    }
    const float Alpha = FMath::Clamp(static_cast<float>(Sampler.AccumulatorMs) / static_cast<float>(CombatTickMs), 0.0f, 1.0f);
    const float Shown = bMenu ? 0.0f : Delta;
    const bool bStill = UPerfectWorldPresentationSettings::Get().IsReducedMotion();
    ShowFoes(Shown, Alpha);
    ShowPlayer(Shown, Alpha, Presses, ViewYaw);
    const bool bDoorNow = (IsHallFighting(Run) && IsCombatExitOpen(Run.Fight)) || Run.Outcome == HallOutcome::Cleared;
    if (bDoorNow != bDoorOpen)
    {
        bDoorOpen = bDoorNow;
        Effects->Play(EPWHallSound::Door, ToRoom({7300, 0}, 110.0), 0.9f, bDoorNow ? 1.0f : 0.85f);
    }
    Room.SetDoor(bDoorNow);
    Room.AimFill(ViewYaw);
    Room.Update(Shown, bStill);
    Effects->Advance(Shown, Student.IsValid() ? Student->CameraLocation() : EyeShown);
    MessageLeft = FMath::Max(0.0f, MessageLeft - Shown);
    HurtLeft = FMath::Max(0.0f, HurtLeft - Shown);
}

void APWHallYard::StepOnce(HallInput& Input, const FPWHallPresses& Presses, const float ViewYaw)
{
    ++TickCount;
    const bool bFree = bReady || Run.Outcome != HallOutcome::Running;
    // ---- the body
    const PlayerMotion Motion = bFree ? PlayerMotion() : HallMotion(Run);
    const double Pace = (Presses.bSlow ? HySlowMm : HyRunMm) * FMath::Min(1.0, Presses.Move.Size()) * (bFallen ? 0.0 : Motion.WalkingPermille / 1000.0);
    CombatPoint Step = Motion.PushMm;
    if (Pace > 0.5)
    {
        const CombatPoint Way = CombatDirection(ToDeci(ViewYaw + static_cast<float>(FMath::RadiansToDegrees(FMath::Atan2(Presses.Move.X, Presses.Move.Y)))));
        Step.XMm += FMath::RoundToInt32(Way.XMm * Pace / 10000.0);
        Step.YMm += FMath::RoundToInt32(Way.YMm * Pace / 10000.0);
    }
    BodyWas = Body;
    Body = SlideBody(Run, bFree, Body, Step);
    Input.Body.XMm = Body.XMm;
    Input.Body.YMm = Body.YMm;
    Input.Body.FacingDeci = ToDeci(ViewYaw);
    if (bFree)
    {
        return;
    }
    Input.Lamp = LampAsked > 0;
    Input.Wedge = WedgeAsked > 0;
    LampAsked = FMath::Max(0, LampAsked - 1);
    WedgeAsked = FMath::Max(0, WedgeAsked - 1);

    // ---- the core
    HallEvents Events;
    const bool bWasFighting = IsHallFighting(Run);
    StepHall(Run, Input, Events);
    if (Events.StageBegan) BeginFight();
    if (Run.LayTicks > 0) WedgeAsked = 0;
    if (Events.LampLit) LampAsked = 0;
    if (bWasFighting)
    {
        for (std::size_t I = 1; I <= Run.Fight.Definition.OpponentCount; ++I)
        {
            FFoe& Foe = Foes[I - 1];
            const CombatantState& A = Run.Fight.Fighters[I];
            Foe.Was = Foe.Is;
            Foe.FacingWas = Foe.FacingIs;
            Foe.DistanceWas = Foe.DistanceIs;
            Foe.Is = A.Position;
            Foe.FacingIs = A.FacingDeci;
            const FVector Moved = ToRoom(Foe.Is) - ToRoom(Foe.Was);
            Foe.DistanceIs += Moved.Size2D();
            Foe.Speed = static_cast<float>(Moved.Size2D()) * 50.0f;
            if (Foe.Speed > 20.0f) Foe.MoveYaw = static_cast<float>(Moved.Rotation().Yaw);
        }
    }
    OnEvents(Events);
    PauseCombat(Sampler, Events.Combat.HitPauseMs);

    // ---- what changed without an event
    const CombatantState& P = Run.Fight.Fighters[0];
    if (bWasFighting && P.Phase != PlayerPhase)
    {
        const bool bHeavy = P.MoveIndex == 3;
        if (P.Phase == CombatPhase::Active)
        {
            Effects->Play(bHeavy ? EPWHallSound::SwishHeavy : EPWHallSound::Swish, EyeShown + FRotator(0.0, ViewYaw, 0.0).Vector() * 60.0, bHeavy ? 0.9f : 0.65f, 0.94f + 0.04f * static_cast<float>(TickCount % 4));
            // The body goes with the blow.
            const float Side = P.MoveIndex == 1 ? 1.0f : P.MoveIndex == 2 ? 0.0f : -1.0f;
            KickCamera(FRotator(P.MoveIndex == 2 ? -2.2f : -0.5f, Side * (bHeavy ? 2.6f : 1.2f), Side * (bHeavy ? 2.4f : 1.0f)), FVector(bHeavy ? 6.0 : 2.5, 0.0, 0.0), 0.0f);
        }
        else if (P.Phase == CombatPhase::Dodge)
        {
            Effects->Play(EPWHallSound::Dodge, EyeShown - FVector(0.0, 0.0, 90.0), 0.8f);
            Effects->Dust(ToRoom(Body, 6.0), FVector::ZeroVector, 5, 26.0f, 26.0f, 0.7f, 0.6f);
        }
        PlayerPhase = P.Phase;
    }
}

void APWHallYard::BeginFight()
{
    for (PWHall::FHallRig& Rig : Rigs) { Rig.Reset(); Rig.SetVisible(false); }
    Foes[0] = Foes[1] = FFoe();
    const CombatFight& F = Run.Fight;
    for (std::size_t I = 1; I <= F.Definition.OpponentCount; ++I)
    {
        FFoe& Foe = Foes[I - 1];
        const int32 BodyMm = F.Definition.Opponents[I - 1].BodyMm;
        Foe.Rig = BodyMm < 500 ? 0 : BodyMm < 800 ? 1 : 2; // the three of this floor are told apart by their size
        Foe.Was = Foe.Is = F.Fighters[I].Position;
        Foe.FacingWas = Foe.FacingIs = F.Fighters[I].FacingDeci;
        Foe.Rise = 0.0f;
        Rigs[Foe.Rig].SetVisible(true);
        const FVector At = ToRoom(Foe.Is, 10.0);
        Effects->Dust(At, FVector(0.0, 0.0, 40.0), Foe.Rig == 2 ? 26 : 14, Foe.Rig == 2 ? 110.0f : 55.0f, Foe.Rig == 2 ? 90.0f : 60.0f, 1.6f);
        Effects->Ring(At, 20.0f, Foe.Rig == 2 ? 190.0f : 110.0f, 0.7f, 0.7f);
        Effects->Play(Foe.Rig == 2 ? EPWHallSound::Rumble : EPWHallSound::Rattle, At, 0.8f);
    }
    PlayerPhase = CombatPhase::Idle;
    bFallen = false;
    static const FText Openings[] = {
        LOCTEXT("S1", "Chalk Runner. It digs in, then runs straight. Leave its line."),
        LOCTEXT("S2", "Slate Ram. It draws back, then swings wide. Its right side stays open after."),
        LOCTEXT("S3", "Both together. One at a time comes for you."),
        LOCTEXT("S4", "Old Roller. Two bells, then it comes down one lane. Strike the pins at its hubs.")};
    static const FText Lamps[] = {
        LOCTEXT("L1", "Chalk Runner. Stand before a wall, then step aside."),
        LOCTEXT("L2", "Slate Ram. Slip its swing, and the far door gives."),
        LOCTEXT("L3", "Both. Let them meet each other, or take the door."),
        LOCTEXT("L4", "Old Roller. Lay the wedge in its lane while it warns you, and leave.")};
    Say((Run.Way == HallWay::Lamp ? Lamps : Openings)[FMath::Clamp(static_cast<int32>(Run.Stage), 0, 3)], 4.5f);
}

void APWHallYard::Say(const FText& Words, const float InSeconds)
{
    Message = Words;
    MessageLeft = MessageLong = InSeconds;
}

void APWHallYard::KickCamera(const FRotator& TurnBy, const FVector& Cm, const float Shake)
{
    if (Student.IsValid())
    {
        Student->Kick(TurnBy, Cm);
        if (Shake > 0.0f) Student->Shake(Shake);
    }
}

void APWHallYard::OnEvents(const HallEvents& Events)
{
    for (std::size_t I = 0; I < Events.Combat.Count; ++I)
    {
        OnCombatEvent(Events.Combat.Items[I]);
    }
    const FVector Here = ToRoom(Body);
    if (Events.LampLit)
    {
        LampHold = 0.55f;
        LampOpen = 1.0f;
        Effects->Play(EPWHallSound::Shutter, EyeShown, 0.9f);
        Effects->Flash(Figure.LensLocation(), 260.0f, FLinearColor(1.0f, 0.88f, 0.66f), 0.25f);
    }
    if (Events.WedgeLaid)
    {
        const CombatPoint At = Run.Fight.WedgeAt;
        WedgeYaw = static_cast<float>((FoeCentre(0) - ToRoom(At)).Rotation().Yaw);
        Effects->Play(EPWHallSound::Wood, ToRoom(At), 1.0f);
        Effects->Dust(ToRoom(At, 5.0), FVector::ZeroVector, 5, 20.0f, 24.0f, 0.7f, 0.7f);
        Say(LOCTEXT("Laid", "The wedge lies. Now out of the lane."), 1.6f);
    }
    if (Events.StageCleared)
    {
        Effects->Play(EPWHallSound::Bell, ToRoom({6800, 0}, 300.0), 0.8f);
        Say(Run.Fight.Outcome == CombatOutcome::Passed ? LOCTEXT("Passed", "Through the door. That counts as much as a blow.") : LOCTEXT("Cleared", "Done. Breathe."), 1.5f);
    }
    if (Events.Fell)
    {
        bFallen = true;
        Effects->Play(EPWHallSound::Thud, Here, 1.0f, 0.7f);
        Effects->Dust(Here + FVector(0.0, 0.0, 12.0), FVector::ZeroVector, 12, 50.0f, 46.0f, 1.2f);
        KickCamera(FRotator(-6.0, 0.0, 8.0), FVector(-8.0, 0.0, -10.0), 0.5f);
        Say(LOCTEXT("Fell", "Down on the mat. Up again, the same fight."), 1.6f);
    }
    if (Events.Ended)
    {
        const HallScore S = HallScoreOf(Run);
        Effects->Play(EPWHallSound::Bell, ToRoom({6800, 0}, 300.0), 1.0f);
        Effects->Play(EPWHallSound::BellLow, ToRoom({6800, 0}, 300.0), 0.8f);
        Room.SetScoreText(FString::Printf(TEXT("this turn      %d\nfights %d   falls %d"), S.Total, Run.StagesCleared, Run.Falls));
        EndedFor = 0.0f;
        MessageLeft = 0.0f;
    }
}

void APWHallYard::OnCombatEvent(const CombatEvent& Event)
{
    const int32 Kind = static_cast<int32>(Event.Kind);
    if (Kind >= 0 && Kind < 32) ++EventCounts[Kind];
    const CombatFight& F = Run.Fight;
    const int32 Foe = static_cast<int32>(Event.Who != 0 ? Event.Who : Event.Target) - 1;
    const int32 Rig = Foe >= 0 && Foe < 2 ? Foes[Foe].Rig : -1;
    const FVector FoeAt = Foe >= 0 && Foe < 2 ? ToRoom(Foes[Foe].Is) : ToRoom(Body);
    const FVector Me = ToRoom(Body);
    const FVector Toward = (FoeAt - Me).GetSafeNormal2D();
    const FRotator Look(0.0, Student.IsValid() ? Student->GetViewYaw() : 0.0f, 0.0);
    const double SideOf = FVector::DotProduct(FRotationMatrix(Look).GetUnitAxis(EAxis::Y), Toward); // where it came from: right is one
    const double AheadOf = FVector::DotProduct(Look.Vector(), Toward);
    const bool bLash = Rig == 2 && Event.MoveId == "move.roller.tail_lash";
    switch (Event.Kind)
    {
    case CombatEventKind::TellStarted:
        if (Rig < 0 || Event.Who == 0) break;
        Foes[Foe].Puff = 0.0f;
        Foes[Foe].Bells = 0;
        if (Rig == 0) { Effects->Play(EPWHallSound::Scrape, FoeAt, 0.9f); Effects->Play(EPWHallSound::Bell, FoeAt, 0.35f, 1.5f); }
        if (Rig == 1) { Effects->Play(EPWHallSound::Rattle, FoeAt, 0.9f, 0.7f); Effects->Play(EPWHallSound::Bell, FoeAt, 0.35f, 1.2f); }
        if (bLash)
        {
            Effects->Play(EPWHallSound::BellLow, FoeAt, 0.8f, 1.3f);
            // The ring shows how far the bar reaches, before it goes round.
            const float Long = F.Fighters[Event.Who].PhaseLength * 0.02f;
            Effects->Ring(FoeAt + FVector(0.0, 0.0, 1.0), 110.0f, 285.0f, Long, 1.0f);
        }
        break;
    case CombatEventKind::ActiveStarted:
        if (Event.Who == 0 || Rig < 0) break;
        if (Rig == 0) { Effects->Play(EPWHallSound::Skid, FoeAt, 0.8f, 1.3f); Effects->Dust(FoeAt + FVector(0.0, 0.0, 8.0), -FRotator(0.0, ToYaw(Foes[Foe].FacingIs), 0.0).Vector() * 160.0, 12, 24.0f, 40.0f, 1.1f); }
        if (Rig == 1) Effects->Play(EPWHallSound::SwishHeavy, FoeAt, 1.0f, 0.75f);
        if (Rig == 2)
        {
            Effects->Play(bLash ? EPWHallSound::SwishHeavy : EPWHallSound::Rumble, FoeAt, 1.0f, bLash ? 0.6f : 1.0f);
            Effects->Dust(FoeAt + FVector(0.0, 0.0, 10.0), FVector::ZeroVector, 16, 120.0f, 60.0f, 1.3f);
        }
        break;
    case CombatEventKind::Hit:
        if (Event.Who == 0)
        {
            if (Rig < 0) break;
            const FVector At = ToRoom(Event.Where, FMath::Lerp(HyChest(Rig), 100.0, 0.4));
            const bool bHeavy = F.Fighters[0].MoveIndex == 3, bOpen = F.Fighters[Event.Target].WeakTicksLeft > 0 || F.Fighters[Event.Target].Phase == CombatPhase::Stagger || Event.AmountMilli > 6000;
            const float Strength = (bHeavy ? 1.0f : 0.6f) * (bOpen ? 1.0f : 0.5f);
            Effects->Impact(At, Toward, Strength, !bOpen);
            Effects->Play(bOpen ? (bHeavy ? EPWHallSound::Crack : EPWHallSound::Thud) : EPWHallSound::Clack, At, 0.7f + 0.3f * Strength, bHeavy ? 0.85f : 1.0f);
            Rigs[Rig].Knock(At, Toward, Strength);
            Figure.Push(FVector(-7.0, 0.0, 3.0) * Strength, 5.0f * Strength);
            KickCamera(FRotator(1.1, 0.0, 0.8) * Strength, FVector(3.0, 0.0, 0.0) * Strength, 0.10f + 0.22f * Strength);
            if (!bOpen) Say(LOCTEXT("Plated", "It glances off. Wait until it lies open."), 1.4f);
        }
        else
        {
            const float Share = FMath::Clamp(Event.AmountMilli / 30000.0f, 0.3f, 1.2f);
            HurtLeft = 0.7f;
            Effects->Play(EPWHallSound::Hurt, EyeShown, 0.9f);
            Effects->Play(EPWHallSound::Thud, EyeShown, 1.0f, 0.8f);
            Effects->Dust(Me + Toward * 34.0 + FVector(0.0, 0.0, 120.0), -Toward * 120.0, 12, 24.0f, 32.0f, 0.8f);
            KickCamera(FRotator(4.0 * AheadOf, -5.0 * SideOf, -7.0 * SideOf) * Share, FVector(-10.0 * AheadOf, -8.0 * SideOf, -4.0) * Share, 0.65f * Share);
            Figure.Push(FVector(-12.0, -6.0 * SideOf, -8.0), 14.0f);
        }
        break;
    case CombatEventKind::Guarded:
        if (Event.Who != 0) break;
        Effects->Play(EPWHallSound::Clack, EyeShown + Toward * 50.0, 1.0f, 0.85f);
        Effects->Chips(EyeShown + Toward * 55.0 - FVector(0.0, 0.0, 16.0), -Toward, 6, true);
        Effects->Dust(EyeShown + Toward * 60.0 - FVector(0.0, 0.0, 16.0), -Toward * 60.0, 4, 10.0f, 20.0f, 0.5f, 0.7f);
        Figure.Push(FVector(-11.0, 0.0, -3.0), -8.0f);
        KickCamera(FRotator(1.4, 0.0, -1.0), FVector(-5.0, 0.0, 0.0), 0.32f);
        break;
    case CombatEventKind::Parried:
        Effects->Play(EPWHallSound::Parry, EyeShown + Toward * 60.0, 1.0f);
        Effects->Sparks(EyeShown + Toward * 80.0 - FVector(0.0, 0.0, 22.0), Toward * 0.3 + FVector(0.0, 0.0, 0.9), 22);
        Effects->Impact(EyeShown + Toward * 84.0 - FVector(0.0, 0.0, 22.0), Toward, 0.7f, true);
        Effects->Flash(EyeShown + Toward * 60.0, 180.0f, FLinearColor(1.0f, 0.82f, 0.5f), 0.18f);
        Figure.Push(FVector(12.0, -3.0, 5.0), 16.0f);
        KickCamera(FRotator(-1.6, 0.0, 1.4), FVector(5.0, 0.0, 0.0), 0.30f);
        if (Student.IsValid()) Student->Zoom(-3.5f);
        Say(LOCTEXT("Parried", "PARRIED. It staggers: strike."), 1.4f);
        break;
    case CombatEventKind::GuardBroken:
        Effects->Play(EPWHallSound::GuardBreak, EyeShown, 1.0f);
        Figure.Push(FVector(-16.0, 12.0, -16.0), 30.0f);
        KickCamera(FRotator(3.0, 3.0, -5.0), FVector(-9.0, 0.0, -3.0), 0.6f);
        Say(LOCTEXT("Broken", "Guard broken: no breath left."), 1.5f);
        break;
    case CombatEventKind::Dodged:
        Effects->Play(EPWHallSound::Swish, EyeShown + Toward * 40.0, 0.5f, 0.8f);
        Say(LOCTEXT("Slipped", "Slipped it."), 0.8f);
        break;
    case CombatEventKind::WeakPointOpened:
        Effects->Play(EPWHallSound::Knock, FoeAt, 0.8f);
        break;
    case CombatEventKind::WeakPointStruck:
    {
        const FVector At = ToRoom(Event.Where, Rig >= 0 ? HyChest(Rig) : 90.0);
        Effects->Impact(At, Toward, 1.3f, Rig == 2);
        Effects->Sparks(At, -Toward + FVector(0.0, 0.0, 0.8), Rig == 2 ? 22 : 8);
        Effects->Play(EPWHallSound::Crack, At, 1.0f, 0.95f);
        if (Rig >= 0) Rigs[Rig].Knock(At, Toward, 1.3f);
        KickCamera(FRotator(1.8, 0.0, 1.5), FVector(5.0, 0.0, 0.0), 0.34f);
        if (Student.IsValid()) Student->Zoom(-2.5f);
        break;
    }
    case CombatEventKind::Staggered:
        if (Event.Who != 0) { Effects->Play(EPWHallSound::Rattle, FoeAt, 1.0f, 0.9f); Effects->Dust(FoeAt + FVector(0.0, 0.0, 70.0), Toward * 60.0, 8, 34.0f, 36.0f, 1.0f); }
        break;
    case CombatEventKind::Standby:
        if (Rig < 0) break;
        Foes[Foe].bBroken = true;
        Foes[Foe].BrokenSeconds = 0.0f;
        Effects->Play(EPWHallSound::Crack, FoeAt, 1.0f, 0.8f);
        break;
    case CombatEventKind::Crashed:
    {
        const FVector At = Event.Who == Event.Target ? FoeAt + FRotator(0.0, ToYaw(Foes[Foe].FacingIs), 0.0).Vector() * 40.0 : ToRoom(Event.Where);
        Effects->Play(EPWHallSound::Crash, At, 1.0f);
        Effects->Impact(At + FVector(0.0, 0.0, 70.0), -Toward, 1.2f, false);
        Effects->Dust(At + FVector(0.0, 0.0, 50.0), FVector(0.0, 0.0, 30.0), 22, 60.0f, 70.0f, 1.8f);
        KickCamera(FRotator::ZeroRotator, FVector::ZeroVector, 0.35f);
        Say(Event.Who == Event.Target ? LOCTEXT("Wall", "It has run itself into the wall.") : LOCTEXT("Fellow", "They have met each other."), 1.6f);
        break;
    }
    case CombatEventKind::Wedged:
        if (Foe >= 0 && Foe < 2) Foes[Foe].bWedged = true;
        Effects->Play(EPWHallSound::Crash, FoeAt, 0.9f, 1.2f);
        Effects->Play(EPWHallSound::Wood, FoeAt, 1.0f, 0.7f);
        Effects->Sparks(ToRoom(F.WedgeAt, 20.0), FVector(0.0, 0.0, 1.0), 20);
        Effects->Dust(FoeAt + FVector(0.0, 0.0, 20.0), FVector::ZeroVector, 14, 80.0f, 60.0f, 1.3f);
        KickCamera(FRotator::ZeroRotator, FVector::ZeroVector, 0.4f);
        Say(LOCTEXT("Wedged", "The wedge holds. One pin is out."), 1.6f);
        break;
    case CombatEventKind::Blinded:
        Effects->Play(EPWHallSound::Rattle, FoeAt, 0.8f, 1.2f);
        Say(LOCTEXT("Blinded", "It looks into the light and stands."), 1.4f);
        break;
    default: break;
    }
}

void APWHallYard::ShowFoes(const float DeltaSeconds, const float Alpha)
{
    const CombatFight& F = Run.Fight;
    for (int32 I = 0; I < 2; ++I)
    {
        FFoe& Foe = Foes[I];
        if (Foe.Rig < 0)
        {
            continue;
        }
        PWHall::FHallRig& Rig = Rigs[Foe.Rig];
        const CombatantState& A = F.Fighters[static_cast<std::size_t>(I) + 1];
        // Hit pause holds the ticks, so the beings hold with it; dust and camera go on.
        FBeingState State;
        State.Seconds = Seconds + 0.7f * I;
        State.Location = FMath::Lerp(ToRoom(Foe.Was), ToRoom(Foe.Is), static_cast<double>(Alpha));
        State.Yaw = ToYaw(Foe.FacingWas) + FMath::FindDeltaAngleDegrees(ToYaw(Foe.FacingWas), ToYaw(Foe.FacingIs)) * Alpha;
        State.MoveYaw = Foe.MoveYaw;
        State.DistanceCm = static_cast<float>(FMath::Lerp(Foe.DistanceWas, Foe.DistanceIs, static_cast<double>(Alpha)));
        Foe.SpeedShown = A.Phase == CombatPhase::Active ? Foe.Speed : FMath::FInterpTo(Foe.SpeedShown, Foe.Speed, DeltaSeconds, 14.0f);
        State.SpeedCm = Foe.SpeedShown;
        State.Length = static_cast<float>(FMath::Max(1, A.PhaseLength));
        State.Ticks = FMath::Min(State.Length, A.PhaseTick + Alpha);
        const bool bCharge = A.MoveIndex >= 0 && F.Definition.Moves[static_cast<std::size_t>(A.MoveIndex)].ChargeMm > 0;
        const bool bLash = Foe.Rig == 2 && !bCharge;
        using EDoing = FBeingState::EDoing;
        switch (A.Phase)
        {
        case CombatPhase::Tell: State.Doing = bLash ? EDoing::Lash : EDoing::Tell; break;
        case CombatPhase::Active: State.Doing = bLash ? EDoing::LashStrike : EDoing::Strike; break;
        case CombatPhase::Recovery: State.Doing = Foe.bWedged ? EDoing::Wedged : bLash ? EDoing::LashRest : EDoing::Rest; break;
        case CombatPhase::Stagger: State.Doing = EDoing::Stagger; break;
        default: State.Doing = A.Dazed ? EDoing::Blinded : Foe.SpeedShown > 12.0f ? EDoing::Move : EDoing::Stand; break;
        }
        if (Foe.bWedged && A.Phase != CombatPhase::Recovery && A.Phase != CombatPhase::Standby) Foe.bWedged = false;
        if (Foe.Phase != A.Phase) { Foe.Phase = A.Phase; Foe.Puff = 0.0f; }

        // A pin that is out falls to the floor; the others stand out of the hubs while they can be reached.
        if (Foe.Rig == 2)
        {
            for (; Foe.Latches < A.Latches; ++Foe.Latches)
            {
                Rig.DropPin(Foe.Latches);
                Effects->Play(EPWHallSound::PinDrop, State.Location, 1.0f);
            }
            Rig.SetPinsOut(A.WeakTicksLeft > 0 ? 1.0f : 0.0f);
        }

        if (Foe.bBroken)
        {
            Foe.BrokenSeconds += DeltaSeconds;
            State.Doing = EDoing::Broken;
            State.Ticks = Foe.BrokenSeconds * 50.0f;
            const float Burst = Foe.Rig == 0 ? 0.45f : 0.80f;
            if (!Foe.bShattered && Foe.BrokenSeconds >= Burst)
            {
                Rig.Show(State, DeltaSeconds);
                Rig.Shatter((State.Location - ToRoom(Body)).GetSafeNormal2D());
                Foe.bShattered = true;
                Effects->Play(EPWHallSound::Crumble, State.Location, 1.0f, Foe.Rig == 0 ? 1.15f : Foe.Rig == 1 ? 0.9f : 0.7f);
                Effects->Dust(State.Location + FVector(0.0, 0.0, 50.0), FVector(0.0, 0.0, 25.0), Foe.Rig == 0 ? 20 : 34, Foe.Rig == 2 ? 110.0f : 55.0f, 80.0f, 2.4f);
                Effects->Chips(State.Location + FVector(0.0, 0.0, 60.0), FVector(0.0, 0.0, 1.0), 16, Foe.Rig == 0);
                KickCamera(FRotator::ZeroRotator, FVector::ZeroVector, Foe.Rig == 2 ? 0.55f : 0.22f);
            }
        }
        if (Foe.bShattered)
        {
            Rig.UpdatePieces(DeltaSeconds);
            continue;
        }
        Foe.Rise = FMath::Min(1.0f, Foe.Rise + DeltaSeconds / 0.5f);
        State.Location.Z = -150.0 * FMath::Square(1.0f - Foe.Rise);
        Rig.Show(State, DeltaSeconds);

        // ---- what the body gives away, seen in dust and heard
        const FVector Front = FRotator(0.0, State.Yaw, 0.0).Vector();
        const float Share = State.Ticks / State.Length;
        Foe.Puff -= DeltaSeconds;
        if (A.Phase == CombatPhase::Tell && Foe.Puff <= 0.0f)
        {
            if (Foe.Rig == 0) { Effects->Dust(State.Location - Front * 25.0 + FVector(0.0, 0.0, 6.0), -Front * 130.0 + FVector(0.0, 0.0, 30.0), 3, 14.0f, 24.0f, 0.8f, 0.9f); Effects->Scuff(State.Location - Front * 30.0, State.Yaw, 60.0f, 14.0f, 14.0f, 0.6f); Foe.Puff = 0.20f; }
            else if (Foe.Rig == 1) { Effects->Dust(State.Location + FVector(0.0, 0.0, 118.0), FVector(0.0, 0.0, -50.0), 2, 34.0f, 16.0f, 0.7f, 0.8f); Foe.Puff = 0.14f; }
            else { Effects->Dust(State.Location + Front * 60.0 + FVector(0.0, 0.0, 8.0), -Front * 60.0 + FVector(0.0, 0.0, 20.0), 3, 70.0f, 34.0f, 0.9f, 0.9f); Foe.Puff = 0.16f; }
        }
        if (A.Phase == CombatPhase::Tell && Foe.Rig == 2 && !bLash && Foe.Bells < 2 && Share >= Foe.Bells * 0.5f)
        {
            Effects->Play(EPWHallSound::BellLow, State.Location, 1.0f, Foe.Bells == 0 ? 1.0f : 1.12f);
            Effects->Play(EPWHallSound::HeavyStep, State.Location, 0.9f, 0.8f);
            ++Foe.Bells;
        }
        if (A.Phase == CombatPhase::Active && bCharge && Foe.Puff <= 0.0f)
        {
            const bool bBig = Foe.Rig == 2;
            Effects->Dust(State.Location - Front * (bBig ? 80.0 : 30.0) + FVector(0.0, 0.0, 10.0), -Front * 60.0 + FVector(0.0, 0.0, 24.0), bBig ? 5 : 3, bBig ? 90.0f : 18.0f, bBig ? 64.0f : 34.0f, 1.2f, 0.9f);
            if (bBig)
            {
                Effects->Scuff(State.Location, State.Yaw, 90.0f, 150.0f, 30.0f, 0.35f);
                const float Close = FMath::Clamp(1.0f - static_cast<float>(FVector::Dist2D(State.Location, ToRoom(Body))) / 700.0f, 0.0f, 1.0f);
                KickCamera(FRotator::ZeroRotator, FVector::ZeroVector, 0.16f * Close);
                if (Foe.SpeedShown < 700.0f) Effects->Sparks(State.Location - Front * 60.0 + FVector(0.0, 0.0, 5.0), -Front + FVector(0.0, 0.0, 0.4), 5);
            }
            Foe.Puff = bBig ? 0.07f : 0.05f;
        }
        Foe.StepLeft -= Foe.SpeedShown * DeltaSeconds;
        if (Foe.Rig != 2 && Foe.StepLeft <= 0.0f && Foe.SpeedShown > 12.0f)
        {
            Foe.StepLeft = Foe.Rig == 0 ? 85.0f : 52.0f;
            Effects->Play(Foe.Rig == 0 ? EPWHallSound::Step : EPWHallSound::HeavyStep, State.Location, Foe.Rig == 0 ? 0.5f : 0.9f, Foe.Rig == 0 ? 1.4f : 1.0f);
            Effects->Dust(State.Location + FVector(0.0, 0.0, 4.0), FVector::ZeroVector, 1, 14.0f, 20.0f, 0.6f, 0.5f);
        }
        if (A.WeakTicksLeft > 0 && Foe.Puff <= 0.0f && A.Phase != CombatPhase::Active)
        {
            // What lies open leaks chalk, so it is seen without the sign on the screen.
            const double Reach = CombatBodyOf(F, static_cast<std::size_t>(I) + 1) / 10.0;
            Effects->Dust(State.Location + FRotator(0.0, ToYaw(A.WeakArcDeci), 0.0).Vector() * Reach + FVector(0.0, 0.0, HyChest(Foe.Rig)), FVector(0.0, 0.0, -40.0), 1, 12.0f, 18.0f, 0.6f, 0.8f);
            Foe.Puff = 0.10f;
        }
    }
    if (LaidWedge.IsValid())
    {
        const bool bLies = IsHallFighting(Run) && F.WedgeTicksLeft > 0;
        LaidWedge->SetVisibility(bLies);
        if (bLies)
        {
            // The kit's thin edge looks along +Y in Unreal.
            LaidWedge->SetWorldTransform(FTransform(FRotator(0.0, WedgeYaw - 90.0f, 0.0), ToRoom(F.WedgeAt)));
        }
    }
}

void APWHallYard::ShowPlayer(const float DeltaSeconds, const float Alpha, const FPWHallPresses& Presses, const float ViewYaw)
{
    const bool bStill = UPerfectWorldPresentationSettings::Get().IsReducedMotion();
    const bool bFighting = !bReady && IsHallFighting(Run);
    const CombatantState& P = Run.Fight.Fighters[0];
    const FVector Ground = FMath::Lerp(ToRoom(BodyWas), ToRoom(Body), static_cast<double>(Alpha));
    const FVector Velocity = DeltaSeconds > 0.0001f ? (Ground - GroundWas) / DeltaSeconds : FVector::ZeroVector;
    const float Walked = static_cast<float>((Ground - GroundWas).Size2D());
    GroundWas = Ground;
    SpeedShown = FMath::Lerp(SpeedShown, Velocity.GetClampedToMaxSize(520.0), 1.0 - FMath::Exp(-14.0 * DeltaSeconds));
    const bool bDodge = bFighting && P.Phase == CombatPhase::Dodge;
    if (!bDodge && Walked < 60.0f)
    {
        StrideCm += Walked;
        StepLeft -= Walked;
        if (StepLeft <= 0.0f)
        {
            StepLeft = 78.0f;
            Effects->Play(EPWHallSound::Step, Ground, 0.32f, 0.95f + 0.05f * static_cast<float>(static_cast<int32>(StrideCm) % 3));
        }
    }

    PWHall::FFigureView View;
    View.bFirst = IsFirstPerson();
    View.bLamp = Run.Way == HallWay::Lamp;
    View.Velocity = SpeedShown;
    View.Stride = StrideCm;
    float Crouch = 0.0f, Roll = 0.0f;
    if (bFighting)
    {
        const float Ticks = P.PhaseTick + Alpha;
        const float Share = FMath::Clamp(Ticks / static_cast<float>(FMath::Max(1, P.PhaseLength)), 0.0f, 1.0f);
        if (P.MoveIndex >= 0 && P.Phase != CombatPhase::Idle && P.Phase != CombatPhase::Stagger && P.Phase != CombatPhase::Dodge)
        {
            View.Stance = PWHall::EStance::Swing;
            View.Move = P.MoveIndex;
            View.SwingPhase = (P.Phase == CombatPhase::Tell ? 0.0f : P.Phase == CombatPhase::Active ? 1.0f : 2.0f) + Share;
            Crouch = P.MoveIndex == 3 && P.Phase == CombatPhase::Tell ? 9.0f * Share : 4.0f;
        }
        else if (P.Phase == CombatPhase::Stagger) { View.Stance = PWHall::EStance::Stagger; Crouch = 14.0f; Roll = 5.0f * (1.0f - Share); }
        else if (bDodge)
        {
            View.Stance = PWHall::EStance::Dodge;
            Crouch = 34.0f * FMath::Sin(UE_PI * FMath::Min(1.0f, Share * 1.15f));
            // Lean into the way of the dodge.
            const float Side = FMath::Sin(FMath::DegreesToRadians(FMath::FindDeltaAngleDegrees(ViewYaw, ToYaw(P.DodgeDeci))));
            Roll = 7.0f * Side * FMath::Sin(UE_PI * Share);
        }
        else if (P.Guarding || (Presses.bGuard && P.StaminaMilli > CombatGuardCostMilli)) { View.Stance = PWHall::EStance::Guard; Crouch = 5.0f; }
        View.WindUp = Sampler.Held.AttackHeld && !Sampler.HeavySent ? FMath::Clamp((Sampler.HoldTicks + Alpha - 2.0f) / (CombatHeavyHoldTicks - 2.0f), 0.0f, 1.0f) : 0.0f;
        if (Run.LayTicks > 0)
        {
            View.Lay = 1.0f - (Run.LayTicks - Alpha) / static_cast<float>(HallWedgeLayTicks);
            View.bWedgeInHand = true;
            Crouch = 74.0f * HyEase(FMath::Min(View.Lay * 2.2f, (1.0f - View.Lay) * 5.0f));
        }
    }
    View.bWedgeOnBelt = View.bLamp && Run.WedgeRest == 0 && !View.bWedgeInHand;
    LampHold = FMath::Max(0.0f, LampHold - DeltaSeconds);
    LampOpen = FMath::FInterpTo(LampOpen, LampHold > 0.0f ? 1.0f : 0.0f, DeltaSeconds, LampHold > 0.0f ? 40.0f : 9.0f);
    View.LampOpen = LampOpen;

    // A fall: down to the mat, and up again before the next fight.
    const bool bDown = bFallen && (Run.Outcome != HallOutcome::Running || Run.BreakTicks > HallBreakTicks / 3);
    FallenShare = FMath::FInterpTo(FallenShare, bDown ? 1.0f : 0.0f, DeltaSeconds, bDown ? 9.0f : 5.0f);
    if (bFallen && FallenShare < 0.05f && !bDown) bFallen = false;
    if (FallenShare > 0.3f) View.Stance = PWHall::EStance::Down;
    Crouch = FMath::Lerp(Crouch, 104.0f, FallenShare);
    if (bStill) Roll = 0.0f; else Roll += 13.0f * FallenShare;
    CrouchShown = FMath::FInterpTo(CrouchShown, Crouch, DeltaSeconds, bDodge || Run.LayTicks > 0 ? 26.0f : 14.0f);
    RollShown = FMath::FInterpTo(RollShown, Roll, DeltaSeconds, 16.0f);

    const float Pace = FMath::Clamp(static_cast<float>(SpeedShown.Size2D()) / 400.0f, 0.0f, 1.0f);
    const float Bob = bStill || bDodge ? 0.0f : 1.7f * Pace * FMath::Sin(StrideCm / 78.0f * UE_TWO_PI);
    const float Breath = bStill ? 0.0f : 0.35f * FMath::Sin(Seconds * 1.7f);
    EyeShown = Ground + FVector(0.0, 0.0, HyEye - CrouchShown + Bob + Breath);
    View.Eye = Ground + FVector(0.0, 0.0, HyEye - CrouchShown + (View.bFirst ? Bob + Breath : 0.0f));
    View.Look = FRotator(Student.IsValid() ? Student->GetViewPitch() : 0.0f, ViewYaw, 0.0);
    Figure.Update(View, DeltaSeconds);
    if (View.Stance == PWHall::EStance::Swing && View.SwingPhase > 1.0f && View.SwingPhase < 2.0f)
    {
        // The padded end leaves a breath of chalk where it passed.
        Effects->Dust(Figure.TipLocation(), Figure.TipSpeed() * 0.03, View.Move == 3 ? 2 : 1, 3.0f, View.Move == 3 ? 15.0f : 10.0f, 0.28f, 0.5f);
    }
    if (Student.IsValid())
    {
        const float Lean = bStill ? 0.0f : static_cast<float>(FVector::DotProduct(FRotationMatrix(FRotator(0.0, ViewYaw, 0.0)).GetUnitAxis(EAxis::Y), SpeedShown)) / 400.0f * 0.9f;
        Student->PlaceCamera(EyeShown, RollShown + Lean, DeltaSeconds);
    }
}

void APWHallYard::FillView(FPWHallView& Out) const
{
    Out = FPWHallView();
    const CombatFight& F = Run.Fight;
    const bool bFighting = !bReady && IsHallFighting(Run);
    Out.State = bReady ? FPWHallView::EState::Ready : Run.Outcome != HallOutcome::Running ? FPWHallView::EState::Ended : bFighting ? FPWHallView::EState::Fight : FPWHallView::EState::Break;
    Out.bLamp = Run.Way == HallWay::Lamp;
    Out.Fight = static_cast<int32>(Run.Stage);
    Out.Falls = Run.Falls;
    Out.FallLimit = HallFallLimit;
    Out.Seconds = static_cast<int32>(Run.FightTicks * CombatTickMs / 1000);
    Out.LimitSeconds = static_cast<int32>(HallLimitTicks * CombatTickMs / 1000);
    Out.Score = HallScoreOf(Run);
    Out.Outcome = Run.Outcome;
    Out.HitsTaken = Run.HitsTaken;
    Out.HitsLanded = Run.HitsLanded;
    Out.Message = Message;
    Out.MessageShare = MessageLeft > 0.0f ? FMath::Clamp(MessageLeft / 0.35f, 0.0f, 1.0f) : 0.0f;
    Out.HurtShare = HurtLeft / 0.7f;
    Out.LampReady = 1.0f - static_cast<float>(Run.LampRest) / HallLampRestTicks;
    Out.WedgeReady = 1.0f - static_cast<float>(Run.WedgeRest) / HallWedgeRestTicks;
    Out.Lay = Run.LayTicks > 0 ? 1.0f - static_cast<float>(Run.LayTicks) / HallWedgeLayTicks : 0.0f;
    if (bReady)
    {
        return;
    }
    const CombatantState& P = F.Fighters[0];
    if (F.ValidDefinition)
    {
        const float Most = static_cast<float>(FMath::Max(1, F.StaminaMaxMilli));
        // Between fights both meters are whole again: the next fight starts with full ones.
        Out.Resolve = bFighting ? static_cast<float>(P.ResolveMilli) / CombatMeterMax : (bFallen ? 0.0f : 1.0f);
        Out.Breath = bFighting ? P.StaminaMilli / Most : 1.0f;
        Out.DodgeCost = CombatDodgeCostMilli / Most;
        Out.HeavyCost = PlayerCombatMove(3).StaminaMilli / Most;
        Out.bGuarding = P.Guarding;
        Out.bBreathless = bFighting && P.StaminaMilli < CombatDodgeCostMilli;
        Out.WindUp = Sampler.Held.AttackHeld && !Sampler.HeavySent ? FMath::Clamp(Sampler.HoldTicks / static_cast<float>(CombatHeavyHoldTicks), 0.0f, 1.0f) : 0.0f;
    }
    static const FText Names[] = {LOCTEXT("NRunner", "Chalk Runner"), LOCTEXT("NRam", "Slate Ram"), LOCTEXT("NRoller", "Old Roller")};
    if (Out.State == FPWHallView::EState::Break && Foes[0].Rig < 0)
    {
        return;
    }
    for (std::size_t I = 1; I <= F.Definition.OpponentCount && I < CombatFighterLimit; ++I)
    {
        const FFoe& Foe = Foes[I - 1];
        const CombatantState& A = F.Fighters[I];
        if (Foe.Rig < 0) continue;
        FPWHallFoeView& Row = Out.Foes.AddDefaulted_GetRef();
        const CombatOpponentDef& D = F.Definition.Opponents[I - 1];
        Row.Name = Names[Foe.Rig];
        Row.bHere = bFighting;
        Row.bBoss = Foe.Rig == 2;
        Row.bGone = A.Phase == CombatPhase::Standby;
        Row.Latches = A.Latches;
        Row.LatchesMax = D.Latches;
        Row.bLate = bFighting && IsCombatLate(F, I);
        Row.Resolve = Row.bGone ? 0.0f : static_cast<float>(A.ResolveMilli) / static_cast<float>(FMath::Max(1, D.ResolveMilli > 0 ? D.ResolveMilli : F.Definition.OpponentResolveMilli));
        if (!bFighting || Row.bGone) continue;
        const double Height = Foe.Rig == 0 ? 120.0 : Foe.Rig == 1 ? 170.0 : 190.0;
        if (A.Phase == CombatPhase::Tell && A.MoveIndex >= 0)
        {
            const CombatMoveDef& M = F.Definition.Moves[static_cast<std::size_t>(A.MoveIndex)];
            Out.bTell = true;
            Out.bTellGuard = M.Guardable && !Out.bLamp;
            Out.TellShare = FMath::Clamp(static_cast<float>(A.PhaseTick) / static_cast<float>(FMath::Max(1, A.PhaseLength)), 0.0f, 1.0f);
            Out.bTellLocked = A.PhaseLength - A.PhaseTick <= M.AimLockTicks;
            Out.TellAt = ToRoom(Foe.Is, Height);
            if (Foe.Rig == 0) { Out.TellName = LOCTEXT("T0", "Chalk Runner digs in"); Out.TellAdvice = Out.bTellGuard ? LOCTEXT("A0", "Step out of its line, or parry") : LOCTEXT("A0L", "Step out of its line"); }
            else if (Foe.Rig == 1) { Out.TellName = LOCTEXT("T1", "Slate Ram draws back"); Out.TellAdvice = Out.bTellGuard ? LOCTEXT("A1", "Dodge through the swing, or parry") : LOCTEXT("A1L", "Dodge through the swing"); }
            else if (M.ChargeMm > 0) { Out.TellName = LOCTEXT("T2", "Old Roller sets its claws"); Out.TellAdvice = Out.bTellLocked ? LOCTEXT("A2K", "It can no longer turn. Leave the lane") : LOCTEXT("A2", "Leave its lane. No guard stops it"); }
            else { Out.TellName = LOCTEXT("T3", "The draw-bar lifts"); Out.TellAdvice = Out.bTellGuard ? LOCTEXT("A3", "Get out of the ring, or guard") : LOCTEXT("A3L", "Get out of the ring"); }
        }
        const bool bStaggered = A.Phase == CombatPhase::Stagger;
        if (A.WeakTicksLeft > 0 || bStaggered)
        {
            Out.bOpen = true;
            Out.OpenShare = bStaggered ? 1.0f - static_cast<float>(A.PhaseTick) / FMath::Max(1, A.PhaseLength) : static_cast<float>(A.WeakTicksLeft) / FMath::Max(1, D.WeakTicks);
            Out.bOpenReached = bStaggered || InCombatWeakArc(F, I, P.Position);
            // The nearer of the two hubs; or the side that lies open.
            int32 Arc = A.WeakArcDeci;
            if (D.WeakBothSides)
            {
                const int32 Other = A.WeakArcDeci - 2 * D.WeakOffsetDeci, To = CombatFacing(A.Position, P.Position);
                const auto Off = [To](const int32 Angle) { return FMath::Abs(CombatAngle(Angle - To + 1800) - 1800); };
                if (Off(Other) < Off(Arc)) Arc = CombatAngle(Other);
            }
            Out.OpenAt = ToRoom(Foe.Is, HyChest(Foe.Rig)) + (bStaggered ? FVector(0.0, 0.0, 30.0) : FRotator(0.0, ToYaw(Arc), 0.0).Vector() * (D.BodyMm / 10.0));
        }
    }
    if (bFighting && IsCombatExitOpen(F))
    {
        Out.bExit = true;
        Out.ExitShare = static_cast<float>(F.BlindTicksLeft) / FMath::Max(1, F.Definition.BlindTicks);
    }
}

#undef LOCTEXT_NAMESPACE
