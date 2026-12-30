#include "ClassContent.h"

#include <algorithm>
#include <limits>

namespace PerfectWorld
{
namespace
{
constexpr std::array<std::string_view, ClassFamilyCount> ClassFamilyIds = {
    "class_family.karigar", "class_family.rakshi", "class_family.arogya",
    "class_family.pathik",  "class_family.vidya",  "class_family.sabha"};
constexpr std::array<std::string_view, ClassFamilyCount> ClassFamilyStitches = {"cross", "straight", "chain", "zigzag", "dots", "loops"};

const JsonValue* ClassMember(const JsonValue* object, std::string_view name)
{
    return object != nullptr && object->IsObject() ? object->Find(name) : nullptr;
}

std::string ClassText(const JsonValue* object, std::string_view name)
{
    const JsonValue* value = ClassMember(object, name);
    return value != nullptr && value->IsString() ? value->String : std::string();
}

/** Zero for a value that is missing, not whole or outside 32 bits: the validator has already refused such a file. */
std::int32_t ClassInt(const JsonValue* object, std::string_view name)
{
    const JsonValue* value = ClassMember(object, name);
    if (value == nullptr || !value->Integer || *value->Integer < 0 || *value->Integer > std::numeric_limits<std::int32_t>::max())
        return 0;
    return static_cast<std::int32_t>(*value->Integer);
}

const std::vector<JsonValue>& ClassItems(const JsonValue* object, std::string_view name)
{
    static const std::vector<JsonValue> None;
    const JsonValue* value = ClassMember(object, name);
    return value != nullptr && value->IsArray() ? value->Array : None;
}

ClassSkillDef ClassReadSkill(const JsonValue& data)
{
    ClassSkillDef skill;
    skill.Id = ClassText(&data, "id");
    skill.Name = ClassText(&data, "name");
    skill.Text = ClassText(&data, "text");
    skill.Slot = ClassInt(&data, "slot");
    skill.Charge = ClassInt(&data, "charge");
    skill.Stamina = ClassInt(&data, "stamina");
    skill.CooldownTicks = ClassInt(&data, "cooldownTicks");
    skill.StartupTicks = ClassInt(&data, "startupTicks");
    skill.ActiveTicks = ClassInt(&data, "activeTicks");
    skill.RecoveryTicks = ClassInt(&data, "recoveryTicks");
    skill.ReachMm = ClassInt(&data, "reachMm");
    skill.Damage = ClassInt(&data, "damage");
    skill.Protection = ClassInt(&data, "protection");
    skill.Control = ClassInt(&data, "control");
    return skill;
}

/** Reads one validated record; returns the reason it cannot be read, or empty. */
std::string ClassReadRecord(const ContentRecord& record, AwakenedClassDef& def)
{
    const JsonValue* data = &record.Data;
    def.Id = record.Id;
    def.Name = ClassText(data, "name");
    def.Meaning = ClassText(data, "meaning");
    def.ToolText = ClassText(data, "toolText");
    def.WorksText = ClassText(data, "worksText");
    def.FirstAct = ClassText(data, "firstAct");

    const std::optional<ClassFamily> family = ParseClassFamily(ClassText(data, "family"));
    if (!family)
        return record.Id + " names no class family";
    def.Family = *family;

    const std::vector<JsonValue>& tattvas = ClassItems(data, "tattvas");
    if (tattvas.size() != def.Tattvas.size())
        return record.Id + " needs exactly two Tattvas";
    for (std::size_t i = 0; i < tattvas.size(); ++i)
    {
        const std::optional<Tattva> tattva = tattvas[i].IsString() ? ParseAwakeningTattva(tattvas[i].String) : std::nullopt;
        if (!tattva)
            return record.Id + " names an unknown Tattva";
        def.Tattvas[i] = *tattva;
    }

    const JsonValue* points = ClassMember(data, "dimensionPointsPerLevel");
    std::int32_t pointSum = 0;
    for (std::size_t d = 0; d < def.PointsPerLevel.size(); ++d)
    {
        def.PointsPerLevel[d] = ClassInt(points, AwakeningCapabilityName(static_cast<PowerDimension>(d)));
        pointSum += def.PointsPerLevel[d];
    }
    if (pointSum != ClassFixedPointsPerLevel)
        return record.Id + " does not give 36 points a level";

    std::int32_t weightSum = 0;
    for (const JsonValue& entry : ClassItems(data, "signals"))
    {
        const std::optional<AwakeningSignal> signal = ParseAwakeningSignal(ClassText(&entry, "signal"));
        const std::int32_t weight = ClassInt(&entry, "weight");
        if (!signal || weight < 1 || weight > ClassSignalWeightTotal || def.SignalWeights[static_cast<std::size_t>(*signal)] != 0)
            return record.Id + " has a signal that is unknown, repeated or without a weight";
        def.SignalWeights[static_cast<std::size_t>(*signal)] = weight;
        weightSum += weight;
    }
    if (weightSum != ClassSignalWeightTotal)
        return record.Id + " has signal weights that do not sum to 10";

    const JsonValue* basic = ClassMember(data, "basic");
    def.Basic = {ClassText(basic, "id"),       ClassText(basic, "name"),       ClassText(basic, "text"),   ClassInt(basic, "chainTicks"),
                 ClassInt(basic, "chainDamage"), ClassInt(basic, "chainCharge"), ClassInt(basic, "reachMm")};
    const JsonValue* passive = ClassMember(data, "passive");
    def.Passive = {ClassText(passive, "id"), ClassText(passive, "name"), ClassText(passive, "text")};

    const std::vector<JsonValue>& skills = ClassItems(data, "skills");
    if (skills.size() != def.Skills.size())
        return record.Id + " needs exactly three signature skills";
    for (std::size_t i = 0; i < skills.size(); ++i)
    {
        def.Skills[i] = ClassReadSkill(skills[i]);
        if (def.Skills[i].Slot != static_cast<std::int32_t>(i) + 1)
            return record.Id + " has signature skills out of slot order";
    }
    for (const JsonValue& fourth : ClassItems(data, "branchSkills"))
        def.FourthSkills.push_back(ClassReadSkill(fourth));

    const std::vector<JsonValue>& branches = ClassItems(data, "branches");
    if (branches.size() != def.Roads.size())
        return record.Id + " needs exactly three roads to choose on";
    for (std::size_t r = 0; r < branches.size(); ++r)
    {
        const std::vector<JsonValue>& choices = ClassItems(&branches[r], "choices");
        if (choices.size() != ClassRoadChoices)
            return record.Id + " needs exactly two choices on each road";
        for (std::size_t c = 0; c < choices.size(); ++c)
            def.Roads[r][c] = {ClassText(&choices[c], "id"), ClassText(&choices[c], "name"), ClassText(&choices[c], "text"),
                               ClassText(&choices[c], "changes"), ClassText(&choices[c], "adds")};
    }
    return {};
}
} // namespace

std::string_view ClassFamilyId(ClassFamily family) noexcept
{
    const std::size_t index = static_cast<std::size_t>(family);
    return index < ClassFamilyIds.size() ? ClassFamilyIds[index] : std::string_view();
}

std::string_view ClassFamilyStitch(ClassFamily family) noexcept
{
    const std::size_t index = static_cast<std::size_t>(family);
    return index < ClassFamilyStitches.size() ? ClassFamilyStitches[index] : std::string_view();
}

std::optional<ClassFamily> ParseClassFamily(std::string_view id) noexcept
{
    for (std::size_t i = 0; i < ClassFamilyIds.size(); ++i)
    {
        if (ClassFamilyIds[i] == id)
            return static_cast<ClassFamily>(i);
    }
    return std::nullopt;
}

std::optional<std::size_t> AwakenedClassDef::FindChoice(std::size_t road, std::string_view branchId) const
{
    if (road >= Roads.size() || branchId.empty())
        return std::nullopt;
    for (std::size_t c = 0; c < ClassRoadChoices; ++c)
    {
        if (Roads[road][c].Id == branchId)
            return c;
    }
    return std::nullopt;
}

const AwakenedClassDef* AwakenedClassSet::Find(std::string_view id) const
{
    const auto found = std::lower_bound(Classes.begin(), Classes.end(), id,
                                        [](const AwakenedClassDef& def, std::string_view key) { return def.Id < key; });
    return found != Classes.end() && found->Id == id ? &*found : nullptr;
}

AwakenedClassLoad LoadAwakenedClasses(const ContentDb& content)
{
    AwakenedClassLoad load;
    for (const ContentRecord* record : content.OfType("awakened_class"))
    {
        AwakenedClassDef def;
        load.Error = ClassReadRecord(*record, def);
        if (!load.Error.empty())
        {
            load.Set.Classes.clear();
            return load;
        }
        load.Set.Classes.push_back(std::move(def));
    }
    if (load.Set.Classes.empty())
        load.Error = "there are no awakened classes in the content";
    std::sort(load.Set.Classes.begin(), load.Set.Classes.end(),
              [](const AwakenedClassDef& a, const AwakenedClassDef& b) { return a.Id < b.Id; });
    return load;
}

std::int64_t ClassSkillValuePerSecond(const AwakenedClassDef& def)
{
    std::int64_t value = 0;
    for (const ClassSkillDef& skill : def.Skills)
    {
        if (skill.CooldownTicks > 0)
            value += (std::int64_t{skill.Damage} + skill.Protection + skill.Control) * ClassTicksPerSecond / skill.CooldownTicks;
    }
    return value;
}

std::int64_t ClassChargeUsePerSecond(const AwakenedClassDef& def)
{
    std::int64_t value = 0;
    for (const ClassSkillDef& skill : def.Skills)
    {
        if (skill.CooldownTicks > 0)
            value += std::int64_t{skill.Charge} * ClassTicksPerSecond / skill.CooldownTicks;
    }
    return value;
}

std::int64_t ClassSoloBossMilliseconds(const AwakenedClassDef& def)
{
    if (def.Basic.ChainTicks <= 0)
        return 0;
    // Force a second, in thousandths of a combat unit, so that rounding stays far below a millisecond of the answer's use.
    std::int64_t force = std::int64_t{def.Basic.ChainDamage} * ClassTicksPerSecond * ClassStrikingPermille / def.Basic.ChainTicks;
    for (const ClassSkillDef& skill : def.Skills)
    {
        if (skill.CooldownTicks <= 0)
            return 0;
        const std::int64_t worth =
            std::int64_t{skill.Damage} * 1000 + (std::int64_t{skill.Protection} + skill.Control) * ClassReturnedForcePermille;
        force += worth * ClassTicksPerSecond * ClassCooldownUsePermille / (std::int64_t{1000} * skill.CooldownTicks);
    }
    if (force <= 0)
        return 0;
    return ClassBossResolve * 1'000'000'000 / (ClassBossBulkPermille * force);
}
} // namespace PerfectWorld
