// The twelve campus plans (Docs/SCHOOLS.md section 7): the real plans pass, differ from one another and never change by
// themselves; and the checker catches each kind of mistake when a good plan is damaged.
#include "CampusPlan.h"
#include "P2CTestSupport.h"

#include <functional>

using namespace PerfectWorld;

namespace
{
int CpChecks = 0;
void CpExpect(bool condition, const std::string& message)
{
    ++CpChecks;
    if (!condition) { std::cerr << "Campus failure: " << message << '\n'; std::exit(1); }
}

bool CpSays(const std::vector<std::string>& problems, const std::string& text)
{
    return std::any_of(problems.begin(), problems.end(), [&](const std::string& p) { return p.find(text) != std::string::npos; });
}

CampusBuilding& CpBuilding(CampusPlan& plan, std::string_view id)
{
    for (CampusBuilding& building : plan.Buildings)
        if (building.Id == id) return building;
    CpExpect(false, "building exists");
    return plan.Buildings.front();
}

CampusGround& CpGround(CampusPlan& plan, std::string_view use)
{
    for (CampusGround& ground : plan.Grounds)
        if (ground.Use == use) return ground;
    CpExpect(false, "ground exists");
    return plan.Grounds.front();
}

void CpReal(const SchoolCatalogue& schools, const std::vector<CampusPlan>& plans)
{
    for (std::size_t i = 0; i < plans.size(); ++i)
    {
        const CampusPlan& plan = plans[i];
        const SchoolProfile& school = schools.Schools[i];
        const std::int64_t hectares10 = plan.AreaSquareMetres / 1'000;
        const bool isPublic = plan.SizeClass == "public", elite = plan.SizeClass == "elite";
        CpExpect(hectares10 >= (isPublic ? 80 : elite ? 200 : 120) && hectares10 <= (isPublic ? 120 : elite ? 300 : 200), school.Name + " has the decided size");
        for (const std::string_view use : CampusRequiredRooms()) CpExpect(plan.CountRooms(use) > 0, school.Name + " has " + std::string(use));
        for (const std::string_view use : CampusRequiredGrounds()) CpExpect(plan.FindGround(use) != nullptr, school.Name + " has " + std::string(use));
        CpExpect(plan.CountRooms("classroom") * school.ClassSize >= school.Pupils, school.Name + " seats every pupil");
        const auto devices = [&plan](std::string_view kind) { return std::count_if(plan.Devices.begin(), plan.Devices.end(), [&](const CampusDevice& d) { return d.Kind == kind; }); };
        CpExpect(devices("heart_spire") == 1 && devices("rain_veil") == 2, school.Name + " has its heart spire and both rain veils");
        for (const std::string_view use : {"rune_workshop", "glasshouse", "practice_hall"}) CpExpect(plan.CountRooms(use) > 0, school.Name + " has " + std::string(use));
        CpExpect(plan.FindGround("hover_court") != nullptr && plan.FindGround("pod_stop") != nullptr && plan.FindGround("bus_stand") == nullptr, school.Name + " has a hover court and a pod stop, and no bus shed");
        for (const CampusBuilding& building : plan.Buildings) CpExpect(building.Floors == 1 || building.LiftDiscs >= 1, school.Name + " lifts everyone to every floor");
        std::size_t doors = 0;
        for (const CampusBuilding& building : plan.Buildings)
        {
            doors += building.Doors.size();
            for (const CampusDoor& door : building.Doors)
                CpExpect(door.RampLengthCm == 12 * door.FloorAboveGroundCm, "every raised door has its ramp");
        }
        CpExpect(doors >= 2 * plan.Buildings.size() - 4 && plan.Trees.size() >= 100, school.Name + " has doors and trees");
        for (std::size_t j = 0; j < i; ++j)
        {
            const std::int32_t alike = CampusLikenessPercent(plan, plans[j]);
            CpExpect(alike < 45 && plan.Style != "" && !(plan.Boundary == plans[j].Boundary), school.Name + " does not look like " + schools.Schools[j].Name + " (" + std::to_string(alike) + ")");
        }
        CpExpect(CampusLikenessPercent(plan, plan) == 100, "a plan is entirely like itself");
    }
}

void CpDamage(const CampusPlan& good)
{
    CpExpect(CheckCampusPlan(good).empty(), "the undamaged plan passes the independent check");
    const auto caught = [&](const char* what, const std::string& text, const std::function<void(CampusPlan&)>& change) {
        CampusPlan plan = good;
        change(plan);
        CpExpect(CpSays(CheckCampusPlan(plan), text), std::string(what) + " is caught as \"" + text + "\"");
    };
    caught("a building moved into another", "overlaps", [](CampusPlan& p) { CpBuilding(p, "canteen").Wings = CpBuilding(p, "auditorium").Wings; });
    caught("a building past the wall", "outside or too close", [](CampusPlan& p) { for (CampusPoint& c : CpBuilding(p, "hostel").Wings[0].Outline) c.X -= 9'000; });
    caught("a missing library", "no library", [](CampusPlan& p) { for (CampusBuilding& b : p.Buildings) std::erase_if(b.Rooms, [](const CampusRooms& r) { return r.Use == "library"; }); });
    caught("a missing pond", "no pond", [](CampusPlan& p) { std::erase_if(p.Grounds, [](const CampusGround& g) { return g.Use == "pond"; }); });
    caught("a short track", "400 metre", [](CampusPlan& p) { CpGround(p, "running_track").WidthCm -= 1'000; });
    caught("a larger practice hall", "same building in every school", [](CampusPlan& p) { CpBuilding(p, "practice_hall").Wings[0].LengthCm += 100; });
    caught("a second practice hall", "exactly one practice arena", [](CampusPlan& p) { CpBuilding(p, "auditorium").Rooms.push_back({"practice_hall", 0, 1}); });
    caught("a missing lift", "needs a lift disc", [](CampusPlan& p) { CpBuilding(p, "hostel").LiftDiscs = 0; });
    caught("a missing toilet", "needs toilets", [](CampusPlan& p) { CpBuilding(p, "canteen").ToiletGroupsPerFloor = 0; });
    caught("a missing ramp", "not step-free", [](CampusPlan& p) { CpBuilding(p, "hostel").Doors[0].RampLengthCm = 0; });
    caught("a sealed building", "doors people can reach", [](CampusPlan& p) { CpBuilding(p, "auditorium").Doors.clear(); });
    caught("links taken away", "cannot be reached step-free", [](CampusPlan& p) { std::erase_if(p.Paths, [](const CampusPath& path) { return path.Kind == "link"; }); });
    caught("a path through the water", "runs through", [](CampusPlan& p) {
        const CampusPoint c = CpGround(p, "pond").Centre;
        p.Paths.push_back({"wet", "walk", 300, {{c.X - 4'000, c.Y}, {c.X + 4'000, c.Y}}});
    });
    caught("a narrow path", "narrower", [](CampusPlan& p) { p.Paths[0].WidthCm = 200; });
    caught("a gate inside", "not on the boundary", [](CampusPlan& p) { p.Gates[0].Position.Y += 2'000; });
    caught("two main gates", "exactly one main gate", [](CampusPlan& p) { for (CampusGate& g : p.Gates) g.Role = "main"; });
    caught("a tree in a wall", "stands where it cannot", [](CampusPlan& p) { p.Trees.back().Position = CpBuilding(p, "hostel").Wings[0].Centre; });
    caught("no landmark tree", "landmark tree", [](CampusPlan& p) { std::erase_if(p.Trees, [](const CampusTree& t) { return t.IsLandmark; }); });
    const auto spire = [](CampusPlan& p) -> CampusDevice& { return *std::find_if(p.Devices.begin(), p.Devices.end(), [](const CampusDevice& d) { return d.Kind == "heart_spire"; }); };
    const auto bridge = [](CampusPlan& p) -> CampusDevice& { return *std::find_if(p.Devices.begin(), p.Devices.end(), [](const CampusDevice& d) { return d.Kind == "floating_bridge"; }); };
    caught("a missing heart spire", "exactly one heart spire", [](CampusPlan& p) { std::erase_if(p.Devices, [](const CampusDevice& d) { return d.Kind == "heart_spire"; }); });
    caught("a second heart spire", "exactly one heart spire", [&](CampusPlan& p) { p.Devices.push_back(spire(p)); });
    caught("a spire in a wall", "heart spire stands in hostel", [&](CampusPlan& p) { spire(p).Position = CpBuilding(p, "hostel").Wings[0].Centre; });
    caught("a spire in the great tree", "crown of the landmark tree", [&](CampusPlan& p) { for (const CampusTree& t : p.Trees) if (t.IsLandmark) spire(p).Position = {t.Position.X + 200, t.Position.Y}; });
    caught("a court left in the rain", "no rain veil over the assembly_ground", [](CampusPlan& p) { std::erase_if(p.Devices, [](const CampusDevice& d) { return d.GroundId == "assembly_ground"; }); });
    caught("a missing rune workshop", "no rune_workshop", [](CampusPlan& p) { for (CampusBuilding& b : p.Buildings) std::erase_if(b.Rooms, [](const CampusRooms& r) { return r.Use == "rune_workshop"; }); });
    caught("a missing glasshouse", "no glasshouse", [](CampusPlan& p) { std::erase_if(p.Buildings, [](const CampusBuilding& b) { return b.Id == "glasshouse"; }); });
    caught("a missing hover court", "no hover_court", [](CampusPlan& p) { std::erase_if(p.Grounds, [](const CampusGround& g) { return g.Use == "hover_court"; }); });
    caught("a tiny hover court", "36 by 20", [](CampusPlan& p) { CpGround(p, "hover_court").WidthCm = 3'000; });
    caught("a missing pod stop", "no pod_stop", [](CampusPlan& p) { std::erase_if(p.Grounds, [](const CampusGround& g) { return g.Use == "pod_stop"; }); });
    caught("a bridge to nowhere", "does not meet", [&](CampusPlan& p) { bridge(p).To = {p.Boundary[0].X + 500, p.Boundary[0].Y + 500}; });
    caught("a bridge above the roof", "does not have", [&](CampusPlan& p) { bridge(p).Floor = 9; });
    caught("a hall that floats over grass", "does not float over water", [](CampusPlan& p) { CpBuilding(p, "auditorium").OverId = "garden"; });
    caught("an island outside its lake", "does not lie inside", [](CampusPlan& p) { CpGround(p, "courts").InsideId = "pond"; });
    caught("a small site", "hectares", [](CampusPlan& p) { p.AreaSquareMetres = 50'000; });
    caught("an empty plan", "no boundary", [](CampusPlan& p) { p = CampusPlan{}; });
}
} // namespace

int main(int argc, char** argv)
{
    CpExpect(argc == 2, "content root argument");
    const P2CFixture fixture(argv[1]);
    const SchoolCatalogueResult schools = LoadSchoolCatalogue(fixture.Content);
    CpExpect(schools.Ok(), "schools load");
    std::vector<CampusPlan> plans;
    for (const SchoolProfile& school : schools.Catalogue.Schools)
    {
        const CampusPlanResult result = BuildSchoolCampus(fixture.Content, school);
        CpExpect(result.Ok(), school.Name + ": " + (result.Problems.empty() ? std::string() : result.Problems.front()));
        CpExpect(BuildSchoolCampus(fixture.Content, school).Plan == result.Plan, school.Name + " is the same plan every time");
        CpExpect(DraftSchoolCampus(fixture.Content, school).Plan == result.Plan, school.Name + " is drawn on screen from the very plan that was checked");
        plans.push_back(result.Plan);
    }
    CpReal(schools.Catalogue, plans);
    // Halls really float, and the deck round them is the only thing that makes them reachable.
    CampusPlan swan = plans.back();
    CpExpect(CpBuilding(swan, "west_wing_hall").OverId == "mirror_lake", "Rajhansa House floats over its lake");
    std::erase_if(swan.Paths, [](const CampusPath& path) { return path.Kind == "deck" || path.Kind == "link"; });
    CpExpect(CpSays(CheckCampusPlan(swan), "a door of west_wing_hall cannot be reached step-free"), "without decks nobody reaches the floating halls");
    CpDamage(plans.front());
    SchoolProfile crowded = schools.Catalogue.Schools.front();
    crowded.Pupils = 9'000;
    CpExpect(CpSays(CheckCampusForSchool(plans.front(), crowded), "classrooms for"), "too few classrooms are caught");
    SchoolProfile unknown = crowded;
    unknown.InstitutionId = "institution.nowhere";
    CpExpect(!BuildSchoolCampus(fixture.Content, unknown).Ok(), "a school without a layout is an error");
    std::cout << "PASS: " << CpChecks << " campus checks\n";
}
