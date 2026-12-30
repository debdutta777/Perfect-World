#include "ClassContent.h"
#include "ContentSchemaBuilders.h"
#include "ContentStructureChecks.h"

#include <algorithm>
#include <set>

// The awakened class record (order SP-5; CLASSES_AND_STATUS.md section 7). One file per class under
// Data/Content/awakened_class. The schema refuses every field it does not name, so a price can never be
// written into a class. Skills, branches, the basic attack and the passive are nested records with global
// IDs, so the loader itself refuses a repeated ID anywhere in the content.
namespace PerfectWorld::ContentSchema
{
using namespace Build;
using namespace StructureChecks;

namespace
{
constexpr std::int64_t AcMaxPower = 1'000'000;
constexpr std::int64_t AcMaxTicks = 100'000;
constexpr std::int64_t AcMaxReachMm = 100'000;

std::vector<std::string> AcFamilies()
{
    std::vector<std::string> names;
    for (std::size_t i = 0; i < ClassFamilyCount; ++i)
        names.emplace_back(ClassFamilyId(static_cast<ClassFamily>(i)));
    return names;
}

std::vector<std::string> AcStitches()
{
    std::vector<std::string> names;
    for (std::size_t i = 0; i < ClassFamilyCount; ++i)
        names.emplace_back(ClassFamilyStitch(static_cast<ClassFamily>(i)));
    return names;
}

std::vector<std::string> AcSignals()
{
    std::vector<std::string> names;
    for (std::size_t i = 0; i < AwakeningSignalCount; ++i)
        names.emplace_back(AwakeningSignalName(static_cast<AwakeningSignal>(i)));
    return names;
}

const TypeSchema& AcScript()
{
    static const TypeSchema s{"class_script", "", {Str("bn", false), Str("say", true)}};
    return s;
}

const TypeSchema& AcPoints()
{
    static const TypeSchema s = [] {
        TypeSchema made{"class_points", "", {}};
        for (std::int32_t d = 0; d < PowerDimensionCount; ++d)
            made.Fields.push_back(Int(std::string(AwakeningCapabilityName(static_cast<PowerDimension>(d))), true, ClassMinDimensionPoints,
                                      ClassMaxDimensionPoints));
        return made;
    }();
    return s;
}

const TypeSchema& AcSignalWeight()
{
    static const TypeSchema s{"class_signal", "", {OneOf("signal", true, AcSignals()), Int("weight", true, 1, ClassSignalWeightTotal)}};
    return s;
}

const TypeSchema& AcBasic()
{
    static const TypeSchema s{"class_basic", "class_skill.", {
        Str("id", true), Str("name", true), Str("text", true), Int("chainTicks", true, 1, AcMaxTicks),
        Int("chainDamage", true, 1, AcMaxPower), Int("chainCharge", true, 0, AcMaxPower), Int("reachMm", true, 1, AcMaxReachMm)}};
    return s;
}

const TypeSchema& AcPassive()
{
    static const TypeSchema s{"class_passive", "class_skill.", {Str("id", true), Str("name", true), Str("text", true)}};
    return s;
}

const TypeSchema& AcSkill()
{
    static const TypeSchema s{"class_skill", "class_skill.", {
        Str("id", true), Int("slot", true, 1, 4), Str("name", true), Str("text", true), Int("charge", true, 0, 100'000),
        Int("stamina", true, 0, 100'000), Int("cooldownTicks", true, 1, AcMaxTicks), Int("startupTicks", true, ClassMinStartupTicks, AcMaxTicks),
        Int("activeTicks", true, 1, AcMaxTicks), Int("recoveryTicks", true, 0, AcMaxTicks), Int("reachMm", true, 1, AcMaxReachMm),
        Int("damage", true, 0, AcMaxPower), Int("protection", true, 0, AcMaxPower), Int("control", true, 0, AcMaxPower)}};
    return s;
}

const TypeSchema& AcChoice()
{
    static const TypeSchema s{"class_branch", "class_branch.", {
        Str("id", true), Str("name", true), Str("text", true), Ref("changes", false, "class_skill"), Str("adds", false)}};
    return s;
}

const TypeSchema& AcRoad()
{
    static const TypeSchema s{"class_road", "", {
        OneOf("road", true, {"road1", "road2", "road3"}), Int("bossFloor", true, 1, 1000), Int("orLevel", true, 1, 1000),
        Obj("choices", true, &AcChoice(), true)}};
    return s;
}

const TypeSchema& AcLaterRoad()
{
    static const TypeSchema s{"class_later_road", "", {
        OneOf("road", true, {"road2", "road3"}), Int("bossFloor", true, 1, 1000), Int("orLevel", true, 1, 1000)}};
    return s;
}

const TypeSchema& AcLook()
{
    static const TypeSchema s{"class_look", "", {OneOf("stitch", true, AcStitches())}};
    return s;
}

const TypeSchema& AcReview()
{
    static const TypeSchema s{"class_review", "", {
        OneOf("bengali", true, {"pending", "done"}), OneOf("hindi", true, {"pending", "done"}), OneOf("legal", true, {"pending", "done"})}};
    return s;
}

/** Every text a player can read must hold something. */
void AcCheckText(const ContentRecord& record, const JsonValue& value, const std::string& path, std::vector<ContentIssue>& issues)
{
    if (value.IsString() && value.String.empty())
        Report(issues, record, "the text " + path + " is empty");
    for (const JsonValue& item : value.Array)
        AcCheckText(record, item, path, issues);
    for (const auto& [name, child] : value.Object)
        AcCheckText(record, child, path.empty() ? name : path + "." + name, issues);
}

void AcCheckOwnId(const ContentRecord& record, const std::string& id, const std::string& prefix, std::vector<ContentIssue>& issues)
{
    if (id.size() <= prefix.size() || id.compare(0, prefix.size(), prefix) != 0)
        Report(issues, record, id + " must start with \"" + prefix + "\"");
}

void AcCheckSkill(const ContentRecord& record, const ClassSkillDef& skill, std::vector<ContentIssue>& issues)
{
    if (skill.CooldownTicks <= skill.StartupTicks + skill.ActiveTicks + skill.RecoveryTicks)
        Report(issues, record, skill.Id + " is ready again before it has ended");
    if (skill.Damage == 0 && skill.Protection == 0 && skill.Control == 0)
        Report(issues, record, skill.Id + " does nothing");
}

void AcCheckRoads(const ContentRecord& record, const AwakenedClassDef& def, const std::string& slug, std::vector<ContentIssue>& issues)
{
    const std::vector<JsonValue>& branches = ItemsOf(&record.Data, "branches");
    for (std::size_t r = 0; r < branches.size() && r < ClassChosenRoads; ++r)
    {
        const std::string road = "road" + std::to_string(r + 1);
        if (StrOf(&branches[r], "road") != road)
            Report(issues, record, "the roads must be road1, road2 and road3 in that order");
        if (IntOf(&branches[r], "bossFloor") != ClassRoadGates[r].BossFloor || IntOf(&branches[r], "orLevel") != ClassRoadGates[r].Level)
            Report(issues, record, road + " does not open where every class's does (ClassRoadGates)");
        for (const ClassBranchDef& choice : def.Roads[r])
        {
            AcCheckOwnId(record, choice.Id, "class_branch." + slug + "." + road + ".", issues);
            const bool adds = !choice.AddsSkillId.empty();
            if (adds == !choice.ChangesSkillId.empty())
                Report(issues, record, choice.Id + " must change a skill or add one, and not both");
            if (adds != (r == 1))
                Report(issues, record, choice.Id + ": only the second road adds a fourth skill");
            if (adds)
            {
                AcCheckOwnId(record, choice.AddsSkillId, "class_skill." + slug + ".", issues);
                continue;
            }
            const auto own = std::find_if(def.Skills.begin(), def.Skills.end(),
                                          [&](const ClassSkillDef& skill) { return skill.Id == choice.ChangesSkillId; });
            if (own == def.Skills.end())
                Report(issues, record, choice.Id + " changes a skill that is not a signature skill of this class");
            else if (r == 2 && own->Slot != 3)
                Report(issues, record, choice.Id + ": the third road gives the third skill its great form");
        }
    }
    const std::vector<JsonValue>& later = ItemsOf(&record.Data, "roadsNotTaken");
    if (later.size() != ClassRoadCount - ClassChosenRoads)
    {
        Report(issues, record, "exactly two later roads open what was not taken");
        return;
    }
    for (std::size_t i = 0; i < later.size(); ++i)
    {
        const ClassRoadGate& gate = ClassRoadGates[ClassChosenRoads + i];
        if (StrOf(&later[i], "road") != "road" + std::to_string(i + 2) || IntOf(&later[i], "bossFloor") != gate.BossFloor ||
            IntOf(&later[i], "orLevel") != gate.Level)
            Report(issues, record, "a later road does not open where every class's does (ClassRoadGates)");
    }
}

void AcCheckRecord(const ContentRecord& record, const AwakenedClassDef& def, std::vector<ContentIssue>& issues)
{
    AcCheckText(record, record.Data, "", issues);
    const std::string slug = record.Id.substr(std::string_view("class.").size());
    AcCheckOwnId(record, def.Basic.Id, "class_skill." + slug + ".", issues);
    AcCheckOwnId(record, def.Passive.Id, "class_skill." + slug + ".", issues);
    if (def.Tattvas[0] == def.Tattvas[1])
        Report(issues, record, "a class joins two different Tattvas");
    if (StrOf(record.Data.Find("look"), "stitch") != ClassFamilyStitch(def.Family))
        Report(issues, record, "the stitch is not its family's");
    for (const ClassSkillDef& skill : def.Skills)
    {
        AcCheckOwnId(record, skill.Id, "class_skill." + slug + ".", issues);
        AcCheckSkill(record, skill, issues);
    }
    for (const ClassSkillDef& skill : def.FourthSkills)
    {
        AcCheckSkill(record, skill, issues);
        const bool named = std::any_of(def.Roads[1].begin(), def.Roads[1].end(),
                                       [&](const ClassBranchDef& choice) { return choice.AddsSkillId == skill.Id; });
        const std::int64_t value = std::int64_t{skill.Damage} + skill.Protection + skill.Control;
        if (!named || skill.Slot != 4)
            Report(issues, record, skill.Id + " is a fourth skill that no choice of the second road adds");
        if (value < 85'000 || value > 95'000 || skill.CooldownTicks != 750 || skill.Charge != 25'000)
            Report(issues, record, skill.Id + " is outside the budget of a fourth skill");
    }
    const std::int64_t value = ClassSkillValuePerSecond(def);
    if (value < ClassSkillValueMinPerSecond || value > ClassSkillValueMaxPerSecond)
        Report(issues, record, "three skills are worth " + std::to_string(value) + " a second, outside the budget");
    const std::int64_t charge = ClassChargeUsePerSecond(def);
    if (charge < ClassChargeUseMinPerSecond || charge > ClassChargeUseMaxPerSecond)
        Report(issues, record, "three skills use " + std::to_string(charge) + " charge a second, outside the budget");
    const std::int64_t solo = ClassSoloBossMilliseconds(def);
    if (solo < ClassSoloMinMilliseconds || solo > ClassSoloMaxMilliseconds)
        Report(issues, record, "a boss alone takes " + std::to_string(solo / 1000) + " s, outside 150 to 300 s");
    AcCheckRoads(record, def, slug, issues);
}
} // namespace

const TypeSchema& AwakenedClassSchema()
{
    static const TypeSchema s{"awakened_class", "class.", Base({
        Str("name", true), Obj("script", true, &AcScript(), false), Str("meaning", true), OneOf("family", true, AcFamilies()),
        OneOf("rarity", true, {"starting"}), Strs("role", true), Strs("tattvas", true), Str("toolText", true),
        Obj("dimensionPointsPerLevel", true, &AcPoints(), false), Int("freePointsPerLevel", true, ClassFreePointsPerLevel, ClassFreePointsPerLevel),
        Obj("basic", true, &AcBasic(), false), Obj("signals", true, &AcSignalWeight(), true), Obj("passive", true, &AcPassive(), false),
        Obj("skills", true, &AcSkill(), true), Obj("branches", true, &AcRoad(), true), Obj("roadsNotTaken", true, &AcLaterRoad(), true),
        Obj("branchSkills", false, &AcSkill(), true), Str("worksText", true), Str("firstAct", true), Obj("look", true, &AcLook(), false),
        Obj("review", true, &AcReview(), false)})};
    return s;
}

void CheckAwakenedClassSemantics(const ContentDb& db, std::vector<ContentIssue>& issues)
{
    const std::vector<const ContentRecord*> records = db.OfType("awakened_class");
    if (records.empty())
        return;
    const AwakenedClassLoad load = LoadAwakenedClasses(db);
    if (!load.Ok())
    {
        Report(issues, *records.front(), load.Error);
        return;
    }
    std::int64_t quickest = 0;
    std::int64_t slowest = 0;
    std::int64_t weakest = 0;
    std::int64_t strongest = 0;
    std::set<std::string> names;
    for (const ContentRecord* record : records)
    {
        const AwakenedClassDef& def = *load.Set.Find(record->Id);
        AcCheckRecord(*record, def, issues);
        if (!names.insert(def.Name).second)
            Report(issues, *record, "two classes are called " + def.Name);
        const std::int64_t solo = ClassSoloBossMilliseconds(def);
        const std::int64_t rate = std::int64_t{def.Basic.ChainDamage} * 1000 / def.Basic.ChainTicks;
        quickest = quickest == 0 ? solo : std::min(quickest, solo);
        slowest = std::max(slowest, solo);
        weakest = weakest == 0 ? rate : std::min(weakest, rate);
        strongest = std::max(strongest, rate);
    }
    if (slowest * 1000 > quickest * ClassSoloRatioPermille)
        Report(issues, *records.front(), "the slowest class needs more than 1.6 times as long for a boss as the quickest");
    if (strongest * 1000 > weakest * ClassBasicRatioPermille)
        Report(issues, *records.front(), "the basic attacks differ by more than 1.15 times");
}
} // namespace PerfectWorld::ContentSchema
