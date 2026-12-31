#include "CityTileWork.h"

#include <algorithm>
#include <cmath>
#include <cstddef>
#include <limits>
#include <map>
#include <utility>

namespace PerfectWorld::CityTileWork
{
namespace
{
constexpr double CtdStation = 800.0;
constexpr double CtdGrade = 0.06;
/** Road surface of a flyover above the ground: 5.5 m clear and a deck of 0.9 m. */
constexpr std::int32_t CtdLevelCm = 640;
/** A shorter ramp may be this steep when the map shows a street below it. */
constexpr double CtdSteepGrade = 0.12;
/** Below this the ramp is filled; above it a walker passes under the slab with 2.1 m to spare. */
constexpr double CtdSolidBelow = 300.0;
constexpr double CtdSteepReach = 5000.0;
constexpr std::int32_t CtdLeastHalf = 150;
constexpr std::int32_t CtdRailHalf = 230;

using CtdNode = std::pair<Point, std::uint32_t>;

struct CtdNodeUse
{
    int Bridges = 0;
    int Streets = 0;
    /** Way to the end that decides the height here, and the grade from that end. */
    double ToGround = 1e9;
    double Grade = CtdGrade;
    std::int32_t End = -1;
    std::int32_t Half = 1 << 20;
    /** Highest rise here: the lowest bridge that arrives, and what a normal ramp gains from there. */
    double Cap = 1e9;
    /** The two directions through a node that joins exactly two bridge pieces. */
    std::vector<std::pair<double, double>> Leaving;
};

/** One bridge piece that leaves a fork. Left and right as seen from the fork. */
struct CtdBranch
{
    double Angle = 0.0;
    Point Left, Right, Next;
    std::int32_t Z = 0;
    double Rise = 0.0;
    std::int32_t RoadIndex = -1;
};

struct CtdLine
{
    std::vector<Point> Stations;
    std::vector<double> Along;
};

CtdLine CtdStations(const std::vector<Point>& points)
{
    CtdLine out;
    out.Stations.push_back(points[0]);
    out.Along.push_back(0.0);
    double sum = 0.0;
    for (std::size_t i = 1; i < points.size(); ++i)
    {
        const Point a = points[i - 1], b = points[i];
        const double dx = static_cast<double>(b.X) - a.X, dy = static_cast<double>(b.Y) - a.Y;
        const double length = std::hypot(dx, dy);
        const int parts = std::max(1, static_cast<int>(std::ceil(length / CtdStation)));
        for (int k = 1; k <= parts; ++k)
        {
            const Point p = k == parts ? b
                : Point{a.X + static_cast<std::int32_t>(std::lround(dx * k / parts)), a.Y + static_cast<std::int32_t>(std::lround(dy * k / parts))};
            if (p == out.Stations.back())
                continue;
            out.Stations.push_back(p);
            out.Along.push_back(sum + length * k / parts);
        }
        sum += length;
    }
    return out;
}

std::pair<double, double> CtdUnit(Point a, Point b)
{
    const double dx = static_cast<double>(b.X) - a.X, dy = static_cast<double>(b.Y) - a.Y;
    const double length = std::max(std::hypot(dx, dy), 1e-9);
    return {dx / length, dy / length};
}

double CtdBetween(Point a, Point b, Point p, Point q)
{
    if (CityTilePlane::SegmentsTouch(a, b, p, q))
        return 0.0;
    return std::min({CityTilePlane::DistanceToSegment(p.X, p.Y, a, b), CityTilePlane::DistanceToSegment(q.X, q.Y, a, b),
                     CityTilePlane::DistanceToSegment(a.X, a.Y, p, q), CityTilePlane::DistanceToSegment(b.X, b.Y, p, q)});
}

/** The house, with its parapet, reaches the deck. */
bool CtdReaches(const House& house, std::int32_t lowestDeck)
{
    return !house.Removed && house.RoofZ >= lowestDeck - 2 * SlabCm;
}

/** Marks houses that stand on the bridge's line or so near that no useful width would be left. They give way, not the bridge. */
void CtdMark(const Context& c, Point a, Point b, std::int32_t half, std::int32_t lowestDeck, std::vector<bool>& inTheWay)
{
    if (c.InParcel(a.X, a.Y, 50.0) && c.InParcel(b.X, b.Y, 50.0))
        return;
    const std::int32_t least = std::min(half, CtdLeastHalf) + 10;
    const Point low{std::min(a.X, b.X) - least, std::min(a.Y, b.Y) - least}, high{std::max(a.X, b.X) + least, std::max(a.Y, b.Y) + least};
    for (const std::int32_t i : c.HousesNear(low, high))
    {
        const House& house = c.Houses[static_cast<std::size_t>(i)];
        if (inTheWay[static_cast<std::size_t>(i)] || !CtdReaches(house, lowestDeck))
            continue;
        bool meets = CityTilePlane::Contains(house.Rings, a.X, a.Y, 1);
        for (const Ring& ring : house.Rings)
            for (std::size_t k = 0; k < ring.size() && !meets; ++k)
                meets = CtdBetween(a, b, ring[k], ring[(k + 1) % ring.size()]) < least;
        inTheWay[static_cast<std::size_t>(i)] = meets;
    }
}

/** Half width between the centre line and the nearest house that reaches the deck and stays. */
std::int32_t CtdRoom(const Context& c, Point a, Point b, std::int32_t half, std::int32_t lowestDeck, const std::vector<bool>& inTheWay)
{
    double room = half;
    const Point low{std::min(a.X, b.X) - half, std::min(a.Y, b.Y) - half}, high{std::max(a.X, b.X) + half, std::max(a.Y, b.Y) + half};
    for (const std::int32_t i : c.HousesNear(low, high))
    {
        const House& house = c.Houses[static_cast<std::size_t>(i)];
        if (inTheWay[static_cast<std::size_t>(i)] || !CtdReaches(house, lowestDeck))
            continue;
        const Ring& ring = house.Rings[0];
        for (std::size_t k = 0; k < ring.size(); ++k)
        {
            room = std::min(room, CtdBetween(a, b, ring[k], ring[(k + 1) % ring.size()]) - 10.0);
        }
    }
    return std::max(std::min(half, CtdLeastHalf), static_cast<std::int32_t>(std::floor(room)));
}

Point CtdBeside(Point p, double nx, double ny, double by)
{
    return {p.X + static_cast<std::int32_t>(std::lround(nx * by)), p.Y + static_cast<std::int32_t>(std::lround(ny * by))};
}

/** Three or more branches: where two neighbours in the round lie more than half a turn apart, a triangle closes the gap between their square ends. */
void CtdForks(Context& c, const std::map<CtdNode, std::vector<CtdBranch>>& forks)
{
    for (const auto& [place, found] : forks)
    {
        std::vector<CtdBranch> branches = found;
        const Point at = place.first;
        std::sort(branches.begin(), branches.end(), [](const CtdBranch& a, const CtdBranch& b) {
            return a.Angle != b.Angle ? a.Angle < b.Angle : a.Next < b.Next;
        });
        // Both tiles of a fork on their edge see the same branches in the same order; the first one's owner makes the corner.
        for (std::size_t i = 0; i < branches.size(); ++i)
        {
            const CtdBranch& one = branches[i];
            const CtdBranch& next = branches[(i + 1) % branches.size()];
            // To the right of one, in the round, lies the left of the next. Below half a turn the two cover each other.
            const double turn = next.Angle - one.Angle + (i + 1 == branches.size() ? 6.283185307179586 : 0.0);
            if (turn <= 3.14159265 || CityTilePlane::Side(one.Right, next.Left, at) < 4000)
                continue;
            DeckPiece piece;
            piece.Left = {one.Right, next.Left};
            piece.Right = {at, at};
            piece.Middle = {at, at};
            piece.Z = {one.Z, one.Z};
            piece.Corner = true;
            const Road& road = c.Roads[static_cast<std::size_t>(branches[0].RoadIndex)];
            piece.Own = road.Own;
            piece.Pack = road.Pack;
            piece.Solid = one.Rise < CtdSolidBelow && !c.InWater(at) && !c.InWater(one.Right) && !c.InWater(next.Left);
            const Point low{c.ParcelLow.X - 50, c.ParcelLow.Y - 50}, high{c.ParcelHigh.X + 50, c.ParcelHigh.Y + 50};
            if (!CityTilePlane::RingsMeet(DeckOutline(piece), {low, {high.X, low.Y}, high, {low.X, high.Y}}))
                c.Decks.push_back(piece);
        }
    }
}

/** Houses that the finished bridges run through: small ones go, large ones are cut open (CityTileBuildings.cpp). */
void CtdOpenHouses(Context& c)
{
    constexpr std::int64_t smallTwiceArea = 2 * 1'000'000; // 100 square metres
    for (const DeckPiece& piece : c.Decks)
    {
        if (piece.Rail)
            continue;
        const Ring outline = DeckOutline(piece);
        const Shape box = MakeShape({outline}, {});
        const std::int32_t lowest = std::min(piece.Z[0], piece.Z[1]);
        for (const std::int32_t i : c.HousesNear(box.Low, box.High))
        {
            House& house = c.Houses[static_cast<std::size_t>(i)];
            if (!CtdReaches(house, lowest) || !CityTilePlane::RingsMeet(outline, house.Rings[0]))
                continue;
            if (CityTilePlane::TwiceArea(house.Rings[0]) < smallTwiceArea)
            {
                house.Removed = true;
                c.Report.BridgeHousesRemoved += house.Own ? 1u : 0u;
                continue;
            }
            const std::int32_t from = lowest - SlabCm - 10;
            house.BridgeFrom = house.BridgeWays.empty() ? from : std::min(house.BridgeFrom, from);
            if (piece.Corner)
                house.BridgeWays.push_back(outline);
            else
            {
                const double half = std::max(std::hypot(static_cast<double>(piece.Left[0].X) - piece.Right[0].X, static_cast<double>(piece.Left[0].Y) - piece.Right[0].Y),
                                             std::hypot(static_cast<double>(piece.Left[1].X) - piece.Right[1].X, static_cast<double>(piece.Left[1].Y) - piece.Right[1].Y)) / 2.0;
                house.BridgeWays.push_back(CityTilePlane::Capsule(piece.Middle[0], piece.Middle[1], static_cast<std::int32_t>(half) + 15));
            }
        }
    }
}
} // namespace

Ring DeckOutline(const DeckPiece& piece)
{
    if (piece.Corner)
        return {piece.Left[0], piece.Left[1], piece.Right[0]};
    return {piece.Left[0], piece.Left[1], piece.Right[1], piece.Right[0]};
}

double DeckTop(const DeckPiece& piece, double x, double y)
{
    const double dx = static_cast<double>(piece.Middle[1].X) - piece.Middle[0].X, dy = static_cast<double>(piece.Middle[1].Y) - piece.Middle[0].Y;
    const double square = dx * dx + dy * dy;
    if (piece.Corner || square < 1.0)
        return piece.Z[0];
    const double t = std::clamp(((x - piece.Middle[0].X) * dx + (y - piece.Middle[0].Y) * dy) / square, 0.0, 1.0);
    return piece.Z[0] + t * (piece.Z[1] - piece.Z[0]);
}

std::vector<std::pair<double, double>> OpenStretches(const Context& c, std::size_t index, std::size_t edge)
{
    constexpr double part = 50.0;
    constexpr double beside = 15.0;
    const DeckPiece& piece = c.Decks[index];
    const Ring ring = DeckOutline(piece);
    const Point a = ring[edge], b = ring[(edge + 1) % ring.size()];
    const double dx = static_cast<double>(b.X) - a.X, dy = static_cast<double>(b.Y) - a.Y;
    const double length = std::hypot(dx, dy);
    std::vector<std::pair<double, double>> out;
    if (length < 10.0)
        return out;
    struct Beside
    {
        const DeckPiece* Piece = nullptr;
        std::vector<Ring> Rings;
    };
    std::vector<Beside> others;
    const Point low{std::min(a.X, b.X) - 20, std::min(a.Y, b.Y) - 20}, high{std::max(a.X, b.X) + 20, std::max(a.Y, b.Y) + 20};
    for (std::size_t i = 0; i < c.Decks.size(); ++i)
    {
        if (i == index)
            continue;
        Ring other = DeckOutline(c.Decks[i]);
        const auto [x0, x1] = std::minmax_element(other.begin(), other.end(), [](Point p, Point q) { return p.X < q.X; });
        const auto [y0, y1] = std::minmax_element(other.begin(), other.end(), [](Point p, Point q) { return p.Y < q.Y; });
        if (x0->X <= high.X && x1->X >= low.X && y0->Y <= high.Y && y1->Y >= low.Y)
            others.push_back({&c.Decks[i], {std::move(other)}});
    }
    const double groundA = c.Ground(a.X, a.Y), groundB = c.Ground(b.X, b.Y); // even enough between them
    const int parts = std::max(1, static_cast<int>(std::ceil(length / part)));
    for (int k = 0; k < parts; ++k)
    {
        bool safe = true;
        for (const double inPart : {0.1, 0.5, 0.9})
        {
            const double t = (k + inPart) / parts;
            const double x = a.X + dx * t, y = a.Y + dy * t, z = DeckTop(piece, x, y);
            const Point p{static_cast<std::int32_t>(std::lround(x + dy / length * beside)), static_cast<std::int32_t>(std::lround(y - dx / length * beside))};
            bool held = groundA + (groundB - groundA) * t >= z - OpenDropCm && !c.InWater(p);
            for (const Beside& other : others)
            {
                if (held)
                    break;
                if (!CityTilePlane::Contains(other.Rings, p.X, p.Y, 1))
                    continue;
                // Another bridge at this height carries on, or its side stands in the way.
                const double top = DeckTop(*other.Piece, p.X, p.Y);
                held = top >= z - OpenDropCm && (other.Piece->Solid || top - SlabCm < z + HeadCm);
            }
            safe = safe && held;
        }
        if (safe)
            continue;
        const double from = static_cast<double>(k) / parts, to = static_cast<double>(k + 1) / parts;
        if (!out.empty() && out.back().second == from)
            out.back().second = to;
        else
            out.push_back({from, to});
    }
    return out;
}

void MakeDecks(Context& c)
{
    std::map<CtdNode, CtdNodeUse> nodes;
    std::vector<std::size_t> bridges;
    for (std::size_t i = 0; i < c.Roads.size(); ++i)
    {
        const Road& road = c.Roads[i];
        CtdNodeUse& a = nodes[{road.Points.front(), road.KeyA}];
        CtdNodeUse& b = nodes[{road.Points.back(), road.KeyB}];
        if (road.Pack->Bridge)
        {
            bridges.push_back(i);
            ++a.Bridges;
            ++b.Bridges;
            a.Leaving.push_back(CtdUnit(road.Points[0], road.Points[1]));
            b.Leaving.push_back(CtdUnit(road.Points.back(), road.Points[road.Points.size() - 2]));
        }
        else if (!road.Pack->FootOnly)
        {
            ++a.Streets;
            ++b.Streets;
        }
    }
    std::vector<CtdLine> lines;
    for (const std::size_t i : bridges)
        lines.push_back(CtdStations(c.Roads[i].Points));
    // A bridge comes down where it meets a street or simply ends; an end on the edge of a missing tile goes on unseen.
    std::int32_t ends = 0;
    for (auto& [place, use] : nodes)
        if (use.Bridges > 0 && (use.Streets > 0 || (use.Bridges == 1 && place.second == 0)))
            use.End = ends++;
    std::vector<double> grades(static_cast<std::size_t>(ends), CtdGrade);
    const auto spread = [&] {
        for (auto& [place, use] : nodes)
        {
            const bool end = use.Bridges > 0 && (use.Streets > 0 || (use.Bridges == 1 && place.second == 0));
            use.ToGround = end ? 0.0 : 1e9;
            use.Grade = end ? grades[static_cast<std::size_t>(use.End)] : CtdGrade;
        }
        for (bool changed = true; changed;)
        {
            changed = false;
            for (std::size_t k = 0; k < bridges.size(); ++k)
            {
                const Road& road = c.Roads[bridges[k]];
                CtdNodeUse& a = nodes[{road.Points.front(), road.KeyA}];
                CtdNodeUse& b = nodes[{road.Points.back(), road.KeyB}];
                const double length = lines[k].Along.back();
                for (const auto& [from, to] : {std::pair{&a, &b}, std::pair{&b, &a}})
                {
                    if ((from->ToGround + length) * from->Grade >= to->ToGround * to->Grade)
                        continue;
                    to->ToGround = from->ToGround + length;
                    to->Grade = from->Grade;
                    to->End = from->End;
                    changed = true;
                }
            }
        }
    };
    spread();
    // Where the map leads a street under a bridge close to its end, that end has to climb faster.
    for (std::size_t k = 0; k < bridges.size(); ++k)
    {
        const Road& road = c.Roads[bridges[k]];
        const CtdNodeUse& first = nodes[{road.Points.front(), road.KeyA}];
        const CtdNodeUse& last = nodes[{road.Points.back(), road.KeyB}];
        const CtdLine& line = lines[k];
        for (std::size_t s = 1; s < line.Stations.size(); ++s)
        {
            const Point a = line.Stations[s - 1], b = line.Stations[s];
            const std::array<std::pair<double, std::int32_t>, 2> runs{{{first.ToGround + line.Along[s - 1], first.End},
                                                                       {last.ToGround + line.Along.back() - line.Along[s], last.End}}};
            if (std::min(runs[0].first, runs[1].first) > CtdSteepReach)
                continue;
            for (const Road& under : c.Roads)
            {
                if (under.Pack->Bridge)
                    continue;
                for (std::size_t i = 1; i < under.Points.size(); ++i)
                {
                    const Point p = under.Points[i - 1], q = under.Points[i];
                    if (std::max(p.X, q.X) < std::min(a.X, b.X) || std::min(p.X, q.X) > std::max(a.X, b.X) || std::max(p.Y, q.Y) < std::min(a.Y, b.Y) ||
                        std::min(p.Y, q.Y) > std::max(a.Y, b.Y) || !CityTilePlane::SegmentsTouch(a, b, p, q))
                        continue;
                    // Room for the width of both: the clear height is needed some metres before the lines cross.
                    for (const auto& [run, end] : runs)
                        if (end >= 0 && run > 800.0 && run < CtdSteepReach)
                            grades[static_cast<std::size_t>(end)] = std::max(grades[static_cast<std::size_t>(end)], std::min(CtdSteepGrade, (CtdSolidBelow + 10.0) / (run - 400.0)));
                }
            }
        }
    }
    for (auto& [place, use] : nodes)
        use.End = -1;
    ends = 0;
    for (auto& [place, use] : nodes)
        if (use.Bridges > 0 && (use.Streets > 0 || (use.Bridges == 1 && place.second == 0)))
            use.End = ends++;
    spread();
    // Bridges of different layers that meet: the higher one comes down to the lower by a normal ramp, so that no step is left.
    const auto level = [](const Road& road) { return static_cast<double>(CtdLevelCm * std::max(1, road.Pack->Layer)); };
    for (const std::size_t i : bridges)
        for (const CtdNode& node : {CtdNode{c.Roads[i].Points.front(), c.Roads[i].KeyA}, CtdNode{c.Roads[i].Points.back(), c.Roads[i].KeyB}})
            nodes[node].Cap = std::min(nodes[node].Cap, level(c.Roads[i]));
    for (bool changed = true; changed;)
    {
        changed = false;
        for (std::size_t k = 0; k < bridges.size(); ++k)
        {
            const Road& road = c.Roads[bridges[k]];
            CtdNodeUse& a = nodes[{road.Points.front(), road.KeyA}];
            CtdNodeUse& b = nodes[{road.Points.back(), road.KeyB}];
            const double gain = lines[k].Along.back() * CtdGrade;
            for (const auto& [from, to] : {std::pair{&a, &b}, std::pair{&b, &a}})
            {
                if (from->Cap + gain >= to->Cap)
                    continue;
                to->Cap = from->Cap + gain;
                changed = true;
            }
        }
    }

    struct Profile
    {
        std::vector<std::int32_t> Z;
        std::vector<double> Rise;
        std::vector<std::int32_t> Half; // per piece
    };
    std::vector<Profile> profiles(bridges.size());
    std::map<CtdNode, std::vector<CtdBranch>> forks;
    std::vector<bool> inTheWay(c.Houses.size(), false);
    for (std::size_t k = 0; k < bridges.size(); ++k)
    {
        const Road& road = c.Roads[bridges[k]];
        const CtdLine& line = lines[k];
        CtdNodeUse& first = nodes[{road.Points.front(), road.KeyA}];
        CtdNodeUse& last = nodes[{road.Points.back(), road.KeyB}];
        Profile& profile = profiles[k];
        for (std::size_t s = 0; s < line.Stations.size(); ++s)
        {
            const double climb = std::min((first.ToGround + line.Along[s]) * first.Grade, (last.ToGround + (line.Along.back() - line.Along[s])) * last.Grade);
            const double rise = std::min({level(road), climb, first.Cap + line.Along[s] * CtdGrade, last.Cap + (line.Along.back() - line.Along[s]) * CtdGrade});
            profile.Rise.push_back(rise);
            profile.Z.push_back(static_cast<std::int32_t>(std::lround(c.Ground(line.Stations[s].X, line.Stations[s].Y) + rise)));
        }
        const std::int32_t half = std::max(road.Pack->WidthCm / 2, 60);
        for (std::size_t s = 1; s < line.Stations.size(); ++s)
            CtdMark(c, line.Stations[s - 1], line.Stations[s], half, std::min(profile.Z[s - 1], profile.Z[s]), inTheWay);
    }
    for (std::size_t k = 0; k < bridges.size(); ++k)
    {
        const Road& road = c.Roads[bridges[k]];
        const CtdLine& line = lines[k];
        CtdNodeUse& first = nodes[{road.Points.front(), road.KeyA}];
        CtdNodeUse& last = nodes[{road.Points.back(), road.KeyB}];
        Profile& profile = profiles[k];
        const std::int32_t half = std::max(road.Pack->WidthCm / 2, 60);
        for (std::size_t s = 1; s < line.Stations.size(); ++s)
        {
            const std::int32_t room = CtdRoom(c, line.Stations[s - 1], line.Stations[s], half, std::min(profile.Z[s - 1], profile.Z[s]), inTheWay);
            c.Report.DeckNarrowed += road.Own && room < half ? 1u : 0u;
            profile.Half.push_back(room);
        }
        first.Half = std::min(first.Half, profile.Half.front());
        last.Half = std::min(last.Half, profile.Half.back());
    }

    for (std::size_t k = 0; k < bridges.size(); ++k)
    {
        const Road& road = c.Roads[bridges[k]];
        const CtdLine& line = lines[k];
        const Profile& profile = profiles[k];
        const CtdNode firstPlace{road.Points.front(), road.KeyA}, lastPlace{road.Points.back(), road.KeyB};
        const CtdNodeUse& first = nodes[firstPlace];
        const CtdNodeUse& last = nodes[lastPlace];
        const std::size_t count = line.Stations.size();
        std::vector<Point> left(count), right(count);
        for (std::size_t s = 0; s < count; ++s)
        {
            std::pair<double, double> in, out;
            if (s > 0)
                in = CtdUnit(line.Stations[s - 1], line.Stations[s]);
            if (s + 1 < count)
                out = CtdUnit(line.Stations[s], line.Stations[s + 1]);
            const auto through = [](const CtdNodeUse& node, std::pair<double, double> mine) {
                // Of the two pieces that leave the node, the other one.
                const auto& a = node.Leaving[0];
                const auto& b = node.Leaving[1];
                return std::hypot(a.first - mine.first, a.second - mine.second) > std::hypot(b.first - mine.first, b.second - mine.second) ? a : b;
            };
            if (s == 0)
            {
                in = out;
                if (first.Bridges == 2 && first.Leaving.size() == 2)
                {
                    const auto other = through(first, out);
                    in = {-other.first, -other.second};
                }
            }
            if (s + 1 == count)
            {
                out = in;
                if (last.Bridges == 2 && last.Leaving.size() == 2)
                    out = through(last, {-in.first, -in.second});
            }
            double mx = in.first + out.first, my = in.second + out.second;
            const double length = std::hypot(mx, my);
            if (length < 0.5)
            {
                mx = in.first;
                my = in.second;
            }
            else
            {
                mx /= length;
                my /= length;
            }
            const double stretch = std::min(1.5, 1.0 / std::max(0.5, mx * in.first + my * in.second));
            std::int32_t half = std::min(s == 0 ? first.Half : profile.Half[s - 1], s + 1 == count ? last.Half : profile.Half[s]);
            // Left of the way from A to B on the map: north of an eastward line, which is -Y.
            left[s] = CtdBeside(line.Stations[s], my, -mx, half * stretch);
            right[s] = CtdBeside(line.Stations[s], -my, mx, half * stretch);
        }
        const auto branch = [&](Point next, Point from, Point onLeft, Point onRight, std::size_t at) {
            const std::int32_t index = static_cast<std::int32_t>(bridges[k]);
            return CtdBranch{std::atan2(static_cast<double>(next.Y) - from.Y, static_cast<double>(next.X) - from.X), onLeft, onRight, next, profile.Z[at], profile.Rise[at], index};
        };
        if (first.Bridges > 2)
            forks[firstPlace].push_back(branch(line.Stations[1], line.Stations[0], left[0], right[0], 0));
        if (last.Bridges > 2)
            forks[lastPlace].push_back(branch(line.Stations[count - 2], line.Stations[count - 1], right[count - 1], left[count - 1], count - 1));
        const auto unseen = [&](const CtdNodeUse& node, const CtdNode& place) {
            return node.Bridges == 1 && place.second != 0 &&
                !(c.HasPack(place.first.X - 1.0, place.first.Y - 1.0) && c.HasPack(place.first.X + 1.0, place.first.Y - 1.0) &&
                  c.HasPack(place.first.X - 1.0, place.first.Y + 1.0) && c.HasPack(place.first.X + 1.0, place.first.Y + 1.0));
        };
        for (std::size_t s = 1; s < count; ++s)
        {
            DeckPiece piece;
            piece.Left = {left[s - 1], left[s]};
            piece.Right = {right[s - 1], right[s]};
            piece.Middle = {line.Stations[s - 1], line.Stations[s]};
            piece.Z = {profile.Z[s - 1], profile.Z[s]};
            piece.Own = road.Own;
            piece.Pack = road.Pack;
            piece.RoadIndex = static_cast<std::int32_t>(bridges[k]);
            piece.Number = static_cast<std::int32_t>(s);
            const Point centre{(piece.Middle[0].X + piece.Middle[1].X) / 2, (piece.Middle[0].Y + piece.Middle[1].Y) / 2};
            const bool overWater = c.InWater(centre) || c.InWater(piece.Left[0]) || c.InWater(piece.Left[1]) || c.InWater(piece.Right[0]) || c.InWater(piece.Right[1]);
            const double rise = std::min(profile.Rise[s - 1], profile.Rise[s]);
            piece.Solid = !overWater && rise < CtdSolidBelow;
            piece.StartUnseen = s == 1 && unseen(first, firstPlace);
            piece.EndUnseen = s + 1 == count && unseen(last, lastPlace);
            // Nothing of the city enters the parcel, so a flyover over it is cut and closed off.
            const Ring outline = DeckOutline(piece);
            const Point low{c.ParcelLow.X - 50, c.ParcelLow.Y - 50}, high{c.ParcelHigh.X + 50, c.ParcelHigh.Y + 50};
            const bool cut = CityTilePlane::RingsMeet(outline, {low, {high.X, low.Y}, high, {low.X, high.Y}});
            c.Report.DeckPiecesRemoved += cut && road.Own ? 1u : 0u;
            if (!cut)
                c.Decks.push_back(piece);
        }
    }
    CtdForks(c, forks);

    // Railway bridges: level with the ground beside them, drawn only where there is water below.
    for (int i = 0; i < 9; ++i)
    {
        const CityPackTile* pack = c.Input->Around[static_cast<std::size_t>(i)];
        if (pack == nullptr)
            continue;
        const Point offset{(i % 3 - 1) * TileCm, (i / 3 - 1) * TileCm};
        for (const CityPackLine<CityPackRailClass>& rail : pack->Rails)
        {
            if (!rail.Bridge || rail.Tunnel || rail.Points.size() < 2)
                continue;
            std::vector<Point> points;
            for (const CityPackPoint& p : rail.Points)
                points.push_back({p.X + offset.X, p.Y + offset.Y});
            const CtdLine line = CtdStations(points);
            for (std::size_t s = 1; s < line.Stations.size(); ++s)
            {
                const Point a = line.Stations[s - 1], b = line.Stations[s];
                const auto [dx, dy] = CtdUnit(a, b);
                DeckPiece piece;
                piece.Left = {CtdBeside(a, dy, -dx, CtdRailHalf), CtdBeside(b, dy, -dx, CtdRailHalf)};
                piece.Right = {CtdBeside(a, -dy, dx, CtdRailHalf), CtdBeside(b, -dy, dx, CtdRailHalf)};
                piece.Middle = {a, b};
                piece.Z = {c.GroundZ(a) + 2, c.GroundZ(b) + 2};
                piece.Rail = true;
                piece.Own = i == 4;
                piece.Number = static_cast<std::int32_t>(s);
                const Point centre{(a.X + b.X) / 2, (a.Y + b.Y) / 2};
                if (c.InWater(centre) || c.InWater(piece.Left[0]) || c.InWater(piece.Left[1]) || c.InWater(piece.Right[0]) || c.InWater(piece.Right[1]))
                    c.Decks.push_back(piece);
            }
        }
    }
    CtdOpenHouses(c);
}
} // namespace PerfectWorld::CityTileWork
