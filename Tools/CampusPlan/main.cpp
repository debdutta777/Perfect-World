// pwcampus: builds every school's campus plan from Data/Content with the game's own rules.
//
//   pwcampus check <content-dir>             one line per school; exit 1 when any plan breaks a rule
//   pwcampus dump <content-dir> <out-file>   the finished plans as plain lines for draw.py; written even when a plan is wrong

#include "CampusPlan.h"

#include <algorithm>
#include <cstdio>
#include <filesystem>
#include <fstream>
#include <iostream>
#include <sstream>
#include <string>
#include <system_error>

using namespace PerfectWorld;

namespace
{
std::vector<ContentFile> ReadFolder(const std::filesystem::path& root)
{
    std::vector<ContentFile> files;
    std::error_code error;
    for (std::filesystem::recursive_directory_iterator at(root, error), end; at != end; at.increment(error))
    {
        if (error || !at->is_regular_file() || at->path().extension() != ".json" || at->path().filename() == "manifest.json")
            continue;
        std::ifstream in(at->path(), std::ios::binary);
        std::ostringstream text;
        text << in.rdbuf();
        files.push_back({"/" + std::filesystem::relative(at->path(), root).generic_string(), text.str()});
    }
    std::sort(files.begin(), files.end(), [](const ContentFile& a, const ContentFile& b) { return a.Path < b.Path; });
    return files;
}

void WriteOutline(std::ostream& out, const std::vector<CampusPoint>& points)
{
    for (const CampusPoint& p : points)
        out << '\t' << p.X << '\t' << p.Y;
    out << '\n';
}

void WritePlan(std::ostream& out, const CampusPlan& plan, const SchoolProfile& school)
{
    out << "school\t" << school.Name << '\t' << school.InstitutionId << '\t' << plan.Style << '\t' << plan.AreaSquareMetres << '\t' << plan.Idea << '\t'
        << school.Uniform.MainColour << '\t' << school.Uniform.SecondColour << '\n';
    out << "boundary";
    WriteOutline(out, plan.Boundary);
    for (const CampusGround& ground : plan.Grounds)
    {
        out << "ground\t" << ground.Id << '\t' << ground.Use << '\t' << ground.Centre.X << '\t' << ground.Centre.Y << '\t' << ground.TurnDegrees;
        WriteOutline(out, ground.Outline);
    }
    for (const CampusPath& path : plan.Paths)
    {
        out << "path\t" << path.Id << '\t' << path.Kind << '\t' << path.WidthCm;
        WriteOutline(out, path.Points);
    }
    for (const CampusBuilding& building : plan.Buildings)
    {
        for (const CampusWing& wing : building.Wings)
        {
            out << "wing\t" << building.Id << '\t' << building.Name << '\t' << (building.IsHall ? 0 : building.Floors) << '\t' << (wing.IsArcade ? 1 : 0) << '\t'
                << wing.Centre.X << '\t' << wing.Centre.Y << '\t' << wing.TurnDegrees << '\t' << wing.LengthCm << '\t' << wing.DepthCm;
            WriteOutline(out, wing.Outline);
        }
        for (const CampusDoor& door : building.Doors)
            out << "door\t" << door.Position.X << '\t' << door.Position.Y << '\t' << door.Landing.X << '\t' << door.Landing.Y << '\n';
    }
    for (const CampusTree& tree : plan.Trees)
        out << "tree\t" << tree.Species << '\t' << tree.Position.X << '\t' << tree.Position.Y << '\t' << tree.CanopyRadiusCm << '\t' << (tree.IsLandmark ? 1 : 0) << '\n';
    for (const CampusDevice& device : plan.Devices)
    {
        out << "device\t" << device.Id << '\t' << device.Kind << '\t' << device.Position.X << '\t' << device.Position.Y << '\t' << device.RadiusCm << '\t' << device.Floor
            << '\t' << device.GroundId << '\t' << device.From.X << '\t' << device.From.Y << '\t' << device.To.X << '\t' << device.To.Y;
        WriteOutline(out, device.Outline);
    }
    for (const CampusGate& gate : plan.Gates)
        out << "gate\t" << gate.Role << '\t' << gate.Position.X << '\t' << gate.Position.Y << '\t' << gate.WidthCm << '\t' << gate.Outward.X << '\t' << gate.Outward.Y << '\n';
}
} // namespace

int main(int argc, char** argv)
{
    const std::string command = argc > 1 ? argv[1] : "";
    if ((command != "check" || argc != 3) && (command != "dump" || argc != 4))
    {
        std::cerr << "usage: pwcampus check <content-dir> | pwcampus dump <content-dir> <out-file>\n";
        return 2;
    }
    const ContentLoadResult content = LoadContent(ReadFolder(argv[2]));
    for (const ContentIssue& issue : content.Issues)
        std::cerr << issue.File << ": " << issue.Id << ": " << issue.Message << '\n';
    const SchoolCatalogueResult schools = LoadSchoolCatalogue(content.Db);
    if (!schools.Ok())
    {
        std::cerr << schools.Error << '\n';
        return 1;
    }
    std::ofstream out;
    if (command == "dump")
        out.open(argv[3], std::ios::binary);
    int wrong = 0;
    for (const SchoolProfile& school : schools.Catalogue.Schools)
    {
        const CampusPlanResult result = BuildSchoolCampus(content.Db, school);
        std::size_t doors = 0;
        for (const CampusBuilding& building : result.Plan.Buildings)
            doors += building.Doors.size();
        std::printf("%-42s %5.1f ha  %2zu buildings %3zu doors %2d classrooms %3zu paths %4zu trees  %s\n", school.Name.c_str(),
                    static_cast<double>(result.Plan.AreaSquareMetres) / 10000.0, result.Plan.Buildings.size(), doors, result.Plan.CountRooms("classroom"),
                    result.Plan.Paths.size(), result.Plan.Trees.size(), result.Ok() ? "ok" : "WRONG");
        for (const std::string& problem : result.Problems)
            std::printf("    %s\n", problem.c_str());
        wrong += result.Ok() ? 0 : 1;
        if (out.is_open())
            WritePlan(out, result.Plan, school);
    }
    return wrong == 0 && content.Issues.empty() ? 0 : 1;
}
