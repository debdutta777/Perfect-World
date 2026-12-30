#pragma once

#include "CoreMinimal.h"
#include "GameFramework/Actor.h"
#include "PerfectWorldHallFigure.h"
#include "PerfectWorldHallPawn.h"
#include "PerfectWorldHallRigs.h"
#include "PerfectWorldHallRoom.h"
#include "PracticeHall.h"
#include "PerfectWorldHallYard.generated.h"

class UPWHallEffects;
class UStaticMeshComponent;

/** Everything the screen says, read from the core once a frame. Shares run from 0 to 1. */
struct FPWHallFoeView
{
    FText Name;
    float Resolve = 1.0f;
    int32 Latches = 0, LatchesMax = 0;
    bool bHere = false, bGone = false, bBoss = false, bLate = false;
};
struct FPWHallView
{
    enum class EState : uint8 { Ready, Break, Fight, Ended };
    EState State = EState::Ready;
    bool bLamp = false;
    int32 Fight = 0; // 0..3
    float Resolve = 1.0f, Breath = 1.0f, DodgeCost = 0.2f, HeavyCost = 0.24f;
    bool bGuarding = false, bBreathless = false;
    float WindUp = 0.0f, LampReady = 1.0f, WedgeReady = 1.0f, Lay = 0.0f;
    TArray<FPWHallFoeView, TInlineAllocator<2>> Foes;
    // What is on its way.
    bool bTell = false, bTellGuard = false, bTellLocked = false;
    FText TellName, TellAdvice;
    float TellShare = 0.0f; // of the warning gone by
    FVector TellAt = FVector::ZeroVector;
    // What lies open.
    bool bOpen = false, bOpenReached = false;
    float OpenShare = 0.0f;
    FVector OpenAt = FVector::ZeroVector;
    bool bExit = false;
    float ExitShare = 0.0f;
    FText Message;
    float MessageShare = 0.0f;
    float HurtShare = 0.0f;
    int32 Falls = 0, FallLimit = 4, Seconds = 0, LimitSeconds = 0;
    PerfectWorld::HallScore Score;
    PerfectWorld::HallOutcome Outcome = PerfectWorld::HallOutcome::Running;
    int32 HitsTaken = 0, HitsLanded = 0;
};

/**
 * The yard runs the floor: it feeds the core with what the player presses and where the body stands, moves the body the way the core
 * asks, and shows the result. All rules, numbers and random choices are the core's; the few numbers here are about looks and sound.
 */
UCLASS()
class APWHallYard : public AActor
{
    GENERATED_BODY()

public:
    APWHallYard();
    virtual void BeginPlay() override;
    virtual void Tick(float DeltaSeconds) override;

    /** Makes the room, the beings and the student. BeginPlay calls it; tests, whose worlds never begin play, call it themselves. */
    void Prepare();
    /** One rendered frame. Tick calls it with the pawn's presses; tests call it with their own. */
    void Advance(float DeltaSeconds, const FPWHallPresses& Presses, float ViewYaw);
    /** A new turn on the floor, waiting for the first strike. */
    void Restart();
    void SetMenuOpen(bool bOpen);
    bool IsMenuOpen() const { return bMenu; }

    const PerfectWorld::HallRun& GetRun() const { return Run; }
    bool IsReady() const { return bReady; }
    void SetWay(PerfectWorld::HallWay Way);
    PerfectWorld::CombatPoint GetBody() const { return Body; }
    void FillView(FPWHallView& Out) const;
    const PWHall::FHallRoom& GetRoom() const { return Room; }
    const PWHall::FHallRig& GetRig(int32 Being) const { return Rigs[Being]; }
    const PWHall::FHallFigure& GetFigure() const { return Figure; }
    UPWHallEffects* GetEffects() const { return Effects; }
    FVector FoeCentre(int32 Who) const;
    FVector EyeNow() const { return EyeShown; }
    /** Ticks of the core taken so far; events seen so far, by kind. */
    uint32 GetTicks() const { return TickCount; }
    int32 EventCount(PerfectWorld::CombatEventKind Kind) const { return EventCounts[static_cast<int32>(Kind)]; }
    bool IsFirstPerson() const;

    /** The rule's millimetres on the floor of the room, in Unreal's centimetres and axes. */
    static FVector ToRoom(PerfectWorld::CombatPoint Point, double Height = 0.0) { return FVector(Point.XMm / 10.0, -Point.YMm / 10.0, Height); }
    static float ToYaw(int32 Deci) { return FRotator3f::NormalizeAxis(-Deci / 10.0f); }
    static int32 ToDeci(float Yaw) { return PerfectWorld::CombatAngle(FMath::RoundToInt32(-Yaw * 10.0f)); }
    /** Walls and bodies stop the body; it slides along what it can. The same rule as the core's own test students keep. */
    static PerfectWorld::CombatPoint SlideBody(const PerfectWorld::HallRun& Run, bool bFree, PerfectWorld::CombatPoint From, PerfectWorld::CombatPoint Step);

    /** Assistance of the core: how much longer the warnings last, in permille. Takes effect with the next turn. Kept for this session only. */
    static int32 WarningPermille;
    /** The size of the words on the screen, 1.0 to 1.6. Kept for this session only. */
    static float TextScale;

private:
    struct FFoe
    {
        int32 Rig = -1;
        PerfectWorld::CombatPoint Was, Is;
        int32 FacingWas = 0, FacingIs = 0;
        double DistanceWas = 0.0, DistanceIs = 0.0; // cm
        float Speed = 0.0f, SpeedShown = 0.0f, MoveYaw = 0.0f;
        PerfectWorld::CombatPhase Phase = PerfectWorld::CombatPhase::Idle;
        int32 Latches = 0;
        bool bWedged = false, bBroken = false, bGone = false, bShattered = false;
        float BrokenSeconds = 0.0f, Rise = 1.0f, Puff = 0.0f, StepLeft = 0.0f;
        int32 Bells = 0;
    };

    void StepOnce(PerfectWorld::HallInput& Input, const FPWHallPresses& Presses, float ViewYaw);
    void OnEvents(const PerfectWorld::HallEvents& Events);
    void OnCombatEvent(const PerfectWorld::CombatEvent& Event);
    void BeginFight();
    void ShowFoes(float DeltaSeconds, float Alpha);
    void ShowPlayer(float DeltaSeconds, float Alpha, const FPWHallPresses& Presses, float ViewYaw);
    void Say(const FText& Words, float Seconds);
    void KickCamera(const FRotator& Turn, const FVector& Cm, float Shake);
    int32 Watched() const;

    PerfectWorld::HallRun Run;
    PerfectWorld::CombatSampler Sampler;
    PerfectWorld::CombatPoint Body{-2500, 0}, BodyWas{-2500, 0};
    PWHall::FHallRoom Room;
    PWHall::FHallRig Rigs[3];
    PWHall::FHallFigure Figure;
    FFoe Foes[2];
    UPROPERTY(VisibleAnywhere, Category = "Practice hall") TObjectPtr<UPWHallEffects> Effects;
    TWeakObjectPtr<UStaticMeshComponent> LaidWedge;
    TWeakObjectPtr<APWHallPawn> Student;

    bool bReady = true, bMenu = false, bLock = false, bDoorOpen = false;
    bool bBeginAsked = false;
    int32 LampAsked = 0, WedgeAsked = 0; // ticks a press is still remembered, like the core's own buffer
    float MsLeft = 0.0f;
    uint32 TickCount = 0;
    int32 EventCounts[32] = {};
    uint64 Turn = 0;

    PerfectWorld::CombatPhase PlayerPhase = PerfectWorld::CombatPhase::Idle;
    bool bFallen = false;
    float FallenShare = 0.0f, CrouchShown = 0.0f, RollShown = 0.0f, LampOpen = 0.0f, LampHold = 0.0f, StrideCm = 0.0f, StepLeft = 60.0f, HurtLeft = 0.0f, Seconds = 0.0f, WedgeYaw = 0.0f;
    float EndedFor = 0.0f;
    FVector EyeShown = FVector::ZeroVector, GroundWas = FVector::ZeroVector, SpeedShown = FVector::ZeroVector;
    FText Message;
    float MessageLeft = 0.0f, MessageLong = 1.0f;
};
