#include "CityTilePlane.h"

#include <algorithm>
#include <cmath>
#include <cstddef>
#include <map>
#include <utility>

namespace PerfectWorld::CityTilePlane
{
namespace
{
constexpr std::int32_t CtpCell = 800;
constexpr int CtpMaxRounds = 60;

std::int64_t CtpFloorDivide(std::int64_t top, std::int64_t bottom)
{
    const std::int64_t quotient = top / bottom;
    return top % bottom != 0 && (top < 0) != (bottom < 0) ? quotient - 1 : quotient;
}

/** b0 + (b1 - b0) * (at - a0) / (a1 - a0), rounded half up. Gives the same place whichever end comes first and wherever the frame starts. */
std::int32_t CtpCross(std::int32_t a0, std::int32_t b0, std::int32_t a1, std::int32_t b1, std::int32_t at)
{
    std::int64_t bottom = static_cast<std::int64_t>(a1) - a0;
    std::int64_t top = (static_cast<std::int64_t>(b1) - b0) * (static_cast<std::int64_t>(at) - a0);
    if (bottom < 0)
    {
        bottom = -bottom;
        top = -top;
    }
    return static_cast<std::int32_t>(b0 + CtpFloorDivide(2 * top + bottom, 2 * bottom));
}

bool CtpInBox(Point a, Point b, Point p)
{
    return p.X >= std::min(a.X, b.X) && p.X <= std::max(a.X, b.X) && p.Y >= std::min(a.Y, b.Y) && p.Y <= std::max(a.Y, b.Y);
}

int CtpSign(std::int64_t value)
{
    return value > 0 ? 1 : value < 0 ? -1 : 0;
}

/** Buckets of line numbers by square cell. */
struct CtpLineGrid
{
    std::int32_t Cells = 1;
    std::vector<std::vector<std::int32_t>> Lists;

    CtpLineGrid(const std::vector<Segment>& lines, std::int32_t size) : Cells(size / CtpCell + 1)
    {
        Lists.resize(static_cast<std::size_t>(Cells) * static_cast<std::size_t>(Cells));
        for (std::size_t i = 0; i < lines.size(); ++i)
        {
            const Segment& line = lines[i];
            const Point top = line.A.Y <= line.B.Y ? line.A : line.B;
            const Point low = line.A.Y <= line.B.Y ? line.B : line.A;
            const double slope = low.Y == top.Y ? 0.0 : static_cast<double>(low.X - top.X) / (low.Y - top.Y);
            for (std::int32_t row = top.Y / CtpCell; row <= low.Y / CtpCell; ++row)
            {
                double x0 = top.X;
                double x1 = low.X;
                if (low.Y != top.Y)
                {
                    x0 = top.X + slope * (std::max(row * CtpCell, top.Y) - top.Y);
                    x1 = top.X + slope * (std::min((row + 1) * CtpCell, low.Y) - top.Y);
                }
                const std::int32_t from = std::clamp(static_cast<std::int32_t>(std::floor((std::min(x0, x1) - 2.0) / CtpCell)), 0, Cells - 1);
                const std::int32_t to = std::clamp(static_cast<std::int32_t>(std::floor((std::max(x0, x1) + 2.0) / CtpCell)), 0, Cells - 1);
                for (std::int32_t column = from; column <= to; ++column)
                    Lists[static_cast<std::size_t>(row * Cells + column)].push_back(static_cast<std::int32_t>(i));
            }
        }
    }
};

struct CtpBuilder
{
    Triangulation T;
    std::vector<std::int32_t> AnyAt; // one triangle that has the point
    std::vector<std::pair<std::int32_t, std::int32_t>> Doubtful;
    std::int32_t Last = 0;

    std::size_t At(std::int32_t i) const { return static_cast<std::size_t>(i); }
    Point P(std::int32_t i) const { return T.Points[At(i)]; }

    void Touch(std::int32_t t)
    {
        for (const std::int32_t corner : T.Corners[At(t)])
            AnyAt[At(corner)] = t;
    }

    void Relink(std::int32_t neighbour, std::int32_t from, std::int32_t to)
    {
        if (neighbour < 0)
            return;
        for (std::int32_t& link : T.Across[At(neighbour)])
        {
            if (link == from)
            {
                link = to;
                return;
            }
        }
    }

    int EdgeTo(std::int32_t t, std::int32_t from) const
    {
        for (int i = 0; i < 3; ++i)
            if (T.Corners[At(t)][static_cast<std::size_t>(i)] == from)
                return i;
        return -1;
    }

    std::int32_t Add(std::array<std::int32_t, 3> corners, std::array<std::int32_t, 3> across, std::array<bool, 3> fixed)
    {
        T.Corners.push_back(corners);
        T.Across.push_back(across);
        T.Fixed.push_back(fixed);
        return static_cast<std::int32_t>(T.Corners.size()) - 1;
    }

    /** Turns the shared edge i of t to the other diagonal. t becomes (a, d, c), its neighbour (d, b, c). */
    void Flip(std::int32_t t, int i)
    {
        const std::size_t e = static_cast<std::size_t>(i);
        const std::int32_t u = T.Across[At(t)][e];
        const std::int32_t a = T.Corners[At(t)][e];
        const std::int32_t b = T.Corners[At(t)][(e + 1) % 3];
        const std::int32_t c = T.Corners[At(t)][(e + 2) % 3];
        const std::size_t j = static_cast<std::size_t>(EdgeTo(u, b));
        const std::int32_t d = T.Corners[At(u)][(j + 2) % 3];
        const std::int32_t bc = T.Across[At(t)][(e + 1) % 3];
        const std::int32_t ca = T.Across[At(t)][(e + 2) % 3];
        const std::int32_t ad = T.Across[At(u)][(j + 1) % 3];
        const std::int32_t db = T.Across[At(u)][(j + 2) % 3];
        const bool fixBc = T.Fixed[At(t)][(e + 1) % 3];
        const bool fixCa = T.Fixed[At(t)][(e + 2) % 3];
        const bool fixAd = T.Fixed[At(u)][(j + 1) % 3];
        const bool fixDb = T.Fixed[At(u)][(j + 2) % 3];
        T.Corners[At(t)] = {a, d, c};
        T.Across[At(t)] = {ad, u, ca};
        T.Fixed[At(t)] = {fixAd, false, fixCa};
        T.Corners[At(u)] = {d, b, c};
        T.Across[At(u)] = {db, bc, t};
        T.Fixed[At(u)] = {fixDb, fixBc, false};
        Relink(ad, u, t);
        Relink(bc, t, u);
        Touch(t);
        Touch(u);
    }

    /** True when the far corner clearly lies in the circle through t. Near ties stay as they are, so turning edges always ends. */
    bool WantsFlip(std::int32_t t, int i) const
    {
        const std::size_t e = static_cast<std::size_t>(i);
        const std::int32_t u = T.Across[At(t)][e];
        if (u < 0 || T.Fixed[At(t)][e])
            return false;
        const Point a = P(T.Corners[At(t)][0]);
        const Point b = P(T.Corners[At(t)][1]);
        const Point c = P(T.Corners[At(t)][2]);
        const Point d = P(T.Corners[At(u)][(static_cast<std::size_t>(EdgeTo(u, T.Corners[At(t)][(e + 1) % 3])) + 2) % 3]);
        const double ax = static_cast<double>(a.X) - d.X, ay = static_cast<double>(a.Y) - d.Y;
        const double bx = static_cast<double>(b.X) - d.X, by = static_cast<double>(b.Y) - d.Y;
        const double cx = static_cast<double>(c.X) - d.X, cy = static_cast<double>(c.Y) - d.Y;
        const double aa = ax * ax + ay * ay, bb = bx * bx + by * by, cc = cx * cx + cy * cy;
        const double one = aa * (bx * cy - by * cx), two = bb * (cx * ay - cy * ax), three = cc * (ax * by - ay * bx);
        return one + two + three > 1e-11 * (std::abs(one) + std::abs(two) + std::abs(three));
    }

    void Settle()
    {
        while (!Doubtful.empty())
        {
            const auto [t, from] = Doubtful.back();
            Doubtful.pop_back();
            const int i = EdgeTo(t, from);
            if (i < 0 || !WantsFlip(t, i))
                continue;
            const std::int32_t u = T.Across[At(t)][static_cast<std::size_t>(i)];
            Flip(t, i);
            for (const std::int32_t changed : {t, u})
                for (const std::int32_t corner : T.Corners[At(changed)])
                    Doubtful.push_back({changed, corner});
        }
    }

    void Insert(std::int32_t index)
    {
        const Point p = P(index);
        std::int32_t t = Last;
        std::size_t steps = 0;
        for (bool moved = true; moved;)
        {
            moved = false;
            for (std::size_t e = 0; e < 3; ++e)
            {
                if (Side(P(T.Corners[At(t)][e]), P(T.Corners[At(t)][(e + 1) % 3]), p) < 0)
                {
                    if (T.Across[At(t)][e] < 0 || ++steps > T.Corners.size() + 8)
                    {
                        T.Complete = false;
                        return;
                    }
                    t = T.Across[At(t)][e];
                    moved = true;
                    break;
                }
            }
        }
        Last = t;
        const std::array<std::int32_t, 3> v = T.Corners[At(t)];
        const std::array<std::int32_t, 3> n = T.Across[At(t)];
        const std::array<bool, 3> f = T.Fixed[At(t)];
        std::vector<std::int32_t> changed;
        std::size_t on = 3;
        for (std::size_t e = 0; e < 3; ++e)
            if (Side(P(v[e]), P(v[(e + 1) % 3]), p) == 0)
                on = e;
        if (on == 3)
        {
            const std::int32_t t1 = Add({v[1], v[2], index}, {n[1], -1, t}, {f[1], false, false});
            const std::int32_t t2 = Add({v[2], v[0], index}, {n[2], t, t1}, {f[2], false, false});
            T.Across[At(t1)][1] = t2;
            T.Corners[At(t)] = {v[0], v[1], index};
            T.Across[At(t)] = {n[0], t1, t2};
            T.Fixed[At(t)] = {f[0], false, false};
            Relink(n[1], t, t1);
            Relink(n[2], t, t2);
            changed = {t, t1, t2};
        }
        else
        {
            const std::int32_t a = v[on], b = v[(on + 1) % 3], c = v[(on + 2) % 3];
            const std::int32_t u = n[on], bc = n[(on + 1) % 3], ca = n[(on + 2) % 3];
            const bool fixBc = f[(on + 1) % 3], fixCa = f[(on + 2) % 3];
            const std::int32_t t1 = Add({index, b, c}, {-1, bc, t}, {f[on], fixBc, false});
            T.Corners[At(t)] = {a, index, c};
            T.Across[At(t)] = {-1, t1, ca};
            T.Fixed[At(t)] = {f[on], false, fixCa};
            Relink(bc, t, t1);
            changed = {t, t1};
            if (u >= 0)
            {
                const std::size_t j = static_cast<std::size_t>(EdgeTo(u, b));
                const std::int32_t d = T.Corners[At(u)][(j + 2) % 3];
                const std::int32_t ad = T.Across[At(u)][(j + 1) % 3], db = T.Across[At(u)][(j + 2) % 3];
                const bool fixAd = T.Fixed[At(u)][(j + 1) % 3], fixDb = T.Fixed[At(u)][(j + 2) % 3];
                const std::int32_t u1 = Add({index, a, d}, {t, ad, u}, {f[on], fixAd, false});
                T.Corners[At(u)] = {b, index, d};
                T.Across[At(u)] = {t1, u1, db};
                T.Fixed[At(u)] = {f[on], false, fixDb};
                Relink(ad, u, u1);
                T.Across[At(t)][0] = u1;
                T.Across[At(t1)][0] = u;
                changed.push_back(u);
                changed.push_back(u1);
            }
        }
        for (const std::int32_t one : changed)
            Touch(one);
        for (const std::int32_t one : changed)
            for (const std::int32_t corner : T.Corners[At(one)])
                if (corner != index)
                    Doubtful.push_back({one, corner});
        Settle();
    }

    /** The triangles round a point, starting anywhere. */
    std::vector<std::int32_t> Around(std::int32_t point) const
    {
        std::vector<std::int32_t> out;
        const std::int32_t start = AnyAt[At(point)];
        std::int32_t t = start;
        do
        {
            out.push_back(t);
            t = T.Across[At(t)][(static_cast<std::size_t>(EdgeTo(t, point)) + 2) % 3];
        } while (t >= 0 && t != start);
        if (t < 0)
        {
            t = T.Across[At(start)][static_cast<std::size_t>(EdgeTo(start, point))];
            while (t >= 0)
            {
                out.push_back(t);
                t = T.Across[At(t)][static_cast<std::size_t>(EdgeTo(t, point))];
            }
        }
        return out;
    }

    bool FindEdge(std::int32_t a, std::int32_t b, std::int32_t& triangle, int& edge) const
    {
        for (const std::int32_t t : Around(a))
        {
            const int i = EdgeTo(t, a);
            if (T.Corners[At(t)][(static_cast<std::size_t>(i) + 1) % 3] == b)
            {
                triangle = t;
                edge = i;
                return true;
            }
        }
        for (const std::int32_t t : Around(b)) // the outer edge exists in one direction only
        {
            const int i = EdgeTo(t, b);
            if (T.Corners[At(t)][(static_cast<std::size_t>(i) + 1) % 3] == a)
            {
                triangle = t;
                edge = i;
                return true;
            }
        }
        return false;
    }

    void Fix(std::int32_t triangle, int edge)
    {
        const std::size_t e = static_cast<std::size_t>(edge);
        T.Fixed[At(triangle)][e] = true;
        const std::int32_t other = T.Across[At(triangle)][e];
        if (other >= 0)
            T.Fixed[At(other)][static_cast<std::size_t>(EdgeTo(other, T.Corners[At(triangle)][(e + 1) % 3]))] = true;
    }

    void Keep(std::int32_t a, std::int32_t b)
    {
        for (int guard = 0; a != b; ++guard)
        {
            std::int32_t triangle = -1;
            int edge = -1;
            if (FindEdge(a, b, triangle, edge))
            {
                Fix(triangle, edge);
                return;
            }
            if (guard > 100000)
            {
                T.Complete = false;
                return;
            }
            // Walk from a towards b and note every edge in the way, or the first point that lies on the line.
            std::vector<std::pair<std::int32_t, std::int32_t>> crossed;
            std::int32_t stop = b;
            std::int32_t t = -1;
            std::int32_t from = -1, to = -1;
            for (const std::int32_t one : Around(a))
            {
                const std::size_t i = static_cast<std::size_t>(EdgeTo(one, a));
                const std::int32_t p = T.Corners[At(one)][(i + 1) % 3], q = T.Corners[At(one)][(i + 2) % 3];
                const std::int64_t sideP = Side(P(a), P(b), P(p)), sideQ = Side(P(a), P(b), P(q));
                if (sideP == 0 && CtpInBox(P(a), P(b), P(p)))
                {
                    stop = p;
                    break;
                }
                if (sideP < 0 && sideQ > 0 && Side(P(p), P(q), P(b)) <= 0)
                {
                    t = one;
                    from = p;
                    to = q;
                }
            }
            if (stop == b)
            {
                if (t < 0)
                {
                    T.Complete = false;
                    return;
                }
                while (true)
                {
                    crossed.push_back({from, to});
                    const std::int32_t u = T.Across[At(t)][static_cast<std::size_t>(EdgeTo(t, from))];
                    if (u < 0)
                    {
                        T.Complete = false;
                        return;
                    }
                    const std::int32_t far = T.Corners[At(u)][(static_cast<std::size_t>(EdgeTo(u, to)) + 2) % 3];
                    if (far == b)
                        break;
                    const std::int64_t side = Side(P(a), P(b), P(far));
                    if (side == 0)
                    {
                        stop = far;
                        break;
                    }
                    (side < 0 ? from : to) = far;
                    t = u;
                }
            }
            // Turn the edges in the way until none is left.
            std::size_t turns = 0;
            for (std::size_t next = 0; next < crossed.size(); ++next)
            {
                if (++turns > 200000)
                {
                    T.Complete = false;
                    return;
                }
                const auto [p, q] = crossed[next];
                if (!FindEdge(p, q, triangle, edge))
                    continue;
                const std::size_t e = static_cast<std::size_t>(edge);
                const std::int32_t u = T.Across[At(triangle)][e];
                if (u < 0 || T.Fixed[At(triangle)][e])
                {
                    T.Complete = false;
                    return;
                }
                const std::int32_t s0 = T.Corners[At(triangle)][e], s1 = T.Corners[At(triangle)][(e + 1) % 3];
                const std::int32_t c = T.Corners[At(triangle)][(e + 2) % 3];
                const std::int32_t d = T.Corners[At(u)][(static_cast<std::size_t>(EdgeTo(u, s1)) + 2) % 3];
                if (Side(P(s0), P(d), P(c)) <= 0 || Side(P(d), P(s1), P(c)) <= 0)
                {
                    crossed.push_back({p, q});
                    continue;
                }
                Flip(triangle, edge);
                if (c != a && d != a && c != stop && d != stop &&
                    CtpSign(Side(P(a), P(stop), P(c))) * CtpSign(Side(P(a), P(stop), P(d))) < 0)
                    crossed.push_back({c, d});
            }
            if (FindEdge(a, stop, triangle, edge))
                Fix(triangle, edge);
            else
                T.Complete = false;
            a = stop;
        }
    }
};
} // namespace

std::int64_t TwiceArea(const Ring& ring)
{
    std::int64_t sum = 0;
    for (std::size_t i = 0; i < ring.size(); ++i)
    {
        const Point a = ring[i], b = ring[(i + 1) % ring.size()];
        sum += static_cast<std::int64_t>(a.X) * b.Y - static_cast<std::int64_t>(a.Y) * b.X;
    }
    return sum;
}

double DistanceToSegment(double x, double y, Point a, Point b)
{
    // Differences first: they are exact, so the result does not depend on the tile the frame starts in.
    const double dx = static_cast<double>(b.X) - a.X, dy = static_cast<double>(b.Y) - a.Y;
    const double px = x - a.X, py = y - a.Y;
    const double length = dx * dx + dy * dy;
    const double t = length > 0.0 ? std::clamp((px * dx + py * dy) / length, 0.0, 1.0) : 0.0;
    const double ox = px - dx * t, oy = py - dy * t;
    return std::sqrt(ox * ox + oy * oy);
}

bool Contains(const std::vector<Ring>& rings, std::int64_t x, std::int64_t y, std::int32_t scale)
{
    bool inside = false;
    for (const Ring& ring : rings)
    {
        for (std::size_t i = 0; i < ring.size(); ++i)
        {
            Point a = ring[i], b = ring[i + 1 == ring.size() ? 0 : i + 1];
            if (a.Y > b.Y)
                std::swap(a, b);
            const std::int64_t ay = static_cast<std::int64_t>(a.Y) * scale, by = static_cast<std::int64_t>(b.Y) * scale;
            if (y < ay || y >= by)
                continue;
            const std::int64_t ax = static_cast<std::int64_t>(a.X) * scale, bx = static_cast<std::int64_t>(b.X) * scale;
            if ((bx - ax) * (y - ay) > (x - ax) * (by - ay))
                inside = !inside;
        }
    }
    return inside;
}

bool SegmentsTouch(Point a, Point b, Point c, Point d)
{
    const int s1 = CtpSign(Side(c, d, a)), s2 = CtpSign(Side(c, d, b)), s3 = CtpSign(Side(a, b, c)), s4 = CtpSign(Side(a, b, d));
    if (s1 * s2 < 0 && s3 * s4 < 0)
        return true;
    return (s1 == 0 && CtpInBox(c, d, a)) || (s2 == 0 && CtpInBox(c, d, b)) || (s3 == 0 && CtpInBox(a, b, c)) || (s4 == 0 && CtpInBox(a, b, d));
}

bool RingsMeet(const Ring& a, const Ring& b)
{
    for (std::size_t i = 0; i < a.size(); ++i)
        for (std::size_t j = 0; j < b.size(); ++j)
            if (SegmentsTouch(a[i], a[(i + 1) % a.size()], b[j], b[(j + 1) % b.size()]))
                return true;
    return !a.empty() && !b.empty() && (Contains({a}, b[0].X, b[0].Y, 1) || Contains({b}, a[0].X, a[0].Y, 1));
}

bool IsSimple(const Ring& ring)
{
    const std::size_t n = ring.size();
    if (n < 3)
        return false;
    for (std::size_t i = 0; i < n; ++i)
    {
        const Point a = ring[i], b = ring[(i + 1) % n], c = ring[(i + 2) % n];
        if (a == b || (Side(a, b, c) == 0 && (CtpInBox(a, b, c) || CtpInBox(b, c, a))))
            return false;
        for (std::size_t j = i + 2; j < n; ++j)
            if ((j + 1) % n != i && SegmentsTouch(a, b, ring[j], ring[(j + 1) % n]))
                return false;
    }
    return true;
}

bool IsConvex(const Ring& ring)
{
    const std::size_t n = ring.size();
    if (n < 3 || TwiceArea(ring) <= 0)
        return false;
    for (std::size_t i = 0; i < n; ++i)
        if (Side(ring[i], ring[(i + 1) % n], ring[(i + 2) % n]) < 0)
            return false;
    return true;
}

Ring Capsule(Point a, Point b, std::int32_t halfWidth)
{
    const double dx = static_cast<double>(b.X) - a.X, dy = static_cast<double>(b.Y) - a.Y;
    const double start = dx == 0.0 && dy == 0.0 ? 0.0 : std::atan2(dy, dx);
    const int steps = halfWidth < 200 ? 4 : 6;
    constexpr double halfTurn = 3.14159265358979323846;
    Ring out;
    const auto arc = [&](Point centre, double from) {
        for (int i = 0; i <= steps; ++i)
        {
            const double angle = from + halfTurn * i / steps;
            const Point p{centre.X + static_cast<std::int32_t>(std::lround(std::cos(angle) * halfWidth)),
                          centre.Y + static_cast<std::int32_t>(std::lround(std::sin(angle) * halfWidth))};
            if (out.empty() || !(out.back() == p))
                out.push_back(p);
        }
    };
    arc(b, start - halfTurn / 2);
    arc(a, start + halfTurn / 2);
    if (out.size() > 1 && out.front() == out.back())
        out.pop_back();
    return out;
}

Arrangement Arrange(const std::vector<Segment>& lines, std::int32_t size)
{
    Arrangement out;
    const auto inside = [size](Point p) { return p.X >= 0 && p.X <= size && p.Y >= 0 && p.Y <= size; };
    const auto border = [size](Point p) { return p.X == 0 || p.X == size || p.Y == 0 || p.Y == size; };
    std::vector<Segment> now;
    for (const Segment& line : lines)
    {
        const Point a = line.A, b = line.B;
        std::vector<Point> found;
        if (inside(a))
            found.push_back(a);
        if (inside(b))
            found.push_back(b);
        for (const std::int32_t at : {0, size})
        {
            if ((a.X < at) != (b.X < at) || (a.X > at) != (b.X > at))
            {
                const Point p{at, CtpCross(a.X, a.Y, b.X, b.Y, at)};
                if (a.X != b.X && CtpInBox(a, b, p) && inside(p))
                    found.push_back(p);
            }
            if ((a.Y < at) != (b.Y < at) || (a.Y > at) != (b.Y > at))
            {
                const Point p{CtpCross(a.Y, a.X, b.Y, b.X, at), at};
                if (a.Y != b.Y && CtpInBox(a, b, p) && inside(p))
                    found.push_back(p);
            }
        }
        for (const Point p : found)
            if (border(p))
                out.Border.push_back(p);
        if (found.size() < 2)
            continue;
        const auto along = [&](Point p) {
            return (static_cast<std::int64_t>(p.X) - a.X) * (static_cast<std::int64_t>(b.X) - a.X) +
                (static_cast<std::int64_t>(p.Y) - a.Y) * (static_cast<std::int64_t>(b.Y) - a.Y);
        };
        const auto [first, last] = std::minmax_element(found.begin(), found.end(), [&](Point p, Point q) { return along(p) < along(q); });
        const Point p = *first, q = *last;
        const bool onEdge = (p.X == q.X && (p.X == 0 || p.X == size)) || (p.Y == q.Y && (p.Y == 0 || p.Y == size));
        if (!(p == q) && !onEdge)
            now.push_back(p < q ? Segment{p, q} : Segment{q, p});
    }
    std::sort(out.Border.begin(), out.Border.end());
    out.Border.erase(std::unique(out.Border.begin(), out.Border.end()), out.Border.end());

    for (; out.Rounds < CtpMaxRounds; ++out.Rounds)
    {
        std::sort(now.begin(), now.end());
        now.erase(std::unique(now.begin(), now.end()), now.end());
        const CtpLineGrid grid(now, size);
        std::vector<std::pair<std::int32_t, Point>> cuts;
        const auto cut = [&](std::int32_t line, Point p) {
            const Segment& s = now[static_cast<std::size_t>(line)];
            if (!(p == s.A) && !(p == s.B))
                cuts.push_back({line, p});
        };
        for (const std::vector<std::int32_t>& cell : grid.Lists)
        {
            for (std::size_t i = 0; i < cell.size(); ++i)
            {
                const Segment s = now[static_cast<std::size_t>(cell[i])];
                for (std::size_t j = i + 1; j < cell.size(); ++j)
                {
                    const Segment r = now[static_cast<std::size_t>(cell[j])];
                    if (std::max(s.A.X, s.B.X) < std::min(r.A.X, r.B.X) || std::max(r.A.X, r.B.X) < std::min(s.A.X, s.B.X) ||
                        std::max(s.A.Y, s.B.Y) < std::min(r.A.Y, r.B.Y) || std::max(r.A.Y, r.B.Y) < std::min(s.A.Y, s.B.Y))
                        continue;
                    const std::int64_t d1 = Side(r.A, r.B, s.A), d2 = Side(r.A, r.B, s.B);
                    const std::int64_t d3 = Side(s.A, s.B, r.A), d4 = Side(s.A, s.B, r.B);
                    if (d1 == 0 && CtpInBox(r.A, r.B, s.A))
                        cut(cell[j], s.A);
                    if (d2 == 0 && CtpInBox(r.A, r.B, s.B))
                        cut(cell[j], s.B);
                    if (d3 == 0 && CtpInBox(s.A, s.B, r.A))
                        cut(cell[i], r.A);
                    if (d4 == 0 && CtpInBox(s.A, s.B, r.B))
                        cut(cell[i], r.B);
                    if (CtpSign(d1) * CtpSign(d2) < 0 && CtpSign(d3) * CtpSign(d4) < 0)
                    {
                        const double t = static_cast<double>(d1) / (static_cast<double>(d1) - static_cast<double>(d2));
                        // Never on the square's edge: the edge's own points are settled above and must not depend on this side.
                        const Point p{std::clamp(static_cast<std::int32_t>(std::lround(s.A.X + (static_cast<double>(s.B.X) - s.A.X) * t)), 1, size - 1),
                                      std::clamp(static_cast<std::int32_t>(std::lround(s.A.Y + (static_cast<double>(s.B.Y) - s.A.Y) * t)), 1, size - 1)};
                        cut(cell[i], p);
                        cut(cell[j], p);
                    }
                }
            }
        }
        if (cuts.empty())
        {
            out.Settled = true;
            break;
        }
        std::sort(cuts.begin(), cuts.end());
        cuts.erase(std::unique(cuts.begin(), cuts.end()), cuts.end());
        std::vector<Segment> next;
        next.reserve(now.size() + cuts.size());
        std::size_t at = 0;
        for (std::size_t i = 0; i < now.size(); ++i)
        {
            const Segment s = now[i];
            std::vector<Point> chain{s.A, s.B};
            for (; at < cuts.size() && cuts[at].first == static_cast<std::int32_t>(i); ++at)
                chain.push_back(cuts[at].second);
            const auto along = [&](Point p) {
                return (static_cast<std::int64_t>(p.X) - s.A.X) * (static_cast<std::int64_t>(s.B.X) - s.A.X) +
                    (static_cast<std::int64_t>(p.Y) - s.A.Y) * (static_cast<std::int64_t>(s.B.Y) - s.A.Y);
            };
            std::sort(chain.begin(), chain.end(), [&](Point p, Point q) { return along(p) != along(q) ? along(p) < along(q) : p < q; });
            for (std::size_t k = 1; k < chain.size(); ++k)
                if (!(chain[k - 1] == chain[k]))
                    next.push_back(chain[k - 1] < chain[k] ? Segment{chain[k - 1], chain[k]} : Segment{chain[k], chain[k - 1]});
        }
        now = std::move(next);
    }
    out.Segments = std::move(now);
    return out;
}

Triangulation Triangulate(std::vector<Point> points, const std::vector<Segment>& lines, Point low, Point high)
{
    CtpBuilder b;
    for (const Segment& line : lines)
    {
        points.push_back(line.A);
        points.push_back(line.B);
    }
    const std::array<Point, 4> square{low, Point{high.X, low.Y}, high, Point{low.X, high.Y}};
    std::sort(points.begin(), points.end());
    points.erase(std::unique(points.begin(), points.end()), points.end());
    std::erase_if(points, [&](Point p) { return std::find(square.begin(), square.end(), p) != square.end(); });
    // Rows of cells, back and forth: the next point is always near the last one.
    const auto key = [low](Point p) {
        const std::int32_t row = (p.Y - low.Y) / CtpCell, column = (p.X - low.X) / CtpCell;
        return std::pair{row, row % 2 == 0 ? column : -column};
    };
    std::stable_sort(points.begin(), points.end(), [&](Point p, Point q) { return key(p) < key(q); });
    b.T.Points.assign(square.begin(), square.end());
    b.T.Points.insert(b.T.Points.end(), points.begin(), points.end());
    b.AnyAt.assign(b.T.Points.size(), 0);
    b.Add({0, 1, 2}, {-1, -1, 1}, {false, false, false});
    b.Add({0, 2, 3}, {0, -1, -1}, {false, false, false});
    b.Touch(0);
    b.Touch(1);
    for (std::size_t i = 4; i < b.T.Points.size(); ++i)
        b.Insert(static_cast<std::int32_t>(i));
    if (!b.T.Complete)
        return std::move(b.T);

    std::map<Point, std::int32_t> index;
    for (std::size_t i = 0; i < b.T.Points.size(); ++i)
        index.emplace(b.T.Points[i], static_cast<std::int32_t>(i));
    for (const Segment& line : lines)
        b.Keep(index[line.A], index[line.B]);
    // Keeping lines spoils the shape of triangles beside them; turn free edges back where that helps.
    for (std::size_t t = 0; t < b.T.Corners.size(); ++t)
        for (const std::int32_t corner : b.T.Corners[t])
            b.Doubtful.push_back({static_cast<std::int32_t>(t), corner});
    b.Settle();
    return std::move(b.T);
}

std::vector<std::array<Point, 3>> FillShape(const std::vector<Ring>& rings)
{
    std::vector<std::array<Point, 3>> out;
    if (rings.empty() || rings[0].size() < 3)
        return out;
    if (rings.size() == 1 && rings[0].size() == 3)
        return {{rings[0][0], rings[0][1], rings[0][2]}};
    std::vector<Segment> lines;
    Point low = rings[0][0], high = rings[0][0];
    for (const Ring& ring : rings)
    {
        for (std::size_t i = 0; i < ring.size(); ++i)
        {
            lines.push_back({ring[i], ring[(i + 1) % ring.size()]});
            low = {std::min(low.X, ring[i].X), std::min(low.Y, ring[i].Y)};
            high = {std::max(high.X, ring[i].X), std::max(high.Y, ring[i].Y)};
        }
    }
    const Triangulation t = Triangulate({}, lines, {low.X - 100, low.Y - 100}, {high.X + 100, high.Y + 100});
    if (!t.Complete)
        return out;
    for (const auto& corners : t.Corners)
    {
        const Point a = t.Points[static_cast<std::size_t>(corners[0])], b = t.Points[static_cast<std::size_t>(corners[1])],
                    c = t.Points[static_cast<std::size_t>(corners[2])];
        if (Contains(rings, static_cast<std::int64_t>(a.X) + b.X + c.X, static_cast<std::int64_t>(a.Y) + b.Y + c.Y, 3))
            out.push_back({a, b, c});
    }
    return out;
}

std::vector<Ring> ConvexPieces(const std::vector<std::array<Point, 3>>& triangles)
{
    std::vector<Ring> pieces;
    for (const auto& t : triangles)
        pieces.push_back({t[0], t[1], t[2]});
    for (bool joined = true; joined;)
    {
        joined = false;
        for (std::size_t i = 0; i < pieces.size() && !joined; ++i)
        {
            for (std::size_t j = i + 1; j < pieces.size() && !joined; ++j)
            {
                const Ring& p = pieces[i];
                const Ring& q = pieces[j];
                for (std::size_t e = 0; e < p.size() && !joined; ++e)
                {
                    const auto found = std::find(q.begin(), q.end(), p[(e + 1) % p.size()]);
                    if (found == q.end())
                        continue;
                    const std::size_t k = static_cast<std::size_t>(found - q.begin());
                    if (!(q[(k + 1) % q.size()] == p[e]))
                        continue;
                    Ring both;
                    for (std::size_t step = 1; step <= p.size(); ++step)
                        both.push_back(p[(e + step) % p.size()]);
                    for (std::size_t step = 2; step < q.size(); ++step)
                        both.push_back(q[(k + step) % q.size()]);
                    Ring sorted = both;
                    std::sort(sorted.begin(), sorted.end());
                    if (std::adjacent_find(sorted.begin(), sorted.end()) != sorted.end() || !IsConvex(both))
                        continue;
                    pieces[i] = std::move(both);
                    pieces.erase(pieces.begin() + static_cast<std::ptrdiff_t>(j));
                    joined = true;
                }
            }
        }
    }
    return pieces;
}
} // namespace PerfectWorld::CityTilePlane
