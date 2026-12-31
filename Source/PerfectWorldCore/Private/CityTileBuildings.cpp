#include "CityTileWork.h"

#include <algorithm>
#include <cmath>
#include <cstddef>
#include <utility>

namespace PerfectWorld::CityTileWork
{
namespace
{
constexpr std::int32_t CtbParapetCm = 90;
constexpr std::int32_t CtbParapetThickCm = 15;
constexpr std::int32_t CtbFootCm = 50; // walls go this far into the ground
constexpr std::int64_t CtbShedTwiceArea = 2 * 2'000'000; // 200 square metres

/** One stretch of a building between two heights. */
struct CtbPart
{
    std::vector<Ring> Rings;
    std::int32_t Bottom = 0, Top = 0;
    bool Roof = true;
    bool Underside = false;
};

/** The outline moved inwards. Empty when the shape is too narrow or too crooked for it. */
Ring CtbInset(const Ring& ring, double by)
{
    const std::size_t n = ring.size();
    Ring out;
    for (std::size_t i = 0; i < n; ++i)
    {
        const Point p = ring[(i + n - 1) % n], q = ring[i], r = ring[(i + 1) % n];
        const double ax = static_cast<double>(q.X) - p.X, ay = static_cast<double>(q.Y) - p.Y;
        const double bx = static_cast<double>(r.X) - q.X, by2 = static_cast<double>(r.Y) - q.Y;
        const double la = std::hypot(ax, ay), lb = std::hypot(bx, by2);
        if (la < 1.0 || lb < 1.0)
            return {};
        // Inner side of an edge (dx, dy) is (-dy, dx).
        const double nx = -ay / la - by2 / lb, ny = ax / la + bx / lb;
        const double square = nx * nx + ny * ny;
        if (square < 0.15) // a needle point
            return {};
        out.push_back({q.X + static_cast<std::int32_t>(std::lround(nx * 2.0 * by / square)), q.Y + static_cast<std::int32_t>(std::lround(ny * 2.0 * by / square))});
    }
    for (std::size_t i = 0; i < n; ++i)
    {
        const Point a = ring[i], b = ring[(i + 1) % n], c = out[i], d = out[(i + 1) % n];
        if ((static_cast<std::int64_t>(b.X) - a.X) * (static_cast<std::int64_t>(d.X) - c.X) + (static_cast<std::int64_t>(b.Y) - a.Y) * (static_cast<std::int64_t>(d.Y) - c.Y) <= 0)
            return {};
    }
    return CityTilePlane::IsSimple(out) && CityTilePlane::TwiceArea(out) > 80'000 ? out : Ring{};
}

/** Takes out corners that hardly change the outline; gives the ring back unchanged when the result would cross itself. */
Ring CtbSimplify(const Ring& ring, double tolerance)
{
    Ring out = ring;
    for (bool changed = true; changed && out.size() > 4;)
    {
        changed = false;
        std::size_t best = 0;
        double least = tolerance;
        for (std::size_t i = 0; i < out.size(); ++i)
        {
            const double off = CityTilePlane::DistanceToSegment(out[i].X, out[i].Y, out[(i + out.size() - 1) % out.size()], out[(i + 1) % out.size()]);
            if (off < least)
            {
                least = off;
                best = i;
                changed = true;
            }
        }
        if (changed)
            out.erase(out.begin() + static_cast<std::ptrdiff_t>(best));
    }
    return CityTilePlane::IsSimple(out) && CityTilePlane::TwiceArea(out) > 0 ? out : ring;
}

/** The shape without the corridor, as closed outlines, found by dividing the plane and following the border of what stays. */
std::vector<std::vector<Ring>> CtbCut(const std::vector<Ring>& shape, const std::vector<Ring>& corridor)
{
    constexpr std::int32_t size = 60000;
    Point low = shape[0][0];
    for (const Point p : shape[0])
        low = {std::min(low.X, p.X), std::min(low.Y, p.Y)};
    low = {low.X - 5000, low.Y - 5000};
    const auto moved = [&](const std::vector<Ring>& rings) {
        std::vector<Ring> out = rings;
        for (Ring& ring : out)
            for (Point& p : ring)
                p = {p.X - low.X, p.Y - low.Y};
        return out;
    };
    const std::vector<Ring> body = moved(shape), way = moved(corridor);
    std::vector<Segment> lines;
    for (const std::vector<Ring>* rings : {&body, &way})
        for (const Ring& ring : *rings)
            for (std::size_t i = 0; i < ring.size(); ++i)
                lines.push_back({ring[i], ring[(i + 1) % ring.size()]});
    const CityTilePlane::Arrangement cut = CityTilePlane::Arrange(lines, size);
    const CityTilePlane::Triangulation plane = CityTilePlane::Triangulate({}, cut.Segments, {0, 0}, {size, size});
    std::vector<std::vector<Ring>> out;
    if (!cut.Settled || !plane.Complete)
        return out;
    std::vector<bool> stays(plane.Corners.size(), false);
    for (std::size_t t = 0; t < plane.Corners.size(); ++t)
    {
        std::int64_t x = 0, y = 0;
        for (const std::int32_t v : plane.Corners[t])
        {
            x += plane.Points[static_cast<std::size_t>(v)].X;
            y += plane.Points[static_cast<std::size_t>(v)].Y;
        }
        stays[t] = CityTilePlane::Contains(body, x, y, 3) &&
            std::none_of(way.begin(), way.end(), [&](const Ring& ring) { return CityTilePlane::Contains({ring}, x, y, 3); });
    }
    // Each connected remainder becomes its own part.
    std::vector<bool> seen(plane.Corners.size(), false);
    for (std::size_t start = 0; start < plane.Corners.size(); ++start)
    {
        if (!stays[start] || seen[start])
            continue;
        std::vector<std::size_t> patch{start};
        seen[start] = true;
        std::vector<std::pair<Point, Point>> border;
        for (std::size_t k = 0; k < patch.size(); ++k)
        {
            const std::size_t t = patch[k];
            for (std::size_t e = 0; e < 3; ++e)
            {
                const std::int32_t n = plane.Across[t][e];
                if (n >= 0 && stays[static_cast<std::size_t>(n)])
                {
                    if (!seen[static_cast<std::size_t>(n)])
                    {
                        seen[static_cast<std::size_t>(n)] = true;
                        patch.push_back(static_cast<std::size_t>(n));
                    }
                    continue;
                }
                border.push_back({plane.Points[static_cast<std::size_t>(plane.Corners[t][e])], plane.Points[static_cast<std::size_t>(plane.Corners[t][(e + 1) % 3])]});
            }
        }
        std::vector<Ring> rings;
        while (!border.empty())
        {
            Ring ring{border.back().first};
            Point next = border.back().second;
            border.pop_back();
            while (!(next == ring.front()))
            {
                ring.push_back(next);
                const auto found = std::find_if(border.begin(), border.end(), [&](const auto& line) { return line.first == next; });
                if (found == border.end())
                    return {};
                next = found->second;
                border.erase(found);
            }
            for (std::size_t i = 0; i < ring.size() && ring.size() > 3;)
            {
                if (CityTilePlane::Side(ring[(i + ring.size() - 1) % ring.size()], ring[i], ring[(i + 1) % ring.size()]) == 0)
                    ring.erase(ring.begin() + static_cast<std::ptrdiff_t>(i));
                else
                    ++i;
            }
            for (Point& p : ring)
                p = {p.X + low.X, p.Y + low.Y};
            rings.push_back(std::move(ring));
        }
        std::sort(rings.begin(), rings.end(), [](const Ring& a, const Ring& b) { return CityTilePlane::TwiceArea(a) > CityTilePlane::TwiceArea(b); });
        if (CityTilePlane::TwiceArea(rings[0]) > 20'000)
            out.push_back(std::move(rings));
    }
    return out;
}

/** Height up to which neighbours hide the whole wall. */
std::int32_t CtbCovered(const Context& c, std::int32_t self, Point a, Point b, std::int32_t bottom)
{
    const double dx = static_cast<double>(b.X) - a.X, dy = static_cast<double>(b.Y) - a.Y;
    const double length = std::hypot(dx, dy);
    if (length < 1.0)
        return bottom;
    std::int32_t covered = 1 << 30;
    const std::vector<std::int32_t> near = c.HousesNear({std::min(a.X, b.X) - 60, std::min(a.Y, b.Y) - 60}, {std::max(a.X, b.X) + 60, std::max(a.Y, b.Y) + 60});
    for (const double part : {0.1, 0.5, 0.9})
    {
        const std::int32_t x = static_cast<std::int32_t>(std::lround(a.X + dx * part + dy / length * 60.0));
        const std::int32_t y = static_cast<std::int32_t>(std::lround(a.Y + dy * part - dx / length * 60.0));
        std::int32_t here = bottom;
        for (const std::int32_t i : near)
        {
            const House& other = c.Houses[static_cast<std::size_t>(i)];
            if (i != self && !other.Removed && CityTilePlane::Contains(other.Rings, x, y, 1))
                here = std::max(here, other.RoofZ);
        }
        covered = std::min(covered, here);
    }
    return covered;
}

struct CtbLevelMaker
{
    const Context& C;
    CityTileLevel& Out;
    MeshMaker Roofs;

    void Walls(const Ring& ring, std::int32_t bottom, std::int32_t top, std::int32_t self, bool covered, CityTileWallKind kind)
    {
        const std::size_t n = ring.size();
        double whole = 0.0;
        for (std::size_t i = 0; i < n; ++i)
            whole += std::hypot(static_cast<double>(ring[(i + 1) % n].X) - ring[i].X, static_cast<double>(ring[(i + 1) % n].Y) - ring[i].Y);
        double done = 0.0;
        for (std::size_t i = 0; i < n; ++i)
        {
            const Point a = ring[i], b = ring[(i + 1) % n];
            const double dx = static_cast<double>(b.X) - a.X, dy = static_cast<double>(b.Y) - a.Y;
            const double length = std::hypot(dx, dy);
            CityTileWall wall;
            wall.X0 = a.X;
            wall.Y0 = a.Y;
            wall.X1 = b.X;
            wall.Y1 = b.Y;
            wall.ZBottom = bottom;
            wall.ZTop = top;
            wall.U0 = static_cast<std::int32_t>(std::lround(whole - done));
            done += length;
            wall.U1 = static_cast<std::int32_t>(std::lround(whole - done));
            wall.CoveredTo = covered ? std::clamp(CtbCovered(C, self, a, b, bottom), bottom, top) : bottom;
            wall.NormalX = static_cast<float>(dy / length);
            wall.NormalY = static_cast<float>(-dx / length);
            wall.Building = static_cast<std::uint32_t>(Out.Buildings.size());
            wall.Kind = kind;
            Out.Walls.push_back(wall);
        }
    }

    void Flat(const std::vector<Ring>& rings, std::int32_t z, bool up, CityTileSurface surface)
    {
        for (const auto& t : CityTilePlane::FillShape(rings))
        {
            const CityTileVertex a{t[0].X, t[0].Y, z}, b{t[1].X, t[1].Y, z}, d{t[2].X, t[2].Y, z};
            if (up)
                Roofs.Triangle(a, b, d, surface);
            else
                Roofs.Triangle(a, d, b, surface);
        }
    }
};
} // namespace

void MakeBuildings(Context& c, CityTile& tile, SolidMaker& solids)
{
    std::vector<const Road*> passages;
    for (const Road& road : c.Roads)
        if (road.Pack->Passage && !road.Pack->Bridge)
            passages.push_back(&road);

    std::array<CtbLevelMaker, 3> makers{{{c, tile.Levels[0], {tile.Levels[0].Roofs}}, {c, tile.Levels[1], {tile.Levels[1].Roofs}}, {c, tile.Levels[2], {tile.Levels[2].Roofs}}}};
    for (std::size_t h = 0; h < c.Houses.size(); ++h)
    {
        const House& house = c.Houses[h];
        if (!house.Own || house.Removed)
            continue;
        const std::int32_t self = static_cast<std::int32_t>(h);
        const std::int64_t area = CityTilePlane::TwiceArea(house.Rings[0]);
        CityTileBuilding record;
        record.Source = house.Source;
        record.StyleSeed = MixSeed(house.Pack->Hash ^ (static_cast<std::uint64_t>(house.Pack->IdColumn & 255) << 56) ^ (static_cast<std::uint64_t>(house.Pack->IdRow & 255) << 48));
        record.Type = house.Pack->Type;
        record.Floors = std::max(1, house.Pack->Floors);
        record.FloorZ = house.FloorZ;
        record.RoofZ = house.RoofZ;
        const Point centre{(house.Low.X + house.High.X) / 2, (house.Low.Y + house.High.Y) / 2};
        const bool works = house.Pack->Type == CityPackBuildingType::Works ||
            (house.Pack->Type == CityPackBuildingType::Unknown && c.LabelAt(centre.X, centre.Y, 1).Surface == CityTileSurface::Works);
        record.Shed = house.Pack->Type == CityPackBuildingType::Roof || house.Pack->Type == CityPackBuildingType::Hut || (works && area > CtbShedTwiceArea);

        std::vector<Ring> corridor;
        for (const Road* road : passages)
        {
            const std::int32_t half = std::max(75, road->Pack->WidthCm / 2 + 10);
            for (std::size_t i = 1; i < road->Points.size(); ++i)
            {
                Ring piece = CityTilePlane::Capsule(road->Points[i - 1], road->Points[i], half);
                const Shape box = MakeShape({piece}, {});
                if (box.Low.X <= house.High.X && house.Low.X <= box.High.X && box.Low.Y <= house.High.Y && house.Low.Y <= box.High.Y &&
                    CityTilePlane::RingsMeet(piece, house.Rings[0]))
                    corridor.push_back(std::move(piece));
            }
        }

        const std::int32_t lift = house.Pack->MinHeightCm > 0 ? house.FloorZ + std::min(house.Pack->MinHeightCm, house.RoofZ - house.FloorZ - 30) : 0;
        const std::int32_t foot = house.Pack->MinHeightCm > 0 ? lift : house.LowestGround - CtbFootCm;
        for (std::size_t level = 0; level < makers.size(); ++level)
        {
            CtbLevelMaker& make = makers[level];
            const CityTileDetail detail = static_cast<CityTileDetail>(level);
            if (detail == CityTileDetail::Far && (area < 2 * 150'000 || house.RoofZ - house.FloorZ < 300)) // under 15 square metres
                continue;
            CityTileBuilding one = record;
            one.FirstWall = static_cast<std::uint32_t>(make.Out.Walls.size());
            one.FirstRoof = static_cast<std::uint32_t>(make.Out.Roofs.Surfaces.size());
            std::vector<Ring> rings = house.Rings;
            if (detail != CityTileDetail::Near)
            {
                rings = {CtbSimplify(house.Rings[0], detail == CityTileDetail::Middle ? 40.0 : 150.0)};
                if (detail == CityTileDetail::Middle)
                    rings.insert(rings.end(), house.Rings.begin() + 1, house.Rings.end());
                if (rings.size() > 1 && !std::all_of(rings.begin() + 1, rings.end(), [&](const Ring& hole) {
                        return std::all_of(hole.begin(), hole.end(), [&](Point p) { return CityTilePlane::Contains({rings[0]}, p.X, p.Y, 1); });
                    }))
                    rings = house.Rings;
            }
            const bool near = detail == CityTileDetail::Near;
            std::vector<CtbPart> parts;
            bool cutThrough = false;
            if (near && !house.BridgeWays.empty())
            {
                // Whole below the bridge, open above it. With a passage as well, both ways are cut from the ground to the roof.
                const bool below = corridor.empty() && house.BridgeFrom >= std::max(house.FloorZ, foot) + 250;
                if (below)
                    parts.push_back({rings, foot, std::min(house.BridgeFrom, house.RoofZ), true, house.Pack->MinHeightCm > 0});
                std::vector<Ring> ways = house.BridgeWays;
                ways.insert(ways.end(), corridor.begin(), corridor.end());
                if (!below || house.RoofZ > house.BridgeFrom)
                    for (const std::vector<Ring>& rest : CtbCut(rings, ways))
                        parts.push_back({rest, below ? house.BridgeFrom : foot, house.RoofZ, true, false});
                cutThrough = true;
                one.BridgeCut = true;
                one.Passage = !corridor.empty();
                ++c.Report.BridgeHousesCut;
                if (parts.empty()) // nothing is left beside the bridge
                    continue;
            }
            else if (near && !corridor.empty())
            {
                const std::int32_t clear = std::max(house.FloorZ, house.LowestGround) + PassageCm;
                const std::vector<std::vector<Ring>> lower = CtbCut(rings, corridor);
                const bool above = house.RoofZ >= clear + 60;
                for (const std::vector<Ring>& rest : lower)
                    parts.push_back({rest, foot, above ? clear : house.RoofZ, !above, false});
                if (above)
                    parts.push_back({rings, clear, house.RoofZ, true, true});
                cutThrough = true;
                one.Passage = true;
                ++c.Report.BuildingsCut;
            }
            else
                parts.push_back({rings, foot, house.RoofZ, true, house.Pack->MinHeightCm > 0});

            Ring inset;
            if (near && !record.Shed && !cutThrough && rings.size() == 1)
            {
                inset = CtbInset(rings[0], CtbParapetThickCm);
                c.Report.ParapetsLeftOut += inset.empty() ? 1u : 0u;
            }
            // Without its inner face the parapet still raises the outline, so the skyline is the same at every distance.
            const bool raised = !record.Shed && !cutThrough;
            one.ParapetCm = raised ? CtbParapetCm : 0;
            for (const CtbPart& part : parts)
            {
                const std::int32_t top = part.Top + (part.Roof && raised ? CtbParapetCm : 0);
                for (const Ring& ring : part.Rings)
                    make.Walls(ring, part.Bottom, top, self, near, CityTileWallKind::Front);
                if (part.Underside)
                    make.Flat(part.Rings, part.Bottom, false, CityTileSurface::Underside);
                if (part.Roof && !inset.empty())
                {
                    for (std::size_t i = 0; i < inset.size(); ++i)
                    {
                        const std::size_t j = (i + 1) % inset.size();
                        const Point a = part.Rings[0][i], b = part.Rings[0][j];
                        make.Roofs.Quad({a.X, a.Y, top}, {b.X, b.Y, top}, {inset[j].X, inset[j].Y, top}, {inset[i].X, inset[i].Y, top}, CityTileSurface::Coping);
                    }
                    Ring inward = inset;
                    std::reverse(inward.begin(), inward.end());
                    make.Walls(inward, part.Top, top, self, false, CityTileWallKind::ParapetInside);
                    make.Flat({inset}, part.Top, true, CityTileSurface::Roof);
                }
                else if (part.Roof)
                    make.Flat(part.Rings, top, true, CityTileSurface::Roof);
                if (near)
                    for (const Ring& piece : CityTilePlane::ConvexPieces(CityTilePlane::FillShape(part.Rings)))
                        solids.Column(CityTileSolidKind::Building, piece, part.Bottom, part.Roof && inset.empty() ? top : part.Top);
            }
            one.WallCount = static_cast<std::uint32_t>(make.Out.Walls.size()) - one.FirstWall;
            one.RoofCount = static_cast<std::uint32_t>(make.Out.Roofs.Surfaces.size()) - one.FirstRoof;
            make.Out.Buildings.push_back(one);
        }
    }
    for (CtbLevelMaker& make : makers)
        make.Roofs.Finish();
}
} // namespace PerfectWorld::CityTileWork
