#pragma once

#include "CombatRules.h"

// Shared by the Combat*.cpp files only.
namespace PerfectWorld::CombatInternal
{
/** The move a fighter is using. Only valid while MoveIndex is not negative. */
const CombatMoveDef& MoveOf(const CombatFight&, std::size_t who) noexcept;
CombatPoint Offset(CombatPoint, std::int32_t angle, std::int32_t mm) noexcept;
bool Within(CombatPoint, CombatPoint, std::int32_t mm) noexcept;
/** A body may move along this segment: inside the walls (or the ring) and clear of blockers. */
bool PathClear(const EncounterDef&, CombatPoint from, CombatPoint to) noexcept;
bool OutsideRing(const EncounterDef&, CombatPoint) noexcept;
/** Turns and moves one opponent for this tick. */
void MoveOpponent(CombatFight&, std::size_t who) noexcept;
/** Fills Motion from the player's phase after everything else in the tick is known. */
void PlayerMovement(CombatFight&) noexcept;
/** This tick's strike by who meets target for the first time in the swing. */
bool Contacts(const CombatFight&, std::size_t who, std::size_t target) noexcept;

void HashNumber(std::uint64_t& digest, std::uint64_t value) noexcept;
void HashText(std::uint64_t& digest, std::string_view) noexcept;
/** Back to the start after MaxTicks, keeping the digest and counting the reset. */
void ResetCombat(CombatFight&) noexcept;
} // namespace PerfectWorld::CombatInternal
