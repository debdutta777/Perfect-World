#pragma once

#include "ClassContent.h"

#include <array>
#include <cstddef>
#include <cstdint>
#include <span>
#include <string>
#include <string_view>
#include <vector>

#ifndef PERFECTWORLDCORE_API
#define PERFECTWORLDCORE_API
#endif

namespace PerfectWorld
{
/**
 * Level, class sheet and mastery (order SP-5; CLASSES_AND_STATUS.md 3.5, 4 and
 * 7.2; ENDLESS_TOWER.md 2.4, 3.5 to 3.8).
 *
 * Pure integer rules over plain data. NOTHING HERE IS SAVED OR WIRED IN: not a
 * member of WorldState, the reducer, the hash or the save. What a Tower defeat
 * costs is in TowerDefeat.h, what is offered at awakening in ClassOffer.h.
 *
 * The authority for every number is Tools/Classes/class_growth_check.py. The
 * test compares each function with a table that script writes, and replays the
 * script's own paper lives step by step.
 *
 * TWO LEVELS. `Level` is what counts today; `HighestLevel` is the most it ever
 * was. A defeat lowers Level only. While Level is below HighestLevel, a cleared
 * floor or side way made for at most ten levels below you, or four assessed work
 * blocks, gives one lost level back. Work pays no experience until then.
 *
 * SLEEPING POINTS. A sheet keeps every placed point and bought rank in the order
 * they were placed. How many are awake is worked out from Level, never stored:
 * the first 12 * (Level - 1) free points and the ranks the first Level - 1 skill
 * points pay for. The rest sleep, last placed first, and wake in the same places.
 * So a lost level cannot delete anything.
 *
 * WHERE THE SCRIPT AND THE DOCUMENTS DIFFER, the script is followed and the
 * place is named: see ClassFloorPay.
 *
 * WAITING FOR THE OWNER, one constant each:
 *   D6  ClassChangeKeepsLevel   a changed class keeps the person's level
 *   D11 ClassWorkLevelsBehind   how far behind the world's height work stops
 *   D12 the pay percentages of ClassFloorPay's floors from 21 on
 * D4b is in TowerDefeat.h.
 */

// ---- Experience ---------------------------------------------------------------------------------
constexpr std::int64_t ClassXpBase = 150;
constexpr std::int64_t ClassXpPerLevel = 46;
/** Storage bound, not a rule: a level has no upper limit in the design. */
constexpr std::int32_t ClassLevelStorageMax = 1'000'000'000;
/** The Wall: twelve levels above the floor below it. */
constexpr std::int32_t TowerWallFloor = 21;
constexpr std::int32_t TowerWallBossPays = 3;
constexpr std::int32_t TowerTierBossPays = 2;
constexpr std::int32_t TowerFloorsPerTier = 10;
constexpr std::int32_t ClassPayCapPermille = 1'500;
constexpr std::int32_t ClassPayFloorPermille = 100;
constexpr std::int32_t ClassPayPerLevelAbovePermille = 50;
constexpr std::int32_t ClassPayPerLevelBelowPermille = 100;
/** A mark of mastery on a floor pays this part of its boss, once. */
constexpr std::int32_t TowerMarkDivisor = 10;
/** More than this many people share what this many would get. */
constexpr std::int32_t TowerFullPayParty = 4;

/** Experience from `level` to the next one. */
[[nodiscard]] PERFECTWORLDCORE_API std::int64_t ClassXpNeeded(std::int64_t level) noexcept;
/** The level a floor is made for (`par` in the script). Floors below 1 count as 1. */
[[nodiscard]] PERFECTWORLDCORE_API std::int64_t TowerFloorLevel(std::int32_t floor) noexcept;
/** The yardstick of a floor's pay, D(n). */
[[nodiscard]] PERFECTWORLDCORE_API std::int64_t TowerFloorYardstick(std::int32_t floor) noexcept;
/** Side ways of a floor, each paid once. */
[[nodiscard]] PERFECTWORLDCORE_API std::int32_t TowerFloorWays(std::int32_t floor) noexcept;
[[nodiscard]] PERFECTWORLDCORE_API std::int64_t TowerBossXp(std::int32_t floor) noexcept;
[[nodiscard]] PERFECTWORLDCORE_API std::int64_t TowerWayXp(std::int32_t floor) noexcept;
/** Two-hour blocks a visit costs; a floor or way cleared before takes half, rounded up. */
[[nodiscard]] PERFECTWORLDCORE_API std::int32_t TowerVisitBlocks(std::int32_t floor, bool clearedBefore) noexcept;
/** +5% for each level the floor is above, at most +50%; full pay one level below, then -10% each, at least 10%. */
[[nodiscard]] PERFECTWORLDCORE_API std::int32_t ClassPayPermille(std::int64_t level, std::int64_t floorLevel) noexcept;

// ---- Work and the world's height ----------------------------------------------------------------
constexpr std::int32_t ClassWorkBlocksAWeek = 8;
constexpr std::int32_t ClassWorkBlocksForALevel = 4;
/** OWNER D11: work stops this many levels (ten floors) behind the floor five nations hold ... */
constexpr std::int32_t ClassWorkLevelsBehind = 20;
/** ... and always reaches this level. */
constexpr std::int32_t ClassWorkAlwaysReaches = 30;

/** One assessed two-hour block. */
[[nodiscard]] PERFECTWORLDCORE_API std::int64_t ClassWorkBlockXp(std::int64_t level) noexcept;
/** The level work alone can reach while five nations hold this floor. */
[[nodiscard]] PERFECTWORLDCORE_API std::int64_t ClassWorkCeiling(std::int32_t floorFiveNationsHold) noexcept;
/** The world's height if the player never climbs, `week` whole weeks after 21 June 2044 (chosen numbers, FOURTEEN_REALMS 4.2). */
[[nodiscard]] PERFECTWORLDCORE_API std::int32_t WorldHeightWithoutPlayer(std::int64_t week) noexcept;

// ---- Sheet --------------------------------------------------------------------------------------
constexpr std::int32_t ClassMasterySteps = 10;
constexpr std::int32_t ClassMasteryBlocksPerStep = 2;
constexpr std::int32_t ClassMasteryBlocksFull = ClassMasterySteps * ClassMasteryBlocksPerStep;
/** A cleared or repeated floor counts for mastery when it is made for no more than this many levels below you. */
constexpr std::int32_t ClassHeightLevels = 2;
constexpr std::int32_t ClassMaxSkillRank = 10;
constexpr std::int32_t ClassTrainedRankMax = 3;
/** A rank adds this to a skill's effect: 18% at rank 10. */
constexpr std::int32_t ClassRankEffectPermille = 20;
constexpr std::int32_t ClassWinBackFloorLevels = 10;
/** OWNER D6: a changed class starts at the person's full level. False would mean a class for life: turning is refused. */
constexpr bool ClassChangeKeepsLevel = true;
constexpr std::int32_t ClassTrialLevel = 5;
constexpr std::int32_t ClassTrialDaysAfterTower = 7;
constexpr std::int32_t ClassTurnWaitDays = 30;
constexpr std::int32_t ClassTurnMinutes = 120;
/** A class that is "New ground" gives this much more experience until ClassNewGroundLevel. */
constexpr std::int32_t ClassNewGroundPermille = 1'100;
constexpr std::int32_t ClassNewGroundLevel = 10;
constexpr std::size_t ClassMaxSheets = 40;

/** Free points placed one after another in one dimension. */
struct ClassPointRun
{
    PowerDimension Dimension = PowerDimension::Output;
    std::int32_t Count = 0;

    friend bool operator==(const ClassPointRun&, const ClassPointRun&) = default;
};

/** One rank gained, in the order gained. */
struct ClassRankStep
{
    std::string SkillId;
    /** The rank this step reaches, 2..10. */
    std::int32_t Rank = 0;
    /** From a close fit or the ten days of training: costs no skill point and never sleeps. */
    bool Trained = false;

    friend bool operator==(const ClassRankStep&, const ClassRankStep&) = default;
};

struct ClassSheet
{
    std::string ClassId;
    /** 0..ClassMasteryBlocksFull. The first class starts full. */
    std::int32_t MasteryBlocks = 0;
    /** In the order placed; neighbours in one dimension are one run. At most 12 * (HighestLevel - 1) in all. */
    std::vector<ClassPointRun> FreePoints;
    std::vector<ClassRankStep> Ranks;
    /** The branch chosen on roads 1 to 3, or empty. Roads 4 and 5 are worked out: the choice not taken on 2 and 3. */
    std::array<std::string, ClassChosenRoads> Roads;

    friend bool operator==(const ClassSheet&, const ClassSheet&) = default;
};

/** What a person has. A plain value; nothing saves it yet (CLASSES_AND_STATUS 7.2 lists the fields that come later). */
struct ClassState
{
    std::int32_t Level = 1;
    std::int32_t HighestLevel = 1;
    /** Inside the present level: 0 .. ClassXpNeeded(Level) - 1. */
    std::int64_t Xp = 0;
    /** 0..3 work blocks towards the next lost level. */
    std::int32_t WinBackBlocks = 0;
    std::int32_t WorkBlocksThisWeek = 0;
    std::int64_t WeekIndex = -1;
    std::int64_t WorkBlocksTotal = 0;
    /** Empty is "Class open": levels and basic strikes, no sheet. */
    std::string ActiveId;
    /** The one that never waits for mastery. */
    std::string FirstClassId;
    bool NewGround = false;
    /** The day the Tower first opened to this person, or -1. */
    std::int64_t TowerOpenedDay = -1;
    std::int64_t LastTurnDay = -1;
    /** Ascending by ClassId, one for each class ever taken. */
    std::vector<ClassSheet> Sheets;

    [[nodiscard]] PERFECTWORLDCORE_API const ClassSheet* ActiveSheet() const;

    friend bool operator==(const ClassState&, const ClassState&) = default;
};

/** Empty when the state keeps every bound above; otherwise the first one it breaks. */
[[nodiscard]] PERFECTWORLDCORE_API std::string ValidateClassState(const ClassState& state, const AwakenedClassSet& classes);

enum class ClassRefusal : std::uint8_t
{
    None = 0,
    BadInput,
    UnknownClass,
    NoClass,
    AlreadyChosen,
    SameClass,
    ChangeNotAllowed,
    TurnTooSoon,
    NoPoints,
    PointsAsleep,
    UnknownSkill,
    RankAtTop,
    MasteryTooLow,
    TrainingOver,
    RoadClosed,
    UnknownBranch,
    WeekFull,
};
/** "class.no_points" ... Empty for None. */
[[nodiscard]] PERFECTWORLDCORE_API std::string_view ClassRefusalCode(ClassRefusal refusal) noexcept;

/** What a credit did, for the receipt. */
struct ClassCredit
{
    ClassRefusal Refusal = ClassRefusal::None;
    std::int32_t LevelsWonBack = 0;
    std::int64_t Xp = 0;
    /** Levels gained by experience, winning back not counted. */
    std::int32_t LevelsGained = 0;
    /** Work only: the block was done but the world's height holds its experience. */
    bool HeldByWorld = false;

    [[nodiscard]] bool Ok() const { return Refusal == ClassRefusal::None; }
};

enum class TowerClearKind : std::uint8_t
{
    Boss,
    Way,
    /** A mark of mastery on a floor: a tenth of its boss. Not a clear, so it wins no level back. */
    Mark
};

struct TowerClearInput
{
    TowerClearKind Kind = TowerClearKind::Boss;
    std::int32_t Floor = 1;
    /** False for a floor or way this person has cleared before: no experience, but it still wins a level back. */
    bool FirstTime = true;
    std::int32_t PartySize = 1;
};

/**
 * The part of a floor's pay that `state` gets, in thousandths, after any level
 * was won back. A floor above the highest level pays its bonus from the highest
 * level, so falling never raises it.
 *
 * SCRIPT AND DOCUMENT DIFFER for a SIDE WAY whose level lies between Level and
 * HighestLevel: the script pays it from the present level (up to +50%), and the
 * documents say the bonus is reckoned from the highest level. Orders say the
 * numbers equal the script, so ClassWayBonusFromPresentLevel is true. False gives
 * the rule of the documents, the one the script already uses for a boss.
 */
constexpr bool ClassWayBonusFromPresentLevel = true;
[[nodiscard]] PERFECTWORLDCORE_API std::int32_t ClassFloorPay(const ClassState& state, TowerClearKind kind, std::int32_t floor) noexcept;

/** A floor or side way cleared by a person who took part to the end. Wins a lost level back first, then pays. */
PERFECTWORLDCORE_API ClassCredit CreditTowerClear(ClassState& state, const TowerClearInput& clear);

/**
 * One assessed two-hour block, in week `week` (whole weeks, never running
 * backwards), while five nations hold `floorFiveNationsHold`. Below the highest
 * level it counts towards winning a level back, whatever the world's height;
 * otherwise it pays experience up to ClassWorkCeiling. Refused past eight a week.
 */
PERFECTWORLDCORE_API ClassCredit CreditWorkBlock(ClassState& state, std::int64_t week, std::int32_t floorFiveNationsHold);

/**
 * Takes up to `levels` whole levels, never below `ground`, and always the
 * experience inside the present level. Returns the levels taken. The highest
 * level and every placed point stay. TowerDefeat.h says how many and where the
 * ground lies.
 */
PERFECTWORLDCORE_API std::int32_t LoseLevels(ClassState& state, std::int32_t levels, std::int64_t ground);

// ---- Choosing and changing ----------------------------------------------------------------------
/** What the fit of a class gives once (ClassOffer.h works it out). */
struct ClassHeadStart
{
    /** The rank signature skill 1 starts at, 1..3. */
    std::int32_t FirstSkillRank = 1;
    bool NewGround = false;
};

/** The first choice, on the day or any later one. A class is never refused for its fit. */
PERFECTWORLDCORE_API ClassRefusal ChooseFirstClass(ClassState& state, const AwakenedClassSet& classes, std::string_view classId,
                                                   const ClassHeadStart& headStart);

/** Until level 5, or until seven days after the Tower first opened, whichever comes later. A fall never opens it again. */
[[nodiscard]] PERFECTWORLDCORE_API bool ClassInTrial(const ClassState& state, std::int64_t day) noexcept;

/**
 * Turning to another class. In the trial it is free, and the new class becomes
 * the first class. Later it is allowed once in 30 days; the level stays, the old
 * sheet sleeps with all it holds, and a new sheet starts at mastery 0. The caller
 * checks the place and charges ClassTurnMinutes. `headStart` is used in the trial only.
 */
PERFECTWORLDCORE_API ClassRefusal TurnClass(ClassState& state, const AwakenedClassSet& classes, std::string_view classId, std::int64_t day,
                                            const ClassHeadStart& headStart = {});

/** The step 0..10 the active class has reached; always 10 for the first class, 0 with no class. */
[[nodiscard]] PERFECTWORLDCORE_API std::int32_t ClassMasteryStep(const ClassState& state) noexcept;
/** Two-hour blocks of climbing at one's height, or of assessed work of this class. Returns the blocks that counted. */
PERFECTWORLDCORE_API std::int32_t CreditMastery(ClassState& state, std::int32_t blocks);
[[nodiscard]] PERFECTWORLDCORE_API bool TowerFloorAtHeight(const ClassState& state, std::int32_t floor) noexcept;

// ---- Dimension points ---------------------------------------------------------------------------
struct ClassDimensionPoints
{
    std::int64_t Fixed = 0;
    std::int64_t Free = 0;
    /** Free points that sleep until lost levels are won back. */
    std::int64_t Asleep = 0;

    friend bool operator==(const ClassDimensionPoints&, const ClassDimensionPoints&) = default;
};

/** The active sheet's points in PowerDimension order. All zero with "Class open". */
[[nodiscard]] PERFECTWORLDCORE_API std::array<ClassDimensionPoints, PowerDimensionCount> ClassPoints(const ClassState& state,
                                                                                                    const AwakenedClassSet& classes);
/** Free points that can be placed now. */
[[nodiscard]] PERFECTWORLDCORE_API std::int64_t ClassPointsToPlace(const ClassState& state) noexcept;
PERFECTWORLDCORE_API ClassRefusal PlaceClassPoints(ClassState& state, PowerDimension dimension, std::int32_t count);
/**
 * Places the awake points again, at a landing or at home. The new runs must hold
 * exactly as many points as are awake, so that sleeping ones stay behind them.
 */
PERFECTWORLDCORE_API ClassRefusal RearrangeClassPoints(ClassState& state, std::span<const ClassPointRun> awake);

/** Practised rating plus class points, in hundredths of a point (the unit of AwakenedProfile). */
[[nodiscard]] PERFECTWORLDCORE_API std::array<std::int64_t, PowerDimensionCount> ClassRatingCentipoints(const AwakenedProfile& profile,
                                                                                                       const ClassState& state,
                                                                                                       const AwakenedClassSet& classes);
/** Each dimension's share of the whole, 700..1300; 1000 is even. Only the balance matters, never the size. */
[[nodiscard]] PERFECTWORLDCORE_API std::array<std::int32_t, PowerDimensionCount> ClassDimensionShares(
    const std::array<std::int64_t, PowerDimensionCount>& rating) noexcept;

// ---- Skill ranks --------------------------------------------------------------------------------
/** Skill points the step to `rank` costs: 1 for 2..5, 2 for 6..10, 0 for anything else. */
[[nodiscard]] PERFECTWORLDCORE_API std::int32_t ClassRankCost(std::int32_t rank) noexcept;
[[nodiscard]] PERFECTWORLDCORE_API std::int64_t ClassSkillPointsToSpend(const ClassState& state) noexcept;
/** The rank that works today: sleeping ranks and mastery counted. 1 for a skill never ranked, 0 with "Class open". */
[[nodiscard]] PERFECTWORLDCORE_API std::int32_t ClassSkillRank(const ClassState& state, std::string_view skillId) noexcept;
[[nodiscard]] PERFECTWORLDCORE_API std::int32_t ClassRankEffect(std::int32_t rank) noexcept;
/** The skills of the active class that can be ranked: the three signature skills, the passive, and open fourth skills. */
[[nodiscard]] PERFECTWORLDCORE_API std::vector<std::string> ClassUsableSkills(const ClassState& state, const AwakenedClassSet& classes,
                                                                             std::int32_t bestBossFloor);
PERFECTWORLDCORE_API ClassRefusal RankClassSkill(ClassState& state, const AwakenedClassSet& classes, std::string_view skillId,
                                                 std::int32_t bestBossFloor);
/** The ten days before the examination: a signature skill up to rank 3, without a skill point. The caller keeps the days. */
PERFECTWORLDCORE_API ClassRefusal TrainClassSkill(ClassState& state, const AwakenedClassSet& classes, std::string_view skillId);
/**
 * Buys the awake, paid ranks again. `awake` holds only paid steps in their new order.
 * While ranks sleep, the new steps must cost what the old awake ones did. A rank
 * that is awake now may always be listed again, even when its branch is not taken
 * or mastery is short today; only a new one needs an open skill and the mastery.
 */
PERFECTWORLDCORE_API ClassRefusal RearrangeClassRanks(ClassState& state, const AwakenedClassSet& classes, std::span<const ClassRankStep> awake,
                                                      std::int32_t bestBossFloor);

// ---- Roads --------------------------------------------------------------------------------------
/** Road 1..5: open by its boss floor or by the highest level, and for a later class also at mastery step 2, 4, 6, 8, 10. */
[[nodiscard]] PERFECTWORLDCORE_API bool ClassRoadOpen(const ClassState& state, std::int32_t road, std::int32_t bestBossFloor) noexcept;
/** Takes or changes the choice on road 1..3. */
PERFECTWORLDCORE_API ClassRefusal ChooseClassBranch(ClassState& state, const AwakenedClassSet& classes, std::int32_t road,
                                                    std::string_view branchId, std::int32_t bestBossFloor);
/** Every branch that works today, the ones roads 4 and 5 add included, in road order. */
[[nodiscard]] PERFECTWORLDCORE_API std::vector<std::string> ClassBranchesInUse(const ClassState& state, const AwakenedClassSet& classes,
                                                                              std::int32_t bestBossFloor);
} // namespace PerfectWorld
