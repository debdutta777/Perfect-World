#pragma once

#include <array>
#include <cstddef>
#include <cstdint>
#include <string_view>

#ifndef PERFECTWORLDCORE_API
#define PERFECTWORLDCORE_API
#endif

namespace PerfectWorld
{
inline constexpr std::int32_t CombatMeterMax = 100000;
inline constexpr std::int32_t CombatArenaMm = 12000;
inline constexpr std::uint32_t CombatTickMs = 20;
inline constexpr std::size_t CombatFighterLimit = 3; // player, then up to two opponents
inline constexpr std::size_t CombatMoveLimit = 4;
inline constexpr std::size_t CombatEventLimit = 64;
inline constexpr std::int32_t CombatBodyMm = 340;
inline constexpr std::size_t CombatBlockerLimit = 8;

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
    WeakPointOpened, WeakPointStruck, Staggered, BarrierDown, Touch, Standby,
    PlayerDown, Won, Lost, Passed, Reset
};
struct CombatMoveDef
{
    std::string_view Id;
    CombatShape Shape = CombatShape::Sweep;
    std::int32_t TellTicks = 24, ActiveTicks = 6, RecoveryTicks = 30;
    std::int32_t ReachMm = 1800, DamageMilli = 18000, StaminaMilli = 0;
    std::int32_t SweepStartDeci = -600, SweepEndDeci = 600, HalfWidthDeci = 150;
    std::int32_t LineHalfWidthMm = 250;
    std::int32_t LungeMm = 0;
    bool Guardable = true, BreaksGuard = false, Feint = false, OpensWeakPoint = false;
    std::int32_t TellBells = 1; // evenly spaced in Tell, starting at phase tick zero
    bool operator==(const CombatMoveDef&) const = default;
};
enum class CombatBlockerShape : std::uint8_t { Round, Square };
struct CombatBlocker
{
    CombatPoint Centre;
    std::int32_t RadiusMm = 500; // radius, or square half extent
    CombatBlockerShape Shape = CombatBlockerShape::Round;
    bool operator==(const CombatBlocker&) const = default;
};
struct EncounterDef
{
    std::string_view Id;
    std::array<CombatMoveDef, CombatMoveLimit> Moves{};
    std::size_t MoveCount = 0, OpponentCount = 1;
    std::array<CombatPoint, 2> Spawn{{{1000, 0}, {1000, -1000}}};
    bool TouchBout = false, LinkedBarrier = false, FixedInPlace = false;
    std::int32_t OpponentResolveMilli = 100000, OpponentBalanceMilli = 40000;
    std::int32_t TouchesToWin = 5, LatchesToStandby = 2, WeakTicks = 60;
    std::int32_t WeakOffsetDeci = -900, WeakWidthDeci = 1600;
    std::int32_t IdleTicks = 20, WalkMmPerSecond = 1700, TurnDeciPerTick = 60;
    CombatPoint ArenaMin{-12000, -12000}, ArenaMax{12000, 12000};
    std::array<CombatBlocker, CombatBlockerLimit> Blockers{};
    std::size_t BlockerCount = 0;
    std::int32_t RingHalfMm = 3000, RingOutTicks = 100;
    std::uint32_t MaxTicks = 9000; // reset, with no examination result
    bool HasExit = false;
    std::int32_t ExitXMm = 3500, ExitMinYMm = 1500, ExitMaxYMm = 4500;
    std::int32_t BlindTicks = 125, SweepsPerBlind = 2;
    // Ridge sweep reaches across this entire transverse narrows. The leeward
    // strip is safe only during the blind window; normal body sweeps still apply.
    bool CoversNarrows = false;
    std::int32_t NarrowsMinXMm = -1800, HitPushMm = 1000;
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
    bool Light = false, Heavy = false, Guard = false, Dodge = false;
    std::int32_t DodgeDeci = 0;
    bool operator==(const CombatInput&) const = default;
};
struct PlayerMotion
{
    std::int32_t WalkingPermille = 1000;
    CombatPoint PushMm; // collision-authoritative presenter applies before next body sample
    bool operator==(const PlayerMotion&) const = default;
};
// Optional portable presenter helper: call QueueCombatFrame once per rendered
// frame, then TakeCombatTick/StepCombat/body movement until Take returns false.
// Paused frames add no time; backlog is capped to five ticks, never caught up later.
struct CombatControls
{
    bool AttackHeld = false, Guard = false, Dodge = false;
    std::int32_t DodgeDeci = 0;
};
struct CombatSampler
{
    CombatControls Held;
    std::uint32_t AccumulatorMs = 0, HoldTicks = 0;
    bool HeavySent = false, PendingLight = false, PendingDodge = false, Paused = false;
};
struct CombatantState
{
    CombatPoint Position, PreviousPosition;
    std::int32_t FacingDeci = 0;
    std::string_view MoveId;
    std::int32_t MoveIndex = -1;
    CombatPhase Phase = CombatPhase::Idle;
    std::int32_t PhaseTick = 0, PhaseLength = 1;
    // World angles; a sweep travels counterclockwise through its signed def offsets.
    std::int32_t SweepStartDeci = 0, SweepEndDeci = 0, SweepNowDeci = 0;
    std::int32_t WeakArcDeci = 0, WeakWidthDeci = 0, WeakTicksLeft = 0;
    std::int32_t ResolveMilli = CombatMeterMax, BalanceMilli = 40000;
    std::int32_t StaminaMilli = CombatMeterMax, Touches = 0, Latches = 0;
    std::uint8_t HitMask = 0;
    bool Guarding = false, WeakStruck = false;
    std::int32_t AvoidSign = 1;
    std::int32_t DodgeDeci = 0;
    std::uint32_t MovesStarted = 0, SweepsCompleted = 0;
    std::int32_t LastMove = -1, PreviousMove = -1;
    bool operator==(const CombatantState&) const = default;
};
struct CombatEvent
{
    std::uint32_t Tick = 0;
    CombatEventKind Kind = CombatEventKind::Hit;
    std::size_t Who = 0, Target = 0;
    CombatPoint Where;
    std::string_view MoveId;
    std::int32_t AmountMilli = 0;
    bool operator==(const CombatEvent&) const = default;
};
struct CombatEventList
{
    std::array<CombatEvent, CombatEventLimit> Items{};
    std::size_t Count = 0;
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
    std::uint32_t Ticks = 0;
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
    PlayerMotion Motion;
    CombatOutcome Outcome = CombatOutcome::Lost;
    std::uint64_t Seed = 0, InputDigest = 0;
    std::uint32_t Tick = 0, GuardPressedTick = 0, Resets = 0;
    std::int32_t StaminaMaxMilli = CombatMeterMax, IdleTicks = 0;
    std::int32_t LightBufferTicks = 0, NextLight = 0, ChainTicks = 0, BlindTicksLeft = 0;
    std::int32_t GuardDownTicks = 20, BarrierDownTicks = 0, OutsideRingTicks = 0;
    std::size_t NextOpponent = 1;
    bool GuardHeld = false, ParryArmed = false, PassBroken = false, ValidDefinition = false;
    bool operator==(const CombatFight&) const = default;
};

/** Fixed 1-degree quarter sine table, interpolated at tenths; +X is angle zero.
 * Direction components have scale 10000. Geometry uses 64-bit dot/cross products. */
PERFECTWORLDCORE_API std::int32_t CombatAngle(std::int32_t angle) noexcept;
PERFECTWORLDCORE_API CombatPoint CombatDirection(std::int32_t angle) noexcept;
PERFECTWORLDCORE_API std::int32_t CombatFacing(CombatPoint from, CombatPoint to) noexcept;
PERFECTWORLDCORE_API bool CombatInArc(CombatPoint from, CombatPoint to,
    std::int32_t facing, std::int32_t widthDeci, std::int32_t reachMm) noexcept;
PERFECTWORLDCORE_API const CombatMoveDef& PlayerCombatMove(std::size_t index) noexcept;
PERFECTWORLDCORE_API const EncounterDef* FindEncounter(std::string_view id) noexcept;
PERFECTWORLDCORE_API bool IsEncounterValid(const EncounterDef& definition) noexcept;
PERFECTWORLDCORE_API bool IsCombatValid(const CombatFight& fight) noexcept;
PERFECTWORLDCORE_API CombatFight StartCombat(const EncounterDef&, const CombatEnvelope&, std::uint64_t seed) noexcept;
/** One 20 ms tick; no allocation, IO, clock or exceptions. Body samples are trusted
 * and arena-clamped, never moved by the reducer. Apply Motion through collision
 * before reporting the next body sample. Dodge pushes total 2600 mm on ticks 1..18.
 * Contacts sweep relative body paths against a 340 mm circle, once per swing.
 * Opponents turn at their authored rate until six tell ticks remain.
 * Light presses buffer 12 ticks; all lights have 10 startup ticks. Raising guard
 * pays 3000; only 20 ticks down rearms parry. Held guard prevents regeneration.
 * One strike latches per opening. Linked protection returns 250 ticks after parry;
 * either linked opponent in standby wins. Endings: player down, opponents, pass.
 * At MaxTicks state resets, emits Reset, and remains Running without a result.
 * Terminal calls clear events and are otherwise immutable. */
PERFECTWORLDCORE_API void StepCombat(CombatFight&, const CombatInput&, CombatEventList& outEvents) noexcept;
PERFECTWORLDCORE_API CombatResult ResultOf(const CombatFight&) noexcept;
PERFECTWORLDCORE_API void QueueCombatFrame(CombatSampler&, std::uint32_t elapsedMs,
    const CombatControls&, bool hitPause) noexcept;
PERFECTWORLDCORE_API bool TakeCombatTick(CombatSampler&, CombatInput& bodySample) noexcept;
} // namespace PerfectWorld
