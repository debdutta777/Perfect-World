#include "CampusPlan.h"

#include "CampusGrid.h"
#include "ContentSchemaBuilders.h"

#include <algorithm>
#include <array>
#include <map>
#include <set>
#include <string>
#include <utility>

// Reads a campus_layout record and builds the finished plan. The rules that judge the result are in CampusPlanRules.cpp.
namespace PerfectWorld
{
using namespace CampusInternal;

namespace
{
constexpr std::int32_t PlanMetre = 100;
constexpr std::int32_t PlanStoreyCm = 400;
constexpr std::int32_t PlanPlinthCm = 45;
constexpr std::int32_t PlanRampSlope = 12;
constexpr std::int32_t PlanLandingCm = 250;
constexpr std::int32_t PlanDoorWidthCm = 200;
constexpr std::int32_t PlanLinkWidthCm = 300;
/** Wings longer than this get two doors on each side. */
constexpr std::int32_t PlanTwoDoorLengthCm = 5000;

struct PlanUse
{
    std::string_view Use;
    std::int32_t SquareMetres;
    bool GroundOnly;
};

/** Floor area of one room of each use, and whether it must be at ground level. */
constexpr std::array<PlanUse, 24> PlanUses{{
    {"classroom", 63, false}, {"science_lab", 110, false}, {"computer_lab", 90, false}, {"library", 450, false},
    {"auditorium", 1000, true}, {"canteen", 420, true}, {"medical_room", 60, true}, {"offices", 180, false},
    {"staff_room", 90, false}, {"art_room", 100, false}, {"music_room", 80, false}, {"workshop", 220, true},
    {"indoor_sports_hall", 1500, true}, {"gym", 300, true}, {"practice_hall", 1650, true}, {"hostel_room", 26, false},
    {"seminar_room", 60, false}, {"studio", 140, false}, {"observatory", 160, false}, {"boathouse", 260, true},
    {"stable", 400, true}, {"changing_room", 90, true}, {"rune_workshop", 220, true}, {"glasshouse", 360, true},
}};

struct PlanSurface
{
    std::string_view Use;
    CampusSurface Surface;
};

constexpr std::array<PlanSurface, 19> PlanSurfaces{{
    {"forecourt", CampusSurface::Paved}, {"assembly_ground", CampusSurface::Paved}, {"pod_stop", CampusSurface::Paved},
    {"plaza", CampusSurface::Paved}, {"parking", CampusSurface::Paved}, {"garden", CampusSurface::Soft},
    {"lawn", CampusSurface::Soft}, {"kitchen_garden", CampusSurface::Soft}, {"running_track", CampusSurface::Field},
    {"football_ground", CampusSurface::Field}, {"cricket_ground", CampusSurface::Field}, {"courts", CampusSurface::Field},
    {"swimming_pool", CampusSurface::Field}, {"hockey_ground", CampusSurface::Field}, {"riding_ground", CampusSurface::Field},
    {"archery_ground", CampusSurface::Field}, {"pond", CampusSurface::Water}, {"lake", CampusSurface::Water},
    {"hover_court", CampusSurface::Field},
}};

struct PlanSpecies
{
    std::string_view Name;
    std::int32_t CanopyCm;
    std::int32_t HeightCm;
};

constexpr std::array<PlanSpecies, 9> PlanTrees{{
    {"rain_tree", 1300, 1900}, {"banyan", 1400, 1700}, {"neem", 420, 1200}, {"krishnachura", 480, 950}, {"debdaru", 180, 1300},
    {"sal", 360, 1700}, {"mango", 450, 1000}, {"palm", 230, 1400}, {"jarul", 340, 900},
}};

template <typename T, std::size_t N>
const T* PlanFind(const std::array<T, N>& table, std::string_view name)
{
    for (const T& item : table)
        if ([&] { if constexpr (requires { item.Use; }) return item.Use; else return item.Name; }() == name)
            return &item;
    return nullptr;
}

std::string PlanText(const JsonValue& data, std::string_view name)
{
    const JsonValue* value = data.Find(name);
    return value != nullptr && value->IsString() ? value->String : std::string();
}

std::int32_t PlanInt(const JsonValue& data, std::string_view name, std::int32_t fallback = 0)
{
    const JsonValue* value = data.Find(name);
    return value != nullptr && value->Integer ? static_cast<std::int32_t>(*value->Integer) : fallback;
}

std::vector<std::int32_t> PlanInts(const JsonValue& data, std::string_view name)
{
    std::vector<std::int32_t> out;
    if (const JsonValue* value = data.Find(name); value != nullptr && value->IsArray())
        for (const JsonValue& item : value->Array)
            out.push_back(item.Integer ? static_cast<std::int32_t>(*item.Integer) : 0);
    return out;
}

const std::vector<JsonValue>& PlanObjects(const JsonValue& data, std::string_view name)
{
    static const std::vector<JsonValue> none;
    const JsonValue* value = data.Find(name);
    return value != nullptr && value->IsArray() ? value->Array : none;
}

std::vector<CampusPoint> PlanPoints(const std::vector<std::int32_t>& metres)
{
    std::vector<CampusPoint> out;
    for (std::size_t i = 0; i + 1 < metres.size(); i += 2)
        out.push_back({metres[i] * PlanMetre, metres[i + 1] * PlanMetre});
    return out;
}

CampusPoint PlanUnit(CampusPoint vector)
{
    const std::int64_t length = std::max<std::int64_t>(1, WholeRoot(static_cast<std::int64_t>(vector.X) * vector.X + static_cast<std::int64_t>(vector.Y) * vector.Y));
    return {static_cast<std::int32_t>(static_cast<std::int64_t>(vector.X) * 1000 / length), static_cast<std::int32_t>(static_cast<std::int64_t>(vector.Y) * 1000 / length)};
}

CampusPoint PlanMoved(CampusPoint from, CampusPoint unit, std::int32_t distance)
{
    return {from.X + static_cast<std::int32_t>(static_cast<std::int64_t>(unit.X) * distance / 1000), from.Y + static_cast<std::int32_t>(static_cast<std::int64_t>(unit.Y) * distance / 1000)};
}

/** A small steady mixer for planting; the same record always plants the same garden. */
std::uint32_t PlanMix(std::uint32_t seed, std::uint32_t a, std::uint32_t b)
{
    std::uint32_t h = seed * 0x9E3779B1U ^ (a + 0x7F4A7C15U) * 0x85EBCA77U ^ (b + 0x1B873593U) * 0xC2B2AE3DU;
    h ^= h >> 15;
    h *= 0x2C1B3C6DU;
    h ^= h >> 12;
    h *= 0x297A2D39U;
    return h ^ (h >> 15);
}

// ---- Buildings -----------------------------------------------------------------

std::int64_t PlanWingArea(const CampusWing& wing)
{
    return TwiceArea(wing.Outline) / 2 / (static_cast<std::int64_t>(PlanMetre) * PlanMetre);
}

/** Fills the ground floor with what must be there, then each floor in turn. 62% of a storeyed floor is rooms; the rest is verandah, stairs and toilets. */
void PlanPlaceRooms(CampusBuilding& building, const std::vector<std::pair<std::string, std::int32_t>>& wanted, std::vector<std::string>& problems)
{
    std::int64_t ground = 0;
    std::int64_t upper = 0;
    for (const CampusWing& wing : building.Wings)
    {
        upper += PlanWingArea(wing);
        ground += wing.IsArcade ? 0 : PlanWingArea(wing);
    }
    const std::int64_t usable = building.IsHall ? 92 : 62;
    std::vector<std::int64_t> space(static_cast<std::size_t>(building.Floors), upper * usable / 100);
    space.front() = ground * usable / 100;
    for (const bool groundOnly : {true, false})
        for (const auto& [use, count] : wanted)
        {
            const PlanUse* known = PlanFind(PlanUses, use);
            if (known == nullptr)
            {
                if (groundOnly) problems.push_back(building.Id + " has an unknown room use " + use);
                continue;
            }
            if (known->GroundOnly != groundOnly)
                continue;
            std::int32_t left = count;
            for (std::size_t floor = 0; floor < space.size() && left > 0; ++floor)
            {
                if (groundOnly && floor > 0)
                    break;
                const std::int32_t fits = std::min(left, static_cast<std::int32_t>(space[floor] / known->SquareMetres));
                if (fits <= 0)
                    continue;
                building.Rooms.push_back({use, static_cast<std::int32_t>(floor), fits});
                space[floor] -= static_cast<std::int64_t>(fits) * known->SquareMetres;
                left -= fits;
            }
            if (left > 0)
                problems.push_back(building.Id + " has no floor space for " + std::to_string(left) + " more " + use);
        }
}

void PlanReadBuilding(const JsonValue& data, CampusPlan& plan, std::vector<std::string>& problems)
{
    CampusBuilding building;
    building.Id = PlanText(data, "id");
    building.Name = PlanText(data, "name");
    const JsonValue* hall = data.Find("hall");
    const JsonValue* round = data.Find("round");
    building.IsHall = hall != nullptr && hall->Bool;
    building.Floors = building.IsHall ? 1 : std::max(1, PlanInt(data, "floors", 1));
    building.HeightCm = building.IsHall ? 1200 : building.Floors * PlanStoreyCm + PlanPlinthCm + 100;
    const std::int32_t turn = PlanInt(data, "turn");
    if (turn % 15 != 0)
        problems.push_back(building.Id + " must turn in steps of 15 degrees");
    struct Box { std::int32_t X, Y, W, D; bool Arcade; };
    std::vector<Box> boxes;
    const std::vector<std::int32_t> wingTurns = PlanInts(data, "wingTurns");
    building.OverId = PlanText(data, "over");
    for (const char* list : {"wings", "arcades"})
    {
        const std::vector<std::int32_t> numbers = PlanInts(data, list);
        if (numbers.size() % 4 != 0)
            problems.push_back(building.Id + " needs x, y, width and depth for each of its " + list);
        for (std::size_t i = 0; i + 3 < numbers.size(); i += 4)
            boxes.push_back({numbers[i] * PlanMetre, numbers[i + 1] * PlanMetre, numbers[i + 2] * PlanMetre, numbers[i + 3] * PlanMetre, std::string_view(list) == "arcades"});
    }
    if (boxes.empty() || std::any_of(boxes.begin(), boxes.end(), [](const Box& b) { return b.W < 5 * PlanMetre || b.D < 5 * PlanMetre; }))
    {
        problems.push_back(building.Id + " needs wings at least five metres deep");
        return;
    }
    if ((!wingTurns.empty() && wingTurns.size() != boxes.size()) || std::any_of(wingTurns.begin(), wingTurns.end(), [](std::int32_t t) { return t % 15 != 0; }))
    {
        problems.push_back(building.Id + " needs one turn, in steps of 15 degrees, for each wing");
        return;
    }
    // The whole building turns about the middle of its unturned outline.
    std::int32_t x0 = boxes[0].X, y0 = boxes[0].Y, x1 = x0, y1 = y0;
    for (const Box& b : boxes)
    {
        x0 = std::min(x0, b.X); y0 = std::min(y0, b.Y);
        x1 = std::max(x1, b.X + b.W); y1 = std::max(y1, b.Y + b.D);
    }
    const CampusPoint middle{(x0 + x1) / 2, (y0 + y1) / 2};
    for (std::size_t i = 0; i < boxes.size(); ++i)
    {
        const Box& b = boxes[i];
        const std::int32_t own = turn + (wingTurns.empty() ? 0 : wingTurns[i]);
        const CampusPoint offset = Turned({b.X + b.W / 2 - middle.X, b.Y + b.D / 2 - middle.Y}, turn);
        CampusWing wing;
        wing.Centre = {middle.X + offset.X, middle.Y + offset.Y};
        wing.LengthCm = std::max(b.W, b.D);
        wing.DepthCm = std::min(b.W, b.D);
        wing.TurnDegrees = own + (b.D > b.W ? 90 : 0);
        wing.IsArcade = b.Arcade;
        wing.Outline = round != nullptr && round->Bool ? OvalOutline(wing.Centre, wing.LengthCm, wing.DepthCm, wing.TurnDegrees)
                                                       : RectOutline(wing.Centre, wing.LengthCm, wing.DepthCm, wing.TurnDegrees);
        building.Wings.push_back(std::move(wing));
    }
    const JsonValue* uses = data.Find("uses");
    const std::vector<std::int32_t> counts = PlanInts(data, "counts");
    std::vector<std::pair<std::string, std::int32_t>> wanted;
    if (uses != nullptr && uses->IsArray())
        for (std::size_t i = 0; i < uses->Array.size(); ++i)
            wanted.emplace_back(uses->Array[i].String, i < counts.size() ? counts[i] : 0);
    if (wanted.empty() || wanted.size() != counts.size())
        problems.push_back(building.Id + " needs one count for each of its uses");
    PlanPlaceRooms(building, wanted, problems);
    std::int64_t footprint = 0;
    for (const CampusWing& wing : building.Wings)
        footprint += PlanWingArea(wing);
    building.LiftDiscs = building.Floors > 1 ? static_cast<std::int32_t>(1 + footprint / 1500) : 0;
    building.Stairs = building.Floors > 1 ? static_cast<std::int32_t>(2 + footprint / 1200) : 0;
    building.ToiletGroupsPerFloor = static_cast<std::int32_t>(1 + footprint / 1500);
    plan.Buildings.push_back(std::move(building));
}

/** A door in the middle of each long side (two on a long wing), wherever the space in front is open. */
void PlanPlaceDoors(CampusPlan& plan)
{
    const auto open = [&plan](CampusPoint landing, const std::string& over) {
        if (!PointInPolygon(plan.Boundary, landing) || BoundaryDistance(plan.Boundary, landing) < 150)
            return false;
        const CampusOutline space = RectOutline(landing, 260, 260, 0);
        for (const CampusBuilding& other : plan.Buildings)
            for (const CampusWing& wing : other.Wings)
                if (!wing.IsArcade && OutlinesOverlap(space, wing.Outline, 5))
                    return false;
        return std::none_of(plan.Grounds.begin(), plan.Grounds.end(), [&](const CampusGround& ground) {
            return ground.Id != over && (ground.Surface == CampusSurface::Field || ground.Surface == CampusSurface::Water) && OutlinesOverlap(space, ground.Outline, 5);
        });
    };
    for (CampusBuilding& building : plan.Buildings)
        for (const CampusWing& wing : building.Wings)
        {
            if (wing.IsArcade)
                continue;
            const bool two = wing.LengthCm > PlanTwoDoorLengthCm;
            for (const std::int32_t side : {-1, 1})
                for (const std::int32_t along : two ? std::vector<std::int32_t>{-wing.LengthCm / 4, wing.LengthCm / 4} : std::vector<std::int32_t>{0})
                {
                    const CampusPoint wall = Turned({along, side * wing.DepthCm / 2}, wing.TurnDegrees);
                    CampusDoor door;
                    door.Position = {wing.Centre.X + wall.X, wing.Centre.Y + wall.Y};
                    door.Outward = PlanUnit(Turned({0, side * 1000}, wing.TurnDegrees));
                    door.Landing = PlanMoved(door.Position, door.Outward, PlanLandingCm);
                    door.WidthCm = PlanDoorWidthCm;
                    door.FloorAboveGroundCm = building.IsHall ? 0 : PlanPlinthCm;
                    door.RampLengthCm = door.FloorAboveGroundCm * PlanRampSlope;
                    if (open(door.Landing, building.OverId))
                        building.Doors.push_back(door);
                }
        }
}

// ---- Grounds, gates and paths -----------------------------------------------------

void PlanReadGround(const JsonValue& data, CampusPlan& plan, std::vector<std::string>& problems)
{
    CampusGround ground;
    ground.Id = PlanText(data, "id");
    ground.Use = PlanText(data, "use");
    ground.InsideId = PlanText(data, "inside");
    const std::string shape = PlanText(data, "shape");
    const std::vector<std::int32_t> box = PlanInts(data, "box");
    const PlanSurface* surface = PlanFind(PlanSurfaces, ground.Use);
    if (surface == nullptr || box.size() != 4)
    {
        problems.push_back("ground " + ground.Id + " needs a known use and a box of four numbers");
        return;
    }
    ground.Surface = surface->Surface;
    ground.Shape = shape == "oval" ? CampusShape::Oval : shape == "stadium" ? CampusShape::Stadium : CampusShape::Rect;
    ground.TurnDegrees = PlanInt(data, "turn");
    if (ground.TurnDegrees % 15 != 0)
        problems.push_back(ground.Id + " must turn in steps of 15 degrees");
    ground.WidthCm = box[2] * PlanMetre;
    ground.DepthCm = box[3] * PlanMetre;
    ground.Centre = {box[0] * PlanMetre + ground.WidthCm / 2, box[1] * PlanMetre + ground.DepthCm / 2};
    ground.Outline = ground.Shape == CampusShape::Oval      ? OvalOutline(ground.Centre, ground.WidthCm, ground.DepthCm, ground.TurnDegrees)
                     : ground.Shape == CampusShape::Stadium ? StadiumOutline(ground.Centre, ground.WidthCm, ground.DepthCm, ground.TurnDegrees)
                                                            : RectOutline(ground.Centre, ground.WidthCm, ground.DepthCm, ground.TurnDegrees);
    const bool track = ground.Use == "running_track";
    const CampusGround copy = ground;
    plan.Grounds.push_back(std::move(ground));
    if (track)
    {
        CampusGround football = copy;
        football.Id = copy.Id + "_football";
        football.Use = "football_ground";
        football.Shape = CampusShape::Rect;
        football.WidthCm = 10000;
        football.DepthCm = 6400;
        football.Outline = RectOutline(copy.Centre, football.WidthCm, football.DepthCm, copy.TurnDegrees);
        football.InsideId = copy.Id;
        plan.Grounds.push_back(std::move(football));
    }
}

void PlanReadGate(const JsonValue& data, CampusPlan& plan)
{
    CampusGate gate;
    gate.Id = PlanText(data, "id");
    gate.Role = PlanText(data, "role");
    gate.Position = {PlanInt(data, "x") * PlanMetre, PlanInt(data, "y") * PlanMetre};
    gate.WidthCm = PlanInt(data, "width") * PlanMetre;
    // Settle the gate onto its boundary side and face it out: the site lies to the left of each side.
    std::int32_t nearest = 1'000;
    for (std::size_t i = 0; i < plan.Boundary.size(); ++i)
    {
        const CampusPoint a = plan.Boundary[i];
        const CampusPoint b = plan.Boundary[(i + 1) % plan.Boundary.size()];
        const std::int32_t distance = SegmentDistance(a, b, gate.Position);
        if (distance < nearest)
        {
            nearest = distance;
            gate.Outward = PlanUnit({b.Y - a.Y, a.X - b.X});
        }
    }
    plan.Gates.push_back(std::move(gate));
}

void PlanReadPath(const JsonValue& data, CampusPlan& plan, std::vector<std::string>& problems)
{
    CampusPath path;
    path.Id = PlanText(data, "id");
    path.Kind = PlanText(data, "kind");
    path.WidthCm = PlanInt(data, "width") * PlanMetre;
    path.Points = PlanPoints(PlanInts(data, "points"));
    if (const std::vector<std::int32_t> ring = PlanInts(data, "ring"); ring.size() == 4)
    {
        path.Points = OvalOutline({ring[0] * PlanMetre, ring[1] * PlanMetre}, 2 * ring[2] * PlanMetre, 2 * ring[3] * PlanMetre, 0);
        path.Points.push_back(path.Points.front());
    }
    if (path.Points.size() < 2)
        problems.push_back("path " + path.Id + " needs two points or a ring of centre and two radii");
    plan.Paths.push_back(std::move(path));
}

void PlanReadDevice(const JsonValue& data, CampusPlan& plan, std::vector<std::string>& problems)
{
    CampusDevice device;
    device.Id = PlanText(data, "id");
    device.Kind = PlanText(data, "kind");
    device.GroundId = PlanText(data, "ground");
    device.FromId = PlanText(data, "from");
    device.ToId = PlanText(data, "to");
    device.Floor = PlanInt(data, "floor");
    device.RadiusCm = PlanInt(data, "radius") * PlanMetre;
    const std::vector<CampusPoint> at = PlanPoints(PlanInts(data, "at"));
    const std::vector<std::int32_t> box = PlanInts(data, "box");
    const bool bridge = device.Kind == "floating_bridge";
    if ((device.Kind == "heart_spire" && (at.size() != 1 || device.RadiusCm == 0)) || (bridge && at.size() != 2) || (device.Kind == "canopy" && box.size() != 4) ||
        (device.Kind == "rain_veil" && device.GroundId.empty()))
    {
        problems.push_back("device " + device.Id + " does not say where it is");
        return;
    }
    if (!at.empty())
        device.Position = at.front();
    if (bridge)
    {
        device.From = at[0];
        device.To = at[1];
        device.Position = {(at[0].X + at[1].X) / 2, (at[0].Y + at[1].Y) / 2};
    }
    if (device.Kind == "canopy")
    {
        const CampusOutline corners = RectOutline({box[0] * PlanMetre + box[2] * PlanMetre / 2, box[1] * PlanMetre + box[3] * PlanMetre / 2}, box[2] * PlanMetre, box[3] * PlanMetre, 0);
        device.Position = {(corners[0].X + corners[2].X) / 2, (corners[0].Y + corners[2].Y) / 2};
        device.Outline = PlanText(data, "shape") == "rect" ? corners : OvalOutline(device.Position, box[2] * PlanMetre, box[3] * PlanMetre, 0);
    }
    for (const CampusGround& ground : plan.Grounds)
        if (device.Kind == "rain_veil" && ground.Id == device.GroundId)
            device.Position = ground.Centre;
    plan.Devices.push_back(std::move(device));
}

/** Adds a step-free link wherever a gate, path, door or ground is not yet joined to the main gate's paving. */
void PlanJoinEverything(CampusPlan& plan)
{
    CampusGrid grid(plan.Boundary);
    PaintSolid(grid, plan);
    PaintPaving(grid, plan);
    const auto main = std::find_if(plan.Gates.begin(), plan.Gates.end(), [](const CampusGate& gate) { return gate.Role == "main"; });
    if (main == plan.Gates.end())
        return;
    grid.Flood(main->Position, 300);
    std::int32_t number = 0;
    const auto join = [&](const std::vector<std::int32_t>& cells) {
        if (std::any_of(cells.begin(), cells.end(), [&](std::int32_t cell) { return grid.Has(cell, CellReached); }))
            return;
        const std::vector<CampusPoint> way = grid.WayToReached(cells);
        if (way.empty())
            return; // CheckCampusPlan reports what cannot be reached
        CampusPath link;
        link.Id = "link_" + std::to_string(++number);
        link.Kind = "link";
        link.WidthCm = PlanLinkWidthCm;
        link.Points = way;
        if (link.Points.size() == 1)
            link.Points.push_back(link.Points.front());
        grid.PaintLine(link.Points, link.WidthCm / 2, CellPaved);
        for (const CampusPoint& point : link.Points)
            grid.Flood(point, 90);
        plan.Paths.push_back(std::move(link));
    };
    const std::size_t authored = plan.Paths.size();
    for (std::size_t i = 0; i < authored; ++i)
        join(grid.CellsNearPoint(plan.Paths[i].Points.empty() ? CampusPoint{} : plan.Paths[i].Points.front(), 150));
    for (const CampusGate& gate : plan.Gates)
        join(grid.CellsNearPoint(gate.Position, 250));
    for (const CampusBuilding& building : plan.Buildings)
        for (const CampusDoor& door : building.Doors)
            join(grid.CellsNearPoint(door.Landing, 90));
    for (const CampusGround& ground : plan.Grounds)
        if (ground.InsideId.empty())
            join(grid.CellsNearOutline(ground.Outline, ground.Surface == CampusSurface::Paved ? 0 : 180));
}

// ---- Planting --------------------------------------------------------------------

void PlanPlant(const JsonValue& data, CampusPlan& plan, std::vector<std::string>& problems)
{
    CampusGrid grid(plan.Boundary);
    for (const CampusBuilding& building : plan.Buildings)
        for (const CampusWing& wing : building.Wings)
            grid.PaintOutline(wing.Outline, 380, CellNoTree);
    for (const CampusGround& ground : plan.Grounds)
        if (ground.Surface != CampusSurface::Soft)
            grid.PaintOutline(ground.Outline, ground.Surface == CampusSurface::Water ? 100 : 230, CellNoTree);
    for (const CampusPath& path : plan.Paths)
        grid.PaintLine(path.Points, path.WidthCm / 2 + 110, CellNoTree);
    for (const CampusGate& gate : plan.Gates)
        grid.PaintDisc(gate.Position, gate.WidthCm / 2 + 500, CellNoTree);
    for (const CampusTree& tree : plan.Trees)
        grid.PaintDisc(tree.Position, tree.CanopyRadiusCm * 3 / 4, CellNoTree);
    for (const CampusDevice& device : plan.Devices)
    {
        if (device.Kind == "heart_spire")
            grid.PaintDisc(device.Position, device.RadiusCm + 500, CellNoTree);
        else if (device.Kind == "floating_bridge")
            grid.PaintLine({device.From, device.To}, 400, CellNoTree);
        else if (device.Kind == "canopy")
            grid.PaintOutline(device.Outline, 200, CellNoTree);
    }
    const auto seed = static_cast<std::uint32_t>(PlanInt(data, "seed", 1));
    const auto plant = [&](CampusPoint at, std::string_view name, std::int32_t gap) {
        const PlanSpecies* species = PlanFind(PlanTrees, name);
        const std::int32_t cell = grid.CellOf(at);
        if (species == nullptr || cell < 0 || !grid.Has(cell, CellInside) || grid.Has(cell, CellNoTree) || BoundaryDistance(plan.Boundary, at) < 180)
            return;
        // Every tree is its own size, within a tenth of its kind.
        const std::int32_t size = 90 + static_cast<std::int32_t>(PlanMix(seed, static_cast<std::uint32_t>(at.X), static_cast<std::uint32_t>(at.Y)) % 21U);
        plan.Trees.push_back({at, std::string(name), species->CanopyCm * size / 100, species->HeightCm * size / 100, false});
        grid.PaintDisc(at, gap, CellNoTree);
    };
    const std::string avenue = PlanText(data, "avenueTrees");
    const std::string edge = PlanText(data, "boundaryTrees");
    if (PlanFind(PlanTrees, avenue) == nullptr || PlanFind(PlanTrees, edge) == nullptr)
        problems.push_back("avenueTrees and boundaryTrees must name known trees");
    const auto row = [&](CampusPoint a, CampusPoint b, std::int32_t offset, std::int32_t spacing, std::string_view name) {
        const CampusPoint unit = PlanUnit({b.X - a.X, b.Y - a.Y});
        const CampusPoint left{-unit.Y, unit.X};
        const std::int32_t length = SegmentDistance(a, a, b);
        for (std::int32_t at = spacing / 2; at < length; at += spacing)
            plant(PlanMoved(PlanMoved(a, unit, at), left, offset), name, spacing / 2);
    };
    for (std::size_t i = 0; i < plan.Paths.size(); ++i)
    {
        const CampusPath path = plan.Paths[i];
        if (path.Kind != "avenue")
            continue;
        for (std::size_t p = 1; p < path.Points.size(); ++p)
            for (const std::int32_t side : {1, -1})
                row(path.Points[p - 1], path.Points[p], side * (path.WidthCm / 2 + 230), 900, avenue);
    }
    for (std::size_t i = 0; i < plan.Boundary.size(); ++i)
        row(plan.Boundary[i], plan.Boundary[(i + 1) % plan.Boundary.size()], 300, 1000, edge);
    for (const JsonValue& grove : PlanObjects(data, "groves"))
    {
        const std::vector<std::int32_t> box = PlanInts(grove, "box");
        const std::int32_t spacing = PlanInt(grove, "spacing", 8) * PlanMetre;
        const std::string species = PlanText(grove, "species");
        if (box.size() != 4 || PlanFind(PlanTrees, species) == nullptr)
        {
            problems.push_back("a grove needs a box of four numbers and a known tree");
            continue;
        }
        for (std::int32_t y = box[1] * PlanMetre + spacing / 2; y < (box[1] + box[3]) * PlanMetre; y += spacing)
            for (std::int32_t x = box[0] * PlanMetre + spacing / 2; x < (box[0] + box[2]) * PlanMetre; x += spacing)
            {
                const std::uint32_t mix = PlanMix(seed, static_cast<std::uint32_t>(x), static_cast<std::uint32_t>(y));
                const std::int32_t shift = spacing * 7 / 10;
                plant({x + static_cast<std::int32_t>(mix % static_cast<std::uint32_t>(shift)) - shift / 2,
                       y + static_cast<std::int32_t>((mix >> 13) % static_cast<std::uint32_t>(shift)) - shift / 2}, species, spacing / 2);
            }
    }
}
} // namespace

std::int32_t CampusPlan::CountRooms(std::string_view use) const noexcept
{
    std::int32_t count = 0;
    for (const CampusBuilding& building : Buildings)
        for (const CampusRooms& rooms : building.Rooms)
            count += rooms.Use == use ? rooms.Count : 0;
    return count;
}

const CampusGround* CampusPlan::FindGround(std::string_view use) const noexcept
{
    for (const CampusGround& ground : Grounds)
        if (ground.Use == use)
            return &ground;
    return nullptr;
}

const CampusDevice* CampusPlan::FindDevice(std::string_view kind) const noexcept
{
    for (const CampusDevice& device : Devices)
        if (device.Kind == kind)
            return &device;
    return nullptr;
}

namespace
{
CampusPlanResult PlanDraft(const ContentRecord& layout)
{
    const JsonValue& data = layout.Data;
    CampusPlanResult result;
    CampusPlan& plan = result.Plan;
    plan.Id = layout.Id;
    plan.InstitutionId = PlanText(data, "institution");
    plan.Name = PlanText(data, "name");
    plan.Style = PlanText(data, "style");
    plan.Idea = PlanText(data, "idea");
    plan.SizeClass = PlanText(data, "sizeClass");
    plan.Boundary = PlanPoints(PlanInts(data, "boundary"));
    const std::int64_t twice = TwiceArea(plan.Boundary);
    if (plan.Boundary.size() < 3 || twice <= 0)
    {
        result.Problems.push_back("the boundary must be at least three points, counter-clockwise");
        return result;
    }
    plan.AreaSquareMetres = twice / 2 / (static_cast<std::int64_t>(PlanMetre) * PlanMetre);
    for (const JsonValue& gate : PlanObjects(data, "gates"))
        PlanReadGate(gate, plan);
    for (const JsonValue& building : PlanObjects(data, "buildings"))
        PlanReadBuilding(building, plan, result.Problems);
    for (const JsonValue& ground : PlanObjects(data, "grounds"))
        PlanReadGround(ground, plan, result.Problems);
    for (const JsonValue& path : PlanObjects(data, "paths"))
        PlanReadPath(path, plan, result.Problems);
    for (const JsonValue& device : PlanObjects(data, "devices"))
        PlanReadDevice(device, plan, result.Problems);
    const std::string landmark = PlanText(data, "landmarkTree");
    const PlanSpecies* great = PlanFind(PlanTrees, landmark);
    if (great == nullptr)
        result.Problems.push_back("landmarkTree must name a known tree");
    for (const CampusPoint& at : PlanPoints(PlanInts(data, "landmarkAt")))
        plan.Trees.push_back({at, landmark, great != nullptr ? great->CanopyCm : 0, great != nullptr ? great->HeightCm : 0, true});
    PlanPlaceDoors(plan);
    PlanJoinEverything(plan);
    PlanPlant(data, plan, result.Problems);
    return result;
}

const ContentRecord* PlanLayoutOf(const ContentDb& content, const SchoolProfile& school)
{
    for (const ContentRecord* record : content.OfType("campus_layout"))
        if (PlanText(record->Data, "institution") == school.InstitutionId)
            return record;
    return nullptr;
}
} // namespace

CampusPlanResult BuildCampusPlan(const ContentRecord& layout)
{
    CampusPlanResult result = PlanDraft(layout);
    if (result.Plan.AreaSquareMetres > 0) // a boundary that cannot be read is already reported
        for (std::string& problem : CheckCampusPlan(result.Plan))
            result.Problems.push_back(std::move(problem));
    return result;
}

CampusPlanResult BuildSchoolCampus(const ContentDb& content, const SchoolProfile& school)
{
    if (const ContentRecord* record = PlanLayoutOf(content, school); record != nullptr)
    {
        CampusPlanResult result = BuildCampusPlan(*record);
        for (std::string& problem : CheckCampusForSchool(result.Plan, school))
            result.Problems.push_back(std::move(problem));
        return result;
    }
    CampusPlanResult missing;
    missing.Problems.push_back("no campus layout for " + school.InstitutionId);
    return missing;
}

CampusPlanResult DraftSchoolCampus(const ContentDb& content, const SchoolProfile& school)
{
    if (const ContentRecord* record = PlanLayoutOf(content, school); record != nullptr)
        return PlanDraft(*record);
    CampusPlanResult missing;
    missing.Problems.push_back("no campus layout for " + school.InstitutionId);
    return missing;
}

namespace ContentSchema
{
using namespace Build;

namespace
{
constexpr std::int64_t PlanMaxMetres = 2'000;

const TypeSchema& PlanGateSchema()
{
    static const TypeSchema s{"campus_gate", "", {
        Str("id", true), OneOf("role", true, {"main", "pod", "side"}), Int("x", true, 0, PlanMaxMetres), Int("y", true, 0, PlanMaxMetres),
        Int("width", true, 3, 14)}};
    return s;
}

const TypeSchema& PlanBuildingSchema()
{
    static const TypeSchema s{"campus_building", "", {
        Str("id", true), Str("name", true), Flag("hall", false), Flag("round", false), Int("floors", false, 1, 10), Int("turn", false, 0, 345),
        Ints("wings", true, 0, PlanMaxMetres), Ints("arcades", false, 0, PlanMaxMetres), Ints("wingTurns", false, 0, 345), Str("over", false), Strs("uses", true), Ints("counts", true, 1, 400)}};
    return s;
}

const TypeSchema& PlanGroundSchema()
{
    static const TypeSchema s{"campus_ground", "", {
        Str("id", true), Str("use", true), OneOf("shape", true, {"rect", "oval", "stadium"}), Ints("box", true, 0, PlanMaxMetres), Int("turn", false, 0, 345),
        Str("inside", false)}};
    return s;
}

const TypeSchema& PlanPathSchema()
{
    static const TypeSchema s{"campus_path", "", {
        Str("id", true), OneOf("kind", true, {"avenue", "road", "walk", "deck"}), Int("width", true, 3, 14), Ints("points", false, 0, PlanMaxMetres),
        Ints("ring", false, 1, PlanMaxMetres)}};
    return s;
}

const TypeSchema& PlanDeviceSchema()
{
    static const TypeSchema s{"campus_device", "", {
        Str("id", true), OneOf("kind", true, {"heart_spire", "rain_veil", "floating_bridge", "canopy"}), Ints("at", false, 0, PlanMaxMetres),
        Int("radius", false, 2, 9), Str("ground", false), Str("from", false), Str("to", false), Int("floor", false, 1, 9), Ints("box", false, 0, PlanMaxMetres),
        OneOf("shape", false, {"rect", "oval"})}};
    return s;
}

const TypeSchema& PlanGroveSchema()
{
    static const TypeSchema s{"campus_grove", "", {Ints("box", true, 0, PlanMaxMetres), Str("species", true), Int("spacing", true, 4, 30)}};
    return s;
}
} // namespace

const TypeSchema& CampusLayoutSchema()
{
    static const TypeSchema s{"campus_layout", "campus_layout.", Base({
        Str("name", true), Ref("institution", true, "institution"),
        OneOf("style", true, {"leaf_roof", "garden_tower", "solar_street", "river_docks", "stadium_rim", "lantern_houses", "light_shells",
                              "sun_petals", "particle_ring", "tree_houses", "lake_terraces", "floating_wings"}),
        OneOf("sizeClass", true, {"public", "private", "elite"}), Str("idea", true), Int("seed", true, 1, 1'000'000),
        Ints("boundary", true, 0, PlanMaxMetres), Obj("gates", true, &PlanGateSchema(), true), Obj("buildings", true, &PlanBuildingSchema(), true),
        Obj("grounds", true, &PlanGroundSchema(), true), Obj("paths", true, &PlanPathSchema(), true), Obj("devices", true, &PlanDeviceSchema(), true), Str("landmarkTree", true),
        Ints("landmarkAt", true, 0, PlanMaxMetres), Str("avenueTrees", true), Str("boundaryTrees", true), Obj("groves", false, &PlanGroveSchema(), true)})};
    return s;
}

/**
 * Data rules only: one layout per school and the right kind of school for the size. Building and walking twelve
 * whole plans on every load would slow the game's start, so the plans themselves are checked by CTest and pwcampus.
 */
void ValidateCampusLayoutSemantics(const ContentDb& db, std::vector<ContentIssue>& issues)
{
    std::set<std::string> schools;
    const ContentRecord* first = nullptr;
    for (const ContentRecord* record : db.OfType("campus_layout"))
    {
        first = first == nullptr ? record : first;
        const auto issue = [&](std::string message) { issues.push_back({record->File, record->Id, std::move(message)}); };
        const std::string school = PlanText(record->Data, "institution");
        if (!schools.insert(school).second)
            issue("a second campus layout for " + school);
        const ContentRecord* institution = db.Find(school);
        const std::string type = institution != nullptr ? PlanText(institution->Data, "schoolType") : std::string();
        const std::string size = PlanText(record->Data, "sizeClass");
        const bool isPublic = type == "school_type.government" || type == "school_type.government_aided";
        if (isPublic != (size == "public") || (size == "elite" && type != "school_type.private_premium"))
            issue("the size class " + size + " does not suit " + school);
    }
    if (first == nullptr)
        return;
    for (const ContentRecord* profile : db.OfType("school_profile"))
        if (schools.count(PlanText(profile->Data, "institution")) == 0)
            issues.push_back({first->File, profile->Id, "the school has no campus layout"});
}
} // namespace ContentSchema
} // namespace PerfectWorld
