#pragma once

#include "CharacterCreation.h"
#include "SchoolDirectory.h"

#include <array>
#include <cstdint>
#include <string>
#include <vector>

#ifndef PERFECTWORLDCORE_API
#define PERFECTWORLDCORE_API
#endif

namespace PerfectWorld
{
/**
 * Who a school admits (Docs/SCHOOLS.md section 3). A pure function of the traits chosen
 * in creation and one school's record: no dice, no hidden figure, the same answer every
 * time. An applicant has five figures and nothing else can be passed in.
 */

/** The parts of one figure, so the interface can show the sum without doing any arithmetic. */
struct SchoolFigurePart
{
    /** A creation trait ID, or empty for the base. */
    std::string_view TraitId;
    std::int32_t Rank = 0;
    std::int32_t PointsPerRank = 0;
    std::int32_t Points = 0;
};

struct SchoolFigure
{
    std::int32_t Value = 0;
    std::vector<SchoolFigurePart> Parts;
};

/** The openly derived figures of one character. */
struct SchoolFigures
{
    /** 0 to 100; 50 to 94 with today's traits. */
    SchoolFigure ClassXMarks;
    SchoolFigure Physical;
    SchoolFigure Technical;
    SchoolFigure Creative;
};

struct SchoolApplicant
{
    std::int32_t HouseholdRank = 0;
    std::int32_t Marks = 0;
    std::int32_t Physical = 0;
    std::int32_t Technical = 0;
    std::int32_t Creative = 0;
};

enum class SchoolDecision : std::uint8_t
{
    NotAdmitted,
    Admitted,
    /** Admitted on any free place, bursary or award. */
    AdmittedWithScholarship
};

enum class SchoolMeasure : std::uint8_t { Marks, Physical, Technical, Creative, MonthlyCost, HouseholdLimit };

/** Exactly one thing that stands between the applicant and a way in. */
struct SchoolShortfall
{
    SchoolMeasure Measure = SchoolMeasure::Marks;
    std::int32_t Have = 0;
    std::int32_t Need = 0;
    std::string Text;
};

struct SchoolRouteAnswer
{
    std::string RouteId;
    std::string RouteName;
    bool Award = false;
    std::int32_t MonthlyRupees = 0;
    /** Empty when this way is open. */
    std::vector<SchoolShortfall> Missing;
};

struct SchoolAdmission
{
    std::string InstitutionId;
    SchoolDecision Decision = SchoolDecision::NotAdmitted;
    /** The cheapest open way when admitted, else the nearest way. */
    std::string RouteId;
    std::string RouteName;
    /** What the household pays each month when admitted. */
    std::int32_t MonthlyRupees = 0;
    std::int32_t MonthlyBudgetRupees = 0;
    /** Budget less cost when admitted; never negative. */
    std::int32_t LeftEachMonthRupees = 0;
    /** The cost takes more than three quarters of what the household can set aside. */
    bool IsTight = false;
    /** Plain sentences, first the most important. */
    std::vector<std::string> Reasons;
    /** What the nearest way in lacks; empty when admitted. */
    std::vector<SchoolShortfall> Missing;
    /** Every way in, in record order. */
    std::vector<SchoolRouteAnswer> Routes;

    [[nodiscard]] bool IsAdmitted() const noexcept { return Decision != SchoolDecision::NotAdmitted; }
};

[[nodiscard]] PERFECTWORLDCORE_API std::string_view SchoolDecisionName(SchoolDecision decision) noexcept;
[[nodiscard]] PERFECTWORLDCORE_API std::string_view SchoolMeasureName(SchoolMeasure measure) noexcept;

[[nodiscard]] PERFECTWORLDCORE_API SchoolFigures DeriveSchoolFigures(const CharacterCreator& creator);
[[nodiscard]] PERFECTWORLDCORE_API SchoolApplicant MakeSchoolApplicant(const CharacterCreator& creator);

/** One school's answer. The household rank is clamped to 0..4. */
[[nodiscard]] PERFECTWORLDCORE_API SchoolAdmission AssessSchoolAdmission(const SchoolCatalogue& schools, const SchoolProfile& school,
                                                                         const SchoolApplicant& applicant);
/** Every school's answer, in list order. */
[[nodiscard]] PERFECTWORLDCORE_API std::vector<SchoolAdmission> AssessAllSchools(const SchoolCatalogue& schools,
                                                                                 const SchoolApplicant& applicant);

/**
 * Chooses a school for the draft. Refused with the school's own reasons when it does not
 * admit the character as they stand now, and when life has begun. Traits can change after
 * this, so CharacterCreator::StartLife(schools) asks again.
 */
[[nodiscard]] PERFECTWORLDCORE_API OperationResult ChooseSchool(CharacterCreator& creator, const SchoolCatalogue& schools,
                                                                std::string_view institutionId);
} // namespace PerfectWorld
