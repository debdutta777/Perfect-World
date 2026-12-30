#pragma once

#include <array>
#include <cstddef>
#include <cstdint>
#include <string_view>

#ifndef PERFECTWORLDCORE_API
#define PERFECTWORLDCORE_API
#endif

// Portable fighting rules. Specification: Docs/REALISM_AND_COMBAT_PLAN.md section 4 (4.3 wins over
// 4.2). Integers only: millimetres on a flat arena, tenths of a degree with +X as zero and +Y as 900,
// milli units for meters, and ticks of 20 ms. Nothing here reads a clock, allocates or throws.
//
// One frame in the presenter:
//   QueueCombatFrame(sampler, elapsedMs, controls);
//   while (TakeCombatTick(sampler, input)) {
//       input.XMm, YMm, FacingDeci = where the body really is and where the player aims;
//       StepCombat(fight, input, events);
//       move the body with normal collision by fight.Motion; place opponents at Fighters[1..2];
//       play events; PauseCombat(sampler, events.HitPauseMs);
//   }
namespace PerfectWorld
{
inline constexpr std::int32_t CombatMeterMax = 100000;
inline constexpr std::int32_t CombatArenaMm = 12000; // body samples are clamped to +/- this
inline constexpr std::uint32_t CombatTickMs = 20;
inline constexpr std::uint32_t CombatLongestTicks = 24000; // no encounter may run longer before it resets: eight minutes
inline constexpr std::size_t CombatFighterLimit = 3; // the player, then up to two opponents
inline constexpr std::size_t CombatMoveLimit = 4;
inline constexpr std::size_t CombatEventLimit = 64;
inline constexpr std::size_t CombatBlockerLimit = 8;
inline constexpr std::int32_t CombatBodyMm = 340; // radius of the player's body circle, and of an opponent's unless it says otherwise

inline constexpr std::int32_t CombatBufferTicks = 12;     // a press is remembered this long
inline constexpr std::int32_t CombatHeavyHoldTicks = 12;  // holding attack this long is a heavy
inline constexpr std::int32_t CombatGuardCostMilli = 3000;
inline constexpr std::int32_t CombatGuardRearmTicks = 20; // guard down this long before a parry
inline constexpr std::int32_t CombatDodgeCostMilli = 20000;
inline constexpr std::int32_t CombatDodgeTicks = 26;
inline constexpr std::int32_t CombatDodgeMm = 2600;       // over dodge ticks 1 to 18
inline constexpr std::int32_t CombatBarrierDownTicks = 250;
inline constexpr std::int32_t CombatAimLockTicks = 6;     // opponents stop turning this long before a strike
inline constexpr std::int32_t CombatTouchPauseTicks = 40; // the player cannot act this long after a touch
inline constexpr std::int32_t CombatPushTicks = 10;       // a hit push is spread over this many ticks
inline constexpr std::int32_t CombatChainTicks = 22;      // the next light of a chain may start this long after one
inline constexpr std::int32_t CombatRegenDelayTicks = 40; // idle this long before stamina returns
inline constexpr std::int32_t CombatRegenMilli = 500;     // then this much each tick
inline constexpr std::int32_t CombatPlayerStaggerTicks = 45;
inline constexpr std::int32_t CombatOpponentStaggerTicks = 60;
inline constexpr std::int32_t CombatWedgeTicks = 150;     // a wedge laid on the floor holds this long
inline constexpr std::int32_t CombatWedgeRunMm = 1000;    // a charge that has run less kicks the wedge aside
inline constexpr std::int32_t CombatBlindedTicks = 75;    // a charger that looked into the lamp stands this long

struct CombatPoint
{
    std::int32_t XMm = 0, YMm = 0;
    bool operator==(const CombatPoint&) const = default;
};
enum class CombatShape : std::uint8_t { Sweep, Thrust, Burst };
enum class CombatPhase : std::uint8_t { Idle, Tell, Active, Recovery, Dodge, Stagger, Standby };
enum class CombatOutcome : std::uint8_t { Running, Won, Lost, Passed };
enum class CombatEventKind : std::uint8_t
{
    TellStarted, ActiveStarted, Hit, Guarded, GuardBroken, Parried, Dodged,
    WeakPointOpened, WeakPointStruck, Staggered, BarrierDown, RingOut, Touch, Standby,
    PlayerDown, Won, Lost, Passed, Reset,
    // Crashed: Who ran into Target, or into the wall when they are the same. A fellow that is run into
    // is dazed and lies open where its weak point is.
    Crashed, Wedged, Blinded
};
enum class CombatPress : std::uint8_t { None, Light, Heavy, Dodge };
enum class CombatBlockerShape : std::uint8_t { Round, Square };

struct CombatMoveDef
{
    std::string_view Id;
    CombatShape Shape = CombatShape::Sweep;
    std::int32_t TellTicks = 24, ActiveTicks = 6, RecoveryTicks = 30;
    std::int32_t ReachMm = 1800, DamageMilli = 18000, StaminaMilli = 0;
    std::int32_t SweepStartDeci = -600, SweepEndDeci = 600, HalfWidthDeci = 150;
    std::int32_t LineHalfWidthMm = 250;
    std::int32_t LungeMm = 0; // carried forward evenly over the active ticks
    bool Guardable = true, BreaksGuard = false, Feint = false, OpensWeakPoint = false;
    std::int32_t TellBells = 1; // evenly spaced in Tell, starting at phase tick zero
    std::int32_t MinRangeMm = 0; // not chosen while the player is nearer
    std::int32_t AimLockTicks = CombatAimLockTicks;
    // A charge: above zero, the body itself is the weapon. It runs straight along the locked aim for
    // at most this far, stands still in its tell, and takes as long as the lane needs (ActiveTicks is
    // not used). It strikes only what is ahead of it, within ReachMm of touching, and stops at whoever
    // it strikes. The safe ticks of a dodge do not help: get out of its way.
    std::int32_t ChargeMm = 0;
    std::int32_t ChargeMmPerTick = 160, BrakeTicks = 0; // the last ticks slow down evenly to a stop
    bool OpensOnlyOnMiss = false; // no weak point after a clean hit, nor after a charge that met a guard
    // Running is answer enough. It is then used on a player without the breath for a guard or a dodge too:
    // otherwise somebody who spends every breath on striking would never be attacked again.
    bool LeftAtARun = false;
    bool operator==(const CombatMoveDef&) const = default;
};
struct CombatBlocker
{
    CombatPoint Centre;
    std::int32_t RadiusMm = 500; // radius, or half the side of an axis-aligned square
    CombatBlockerShape Shape = CombatBlockerShape::Round;
    bool operator==(const CombatBlocker&) const = default;
};
/** What sets one opponent apart from the numbers of its encounter. A zero (for the walk, minus one)
 * leaves the encounter's number in force. */
struct CombatOpponentDef
{
    std::int32_t BodyMm = CombatBodyMm;
    std::uint8_t MoveMask = 0x0f; // which of the encounter's moves are its own
    std::int32_t ResolveMilli = 0, BalanceMilli = 0, PlatePermille = 0, WalkMmPerSecond = -1, TurnDeciPerTick = 0;
    std::int32_t Latches = 0, WeakTicks = 0, WeakWidthDeci = 0;
    std::int32_t WeakOffsetDeci = 0; // read only when WeakWidthDeci is set
    bool WeakBothSides = false; // a second arc at the mirrored offset
    std::int32_t HeavyLatches = 1; // what a heavy into the open weak point counts, except while it is dazed
    // Above zero: between strikes it keeps about this far away and circles, instead of closing in. It
    // starts nothing nearer than three quarters of it until it has been ready for PatienceTicks.
    std::int32_t StandoffMm = 0, PatienceTicks = 75;
    std::int32_t IdleSpreadTicks = 0; // up to this much longer between strikes, drawn from the seed
    bool BurstsAtWall = false; // a charge that runs into a wall or a fellow finishes it
    bool LeavesNoBody = false; // once in standby it is no longer in anybody's way
    std::int32_t WedgeNoseMm = 0; // above zero: a wedge this far ahead of its middle stops its charge
    std::int32_t WedgedTicks = 80;
    // Above zero: from this many latches on, its tells shorten, it turns twice as fast and its charges
    // come in pairs. Only the second of a pair opens the weak point.
    std::int32_t LateLatches = 0, LateTellPermille = 1000;
    bool operator==(const CombatOpponentDef&) const = default;
};
struct EncounterDef
{
    std::string_view Id;
    std::array<CombatMoveDef, CombatMoveLimit> Moves{};
    std::size_t MoveCount = 0, OpponentCount = 1;
    CombatPoint PlayerStart; // where the presenter stands the player, facing the first opponent
    std::array<CombatPoint, 2> Spawn{{{1000, 0}, {1000, -1000}}};
    bool TouchBout = false, LinkedBarrier = false, FixedInPlace = false;
    // The opponent keeps a front guard up while waiting and telling, so a strike scores only
    // against its strike, its recovery, its back or a stagger. Used by the club coach.
    bool HoldsGuard = false;
    std::int32_t OpponentResolveMilli = 100000, OpponentBalanceMilli = 40000;
    // Share of strike damage that passes plating anywhere except an open weak point or a stagger.
    std::int32_t PlatePermille = 1000;
    std::int32_t TouchesToWin = 5, LatchesToStandby = 2, WeakTicks = 60;
    std::int32_t WeakOffsetDeci = -900, WeakWidthDeci = 1200;
    std::int32_t IdleTicks = 20, WalkMmPerSecond = 1700, TurnDeciPerTick = 60;
    // Walls. Opponents are kept inside; the presenter needs matching collision for the player.
    CombatPoint ArenaMin{-12000, -12000}, ArenaMax{12000, 12000};
    std::array<CombatBlocker, CombatBlockerLimit> Blockers{};
    std::size_t BlockerCount = 0;
    std::int32_t RingHalfMm = 3000, RingOutTicks = 100; // touch bouts: a square ring round the origin
    std::uint32_t MaxTicks = 9000; // then the encounter resets, without a result
    // The exit is a shutter at X = ExitXMm between the two Y values. It is open only while
    // IsCombatExitOpen; the presenter keeps it solid otherwise.
    bool HasExit = false;
    std::int32_t ExitXMm = 3500, ExitMinYMm = 1000, ExitMaxYMm = 1800;
    std::int32_t BlindTicks = 125, SweepsPerBlind = 2;
    // While the exit is open, the strip between its two Y values, along the whole arena, shelters from
    // the strikes that open it. True for the tower's chimes; a fist or a drum passes through nobody.
    bool ExitStripShelters = true;
    // The opening sweep reaches everyone at X >= NarrowsMinXMm, however far away.
    bool CoversNarrows = false;
    std::int32_t NarrowsMinXMm = -1800, HitPushMm = 0;
    // The walls above are where a body of CombatBodyMm may have its middle; a bigger one stays further in.
    std::array<CombatOpponentDef, 2> Opponents{};
    bool operator==(const EncounterDef&) const = default;
};
struct CombatEnvelope
{
    std::int32_t FrozenReserve = 4; // clamped 4..10; +2500 stamina per rank above four
    std::int32_t TellPermille = 1000; // selected from 1000, 1250, 1500 (nearest lower)
    std::int32_t ParryTicks = 8; // selected from 8, 12, 16 (nearest lower)
    std::int32_t IncomingDamagePermille = 1000; // clamped 250..1000
    bool operator==(const CombatEnvelope&) const = default;
};
struct CombatInput
{
    std::int32_t XMm = 0, YMm = 0, FacingDeci = 0;
    bool Light = false, Heavy = false, Guard = false, Dodge = false; // Guard is held, the others are presses
    std::int32_t DodgeDeci = 0;
    bool operator==(const CombatInput&) const = default;
};
struct PlayerMotion
{
    std::int32_t WalkingPermille = 1000; // share of the body's own walking or running speed
    CombatPoint PushMm; // extra displacement for this one tick, applied through collision
    bool operator==(const PlayerMotion&) const = default;
};
struct CombatantState
{
    CombatPoint Position, PreviousPosition;
    std::int32_t FacingDeci = 0;
    std::string_view MoveId; // empty when no move is in progress
    std::int32_t MoveIndex = -1;
    CombatPhase Phase = CombatPhase::Idle;
    std::int32_t PhaseTick = 0, PhaseLength = 1;
    // World angles; a sweep travels counterclockwise from start to end.
    std::int32_t SweepStartDeci = 0, SweepEndDeci = 0, SweepNowDeci = 0;
    std::int32_t WeakArcDeci = 0, WeakWidthDeci = 0, WeakTicksLeft = 0; // open while ticks are left
    std::int32_t ResolveMilli = CombatMeterMax;
    std::int32_t BalanceMilli = 40000; // opponents only; the player has none
    std::int32_t StaminaMilli = CombatMeterMax, Touches = 0, Latches = 0;
    std::uint8_t HitMask = 0; // targets this swing has already met
    bool Guarding = false;
    std::int32_t AvoidSign = 1; // which way round a blocker
    std::int32_t DodgeDeci = 0;
    std::uint32_t MovesStarted = 0;
    std::int32_t LastMove = -1, PreviousMove = -1;
    CombatPoint LaneFrom; // the charge in progress: where it left, and how far it can run
    std::int32_t LaneMm = 0;
    bool LaneEndsAtWall = false;
    bool Landed = false;  // this swing met the player: a clean hit, or a charge of any kind
    bool Grazed = false;  // this charge has the player close ahead
    bool Rebound = false; // the first of a pair of charges is over
    std::int32_t WaitTicks = 0; // ready, without having found a move
    bool Dazed = false; // blinded or run into: it neither turns nor walks until this idle phase is over
    bool operator==(const CombatantState&) const = default;
};
struct CombatEvent
{
    std::uint32_t Tick = 0;
    CombatEventKind Kind = CombatEventKind::Hit;
    std::size_t Who = 0, Target = 0; // fighter indices
    CombatPoint Where; // for contacts, the point on the target's body nearest to Who
    std::string_view MoveId; // move Who was using
    std::int32_t AmountMilli = 0;
    bool operator==(const CombatEvent&) const = default;
};
struct CombatEventList
{
    std::array<CombatEvent, CombatEventLimit> Items{};
    std::size_t Count = 0;
    std::uint32_t HitPauseMs = 0; // longest pause asked for this tick, 0 or 60 to 90
    bool Overflow = false;
};
struct CombatMetrics
{
    std::int32_t DamageDealtMilli = 0, DamageTakenMilli = 0;
    std::int32_t HitsLanded = 0, HitsTaken = 0, Blocks = 0, Parries = 0, Dodges = 0;
    std::int32_t StaminaSpentMilli = 0, Latches = 0, DoubleTouches = 0;
    bool operator==(const CombatMetrics&) const = default;
};
struct CombatResult
{
    CombatOutcome Outcome = CombatOutcome::Running;
    CombatMetrics Metrics;
    CombatEnvelope Assistance; // recorded, never used for scoring
    std::uint32_t Ticks = 0; // since the start or the last reset
    std::uint32_t Resets = 0;
    std::uint64_t InputDigest = 0;
    bool operator==(const CombatResult&) const = default;
};
struct CombatFight
{
    // Definitions are copied. Id string storage must outlive the fight (built-ins are static).
    EncounterDef Definition;
    CombatEnvelope Envelope;
    std::array<CombatantState, CombatFighterLimit> Fighters{};
    CombatMetrics Metrics;
    PlayerMotion Motion; // what the body should do before the next sample
    CombatOutcome Outcome = CombatOutcome::Lost;
    std::uint64_t Seed = 0, InputDigest = 0;
    std::uint32_t Tick = 0, Resets = 0;
    std::int32_t StaminaMaxMilli = CombatMeterMax, IdleTicks = 0;
    CombatPress Buffered = CombatPress::None;
    std::int32_t BufferTicks = 0, BufferedDodgeDeci = 0, NextLight = 0, ChainTicks = 0;
    std::int32_t GuardDownTicks = CombatGuardRearmTicks; // since the guard was last up, no more than the rearm time
    std::int32_t GuardHeldTicks = 0; // since the guard button went down, no more than a parry can need
    std::int32_t BarrierDownTicks = 0; // a linked barrier is up when this is zero
    std::int32_t OutsideRingTicks = 0;
    std::int32_t SweepsInCycle = 0, BlindTicksLeft = 0; // chime cycle and leeward blind arc
    std::int32_t PushTicksLeft = 0, PushDeci = 0;
    std::size_t NextOpponent = 1;
    bool ParryArmed = false, PassBroken = false, GuardPressed = false, ValidDefinition = false;
    bool GuardSunk = false; // out of breath: the guard stays down until its button is pressed again
    CombatPoint WedgeAt; // lies there while WedgeTicksLeft is above zero
    std::int32_t WedgeTicksLeft = 0;
    bool operator==(const CombatFight&) const = default;
};

/** Wraps to 0..3599. */
PERFECTWORLDCORE_API std::int32_t CombatAngle(std::int32_t angle) noexcept;
/** Unit vector scaled by 10000, from a fixed one-degree sine table interpolated at tenths. */
PERFECTWORLDCORE_API CombatPoint CombatDirection(std::int32_t angle) noexcept;
PERFECTWORLDCORE_API std::int32_t CombatFacing(CombatPoint from, CombatPoint to) noexcept;
PERFECTWORLDCORE_API bool CombatInArc(CombatPoint from, CombatPoint to,
    std::int32_t facing, std::int32_t widthDeci, std::int32_t reachMm) noexcept;
PERFECTWORLDCORE_API const CombatMoveDef& PlayerCombatMove(std::size_t index) noexcept;
PERFECTWORLDCORE_API const EncounterDef* FindEncounter(std::string_view id) noexcept;
PERFECTWORLDCORE_API bool IsEncounterValid(const EncounterDef& definition) noexcept;
PERFECTWORLDCORE_API bool IsCombatValid(const CombatFight& fight) noexcept;
/** The exit can be crossed now: the blind arc is open, and since the previous one closed nothing
 * has struck the player or been merely blocked. Dodges and parries keep the crossing clean. */
PERFECTWORLDCORE_API bool IsCombatExitOpen(const CombatFight& fight) noexcept;
/** An invalid definition gives an inert fight whose outcome is Lost and ValidDefinition is false.
 *
 * Fair by construction: one opponent at a time is in Tell or Active, no Tell is shorter than 24
 * ticks, and no Tell starts while the player is unable to act (staggered, thrown, paused after a
 * touch, or in the first two ticks of a dodge). None starts that the player has not the stamina to
 * guard, or to dodge where only that will do. Two exceptions: a move that says LeftAtARun, because
 * legs are enough against it (the Old Roller's charge), and an opponent whose single move cannot be
 * guarded, and no built-in is one. Between strikes a guard stays up only while the stamina
 * for a dodge is left; below that it sinks and needs a new press, so a guard already up when a Tell
 * starts can always be left by a dodge. So nothing can hit a player who has not had a whole tell,
 * and the breath or the room to run, to answer it. What the player starts for themselves is their own risk: a heavy is
 * committed for 27 ticks, longer than the shortest tell. */
PERFECTWORLDCORE_API CombatFight StartCombat(const EncounterDef&, const CombatEnvelope&, std::uint64_t seed) noexcept;
/** One 20 ms tick. The body sample is trusted; Motion is what the body should do before the next.
 *
 * Contacts are swept along both bodies' movement in the tick and happen once per target per swing.
 * Order within a tick: phases advance, player acts, opponents move and choose, contacts, endings.
 * Endings: player down, then opponents finished, then passed. Touches in one tick count for nobody.
 * At Definition.MaxTicks everything returns to its start, Resets increases and Reset is emitted; the
 * presenter puts the player back at PlayerStart. The fight goes on and there is no result.
 * outEvents is always cleared. A finished fight never changes again. */
PERFECTWORLDCORE_API void StepCombat(CombatFight&, const CombatInput&, CombatEventList& outEvents) noexcept;
PERFECTWORLDCORE_API CombatResult ResultOf(const CombatFight&) noexcept;
/** The radius of one fighter's body circle; index zero is the player. Zero: nothing is left to walk into. */
PERFECTWORLDCORE_API std::int32_t CombatBodyOf(const CombatFight&, std::size_t who) noexcept;
/** From this latch count on the opponent fights its late way. */
PERFECTWORLDCORE_API bool IsCombatLate(const CombatFight&, std::size_t who) noexcept;
/** `from` lies where a strike would reach the weak point, if it is open. */
PERFECTWORLDCORE_API bool InCombatWeakArc(const CombatFight&, std::size_t who, CombatPoint from) noexcept;

// Two tools that answer a charge without a blow. Call them after StepCombat; both go into the digest.
/** Lays a wedge on the floor. A charge that has run far enough and meets it stands for its WedgedTicks
 * and has lost one latch. One wedge at a time; false when one already lies there or the fight is over. */
PERFECTWORLDCORE_API bool LayCombatWedge(CombatFight&, CombatPoint at) noexcept;
/** Breaks the tell of a charge: the opponent stands CombatBlindedTicks. False when it is telling no charge. */
PERFECTWORLDCORE_API bool BlindCombatOpponent(CombatFight&, std::size_t who, CombatEventList& outEvents) noexcept;

// The sampling rule, kept here so that it can be tested without an engine.
struct CombatControls
{
    // Levels sampled once a frame. A button pressed and released inside one frame must still be
    // reported as down for that frame.
    bool AttackHeld = false, Guard = false, Dodge = false;
    std::int32_t DodgeDeci = 0;
};
struct CombatSampler
{
    CombatControls Held;
    std::uint32_t AccumulatorMs = 0, PauseMsLeft = 0;
    std::int32_t HoldTicks = 0, DodgeDeci = 0;
    bool HeavySent = false, PendingLight = false, PendingDodge = false, PendingGuard = false;
};
/** Call once per rendered frame. Hit pause is paid from elapsed time first, then at most five ticks
 * are kept; the rest is dropped, never caught up. For a menu pause, do not call it. */
PERFECTWORLDCORE_API void QueueCombatFrame(CombatSampler&, std::uint32_t elapsedMs, const CombatControls&) noexcept;
/** True when a tick is due; fills the buttons and leaves position and facing to the caller. */
PERFECTWORLDCORE_API bool TakeCombatTick(CombatSampler&, CombatInput& bodySample) noexcept;
/** Stops rules and picture together. Overlapping pauses take the longer one. */
PERFECTWORLDCORE_API void PauseCombat(CombatSampler&, std::uint32_t pauseMs) noexcept;
} // namespace PerfectWorld
