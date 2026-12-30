#include "ClassProgress.h"

#include <algorithm>
#include <limits>
#include <map>

// The class sheet (ClassProgress.h): choosing and changing, mastery, dimension points, skill ranks and roads.
// What sleeps is worked out from the level every time it is asked, so a lost level writes nothing here.
namespace PerfectWorld
{
namespace
{
std::vector<ClassSheet>::iterator CsLowerBound(ClassState& state, std::string_view classId)
{
    return std::lower_bound(state.Sheets.begin(), state.Sheets.end(), classId,
                            [](const ClassSheet& sheet, std::string_view key) { return sheet.ClassId < key; });
}

const ClassSheet* CsFind(const ClassState& state, std::string_view classId)
{
    const auto found = std::lower_bound(state.Sheets.begin(), state.Sheets.end(), classId,
                                        [](const ClassSheet& sheet, std::string_view key) { return sheet.ClassId < key; });
    return !classId.empty() && found != state.Sheets.end() && found->ClassId == classId ? &*found : nullptr;
}

ClassSheet* CsActive(ClassState& state)
{
    return const_cast<ClassSheet*>(CsFind(state, state.ActiveId));
}

ClassSheet& CsOpenSheet(ClassState& state, std::string_view classId)
{
    const auto at = CsLowerBound(state, classId);
    if (at != state.Sheets.end() && at->ClassId == classId)
        return *at;
    ClassSheet sheet;
    sheet.ClassId = std::string(classId);
    return *state.Sheets.insert(at, std::move(sheet));
}

std::int64_t CsAwakeLimit(std::int32_t level)
{
    return std::int64_t{ClassFreePointsPerLevel} * (level - 1);
}

std::int64_t CsPlaced(std::span<const ClassPointRun> runs)
{
    std::int64_t sum = 0;
    for (const ClassPointRun& run : runs)
        sum += run.Count;
    return sum;
}

void CsAppendRun(std::vector<ClassPointRun>& runs, ClassPointRun run)
{
    if (!runs.empty() && runs.back().Dimension == run.Dimension)
        runs.back().Count += run.Count;
    else
        runs.push_back(run);
}

bool CsRunsWellFormed(std::span<const ClassPointRun> runs)
{
    std::int64_t sum = 0;
    for (const ClassPointRun& run : runs)
    {
        sum += run.Count;
        if (static_cast<std::int32_t>(run.Dimension) >= PowerDimensionCount || run.Count < 1 || sum > std::numeric_limits<std::int32_t>::max())
            return false;
    }
    return true;
}

/** How many of the first steps are awake at `level`. Trained steps cost nothing; the first paid step that is not covered ends the paid ones. */
bool CsStepAwake(const ClassRankStep& step, std::int64_t& paid, bool& ended, std::int32_t level)
{
    if (step.Trained)
        return true;
    const std::int64_t cost = ClassRankCost(step.Rank);
    if (ended || paid + cost > std::int64_t{level} - 1)
    {
        ended = true;
        return false;
    }
    paid += cost;
    return true;
}

std::int64_t CsPaid(std::span<const ClassRankStep> steps)
{
    std::int64_t sum = 0;
    for (const ClassRankStep& step : steps)
        sum += step.Trained ? 0 : ClassRankCost(step.Rank);
    return sum;
}

std::int32_t CsPlacedRank(const ClassSheet& sheet, std::string_view skillId)
{
    std::int32_t rank = 1;
    for (const ClassRankStep& step : sheet.Ranks)
    {
        if (step.SkillId == skillId)
            rank = std::max(rank, step.Rank);
    }
    return rank;
}

/** Every skill climbs one rank at a time and trained steps come before paid ones. */
bool CsRanksWellFormed(std::span<const ClassRankStep> steps)
{
    std::map<std::string_view, std::pair<std::int32_t, bool>> reached; // rank, and whether a step was paid for
    for (const ClassRankStep& step : steps)
    {
        auto& [rank, paid] = reached.try_emplace(step.SkillId, 1, false).first->second;
        if (step.Rank != rank + 1 || step.Rank > ClassMaxSkillRank || (step.Trained && (paid || step.Rank > ClassTrainedRankMax)))
            return false;
        rank = step.Rank;
        paid = paid || !step.Trained;
    }
    return true;
}

bool CsOwnsSkill(const AwakenedClassDef& def, std::string_view skillId)
{
    if (def.Passive.Id == skillId)
        return true;
    for (const ClassSkillDef& skill : def.Skills)
    {
        if (skill.Id == skillId)
            return true;
    }
    for (const ClassBranchDef& choice : def.Roads[1])
    {
        if (choice.AddsSkillId == skillId)
            return true;
    }
    return false;
}

std::int32_t CsMasteryCap(const ClassState& state)
{
    return std::max(1, ClassMasteryStep(state));
}

/** The head start of a class that becomes the first one. */
void CsStartFirst(ClassState& state, const AwakenedClassDef& def, const ClassHeadStart& headStart)
{
    ClassSheet& sheet = CsOpenSheet(state, def.Id);
    sheet.MasteryBlocks = ClassMasteryBlocksFull;
    if (CsPlacedRank(sheet, def.Skills[0].Id) == 1)
    {
        for (std::int32_t rank = 2; rank <= headStart.FirstSkillRank; ++rank)
            sheet.Ranks.push_back({def.Skills[0].Id, rank, true});
    }
    state.ActiveId = def.Id;
    state.FirstClassId = def.Id;
    state.NewGround = headStart.NewGround;
}

bool CsHeadStartOk(const ClassHeadStart& headStart)
{
    return headStart.FirstSkillRank >= 1 && headStart.FirstSkillRank <= ClassTrainedRankMax;
}

std::string CsSheetIssue(const ClassSheet& sheet, const ClassState& state, const AwakenedClassSet& classes)
{
    const AwakenedClassDef* def = classes.Find(sheet.ClassId);
    if (def == nullptr)
        return "a sheet is for a class that does not exist";
    if (sheet.MasteryBlocks < 0 || sheet.MasteryBlocks > ClassMasteryBlocksFull)
        return "mastery is outside its ten steps";
    if (!CsRunsWellFormed(sheet.FreePoints) || CsPlaced(sheet.FreePoints) > CsAwakeLimit(state.HighestLevel))
        return "more free points are placed than the highest level ever gave";
    if (!CsRanksWellFormed(sheet.Ranks) || CsPaid(sheet.Ranks) > std::int64_t{state.HighestLevel} - 1)
        return "the skill ranks cost more than the highest level ever gave, or skip a rank";
    for (const ClassRankStep& step : sheet.Ranks)
    {
        if (!CsOwnsSkill(*def, step.SkillId))
            return "a rank belongs to a skill the class does not have";
    }
    for (std::size_t r = 0; r < sheet.Roads.size(); ++r)
    {
        if (!sheet.Roads[r].empty() && !def->FindChoice(r, sheet.Roads[r]))
            return "a road holds a branch that is not one of its two";
    }
    return {};
}
} // namespace

const ClassSheet* ClassState::ActiveSheet() const
{
    return CsFind(*this, ActiveId);
}

std::string ValidateClassState(const ClassState& state, const AwakenedClassSet& classes)
{
    if (state.Level < 1 || state.HighestLevel < state.Level || state.HighestLevel > ClassLevelStorageMax)
        return "the level is below 1 or above the highest level";
    if (state.Xp < 0 || state.Xp >= ClassXpNeeded(state.Level))
        return "the experience does not fit inside the level";
    if (state.WinBackBlocks < 0 || state.WinBackBlocks >= ClassWorkBlocksForALevel)
        return "the blocks towards a lost level are outside 0 to 3";
    if (state.WorkBlocksThisWeek < 0 || state.WorkBlocksThisWeek > ClassWorkBlocksAWeek || state.WorkBlocksTotal < state.WorkBlocksThisWeek)
        return "the work blocks of the week are outside their limit";
    if (state.Sheets.size() > ClassMaxSheets)
        return "there are too many class sheets";
    for (std::size_t i = 0; i < state.Sheets.size(); ++i)
    {
        if (i > 0 && state.Sheets[i - 1].ClassId >= state.Sheets[i].ClassId)
            return "the class sheets are out of order";
        const std::string issue = CsSheetIssue(state.Sheets[i], state, classes);
        if (!issue.empty())
            return issue;
    }
    const bool open = state.ActiveId.empty();
    if (open != state.FirstClassId.empty() || (open && !state.Sheets.empty()))
        return "a class was chosen but is not active, or the reverse";
    if (!open && (state.ActiveSheet() == nullptr || CsFind(state, state.FirstClassId) == nullptr))
        return "the active or the first class has no sheet";
    return {};
}

ClassRefusal ChooseFirstClass(ClassState& state, const AwakenedClassSet& classes, std::string_view classId, const ClassHeadStart& headStart)
{
    if (!state.ActiveId.empty())
        return ClassRefusal::AlreadyChosen;
    const AwakenedClassDef* def = classes.Find(classId);
    if (def == nullptr)
        return ClassRefusal::UnknownClass;
    if (!CsHeadStartOk(headStart))
        return ClassRefusal::BadInput;
    CsStartFirst(state, *def, headStart);
    return ClassRefusal::None;
}

bool ClassInTrial(const ClassState& state, std::int64_t day) noexcept
{
    return state.HighestLevel < ClassTrialLevel || state.TowerOpenedDay < 0 || day < state.TowerOpenedDay + ClassTrialDaysAfterTower;
}

ClassRefusal TurnClass(ClassState& state, const AwakenedClassSet& classes, std::string_view classId, std::int64_t day,
                       const ClassHeadStart& headStart)
{
    if (state.ActiveId.empty())
        return ClassRefusal::NoClass;
    const AwakenedClassDef* def = classes.Find(classId);
    if (def == nullptr)
        return ClassRefusal::UnknownClass;
    if (state.ActiveId == classId)
        return ClassRefusal::SameClass;
    if (day < 0 || !CsHeadStartOk(headStart))
        return ClassRefusal::BadInput;
    if (ClassInTrial(state, day))
    {
        // The class left in the trial was never the first one: its handling would have to be learned like any other.
        CsActive(state)->MasteryBlocks = 0;
        CsStartFirst(state, *def, headStart);
        return ClassRefusal::None;
    }
    if constexpr (!ClassChangeKeepsLevel)
        return ClassRefusal::ChangeNotAllowed;
    if (state.LastTurnDay >= 0 && day < state.LastTurnDay + ClassTurnWaitDays)
        return ClassRefusal::TurnTooSoon;
    if (CsFind(state, classId) == nullptr && state.Sheets.size() >= ClassMaxSheets)
        return ClassRefusal::BadInput;
    state.ActiveId = CsOpenSheet(state, classId).ClassId;
    state.LastTurnDay = day;
    return ClassRefusal::None;
}

std::int32_t ClassMasteryStep(const ClassState& state) noexcept
{
    const ClassSheet* sheet = state.ActiveSheet();
    if (sheet == nullptr)
        return 0;
    return sheet->ClassId == state.FirstClassId ? ClassMasterySteps : sheet->MasteryBlocks / ClassMasteryBlocksPerStep;
}

std::int32_t CreditMastery(ClassState& state, std::int32_t blocks)
{
    ClassSheet* sheet = CsActive(state);
    if (sheet == nullptr || blocks <= 0)
        return 0;
    const std::int32_t counted = std::min(blocks, ClassMasteryBlocksFull - sheet->MasteryBlocks);
    sheet->MasteryBlocks += counted;
    return counted;
}

bool TowerFloorAtHeight(const ClassState& state, std::int32_t floor) noexcept
{
    return floor >= 1 && TowerFloorLevel(floor) >= std::int64_t{state.Level} - ClassHeightLevels;
}

std::array<ClassDimensionPoints, PowerDimensionCount> ClassPoints(const ClassState& state, const AwakenedClassSet& classes)
{
    std::array<ClassDimensionPoints, PowerDimensionCount> points{};
    const ClassSheet* sheet = state.ActiveSheet();
    const AwakenedClassDef* def = sheet != nullptr ? classes.Find(sheet->ClassId) : nullptr;
    if (def == nullptr)
        return points;
    for (std::size_t d = 0; d < points.size(); ++d)
        points[d].Fixed = std::int64_t{def->PointsPerLevel[d]} * (state.Level - 1);
    std::int64_t left = CsAwakeLimit(state.Level);
    for (const ClassPointRun& run : sheet->FreePoints)
    {
        const std::int64_t awake = std::min<std::int64_t>(left, run.Count);
        ClassDimensionPoints& at = points[static_cast<std::size_t>(run.Dimension)];
        at.Free += awake;
        at.Asleep += run.Count - awake;
        left -= awake;
    }
    return points;
}

std::int64_t ClassPointsToPlace(const ClassState& state) noexcept
{
    const ClassSheet* sheet = state.ActiveSheet();
    return sheet == nullptr ? 0 : std::max<std::int64_t>(0, CsAwakeLimit(state.Level) - CsPlaced(sheet->FreePoints));
}

ClassRefusal PlaceClassPoints(ClassState& state, PowerDimension dimension, std::int32_t count)
{
    ClassSheet* sheet = CsActive(state);
    if (sheet == nullptr)
        return ClassRefusal::NoClass;
    if (count < 1 || static_cast<std::int32_t>(dimension) >= PowerDimensionCount)
        return ClassRefusal::BadInput;
    if (count > ClassPointsToPlace(state))
        return ClassRefusal::NoPoints;
    CsAppendRun(sheet->FreePoints, {dimension, count});
    return ClassRefusal::None;
}

ClassRefusal RearrangeClassPoints(ClassState& state, std::span<const ClassPointRun> awake)
{
    ClassSheet* sheet = CsActive(state);
    if (sheet == nullptr)
        return ClassRefusal::NoClass;
    if (!CsRunsWellFormed(awake))
        return ClassRefusal::BadInput;
    const std::int64_t placed = CsPlaced(sheet->FreePoints);
    std::int64_t skip = std::min(placed, CsAwakeLimit(state.Level));
    if (CsPlaced(awake) != skip)
        return placed > skip ? ClassRefusal::PointsAsleep : ClassRefusal::BadInput;
    std::vector<ClassPointRun> next;
    for (const ClassPointRun& run : awake)
        CsAppendRun(next, run);
    for (const ClassPointRun& run : sheet->FreePoints)
    {
        const std::int64_t passed = std::min<std::int64_t>(skip, run.Count);
        skip -= passed;
        if (run.Count > passed)
            CsAppendRun(next, {run.Dimension, static_cast<std::int32_t>(run.Count - passed)});
    }
    sheet->FreePoints = std::move(next);
    return ClassRefusal::None;
}

std::array<std::int64_t, PowerDimensionCount> ClassRatingCentipoints(const AwakenedProfile& profile, const ClassState& state,
                                                                     const AwakenedClassSet& classes)
{
    const std::array<ClassDimensionPoints, PowerDimensionCount> points = ClassPoints(state, classes);
    std::array<std::int64_t, PowerDimensionCount> rating{};
    for (std::size_t d = 0; d < rating.size(); ++d)
        rating[d] = profile.Rating[d] + (points[d].Fixed + points[d].Free) * CentipointsPerPoint;
    return rating;
}

std::array<std::int32_t, PowerDimensionCount> ClassDimensionShares(const std::array<std::int64_t, PowerDimensionCount>& rating) noexcept
{
    std::int64_t sum = 0;
    for (const std::int64_t value : rating)
        sum += value;
    std::array<std::int32_t, PowerDimensionCount> shares{};
    for (std::size_t d = 0; d < shares.size(); ++d)
        shares[d] = static_cast<std::int32_t>(std::clamp<std::int64_t>(rating[d] * 1000 * PowerDimensionCount / std::max<std::int64_t>(sum, 1), 700, 1300));
    return shares;
}

std::int32_t ClassRankCost(std::int32_t rank) noexcept
{
    return rank < 2 || rank > ClassMaxSkillRank ? 0 : rank <= 5 ? 1 : 2;
}

std::int64_t ClassSkillPointsToSpend(const ClassState& state) noexcept
{
    const ClassSheet* sheet = state.ActiveSheet();
    return sheet == nullptr ? 0 : std::max<std::int64_t>(0, std::int64_t{state.Level} - 1 - CsPaid(sheet->Ranks));
}

std::int32_t ClassSkillRank(const ClassState& state, std::string_view skillId) noexcept
{
    const ClassSheet* sheet = state.ActiveSheet();
    if (sheet == nullptr)
        return 0;
    std::int32_t rank = 1;
    std::int64_t paid = 0;
    bool ended = false;
    for (const ClassRankStep& step : sheet->Ranks)
    {
        if (CsStepAwake(step, paid, ended, state.Level) && step.SkillId == skillId)
            rank = std::max(rank, step.Rank);
    }
    return std::min(rank, CsMasteryCap(state));
}

std::int32_t ClassRankEffect(std::int32_t rank) noexcept
{
    return 1000 + ClassRankEffectPermille * (std::clamp(rank, 1, ClassMaxSkillRank) - 1);
}

std::vector<std::string> ClassUsableSkills(const ClassState& state, const AwakenedClassSet& classes, std::int32_t bestBossFloor)
{
    std::vector<std::string> usable;
    const ClassSheet* sheet = state.ActiveSheet();
    const AwakenedClassDef* def = sheet != nullptr ? classes.Find(sheet->ClassId) : nullptr;
    if (def == nullptr)
        return usable;
    for (const ClassSkillDef& skill : def->Skills)
        usable.push_back(skill.Id);
    usable.push_back(def->Passive.Id);
    for (const std::string& branch : ClassBranchesInUse(state, classes, bestBossFloor))
    {
        if (const std::optional<std::size_t> choice = def->FindChoice(1, branch))
            usable.push_back(def->Roads[1][*choice].AddsSkillId);
    }
    return usable;
}

ClassRefusal RankClassSkill(ClassState& state, const AwakenedClassSet& classes, std::string_view skillId, std::int32_t bestBossFloor)
{
    ClassSheet* sheet = CsActive(state);
    if (sheet == nullptr)
        return ClassRefusal::NoClass;
    const std::vector<std::string> usable = ClassUsableSkills(state, classes, bestBossFloor);
    if (std::find(usable.begin(), usable.end(), skillId) == usable.end())
        return ClassRefusal::UnknownSkill;
    const std::int32_t next = CsPlacedRank(*sheet, skillId) + 1;
    if (next > ClassMaxSkillRank)
        return ClassRefusal::RankAtTop;
    if (next > CsMasteryCap(state))
        return ClassRefusal::MasteryTooLow;
    if (ClassRankCost(next) > ClassSkillPointsToSpend(state))
        return ClassRefusal::NoPoints;
    sheet->Ranks.push_back({std::string(skillId), next, false});
    return ClassRefusal::None;
}

ClassRefusal TrainClassSkill(ClassState& state, const AwakenedClassSet& classes, std::string_view skillId)
{
    ClassSheet* sheet = CsActive(state);
    const AwakenedClassDef* def = sheet != nullptr ? classes.Find(sheet->ClassId) : nullptr;
    if (def == nullptr)
        return ClassRefusal::NoClass;
    if (std::none_of(def->Skills.begin(), def->Skills.end(), [&](const ClassSkillDef& skill) { return skill.Id == skillId; }))
        return ClassRefusal::UnknownSkill;
    const std::int32_t next = CsPlacedRank(*sheet, skillId) + 1;
    const bool paid = std::any_of(sheet->Ranks.begin(), sheet->Ranks.end(),
                                  [&](const ClassRankStep& step) { return step.SkillId == skillId && !step.Trained; });
    if (paid || next > ClassTrainedRankMax)
        return ClassRefusal::TrainingOver;
    if (next > CsMasteryCap(state))
        return ClassRefusal::MasteryTooLow;
    sheet->Ranks.push_back({std::string(skillId), next, true});
    return ClassRefusal::None;
}

ClassRefusal RearrangeClassRanks(ClassState& state, const AwakenedClassSet& classes, std::span<const ClassRankStep> awake,
                                 std::int32_t bestBossFloor)
{
    ClassSheet* sheet = CsActive(state);
    if (sheet == nullptr)
        return ClassRefusal::NoClass;
    const std::vector<std::string> usable = ClassUsableSkills(state, classes, bestBossFloor);
    std::vector<ClassRankStep> next;
    std::vector<ClassRankStep> held;
    std::vector<ClassRankStep> asleep;
    std::int64_t oldCost = 0;
    bool ended = false;
    for (const ClassRankStep& step : sheet->Ranks)
    {
        if (!CsStepAwake(step, oldCost, ended, state.Level))
            asleep.push_back(step);
        else if (step.Trained)
            next.push_back(step);
        else
            held.push_back(step);
    }
    for (const ClassRankStep& step : awake)
    {
        if (step.Trained)
            return ClassRefusal::BadInput;
        // An awake rank may always stay, also of a skill whose branch is not taken now: a sleeping one may stand on it.
        if (std::find(held.begin(), held.end(), step) != held.end())
            continue;
        if (std::find(usable.begin(), usable.end(), step.SkillId) == usable.end())
            return ClassRefusal::UnknownSkill;
        if (step.Rank > CsMasteryCap(state))
            return ClassRefusal::MasteryTooLow;
    }
    const std::int64_t newCost = CsPaid(awake);
    if (newCost > std::int64_t{state.Level} - 1)
        return ClassRefusal::NoPoints;
    if (!asleep.empty() && newCost != oldCost)
        return ClassRefusal::PointsAsleep;
    next.insert(next.end(), awake.begin(), awake.end());
    next.insert(next.end(), asleep.begin(), asleep.end());
    if (!CsRanksWellFormed(next))
        return asleep.empty() ? ClassRefusal::BadInput : ClassRefusal::PointsAsleep;
    sheet->Ranks = std::move(next);
    return ClassRefusal::None;
}

bool ClassRoadOpen(const ClassState& state, std::int32_t road, std::int32_t bestBossFloor) noexcept
{
    if (road < 1 || road > static_cast<std::int32_t>(ClassRoadCount) || state.ActiveSheet() == nullptr)
        return false;
    const ClassRoadGate& gate = ClassRoadGates[static_cast<std::size_t>(road) - 1];
    // The highest level counts, not today's: what was opened stays open.
    return (bestBossFloor >= gate.BossFloor || state.HighestLevel >= gate.Level) && ClassMasteryStep(state) >= 2 * road;
}

ClassRefusal ChooseClassBranch(ClassState& state, const AwakenedClassSet& classes, std::int32_t road, std::string_view branchId,
                               std::int32_t bestBossFloor)
{
    ClassSheet* sheet = CsActive(state);
    const AwakenedClassDef* def = sheet != nullptr ? classes.Find(sheet->ClassId) : nullptr;
    if (def == nullptr)
        return ClassRefusal::NoClass;
    if (road < 1 || road > static_cast<std::int32_t>(ClassChosenRoads))
        return ClassRefusal::BadInput;
    if (!ClassRoadOpen(state, road, bestBossFloor))
        return ClassRefusal::RoadClosed;
    const std::size_t index = static_cast<std::size_t>(road) - 1;
    if (!def->FindChoice(index, branchId))
        return ClassRefusal::UnknownBranch;
    sheet->Roads[index] = std::string(branchId);
    return ClassRefusal::None;
}

std::vector<std::string> ClassBranchesInUse(const ClassState& state, const AwakenedClassSet& classes, std::int32_t bestBossFloor)
{
    std::vector<std::string> used;
    const ClassSheet* sheet = state.ActiveSheet();
    const AwakenedClassDef* def = sheet != nullptr ? classes.Find(sheet->ClassId) : nullptr;
    if (def == nullptr)
        return used;
    for (std::size_t r = 0; r < ClassChosenRoads; ++r)
    {
        if (!sheet->Roads[r].empty() && ClassRoadOpen(state, static_cast<std::int32_t>(r) + 1, bestBossFloor))
            used.push_back(sheet->Roads[r]);
    }
    // The fourth road opens the other choice of the second, the fifth the other choice of the third.
    for (std::size_t r = 1; r < ClassChosenRoads; ++r)
    {
        const std::optional<std::size_t> taken = def->FindChoice(r, sheet->Roads[r]);
        if (taken && ClassRoadOpen(state, static_cast<std::int32_t>(r) + 3, bestBossFloor))
            used.push_back(def->Roads[r][1 - *taken].Id);
    }
    return used;
}
} // namespace PerfectWorld
