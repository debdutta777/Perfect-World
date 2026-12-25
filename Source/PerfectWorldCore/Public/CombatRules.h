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
    PlayerDown, Won, Lost, Passed
};
struct CombatMoveDef
{
    std::string_view Id;
    CombatShape Shape = CombatShape::Sweep;
    std::int32_t TellTicks = 24, ActiveTicks = 6, RecoveryTicks = 30;
    std::int32_t ReachMm = 1800, DamageMilli = 18000, StaminaMilli = 0;
    std::int32_t SweepStartDeci = -600, SweepEndDeci = 600, HalfWidthDeci = 150;
    std::int32_t LineHalfWidthMm = 250;
    bool Guardable = true, BreaksGuard = false, Feint = false, OpensWeakPoint = false;
    std::int32_t TellBells = 1; // evenly spaced in Tell, starting at phase tick zero
    bool operator==(const CombatMoveDef&) const = default;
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
    std::int32_t IdleTicks = 20, ApproachMmPerTick = 35;
    std::uint32_t MaxTicks = 15000; // five minutes; timeout is Lost, never a free pass
    bool HasExit = false;
    std::int32_t ExitXMm = 3500, ExitMinYMm = 1500, ExitMaxYMm = 4500;
    std::int32_t BlindTicks = 125, SweepsPerBlind = 2;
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
struct CombatantState
{
    CombatPoint Position;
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
    bool Guarding = false;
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
    CombatOutcome Outcome = CombatOutcome::Lost;
    std::uint64_t Seed = 0, InputDigest = 0;
    std::uint32_t Tick = 0, GuardPressedTick = 0;
    std::int32_t StaminaMaxMilli = CombatMeterMax, IdleTicks = 0;
    std::int32_t LightBufferTicks = 0, NextLight = 0, ChainTicks = 0, BlindTicksLeft = 0;
    std::size_t NextOpponent = 1;
    bool GuardHeld = false, PassBroken = false, ValidDefinition = false;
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
/** One 20 ms tick. Clears outEvents even after termination; a terminal fight is immutable.
 * Existing phases advance before input/contact; new phases start at tick zero. Positions
 * are trusted presenter body samples, clamped to the arena; dodge never moves the body.
 * Tells lock opponent facing. One move can contact each target only once. Light presses
 * buffer for 22 ticks; chains start after full recovery. Heavy cannot buffer a chain.
 * Guard works in Idle/Recovery only; dodge may cancel Recovery, never Tell/Active.
 * Idle for regeneration means no combat action or held guard; walking is allowed.
 * Clean touches pause both fighters for 40 ticks. Only full light recovery advances
 * a chain; an interrupted strike restarts at light one. Simultaneous tower defeat
 * is Lost. A guarded/parried/dodged contact consumes that move's contact as well.
 * Contact is sampled simultaneously: simultaneous clean bout touches cancel both. Any contact
 * breaks the current pass attempt. Crossing +X in the leeward lane must occur during
 * one uninterrupted blind window, including both endpoints of the sampled segment. */
PERFECTWORLDCORE_API void StepCombat(CombatFight&, const CombatInput&, CombatEventList& outEvents) noexcept;
PERFECTWORLDCORE_API CombatResult ResultOf(const CombatFight&) noexcept;
} // namespace PerfectWorld
