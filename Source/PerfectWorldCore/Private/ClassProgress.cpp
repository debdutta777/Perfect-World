#include "ClassProgress.h"

#include <algorithm>
#include <limits>

// The numbers of a level, a floor's pay, work, and what a clear, a work block and a defeat do to the level.
// The class sheet is in ClassSheet.cpp.
namespace PerfectWorld
{
namespace
{
struct CpHeightPoint
{
    std::int64_t Week;
    std::int64_t Floor;
};
// Chosen, not computed (FOURTEEN_REALMS 4.2; FIFTH in the script): weeks after 21 June 2044, floor held by five nations.
constexpr std::array<CpHeightPoint, 6> CpHeightWithoutPlayer = {{{0, 20}, {62, 20}, {102, 38}, {159, 78}, {190, 100}, {423, 124}}};

/** Adds experience and climbs the levels it pays for. Returns the levels gained. */
std::int32_t CpGain(ClassState& state, std::int64_t xp)
{
    const std::int32_t before = state.Level;
    state.Xp += xp;
    while (state.Level < ClassLevelStorageMax && state.Xp >= ClassXpNeeded(state.Level))
    {
        state.Xp -= ClassXpNeeded(state.Level);
        ++state.Level;
    }
    if (state.Level == ClassLevelStorageMax)
        state.Xp = std::min(state.Xp, ClassXpNeeded(state.Level) - 1);
    state.HighestLevel = std::max(state.HighestLevel, state.Level);
    return state.Level - before;
}

std::int64_t CpNewGround(const ClassState& state, std::int64_t xp)
{
    return state.NewGround && state.HighestLevel < ClassNewGroundLevel ? xp * ClassNewGroundPermille / 1000 : xp;
}
} // namespace

std::int64_t ClassXpNeeded(std::int64_t level) noexcept
{
    return ClassXpBase + ClassXpPerLevel * std::max<std::int64_t>(level, 1);
}

std::int64_t TowerFloorLevel(std::int32_t floor) noexcept
{
    const std::int64_t n = std::max(floor, 1);
    return n <= 10 ? n : n <= 20 ? 2 * n - 10 : 2 * n;
}

std::int64_t TowerFloorYardstick(std::int32_t floor) noexcept
{
    return ClassXpNeeded(TowerFloorLevel(floor)) * (floor <= 10 ? 1 : 2);
}

std::int32_t TowerFloorWays(std::int32_t floor) noexcept
{
    return floor <= 10 ? 3 : floor <= 20 ? 5 : floor == TowerWallFloor ? 6 : 2;
}

std::int64_t TowerBossXp(std::int32_t floor) noexcept
{
    const std::int64_t share = TowerFloorYardstick(floor) * (floor >= TowerWallFloor ? 40 : 50) / 100;
    if (floor == TowerWallFloor)
        return share * TowerWallBossPays;
    return floor > 0 && floor % TowerFloorsPerTier == 0 ? share * TowerTierBossPays : share;
}

std::int64_t TowerWayXp(std::int32_t floor) noexcept
{
    const std::int64_t percent = floor <= 10 ? 20 : floor <= 20 ? 17 : floor == TowerWallFloor ? 14 : 70;
    return TowerFloorYardstick(floor) * percent / 100;
}

std::int32_t TowerVisitBlocks(std::int32_t floor, bool clearedBefore) noexcept
{
    const std::int32_t blocks = floor <= 10 ? 1 : floor <= 100 ? 3 : 16;
    return clearedBefore ? (blocks + 1) / 2 : blocks;
}

std::int32_t ClassPayPermille(std::int64_t level, std::int64_t floorLevel) noexcept
{
    if (floorLevel >= level)
        return static_cast<std::int32_t>(
            std::min<std::int64_t>(ClassPayCapPermille, 1000 + ClassPayPerLevelAbovePermille * (floorLevel - level)));
    return static_cast<std::int32_t>(
        std::max<std::int64_t>(ClassPayFloorPermille, 1000 - ClassPayPerLevelBelowPermille * (level - floorLevel - 1)));
}

std::int64_t ClassWorkBlockXp(std::int64_t level) noexcept
{
    return 10 + 3 * std::max<std::int64_t>(level, 1) / 2;
}

std::int64_t ClassWorkCeiling(std::int32_t floorFiveNationsHold) noexcept
{
    return std::max<std::int64_t>(ClassWorkAlwaysReaches, TowerFloorLevel(floorFiveNationsHold) - ClassWorkLevelsBehind);
}

std::int32_t WorldHeightWithoutPlayer(std::int64_t week) noexcept
{
    const std::int64_t at = std::max<std::int64_t>(week, 0);
    for (std::size_t i = 1; i < CpHeightWithoutPlayer.size(); ++i)
    {
        const CpHeightPoint& from = CpHeightWithoutPlayer[i - 1];
        const CpHeightPoint& to = CpHeightWithoutPlayer[i];
        if (at <= to.Week)
            return static_cast<std::int32_t>(from.Floor + (at - from.Week) * (to.Floor - from.Floor) / (to.Week - from.Week));
    }
    return static_cast<std::int32_t>(CpHeightWithoutPlayer.back().Floor);
}

std::int32_t ClassFloorPay(const ClassState& state, TowerClearKind kind, std::int32_t floor) noexcept
{
    const std::int64_t made = TowerFloorLevel(floor);
    if (state.HighestLevel <= made)
        return ClassPayPermille(state.HighestLevel, made);
    if (kind == TowerClearKind::Way && ClassWayBonusFromPresentLevel)
        return ClassPayPermille(state.Level, made);
    return ClassPayPermille(std::max<std::int64_t>(state.Level, made), made);
}

ClassCredit CreditTowerClear(ClassState& state, const TowerClearInput& clear)
{
    ClassCredit credit;
    if (clear.Floor < 1 || clear.PartySize < 1 || clear.Kind > TowerClearKind::Mark)
    {
        credit.Refusal = ClassRefusal::BadInput;
        return credit;
    }
    // A lost level comes back whole, before the pay is worked out.
    if (clear.Kind != TowerClearKind::Mark && state.Level < state.HighestLevel &&
        TowerFloorLevel(clear.Floor) >= std::int64_t{state.Level} - ClassWinBackFloorLevels)
    {
        ++state.Level;
        // What was inside the level below fits in the next one, which needs more.
        credit.LevelsWonBack = 1;
    }
    if (!clear.FirstTime)
        return credit;
    std::int64_t xp = clear.Kind == TowerClearKind::Way    ? TowerWayXp(clear.Floor)
                      : clear.Kind == TowerClearKind::Boss ? TowerBossXp(clear.Floor)
                                                           : TowerBossXp(clear.Floor) / TowerMarkDivisor;
    xp = xp * ClassFloorPay(state, clear.Kind, clear.Floor) / 1000;
    if (clear.PartySize > TowerFullPayParty)
        xp = xp * (1000 * TowerFullPayParty / clear.PartySize) / 1000;
    credit.Xp = CpNewGround(state, xp);
    credit.LevelsGained = CpGain(state, credit.Xp);
    return credit;
}

ClassCredit CreditWorkBlock(ClassState& state, std::int64_t week, std::int32_t floorFiveNationsHold)
{
    ClassCredit credit;
    if (week < 0 || week < state.WeekIndex || floorFiveNationsHold < 1)
    {
        credit.Refusal = ClassRefusal::BadInput;
        return credit;
    }
    if (week == state.WeekIndex && state.WorkBlocksThisWeek >= ClassWorkBlocksAWeek)
    {
        credit.Refusal = ClassRefusal::WeekFull;
        return credit;
    }
    if (week != state.WeekIndex)
    {
        state.WeekIndex = week;
        state.WorkBlocksThisWeek = 0;
    }
    ++state.WorkBlocksThisWeek;
    ++state.WorkBlocksTotal;
    if (state.Level < state.HighestLevel)
    {
        if (++state.WinBackBlocks == ClassWorkBlocksForALevel)
        {
            state.WinBackBlocks = 0;
            ++state.Level;
            credit.LevelsWonBack = 1;
        }
        return credit;
    }
    if (state.Level >= ClassWorkCeiling(floorFiveNationsHold))
    {
        credit.HeldByWorld = true;
        return credit;
    }
    state.WinBackBlocks = 0;
    credit.Xp = CpNewGround(state, ClassWorkBlockXp(state.Level));
    credit.LevelsGained = CpGain(state, credit.Xp);
    return credit;
}

std::int32_t LoseLevels(ClassState& state, std::int32_t levels, std::int64_t ground)
{
    const std::int64_t wanted = std::int64_t{state.Level} - std::max(levels, 0);
    const std::int64_t held = std::max<std::int64_t>({wanted, ground, 1});
    // The ground never lifts anybody up.
    const std::int32_t next = static_cast<std::int32_t>(std::min<std::int64_t>(state.Level, held));
    const std::int32_t lost = state.Level - next;
    state.Level = next;
    state.Xp = 0;
    return lost;
}

std::string_view ClassRefusalCode(ClassRefusal refusal) noexcept
{
    switch (refusal)
    {
    case ClassRefusal::None: return {};
    case ClassRefusal::BadInput: return "class.bad_input";
    case ClassRefusal::UnknownClass: return "class.unknown_class";
    case ClassRefusal::NoClass: return "class.no_class";
    case ClassRefusal::AlreadyChosen: return "class.already_chosen";
    case ClassRefusal::SameClass: return "class.same_class";
    case ClassRefusal::ChangeNotAllowed: return "class.change_not_allowed";
    case ClassRefusal::TurnTooSoon: return "class.turn_too_soon";
    case ClassRefusal::NoPoints: return "class.no_points";
    case ClassRefusal::PointsAsleep: return "class.points_asleep";
    case ClassRefusal::UnknownSkill: return "class.unknown_skill";
    case ClassRefusal::RankAtTop: return "class.rank_at_top";
    case ClassRefusal::MasteryTooLow: return "class.mastery_too_low";
    case ClassRefusal::TrainingOver: return "class.training_over";
    case ClassRefusal::RoadClosed: return "class.road_closed";
    case ClassRefusal::UnknownBranch: return "class.unknown_branch";
    case ClassRefusal::WeekFull: return "class.week_full";
    }
    return {};
}
} // namespace PerfectWorld
