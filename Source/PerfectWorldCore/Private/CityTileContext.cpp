#include "CityFrame.h"
#include "CityTileWork.h"
#include "NeighbourhoodPlan.h"

#include <algorithm>
#include <cmath>
#include <cstddef>
#include <limits>
#include <utility>

namespace PerfectWorld::CityTileWork
{
namespace
{
constexpr std::int32_t CtcShapeCell = 1600;
constexpr std::int32_t CtcHouseCell = 3200;
/** How far beside a river or canal the ground is shaped. */
constexpr double CtcWaterReach = 30000.0;
constexpr double CtcParcelBlend = 6000.0;
constexpr double CtcPadBlend = 2000.0;
constexpr std::int32_t CtcJoinReach = 12000;
/** Houses this near to the tile still matter for party walls and bridge widths. */
constexpr std::int32_t CtcHouseMargin = 6000;

/** Lowest number wins where areas lie over each other. */
int CtcRank(CityTileSurface surface)
{
    switch (surface)
    {
    case CityTileSurface::Nabapara: return 0;
    case CityTileSurface::UnderRamp: return 1;
    case CityTileSurface::GatePlot: return 2;
    case CityTileSurface::MainRoad: return 3;
    case CityTileSurface::Lane: return 4;
    case CityTileSurface::FootStreet: return 5;
    case CityTileSurface::Track: return 6;
    case CityTileSurface::WaterBed:
    case CityTileSurface::WaterBank: return 7;
    case CityTileSurface::RailBed: return 8;
    case CityTileSurface::Footpath: return 9;
    case CityTileSurface::Closed: return 10;
    case CityTileSurface::Cemetery: return 11;
    case CityTileSurface::Green: return 12;
    case CityTileSurface::Wood: return 13;
    case CityTileSurface::Wetland: return 14;
    case CityTileSurface::Farm: return 15;
    case CityTileSurface::RailLand: return 16;
    case CityTileSurface::Works: return 17;
    default: return 100;
    }
}

CityTileSurface CtcLand(CityPackLandKind kind)
{
    switch (kind)
    {
    case CityPackLandKind::Closed: return CityTileSurface::Closed;
    case CityPackLandKind::Park:
    case CityPackLandKind::Pitch:
    case CityPackLandKind::Grass:
    case CityPackLandKind::Scrub: return CityTileSurface::Green;
    case CityPackLandKind::Wood: return CityTileSurface::Wood;
    case CityPackLandKind::Farm: return CityTileSurface::Farm;
    case CityPackLandKind::Wetland:
    case CityPackLandKind::Mud: return CityTileSurface::Wetland;
    case CityPackLandKind::Cemetery: return CityTileSurface::Cemetery;
    case CityPackLandKind::Industrial:
    case CityPackLandKind::Construction: return CityTileSurface::Works;
    case CityPackLandKind::Railway: return CityTileSurface::RailLand;
    default: return CityTileSurface::Open;
    }
}

double CtcSmooth(double t)
{
    t = std::clamp(t, 0.0, 1.0);
    return t * t * (3.0 - 2.0 * t);
}

Ring CtcMove(const CityPackRing& ring, Point by)
{
    Ring out;
    out.reserve(ring.size());
    for (const CityPackPoint& p : ring)
        out.push_back({p.X + by.X, p.Y + by.Y});
    return out;
}

/** First ring positive, holes negative, whatever the file says. */
std::vector<Ring> CtcRings(const std::vector<CityPackRing>& rings, Point by)
{
    std::vector<Ring> out;
    for (const CityPackRing& ring : rings)
    {
        Ring moved = CtcMove(ring, by);
        if ((CityTilePlane::TwiceArea(moved) > 0) != out.empty())
            std::reverse(moved.begin(), moved.end());
        out.push_back(std::move(moved));
    }
    return out;
}

bool CtcBoxesMeet(Point lowA, Point highA, Point lowB, Point highB)
{
    return lowA.X <= highB.X && lowB.X <= highA.X && lowA.Y <= highB.Y && lowB.Y <= highA.Y;
}

/** Calls the function for every neighbour that exists, with its offset. */
template <typename Function>
void CtcEachPack(const CityTileInput& input, Function&& call)
{
    for (int i = 0; i < 9; ++i)
        if (const CityPackTile* pack = input.Around[static_cast<std::size_t>(i)])
            call(*pack, Point{(i % 3 - 1) * TileCm, (i / 3 - 1) * TileCm}, i == 4);
}
} // namespace

CityTileSurface SurfaceOf(CityPackRoadClass kind)
{
    if (kind <= CityPackRoadClass::TertiaryLink)
        return CityTileSurface::MainRoad;
    if (kind <= CityPackRoadClass::Road)
        return CityTileSurface::Lane;
    return kind == CityPackRoadClass::Track ? CityTileSurface::Track : CityTileSurface::FootStreet;
}

std::int32_t FootpathWidth(const CityPackRoad& road)
{
    if (road.Tight || road.Passage || road.Bridge)
        return 0;
    switch (road.Class)
    {
    case CityPackRoadClass::Motorway:
    case CityPackRoadClass::MotorwayLink: return 0;
    case CityPackRoadClass::Trunk:
    case CityPackRoadClass::Primary:
    case CityPackRoadClass::Secondary:
    case CityPackRoadClass::TrunkLink:
    case CityPackRoadClass::PrimaryLink:
    case CityPackRoadClass::SecondaryLink: return 200;
    case CityPackRoadClass::Tertiary:
    case CityPackRoadClass::TertiaryLink: return 150;
    case CityPackRoadClass::Unclassified:
    case CityPackRoadClass::Residential:
    case CityPackRoadClass::LivingStreet:
    case CityPackRoadClass::Service:
    case CityPackRoadClass::Road: return road.WidthCm >= 400 ? 100 : 0; // plan 5.4: under 4 m a drain edge, no footpath
    default: return 0;
    }
}

Shape MakeShape(std::vector<Ring> rings, Label kind)
{
    Shape shape;
    shape.Kind = kind;
    constexpr std::int32_t most = std::numeric_limits<std::int32_t>::max();
    shape.Low = {most, most};
    shape.High = {-most, -most};
    for (const Ring& ring : rings)
    {
        for (const Point p : ring)
        {
            shape.Low = {std::min(shape.Low.X, p.X), std::min(shape.Low.Y, p.Y)};
            shape.High = {std::max(shape.High.X, p.X), std::max(shape.High.Y, p.Y)};
        }
    }
    shape.Rings = std::move(rings);
    return shape;
}

std::uint32_t MixSeed(std::uint64_t value)
{
    value += 0x9E3779B97F4A7C15u;
    value = (value ^ (value >> 30)) * 0xBF58476D1CE4E5B9u;
    value = (value ^ (value >> 27)) * 0x94D049BB133111EBu;
    return static_cast<std::uint32_t>((value ^ (value >> 31)) >> 16);
}

Context::Context(const CityTileInput& input) : Input(&input), Tile(input.Around[4])
{
    const CityPackPoint corner = CityPackTileOrigin(Tile->Column, Tile->Row);
    Origin = {corner.X, corner.Y};
    const CityTileParcel parcel = NabaparaParcel();
    const Point shift{input.ParcelShift.X - Origin.X, input.ParcelShift.Y - Origin.Y};
    ParcelLow = {parcel.X0 + shift.X, parcel.Y0 + shift.Y};
    ParcelHigh = {parcel.X1 + shift.X, parcel.Y1 + shift.Y};
    Exit = {parcel.Exit.X + shift.X, parcel.Exit.Y + shift.Y};
    ExitWidth = parcel.ExitWidthCm;
    ExitFootpath = parcel.ExitFootpathCm;
    ReadWater();
    ReadPads();
    ReadRoads();
    FindJoin();
    ReadHouses();
    RemoveHouses();
    MakeDecks(*this);
    MakeShapes();
}

bool Context::InParcel(double x, double y, double margin) const
{
    return x > ParcelLow.X - margin && x < ParcelHigh.X + margin && y > ParcelLow.Y - margin && y < ParcelHigh.Y + margin;
}

bool Context::HasPack(double x, double y) const
{
    const int column = x < 0.0 ? 0 : x > TileCm ? 2 : 1;
    const int row = y < 0.0 ? 0 : y > TileCm ? 2 : 1;
    return x >= -TileCm && x <= 2 * TileCm && y >= -TileCm && y <= 2 * TileCm &&
        Input->Around[static_cast<std::size_t>(row * 3 + column)] != nullptr;
}

double Context::MappedGround(double x, double y) const
{
    const int column = x < 0.0 ? 0 : x > TileCm ? 2 : 1;
    const int row = y < 0.0 ? 0 : y > TileCm ? 2 : 1;
    const CityPackTile* pack = Input->Around[static_cast<std::size_t>(row * 3 + column)];
    if (pack != nullptr)
        return pack->GroundAt(x - (column - 1) * TileCm, y - (row - 1) * TileCm) + PackZeroZ;
    return Tile->GroundAt(x, y) + PackZeroZ;
}

double Context::GroundBesideWater(double x, double y) const
{
    const double mapped = MappedGround(x, y);
    double nearest = CtcWaterReach;
    for (const Segment& shore : RiverShores)
    {
        if (x < std::min(shore.A.X, shore.B.X) - nearest || x > std::max(shore.A.X, shore.B.X) + nearest ||
            y < std::min(shore.A.Y, shore.B.Y) - nearest || y > std::max(shore.A.Y, shore.B.Y) + nearest)
            continue;
        nearest = std::min(nearest, CityTilePlane::DistanceToSegment(x, y, shore.A, shore.B));
    }
    if (nearest >= CtcWaterReach)
        return mapped;
    // The satellite heights are too rough for a canal bank (4 to 7 m above a tidal canal). Between a floor and a ceiling that open
    // up with distance the mapped height is kept; both run to infinity at the end of their reach, so there is no step.
    const double open = 0.04 * nearest / (1.0 - nearest / CtcWaterReach);
    return std::clamp(mapped, RiverZ + 70.0 - open, RiverZ + 270.0 + open);
}

double Context::Ground(double x, double y) const
{
    double ground = GroundBesideWater(x, y);
    for (const Pad& pad : Pads)
    {
        const double dx = x - pad.Centre.X, dy = y - pad.Centre.Y;
        const double along = std::abs(dx * pad.Cos + dy * pad.Sin) - pad.HalfWidth;
        const double across = std::abs(-dx * pad.Sin + dy * pad.Cos) - pad.HalfDepth;
        const double outside = std::hypot(std::max(along, 0.0), std::max(across, 0.0));
        if (outside < CtcPadBlend)
            ground = pad.Z + (ground - pad.Z) * CtcSmooth(outside / CtcPadBlend);
    }
    const double dx = std::max({static_cast<double>(ParcelLow.X) - x, x - ParcelHigh.X, 0.0});
    const double dy = std::max({static_cast<double>(ParcelLow.Y) - y, y - ParcelHigh.Y, 0.0});
    const double outside = std::hypot(dx, dy);
    if (outside < CtcParcelBlend)
        ground = NabaparaZ + (ground - NabaparaZ) * CtcSmooth(outside / CtcParcelBlend);
    return ground;
}

std::int32_t Context::GroundZ(Point p) const
{
    return static_cast<std::int32_t>(std::lround(Ground(p.X, p.Y)));
}

void Context::ReadWater()
{
    struct Area
    {
        bool River = false;
        bool Flat = true;
        Point Offset;
    };
    std::vector<Area> areas;
    CtcEachPack(*Input, [&](const CityPackTile& pack, Point offset, bool) {
        for (const CityPackArea<CityPackWaterKind>& water : pack.Water)
        {
            Area area;
            area.Offset = offset;
            area.River = water.Kind == CityPackWaterKind::River || water.Kind == CityPackWaterKind::Canal;
            for (const CityPackRing& ring : water.Rings)
                for (const CityPackPoint& p : ring)
                    if (p.X <= 0 || p.X >= TileCm || p.Y <= 0 || p.Y >= TileCm)
                        area.Flat = false;
            areas.push_back(area);
            Waters.push_back(MakeShape(CtcRings(water.Rings, offset), {CityTileSurface::WaterBed, -1}));
        }
    });
    // A lock basin that touches the canal has the canal's level.
    const std::vector<Area> mapped = areas;
    for (std::size_t i = 0; i < areas.size(); ++i)
        for (std::size_t j = 0; j < areas.size() && !areas[i].River; ++j)
            if (mapped[j].River && CtcBoxesMeet(Waters[i].Low, Waters[i].High, Waters[j].Low, Waters[j].High) &&
                CityTilePlane::RingsMeet(Waters[i].Rings[0], Waters[j].Rings[0]))
                areas[i].River = true;

    std::vector<std::pair<std::size_t, Segment>> shores;
    for (std::size_t i = 0; i < areas.size(); ++i)
    {
        const Point low = areas[i].Offset;
        const Point high{low.X + TileCm, low.Y + TileCm};
        for (const Ring& ring : Waters[i].Rings)
        {
            for (std::size_t k = 0; k < ring.size(); ++k)
            {
                const Point a = ring[k], b = ring[(k + 1) % ring.size()];
                if ((a.X == b.X && (a.X == low.X || a.X == high.X)) || (a.Y == b.Y && (a.Y == low.Y || a.Y == high.Y)))
                    continue; // only the tile's cut, not a shore
                std::vector<const Shape*> others;
                const Point from{std::min(a.X, b.X) - 10, std::min(a.Y, b.Y) - 10}, to{std::max(a.X, b.X) + 10, std::max(a.Y, b.Y) + 10};
                for (std::size_t j = 0; j < Waters.size(); ++j)
                    if (j != i && CtcBoxesMeet(from, to, Waters[j].Low, Waters[j].High))
                        others.push_back(&Waters[j]);
                const double dx = static_cast<double>(b.X) - a.X, dy = static_cast<double>(b.Y) - a.Y;
                const double length = std::hypot(dx, dy);
                const int parts = others.empty() ? 1 : std::max(1, static_cast<int>(std::ceil(length / 400.0)));
                Point last = a;
                for (int part = 1; part <= parts; ++part)
                {
                    const Point next = part == parts ? b
                        : Point{a.X + static_cast<std::int32_t>(std::lround(dx * part / parts)), a.Y + static_cast<std::int32_t>(std::lround(dy * part / parts))};
                    // Three centimetres outside, in 1/64 cm.
                    const std::int64_t x = (static_cast<std::int64_t>(last.X) + next.X) * 32 + std::llround(dy / length * 192.0);
                    const std::int64_t y = (static_cast<std::int64_t>(last.Y) + next.Y) * 32 - std::llround(dx / length * 192.0);
                    const bool joined = std::any_of(others.begin(), others.end(), [&](const Shape* other) { return CityTilePlane::Contains(other->Rings, x, y, 64); });
                    if (!joined && !(last == next))
                        shores.push_back({i, {last, next}});
                    last = next;
                }
            }
        }
    }
    for (const auto& [area, shore] : shores)
    {
        Shores.push_back(shore);
        if (areas[area].River)
            RiverShores.push_back(shore);
    }
    for (std::size_t i = 0; i < areas.size(); ++i)
    {
        if (areas[i].River)
            continue;
        Lake lake;
        lake.Flat = areas[i].Flat;
        if (lake.Flat)
        {
            double lowest = 1e9;
            for (const Point p : Waters[i].Rings[0])
                lowest = std::min(lowest, GroundBesideWater(p.X, p.Y));
            lake.Z = static_cast<std::int32_t>(std::lround(lowest)) - 60;
        }
        Waters[i].Kind.Water = static_cast<std::int32_t>(Lakes.size());
        Lakes.push_back(lake);
    }
}

void Context::ReadPads()
{
    if (Input->Gates == nullptr)
        return;
    for (const CityTileGatePlot& plot : *Input->Gates)
    {
        const CityFrame::CityPoint game = CityFrame::ToCity({plot.EastM, plot.NorthM});
        const double x = std::round(game.XCm) - Origin.X, y = std::round(game.YCm) - Origin.Y;
        if (!HasPack(x, y))
            continue;
        Pad pad;
        pad.Centre = {static_cast<std::int32_t>(x), static_cast<std::int32_t>(y)};
        // Clockwise from north on a north-up map is the turn from +X to +Y here.
        const double yaw = plot.YawDeg * 3.14159265358979323846 / 180.0;
        pad.Cos = std::cos(yaw);
        pad.Sin = std::sin(yaw);
        pad.HalfWidth = plot.WidthCm / 2;
        pad.HalfDepth = plot.DepthCm / 2;
        pad.Z = std::round(GroundBesideWater(x, y));
        constexpr std::array<std::array<int, 2>, 4> corners{{{-1, -1}, {1, -1}, {1, 1}, {-1, 1}}};
        for (const auto& corner : corners)
        {
            const double u = corner[0] * static_cast<double>(pad.HalfWidth), v = corner[1] * static_cast<double>(pad.HalfDepth);
            pad.Outline.push_back({pad.Centre.X + static_cast<std::int32_t>(std::lround(u * pad.Cos - v * pad.Sin)),
                                   pad.Centre.Y + static_cast<std::int32_t>(std::lround(u * pad.Sin + v * pad.Cos))});
        }
        Pads.push_back(std::move(pad));
    }
}

void Context::ReadRoads()
{
    CtcEachPack(*Input, [&](const CityPackTile& pack, Point offset, bool own) {
        for (const CityPackRoad& road : pack.Roads)
        {
            if (road.Tunnel)
                continue;
            Road one;
            one.Pack = &road;
            one.Own = own;
            const CityPackNode& a = pack.Nodes[road.NodeA];
            const CityPackNode& b = pack.Nodes[road.NodeB];
            one.KeyA = a.BorderKey;
            one.KeyB = b.BorderKey;
            const auto put = [&](CityPackPoint p) {
                const Point moved{p.X + offset.X, p.Y + offset.Y};
                if (one.Points.empty() || !(one.Points.back() == moved))
                    one.Points.push_back(moved);
            };
            put(a.At);
            for (const CityPackPoint& p : road.Inner)
                put(p);
            put(b.At);
            if (one.Points.size() > 1)
                Roads.push_back(std::move(one));
        }
    });
}

void Context::FindJoin()
{
    double best = CtcJoinReach;
    std::uint64_t way = 0;
    for (const Road& road : Roads)
    {
        if (road.Pack->Bridge || road.Pack->FootOnly || road.Pack->Private)
            continue;
        for (std::size_t i = 1; i < road.Points.size(); ++i)
        {
            Point a = road.Points[i - 1], b = road.Points[i];
            if (a.X > b.X)
                std::swap(a, b);
            if (Exit.X < a.X || Exit.X >= b.X)
                continue;
            const double y = (static_cast<double>(a.Y) - Exit.Y) +
                (static_cast<double>(b.Y) - a.Y) * (static_cast<double>(Exit.X) - a.X) / (static_cast<double>(b.X) - a.X);
            if (y > 0.0 && (y < best || (y == best && way != 0 && road.Pack->Way < way)))
            {
                best = y;
                way = road.Pack->Way;
            }
        }
    }
    if (way == 0)
        return;
    Report.Join.Found = true;
    Report.Join.Way = way;
    Report.Join.From = {Exit.X + Origin.X, Exit.Y + Origin.Y};
    Report.Join.To = {Exit.X + Origin.X, Exit.Y + Origin.Y + static_cast<std::int32_t>(std::lround(best))};
}

void Context::ReadHouses()
{
    const Point low{-CtcHouseMargin, -CtcHouseMargin}, high{TileCm + CtcHouseMargin, TileCm + CtcHouseMargin};
    CtcEachPack(*Input, [&](const CityPackTile& pack, Point offset, bool own) {
        for (std::size_t i = 0; i < pack.Buildings.size(); ++i)
        {
            const CityPackBuilding& building = pack.Buildings[i];
            if (building.Rings.empty() || building.Rings[0].size() < 3)
                continue;
            Shape shape = MakeShape(CtcRings(building.Rings, offset), {});
            if (!own && !CtcBoxesMeet(shape.Low, shape.High, low, high))
                continue;
            House house;
            house.Pack = &building;
            house.Source = static_cast<std::uint32_t>(i);
            house.Own = own;
            house.Low = shape.Low;
            house.High = shape.High;
            house.Rings = std::move(shape.Rings);
            double lowest = 1e9, sum = 0.0;
            for (const Point p : house.Rings[0])
            {
                const double z = Ground(p.X, p.Y);
                lowest = std::min(lowest, z);
                sum += z;
            }
            house.LowestGround = static_cast<std::int32_t>(std::floor(lowest));
            house.FloorZ = static_cast<std::int32_t>(std::lround(sum / static_cast<double>(house.Rings[0].size())));
            house.RoofZ = house.FloorZ + std::max(building.HeightCm, 250);
            Houses.push_back(std::move(house));
        }
    });
    const std::int32_t cells = TileCm / CtcHouseCell + 2;
    HouseCells.assign(static_cast<std::size_t>(cells * cells), {});
    for (std::size_t i = 0; i < Houses.size(); ++i)
    {
        const auto cell = [cells](std::int32_t v) { return std::clamp((v + CtcHouseCell) / CtcHouseCell, 0, cells - 1); };
        for (std::int32_t row = cell(Houses[i].Low.Y); row <= cell(Houses[i].High.Y); ++row)
            for (std::int32_t column = cell(Houses[i].Low.X); column <= cell(Houses[i].High.X); ++column)
                HouseCells[static_cast<std::size_t>(row * cells + column)].push_back(static_cast<std::int32_t>(i));
    }
}

std::vector<std::int32_t> Context::HousesNear(Point low, Point high) const
{
    const std::int32_t cells = TileCm / CtcHouseCell + 2;
    const auto cell = [cells](std::int32_t v) { return std::clamp((v + CtcHouseCell) / CtcHouseCell, 0, cells - 1); };
    std::vector<std::int32_t> out;
    for (std::int32_t row = cell(low.Y); row <= cell(high.Y); ++row)
        for (std::int32_t column = cell(low.X); column <= cell(high.X); ++column)
            for (const std::int32_t i : HouseCells[static_cast<std::size_t>(row * cells + column)])
                if (CtcBoxesMeet(Houses[static_cast<std::size_t>(i)].Low, Houses[static_cast<std::size_t>(i)].High, low, high))
                    out.push_back(i);
    std::sort(out.begin(), out.end());
    out.erase(std::unique(out.begin(), out.end()), out.end());
    return out;
}

void Context::RemoveHouses()
{
    std::vector<Ring> cleared;
    cleared.push_back({ParcelLow, {ParcelHigh.X, ParcelLow.Y}, ParcelHigh, {ParcelLow.X, ParcelHigh.Y}});
    for (const Pad& pad : Pads)
        cleared.push_back(pad.Outline);
    if (Report.Join.Found)
        cleared.push_back(CityTilePlane::Capsule(Exit, {Exit.X, Report.Join.To.Y - Origin.Y}, ExitWidth / 2 + ExitFootpath));
    for (const Ring& ring : cleared)
    {
        const Shape area = MakeShape({ring}, {});
        for (const std::int32_t i : HousesNear(area.Low, area.High))
        {
            House& house = Houses[static_cast<std::size_t>(i)];
            if (!house.Removed && CityTilePlane::RingsMeet(house.Rings[0], ring))
            {
                house.Removed = true;
                Report.BuildingsRemoved += house.Own ? 1u : 0u;
            }
        }
    }
}

void Context::MakeShapes()
{
    const Point low{0, 0}, high{TileCm, TileCm};
    const auto put = [&](std::vector<Ring> rings, Label kind) {
        Shape shape = MakeShape(std::move(rings), kind);
        if (CtcBoxesMeet(shape.Low, shape.High, low, high))
            Shapes.push_back(std::move(shape));
    };
    for (const Shape& water : Waters)
        put(water.Rings, water.Kind);
    for (const Segment& shore : Shores)
        put({CityTilePlane::Capsule(shore.A, shore.B, BankCm)}, {CityTileSurface::WaterBank, -1});
    for (const Road& road : Roads)
    {
        if (road.Pack->Bridge)
            continue;
        const std::int32_t half = std::max(road.Pack->WidthCm, 80) / 2;
        const std::int32_t path = FootpathWidth(*road.Pack);
        for (std::size_t i = 1; i < road.Points.size(); ++i)
        {
            put({CityTilePlane::Capsule(road.Points[i - 1], road.Points[i], half)}, {SurfaceOf(road.Pack->Class), -1});
            if (path > 0)
                put({CityTilePlane::Capsule(road.Points[i - 1], road.Points[i], half + path)}, {CityTileSurface::Footpath, -1});
        }
    }
    if (Report.Join.Found)
    {
        const Point to{Exit.X, Report.Join.To.Y - Origin.Y};
        put({CityTilePlane::Capsule(Exit, to, ExitWidth / 2)}, {CityTileSurface::MainRoad, -1});
        put({CityTilePlane::Capsule(Exit, to, ExitWidth / 2 + ExitFootpath)}, {CityTileSurface::Footpath, -1});
    }
    CtcEachPack(*Input, [&](const CityPackTile& pack, Point offset, bool) {
        for (const CityPackLine<CityPackRailClass>& rail : pack.Rails)
        {
            if (rail.Tunnel || (rail.Class != CityPackRailClass::Rail && rail.Class != CityPackRailClass::NarrowGauge &&
                                rail.Class != CityPackRailClass::LightRail && rail.Class != CityPackRailClass::Disused))
                continue;
            for (std::size_t i = 1; i < rail.Points.size(); ++i)
                put({CityTilePlane::Capsule({rail.Points[i - 1].X + offset.X, rail.Points[i - 1].Y + offset.Y},
                                            {rail.Points[i].X + offset.X, rail.Points[i].Y + offset.Y}, 170)},
                    {CityTileSurface::RailBed, -1});
        }
        for (const CityPackArea<CityPackLandKind>& land : pack.Land)
            if (CtcLand(land.Kind) != CityTileSurface::Open)
                put(CtcRings(land.Rings, offset), {CtcLand(land.Kind), -1});
    });
    for (const DeckPiece& piece : Decks)
        if (piece.Solid)
            put({DeckOutline(piece)}, {CityTileSurface::UnderRamp, -1});
    for (const Pad& pad : Pads)
        put({pad.Outline}, {CityTileSurface::GatePlot, -1});
    put({{ParcelLow, {ParcelHigh.X, ParcelLow.Y}, ParcelHigh, {ParcelLow.X, ParcelHigh.Y}}}, {CityTileSurface::Nabapara, -1});

    const std::int32_t cells = TileCm / CtcShapeCell;
    ShapeCells.assign(static_cast<std::size_t>(cells * cells), {});
    const auto cell = [cells](std::int32_t v) { return std::clamp(v / CtcShapeCell, 0, cells - 1); };
    for (std::size_t i = 0; i < Shapes.size(); ++i)
        for (std::int32_t row = cell(Shapes[i].Low.Y); row <= cell(Shapes[i].High.Y); ++row)
            for (std::int32_t column = cell(Shapes[i].Low.X); column <= cell(Shapes[i].High.X); ++column)
                ShapeCells[static_cast<std::size_t>(row * cells + column)].push_back(static_cast<std::int32_t>(i));
}

Label Context::LabelAt(std::int64_t x, std::int64_t y, std::int32_t scale) const
{
    const std::int32_t cells = TileCm / CtcShapeCell;
    const auto cell = [&](std::int64_t v) {
        return static_cast<std::int32_t>(std::clamp<std::int64_t>(v / (static_cast<std::int64_t>(CtcShapeCell) * scale), 0, cells - 1));
    };
    Label best;
    bool wet = false, beside = false;
    std::int32_t water = -1;
    for (const std::int32_t i : ShapeCells[static_cast<std::size_t>(cell(y) * cells + cell(x))])
    {
        const Shape& shape = Shapes[static_cast<std::size_t>(i)];
        const CityTileSurface kind = shape.Kind.Surface;
        const bool bank = kind == CityTileSurface::WaterBank, bed = kind == CityTileSurface::WaterBed;
        if (bank ? beside : bed ? wet && shape.Kind.Water <= water : CtcRank(kind) >= CtcRank(best.Surface))
            continue;
        if (x < static_cast<std::int64_t>(shape.Low.X) * scale || x > static_cast<std::int64_t>(shape.High.X) * scale ||
            y < static_cast<std::int64_t>(shape.Low.Y) * scale || y > static_cast<std::int64_t>(shape.High.Y) * scale ||
            !CityTilePlane::Contains(shape.Rings, x, y, scale))
            continue;
        if (bank)
            beside = true;
        else if (bed)
        {
            water = wet ? std::max(water, shape.Kind.Water) : shape.Kind.Water;
            wet = true;
        }
        else
            best = shape.Kind;
    }
    if (wet && CtcRank(CityTileSurface::WaterBed) < CtcRank(best.Surface))
        return {beside ? CityTileSurface::WaterBank : CityTileSurface::WaterBed, water};
    return best;
}

bool Context::InWater(Point p) const
{
    return std::any_of(Waters.begin(), Waters.end(), [p](const Shape& water) {
        return p.X >= water.Low.X && p.X <= water.High.X && p.Y >= water.Low.Y && p.Y <= water.High.Y &&
            CityTilePlane::Contains(water.Rings, p.X, p.Y, 1);
    });
}

std::int32_t Context::WaterZ(Point p, std::int32_t water) const
{
    if (water < 0)
        return RiverZ;
    const Lake& lake = Lakes[static_cast<std::size_t>(water)];
    return lake.Flat ? lake.Z : GroundZ(p) - 60;
}

std::int32_t Context::SheetZ(Point p, Label label) const
{
    switch (label.Surface)
    {
    case CityTileSurface::Nabapara: return NabaparaZ;
    case CityTileSurface::Footpath: return GroundZ(p) + FootpathCm;
    case CityTileSurface::UnderRamp: return GroundZ(p) - 20;
    case CityTileSurface::WaterBed: return WaterZ(p, label.Water) - WaterDepthCm;
    case CityTileSurface::WaterBank:
    {
        double nearest = BankCm;
        for (const Segment& shore : Shores)
        {
            if (p.X < std::min(shore.A.X, shore.B.X) - BankCm || p.X > std::max(shore.A.X, shore.B.X) + BankCm ||
                p.Y < std::min(shore.A.Y, shore.B.Y) - BankCm || p.Y > std::max(shore.A.Y, shore.B.Y) + BankCm)
                continue;
            nearest = std::min(nearest, CityTilePlane::DistanceToSegment(p.X, p.Y, shore.A, shore.B));
        }
        // Rounded ends of the bank lie a little inside its full width; count them as its foot.
        const double t = nearest <= 3.0 ? 0.0 : nearest >= BankCm * 0.93 ? 1.0 : nearest / BankCm;
        const double top = Ground(p.X, p.Y), foot = WaterZ(p, label.Water) - WaterDepthCm;
        return static_cast<std::int32_t>(std::lround(top + (foot - top) * t));
    }
    default: return GroundZ(p);
    }
}
} // namespace PerfectWorld::CityTileWork
