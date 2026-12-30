#pragma once

#include "CombatRules.h"

// Shared by the Combat*.cpp files only.
namespace PerfectWorld::CombatInternal
{
/** The move a fighter is using. Only valid while MoveIndex is not negative. */
const CombatMoveDef& MoveOf(const CombatFight&, std::size_t who) noexcept;
CombatPoint Offset(CombatPoint, std::int32_t angle, std::int32_t mm) noexcept;
bool Within(CombatPoint, CombatPoint, std::int32_t mm) noexcept;
/** An opponent's own numbers with the encounter's filled in. */
CombatOpponentDef OpponentOf(const EncounterDef&, std::size_t who) noexcept;
/** Measures the lane of a charge from where the opponent stands and returns how long it takes. */
std::int32_t StartLane(CombatFight&, std::size_t who) noexcept;
/** The charge in progress would run into another opponent if it left now. */
bool FellowInLane(const CombatFight&, std::size_t who, std::int32_t rangeMm) noexcept;
/** What stopped a charge in this tick. */
enum class LaneStop : std::uint8_t { None, Fellow, Wedge };
/** A body may move along this segment: inside the walls (or the ring) and clear of blockers. */
bool PathClear(const EncounterDef&, CombatPoint from, CombatPoint to, std::int32_t bodyMm = CombatBodyMm) noexcept;
bool OutsideRing(const EncounterDef&, CombatPoint) noexcept;
/** Turns and moves one opponent for this tick. A charge says what it ran into. */
LaneStop MoveOpponent(CombatFight&, std::size_t who) noexcept;
/** Fills Motion from the player's phase after everything else in the tick is known. */
void PlayerMovement(CombatFight&) noexcept;
/** This tick's strike by who meets target for the first time in the swing. */
bool Contacts(const CombatFight&, std::size_t who, std::size_t target) noexcept;
/** The player is still ahead of the charge / the charge passes close by in this tick. */
bool AheadOf(const CombatFight&, std::size_t who) noexcept;
bool PassesClose(const CombatFight&, std::size_t who) noexcept;

void HashNumber(std::uint64_t& digest, std::uint64_t value) noexcept;
void HashText(std::uint64_t& digest, std::string_view) noexcept;
/** Back to the start after MaxTicks, keeping the digest and counting the reset. */
void ResetCombat(CombatFight&) noexcept;
} // namespace PerfectWorld::CombatInternal
