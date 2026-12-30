#pragma once

#include "Awakening.h"
#include "AwakenedProgression.h"
#include "ContentRegistry.h"

#include <array>
#include <cstddef>
#include <cstdint>
#include <optional>
#include <string>
#include <string_view>
#include <vector>

#ifndef PERFECTWORLDCORE_API
#define PERFECTWORLDCORE_API
#endif

namespace PerfectWorld
{
/**
 * The classes as data (order SP-5; Docs/CLASSES_AND_STATUS.md sections 2 and 7).
 *
 * One file per class under Data/Content/awakened_class, read by one loader and
 * checked by the one content validator (ContentAwakenedClassSchemas.cpp). The
 * numbers are those of Tools/Classes/class_growth_check.py; the test
 * PerfectWorldClassProgressTests compares every one of them with a table that
 * script writes.
 *
 * Units: ticks are 20 ms, distances millimetres, charge, stamina, damage,
 * protection and control the combat rules' units (thousands in the document).
 *
 * Nothing reads this in a saved game yet.
 *
 * NOT DESIGNED YET, so not in the data, never invented here: the numbers of the
 * fourth skills of 23 classes (Bastukar's two are in `branchSkills`), the shape,
 * attribute and Tattva of a single skill, and the machine form of a passive.
 */

constexpr std::size_t ClassStartingCount = 24;
constexpr std::size_t ClassFamilyCount = 6;
constexpr std::int32_t ClassFixedPointsPerLevel = 36;
constexpr std::int32_t ClassFreePointsPerLevel = 12;
constexpr std::int32_t ClassMinDimensionPoints = 4;
constexpr std::int32_t ClassMaxDimensionPoints = 8;
constexpr std::int32_t ClassSignalWeightTotal = 10;
constexpr std::size_t ClassSignatureSkills = 3;
/** The roads a player chooses on. The fourth and fifth open what was not taken on the second and third. */
constexpr std::size_t ClassChosenRoads = 3;
constexpr std::size_t ClassRoadCount = 5;
constexpr std::size_t ClassRoadChoices = 2;
constexpr std::int32_t ClassTicksPerSecond = 50;

/** Opens with this boss floor or, if it comes first, at this level reached in any way (CLASSES_AND_STATUS 2.3). */
struct ClassRoadGate
{
    std::int32_t BossFloor = 0;
    std::int32_t Level = 0;
};
constexpr std::array<ClassRoadGate, ClassRoadCount> ClassRoadGates = {{{10, 10}, {20, 30}, {30, 60}, {40, 80}, {60, 120}}};

// The paper budgets the validator holds every class to (CLASSES_AND_STATUS 2.4 and 2.4a).
constexpr std::int64_t ClassSkillValueMinPerSecond = 15'500;
constexpr std::int64_t ClassSkillValueMaxPerSecond = 18'500;
constexpr std::int64_t ClassChargeUseMinPerSecond = 3'000;
constexpr std::int64_t ClassChargeUseMaxPerSecond = 5'000;
constexpr std::int32_t ClassMinStartupTicks = 8;
constexpr std::int64_t ClassBossResolve = 300'000;
constexpr std::int64_t ClassBossBulkPermille = 80;
constexpr std::int64_t ClassStrikingPermille = 350;
constexpr std::int64_t ClassCooldownUsePermille = 700;
constexpr std::int64_t ClassReturnedForcePermille = 600;
constexpr std::int64_t ClassSoloMinMilliseconds = 150'000;
constexpr std::int64_t ClassSoloMaxMilliseconds = 300'000;
constexpr std::int64_t ClassSoloRatioPermille = 1'600;
constexpr std::int64_t ClassBasicRatioPermille = 1'150;

/** The six families, in document order. They have no rank. */
enum class ClassFamily : std::uint8_t
{
    Karigar = 0,
    Rakshi,
    Arogya,
    Pathik,
    Vidya,
    Sabha
};

/** "class_family.karigar" ... Empty for a bad value. */
[[nodiscard]] PERFECTWORLDCORE_API std::string_view ClassFamilyId(ClassFamily family) noexcept;
/** The family's edge stitch in the status window: "cross", "straight", "chain", "zigzag", "dots", "loops". */
[[nodiscard]] PERFECTWORLDCORE_API std::string_view ClassFamilyStitch(ClassFamily family) noexcept;
[[nodiscard]] PERFECTWORLDCORE_API std::optional<ClassFamily> ParseClassFamily(std::string_view id) noexcept;

struct ClassSkillDef
{
    std::string Id;
    std::string Name;
    std::string Text;
    /** 1..3 for the signature skills, 4 for a fourth skill. */
    std::int32_t Slot = 0;
    std::int32_t Charge = 0;
    std::int32_t Stamina = 0;
    std::int32_t CooldownTicks = 0;
    std::int32_t StartupTicks = 0;
    std::int32_t ActiveTicks = 0;
    std::int32_t RecoveryTicks = 0;
    std::int32_t ReachMm = 0;
    std::int32_t Damage = 0;
    std::int32_t Protection = 0;
    std::int32_t Control = 0;
};

struct ClassBasicDef
{
    std::string Id;
    std::string Name;
    std::string Text;
    std::int32_t ChainTicks = 0;
    std::int32_t ChainDamage = 0;
    std::int32_t ChainCharge = 0;
    std::int32_t ReachMm = 0;
};

struct ClassPassiveDef
{
    std::string Id;
    std::string Name;
    std::string Text;
};

/** One of the two choices of a road. It changes a signature skill or adds a fourth skill, never both. */
struct ClassBranchDef
{
    std::string Id;
    std::string Name;
    std::string Text;
    std::string ChangesSkillId;
    std::string AddsSkillId;
};

struct AwakenedClassDef
{
    std::string Id;
    std::string Name;
    std::string Meaning;
    ClassFamily Family = ClassFamily::Karigar;
    /** The first counts twice in the offer. */
    std::array<Tattva, 2> Tattvas{};
    std::string ToolText;
    /** In PowerDimension order; sums to ClassFixedPointsPerLevel. */
    std::array<std::int32_t, PowerDimensionCount> PointsPerLevel{};
    /** In AwakeningSignal order; sums to ClassSignalWeightTotal. */
    std::array<std::int32_t, AwakeningSignalCount> SignalWeights{};
    ClassBasicDef Basic;
    ClassPassiveDef Passive;
    std::array<ClassSkillDef, ClassSignatureSkills> Skills;
    std::array<std::array<ClassBranchDef, ClassRoadChoices>, ClassChosenRoads> Roads;
    /** The fourth skills whose numbers exist. Empty for a class that still waits for them. */
    std::vector<ClassSkillDef> FourthSkills;
    std::string WorksText;
    std::string FirstAct;

    /** 0 or 1, or nothing when the ID is not a choice of that road (0..2). */
    [[nodiscard]] PERFECTWORLDCORE_API std::optional<std::size_t> FindChoice(std::size_t road, std::string_view branchId) const;
};

struct AwakenedClassSet
{
    /** Ascending by Id. */
    std::vector<AwakenedClassDef> Classes;

    [[nodiscard]] PERFECTWORLDCORE_API const AwakenedClassDef* Find(std::string_view id) const;
};

struct AwakenedClassLoad
{
    /** Empty on success; otherwise why no classes could be read. */
    std::string Error;
    AwakenedClassSet Set;

    [[nodiscard]] bool Ok() const { return Error.empty(); }
};

/** Reads the awakened_class records of validated content. A refusal returns no classes. */
[[nodiscard]] PERFECTWORLDCORE_API AwakenedClassLoad LoadAwakenedClasses(const ContentDb& content);

/** Damage, protection and control of the three signature skills, each divided by its cooldown, a second. */
[[nodiscard]] PERFECTWORLDCORE_API std::int64_t ClassSkillValuePerSecond(const AwakenedClassDef& def);
/** Charge the three signature skills use a second when nothing waits. */
[[nodiscard]] PERFECTWORLDCORE_API std::int64_t ClassChargeUsePerSecond(const AwakenedClassDef& def);
/** Paper time for one climber at an even level to beat a three-phase boss (CLASSES_AND_STATUS 2.4a). Zero for bad data. */
[[nodiscard]] PERFECTWORLDCORE_API std::int64_t ClassSoloBossMilliseconds(const AwakenedClassDef& def);
} // namespace PerfectWorld
