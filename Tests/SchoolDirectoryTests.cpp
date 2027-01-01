// The twelve schools (Docs/SCHOOLS.md): records, admission, creation, saves, the shared timetable and a first lesson
// lived as a student of each school.
#include "SchoolDirectory.h"
#include "CreationSaveSerialization.h"
#include "Doors.h"
#include "P2CTestSupport.h"
#include "SchoolAdmissions.h"
#include "WorldSave.h"

#include <functional>
#include <set>

using namespace PerfectWorld;

namespace
{
int SdChecks = 0;
void SdExpect(bool condition, const std::string& message)
{
    ++SdChecks;
    if (!condition) { std::cerr << "School failure: " << message << '\n'; std::exit(1); }
}

constexpr std::string_view SdLalkuthi = "institution.lalkuthi_government";
constexpr std::string_view SdRajhansa = "institution.rajhansa_house";

std::vector<ContentFile> SdFiles(const char* root)
{
    std::vector<ContentFile> files;
    for (const auto& entry : std::filesystem::recursive_directory_iterator(root))
    {
        if (!entry.is_regular_file() || entry.path().extension() != ".json") continue;
        std::ifstream in(entry.path(), std::ios::binary);
        std::ostringstream text;
        text << in.rdbuf();
        files.push_back({"/" + entry.path().lexically_relative(root).generic_string(), text.str()});
    }
    std::sort(files.begin(), files.end(), [](const ContentFile& a, const ContentFile& b) { return a.Path < b.Path; });
    return files;
}

SchoolAdmission SdAsk(const SchoolCatalogue& schools, std::string_view id, const SchoolApplicant& who)
{
    const SchoolProfile* school = schools.Find(id);
    SdExpect(school != nullptr, "school exists: " + std::string(id));
    return AssessSchoolAdmission(schools, *school, who);
}

int SdOpen(const SchoolCatalogue& schools, const SchoolApplicant& who, bool freeOnly = false)
{
    int open = 0;
    for (const SchoolAdmission& answer : AssessAllSchools(schools, who))
        open += answer.IsAdmitted() && (!freeOnly || answer.MonthlyRupees == 0) ? 1 : 0;
    return open;
}

void SdRecords(const SchoolCatalogue& schools)
{
    SdExpect(schools.Schools.size() == SelectableSchoolCount, "twelve schools");
    std::set<std::string> names, uniforms;
    int publicSchools = 0;
    for (std::size_t i = 0; i < schools.Schools.size(); ++i)
    {
        const SchoolProfile& s = schools.Schools[i];
        SdExpect(s.InstitutionId == SelectableSchools()[i] && s.Order == static_cast<int>(i) + 1, "records follow the selectable list");
        SdExpect(names.insert(s.Name).second && uniforms.insert(s.Uniform.MainColour + s.Uniform.SecondColour).second, "names and uniforms are distinct");
        SdExpect(!s.Drawbacks.empty() && !s.Strengths.empty() && !s.Opportunity.empty() && !s.OpportunityElsewhere.empty(), s.Name + " has strengths, drawbacks and an opportunity with an equal elsewhere");
        SdExpect(ValidateSchoolProfile(s).empty(), s.Name + " is valid");
        publicSchools += s.SchoolTypeId == "school_type.government" || s.SchoolTypeId == "school_type.government_aided" ? 1 : 0;
    }
    SdExpect(publicSchools == 6, "half the schools are government or government-aided");
    SdExpect(schools.MonthlyBudgetRupees == std::array<std::int32_t, SchoolHouseholdRankCount>{0, 400, 2'500, 10'000, 65'000}, "the household school budgets");
    SdExpect(schools.Find("institution.nowhere") == nullptr, "an unknown school is not found");

    // A profile that breaks a rule on its own.
    const auto broken = [&](const std::function<void(SchoolProfile&)>& change) {
        SchoolProfile copy = schools.Schools.front();
        change(copy);
        return !ValidateSchoolProfile(copy).empty();
    };
    SdExpect(broken([](SchoolProfile& s) { s.InstitutionId = "institution.other"; }) && broken([](SchoolProfile& s) { s.Drawbacks.clear(); }) &&
                 broken([](SchoolProfile& s) { s.Uniform.SecondColour = "blue"; }) && broken([](SchoolProfile& s) { s.Routes.clear(); }) &&
                 broken([](SchoolProfile& s) { s.Routes[0].MonthlyRupees += 1; }) && broken([](SchoolProfile& s) { s.Routes[1].MonthlyRupees = 900; }) &&
                 broken([](SchoolProfile& s) { s.Routes.push_back(s.Routes[0]); }),
             "a profile without its essentials is refused");
}

void SdAdmission(const SchoolCatalogue& schools)
{
    // Every reachable set of figures at every household rank. Each figure moves alone in the rules, so marks are walked
    // with each trial; the full product is not needed for a rule that only compares figures with bars.
    std::set<int> marks, physical, technical, creative;
    for (int a = 0; a <= 4; ++a) for (int b = 0; b <= 4; ++b) for (int c = 0; c <= 4; ++c)
    {
        marks.insert(50 + 6 * a + 3 * b + 2 * c);
        technical.insert(40 + 10 * a + 5 * b);
        creative.insert(40 + 15 * a);
        for (int d = 0; d <= 4; ++d) physical.insert(40 + 5 * a + 4 * b + 3 * c + 3 * d);
    }
    SdExpect(*marks.begin() == 50 && *marks.rbegin() == 94, "Class X marks run from 50 to 94");
    for (int rank = 0; rank <= 4; ++rank)
    {
        const SchoolApplicant least{rank, 50, 40, 40, 40};
        SdExpect(SdOpen(schools, least) >= std::array{3, 3, 4, 4, 5}[static_cast<std::size_t>(rank)], "the lowest figures always have a choice of schools");
        if (rank <= 1) SdExpect(SdOpen(schools, least, true) == 3, "three schools are free to every student with little money");
        for (const int m : marks) for (const int p : physical) for (const int t : technical) for (const int c : creative)
        {
            const SchoolApplicant who{rank, m, p, t, c};
            for (const SchoolProfile& school : schools.Schools)
            {
                const SchoolAdmission answer = AssessSchoolAdmission(schools, school, who);
                if (answer.IsAdmitted() != answer.Missing.empty() || answer.Reasons.empty() || answer.MonthlyRupees > answer.MonthlyBudgetRupees || answer.LeftEachMonthRupees < 0)
                    SdExpect(false, school.Name + " gives a sound answer");
                // More of any figure never closes a door or costs more.
                const SchoolAdmission more = AssessSchoolAdmission(schools, school, {rank, m + 3, p + 3, t + 5, c + 15});
                if (answer.IsAdmitted() && (!more.IsAdmitted() || more.MonthlyRupees > answer.MonthlyRupees))
                    SdExpect(false, school.Name + " never punishes a stronger student");
            }
        }
    }
    ++SdChecks;
    for (int rank = 0; rank <= 4; ++rank)
        SdExpect(SdOpen(schools, {rank, 94, 100, 100, 100}) == 12, "ability opens every school at every household rank");

    // Money alone does not open the best government school; the refusal says exactly what is missing.
    const SchoolAdmission rich = SdAsk(schools, SdLalkuthi, {4, 77, 100, 100, 100});
    SdExpect(!rich.IsAdmitted() && rich.Missing.size() == 1 && rich.Missing[0].Measure == SchoolMeasure::Marks && rich.Missing[0].Have == 77 && rich.Missing[0].Need == 80,
             "a rich applicant needs the same 80 marks");
    SdExpect(rich.Missing[0].Text == "Class X marks: you have 77, this place needs 80.", "the shortfall is a plain sentence");
    const SchoolAdmission care = SdAsk(schools, SdLalkuthi, {0, 77, 40, 40, 40});
    SdExpect(care.Decision == SchoolDecision::AdmittedWithScholarship && care.MonthlyRupees == 0 && care.RouteId == "free_place", "the access place");
    SdExpect(!SdAsk(schools, SdLalkuthi, {1, 73, 40, 40, 40}).IsAdmitted() && SdAsk(schools, SdLalkuthi, {2, 80, 40, 40, 40}).MonthlyRupees == 60, "bars are exact on both sides");

    // The most elite school: open to money, and to a handful of others.
    SdExpect(SdAsk(schools, SdRajhansa, {4, 50, 40, 40, 40}).Decision == SchoolDecision::Admitted, "money opens Rajhansa House");
    SdExpect(!SdAsk(schools, SdRajhansa, {3, 91, 93, 100, 100}).IsAdmitted() && SdAsk(schools, SdRajhansa, {0, 92, 40, 40, 40}).MonthlyRupees == 0 &&
                 SdAsk(schools, SdRajhansa, {1, 50, 94, 40, 40}).MonthlyRupees == 0, "or a very rare result does");
    const SchoolAdmission poor = SdAsk(schools, "institution.surjamukhi_academy", {1, 58, 40, 40, 40});
    SdExpect(!poor.IsAdmitted() && poor.RouteId == "bursary" && poor.Missing[0].Need == 62, "the nearest way in is the one the student can reach");
    const SchoolAdmission tight = SdAsk(schools, "institution.rajhansa_house", {4, 50, 40, 40, 40});
    SdExpect(tight.IsTight && tight.LeftEachMonthRupees == 5'000, "a fee that takes most of the budget is called tight");
    SdExpect(SdAsk(schools, SdLalkuthi, {99, 50, 40, 40, 40}).MonthlyBudgetRupees == 65'000 && SdAsk(schools, SdLalkuthi, {-3, 50, 40, 40, 40}).MonthlyBudgetRupees == 0,
             "a rank outside the table is clamped");
}

void SdCreation(const SchoolCatalogue& schools)
{
    CharacterCreator creator;
    SdExpect(creator.ApplyPreset("balanced_scholar").Succeeded() && creator.School().InstitutionId == DefaultSchoolInstitutionId, "a new life starts at Nabapara Vidyalaya");
    const SchoolFigures figures = DeriveSchoolFigures(creator);
    for (const SchoolFigure* figure : {&figures.ClassXMarks, &figures.Physical, &figures.Technical, &figures.Creative})
    {
        int sum = 0;
        for (const SchoolFigurePart& part : figure->Parts) sum += part.Points;
        SdExpect(sum == figure->Value && figure->Value >= 40 && figure->Value <= 100, "a figure is the sum of its shown parts");
    }
    for (const auto& preset : CharacterCreator::Presets())
    {
        CharacterCreator one;
        SdExpect(one.ApplyPreset(preset.Id).Succeeded() && SdOpen(schools, MakeSchoolApplicant(one)) >= 4, "every preset has a real choice of schools");
    }

    // The full best marks are within the creation budget even in care, so the scholarships can really be won.
    CharacterCreator gifted;
    SdExpect(gifted.ApplyPreset("balanced_scholar").Succeeded() && gifted.ClearAllocation().Succeeded(), "clear ranks");
    for (const std::string_view trait : {"academic_foundation", "learning_discipline", "analytical_reasoning"})
        SdExpect(gifted.SetTraitRank(trait, 4).Succeeded(), "raise " + std::string(trait));
    SdExpect(gifted.Review().Remaining >= 0 && MakeSchoolApplicant(gifted).Marks == 94 && SdAsk(schools, SdRajhansa, MakeSchoolApplicant(gifted)).IsAdmitted(),
             "a care-home student with the best marks can enter the most elite school");

    CharacterCreator changed = gifted;
    SdExpect(ChooseSchool(changed, schools, SdLalkuthi).Succeeded() && changed.Review().SchoolInstitutionId == SdLalkuthi, "a chosen school is kept and reviewed");
    SdExpect(ChooseSchool(changed, schools, "institution.nowhere").Error == CreationError::UnknownSchool && changed.SetSchoolInstitution("x").Error == CreationError::UnknownSchool,
             "an unknown school is refused");
    CharacterCreator weak = gifted;
    SdExpect(weak.SetTraitRank("academic_foundation", 0).Succeeded(), "marks fall");
    const OperationResult refused = ChooseSchool(weak, schools, SdLalkuthi);
    SdExpect(refused.Error == CreationError::SchoolNotAdmitted && refused.Message.find("this place needs 74") != std::string::npos &&
                 weak.School().InstitutionId == DefaultSchoolInstitutionId, "a refusal explains itself and changes nothing");

    // Life starts only at a school that still admits the character.
    CharacterCreator slipped;
    SdExpect(slipped.ApplyPreset("balanced_scholar").Succeeded() && slipped.SetSchoolInstitution(SdRajhansa).Succeeded(), "a draft may hold any known school");
    const bool admitted = SdAsk(schools, SdRajhansa, MakeSchoolApplicant(slipped)).IsAdmitted();
    SdExpect(!admitted && slipped.StartLife(schools).Error == CreationError::SchoolNotAdmitted && !slipped.HasStarted(), "life does not start at a school that refuses");
    SdExpect(slipped.StartLife().Error == CreationError::SchoolNotAdmitted, "nor without asking the school");
    SdExpect(ChooseSchool(slipped, schools, "institution.sonajhuri_government").Succeeded() && slipped.StartLife(schools).Succeeded(), "it starts at one that admits");
    SdExpect(!ChooseSchool(slipped, schools, DefaultSchoolInstitutionId).Succeeded() && slipped.School().InstitutionId == "institution.sonajhuri_government",
             "the school is fixed once life has begun");
}

CharacterCreationSave SdStarted(const SchoolCatalogue& schools, std::string_view school)
{
    CharacterCreator creator;
    SdExpect(creator.ApplyPreset("balanced_scholar").Succeeded() && creator.SetSchoolInstitution(school).Succeeded(), "a draft");
    CharacterCreationSave save;
    if (AssessSchoolAdmission(schools, *schools.Find(school), MakeSchoolApplicant(creator)).IsAdmitted())
    {
        SdExpect(creator.StartLife(schools).Succeeded(), "life starts");
        return creator.CaptureSave();
    }
    // This preset is not admitted here, so the save test borrows a started life; saves do not judge admission.
    SdExpect(creator.SetSchoolInstitution(DefaultSchoolInstitutionId).Succeeded() && creator.StartLife(schools).Succeeded(), "life starts at home");
    save = creator.CaptureSave();
    save.School.InstitutionId = std::string(school);
    return save;
}

void SdSaves(const SchoolCatalogue& schools)
{
    const std::string home = SerializeCreationSave(SdStarted(schools, DefaultSchoolInstitutionId));
    SdExpect(home.find("\"schemaVersion\": 5") != std::string::npos && home.find("institutionId") == std::string::npos, "a Nabapara life is written exactly as before");
    CharacterCreationSave old;
    old.School.InstitutionId = std::string(SdRajhansa);
    SdExpect(DeserializeCreationSave(home, old).Succeeded() && old.School.InstitutionId == DefaultSchoolInstitutionId, "an old life belongs to Nabapara Vidyalaya");

    for (const SchoolProfile& school : schools.Schools)
    {
        const CharacterCreationSave save = SdStarted(schools, school.InstitutionId);
        const std::string text = SerializeCreationSave(save);
        CharacterCreationSave back;
        SdExpect(DeserializeCreationSave(text, back).Succeeded() && back.School.InstitutionId == school.InstitutionId && SerializeCreationSave(back) == text, school.Name + " survives the creation text");
        CharacterCreator restored;
        SdExpect(restored.RestoreSave(back).Succeeded() && restored.School().InstitutionId == school.InstitutionId && restored.HasStarted(), school.Name + " survives a restore");

        WorldSaveData world, loaded;
        SdExpect(BeginWorldFromCreation(back, 42, world).Succeeded(), school.Name + " begins a world");
        const std::string worldText = SerializeWorldSave(world);
        SdExpect(!worldText.empty() && DeserializeWorldSave(worldText, loaded).Succeeded() && loaded.Creation.School.InstitutionId == school.InstitutionId &&
                     SerializeWorldSave(loaded) == worldText, school.Name + " survives a world save");
        const WorldSaveResult migrated = DeserializeWorldSave(text, loaded);
        SdExpect(migrated.Succeeded() && migrated.Migrated && loaded.Creation.School.InstitutionId == school.InstitutionId, school.Name + " survives a creation-only file");
    }

    // Damaged files never move a life to another school.
    std::string away = SerializeCreationSave(SdStarted(schools, SdLalkuthi));
    CharacterCreationSave untouched;
    const auto refuse = [&](std::string text, const std::string& from, const std::string& to, const char* message) {
        const std::size_t at = text.find(from);
        SdExpect(at != std::string::npos, "the text to damage is present");
        text.replace(at, from.size(), to);
        CharacterCreator creator;
        SdExpect(!DeserializeCreationSave(text, untouched).Succeeded() || !creator.RestoreSave(untouched).Succeeded(), message);
    };
    refuse(away, "lalkuthi_government", "lalkuthi_unknown", "an unknown school in a save is refused");
    refuse(away, "\"schemaVersion\": 6", "\"schemaVersion\": 5", "an old version cannot state a school");
    refuse(home, "\"schemaVersion\": 5", "\"schemaVersion\": 6", "the new version must state one");
    refuse(away, "\"schemaVersion\": 6", "\"schemaVersion\": 7", "a newer version is refused");
}

void SdPlayable(const P2CFixture& fixture, const SchoolCatalogue& schools)
{
    // Every school and stream can live its first day: the timetable resolves, the morning runs and a lesson is taught.
    int own = 0;
    for (const SchoolProfile& school : schools.Schools)
    {
        for (const std::string_view stream : {"science", "commerce", "humanities"})
        {
            const SchoolTimetable table = ResolveSchoolTimetable(schools, fixture.Bells, fixture.Calendars, school.InstitutionId, stream);
            SdExpect(table.Ok() && table.Bells->Stream == stream && table.IsShared == (school.InstitutionId != table.SharedFrom), school.Name + " has a timetable");
            const SchoolSessionCatalogues cats{{&fixture.Activities, table.Bells, table.Calendar}, {&fixture.Model, &fixture.Explain, &fixture.Investigate, &fixture.Coordinate}};
            auto day = P2CDayAtBell(cats);
            const auto binding = fixture.Bindings(stream).front();
            SchoolSessionsState sessions;
            const auto opened = OpenSchoolLesson(sessions, day, cats, binding, SchoolLessonMode::Foreground, ModelGoal::UnderstandModel, 0, 77);
            SdExpect(opened.Ok(), school.Name + " opens its first lesson");
            P2CPlayLesson(sessions, cats, opened.Session);
            SdExpect(CloseSchoolLesson(sessions, day, cats, opened.Session).Ok(), school.Name + " finishes its first lesson");
        }
        const SchoolSite site = ResolveSchoolSite(school.InstitutionId);
        SdExpect(site.SiteInstitutionId == DefaultSchoolInstitutionId && site.IsOwnCampus == (school.InstitutionId == DefaultSchoolInstitutionId),
                 "until a campus is built the Nabapara site stands in, and says so");
        own += site.IsOwnCampus ? 1 : 0;
        const std::string key = school.InstitutionId.substr(12, school.InstitutionId.find('_') - 12);
        SdExpect(site.CanVisit == (FindPlaceDoor("door." + key + ".class_xi") != nullptr), school.Name + " can be visited exactly when its doors work");
    }
    SdExpect(own == 1, "one site is built");
    SdExpect(!ResolveSchoolTimetable(schools, fixture.Bells, fixture.Calendars, "institution.nowhere", "science").Ok() &&
                 !ResolveSchoolTimetable(schools, fixture.Bells, fixture.Calendars, SdLalkuthi, "astrology").Ok(), "an unknown school or stream has no timetable");
    const std::int32_t near = SchoolDailyMinutesOutsideClass(*schools.Find(DefaultSchoolInstitutionId));
    SdExpect(near == 93 && SchoolDailyMinutesOutsideClass(*schools.Find(SdRajhansa)) == 242, "the evening each school takes");
}

void SdContent(const char* root)
{
    const std::vector<ContentFile> files = SdFiles(root);
    SdExpect(LoadContent(files).Ok(), "the real content is valid");
    const auto refused = [&](const std::string& name, const std::string& from, const std::string& to, const std::string& issue) {
        std::vector<ContentFile> copy = files;
        bool changed = false;
        for (ContentFile& file : copy)
            if (file.Path.size() >= name.size() && file.Path.compare(file.Path.size() - name.size(), name.size(), name) == 0)
                if (const std::size_t at = file.Text.find(from); at != std::string::npos)
                {
                    file.Text.replace(at, from.size(), to);
                    changed = true;
                }
        SdExpect(changed, "the record to damage is found: " + name);
        const ContentLoadResult result = LoadContent(copy);
        SdExpect(std::any_of(result.Issues.begin(), result.Issues.end(), [&](const ContentIssue& i) { return i.Message.find(issue) != std::string::npos; }), "the validator says \"" + issue + "\"");
    };
    const std::string profile = "/school_profile.lalkuthi_government.json";
    refused(profile, "\"order\": 2", "\"order\": 3", "share the list position");
    refused(profile, "\"pupils\"", "\"statBonus\": 5,\n  \"pupils\"", "unknown field");
    refused(profile, "\"award\": false", "\"religion\": \"any\",\n      \"award\": false", "unknown field");
    refused(profile, "\"timetableFrom\": \"institution.nabapara_vidyalaya\"", "\"timetableFrom\": \"institution.rajhansa_house\"", "has no science timetable");
    refused(profile, "\"institution\": \"institution.lalkuthi_government\"", "\"institution\": \"institution.shalbon_heights\"", "a second profile for");
    refused(profile, "\"institution\": \"institution.lalkuthi_government\"", "\"institution\": \"institution.shalbon_heights\"", "has no profile");
    refused("/institution.lalkuthi_government.json", "\"tutorialDungeon\": true", "\"tutorialDungeon\": false", "same tutorial dungeon");
    refused("/stratum.precarious.json", "\"monthlySchoolBudgetRupees\": 400", "\"monthlySchoolBudgetRupees\": 4000", "must not fall");
    refused("/campus_layout.jonaki_vidyapith.json", "\"institution.jonaki_vidyapith\"", "\"institution.rajhansa_house\"", "a second campus layout");
    refused("/campus_layout.jonaki_vidyapith.json", "\"sizeClass\": \"public\"", "\"sizeClass\": \"elite\"", "does not suit");
}
} // namespace

int main(int argc, char** argv)
{
    SdExpect(argc == 2, "content root argument");
    const P2CFixture fixture(argv[1]);
    const SchoolCatalogueResult loaded = LoadSchoolCatalogue(fixture.Content);
    SdExpect(loaded.Ok(), "schools load: " + loaded.Error);
    SdRecords(loaded.Catalogue);
    SdAdmission(loaded.Catalogue);
    SdCreation(loaded.Catalogue);
    SdSaves(loaded.Catalogue);
    SdPlayable(fixture, loaded.Catalogue);
    SdContent(argv[1]);
    std::cout << "PASS: " << SdChecks << " school checks\n";
}
