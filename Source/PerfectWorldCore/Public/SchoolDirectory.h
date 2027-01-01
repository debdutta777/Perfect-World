#pragma once

#include "Attendance.h"
#include "ContentRegistry.h"
#include "CreationIdentity.h"
#include "SchoolCalendar.h"

#include <array>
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
 * The schools a player can choose (Docs/SCHOOLS.md). One `school_profile` record per
 * school in Data/Content/school_profile, one per ID in SelectableSchools()
 * (CreationIdentity.h). The records hold what a school is, what it costs, who it
 * admits and what it changes in daily life. The admission rule is SchoolAdmissions.h
 * and the grounds are CampusPlan.h.
 *
 * What a record cannot say, by design: there is no field for a stat, experience or
 * class bonus, for the practice hall or the tutorial dungeon (equal in every school),
 * or for religion, language or family background. The content validator refuses
 * unknown fields, so none of these can be added in data.
 */

/** Household Resources ranks 0 to 4. */
constexpr std::size_t SchoolHouseholdRankCount = 5;
/** No limit on the household rank that may use a way in. */
constexpr std::int32_t SchoolAnyHouseholdRank = 4;

/** The smallest figures an applicant needs. Zero means the school does not look at it. */
struct SchoolEntryBars
{
    std::int32_t Marks = 0;
    std::int32_t Physical = 0;
    std::int32_t Technical = 0;
    std::int32_t Creative = 0;

    friend bool operator==(const SchoolEntryBars&, const SchoolEntryBars&) = default;
};

/** One way into a school. An award is any free place, bursary or scholarship. */
struct SchoolEntryRoute
{
    std::string Id;
    std::string Name;
    bool Award = false;
    /** The whole monthly cost to the household on this way in. */
    std::int32_t MonthlyRupees = 0;
    /** Need-tested: only households at or below this rank may use it. */
    std::int32_t MaxHouseholdRank = SchoolAnyHouseholdRank;
    SchoolEntryBars Bars;
    /** How rare the place is, in words. The rules never roll for it. */
    std::string Places;
};

/** What the school changes on an ordinary day. Time and friction only. */
struct SchoolDailyLife
{
    std::int32_t TravelMinutes = 0;
    std::string TravelBy;
    std::int32_t LaboratoryWaitMinutes = 0;
    std::int32_t LibraryWaitMinutes = 0;
    std::int32_t SportsWaitMinutes = 0;
    std::int32_t HomeworkMinutes = 0;
    /** "low", "steady", "high" or "very_high". */
    std::string Pressure;
};

struct SchoolUniform
{
    std::string Description;
    /** "RRGGBB" main and second colours. */
    std::string MainColour;
    std::string SecondColour;
};

struct SchoolProfile
{
    std::string Id;
    std::string InstitutionId;
    /** From the institution record. */
    std::string Name;
    std::string SchoolTypeId;
    /** Position in lists, 1 upwards. It is not a ranking. */
    std::int32_t Order = 0;
    std::string Area;
    std::string Character;
    std::vector<std::string> Strengths;
    std::vector<std::string> Drawbacks;
    std::vector<std::string> Clubs;
    /** One recurring thing this school offers, and where any other student finds an equal. Planned, not playable yet. */
    std::string Opportunity;
    std::string OpportunityElsewhere;
    std::int32_t FoundedYear = 0;
    /** "fair", "good" or "excellent". */
    std::string Upkeep;
    std::int32_t Pupils = 0;
    std::int32_t ClassSize = 0;
    /** Of the pupils, how many pay the ordinary fee. Describes the crowd; it never affects an answer. */
    std::int32_t FeePayingPercent = 0;
    /** The ordinary monthly cost with no award. */
    std::int32_t MonthlyFeeRupees = 0;
    SchoolUniform Uniform;
    SchoolDailyLife Daily;
    std::vector<SchoolEntryRoute> Routes;
    /** The institution whose bell schedules and calendar this school keeps (itself or another school). */
    std::string TimetableFrom;
};

struct SchoolCatalogue
{
    /** In list order. */
    std::vector<SchoolProfile> Schools;
    /** What a household can set aside for school each month, by Household Resources rank. */
    std::array<std::int32_t, SchoolHouseholdRankCount> MonthlyBudgetRupees{};

    [[nodiscard]] PERFECTWORLDCORE_API const SchoolProfile* Find(std::string_view institutionId) const noexcept;
};

struct SchoolCatalogueResult
{
    std::string Error;
    SchoolCatalogue Catalogue;
    [[nodiscard]] bool Ok() const noexcept { return Error.empty(); }
};

/** Reads and checks every school profile. Refuses the whole set when one is wrong; an empty set is an error too. */
[[nodiscard]] PERFECTWORLDCORE_API SchoolCatalogueResult LoadSchoolCatalogue(const ContentDb& content);

/** Every rule one parsed profile must meet on its own; empty when valid. The cross-record rules are in the content validator. */
[[nodiscard]] PERFECTWORLDCORE_API std::vector<std::string> ValidateSchoolProfile(const SchoolProfile& profile);

// ---- Timetable -----------------------------------------------------------------

/**
 * The bell schedule and calendar of one school and stream. All twelve schools keep one
 * common timetable today, held once as the Nabapara records, so SharedFrom names
 * that school. Both pointers borrow from the sets passed in. A school that later gets
 * its own records only changes "timetableFrom" in its profile.
 */
struct SchoolTimetable
{
    const BellSchedule* Bells = nullptr;
    const SchoolCalendar* Calendar = nullptr;
    std::string SharedFrom;
    bool IsShared = false;
    std::string Error;
    [[nodiscard]] bool Ok() const noexcept { return Error.empty() && Bells != nullptr && Calendar != nullptr; }
};

[[nodiscard]] PERFECTWORLDCORE_API SchoolTimetable ResolveSchoolTimetable(const SchoolCatalogue& schools, const BellScheduleSet& bells,
                                                                          const SchoolCalendarSet& calendars,
                                                                          std::string_view institutionId, std::string_view stream);

// ---- Where a school is played --------------------------------------------------

/**
 * THE ONE PLACE that stands a school in for another. A chosen school is a real choice in
 * the rules, but until its campus is built in Unreal its days are played at the
 * Nabapara site (its gate, rooms, crowd and doors). Ask this function where to play;
 * never compare with NeighbourhoodSchoolInstitutionId to decide which school the player
 * attends. When a campus opens, add its ID to SchoolSitesBuilt in SchoolDirectory.cpp.
 */
struct SchoolSite
{
    std::string_view SiteInstitutionId;
    /** False while the Nabapara site stands in. The interface must say so. */
    bool IsOwnCampus = false;
    /** The campus stands and can be walked from the schools start file, though school days are not played there yet. */
    bool CanVisit = false;
};

[[nodiscard]] PERFECTWORLDCORE_API SchoolSite ResolveSchoolSite(std::string_view institutionId) noexcept;

// ---- Daily life ----------------------------------------------------------------

/** Minutes of travel both ways plus homework: the evening a school takes on an ordinary day. Not charged by the day rules yet. */
[[nodiscard]] PERFECTWORLDCORE_API std::int32_t SchoolDailyMinutesOutsideClass(const SchoolProfile& profile) noexcept;
} // namespace PerfectWorld
