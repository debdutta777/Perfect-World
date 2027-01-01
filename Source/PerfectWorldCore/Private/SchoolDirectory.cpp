#include "SchoolDirectory.h"

#include "ContentSchemaBuilders.h"

#include <algorithm>
#include <map>
#include <set>
#include <utility>

namespace PerfectWorld
{
namespace
{
/** Institutions whose own campus can be walked in Unreal. See ResolveSchoolSite. */
constexpr std::string_view SchoolSitesBuilt[] = {DefaultSchoolInstitutionId};
/** Campuses that stand as places of their own (Tools/Art/unreal/campus_level.py), walked and tested. No lessons, clock or quests there yet. */
constexpr std::string_view SchoolSitesToVisit[] = {"institution.lalkuthi_government", "institution.rajhansa_house"};

constexpr std::string_view DirStage = "stage.higher_secondary";
constexpr std::size_t DirMaxListItems = 6;

const std::string& DirText(const JsonValue& data, std::string_view name)
{
    static const std::string empty;
    const JsonValue* value = data.Find(name);
    return value != nullptr && value->IsString() ? value->String : empty;
}

std::int32_t DirInt(const JsonValue& data, std::string_view name, std::int32_t fallback = 0)
{
    const JsonValue* value = data.Find(name);
    return value != nullptr && value->Integer ? static_cast<std::int32_t>(*value->Integer) : fallback;
}

std::vector<std::string> DirList(const JsonValue& data, std::string_view name)
{
    std::vector<std::string> out;
    if (const JsonValue* value = data.Find(name); value != nullptr && value->IsArray())
        for (const JsonValue& item : value->Array)
            if (item.IsString()) out.push_back(item.String);
    return out;
}

bool DirColour(const std::string& text)
{
    return text.size() == 6 && std::all_of(text.begin(), text.end(), [](char c) { return (c >= '0' && c <= '9') || (c >= 'A' && c <= 'F'); });
}

SchoolProfile DirParse(const ContentRecord& record, const ContentDb& db)
{
    const JsonValue& data = record.Data;
    SchoolProfile p;
    p.Id = record.Id;
    p.InstitutionId = DirText(data, "institution");
    if (const ContentRecord* institution = db.Find(p.InstitutionId))
    {
        p.Name = DirText(institution->Data, "name");
        p.SchoolTypeId = DirText(institution->Data, "schoolType");
    }
    p.Order = DirInt(data, "order");
    p.Area = DirText(data, "area");
    p.Character = DirText(data, "character");
    p.Strengths = DirList(data, "strengths");
    p.Drawbacks = DirList(data, "drawbacks");
    p.Clubs = DirList(data, "clubs");
    p.Opportunity = DirText(data, "opportunity");
    p.OpportunityElsewhere = DirText(data, "opportunityElsewhere");
    p.FoundedYear = DirInt(data, "founded");
    p.Upkeep = DirText(data, "upkeep");
    p.Pupils = DirInt(data, "pupils");
    p.ClassSize = DirInt(data, "classSize");
    p.FeePayingPercent = DirInt(data, "feePayingPercent");
    p.MonthlyFeeRupees = DirInt(data, "monthlyFeeRupees");
    if (const JsonValue* uniform = data.Find("uniform"))
        p.Uniform = {DirText(*uniform, "description"), DirText(*uniform, "main"), DirText(*uniform, "second")};
    if (const JsonValue* daily = data.Find("daily"))
        p.Daily = {DirInt(*daily, "travelMinutes"), DirText(*daily, "travelBy"), DirInt(*daily, "laboratoryWaitMinutes"),
                   DirInt(*daily, "libraryWaitMinutes"), DirInt(*daily, "sportsWaitMinutes"), DirInt(*daily, "homeworkMinutes"),
                   DirText(*daily, "pressure")};
    if (const JsonValue* routes = data.Find("routes"); routes != nullptr && routes->IsArray())
        for (const JsonValue& item : routes->Array)
        {
            SchoolEntryRoute route;
            route.Id = DirText(item, "id");
            route.Name = DirText(item, "name");
            const JsonValue* award = item.Find("award");
            route.Award = award != nullptr && award->Bool;
            route.MonthlyRupees = DirInt(item, "monthlyRupees");
            route.MaxHouseholdRank = DirInt(item, "maxHouseholdRank", SchoolAnyHouseholdRank);
            route.Bars = {DirInt(item, "minMarks"), DirInt(item, "minPhysical"), DirInt(item, "minTechnical"), DirInt(item, "minCreative")};
            route.Places = DirText(item, "places");
            p.Routes.push_back(std::move(route));
        }
    p.TimetableFrom = DirText(data, "timetableFrom");
    return p;
}

/** The five monthly budgets, or a problem. */
std::string DirBudgets(const ContentDb& db, std::array<std::int32_t, SchoolHouseholdRankCount>& out)
{
    std::set<std::int32_t> seen;
    for (const ContentRecord* stratum : db.OfType("stratum"))
    {
        const std::int32_t rank = DirInt(stratum->Data, "householdResourcesRank", -1);
        const JsonValue* budget = stratum->Data.Find("monthlySchoolBudgetRupees");
        if (rank < 0 || rank > SchoolAnyHouseholdRank || budget == nullptr || !budget->Integer) continue;
        out[static_cast<std::size_t>(rank)] = static_cast<std::int32_t>(*budget->Integer);
        seen.insert(rank);
    }
    if (seen.size() != SchoolHouseholdRankCount)
        return "every household rank from 0 to 4 needs a stratum with monthlySchoolBudgetRupees";
    if (!std::is_sorted(out.begin(), out.end()))
        return "monthlySchoolBudgetRupees must not fall as the household rank rises";
    return {};
}

void DirCheckRoutes(const SchoolProfile& p, std::vector<std::string>& problems)
{
    std::set<std::string> ids;
    const SchoolEntryRoute* ordinary = nullptr;
    for (const SchoolEntryRoute& route : p.Routes)
    {
        if (!ids.insert(route.Id).second) problems.push_back("two ways in are called " + route.Id);
        if (!route.Award && ordinary == nullptr) ordinary = &route;
        if (!route.Award && (route.MonthlyRupees != p.MonthlyFeeRupees || route.MaxHouseholdRank != SchoolAnyHouseholdRank))
            problems.push_back("way in " + route.Id + " has no award, so it costs the ordinary fee and is open to every household");
        if (route.Award && route.MonthlyRupees >= p.MonthlyFeeRupees)
            problems.push_back("award " + route.Id + " must cost less than the ordinary fee");
        if (route.Places.empty()) problems.push_back("way in " + route.Id + " must say how rare its places are");
    }
    if (ordinary == nullptr) problems.push_back("a school needs an ordinary way in");
}
} // namespace

const SchoolProfile* SchoolCatalogue::Find(std::string_view institutionId) const noexcept
{
    for (const SchoolProfile& school : Schools)
        if (school.InstitutionId == institutionId) return &school;
    return nullptr;
}

std::vector<std::string> ValidateSchoolProfile(const SchoolProfile& p)
{
    std::vector<std::string> problems;
    if (!IsSelectableSchool(p.InstitutionId)) problems.push_back(p.InstitutionId + " is not one of the selectable schools");
    for (const auto& [name, list] : {std::pair{"strengths", &p.Strengths}, std::pair{"drawbacks", &p.Drawbacks}, std::pair{"clubs", &p.Clubs}})
        if (list->empty() || list->size() > DirMaxListItems) problems.push_back(std::string(name) + " needs one to six entries");
    if (!DirColour(p.Uniform.MainColour) || !DirColour(p.Uniform.SecondColour)) problems.push_back("uniform colours are written RRGGBB in capitals");
    if (p.Uniform.MainColour == p.Uniform.SecondColour) problems.push_back("the uniform needs two different colours");
    if (p.Routes.empty()) problems.push_back("a school needs a way in");
    DirCheckRoutes(p, problems);
    return problems;
}

SchoolCatalogueResult LoadSchoolCatalogue(const ContentDb& content)
{
    SchoolCatalogueResult result;
    for (const ContentRecord* record : content.OfType("school_profile"))
    {
        SchoolProfile profile = DirParse(*record, content);
        if (const std::vector<std::string> problems = ValidateSchoolProfile(profile); !problems.empty())
        {
            result.Catalogue = {};
            result.Error = record->Id + ": " + problems.front();
            return result;
        }
        result.Catalogue.Schools.push_back(std::move(profile));
    }
    if (result.Catalogue.Schools.empty()) { result.Error = "there are no school profiles"; return result; }
    result.Error = DirBudgets(content, result.Catalogue.MonthlyBudgetRupees);
    if (!result.Error.empty()) { result.Catalogue = {}; return result; }
    std::sort(result.Catalogue.Schools.begin(), result.Catalogue.Schools.end(),
              [](const SchoolProfile& a, const SchoolProfile& b) { return a.Order != b.Order ? a.Order < b.Order : a.InstitutionId < b.InstitutionId; });
    return result;
}

SchoolTimetable ResolveSchoolTimetable(const SchoolCatalogue& schools, const BellScheduleSet& bells, const SchoolCalendarSet& calendars,
                                       std::string_view institutionId, std::string_view stream)
{
    SchoolTimetable out;
    const SchoolProfile* school = schools.Find(institutionId);
    if (school == nullptr) { out.Error = "unknown school " + std::string(institutionId); return out; }
    out.SharedFrom = school->TimetableFrom;
    out.IsShared = school->TimetableFrom != institutionId;
    out.Bells = bells.Find(school->TimetableFrom, stream);
    if (out.Bells == nullptr) { out.Error = "no bell schedule from " + school->TimetableFrom + " for the stream " + std::string(stream); return out; }
    out.Calendar = calendars.Find(out.Bells->InstitutionId, out.Bells->StageId);
    if (out.Calendar == nullptr) out.Error = "no calendar from " + school->TimetableFrom;
    return out;
}

SchoolSite ResolveSchoolSite(std::string_view institutionId) noexcept
{
    for (const std::string_view built : SchoolSitesBuilt)
        if (built == institutionId) return {built, true};
    return {DefaultSchoolInstitutionId, false, std::ranges::find(SchoolSitesToVisit, institutionId) != std::ranges::end(SchoolSitesToVisit)};
}

std::int32_t SchoolDailyMinutesOutsideClass(const SchoolProfile& profile) noexcept
{
    return 2 * profile.Daily.TravelMinutes + profile.Daily.HomeworkMinutes;
}

namespace ContentSchema
{
using namespace Build;

namespace
{
const TypeSchema& DirRouteSchema()
{
    static const TypeSchema s{"school_route", "", {
        Str("id", true), Str("name", true), Flag("award", true), Int("monthlyRupees", true, 0, 1'000'000),
        Int("maxHouseholdRank", false, 0, 4), Int("minMarks", false, 1, 100), Int("minPhysical", false, 1, 100),
        Int("minTechnical", false, 1, 100), Int("minCreative", false, 1, 100), Str("places", true)}};
    return s;
}

const TypeSchema& DirDailySchema()
{
    static const TypeSchema s{"school_daily", "", {
        Int("travelMinutes", true, 1, 120), Str("travelBy", true), Int("laboratoryWaitMinutes", true, 0, 60),
        Int("libraryWaitMinutes", true, 0, 60), Int("sportsWaitMinutes", true, 0, 60), Int("homeworkMinutes", true, 0, 240),
        OneOf("pressure", true, {"low", "steady", "high", "very_high"})}};
    return s;
}

const TypeSchema& DirUniformSchema()
{
    static const TypeSchema s{"school_uniform", "", {Str("description", true), Str("main", true), Str("second", true)}};
    return s;
}

bool DirOffersStage(const ContentRecord& institution)
{
    for (const std::string& stage : DirList(institution.Data, "stages"))
        if (stage == DirStage) return true;
    return false;
}
} // namespace

const TypeSchema& SchoolProfileSchema()
{
    static const TypeSchema s{"school_profile", "school_profile.", Base({
        Ref("institution", true, "institution"), Int("order", true, 1, static_cast<std::int64_t>(SelectableSchoolCount)), Str("area", true),
        Str("character", true), Strs("strengths", true), Strs("drawbacks", true), Strs("clubs", true), Str("opportunity", true),
        Str("opportunityElsewhere", true), Int("founded", true, 1800, 2042), OneOf("upkeep", true, {"fair", "good", "excellent"}),
        Int("pupils", true, 100, 10'000), Int("classSize", true, 10, 60), Int("feePayingPercent", true, 0, 100),
        Int("monthlyFeeRupees", true, 0, 1'000'000), Obj("uniform", true, &DirUniformSchema(), false),
        Obj("daily", true, &DirDailySchema(), false), Obj("routes", true, &DirRouteSchema(), true),
        Ref("timetableFrom", true, "institution")})};
    return s;
}

void ValidateSchoolProfileSemantics(const ContentDb& db, std::vector<ContentIssue>& issues)
{
    const std::vector<const ContentRecord*> records = db.OfType("school_profile");
    if (records.empty()) return; // small fixture sets carry no schools
    std::array<std::int32_t, SchoolHouseholdRankCount> budgets{};
    const std::string budgetProblem = DirBudgets(db, budgets);
    if (!budgetProblem.empty()) issues.push_back({records.front()->File, records.front()->Id, budgetProblem});

    const BellScheduleResult bells = LoadBellSchedules(db);
    const SchoolCalendarResult calendars = LoadSchoolCalendars(db);
    std::map<std::string, SchoolProfile> bySchool;
    std::set<std::int32_t> orders;
    for (const ContentRecord* record : records)
    {
        const auto issue = [&](std::string message) { issues.push_back({record->File, record->Id, std::move(message)}); };
        SchoolProfile p = DirParse(*record, db);
        for (std::string& problem : ValidateSchoolProfile(p)) issue(std::move(problem));
        if (!orders.insert(p.Order).second) issue("two schools share the list position " + std::to_string(p.Order));
        if (const ContentRecord* institution = db.Find(p.InstitutionId))
        {
            const JsonValue* dungeon = institution->Data.Find("tutorialDungeon");
            if (DirText(institution->Data, "kind") != "school" || !DirOffersStage(*institution)) issue(p.InstitutionId + " is not a school with Classes XI and XII");
            if (dungeon == nullptr || !dungeon->Bool) issue(p.InstitutionId + " must run the same tutorial dungeon as every school");
        }
        for (const char* stream : {"science", "commerce", "humanities"})
        {
            const BellSchedule* bell = bells.Ok() ? bells.Set.Find(p.TimetableFrom, stream) : nullptr;
            if (bell == nullptr || !calendars.Ok() || calendars.Set.Find(bell->InstitutionId, bell->StageId) == nullptr)
                issue("timetableFrom " + p.TimetableFrom + " has no " + stream + " timetable and calendar");
        }
        const std::string school = p.InstitutionId;
        if (!bySchool.emplace(school, std::move(p)).second) issue("a second profile for " + school);
    }
    for (const auto& [id, p] : bySchool)
        if (const auto source = bySchool.find(p.TimetableFrom); source == bySchool.end() || source->second.TimetableFrom != p.TimetableFrom)
            issues.push_back({records.front()->File, p.Id, "timetableFrom must name a school that keeps its own timetable"});
    for (const std::string_view id : SelectableSchools())
        if (bySchool.count(std::string(id)) == 0)
            issues.push_back({records.front()->File, std::string(id), "the selectable school " + std::string(id) + " has no profile"});
    // Nobody is ever without a school: at every household rank one place asks for no figure at all.
    for (std::size_t rank = 0; budgetProblem.empty() && rank < budgets.size(); ++rank)
    {
        const bool open = std::any_of(bySchool.begin(), bySchool.end(), [&](const auto& entry) {
            return std::any_of(entry.second.Routes.begin(), entry.second.Routes.end(), [&](const SchoolEntryRoute& route) {
                return route.Bars == SchoolEntryBars{} && route.MonthlyRupees <= budgets[rank] && route.MaxHouseholdRank >= static_cast<std::int32_t>(rank);
            });
        });
        if (!open) issues.push_back({records.front()->File, "school_profile", "no school is open to every student at household rank " + std::to_string(rank)});
    }
}
} // namespace ContentSchema
} // namespace PerfectWorld
