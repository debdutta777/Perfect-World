#include "CampusPlan.h"

#include "CampusGrid.h"

#include <algorithm>
#include <map>
#include <set>
#include <string>
#include <utility>

// Judges a finished campus plan. It repaints the ground from the plan and walks it from the main gate, so a mistake in
// the builder shows here instead of being hidden by the builder's own notes.
namespace PerfectWorld
{
using namespace CampusInternal;

namespace
{
constexpr std::int32_t RuleSlackCm = 10;
constexpr std::int32_t RuleKerbCm = 80;
constexpr std::int64_t RuleHectare = 10'000;

std::string RuleHectares(std::int64_t squareMetres)
{
    const std::int64_t tenths = (squareMetres + 500) / 1'000;
    return std::to_string(tenths / 10) + "." + std::to_string(tenths % 10);
}

void RuleSize(const CampusPlan& plan, std::vector<std::string>& problems)
{
    const std::map<std::string, std::pair<int, int>> ranges{{"public", {8, 12}}, {"private", {12, 20}}, {"elite", {20, 30}}};
    const auto range = ranges.find(plan.SizeClass);
    if (range == ranges.end())
        problems.push_back("unknown size class " + plan.SizeClass);
    else if (plan.AreaSquareMetres < range->second.first * RuleHectare || plan.AreaSquareMetres > range->second.second * RuleHectare)
        problems.push_back("the site is " + RuleHectares(plan.AreaSquareMetres) + " hectares; a " + plan.SizeClass + " campus has " +
                           std::to_string(range->second.first) + " to " + std::to_string(range->second.second));
}

void RuleFacilities(const CampusPlan& plan, std::vector<std::string>& problems)
{
    for (const std::string_view use : CampusRequiredRooms())
        if (plan.CountRooms(use) == 0)
            problems.push_back("the campus has no " + std::string(use));
    for (const std::string_view use : CampusRequiredGrounds())
        if (plan.FindGround(use) == nullptr)
            problems.push_back("the campus has no " + std::string(use));
    for (const CampusGround& ground : plan.Grounds)
    {
        if (ground.Use == "running_track" && (ground.WidthCm != CampusTrackLengthCm || ground.DepthCm != CampusTrackDepthCm || ground.Shape != CampusShape::Stadium))
            problems.push_back("the running track must be a full 400 metre track");
        if (ground.Use == "cricket_ground" && std::min(ground.WidthCm, ground.DepthCm) < 10'000)
            problems.push_back("the cricket ground must be at least 100 metres across");
        if (ground.Use == "hover_court" && (std::max(ground.WidthCm, ground.DepthCm) < 3'600 || std::min(ground.WidthCm, ground.DepthCm) < 2'000))
            problems.push_back("the hover court must be at least 36 by 20 metres");
        if (ground.Use == "swimming_pool" && (std::max(ground.WidthCm, ground.DepthCm) < 3'000 || std::min(ground.WidthCm, ground.DepthCm) < 1'800))
            problems.push_back("the swimming pool with its deck must be at least 30 by 18 metres");
    }
}

void RuleBuildings(const CampusPlan& plan, std::vector<std::string>& problems)
{
    std::int32_t practice = 0;
    for (const CampusBuilding& building : plan.Buildings)
    {
        std::int64_t area = 0;
        for (const CampusWing& wing : building.Wings)
            area += TwiceArea(wing.Outline) / 2 / RuleHectare;
        const std::size_t needed = area > 400 ? 2 : 1;
        if (building.Doors.size() < needed)
            problems.push_back(building.Id + " needs at least " + std::to_string(needed) + " doors people can reach");
        if (building.Floors > 1 && (building.LiftDiscs < 1 || building.Stairs < 2))
            problems.push_back(building.Id + " needs a lift disc and two stairs");
        if (building.ToiletGroupsPerFloor < 1)
            problems.push_back(building.Id + " needs toilets on every floor");
        for (const CampusDoor& door : building.Doors)
            if (door.WidthCm < 90 || door.RampLengthCm < door.FloorAboveGroundCm * 12)
                problems.push_back(building.Id + " has a door that is not step-free");
        for (const CampusRooms& rooms : building.Rooms)
        {
            if (rooms.Floor < 0 || rooms.Floor >= building.Floors || rooms.Count < 1)
                problems.push_back(building.Id + " puts " + rooms.Use + " on a floor it does not have");
            if (rooms.Use != "practice_hall")
                continue;
            practice += rooms.Count;
            if (!building.IsHall || building.Wings.size() != 1 || building.Rooms.size() != 1 || building.Wings.front().LengthCm != CampusPracticeHallLengthCm ||
                building.Wings.front().DepthCm != CampusPracticeHallDepthCm)
                problems.push_back("the practice arena must be the same building in every school");
        }
    }
    if (practice != 1)
        problems.push_back("every school has exactly one practice arena");
}

/** True when the ground `insideId` itself lies in `id`. */
bool RuleHolds(const CampusPlan& plan, const std::string& id, const std::string& insideId)
{
    return !insideId.empty() && std::any_of(plan.Grounds.begin(), plan.Grounds.end(), [&](const CampusGround& ground) { return ground.Id == insideId && ground.InsideId == id; });
}

const CampusGround* RuleGround(const CampusPlan& plan, const std::string& id)
{
    const auto at = std::find_if(plan.Grounds.begin(), plan.Grounds.end(), [&](const CampusGround& ground) { return ground.Id == id; });
    return at == plan.Grounds.end() ? nullptr : &*at;
}

/** Floating buildings, islands, the heart spire, the rain veils, the floating bridges and the canopies. */
void RuleDevices(const CampusPlan& plan, std::vector<std::string>& problems)
{
    for (const CampusGround& ground : plan.Grounds)
        if (!ground.InsideId.empty())
        {
            const CampusGround* around = RuleGround(plan, ground.InsideId);
            if (around == nullptr || std::any_of(ground.Outline.begin(), ground.Outline.end(), [&](const CampusPoint& p) { return !PointInPolygon(around->Outline, p); }))
                problems.push_back(ground.Id + " does not lie inside " + ground.InsideId);
        }
    const auto building = [&plan](const std::string& id) {
        const auto at = std::find_if(plan.Buildings.begin(), plan.Buildings.end(), [&](const CampusBuilding& b) { return b.Id == id; });
        return at == plan.Buildings.end() ? nullptr : &*at;
    };
    for (const CampusBuilding& floating : plan.Buildings)
        if (!floating.OverId.empty())
        {
            const CampusGround* water = RuleGround(plan, floating.OverId);
            if (water == nullptr || water->Surface != CampusSurface::Water ||
                std::any_of(floating.Wings.begin(), floating.Wings.end(), [&](const CampusWing& wing) { return !PointInPolygon(water->Outline, wing.Centre); }))
                problems.push_back(floating.Id + " does not float over water");
        }
    int spires = 0;
    std::set<std::string> dry;
    for (const CampusDevice& device : plan.Devices)
    {
        if (device.Kind == "heart_spire")
        {
            ++spires;
            const CampusOutline base = RectOutline(device.Position, 2 * device.RadiusCm, 2 * device.RadiusCm, 0);
            if (device.RadiusCm < 200 || !PointInPolygon(plan.Boundary, device.Position))
                problems.push_back("the heart spire has no place");
            for (const CampusBuilding& other : plan.Buildings)
                for (const CampusWing& wing : other.Wings)
                    if (OutlinesOverlap(base, wing.Outline, RuleSlackCm)) problems.push_back("the heart spire stands in " + other.Id);
            for (const CampusGround& ground : plan.Grounds)
                if (ground.Surface == CampusSurface::Field && OutlinesOverlap(base, ground.Outline, RuleSlackCm)) problems.push_back("the heart spire stands in " + ground.Id);
            for (const CampusTree& tree : plan.Trees)
                if (tree.IsLandmark && SegmentDistance(tree.Position, tree.Position, device.Position) < 1'000 + device.RadiusCm)
                    problems.push_back("the heart spire stands in the crown of the landmark tree");
        }
        else if (device.Kind == "rain_veil")
        {
            const CampusGround* ground = RuleGround(plan, device.GroundId);
            if (ground == nullptr) problems.push_back("rain veil " + device.Id + " covers nothing");
            else dry.insert(ground->Use);
        }
        else if (device.Kind == "floating_bridge")
        {
            for (const auto& [id, end] : {std::pair<const std::string&, CampusPoint>{device.FromId, device.From}, {device.ToId, device.To}})
            {
                const CampusBuilding* host = building(id);
                const bool meets = host != nullptr && std::any_of(host->Wings.begin(), host->Wings.end(), [&](const CampusWing& wing) {
                    return PointInPolygon(wing.Outline, end) || BoundaryDistance(wing.Outline, end) <= 200;
                });
                if (!meets) problems.push_back("bridge " + device.Id + " does not meet " + id);
                else if (device.Floor < 1 || device.Floor >= host->Floors) problems.push_back("bridge " + device.Id + " leaves from a floor " + id + " does not have");
            }
            const std::int32_t length = SegmentDistance(device.From, device.From, device.To);
            if (length > 7'000) problems.push_back("bridge " + device.Id + " is longer than 70 metres");
            for (std::int32_t s = 0; s <= 40; ++s)
            {
                const CampusPoint at{device.From.X + static_cast<std::int32_t>(static_cast<std::int64_t>(device.To.X - device.From.X) * s / 40),
                                     device.From.Y + static_cast<std::int32_t>(static_cast<std::int64_t>(device.To.Y - device.From.Y) * s / 40)};
                const auto cut = std::find_if(plan.Buildings.begin(), plan.Buildings.end(), [&](const CampusBuilding& other) {
                    return other.Id != device.FromId && other.Id != device.ToId && other.Floors > device.Floor &&
                           std::any_of(other.Wings.begin(), other.Wings.end(), [&](const CampusWing& wing) { return PointInPolygon(wing.Outline, at); });
                });
                if (cut == plan.Buildings.end()) continue;
                problems.push_back("bridge " + device.Id + " runs into " + cut->Id);
                break;
            }
        }
        else if (device.Kind == "canopy")
        {
            if (std::any_of(device.Outline.begin(), device.Outline.end(), [&](const CampusPoint& p) { return !PointInPolygon(plan.Boundary, p); }))
                problems.push_back("canopy " + device.Id + " reaches past the boundary");
        }
        else
            problems.push_back("unknown device " + device.Kind);
    }
    if (spires != 1) problems.push_back("every campus has exactly one heart spire");
    for (const char* use : {"assembly_ground", "running_track"})
        if (dry.count(use) == 0) problems.push_back("no rain veil over the " + std::string(use));
}

void RuleSpace(const CampusPlan& plan, std::vector<std::string>& problems)
{
    // `InsideId` is the ground a piece may lie in: an island in its lake, a hall over its water.
    struct Piece { const std::string* Id; const std::string* InsideId; const CampusOutline* Outline; };
    std::vector<Piece> pieces;
    std::set<std::string> ids;
    for (const CampusBuilding& building : plan.Buildings)
    {
        if (!ids.insert(building.Id).second) problems.push_back("two parts of the campus are called " + building.Id);
        for (const CampusWing& wing : building.Wings)
            pieces.push_back({&building.Id, &building.OverId, &wing.Outline});
    }
    for (const CampusGround& ground : plan.Grounds)
    {
        if (!ids.insert(ground.Id).second) problems.push_back("two parts of the campus are called " + ground.Id);
        pieces.push_back({&ground.Id, &ground.InsideId, &ground.Outline});
    }
    std::set<std::pair<std::string, std::string>> told;
    for (std::size_t i = 0; i < pieces.size(); ++i)
    {
        for (const CampusPoint& corner : *pieces[i].Outline)
            if (!PointInPolygon(plan.Boundary, corner) || BoundaryDistance(plan.Boundary, corner) < 150)
            {
                if (told.insert({*pieces[i].Id, ""}).second) problems.push_back(*pieces[i].Id + " is outside or too close to the boundary wall");
                break;
            }
        for (std::size_t j = i + 1; j < pieces.size(); ++j)
        {
            // One building's wings may join; a piece may lie in its own ground, and in what that ground lies in.
            if (*pieces[i].Id == *pieces[j].Id || *pieces[i].InsideId == *pieces[j].Id || *pieces[j].InsideId == *pieces[i].Id) continue;
            if (RuleHolds(plan, *pieces[i].Id, *pieces[j].InsideId) || RuleHolds(plan, *pieces[j].Id, *pieces[i].InsideId)) continue;
            if (OutlinesOverlap(*pieces[i].Outline, *pieces[j].Outline, RuleSlackCm) && told.insert({*pieces[i].Id, *pieces[j].Id}).second)
                problems.push_back(*pieces[i].Id + " overlaps " + *pieces[j].Id);
        }
    }
}

void RuleGates(const CampusPlan& plan, std::vector<std::string>& problems)
{
    int mains = 0;
    int pods = 0;
    for (const CampusGate& gate : plan.Gates)
    {
        mains += gate.Role == "main" ? 1 : 0;
        pods += gate.Role == "pod" ? 1 : 0;
        if (BoundaryDistance(plan.Boundary, gate.Position) > 100)
            problems.push_back("gate " + gate.Id + " is not on the boundary");
        if (gate.WidthCm < 300)
            problems.push_back("gate " + gate.Id + " is too narrow");
    }
    if (mains != 1) problems.push_back("a campus has exactly one main gate");
    if (pods < 1) problems.push_back("a campus needs a pod gate");
}

void RuleTrees(const CampusPlan& plan, const CampusGrid& grid, std::vector<std::string>& problems)
{
    int landmarks = 0;
    for (const CampusTree& tree : plan.Trees)
    {
        landmarks += tree.IsLandmark ? 1 : 0;
        const std::int32_t cell = grid.CellOf(tree.Position);
        // A landmark stands in its own bed, which is itself solid; every other tree must be on open ground.
        if (cell < 0 || !grid.Has(cell, CellInside) || (!tree.IsLandmark && grid.Has(cell, CellHard | CellPaved)))
            problems.push_back("a " + tree.Species + " stands where it cannot");
        if (!tree.IsLandmark) continue;
        for (const CampusBuilding& building : plan.Buildings)
            for (const CampusWing& wing : building.Wings)
                if (OutlinesOverlap(RectOutline(tree.Position, 600, 600, 0), wing.Outline, RuleSlackCm))
                    problems.push_back("the landmark tree stands in " + building.Id);
    }
    if (landmarks < 1) problems.push_back("a campus needs its landmark tree");
}

void RuleWalk(const CampusPlan& plan, CampusGrid& grid, std::vector<std::string>& problems)
{
    PaintSolid(grid, plan);
    std::set<std::string> cutting;
    for (const CampusPath& path : plan.Paths)
    {
        if (path.WidthCm < 300) problems.push_back("path " + path.Id + " is narrower than three metres");
        for (std::size_t i = 1; i < path.Points.size(); ++i)
        {
            const CampusPoint a = path.Points[i - 1];
            const CampusPoint b = path.Points[i];
            const std::int32_t length = std::max(1, SegmentDistance(a, a, b));
            const std::int32_t steps = length / 50 + 1;
            // The middle and both sides, less a kerb's width. The first and last two metres may touch what they lead to.
            const std::int64_t half = path.WidthCm / 2 - RuleKerbCm;
            for (const std::int64_t side : {std::int64_t{0}, half, -half})
                for (std::int32_t s = 0; s <= steps; ++s)
                {
                    const std::int32_t cell = grid.CellOf(
                        {a.X + static_cast<std::int32_t>(static_cast<std::int64_t>(b.X - a.X) * s / steps - (b.Y - a.Y) * side / length),
                         a.Y + static_cast<std::int32_t>(static_cast<std::int64_t>(b.Y - a.Y) * s / steps + (b.X - a.X) * side / length)});
                    const bool first = i == 1 && s <= 4;
                    const bool last = i + 1 == path.Points.size() && s + 4 >= steps;
                    if (cell >= 0 && grid.Has(cell, CellHard) && !first && !last)
                        cutting.insert(path.Id);
                }
        }
    }
    for (const std::string& id : cutting) problems.push_back("path " + id + " runs through a wall, a field or water");
    PaintPaving(grid, plan);
    const auto main = std::find_if(plan.Gates.begin(), plan.Gates.end(), [](const CampusGate& gate) { return gate.Role == "main"; });
    if (main == plan.Gates.end()) return;
    grid.Flood(main->Position, 300);
    const auto reached = [&grid](const std::vector<std::int32_t>& cells) {
        return std::any_of(cells.begin(), cells.end(), [&](std::int32_t cell) { return grid.Has(cell, CellReached); });
    };
    for (const CampusGate& gate : plan.Gates)
        if (!reached(grid.CellsNearPoint(gate.Position, 300))) problems.push_back("gate " + gate.Id + " cannot be reached step-free");
    for (const CampusBuilding& building : plan.Buildings)
        for (const CampusDoor& door : building.Doors)
            if (!reached(grid.CellsNearPoint(door.Landing, 160)))
            {
                problems.push_back("a door of " + building.Id + " cannot be reached step-free");
                break;
            }
    for (const CampusGround& ground : plan.Grounds)
        if (ground.InsideId.empty() && !reached(grid.CellsNearOutline(ground.Outline, ground.Surface == CampusSurface::Paved ? 0 : 250)))
            problems.push_back(ground.Id + " cannot be reached step-free");
    for (const CampusDevice& device : plan.Devices)
        if (device.Kind == "heart_spire" && !reached(grid.CellsNearPoint(device.Position, device.RadiusCm + 1'500)))
            problems.push_back("nobody can walk up to the heart spire");
}

/** What stands in one cell of a site stretched to a square: 0 nothing, 1 building, 2 field, 3 water, 4 paving. */
std::vector<std::uint8_t> RuleSketch(const CampusPlan& plan)
{
    constexpr std::int32_t Side = 48;
    CampusPoint high{1, 1};
    for (const CampusPoint& p : plan.Boundary) high = {std::max(high.X, p.X), std::max(high.Y, p.Y)};
    std::vector<std::uint8_t> out(static_cast<std::size_t>(Side) * Side, 0);
    for (std::int32_t y = 0; y < Side; ++y)
        for (std::int32_t x = 0; x < Side; ++x)
        {
            const CampusPoint at{static_cast<std::int32_t>(static_cast<std::int64_t>(high.X) * (2 * x + 1) / (2 * Side)),
                                 static_cast<std::int32_t>(static_cast<std::int64_t>(high.Y) * (2 * y + 1) / (2 * Side))};
            std::uint8_t& cell = out[static_cast<std::size_t>(y * Side + x)];
            for (const CampusGround& ground : plan.Grounds)
                if (ground.Surface != CampusSurface::Soft && PointInPolygon(ground.Outline, at))
                    cell = ground.Surface == CampusSurface::Field ? 2 : ground.Surface == CampusSurface::Water ? 3 : 4;
            for (const CampusBuilding& building : plan.Buildings)
                for (const CampusWing& wing : building.Wings)
                    if (PointInPolygon(wing.Outline, at)) cell = 1;
        }
    return out;
}
} // namespace

const std::vector<std::string_view>& CampusRequiredRooms()
{
    static const std::vector<std::string_view> uses{"classroom", "science_lab", "computer_lab", "library", "auditorium", "canteen", "medical_room",
                                                    "offices", "staff_room", "art_room", "music_room", "workshop", "indoor_sports_hall", "gym",
                                                    "practice_hall", "hostel_room", "rune_workshop", "glasshouse"};
    return uses;
}

const std::vector<std::string_view>& CampusRequiredGrounds()
{
    static const std::vector<std::string_view> uses{"forecourt", "assembly_ground", "running_track", "football_ground", "cricket_ground", "courts",
                                                    "swimming_pool", "garden", "pond", "pod_stop", "hover_court"};
    return uses;
}

std::vector<std::string> CheckCampusPlan(const CampusPlan& plan)
{
    std::vector<std::string> problems;
    if (plan.Boundary.size() < 3)
    {
        problems.push_back("the campus has no boundary");
        return problems;
    }
    RuleSize(plan, problems);
    RuleGates(plan, problems);
    RuleFacilities(plan, problems);
    RuleBuildings(plan, problems);
    RuleSpace(plan, problems);
    RuleDevices(plan, problems);
    CampusGrid grid(plan.Boundary);
    RuleWalk(plan, grid, problems);
    RuleTrees(plan, grid, problems);
    return problems;
}

std::vector<std::string> CheckCampusForSchool(const CampusPlan& plan, const SchoolProfile& school)
{
    std::vector<std::string> problems;
    if (plan.InstitutionId != school.InstitutionId)
        problems.push_back("the plan belongs to " + plan.InstitutionId);
    if (static_cast<std::int64_t>(plan.CountRooms("classroom")) * school.ClassSize < school.Pupils)
        problems.push_back("there are classrooms for " + std::to_string(plan.CountRooms("classroom") * school.ClassSize) + " of " + std::to_string(school.Pupils) + " pupils");
    return problems;
}

std::int32_t CampusLikenessPercent(const CampusPlan& a, const CampusPlan& b)
{
    const std::vector<std::uint8_t> first = RuleSketch(a);
    const std::vector<std::uint8_t> second = RuleSketch(b);
    std::int32_t same = 0;
    std::int32_t used = 0;
    for (std::size_t i = 0; i < first.size(); ++i)
    {
        used += first[i] != 0 || second[i] != 0 ? 1 : 0;
        same += first[i] != 0 && first[i] == second[i] ? 1 : 0;
    }
    return used == 0 ? 100 : same * 100 / used;
}
} // namespace PerfectWorld
