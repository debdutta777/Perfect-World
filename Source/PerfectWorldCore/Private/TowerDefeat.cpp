#include "TowerDefeat.h"

#include "RandomStreams.h"

#include <algorithm>

namespace PerfectWorld
{
namespace
{
/** The Tower's day turns at 06:00, which is where the campaign's minute zero lies. */
static_assert(MinutesPerDay == 1440);

std::int64_t TdTowerDay(GameInstant instant)
{
    std::int64_t day = instant / MinutesPerDay;
    return instant % MinutesPerDay < 0 ? day - 1 : day;
}

std::vector<TowerLesson>::iterator TdLesson(TowerFallBook& book, std::int32_t floor)
{
    return std::lower_bound(book.Lessons.begin(), book.Lessons.end(), floor,
                            [](const TowerLesson& lesson, std::int32_t key) { return lesson.Floor < key; });
}

void TdLearn(TowerFallBook& book, std::int32_t floor, std::int32_t levelsAhead)
{
    if (floor <= book.BestBossFloor)
        return;
    const std::int32_t half = levelsAhead >= TowerLessonFullFromLevels ? 2 : 1;
    auto at = TdLesson(book, floor);
    if (at == book.Lessons.end() || at->Floor != floor)
        at = book.Lessons.insert(at, {floor, 0});
    at->HalfLevels = std::min(at->HalfLevels + half, 2 * TowerLessonLevelsMax);
}

/** Up to `pieces` of what can drop, each with the same chance. */
std::vector<TowerHangingPiece> TdDraw(const TowerDefeatInput& defeat, std::int32_t pieces, std::int32_t fall, GameInstant opens)
{
    std::vector<TowerWornPiece> loose;
    for (const TowerWornPiece& piece : defeat.Worn)
    {
        if (!piece.NeverDrops)
            loose.push_back(piece);
    }
    // The order a caller lists them in must not decide anything.
    std::sort(loose.begin(), loose.end(), [](const TowerWornPiece& a, const TowerWornPiece& b) { return a.Slot < b.Slot; });
    const std::array<std::int64_t, 2> key = {fall, defeat.Floor};
    RandomStream draw = KeyedRandomStream(defeat.LifeSeed, RandomStreamId::Tower, key, "climb.fall.gear");
    std::vector<TowerHangingPiece> dropped;
    while (static_cast<std::int32_t>(dropped.size()) < pieces && !loose.empty())
    {
        const std::size_t pick = static_cast<std::size_t>(draw.NextBelow(loose.size()));
        dropped.push_back({loose[pick].GearId, loose[pick].Slot, defeat.Floor, fall, opens + TowerSpareDays * MinutesPerDay,
                           opens + TowerCrewDays * MinutesPerDay});
        loose.erase(loose.begin() + static_cast<std::ptrdiff_t>(pick));
    }
    return dropped;
}

std::string TdIssue(const TowerFallBook& book, const TowerDefeatInput& defeat)
{
    if (defeat.Floor < 1)
        return "climb.fall.bad_floor";
    if (defeat.At < 0 || !book.OpenAt(defeat.At))
        return "climb.fall.tower_shut";
    std::array<bool, TowerGearSlotCount> worn{};
    for (const TowerWornPiece& piece : defeat.Worn)
    {
        const std::size_t slot = static_cast<std::size_t>(piece.Slot);
        if (slot >= worn.size() || worn[slot] || piece.GearId.empty())
            return "climb.fall.bad_gear";
        worn[slot] = true;
    }
    return {};
}

template <typename Wanted>
std::vector<TowerReturnedPiece> TdTake(TowerFallBook& book, std::int32_t finishLost, std::int32_t feePercent, Wanted wanted)
{
    std::vector<TowerReturnedPiece> back;
    for (const TowerHangingPiece& piece : book.Hanging)
    {
        if (wanted(piece))
            back.push_back({piece, finishLost, feePercent});
    }
    std::erase_if(book.Hanging, wanted);
    return back;
}
} // namespace

const TowerDefeatPrice& TowerPriceOf(std::int32_t floor) noexcept
{
    for (const TowerDefeatPrice& row : TowerDefeatTable)
    {
        if (floor <= row.LastFloor)
            return row;
    }
    return TowerDefeatTable.back();
}

std::int64_t TowerGround(std::int32_t bestBossFloor) noexcept
{
    const std::int32_t tier = bestBossFloor / TowerFloorsPerTier * TowerFloorsPerTier;
    return tier < TowerFloorsPerTier ? 1 : std::max<std::int64_t>(1, TowerFloorLevel(tier) - TowerGroundLevelsBelow);
}

GameInstant TowerOpensAgain(GameInstant fellAt, std::int32_t days) noexcept
{
    return (TdTowerDay(fellAt) + std::max(days, 0)) * MinutesPerDay;
}

std::int32_t TowerLessonLevels(const TowerFallBook& book, std::int32_t floor) noexcept
{
    for (const TowerLesson& lesson : book.Lessons)
    {
        if (lesson.Floor == floor)
            return std::min(TowerLessonLevelsMax, lesson.HalfLevels / 2);
    }
    return 0;
}

TowerDefeatReceipt ApplyTowerDefeat(ClassState& state, TowerFallBook& book, const TowerDefeatInput& defeat)
{
    TowerDefeatReceipt receipt;
    receipt.Error = TdIssue(book, defeat);
    if (!receipt.Ok())
        return receipt;
    const TowerDefeatPrice& price = TowerPriceOf(defeat.Floor);
    // Only falls the table charges levels for are counted, so cheap falls low down protect nobody high up.
    book.CostlyInARow += price.Levels > 0 && book.CostlyInARow <= TowerCostlyFallsInARow ? 1 : 0;
    receipt.Spared = price.Levels > 0 && book.CostlyInARow > TowerCostlyFallsInARow;
    receipt.LevelsAsked = receipt.Spared ? 0 : price.Levels;
    receipt.Days = price.Days;
    receipt.OpensAt = TowerOpensAgain(defeat.At, price.Days);
    receipt.XpLost = state.Xp;
    receipt.LevelsLost = LoseLevels(state, receipt.LevelsAsked, TowerGround(book.BestBossFloor));
    ++book.Falls;
    receipt.Dropped = TdDraw(defeat, price.Pieces, book.Falls, receipt.OpensAt);
    receipt.FieldKitLostPermille = receipt.Dropped.empty() ? TowerFieldKitLostPermille : 0;
    TdLearn(book, defeat.Floor, defeat.LevelsAhead);
    book.ClosedUntil = receipt.OpensAt;
    book.Hanging.insert(book.Hanging.end(), receipt.Dropped.begin(), receipt.Dropped.end());
    return receipt;
}

std::vector<TowerReturnedPiece> TowerFloorBeaten(TowerFallBook& book, std::int32_t floor)
{
    book.CostlyInARow = 0;
    book.BestBossFloor = std::max(book.BestBossFloor, floor);
    std::erase_if(book.Lessons, [&](const TowerLesson& lesson) { return lesson.Floor <= book.BestBossFloor; });
    return TdTake(book, 1, 0, [floor](const TowerHangingPiece& piece) { return piece.Floor == floor; });
}

void TowerSomethingWon(TowerFallBook& book) noexcept
{
    book.CostlyInARow = 0;
}

std::vector<TowerReturnedPiece> TowerTeamCarriesDown(TowerFallBook& book, std::int32_t floor)
{
    const std::int32_t fall = book.Falls;
    return TdTake(book, 0, 0, [floor, fall](const TowerHangingPiece& piece) { return piece.Floor == floor && piece.Fall == fall; });
}

std::vector<TowerReturnedPiece> TowerCrewBrings(TowerFallBook& book, GameInstant now)
{
    return TdTake(book, 1, TowerCrewFeePercent, [now](const TowerHangingPiece& piece) { return piece.CrewBringsAt <= now; });
}
} // namespace PerfectWorld
