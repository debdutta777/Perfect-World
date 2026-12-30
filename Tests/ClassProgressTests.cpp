// SP-5: levels, sheets and the Tower's defeat table against Tools/Classes/class_growth_check.py.
#include "ClassTestSupport.h"

#include <random>
#include <set>

using namespace PerfectWorld;

namespace
{
const AwakenedClassSet* Classes = nullptr;
constexpr std::string_view First = "class.bastukar";

ClassState At(std::int32_t level, std::int32_t highest = 0, std::string_view classId = First)
{
    ClassState state;
    Check(ChooseFirstClass(state, *Classes, classId, {}) == ClassRefusal::None, "the first class can be chosen");
    state.Level = level;
    state.HighestLevel = std::max(level, highest);
    state.TowerOpenedDay = 0;
    return state;
}

bool Sound(const ClassState& state)
{
    const std::string issue = ValidateClassState(state, *Classes);
    if (!issue.empty())
        std::cerr << issue << '\n';
    return issue.empty();
}

// ---- 1. Every number of the script --------------------------------------------------------------

void TestTables(const std::vector<VectorRow>& rows)
{
    std::map<std::string, int> seen;
    for (const VectorRow& row : rows)
    {
        const std::string& kind = row.Words[0];
        ++seen[kind];
        if (kind == "floor")
        {
            const std::int32_t n = static_cast<std::int32_t>(row.Int(1));
            const TowerDefeatPrice& price = TowerPriceOf(n);
            const std::array<std::int64_t, 10> got = {TowerFloorLevel(n), TowerFloorYardstick(n), TowerFloorWays(n), TowerBossXp(n), TowerWayXp(n),
                                                      TowerVisitBlocks(n, false), TowerVisitBlocks(n, true), price.Days, price.Levels, price.Pieces};
            for (std::size_t i = 0; i < got.size(); ++i)
                SameNumber(got[i], row.Int(i + 2), row, "a floor's numbers");
        }
        else if (kind == "ground")
            SameNumber(TowerGround(static_cast<std::int32_t>(row.Int(1))), row.Int(2), row, "the level nobody falls below");
        else if (kind == "level")
        {
            SameNumber(ClassXpNeeded(row.Int(1)), row.Int(2), row, "XP to the next level");
            SameNumber(ClassWorkBlockXp(row.Int(1)), row.Int(3), row, "XP of a work block");
        }
        else if (kind == "pay")
            SameNumber(ClassPayPermille(row.Int(1), row.Int(2)), row.Int(3), row, "the part of the pay");
        else if (kind == "week")
        {
            SameNumber(WorldHeightWithoutPlayer(row.Int(1)), row.Int(2), row, "the world's height");
            SameNumber(ClassWorkCeiling(static_cast<std::int32_t>(row.Int(2))), row.Int(3), row, "where work stops");
        }
        else if (kind == "row")
            SameNumber(TowerCostlyFallsInARow, row.Int(1), row, "costly falls in a row");
        else if (kind == "spread")
            SameNumber(ClassFitSpread(static_cast<std::int32_t>(row.Int(1)), static_cast<std::int32_t>(row.Int(2))), row.Int(3), row, "the spread");
    }
    Check(seen["floor"] == 400 && seen["ground"] == 401 && seen["level"] == 400 && seen["pay"] == 1600 && seen["week"] == 501 &&
              seen["row"] == 1 && seen["spread"] == 1000,
          "the script's tables were all there");
}

void TestClassNumbers(const std::vector<VectorRow>& rows)
{
    std::map<std::string, std::size_t> skillOf;
    int classes = 0;
    for (const VectorRow& row : rows)
    {
        if (row.Words[0] == "class")
        {
            ++classes;
            const AwakenedClassDef* def = Classes->Find("class." + row.Words[1]);
            Check(def != nullptr, "every class of the script is in the content");
            Check(ClassFamilyId(def->Family) == "class_family." + row.Words[2], "the family is the script's");
            Check(AwakeningTattvaId(def->Tattvas[0]) == row.Words[3] && AwakeningTattvaId(def->Tattvas[1]) == row.Words[4], "the Tattvas are the script's");
            for (std::size_t d = 0; d < 6; ++d)
                SameNumber(def->PointsPerLevel[d], row.Int(5 + d), row, "points a level");
            for (std::size_t s = 0; s < AwakeningSignalCount; ++s)
                SameNumber(def->SignalWeights[s], row.Int(11 + s), row, "signal weight");
            SameNumber(def->Basic.ChainTicks, row.Int(24), row, "ticks of the basic chain");
            SameNumber(def->Basic.ChainDamage, row.Int(25), row, "damage of the basic chain");
            Check(std::abs(ClassSoloBossMilliseconds(*def) - row.Int(26)) <= 60, "the time alone against a boss is the script's within 0.06 s");
        }
        if (row.Words[0] == "skill")
        {
            const ClassSkillDef& skill = Classes->Find("class." + row.Words[1])->Skills[skillOf[row.Words[1]]++];
            const std::array<std::int32_t, 10> got = {skill.Charge,        skill.Stamina, skill.CooldownTicks, skill.StartupTicks, skill.ActiveTicks,
                                                      skill.RecoveryTicks, skill.ReachMm, skill.Damage,        skill.Protection,   skill.Control};
            for (std::size_t i = 0; i < got.size(); ++i)
                SameNumber(got[i], row.Int(i + 2), row, "a skill's numbers");
        }
    }
    Check(classes == 24 && Classes->Classes.size() == ClassStartingCount && skillOf.size() == 24, "there are 24 classes in both");
}

/** The script's own paper lives, event by event: same level, XP, highest level and blocks owed after every one. */
void TestReplays(const std::vector<VectorRow>& rows)
{
    ClassState state;
    TowerFallBook book;
    int party = 0;
    int runs = 0;
    int events = 0;
    int falls = 0;
    int spared = 0;
    int between = 0;
    for (const VectorRow& row : rows)
    {
        const std::string& kind = row.Words[0];
        if (kind == "run")
        {
            state = At(1);
            book = {};
            party = static_cast<int>(row.Int(2));
            ++runs;
            continue;
        }
        if (kind != "way" && kind != "boss" && kind != "again" && kind != "fall" && kind != "work")
            continue;
        ++events;
        const std::int32_t at = static_cast<std::int32_t>(row.Int(1));
        if (kind == "work")
            Check(CreditWorkBlock(state, at, WorldHeightWithoutPlayer(at)).Ok(), "a work block of the script is accepted");
        else if (kind == "fall")
        {
            TowerDefeatInput fall;
            fall.Floor = at;
            fall.At = book.ClosedUntil;
            fall.LevelsAhead = static_cast<std::int32_t>(row.Int(2));
            const TowerDefeatReceipt receipt = ApplyTowerDefeat(state, book, fall);
            Check(receipt.Ok(), "a fall of the script is accepted");
            SameNumber(TowerLessonLevels(book, at), row.Int(3), row, "levels learnt on the floor");
            ++falls;
            spared += receipt.Spared ? 1 : 0;
        }
        else
        {
            TowerClearInput clear;
            clear.Kind = kind == "way" ? TowerClearKind::Way : TowerClearKind::Boss;
            clear.Floor = at;
            clear.FirstTime = kind != "again";
            clear.PartySize = party;
            const std::int64_t made = TowerFloorLevel(at);
            between += kind == "way" && made > state.Level && made < state.HighestLevel ? 1 : 0;
            Check(CreditTowerClear(state, clear).Ok(), "a clear of the script is accepted");
            TowerSomethingWon(book);
            if (kind == "boss")
                (void)TowerFloorBeaten(book, at);
        }
        SameNumber(state.Level, row.Int(4), row, "level");
        SameNumber(state.Xp, row.Int(5), row, "XP");
        SameNumber(state.HighestLevel, row.Int(6), row, "highest level");
        SameNumber(state.WinBackBlocks, row.Int(7), row, "work blocks towards a lost level");
        Check(ValidateClassState(state, *Classes).empty(), "the state keeps its bounds");
    }
    Check(runs == 7 && events > 5000 && falls > 200 && spared > 0, "the script's lives were all there, with falls and spared levels among them");
    std::cout << "replayed " << runs << " paper lives of the script: " << events << " events, " << falls << " falls, " << spared
              << " spared, " << between << " side ways between the present and the highest level\n";
}

// ---- 2. Losing and winning back -----------------------------------------------------------------

void TestWinningBack()
{
    ClassState state = At(20, 24);
    state.Xp = 7;
    ClassCredit credit = CreditTowerClear(state, {TowerClearKind::Boss, 15, false, 1});
    Check(credit.LevelsWonBack == 1 && credit.Xp == 0 && state.Level == 21 && state.Xp == 7, "an old floor gives one level back whole and pays nothing");
    credit = CreditTowerClear(state, {TowerClearKind::Boss, 10, false, 1});
    Check(credit.LevelsWonBack == 0 && state.Level == 21, "a floor eleven levels below gives nothing back");
    credit = CreditTowerClear(state, {TowerClearKind::Mark, 21, true, 1});
    Check(credit.LevelsWonBack == 0 && credit.Xp > 0, "a mark of mastery is not a clear");

    state = At(20, 22);
    for (int block = 1; block <= 8; ++block)
    {
        credit = CreditWorkBlock(state, 0, 20);
        Check(credit.Ok() && credit.Xp == 0 && credit.LevelsWonBack == (block % 4 == 0 ? 1 : 0), "four blocks give one lost level, and no XP until then");
    }
    Check(state.Level == 22 && state.WinBackBlocks == 0, "eight blocks won two levels back");
    Check(CreditWorkBlock(state, 0, 20).Refusal == ClassRefusal::WeekFull, "a ninth block in one week is refused");
    Check(CreditWorkBlock(state, 1, 20).Xp == ClassWorkBlockXp(22), "at the highest level work pays again");

    // A fall costs the experience inside the level as well, and the ground holds.
    state = At(25, 25);
    state.Xp = 1000;
    Check(LoseLevels(state, 3, 25) == 0 && state.Level == 25 && state.Xp == 0, "on the ground only the XP inside the level goes");
    state = At(3, 3);
    Check(LoseLevels(state, 8, 1) == 2 && state.Level == 1, "nobody falls below level 1");
    state = At(4, 9);
    Check(LoseLevels(state, 2, 25) == 0 && state.Level == 4, "the ground never lifts anybody");
}

void TestWorldHeight()
{
    // The world at floor 20 for good: work climbs to 30 and stops there, for any number of blocks.
    ClassState state = At(1);
    std::int64_t week = 0;
    for (int block = 0; block < 20'000; ++block)
    {
        const ClassCredit credit = CreditWorkBlock(state, week + block / 8, 20);
        Check(credit.Ok() && state.Level <= 30, "work never passes the world's height");
        Check(state.Level < 30 || block == 0 || credit.HeldByWorld || credit.LevelsGained > 0, "at the height the block says it was held");
    }
    Check(state.Level == 30 && state.Xp < ClassWorkBlockXp(29), "work reaches level 30 and stops there with less than one block over");
    week = 3000;
    // The world climbs to floor 50 and work follows to 80, twenty levels behind.
    for (int block = 0; block < 20'000; ++block)
        (void)CreditWorkBlock(state, week + block / 8, 50);
    Check(state.Level == 80, "work follows the world, ten floors behind");
    // Never beyond, whatever the height, and one level of overshoot is impossible: one block is less than one level.
    for (std::int32_t level = 1; level < 2'000; ++level)
        Check(ClassWorkBlockXp(level) * 11 / 10 + 1 < ClassXpNeeded(level + 1), "one block never pays two levels");
    // A Tower climber above the height keeps the level; work only pays nothing.
    state = At(50);
    Check(CreditWorkBlock(state, 0, 20).HeldByWorld && state.Level == 50 && state.Xp == 0, "a climber above the height loses nothing");
    // Winning back is not held by it.
    state = At(48, 50);
    for (int i = 0; i < 8; ++i)
        (void)CreditWorkBlock(state, i / 8, 20);
    Check(state.Level == 50, "work wins lost levels back even above the world's height");
}

/** 100,000 random losses and gains: never past the highest level, never below the ground, never a placed point lost. */
void TestRandomLossesAndGains()
{
    std::mt19937 draw(20441225);
    const auto below = [&](std::uint32_t n) { return static_cast<std::int32_t>(draw() % n); };
    std::int64_t losses = 0;
    std::int64_t gains = 0;
    std::int64_t slept = 0;
    for (int life = 0; life < 100; ++life)
    {
        ClassState state = At(1, 1, Classes->Classes[static_cast<std::size_t>(life) % 24].Id);
        TowerFallBook book;
        std::int32_t best = 0;
        std::array<std::int64_t, PowerDimensionCount> placed{};
        std::map<std::string, std::int32_t> ranks;
        std::int64_t week = 0;
        for (int step = 0; step < 1000; ++step)
        {
            const ClassState before = state;
            const std::int32_t what = below(100);
            if (what < 45)
            {
                TowerDefeatInput fall;
                fall.Floor = 1 + below(static_cast<std::uint32_t>(best + 12));
                fall.At = book.ClosedUntil + below(3000);
                fall.LevelsAhead = below(30) - 20;
                fall.Worn = {{TowerGearSlot::MainTool, "tool", false}, {TowerGearSlot::Coat, "coat", false}};
                const TowerDefeatReceipt receipt = ApplyTowerDefeat(state, book, fall);
                Check(receipt.Ok(), "a random fall is accepted");
                Check(state.Level >= std::min<std::int64_t>(before.Level, TowerGround(best)), "no fall goes through the ground");
                Check(state.HighestLevel == before.HighestLevel && state.Sheets == before.Sheets, "a fall writes neither the highest level nor the sheet");
                ++losses;
            }
            else if (what < 80)
            {
                TowerClearInput clear;
                clear.FirstTime = below(3) != 0;
                clear.Kind = below(2) == 0 ? TowerClearKind::Way : TowerClearKind::Boss;
                clear.Floor = clear.FirstTime ? best + 1 : 1 + below(static_cast<std::uint32_t>(std::max(best, 1)));
                clear.PartySize = 1 + below(12);
                const ClassCredit credit = CreditTowerClear(state, clear);
                Check(credit.Ok() && credit.LevelsWonBack <= 1, "a random clear gives at most one level back");
                if (clear.FirstTime && clear.Kind == TowerClearKind::Boss)
                {
                    best = clear.Floor;
                    (void)TowerFloorBeaten(book, best);
                }
                else
                    TowerSomethingWon(book);
                ++gains;
            }
            else
            {
                week += below(2);
                const ClassCredit credit = CreditWorkBlock(state, week, 20 + below(100));
                Check(credit.Ok() || credit.Refusal == ClassRefusal::WeekFull, "a random block counts or the week is full");
                ++gains;
            }
            Check(state.Level <= state.HighestLevel && state.Level >= 1, "the level never passes the highest level");
            Check(before.HighestLevel <= state.HighestLevel, "the highest level never falls");
            Check(state.HighestLevel == before.HighestLevel || state.Level == state.HighestLevel, "only a new level raises the highest");

            const std::int64_t free = ClassPointsToPlace(state);
            if (free > 0)
            {
                const std::size_t d = static_cast<std::size_t>(below(PowerDimensionCount));
                const std::int32_t count = 1 + below(static_cast<std::uint32_t>(free));
                Check(PlaceClassPoints(state, static_cast<PowerDimension>(d), count) == ClassRefusal::None, "points that are there can be placed");
                placed[d] += count;
            }
            const std::string& skill = Classes->Find(state.ActiveId)->Skills[static_cast<std::size_t>(below(3))].Id;
            if (RankClassSkill(state, *Classes, skill, best) == ClassRefusal::None)
                ++ranks[skill];
            const auto points = ClassPoints(state, *Classes);
            std::int64_t awake = 0;
            for (std::size_t d = 0; d < points.size(); ++d)
            {
                Check(points[d].Free + points[d].Asleep == placed[d], "no placed point is ever lost");
                awake += points[d].Free;
                slept += points[d].Asleep > 0 ? 1 : 0;
            }
            Check(awake <= std::int64_t{12} * (state.Level - 1), "never more points awake than the level gives");
            if (state.Level == state.HighestLevel)
            {
                for (const auto& [id, bought] : ranks)
                    Check(ClassSkillRank(state, id) == bought + 1, "at the highest level every rank bought is back");
            }
            Check(Sound(state), "the state keeps every bound");
        }
    }
    Check(losses + gains == 100'000 && slept > 1'000, "100,000 random steps, many with sleeping points");
    std::cout << "random steps: " << losses << " losses, " << gains << " gains, " << slept << " readings with points asleep\n";
}

// ---- 3. The sheet -------------------------------------------------------------------------------

void TestSleepingPoints()
{
    ClassState state = At(11);
    Check(ClassPointsToPlace(state) == 120, "twelve free points a level above the first");
    Check(PlaceClassPoints(state, PowerDimension::Output, 90) == ClassRefusal::None, "ninety in Force");
    Check(PlaceClassPoints(state, PowerDimension::Range, 30) == ClassRefusal::None, "then thirty in Reach");
    Check(PlaceClassPoints(state, PowerDimension::Range, 1) == ClassRefusal::NoPoints, "and not one more");
    const ClassSheet full = *state.ActiveSheet();
    state.Level = 9; // two levels lost: 24 points sleep, last placed first
    auto points = ClassPoints(state, *Classes);
    Check(points[0] == ClassDimensionPoints{48, 90, 0} && points[2] == ClassDimensionPoints{32, 6, 24}, "the last 24 placed sleep");
    Check(ClassPointsToPlace(state) == 0 && PlaceClassPoints(state, PowerDimension::Output, 1) == ClassRefusal::NoPoints, "no new points while some sleep");
    const std::array<ClassPointRun, 2> moved = {{{PowerDimension::Precision, 60}, {PowerDimension::Output, 36}}};
    Check(RearrangeClassPoints(state, moved) == ClassRefusal::None, "the awake points can be placed again");
    const std::array<ClassPointRun, 1> tooMany = {{{PowerDimension::Precision, 120}}};
    Check(RearrangeClassPoints(state, tooMany) == ClassRefusal::PointsAsleep, "sleeping points cannot");
    state.Level = 11;
    points = ClassPoints(state, *Classes);
    Check(points[0].Free == 36 && points[1].Free == 60 && points[2].Free == 24 && points[2].Asleep == 0, "they wake in the place they had");
    const std::array<ClassPointRun, 2> back = {{{PowerDimension::Output, 90}, {PowerDimension::Range, 30}}};
    Check(RearrangeClassPoints(state, back) == ClassRefusal::None && *state.ActiveSheet() == full, "with nothing asleep every point can move");

    // Example 4.2 of the document: only the balance counts.
    AwakenedProfile profile;
    profile.Rating.fill(100 * CentipointsPerPoint);
    const auto even = ClassDimensionShares(ClassRatingCentipoints(profile, ClassState{}, *Classes));
    Check(std::all_of(even.begin(), even.end(), [](std::int32_t share) { return share == 1000; }), "even points give even shares");
    const auto lean = ClassDimensionShares({900, 100, 100, 100, 100, 100});
    Check(lean[0] == 1300 && lean[1] == 700, "a share stays between 0.70 and 1.30");
    const auto rated = ClassRatingCentipoints(profile, state, *Classes);
    Check(rated[0] == (100 + 60 + 90) * CentipointsPerPoint, "practice, class points and free points add up");
}

void TestRanks()
{
    std::int32_t whole = 0;
    for (std::int32_t rank = 2; rank <= 10; ++rank)
        whole += ClassRankCost(rank);
    Check(whole == 14 && ClassRankCost(1) == 0 && ClassRankCost(11) == 0 && ClassRankEffect(10) == 1180 && ClassRankEffect(1) == 1000,
          "a full skill costs 14 points and gives 18%");
    ClassState state = At(8);
    const AwakenedClassDef& def = *Classes->Find(First);
    const std::string& one = def.Skills[0].Id;
    const std::string& two = def.Skills[1].Id;
    Check(ClassSkillPointsToSpend(state) == 7, "one skill point a level");
    for (int i = 0; i < 4; ++i)
        Check(RankClassSkill(state, *Classes, one, 0) == ClassRefusal::None, "four ranks for four points");
    Check(RankClassSkill(state, *Classes, two, 0) == ClassRefusal::None && RankClassSkill(state, *Classes, one, 0) == ClassRefusal::None,
          "one for the second skill, then rank 6 for two");
    Check(ClassSkillPointsToSpend(state) == 0 && RankClassSkill(state, *Classes, two, 0) == ClassRefusal::NoPoints, "all seven are spent");
    state.Level = 7; // the last step cost two and needs both
    Check(ClassSkillRank(state, one) == 5 && ClassSkillRank(state, two) == 2, "a rank not fully covered sleeps");
    state.Level = 4;
    Check(ClassSkillRank(state, one) == 4 && ClassSkillRank(state, two) == 1, "last bought sleeps first");
    const std::array<ClassRankStep, 3> other = {{{two, 2, false}, {two, 3, false}, {two, 4, false}}};
    Check(RearrangeClassRanks(state, *Classes, other, 0) == ClassRefusal::PointsAsleep, "a sleeping rank must keep its ladder under it");
    state.Level = 8;
    Check(ClassSkillRank(state, one) == 6, "they wake");
    Check(RearrangeClassRanks(state, *Classes, other, 0) == ClassRefusal::None && ClassSkillRank(state, one) == 1 && ClassSkillRank(state, two) == 4,
          "with nothing asleep the ranks can be bought anew");
    Check(RankClassSkill(state, *Classes, "class_skill.ispatkar.forge_blow", 0) == ClassRefusal::UnknownSkill, "not a skill of another class");

    // The ten days: up to rank 3, free, and never asleep.
    state = At(1);
    for (const ClassSkillDef& skill : def.Skills)
    {
        Check(TrainClassSkill(state, *Classes, skill.Id) == ClassRefusal::None && TrainClassSkill(state, *Classes, skill.Id) == ClassRefusal::None,
              "two trained ranks");
        Check(TrainClassSkill(state, *Classes, skill.Id) == ClassRefusal::TrainingOver && ClassSkillRank(state, skill.Id) == 3, "and no fourth");
    }
    Check(TrainClassSkill(state, *Classes, def.Passive.Id) == ClassRefusal::UnknownSkill, "the training is for signature skills");
    Check(ClassSkillPointsToSpend(state) == 0 && Sound(state), "trained ranks cost nothing at level 1");
}

void TestChangingClass()
{
    ClassState state;
    Check(ValidateClassState(state, *Classes).empty() && ClassMasteryStep(state) == 0, "\"Class open\" is a whole state");
    Check(CreditTowerClear(state, {TowerClearKind::Boss, 1, true, 1}).Ok() && ClassPointsToPlace(state) == 0, "it levels without a sheet");
    Check(TurnClass(state, *Classes, First, 0) == ClassRefusal::NoClass, "nothing to turn from");
    Check(ChooseFirstClass(state, *Classes, "class.nobody", {}) == ClassRefusal::UnknownClass, "an unknown class is refused");
    Check(ChooseFirstClass(state, *Classes, First, ClassHeadStartFor(ClassFitBand::CloseToYourLife)) == ClassRefusal::None, "a close class");
    Check(ClassSkillRank(state, Classes->Find(First)->Skills[0].Id) == 3 && ClassMasteryStep(state) == 10, "starts at rank 3 and never waits");
    Check(ChooseFirstClass(state, *Classes, First, {}) == ClassRefusal::AlreadyChosen, "once");

    // The trial: free and as often as wished, until the later of level 5 and seven days of Tower.
    Check(ClassInTrial(state, 500), "the Tower has not opened");
    Check(TurnClass(state, *Classes, "class.taritkar", 1) == ClassRefusal::None && TurnClass(state, *Classes, "class.ganitbid", 1) == ClassRefusal::None,
          "two turns on one day");
    Check(state.FirstClassId == "class.ganitbid" && ClassMasteryStep(state) == 10 && state.LastTurnDay == -1 && Sound(state), "the last is the first class");
    state.TowerOpenedDay = 100;
    state.Level = state.HighestLevel = 5;
    Check(ClassInTrial(state, 106) && !ClassInTrial(state, 107), "seven days after the Tower opened");
    state.HighestLevel = 4;
    state.Level = 4;
    Check(ClassInTrial(state, 900), "or level 5, whichever is later");
    state.HighestLevel = 30;
    state.Level = 3;
    Check(!ClassInTrial(state, 900), "a fall never opens the trial again");

    // Afterwards: the level stays, the old sheet sleeps, the new one starts at mastery 0.
    state = At(30, 32);
    Check(PlaceClassPoints(state, PowerDimension::Output, 100) == ClassRefusal::None, "points on the first sheet");
    const ClassSheet old = *state.ActiveSheet();
    Check(TurnClass(state, *Classes, First, 200) == ClassRefusal::SameClass, "not to itself");
    Check(TurnClass(state, *Classes, "class.taritkar", 200) == ClassRefusal::None && state.Level == 30 && state.HighestLevel == 32, "the person keeps the level");
    Check(ClassMasteryStep(state) == 0 && ClassPointsToPlace(state) == 12 * 29, "all points are free again on the new sheet");
    const std::string& bolt = Classes->Find("class.taritkar")->Skills[0].Id;
    Check(RankClassSkill(state, *Classes, bolt, 0) == ClassRefusal::MasteryTooLow, "ranks wait for mastery");
    Check(!ClassRoadOpen(state, 1, 60), "and so do the roads");
    Check(TurnClass(state, *Classes, First, 229) == ClassRefusal::TurnTooSoon, "not within thirty days");
    Check(CreditMastery(state, 7) == 7 && ClassMasteryStep(state) == 3 && ClassRoadOpen(state, 1, 10) && !ClassRoadOpen(state, 2, 60), "seven blocks, three steps");
    Check(RankClassSkill(state, *Classes, bolt, 0) == ClassRefusal::None && RankClassSkill(state, *Classes, bolt, 0) == ClassRefusal::None &&
              RankClassSkill(state, *Classes, bolt, 0) == ClassRefusal::MasteryTooLow,
          "rank 3 at step 3");
    Check(CreditMastery(state, 50) == 13 && ClassMasteryStep(state) == 10 && ClassRoadOpen(state, 5, 60), "twenty blocks are full mastery");
    Check(TurnClass(state, *Classes, First, 230) == ClassRefusal::None && *state.ActiveSheet() == old, "the old class wakes with all it held");
    Check(TurnClass(state, *Classes, "class.taritkar", 260) == ClassRefusal::None && ClassMasteryStep(state) == 10, "and so does the other");
    Check(Sound(state), "two sheets are a whole state");

    Check(TowerFloorAtHeight(At(30), 19) && !TowerFloorAtHeight(At(31), 19), "mastery counts on a floor made for at most two levels below");
}

void TestRoads()
{
    const AwakenedClassDef& def = *Classes->Find(First);
    ClassState state = At(9);
    Check(!ClassRoadOpen(state, 1, 9) && ClassRoadOpen(state, 1, 10) && !ClassRoadOpen(state, 2, 10), "floor 10 opens the first road");
    state.HighestLevel = 10;
    Check(ClassRoadOpen(state, 1, 0), "or level 10, even after a fall below it");
    Check(ChooseClassBranch(state, *Classes, 2, def.Roads[1][0].Id, 0) == ClassRefusal::RoadClosed, "a closed road is closed");
    Check(ChooseClassBranch(state, *Classes, 1, def.Roads[1][0].Id, 0) == ClassRefusal::UnknownBranch, "a branch belongs to its road");
    Check(ChooseClassBranch(state, *Classes, 1, def.Roads[0][1].Id, 0) == ClassRefusal::None, "the second choice");
    Check(ChooseClassBranch(state, *Classes, 1, def.Roads[0][0].Id, 0) == ClassRefusal::None, "can be changed");
    Check(ClassUsableSkills(state, *Classes, 0).size() == 4, "three skills and the passive");
    Check(ChooseClassBranch(state, *Classes, 2, def.Roads[1][1].Id, 20) == ClassRefusal::None &&
              ChooseClassBranch(state, *Classes, 3, def.Roads[2][0].Id, 30) == ClassRefusal::None,
          "the other two roads");
    Check(ClassUsableSkills(state, *Classes, 30).back() == def.Roads[1][1].AddsSkillId, "the second road adds a fourth skill");
    Check(RankClassSkill(state, *Classes, def.Roads[1][1].AddsSkillId, 30) == ClassRefusal::None, "which can be ranked");
    Check(ClassBranchesInUse(state, *Classes, 30).size() == 3, "three branches");
    const std::vector<std::string> all = ClassBranchesInUse(state, *Classes, 60);
    Check(all.size() == 5 && all[3] == def.Roads[1][0].Id && all[4] == def.Roads[2][1].Id, "floors 40 and 60 open what was not taken");
    for (std::int32_t road = 1; road <= 5; ++road)
    {
        ClassState high = At(ClassRoadGates[static_cast<std::size_t>(road) - 1].Level);
        Check(ClassRoadOpen(high, road, 0), "each road by its level alone");
        --high.Level;
        --high.HighestLevel;
        Check(!ClassRoadOpen(high, road, 0), "and not a level earlier");
    }
}

/** A sleeping rank of a fourth skill whose branch was then given up must not lock the ranks (free to rearrange at any landing). */
void TestRearrangeAfterBranchChange()
{
    const AwakenedClassDef& def = *Classes->Find(First);
    const std::string fourth = def.Roads[1][0].AddsSkillId;
    const std::string one = def.Skills[0].Id;
    const std::string two = def.Skills[1].Id;
    ClassState state = At(20);
    Check(ChooseClassBranch(state, *Classes, 2, def.Roads[1][0].Id, 20) == ClassRefusal::None, "the first branch of the second road");
    const std::array<ClassRankStep, 5> bought = {{{one, 2, false}, {fourth, 2, false}, {fourth, 3, false}, {two, 2, false}, {fourth, 4, false}}};
    for (const ClassRankStep& step : bought)
        Check(RankClassSkill(state, *Classes, step.SkillId, 20) == ClassRefusal::None, "a rank is bought");
    state.Level = 5; // four awake, the last one asleep
    Check(ChooseClassBranch(state, *Classes, 2, def.Roads[1][1].Id, 20) == ClassRefusal::None, "the other branch is taken");
    const ClassSheet before = *state.ActiveSheet();
    Check(RearrangeClassRanks(state, *Classes, std::span(bought).first(4), 20) == ClassRefusal::None && *state.ActiveSheet() == before,
          "buying again exactly what is held changes nothing");
    const std::array<ClassRankStep, 4> moved = {{{fourth, 2, false}, {fourth, 3, false}, {two, 2, false}, {two, 3, false}}};
    Check(RearrangeClassRanks(state, *Classes, moved, 20) == ClassRefusal::None && ClassSkillRank(state, two) == 3 && ClassSkillRank(state, one) == 1,
          "the other ranks are free to move");
    Check(ClassSkillRank(state, fourth) == 3 && Sound(state), "and the ladder under the sleeping rank stands");
    const std::array<ClassRankStep, 4> grown = {{{fourth, 2, false}, {fourth, 3, false}, {fourth, 4, false}, {two, 2, false}}};
    Check(RearrangeClassRanks(state, *Classes, grown, 20) == ClassRefusal::UnknownSkill, "no new rank for a skill of a branch not taken");
    state.Level = 20;
    Check(ClassSkillRank(state, fourth) == 4, "the sleeping rank wakes");
    const std::array<ClassRankStep, 1> only = {{{one, 2, false}}};
    Check(RearrangeClassRanks(state, *Classes, only, 20) == ClassRefusal::None && ClassSkillPointsToSpend(state) == 18, "with nothing asleep all of it can be given up");
}

void TestPay()
{
    // Falling never pays more at a boss, and a boss above your highest level pays from the highest.
    for (std::int32_t highest = 1; highest <= 80; ++highest)
    {
        for (std::int32_t level = 1; level <= highest; ++level)
        {
            for (std::int32_t floor = 1; floor <= 40; ++floor)
            {
                const ClassState fallen = At(level, highest);
                const std::int32_t pay = ClassFloorPay(fallen, TowerClearKind::Boss, floor);
                if (TowerFloorLevel(floor) >= highest)
                    Check(pay == ClassPayPermille(highest, TowerFloorLevel(floor)), "the bonus is reckoned from the highest level");
                else
                    Check(pay <= 1000, "below the highest level no boss pays a bonus");
            }
        }
    }
    // The named difference between script and document, so that nobody meets it by surprise.
    const ClassState fallen = At(20, 40);
    Check(ClassWayBonusFromPresentLevel && ClassFloorPay(fallen, TowerClearKind::Way, 20) == 1500, "the script pays such a side way from the present level");

    ClassState four = At(10);
    ClassState twelve = four;
    const std::int64_t alone = CreditTowerClear(four, {TowerClearKind::Boss, 11, true, 4}).Xp;
    Check(CreditTowerClear(twelve, {TowerClearKind::Boss, 11, true, 12}).Xp == alone * 333 / 1000, "twelve share what four would get");
    ClassState marked = At(10);
    Check(CreditTowerClear(marked, {TowerClearKind::Mark, 10, true, 1}).Xp == TowerBossXp(10) / 10, "a mark pays a tenth of its boss");
    ClassState fresh = At(5);
    fresh.NewGround = true;
    Check(CreditTowerClear(fresh, {TowerClearKind::Boss, 5, true, 1}).Xp == TowerBossXp(5) * 11 / 10, "new ground learns a tenth faster");
    fresh = At(10);
    fresh.NewGround = true;
    Check(CreditTowerClear(fresh, {TowerClearKind::Boss, 10, true, 1}).Xp == TowerBossXp(10), "until level 10");
    Check(!CreditTowerClear(fresh, {TowerClearKind::Boss, 0, true, 1}).Ok() && !CreditTowerClear(fresh, {TowerClearKind::Boss, 1, true, 0}).Ok() &&
              !CreditWorkBlock(fresh, -1, 20).Ok(),
          "nonsense is refused");
}

void TestStateBounds()
{
    const ClassState good = At(10, 12);
    Check(Sound(good), "a plain state is whole");
    std::vector<ClassState> bad(14, good);
    bad[0].Level = 13;
    bad[1].Level = 0;
    bad[2].Xp = ClassXpNeeded(10);
    bad[3].WinBackBlocks = 4;
    bad[4].WorkBlocksThisWeek = 9;
    bad[5].ActiveId = "class.taritkar";
    bad[6].FirstClassId.clear();
    bad[7].Sheets[0].MasteryBlocks = 21;
    bad[8].Sheets[0].FreePoints = {{PowerDimension::Output, 12 * 11 + 1}};
    bad[9].Sheets[0].Ranks = {{Classes->Find(First)->Skills[0].Id, 3, false}};
    bad[10].Sheets[0].Ranks = {{"class_skill.taritkar.arc_bolt", 2, false}};
    bad[11].Sheets[0].Roads[0] = Classes->Find(First)->Roads[1][0].Id;
    bad[12].Sheets.push_back(bad[12].Sheets[0]);
    bad[13].Sheets[0].ClassId = "class.nobody";
    for (const ClassState& state : bad)
        Check(!ValidateClassState(state, *Classes).empty(), "each broken bound is found");
}

// ---- 4. The Tower's defeat ----------------------------------------------------------------------

std::vector<TowerWornPiece> Worn()
{
    return {{TowerGearSlot::MainTool, "hammer", false}, {TowerGearSlot::SecondTool, "rope", false},  {TowerGearSlot::Coat, "coat", false},
            {TowerGearSlot::Boots, "boots", false},     {TowerGearSlot::FittingOne, "lamp", false}, {TowerGearSlot::FittingTwo, "clip", false}};
}

TowerDefeatInput Fall(std::int32_t floor, GameInstant at, std::uint64_t seed = 99)
{
    TowerDefeatInput fall;
    fall.Floor = floor;
    fall.At = at;
    fall.LifeSeed = seed;
    fall.Worn = Worn();
    return fall;
}

void TestDefeat()
{
    const GameInstant evening = GameClock::FromCalendar(2044, 9, 10, 20, 30);
    Check(TowerOpensAgain(evening, 3) == GameClock::FromCalendar(2044, 9, 13, 6, 0), "three days later at 06:00");
    Check(TowerOpensAgain(GameClock::FromCalendar(2044, 9, 11, 2, 0), 3) == GameClock::FromCalendar(2044, 9, 13, 6, 0), "02:00 belongs to the day before");
    Check(TowerOpensAgain(GameClock::FromCalendar(2044, 9, 11, 6, 0), 1) == GameClock::FromCalendar(2044, 9, 12, 6, 0), "06:00 begins the new day");

    // Floors 1 to 5: a day and one piece, no whole level (D4b). It does not count towards three in a row.
    ClassState state = At(5);
    state.Xp = 100;
    TowerFallBook book;
    TowerDefeatReceipt receipt = ApplyTowerDefeat(state, book, Fall(5, evening));
    Check(receipt.Ok() && receipt.Days == 1 && receipt.LevelsLost == 0 && receipt.XpLost == 100 && receipt.Dropped.size() == 1 && state.Level == 5 && book.CostlyInARow == 0,
          "a beginner's fall");
    const ClassState before = state;
    const TowerFallBook shut = book;
    Check(!ApplyTowerDefeat(state, book, Fall(5, evening + 60)).Ok() && state == before && book == shut, "nobody falls in a Tower that is shut");

    // Three in a row, then something won.
    state = At(40);
    book = {};
    book.BestBossFloor = 21;
    for (int i = 1; i <= 4; ++i)
    {
        receipt = ApplyTowerDefeat(state, book, Fall(22, book.ClosedUntil));
        Check(receipt.Days == 10 && receipt.LevelsLost == (i <= 2 ? 3 : 0) && receipt.Spared == (i > 2) && receipt.Dropped.size() == 2, "the third costs days and gear only");
    }
    Check(state.Level == 34 && state.HighestLevel == 40, "six levels in all");
    TowerSomethingWon(book);
    Check(ApplyTowerDefeat(state, book, Fall(22, book.ClosedUntil)).LevelsLost == 3 && book.Falls == 5, "after a win the row starts again");
    Check(TowerLessonLevels(book, 22) == 5, "five lessons at most");
    state.Level = 27;
    Check(ApplyTowerDefeat(state, book, Fall(22, book.ClosedUntil)).LevelsLost == 2 && state.Level == 25, "floor 20 holds you at level 25");

    // Lessons: half of one when far too weak, none on a beaten floor.
    book = {};
    TowerDefeatInput weak = Fall(9, 0);
    weak.LevelsAhead = -9;
    (void)ApplyTowerDefeat(state, book, weak);
    Check(TowerLessonLevels(book, 9) == 0, "one blind fall teaches half a level");
    weak.At = book.ClosedUntil;
    (void)ApplyTowerDefeat(state, book, weak);
    Check(TowerLessonLevels(book, 9) == 1, "two teach one");
    (void)TowerFloorBeaten(book, 9);
    Check(book.Lessons.empty(), "a beaten floor needs none");

    ClassState alone = At(20);
    TowerDefeatInput twice = Fall(12, 0);
    twice.Worn.push_back({TowerGearSlot::Coat, "second coat", false});
    book = {};
    Check(!ApplyTowerDefeat(alone, book, twice).Ok() && !ApplyTowerDefeat(alone, book, Fall(0, 0)).Ok() && !ApplyTowerDefeat(alone, book, Fall(3, -5)).Ok() &&
              book == TowerFallBook{} && alone == At(20),
          "nonsense changes nothing");
}

void TestGear()
{
    // The same life falls the same way after a reload; the listing order decides nothing; another fall draws anew.
    std::map<std::string, int> count;
    std::set<std::string> pairs;
    for (std::uint64_t seed = 0; seed < 6000; ++seed)
    {
        ClassState one = At(40);
        ClassState two = At(40);
        TowerFallBook a;
        TowerFallBook b;
        TowerDefeatInput fall = Fall(25, 0, seed);
        const TowerDefeatReceipt first = ApplyTowerDefeat(one, a, fall);
        std::reverse(fall.Worn.begin(), fall.Worn.end());
        Check(ApplyTowerDefeat(two, b, fall).Dropped == first.Dropped && a == b, "a reload drops the same pieces");
        Check(first.Dropped.size() == 2 && first.Dropped[0].GearId != first.Dropped[1].GearId, "two different pieces");
        for (const TowerHangingPiece& piece : first.Dropped)
            ++count[piece.GearId];
        const TowerDefeatReceipt second = ApplyTowerDefeat(one, a, Fall(25, a.ClosedUntil, seed));
        pairs.insert(first.Dropped[0].GearId + "/" + second.Dropped[0].GearId);
    }
    for (const auto& [id, times] : count)
        Check(times > 1850 && times < 2150, "every piece drops as often as another");
    Check(count.size() == 6 && pairs.size() == 36, "and the next fall draws anew");

    // What never drops, and the field kit.
    ClassState state = At(40);
    TowerFallBook book;
    TowerDefeatInput plain = Fall(25, 0);
    plain.Worn = {{TowerGearSlot::MainTool, "first tool", true}, {TowerGearSlot::Boots, "boots", false}};
    TowerDefeatReceipt receipt = ApplyTowerDefeat(state, book, plain);
    Check(receipt.Dropped.size() == 1 && receipt.Dropped[0].GearId == "boots" && receipt.FieldKitLostPermille == 0, "the first tool never drops");
    plain.Worn.pop_back();
    plain.At = book.ClosedUntil;
    receipt = ApplyTowerDefeat(state, book, plain);
    Check(receipt.Dropped.empty() && receipt.FieldKitLostPermille == 500, "with nothing to drop, half the field kit goes");

    // Every way back.
    book = {};
    state = At(60);
    receipt = ApplyTowerDefeat(state, book, Fall(25, 0));
    const GameInstant open = receipt.OpensAt;
    Check(receipt.Dropped[0].SpareReadyAt == open + 7 * MinutesPerDay && receipt.Dropped[0].CrewBringsAt == open + 30 * MinutesPerDay, "a spare in a week, the crew in thirty days");
    TowerFallBook team = book;
    std::vector<TowerReturnedPiece> back = TowerTeamCarriesDown(team, 25);
    Check(back.size() == 2 && back[0].FinishLost == 0 && back[0].FeePercent == 0 && team.Hanging.empty(), "your team carries them down unscratched");
    TowerFallBook won = book;
    Check(TowerFloorBeaten(won, 24).empty() && won.Hanging.size() == 2, "another floor gives nothing back");
    back = TowerFloorBeaten(won, 25);
    Check(back.size() == 2 && back[0].FinishLost == 1 && back[0].FeePercent == 0 && won.Hanging.empty() && won.BestBossFloor == 25, "beating the floor does, at once");
    Check(TowerCrewBrings(book, open + 30 * MinutesPerDay - 1).empty(), "not a minute early");
    back = TowerCrewBrings(book, open + 30 * MinutesPerDay);
    Check(back.size() == 2 && back[0].FeePercent == 25 && back[0].FinishLost == 1 && book.Hanging.empty(), "the crew asks a quarter");
    // A team mate of a later visit cannot bring what an earlier fall left.
    book = {};
    (void)ApplyTowerDefeat(state, book, Fall(25, 0));
    (void)ApplyTowerDefeat(state, book, Fall(25, book.ClosedUntil));
    Check(TowerTeamCarriesDown(book, 25).size() == 2 && book.Hanging.size() == 2, "only the pieces of this visit");
}
} // namespace

int main(int argc, char** argv)
{
    Check(argc == 3, "usage: PerfectWorldClassProgressTests <Data/Content> <class_growth_vectors.txt>");
    AwakeningWorld world;
    const AwakenedClassSet classes = LoadTestClasses(world, argv[1]);
    Classes = &classes;
    const std::vector<VectorRow> rows = ReadVectors(argv[2]);
    TestTables(rows);
    TestClassNumbers(rows);
    TestReplays(rows);
    TestWinningBack();
    TestWorldHeight();
    TestRandomLossesAndGains();
    TestSleepingPoints();
    TestRanks();
    TestChangingClass();
    TestRoads();
    TestRearrangeAfterBranchChange();
    TestPay();
    TestStateBounds();
    TestDefeat();
    TestGear();
    std::cout << "ClassProgressTests: " << AwakeningTestChecks << " checks passed\n";
    return 0;
}
