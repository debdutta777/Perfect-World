#pragma once

#include "CombatRules.h"

// The school's practice hall, floor 1, the Chalk Yard, for one student alone. Specification:
// Docs/STORY_AND_AWAKENING.md sections 3.2 to 3.9. Four fights in one yard, one after the other: a
// Chalk Runner, a Slate Ram, one of each together, and the Old Roller. It stands on CombatRules and
// only adds what a floor has: the two ways through, falls, tools and the score. Integers, no clock,
// no allocation. Nothing here is saved, and nothing here gives power, evidence or conduct.
//
// One frame in the presenter is the same as for CombatRules, with StepHall in place of StepCombat and
// HallMotion in place of fight.Motion:
//   HallInput input; while (TakeCombatTick(sampler, input.Body)) { ...; StepHall(run, input, events); }
namespace PerfectWorld
{
// The floor's own numbers.
inline constexpr std::uint32_t HallBreakTicks = 75;      // between two fights: chalk dust, a breath, the next one rises
inline constexpr std::uint32_t HallLimitTicks = 21000;   // seven minutes: one team's turn on the floor
inline constexpr std::int32_t HallWedgeLayTicks = 20;    // kneeling: no step, no guard, no dodge
inline constexpr std::int32_t HallWedgeRestTicks = 260;  // until the next wedge is off the belt
inline constexpr std::int32_t HallLampRestTicks = 300;
inline constexpr std::int32_t HallLampReachMm = 6000;
inline constexpr std::int32_t HallLampWidthDeci = 300;

// The score, out of 1,000 (3.7). THE OWNER HAS NOT ANSWERED for a student alone; these are the places to change.
inline constexpr std::array<std::int32_t, 4> HallObjectivePoints{{70, 80, 100, 150}}; // each fight finished, by any way
inline constexpr std::int32_t HallSoloTeamPoints = 250;  // alone, nobody is left behind: whole once the floor is done
inline constexpr std::int32_t HallControlPoints = 200;
inline constexpr std::int32_t HallFallCost = 30;         // of control, down to zero
inline constexpr std::int32_t HallHitCost = 5;           // of control, for each clean hit taken
inline constexpr std::int32_t HallTimePoints = 150;
inline constexpr std::uint32_t HallParTicks = 6000;      // up to here time is whole; nothing is left of it at the limit
inline constexpr std::int32_t HallFallLimit = 4;         // the fourth fall ends the run

/** Bamboo: the padded stick. Lamp: the stick stays in the rack; a lens lamp in the hand, a wedge on the
 * belt, and no strike is ever made. */
enum class HallWay : std::uint8_t { Bamboo, Lamp };
enum class HallStage : std::uint8_t { Runner, Ram, Pair, Roller };
enum class HallOutcome : std::uint8_t { Running, Cleared, FellOut, BellRang, Invalid };
inline constexpr std::size_t HallStageCount = 4;

struct HallInput
{
    CombatInput Body;
    bool Lamp = false, Wedge = false; // presses; only the way of the lamp has them
    bool operator==(const HallInput&) const = default;
};
struct HallEvents
{
    CombatEventList Combat;
    bool StageBegan = false, StageCleared = false, Fell = false, WedgeLaid = false, LampLit = false, Ended = false;
};
struct HallScore
{
    std::int32_t Objective = 0, Team = 0, Control = 0, Time = 0, Total = 0;
    bool operator==(const HallScore&) const = default;
};
struct HallRun
{
    CombatFight Fight;
    CombatEnvelope Envelope;
    std::uint64_t Seed = 0, Digest = 0; // the digest of every fight so far
    HallWay Way = HallWay::Bamboo;
    HallStage Stage = HallStage::Runner;
    HallOutcome Outcome = HallOutcome::Invalid;
    std::uint32_t FightTicks = 0; // the time that is scored; breaks are free
    std::uint32_t BreakTicks = 0; // left of the break before the next fight
    std::uint32_t Tries = 0;      // fights begun
    std::int32_t Falls = 0, HitsTaken = 0, HitsLanded = 0, StagesCleared = 0;
    std::int32_t LayTicks = 0, WedgeRest = 0, LampRest = 0; // left of each
    bool FellLast = false; // the coming fight is a second try
    bool operator==(const HallRun&) const = default;
};

PERFECTWORLDCORE_API std::string_view HallEncounterId(HallStage) noexcept;
/** The floor begins in a break; the first fight rises when it is over, away from where the player is. */
PERFECTWORLDCORE_API HallRun StartHall(HallWay, const CombatEnvelope&, std::uint64_t seed) noexcept;
/** The rack is open between fights. False while one is on. */
PERFECTWORLDCORE_API bool ChooseHallWay(HallRun&, HallWay) noexcept;
/** One 20 ms tick. A fall costs control and starts the same fight again. */
PERFECTWORLDCORE_API void StepHall(HallRun&, const HallInput&, HallEvents& outEvents) noexcept;
/** What the body should do before the next sample. */
PERFECTWORLDCORE_API PlayerMotion HallMotion(const HallRun&) noexcept;
PERFECTWORLDCORE_API bool IsHallFighting(const HallRun&) noexcept;
/** The score as it stands. The same top score on every way; assistance and way are not scored. */
PERFECTWORLDCORE_API HallScore HallScoreOf(const HallRun&) noexcept;
PERFECTWORLDCORE_API bool IsHallValid(const HallRun&) noexcept;
} // namespace PerfectWorld
