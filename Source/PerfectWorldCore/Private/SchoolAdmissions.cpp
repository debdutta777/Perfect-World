#include "SchoolAdmissions.h"

#include <algorithm>
#include <initializer_list>
#include <utility>

namespace PerfectWorld
{
namespace
{
struct AdmissionWeight
{
    std::string_view TraitId;
    std::int32_t PointsPerRank;
};

// Docs/SCHOOLS.md section 3. Change the document and the tests together with these.
constexpr std::int32_t AdmissionMarksBase = 50;
constexpr std::int32_t AdmissionTrialBase = 40;
constexpr std::int32_t AdmissionTightPercent = 75;

SchoolFigure AdmissionFigure(const CharacterCreator& creator, std::int32_t base, std::initializer_list<AdmissionWeight> weights)
{
    SchoolFigure figure;
    figure.Value = base;
    figure.Parts.push_back({{}, 0, 0, base});
    for (const AdmissionWeight& weight : weights)
    {
        const std::int32_t rank = std::clamp(creator.GetTraitRank(weight.TraitId), 0, MaxRank);
        figure.Parts.push_back({weight.TraitId, rank, weight.PointsPerRank, rank * weight.PointsPerRank});
        figure.Value += rank * weight.PointsPerRank;
    }
    return figure;
}

void AdmissionCheckBar(std::vector<SchoolShortfall>& missing, SchoolMeasure measure, const char* label, std::int32_t have, std::int32_t need)
{
    if (have < need)
        missing.push_back({measure, have, need,
                           std::string(label) + ": you have " + std::to_string(have) + ", this place needs " + std::to_string(need) + "."});
}

SchoolRouteAnswer AdmissionTryRoute(const SchoolEntryRoute& route, const SchoolApplicant& who, std::int32_t budget)
{
    SchoolRouteAnswer answer{route.Id, route.Name, route.Award, route.MonthlyRupees, {}};
    AdmissionCheckBar(answer.Missing, SchoolMeasure::Marks, "Class X marks", who.Marks, route.Bars.Marks);
    AdmissionCheckBar(answer.Missing, SchoolMeasure::Physical, "Physical trial", who.Physical, route.Bars.Physical);
    AdmissionCheckBar(answer.Missing, SchoolMeasure::Technical, "Technical trial", who.Technical, route.Bars.Technical);
    AdmissionCheckBar(answer.Missing, SchoolMeasure::Creative, "Arts trial", who.Creative, route.Bars.Creative);
    if (who.HouseholdRank > route.MaxHouseholdRank)
        answer.Missing.push_back({SchoolMeasure::HouseholdLimit, who.HouseholdRank, route.MaxHouseholdRank,
                                  "This place is kept for households with less money."});
    if (route.MonthlyRupees > budget)
        answer.Missing.push_back({SchoolMeasure::MonthlyCost, budget, route.MonthlyRupees,
                                  "Cost: " + std::to_string(route.MonthlyRupees) + " rupees a month; the household can set aside " +
                                      std::to_string(budget) + "."});
    return answer;
}

/**
 * How far a closed way is, in points of effort. Points on a bar can be earned, so they come first; a
 * cost or a household limit cannot be closed by the student and weighs more than any gap in points.
 */
std::int64_t AdmissionDistance(const SchoolRouteAnswer& answer)
{
    std::int64_t distance = 0;
    for (const SchoolShortfall& gap : answer.Missing)
    {
        if (gap.Measure == SchoolMeasure::MonthlyCost)
            distance += 100'000 + (gap.Need - gap.Have);
        else if (gap.Measure == SchoolMeasure::HouseholdLimit)
            distance += 1'000'000;
        else
            distance += gap.Need - gap.Have;
    }
    return distance;
}
} // namespace

std::string_view SchoolDecisionName(SchoolDecision decision) noexcept
{
    switch (decision)
    {
    case SchoolDecision::NotAdmitted: return "not_admitted";
    case SchoolDecision::Admitted: return "admitted";
    case SchoolDecision::AdmittedWithScholarship: return "admitted_with_scholarship";
    }
    return {};
}

std::string_view SchoolMeasureName(SchoolMeasure measure) noexcept
{
    switch (measure)
    {
    case SchoolMeasure::Marks: return "marks";
    case SchoolMeasure::Physical: return "physical";
    case SchoolMeasure::Technical: return "technical";
    case SchoolMeasure::Creative: return "creative";
    case SchoolMeasure::MonthlyCost: return "monthly_cost";
    case SchoolMeasure::HouseholdLimit: return "household_limit";
    }
    return {};
}

SchoolFigures DeriveSchoolFigures(const CharacterCreator& creator)
{
    SchoolFigures figures;
    figures.ClassXMarks = AdmissionFigure(creator, AdmissionMarksBase,
                                          {{"academic_foundation", 6}, {"learning_discipline", 3}, {"analytical_reasoning", 2}});
    figures.Physical = AdmissionFigure(creator, AdmissionTrialBase,
                                       {{"athletic_aptitude", 5}, {"vitality", 4}, {"strength", 3}, {"agility", 3}});
    figures.Technical = AdmissionFigure(creator, AdmissionTrialBase, {{"technical_aptitude", 10}, {"practical_experience", 5}});
    figures.Creative = AdmissionFigure(creator, AdmissionTrialBase, {{"creative_aptitude", 15}});
    return figures;
}

SchoolApplicant MakeSchoolApplicant(const CharacterCreator& creator)
{
    const SchoolFigures figures = DeriveSchoolFigures(creator);
    return {std::clamp(creator.GetTraitRank(HouseholdResourcesTraitId), 0, MaxRank), figures.ClassXMarks.Value, figures.Physical.Value,
            figures.Technical.Value, figures.Creative.Value};
}

SchoolAdmission AssessSchoolAdmission(const SchoolCatalogue& schools, const SchoolProfile& school, const SchoolApplicant& applicant)
{
    SchoolApplicant who = applicant;
    who.HouseholdRank = std::clamp(who.HouseholdRank, 0, SchoolAnyHouseholdRank);
    SchoolAdmission result;
    result.InstitutionId = school.InstitutionId;
    result.MonthlyBudgetRupees = schools.MonthlyBudgetRupees[static_cast<std::size_t>(who.HouseholdRank)];

    // The cheapest open way wins; the earlier record wins a tie. With none open, the nearest one explains the refusal.
    const SchoolRouteAnswer* open = nullptr;
    const SchoolRouteAnswer* nearest = nullptr;
    result.Routes.reserve(school.Routes.size());
    for (const SchoolEntryRoute& route : school.Routes)
        result.Routes.push_back(AdmissionTryRoute(route, who, result.MonthlyBudgetRupees));
    for (const SchoolRouteAnswer& answer : result.Routes)
    {
        if (answer.Missing.empty() && (open == nullptr || answer.MonthlyRupees < open->MonthlyRupees))
            open = &answer;
        if (nearest == nullptr || AdmissionDistance(answer) < AdmissionDistance(*nearest))
            nearest = &answer;
    }
    const SchoolRouteAnswer* chosen = open != nullptr ? open : nearest;
    if (chosen == nullptr)
    {
        result.Reasons.push_back(school.Name + " has no way in.");
        return result;
    }
    result.RouteId = chosen->RouteId;
    result.RouteName = chosen->RouteName;
    if (open == nullptr)
    {
        result.Missing = chosen->Missing;
        result.Reasons.push_back(school.Name + " cannot offer a place now. The nearest way in is \"" + chosen->RouteName + "\".");
        for (const SchoolShortfall& gap : chosen->Missing)
            result.Reasons.push_back(gap.Text);
        return result;
    }
    result.Decision = open->Award ? SchoolDecision::AdmittedWithScholarship : SchoolDecision::Admitted;
    result.MonthlyRupees = open->MonthlyRupees;
    result.LeftEachMonthRupees = result.MonthlyBudgetRupees - result.MonthlyRupees;
    result.IsTight = result.MonthlyRupees > 0 &&
                     static_cast<std::int64_t>(result.MonthlyRupees) * 100 > static_cast<std::int64_t>(result.MonthlyBudgetRupees) * AdmissionTightPercent;
    result.Reasons.push_back(school.Name + " offers a place: \"" + open->RouteName + "\".");
    result.Reasons.push_back(result.MonthlyRupees == 0 ? std::string("It costs the household nothing.")
                                                       : "It costs " + std::to_string(result.MonthlyRupees) + " rupees a month of the " +
                                                             std::to_string(result.MonthlyBudgetRupees) + " the household can set aside.");
    if (result.IsTight)
        result.Reasons.push_back("That is most of the family's money for school.");
    return result;
}

std::vector<SchoolAdmission> AssessAllSchools(const SchoolCatalogue& schools, const SchoolApplicant& applicant)
{
    std::vector<SchoolAdmission> answers;
    answers.reserve(schools.Schools.size());
    for (const SchoolProfile& school : schools.Schools)
        answers.push_back(AssessSchoolAdmission(schools, school, applicant));
    return answers;
}

namespace
{
OperationResult AdmissionConfirm(const CharacterCreator& creator, const SchoolCatalogue& schools, std::string_view institutionId)
{
    const SchoolProfile* school = schools.Find(institutionId);
    if (school == nullptr)
        return OperationResult::Failure(CreationError::UnknownSchool, "Unknown school: " + std::string(institutionId));
    const SchoolAdmission answer = AssessSchoolAdmission(schools, *school, MakeSchoolApplicant(creator));
    if (answer.IsAdmitted())
        return OperationResult::Success();
    std::string message;
    for (const std::string& reason : answer.Reasons)
        message += (message.empty() ? "" : " ") + reason;
    return OperationResult::Failure(CreationError::SchoolNotAdmitted, std::move(message));
}
} // namespace

OperationResult ChooseSchool(CharacterCreator& creator, const SchoolCatalogue& schools, std::string_view institutionId)
{
    if (!creator.HasStarted())
    {
        if (OperationResult answer = AdmissionConfirm(creator, schools, institutionId); !answer)
            return answer;
    }
    return creator.SetSchoolInstitution(institutionId);
}

OperationResult CharacterCreator::StartLife(const SchoolCatalogue& schools)
{
    if (!HasStarted_)
    {
        if (OperationResult answer = AdmissionConfirm(*this, schools, School_.InstitutionId); !answer)
            return answer;
    }
    return BeginLife();
}
} // namespace PerfectWorld
