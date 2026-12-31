#include "CityTileWork.h"

#include <algorithm>
#include <cmath>
#include <cstddef>
#include <map>
#include <utility>

namespace PerfectWorld::CityTileWork
{
namespace
{
using CityTilePlane::Side;
using CtgIndex = std::int32_t;

std::size_t CtgAt(CtgIndex i)
{
    return static_cast<std::size_t>(i);
}

bool CtgOnBorder(Point p)
{
    return p.X == 0 || p.X == TileCm || p.Y == 0 || p.Y == TileCm;
}

bool CtgSameBorder(Point a, Point b)
{
    return (a.X == b.X && (a.X == 0 || a.X == TileCm)) || (a.Y == b.Y && (a.Y == 0 || a.Y == TileCm));
}

/** What a level of detail keeps. */
Label CtgReduce(Label label, CityTileDetail detail)
{
    if (detail != CityTileDetail::Far)
        return label;
    switch (label.Surface)
    {
    case CityTileSurface::Footpath:
    case CityTileSurface::FootStreet:
    case CityTileSurface::Track:
    case CityTileSurface::RailBed:
    case CityTileSurface::RailLand:
    case CityTileSurface::Works: return {CityTileSurface::Open, -1};
    default: return label;
    }
}

struct CtgLevelRule
{
    double Tolerance = 0.0;   // cm an outline may move
    double SmallestCm2 = 0.0; // smaller patches join their neighbour
    std::int32_t Step = 0;    // height points
};

constexpr std::array<CtgLevelRule, 3> CtgRules{{{2.0, 900.0, 1600}, {25.0, 40000.0, 3200}, {100.0, 500000.0, 6400}}};

struct CtgSheet
{
    CityTilePlane::Triangulation Plane;
    std::vector<Label> Labels;
};

/** Boundary line with the label on its left and right, and the points it has swallowed. */
struct CtgLine
{
    CtgIndex A = 0, B = 0;
    Label Left, Right;
    std::vector<Point> Passed;
    bool Alive = true;
};

/** Gives small patches the label of the neighbour they share the longest line with. */
void CtgJoinSmall(const CityTilePlane::Triangulation& plane, std::vector<Label>& labels, double smallest)
{
    const std::size_t count = plane.Corners.size();
    std::vector<CtgIndex> patch(count, -1);
    std::vector<std::vector<CtgIndex>> members;
    std::vector<double> areas;
    for (std::size_t start = 0; start < count; ++start)
    {
        if (patch[start] >= 0)
            continue;
        const CtgIndex id = static_cast<CtgIndex>(members.size());
        members.push_back({static_cast<CtgIndex>(start)});
        patch[start] = id;
        double area = 0.0;
        bool fixed = labels[start].Surface == CityTileSurface::Nabapara || labels[start].Surface == CityTileSurface::GatePlot;
        for (std::size_t k = 0; k < members.back().size(); ++k)
        {
            const CtgIndex t = members.back()[k];
            const auto& v = plane.Corners[CtgAt(t)];
            area += static_cast<double>(Side(plane.Points[CtgAt(v[0])], plane.Points[CtgAt(v[1])], plane.Points[CtgAt(v[2])])) / 2.0;
            for (std::size_t e = 0; e < 3; ++e)
            {
                const CtgIndex n = plane.Across[CtgAt(t)][e];
                fixed = fixed || n < 0; // the tile's edge is shared with a neighbour: never changed
                if (n >= 0 && patch[CtgAt(n)] < 0 && labels[CtgAt(n)] == labels[start])
                {
                    patch[CtgAt(n)] = id;
                    members.back().push_back(n);
                }
            }
        }
        areas.push_back(fixed ? 1e18 : area);
    }
    std::vector<CtgIndex> order;
    for (std::size_t i = 0; i < members.size(); ++i)
        if (areas[i] < smallest)
            order.push_back(static_cast<CtgIndex>(i));
    std::stable_sort(order.begin(), order.end(), [&](CtgIndex a, CtgIndex b) { return areas[CtgAt(a)] < areas[CtgAt(b)]; });
    for (const CtgIndex id : order)
    {
        std::map<Label, double> beside;
        for (const CtgIndex t : members[CtgAt(id)])
        {
            for (std::size_t e = 0; e < 3; ++e)
            {
                const CtgIndex n = plane.Across[CtgAt(t)][e];
                if (n < 0 || patch[CtgAt(n)] == id || labels[CtgAt(n)].Surface == CityTileSurface::Nabapara ||
                    labels[CtgAt(n)].Surface == CityTileSurface::GatePlot)
                    continue;
                const Point a = plane.Points[CtgAt(plane.Corners[CtgAt(t)][e])], b = plane.Points[CtgAt(plane.Corners[CtgAt(t)][(e + 1) % 3])];
                beside[labels[CtgAt(n)]] += std::hypot(static_cast<double>(b.X) - a.X, static_cast<double>(b.Y) - a.Y);
            }
        }
        const auto best = std::max_element(beside.begin(), beside.end(), [](const auto& a, const auto& b) { return a.second < b.second; });
        if (best == beside.end())
            continue;
        const Label label = best->first;
        for (const CtgIndex t : members[CtgAt(id)])
            labels[CtgAt(t)] = label;
    }
}

/** Boundary lines between different labels, with needless points taken out. */
std::vector<CtgLine> CtgOutline(const CityTilePlane::Triangulation& plane, const std::vector<Label>& labels, double tolerance)
{
    std::vector<CtgLine> lines;
    std::vector<std::vector<CtgIndex>> at(plane.Points.size());
    for (std::size_t t = 0; t < plane.Corners.size(); ++t)
    {
        for (std::size_t e = 0; e < 3; ++e)
        {
            const CtgIndex n = plane.Across[t][e];
            if (n < static_cast<CtgIndex>(t) || labels[CtgAt(n)] == labels[t])
                continue;
            CtgLine line;
            line.A = plane.Corners[t][e];
            line.B = plane.Corners[t][(e + 1) % 3];
            line.Left = labels[t]; // the triangle lies on the positive side of its own edge
            line.Right = labels[CtgAt(n)];
            at[CtgAt(line.A)].push_back(static_cast<CtgIndex>(lines.size()));
            at[CtgAt(line.B)].push_back(static_cast<CtgIndex>(lines.size()));
            lines.push_back(std::move(line));
        }
    }
    constexpr std::int32_t cellCm = 400;
    constexpr std::int32_t cells = TileCm / cellCm + 1;
    std::vector<std::vector<CtgIndex>> grid(static_cast<std::size_t>(cells) * static_cast<std::size_t>(cells));
    std::vector<bool> used(plane.Points.size(), false);
    for (std::size_t p = 0; p < at.size(); ++p)
    {
        if (at[p].empty() && !CtgOnBorder(plane.Points[p]))
            continue;
        used[p] = true;
        grid[static_cast<std::size_t>(plane.Points[p].Y / cellCm * cells + plane.Points[p].X / cellCm)].push_back(static_cast<CtgIndex>(p));
    }
    const auto keep = [](Label label) {
        return label.Surface == CityTileSurface::Nabapara || label.Surface == CityTileSurface::GatePlot || label.Surface == CityTileSurface::UnderRamp;
    };
    for (bool changed = true; changed;)
    {
        changed = false;
        for (std::size_t p = 0; p < at.size(); ++p)
        {
            if (at[p].size() != 2 || CtgOnBorder(plane.Points[p]))
                continue;
            CtgLine& one = lines[CtgAt(at[p][0])];
            CtgLine& two = lines[CtgAt(at[p][1])];
            const CtgIndex middle = static_cast<CtgIndex>(p);
            const CtgIndex from = one.A == middle ? one.B : one.A;
            const CtgIndex to = two.A == middle ? two.B : two.A;
            if (from == to)
                continue;
            const Point a = plane.Points[CtgAt(from)], v = plane.Points[p], b = plane.Points[CtgAt(to)];
            const double allowed = keep(one.Left) || keep(one.Right) ? std::min(tolerance, 1.0) : tolerance;
            const auto close = [&](Point q) { return CityTilePlane::DistanceToSegment(q.X, q.Y, a, b) <= allowed; };
            if (!close(v) || !std::all_of(one.Passed.begin(), one.Passed.end(), close) || !std::all_of(two.Passed.begin(), two.Passed.end(), close))
                continue;
            if (CtgSameBorder(a, b) || std::any_of(at[CtgAt(from)].begin(), at[CtgAt(from)].end(), [&](CtgIndex l) {
                    return lines[CtgAt(l)].A == to || lines[CtgAt(l)].B == to;
                }))
                continue;
            // The corner may go when no other point lies in the triangle it cuts off: then no line can cross the new one.
            const std::int64_t turn = Side(a, v, b);
            const Point low{std::min({a.X, v.X, b.X}), std::min({a.Y, v.Y, b.Y})}, high{std::max({a.X, v.X, b.X}), std::max({a.Y, v.Y, b.Y})};
            bool free = true;
            for (std::int32_t row = low.Y / cellCm; row <= high.Y / cellCm && free; ++row)
            {
                for (std::int32_t column = low.X / cellCm; column <= high.X / cellCm && free; ++column)
                {
                    for (const CtgIndex other : grid[static_cast<std::size_t>(row * cells + column)])
                    {
                        if (other == middle || other == from || other == to || !used[CtgAt(other)])
                            continue;
                        const Point q = plane.Points[CtgAt(other)];
                        const std::int64_t s1 = Side(a, v, q), s2 = Side(v, b, q), s3 = Side(b, a, q);
                        const bool inside = turn > 0 ? s1 >= 0 && s2 >= 0 && s3 >= 0 : turn < 0 ? s1 <= 0 && s2 <= 0 && s3 <= 0
                            : s3 == 0 && q.X >= low.X && q.X <= high.X && q.Y >= low.Y && q.Y <= high.Y;
                        if (inside)
                        {
                            free = false;
                            break;
                        }
                    }
                }
            }
            if (!free)
                continue;
            if (one.A == middle)
            {
                std::swap(one.A, one.B);
                std::swap(one.Left, one.Right);
            }
            one.B = to;
            one.Passed.push_back(v);
            one.Passed.insert(one.Passed.end(), two.Passed.begin(), two.Passed.end());
            two.Alive = false;
            std::replace(at[CtgAt(to)].begin(), at[CtgAt(to)].end(), at[p][1], at[p][0]);
            at[p].clear();
            used[p] = false;
            changed = true;
        }
    }
    std::erase_if(lines, [](const CtgLine& line) { return !line.Alive; });
    return lines;
}

/** Labels of the final triangles: from the lines beside them, then spread over free edges. */
std::vector<Label> CtgSpread(const Context& context, CityTileDetail detail, const CityTilePlane::Triangulation& plane, const std::vector<Point>& points,
                             const std::vector<CtgLine>& lines)
{
    std::map<std::pair<Point, Point>, std::pair<Label, Label>> known;
    for (const CtgLine& line : lines)
    {
        known[{points[CtgAt(line.A)], points[CtgAt(line.B)]}] = {line.Left, line.Right};
        known[{points[CtgAt(line.B)], points[CtgAt(line.A)]}] = {line.Right, line.Left};
    }
    std::vector<Label> labels(plane.Corners.size());
    std::vector<bool> done(plane.Corners.size(), false);
    std::vector<CtgIndex> open;
    for (std::size_t t = 0; t < plane.Corners.size(); ++t)
    {
        for (std::size_t e = 0; e < 3 && !done[t]; ++e)
        {
            if (!plane.Fixed[t][e])
                continue;
            const auto found = known.find({plane.Points[CtgAt(plane.Corners[t][e])], plane.Points[CtgAt(plane.Corners[t][(e + 1) % 3])]});
            if (found == known.end())
                continue;
            labels[t] = found->second.first;
            done[t] = true;
            open.push_back(static_cast<CtgIndex>(t));
        }
    }
    for (std::size_t k = 0; k < open.size(); ++k)
    {
        const std::size_t t = CtgAt(open[k]);
        for (std::size_t e = 0; e < 3; ++e)
        {
            const CtgIndex n = plane.Across[t][e];
            if (n < 0 || plane.Fixed[t][e] || done[CtgAt(n)])
                continue;
            labels[CtgAt(n)] = labels[t];
            done[CtgAt(n)] = true;
            open.push_back(n);
        }
    }
    for (std::size_t t = 0; t < plane.Corners.size(); ++t)
    {
        if (done[t]) // no outline near it: ask the map
            continue;
        const Point a = plane.Points[CtgAt(plane.Corners[t][0])], b = plane.Points[CtgAt(plane.Corners[t][1])], c = plane.Points[CtgAt(plane.Corners[t][2])];
        labels[t] = CtgReduce(context.LabelAt(static_cast<std::int64_t>(a.X) + b.X + c.X, static_cast<std::int64_t>(a.Y) + b.Y + c.Y, 3), detail);
    }
    return labels;
}

struct CtgHeights
{
    const Context& C;
    std::map<std::pair<Point, Label>, std::int32_t> Known;

    std::int32_t Z(Point p, Label label)
    {
        const auto [place, added] = Known.try_emplace({p, label}, 0);
        if (added)
            place->second = C.SheetZ(p, label);
        return place->second;
    }
};

CityTileVertex CtgVertex(Point p, std::int32_t z)
{
    return {p.X, p.Y, z};
}
} // namespace

bool MakeGround(Context& context, CityTile& tile, std::string& error)
{
    std::vector<Segment> outlines;
    for (const Shape& shape : context.Shapes)
        for (const Ring& ring : shape.Rings)
            for (std::size_t i = 0; i < ring.size(); ++i)
                outlines.push_back({ring[i], ring[(i + 1) % ring.size()]});
    const CityTilePlane::Arrangement cut = CityTilePlane::Arrange(outlines, TileCm);
    context.Report.PlanarRounds = static_cast<std::uint32_t>(cut.Rounds);
    if (!cut.Settled)
    {
        error = "the outlines of the tile do not settle";
        return false;
    }
    // The edge of the tile: every point where any outline meets it, and the height grid. Both tiles find the same points.
    std::vector<Point> edge = cut.Border;
    for (std::int32_t at = 0; at <= TileCm; at += CityPackTile::GroundStepCm)
    {
        edge.push_back({at, 0});
        edge.push_back({at, TileCm});
        edge.push_back({0, at});
        edge.push_back({TileCm, at});
    }
    std::sort(edge.begin(), edge.end());
    edge.erase(std::unique(edge.begin(), edge.end()), edge.end());

    CtgSheet fine;
    fine.Plane = CityTilePlane::Triangulate(edge, cut.Segments, {0, 0}, {TileCm, TileCm});
    if (!fine.Plane.Complete)
    {
        error = "the tile could not be divided into triangles";
        return false;
    }
    fine.Labels.reserve(fine.Plane.Corners.size());
    for (const auto& v : fine.Plane.Corners)
    {
        const Point a = fine.Plane.Points[CtgAt(v[0])], b = fine.Plane.Points[CtgAt(v[1])], c = fine.Plane.Points[CtgAt(v[2])];
        fine.Labels.push_back(context.LabelAt(static_cast<std::int64_t>(a.X) + b.X + c.X, static_cast<std::int64_t>(a.Y) + b.Y + c.Y, 3));
    }

    CtgHeights heights{context, {}};
    std::map<std::pair<Point, Point>, Label> edgeLabels; // the agreed profile between two edge points
    const auto agreed = [&](Point a, Point b) {
        const auto key = a < b ? std::pair{a, b} : std::pair{b, a};
        const auto [place, added] = edgeLabels.try_emplace(key, Label{});
        if (added)
            place->second = context.LabelAt(static_cast<std::int64_t>(a.X) + b.X, static_cast<std::int64_t>(a.Y) + b.Y, 2);
        return place->second;
    };

    for (std::size_t level = 0; level < tile.Levels.size(); ++level)
    {
        const CityTileDetail detail = static_cast<CityTileDetail>(level);
        const CtgLevelRule rule = CtgRules[level];
        std::vector<Label> labels = fine.Labels;
        for (Label& label : labels)
            label = CtgReduce(label, detail);
        CtgJoinSmall(fine.Plane, labels, rule.SmallestCm2);
        const std::vector<CtgLine> lines = CtgOutline(fine.Plane, labels, rule.Tolerance);

        std::vector<Segment> kept;
        std::vector<Point> points = edge;
        for (const CtgLine& line : lines)
            kept.push_back({fine.Plane.Points[CtgAt(line.A)], fine.Plane.Points[CtgAt(line.B)]});
        for (std::int32_t y = rule.Step; y < TileCm; y += rule.Step)
            for (std::int32_t x = rule.Step; x < TileCm; x += rule.Step)
                if (!context.InParcel(x, y))
                    points.push_back({x, y});
        if (detail == CityTileDetail::Near)
            for (std::int32_t y = 400; y < TileCm; y += 800)
                for (std::int32_t x = 400; x < TileCm; x += 800)
                    if (context.InParcel(x, y, 6000.0) && !context.InParcel(x, y))
                        points.push_back({x, y});
        const CityTilePlane::Triangulation plane = CityTilePlane::Triangulate(points, kept, {0, 0}, {TileCm, TileCm});
        if (!plane.Complete)
        {
            error = "level " + std::to_string(level) + " could not be divided into triangles";
            return false;
        }
        const std::vector<Label> surface = CtgSpread(context, detail, plane, fine.Plane.Points, lines);

        CityTileLevel& out = tile.Levels[level];
        MeshMaker ground{out.Ground};
        MeshMaker water{out.Water};
        for (std::size_t t = 0; t < plane.Corners.size(); ++t)
        {
            const Label mine = surface[t];
            std::array<Point, 3> p;
            for (std::size_t e = 0; e < 3; ++e)
                p[e] = plane.Points[CtgAt(plane.Corners[t][e])];
            ground.Triangle(CtgVertex(p[0], heights.Z(p[0], mine)), CtgVertex(p[1], heights.Z(p[1], mine)), CtgVertex(p[2], heights.Z(p[2], mine)), mine.Surface);
            if (mine.Surface == CityTileSurface::WaterBed || mine.Surface == CityTileSurface::WaterBank)
                water.Triangle(CtgVertex(p[0], context.WaterZ(p[0], mine.Water)), CtgVertex(p[1], context.WaterZ(p[1], mine.Water)),
                               CtgVertex(p[2], context.WaterZ(p[2], mine.Water)), CityTileSurface::Water);
            for (std::size_t e = 0; e < 3; ++e)
            {
                const CtgIndex n = plane.Across[t][e];
                if (n >= 0 && (n < static_cast<CtgIndex>(t) || surface[CtgAt(n)] == mine))
                    continue;
                const Point a = p[e], b = p[(e + 1) % 3];
                const Label other = n >= 0 ? surface[CtgAt(n)] : agreed(a, b);
                const std::int32_t za = heights.Z(a, mine), zb = heights.Z(b, mine), oa = heights.Z(a, other), ob = heights.Z(b, other);
                // Close the step between the two heights; the face looks to the lower side by itself.
                ground.Triangle(CtgVertex(a, oa), CtgVertex(b, ob), CtgVertex(b, zb), CityTileSurface::Kerb);
                ground.Triangle(CtgVertex(a, oa), CtgVertex(b, zb), CtgVertex(a, za), CityTileSurface::Kerb);
            }
        }
        if (detail == CityTileDetail::Near)
        {
            // Sort by 64 m part, the parcel last.
            CityTileMesh& mesh = out.Ground;
            const std::size_t count = mesh.Surfaces.size();
            std::vector<std::pair<std::int32_t, std::uint32_t>> order(count);
            for (std::size_t t = 0; t < count; ++t)
            {
                double x = 0.0, y = 0.0;
                for (std::size_t e = 0; e < 3; ++e)
                {
                    x += mesh.Vertices[mesh.Triangles[t * 3 + e]].X / 3.0;
                    y += mesh.Vertices[mesh.Triangles[t * 3 + e]].Y / 3.0;
                }
                order[t] = {mesh.Surfaces[t] == CityTileSurface::Nabapara ? CityTileCollision::Cells : CellOf(x, y), static_cast<std::uint32_t>(t)};
            }
            std::sort(order.begin(), order.end());
            CityTileMesh sorted;
            sorted.Vertices = std::move(mesh.Vertices);
            for (const auto& [cell, t] : order)
            {
                for (std::size_t e = 0; e < 3; ++e)
                    sorted.Triangles.push_back(mesh.Triangles[t * 3 + e]);
                sorted.Surfaces.push_back(mesh.Surfaces[t]);
                if (cell < CityTileCollision::Cells)
                    ++tile.Collision.GroundFirst[static_cast<std::size_t>(cell) + 1];
            }
            for (std::size_t i = 1; i < tile.Collision.GroundFirst.size(); ++i)
                tile.Collision.GroundFirst[i] += tile.Collision.GroundFirst[i - 1];
            mesh = std::move(sorted);
        }
        ground.Finish();
        water.Finish();
    }
    return true;
}
} // namespace PerfectWorld::CityTileWork
