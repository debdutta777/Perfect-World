#pragma once

#include "ClassProgress.h"
#include "GameClock.h"

#include <array>
#include <cstddef>
#include <cstdint>
#include <string>
#include <string_view>
#include <vector>

#ifndef PERFECTWORLDCORE_API
#define PERFECTWORLDCORE_API
#endif

namespace PerfectWorld
{
/**
 * What a defeat in the endless Tower costs (order SP-5; ENDLESS_TOWER.md 2.4):
 * the Tower is shut for a while, levels are lost, gear drops, and all of it can
 * be won back. Pure integer rules; nobody dies and nothing is ever gone for good.
 *
 * Not the virtual examination tower (Tower.h). Nothing here is saved: the Tower's
 * climb state (order ET-3) will own TowerFallBook. A duel on the white circle does
 * not come here at all; a defeat by a rival crew costs exactly this table.
 *
 * WAITING FOR THE OWNER, D4b, two constants: TowerBeginnerLevelsLost (floors 1 to
 * 5 take no whole level) and TowerCostlyFallsInARow (the third fall in a row that
 * would cost levels takes days and gear only).
 */
struct TowerDefeatPrice
{
    std::int32_t LastFloor = 0;
    /** Game days the Tower is shut to you. */
    std::int32_t Days = 0;
    std::int32_t Levels = 0;
    /** Pieces of worn gear that drop. */
    std::int32_t Pieces = 0;

    friend bool operator==(const TowerDefeatPrice&, const TowerDefeatPrice&) = default;
};

/** OWNER D4b: whole levels lost on floors 1 to 5. */
constexpr std::int32_t TowerBeginnerLevelsLost = 0;
/** OWNER D4b: so many defeats running cost levels; the next ones do not, until anything is won. */
constexpr std::int32_t TowerCostlyFallsInARow = 2;

/** The table. The last row holds for every floor above 150: the Tower goes on, the price does not grow. */
constexpr std::array<TowerDefeatPrice, 13> TowerDefeatTable = {{
    {5, 1, TowerBeginnerLevelsLost, 1},
    {10, 3, 1, 1},
    {20, 7, 2, 1},
    {30, 10, 3, 2},
    {40, 12, 3, 2},
    {50, 14, 4, 2},
    {60, 17, 4, 2},
    {70, 20, 4, 3},
    {80, 23, 5, 3},
    {90, 26, 5, 3},
    {100, 30, 6, 3},
    {150, 35, 7, 4},
    {2'147'483'647, 42, 8, 4},
}};
/** A beaten tier boss holds you this many levels below its floor. */
constexpr std::int32_t TowerGroundLevelsBelow = 5;
constexpr std::int32_t TowerSpareDays = 7;
constexpr std::int32_t TowerCrewDays = 30;
/** The net crew asks this part of what the piece cost to make, in game money. */
constexpr std::int32_t TowerCrewFeePercent = 25;
constexpr std::int32_t TowerFieldKitLostPermille = 500;
/** Each defeat on a floor teaches one level there, or half of one when you were this far too weak; five at most. */
constexpr std::int32_t TowerLessonLevelsMax = 5;
constexpr std::int32_t TowerLessonFullFromLevels = -8;

[[nodiscard]] PERFECTWORLDCORE_API const TowerDefeatPrice& TowerPriceOf(std::int32_t floor) noexcept;
/** The level nobody falls below who has beaten this floor. */
[[nodiscard]] PERFECTWORLDCORE_API std::int64_t TowerGround(std::int32_t bestBossFloor) noexcept;
/** A ban ends at 06:00. The Tower's day runs from 06:00 to 06:00, so a fall at 02:00 belongs to the day before. */
[[nodiscard]] PERFECTWORLDCORE_API GameInstant TowerOpensAgain(GameInstant fellAt, std::int32_t days) noexcept;

enum class TowerGearSlot : std::uint8_t
{
    MainTool = 0,
    SecondTool,
    Coat,
    Boots,
    FittingOne,
    FittingTwo
};
constexpr std::size_t TowerGearSlotCount = 6;

/** What a climber wore when the fight began. */
struct TowerWornPiece
{
    TowerGearSlot Slot = TowerGearSlot::MainTool;
    std::string GearId;
    /**
     * True for what never drops: the plain first tool of the class, and whatever is not climbing gear. The plumb,
     * everyday clothes, glasses, hearing aids, artificial limbs, wheelchairs, keepsakes, papers and the phone are not
     * worn pieces at all and must not be listed.
     */
    bool NeverDrops = false;
};

struct TowerHangingPiece
{
    std::string GearId;
    TowerGearSlot Slot = TowerGearSlot::MainTool;
    /** It hangs in the boss's hall of this floor. */
    std::int32_t Floor = 0;
    /** Which fall dropped it (TowerFallBook::Falls at that moment). */
    std::int32_t Fall = 0;
    /** A maker can have a spare ready by then; the net crew has the piece at the counter by then, for a fee. */
    GameInstant SpareReadyAt = 0;
    GameInstant CrewBringsAt = 0;

    friend bool operator==(const TowerHangingPiece&, const TowerHangingPiece&) = default;
};

struct TowerLesson
{
    std::int32_t Floor = 0;
    /** Two for a level. */
    std::int32_t HalfLevels = 0;

    friend bool operator==(const TowerLesson&, const TowerLesson&) = default;
};

/** The part of the climb these rules need. ET-3 will own and save it. */
struct TowerFallBook
{
    std::int32_t BestBossFloor = 0;
    /** Falls ever; also the key of the gear draw. */
    std::int32_t Falls = 0;
    /** Falls running that cost levels by the table. */
    std::int32_t CostlyInARow = 0;
    GameInstant ClosedUntil = 0;
    /** Ascending by floor; only floors not yet beaten. */
    std::vector<TowerLesson> Lessons;
    /** In the order dropped. */
    std::vector<TowerHangingPiece> Hanging;

    [[nodiscard]] bool OpenAt(GameInstant now) const { return now >= ClosedUntil; }

    friend bool operator==(const TowerFallBook&, const TowerFallBook&) = default;
};

/** Levels this floor counts as more for you because you fell here before, 0..5. */
[[nodiscard]] PERFECTWORLDCORE_API std::int32_t TowerLessonLevels(const TowerFallBook& book, std::int32_t floor) noexcept;

struct TowerDefeatInput
{
    std::int32_t Floor = 1;
    GameInstant At = 0;
    std::uint64_t LifeSeed = 0;
    /** Your level in this fight minus the floor's: gear, missing gear and lessons counted. */
    std::int32_t LevelsAhead = 0;
    /** At most one piece for each slot. */
    std::vector<TowerWornPiece> Worn;
};

struct TowerDefeatReceipt
{
    /** Empty, or why this could not be a defeat; then nothing changed. */
    std::string Error;
    std::int32_t Days = 0;
    GameInstant OpensAt = 0;
    std::int32_t LevelsAsked = 0;
    std::int32_t LevelsLost = 0;
    std::int64_t XpLost = 0;
    /** True when the table asked for levels and the third fall in a row spared them. */
    bool Spared = false;
    std::vector<TowerHangingPiece> Dropped;
    /** 500 when nothing worn could drop: half of the field kit goes instead. */
    std::int32_t FieldKitLostPermille = 0;

    [[nodiscard]] bool Ok() const { return Error.empty(); }
};

/**
 * One defeat: the ban, the levels and the gear together, or nothing at all. All
 * materials found on this visit are lost as well; the caller holds those. The
 * gear drawn is a pure function of the life's seed and how often this person has
 * fallen, so loading again gives the same pieces.
 */
PERFECTWORLDCORE_API TowerDefeatReceipt ApplyTowerDefeat(ClassState& state, TowerFallBook& book, const TowerDefeatInput& defeat);

struct TowerReturnedPiece
{
    TowerHangingPiece Piece;
    /** What the drop took from its finish: 1, or 0 when a team mate carried it down. A maker can restore it. */
    std::int32_t FinishLost = 1;
    /** The part of the making cost to pay, in percent. */
    std::int32_t FeePercent = 0;

    friend bool operator==(const TowerReturnedPiece&, const TowerReturnedPiece&) = default;
};

/** You beat the boss of `floor`: everything hanging there is yours again, the lesson is used up, the row of falls ends. */
PERFECTWORLDCORE_API std::vector<TowerReturnedPiece> TowerFloorBeaten(TowerFallBook& book, std::int32_t floor);
/** A side way was cleared, or an old floor again: the row of falls ends. */
PERFECTWORLDCORE_API void TowerSomethingWon(TowerFallBook& book) noexcept;
/** Your team cleared the floor on the visit of your last fall and carries that fall's pieces down unscratched. */
PERFECTWORLDCORE_API std::vector<TowerReturnedPiece> TowerTeamCarriesDown(TowerFallBook& book, std::int32_t floor);
/** What the net crew has brought to the counter by now. */
PERFECTWORLDCORE_API std::vector<TowerReturnedPiece> TowerCrewBrings(TowerFallBook& book, GameInstant now);
} // namespace PerfectWorld
