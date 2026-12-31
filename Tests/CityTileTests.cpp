// Walkable tiles (CityTile.h): closed ground, seams, winding, solids, the parcel, the Gate plots, equal output, time and size.
// Arguments: the folder with the map tiles, and the Gate site file. With "sweep" as third argument: only the checks that hold for any
// map folder, over all its tiles; run it on a new map area before it is baked.
#include "CityFrame.h"
#include "CityTileTestSupport.h"

#include <algorithm>
#include <chrono>
#include <cmath>
#include <iomanip>
#include <set>
#include <sstream>

using namespace CityTileTest;

namespace
{
using V = CityTileVertex;
/** Signed sum of open edges. Level or sloping edges by their two ends; upright ones cut into the stretches between all heights used there. */
struct Edges
{
    std::map<std::pair<V, V>, int> Flat;
    std::map<std::pair<std::int32_t, std::int32_t>, std::map<std::int32_t, int>> Upright; // change of the sum when passing a height

    void Add(V a, V b, int sign = 1)
    {
        if (a.X == b.X && a.Y == b.Y)
        {
            auto& column = Upright[{a.X, a.Y}];
            column[a.Z] += sign;
            column[b.Z] -= sign;
            if (column[a.Z] == 0)
                column.erase(a.Z);
            if (column.contains(b.Z) && column[b.Z] == 0)
                column.erase(b.Z);
            return;
        }
        const bool forward = a < b;
        const auto key = forward ? std::pair{a, b} : std::pair{b, a};
        const auto place = Flat.try_emplace(key, 0).first;
        if ((place->second += forward ? sign : -sign) == 0)
            Flat.erase(place);
    }
    void Triangle(V a, V b, V c)
    {
        Add(a, b);
        Add(b, c);
        Add(c, a);
    }
    void Mesh(const CityTileMesh& mesh, V move = {})
    {
        for (std::size_t t = 0; t < mesh.Surfaces.size(); ++t)
        {
            std::array<V, 3> v;
            for (std::size_t e = 0; e < 3; ++e)
            {
                v[e] = mesh.Vertices[mesh.Triangles[t * 3 + e]];
                v[e] = {v[e].X + move.X, v[e].Y + move.Y, v[e].Z};
            }
            Triangle(v[0], v[1], v[2]);
        }
    }
    /** Open edges for which the test says they may not be open. */
    template <typename May>
    std::size_t Count(May&& may, std::string* first = nullptr) const
    {
        std::size_t open = 0;
        const auto note = [&](V a, V b) {
            if (open++ == 0 && first != nullptr)
            {
                std::ostringstream out;
                out << "(" << a.X << "," << a.Y << "," << a.Z << ")-(" << b.X << "," << b.Y << "," << b.Z << ")";
                *first = out.str();
            }
        };
        for (const auto& [edge, sum] : Flat)
            if (!may(edge.first, edge.second))
                note(edge.first, edge.second);
        for (const auto& [at, column] : Upright)
            if (!column.empty() && !may(V{at.first, at.second, column.begin()->first}, V{at.first, at.second, column.rbegin()->first}))
                note({at.first, at.second, column.begin()->first}, {at.first, at.second, column.rbegin()->first});
        return open;
    }
};

bool OnEdge(V a, V b)
{
    return (a.X == b.X && (a.X == 0 || a.X == Size)) || (a.Y == b.Y && (a.Y == 0 || a.Y == Size));
}

std::int64_t Cross(V a, V b, V c)
{
    return (static_cast<std::int64_t>(b.X) - a.X) * (static_cast<std::int64_t>(c.Y) - a.Y) - (static_cast<std::int64_t>(b.Y) - a.Y) * (static_cast<std::int64_t>(c.X) - a.X);
}

std::string Name(const CityTile& tile)
{
    std::string name = CityPackTileFileName(tile.Column, tile.Row);
    return name.substr(0, name.size() - 7);
}

std::int64_t TwiceAreaOf(const CityTileMesh& mesh, CityTileSurface surface)
{
    std::int64_t sum = 0;
    for (std::size_t t = 0; t < mesh.Surfaces.size(); ++t)
        if (mesh.Surfaces[t] == surface)
            sum += Cross(mesh.Vertices[mesh.Triangles[t * 3]], mesh.Vertices[mesh.Triangles[t * 3 + 1]], mesh.Vertices[mesh.Triangles[t * 3 + 2]]);
    return sum;
}

void TestGround(const CityTile& tile)
{
    for (std::size_t level = 0; level < tile.Levels.size(); ++level)
    {
        const std::string name = Name(tile) + " level " + std::to_string(level);
        const CityTileMesh& ground = tile.Levels[level].Ground;
        std::int64_t area = 0;
        for (std::size_t t = 0; t < ground.Surfaces.size(); ++t)
        {
            const std::int64_t twice = Cross(ground.Vertices[ground.Triangles[t * 3]], ground.Vertices[ground.Triangles[t * 3 + 1]], ground.Vertices[ground.Triangles[t * 3 + 2]]);
            area += twice;
            Check(ground.Surfaces[t] == CityTileSurface::Kerb ? twice == 0 : twice > 0, "ground faces up and kerbs stand upright", name);
        }
        Check(area == 2ll * Size * Size, "ground covers the tile once, exactly", name);
        Edges edges;
        edges.Mesh(ground);
        std::string where;
        Check(edges.Count(OnEdge, &where) == 0, "ground is closed inside the tile", name + " " + where);
        for (std::size_t t = 0; t < tile.Levels[level].Water.Surfaces.size(); ++t)
        {
            const CityTileMesh& water = tile.Levels[level].Water;
            Check(Cross(water.Vertices[water.Triangles[t * 3]], water.Vertices[water.Triangles[t * 3 + 1]], water.Vertices[water.Triangles[t * 3 + 2]]) > 0, "water faces up", name);
        }
    }
    const auto& first = tile.Collision.GroundFirst;
    const CityTileMesh& ground = tile.Level(CityTileDetail::Near).Ground;
    Check(first[0] == 0 && std::is_sorted(first.begin(), first.end()) && first.back() <= ground.Surfaces.size(), "ground collision parts are in order");
    for (std::size_t t = 0; t < ground.Surfaces.size(); ++t)
        Check((ground.Surfaces[t] == CityTileSurface::Nabapara) == (t >= first.back()), "the parcel's ground is outside every collision part");
}

void TestHouses(const CityTile& tile)
{
    std::size_t open = 0;
    for (std::size_t level = 0; level < tile.Levels.size(); ++level)
    {
        const CityTileLevel& l = tile.Levels[level];
        for (std::size_t b = 0; b < l.Buildings.size(); ++b)
        {
            const CityTileBuilding& house = l.Buildings[b];
            const std::string name = Name(tile) + " level " + std::to_string(level) + " house " + std::to_string(house.Source);
            Edges edges;
            double volume = 0.0;
            std::int32_t bottom = 1 << 30;
            const auto put = [&](V p, V q, V r) {
                edges.Triangle(p, q, r);
                const double x0 = p.X - l.Walls[house.FirstWall].X0, y0 = p.Y - l.Walls[house.FirstWall].Y0, x1 = q.X - l.Walls[house.FirstWall].X0,
                             y1 = q.Y - l.Walls[house.FirstWall].Y0, x2 = r.X - l.Walls[house.FirstWall].X0, y2 = r.Y - l.Walls[house.FirstWall].Y0;
                const double z0 = p.Z - l.Walls[house.FirstWall].ZBottom, z1 = q.Z - l.Walls[house.FirstWall].ZBottom, z2 = r.Z - l.Walls[house.FirstWall].ZBottom;
                volume += (x0 * (y1 * z2 - y2 * z1) - y0 * (x1 * z2 - x2 * z1) + z0 * (x1 * y2 - x2 * y1)) / 6.0;
            };
            Check(house.WallCount >= 3 && house.RoofCount >= 1, "a house has walls and a roof", name);
            for (std::uint32_t w = house.FirstWall; w < house.FirstWall + house.WallCount; ++w)
            {
                const CityTileWall& wall = l.Walls[w];
                Check(wall.Building == b, "walls point back to their house", name);
                const auto c = CityTileWallCorners(wall);
                put(c[0], c[1], c[2]);
                put(c[0], c[2], c[3]);
                bottom = std::min(bottom, wall.ZBottom);
                const double dx = wall.X1 - wall.X0, dy = wall.Y1 - wall.Y0, length = std::hypot(dx, dy), high = wall.ZTop - wall.ZBottom;
                // (B - A) x (C - A) with A, B at the bottom and C above B.
                const double nx = dy * high, ny = -dx * high, n = std::hypot(nx, ny);
                Check(high > 0 && n > 0 && std::abs(nx / n - wall.NormalX) < 1e-3 && std::abs(ny / n - wall.NormalY) < 1e-3, "the stored normal is the face's own", name);
                Check(std::abs((wall.U0 - wall.U1) - length) <= 1.0, "U runs in real metres, left to right from outside", name);
                Check(wall.CoveredTo >= wall.ZBottom && wall.CoveredTo <= wall.ZTop, "covered height lies on the wall", name);
            }
            for (std::uint32_t t = house.FirstRoof; t < house.FirstRoof + house.RoofCount; ++t)
                put(l.Roofs.Vertices[l.Roofs.Triangles[t * 3]], l.Roofs.Vertices[l.Roofs.Triangles[t * 3 + 1]], l.Roofs.Vertices[l.Roofs.Triangles[t * 3 + 2]]);
            if (house.Passage || house.BridgeCut)
                continue; // built from an upper and lower part that only touch
            std::string where;
            const std::size_t gaps = edges.Count([&](V p, V q) { return p.Z == bottom && q.Z == bottom; }, &where);
            open += gaps;
            Check(gaps == 0, "a house is closed except below the ground", name + " " + where);
            Check(volume > 0.0, "a house is turned outside out", name);
        }
        std::set<std::uint32_t> seen;
        for (const CityTileBuilding& house : l.Buildings)
            Check(seen.insert(house.Source).second, "each house once");
    }
}

/** Point test in the plan of a solid; edges do not count. */
bool Inside(const CityTile& tile, const CityTileSolid& solid, double x, double y, double* bottom = nullptr, double* top = nullptr)
{
    const CityTileSolidPoint* p = &tile.Collision.Points[solid.FirstPoint];
    for (std::size_t i = 0; i < solid.PointCount; ++i)
    {
        const CityTileSolidPoint &a = p[i], &b = p[(i + 1) % solid.PointCount];
        if ((b.X - a.X) * (y - a.Y) - (b.Y - a.Y) * (x - a.X) <= 1e-6)
            return false;
    }
    // Sloping top and bottom: from the first three corners that span a plane; decks are level across, so any three will do.
    for (std::size_t i = 2; i < solid.PointCount && bottom != nullptr; ++i)
    {
        const double det = (static_cast<double>(p[i - 1].X) - p[0].X) * (p[i].Y - p[0].Y) - (static_cast<double>(p[i - 1].Y) - p[0].Y) * (p[i].X - p[0].X);
        const double u = ((x - p[0].X) * (p[i].Y - p[0].Y) - (y - p[0].Y) * (p[i].X - p[0].X)) / det;
        const double v = ((p[i - 1].X - p[0].X) * (y - p[0].Y) - (p[i - 1].Y - p[0].Y) * (x - p[0].X)) / det;
        if (u < -1e-9 || v < -1e-9 || u + v > 1.0 + 1e-9)
            continue;
        *bottom = p[0].ZBottom + u * (p[i - 1].ZBottom - p[0].ZBottom) + v * (p[i].ZBottom - p[0].ZBottom);
        *top = p[0].ZTop + u * (p[i - 1].ZTop - p[0].ZTop) + v * (p[i].ZTop - p[0].ZTop);
    }
    return true;
}

void TestSolids(const CityTile& tile)
{
    std::size_t points = 0;
    for (std::size_t i = 0; i < tile.Collision.Solids.size(); ++i)
    {
        const CityTileSolid& solid = tile.Collision.Solids[i];
        const std::string name = Name(tile) + " solid " + std::to_string(i) + " kind " + std::to_string(static_cast<int>(solid.Kind));
        Check(solid.FirstPoint == points && solid.PointCount >= 3, "solids follow each other", name);
        points += solid.PointCount;
        Check(i == 0 || tile.Collision.Solids[i - 1].Cell <= solid.Cell, "solids are sorted by part", name);
        std::int64_t area = 0;
        for (std::size_t k = 0; k < solid.PointCount; ++k)
        {
            const auto at = [&](std::size_t j) {
                const CityTileSolidPoint& p = tile.Collision.Points[solid.FirstPoint + j % solid.PointCount];
                return V{p.X, p.Y, 0};
            };
            Check(Cross(at(k), at(k + 1), at(k + 2)) >= 0, "solids are convex", name);
            Check(tile.Collision.Points[solid.FirstPoint + k].ZTop > tile.Collision.Points[solid.FirstPoint + k].ZBottom, "solids have height", name);
            area += static_cast<std::int64_t>(at(k).X) * at(k + 1).Y - static_cast<std::int64_t>(at(k).Y) * at(k + 1).X;
        }
        Check(area > 0, "solids have area", name);
    }
    Check(points == tile.Collision.Points.size(), "no stray points");
}

/** Smallest ClearCm of the streets; and it agrees with the solids: no free width of a walker where a solid covers the middle of a narrow street. */
void TestClearance(const std::map<Place, CityTile>& tiles)
{
    for (const auto& [place, tile] : tiles)
    {
        std::vector<const CityTileStreet*> tight;
        for (const CityTileStreet& street : tile.Streets)
        {
            Check(street.ClearCm >= 0 && street.ClearCm <= street.WidthCm, "the free width lies between nothing and the whole street", Name(tile));
            if (!street.FootOnly && street.WidthCm >= 250 && street.ClearCm < 250)
                tight.push_back(&street);
        }
        Check(tight.size() == tile.Report.StreetsTooTightForCars, "the report counts the tight streets", Name(tile));
        Check(tile.Report.StreetMetresShut == 0, "a walker's width is free on every metre of street", Name(tile) + " " + std::to_string(tile.Report.StreetMetresShut) + " m shut");
        for (const CityTileStreet* street : tight)
            std::cout << "  " << Name(tile) << " way " << street->Way << ": " << street->ClearCm << " of " << street->WidthCm << " cm free\n";
    }
}

/** Walks every street line in steps of a metre; nothing solid may stand on it between 50 cm and 180 cm above the road. */
void TestStreetLines(const std::map<Place, CityTile>& tiles)
{
    std::size_t samples = 0, hits = 0;
    double metres = 0.0;
    for (const auto& [place, tile] : tiles)
    {
        for (const CityTileStreet& street : tile.Streets)
        {
            for (std::size_t i = 1; i < street.Points.size(); ++i)
            {
                const V a = street.Points[i - 1], b = street.Points[i];
                const double length = std::hypot(b.X - a.X, b.Y - a.Y);
                metres += length / 100.0;
                const int parts = std::max(1, static_cast<int>(length / 100.0));
                for (int k = 0; k <= parts; ++k)
                {
                    const double t = static_cast<double>(k) / parts;
                    const double x = a.X + (b.X - a.X) * t, y = a.Y + (b.Y - a.Y) * t, z = a.Z + (b.Z - a.Z) * t;
                    ++samples;
                    for (const auto& [otherPlace, other] : tiles)
                    {
                        const double ox = x + (place.first - otherPlace.first) * static_cast<double>(Size), oy = y + (place.second - otherPlace.second) * static_cast<double>(Size);
                        if (ox < -6000 || oy < -6000 || ox > Size + 6000 || oy > Size + 6000)
                            continue;
                        for (const CityTileSolid& solid : other.Collision.Solids)
                        {
                            const CityTileSolidPoint& near = other.Collision.Points[solid.FirstPoint];
                            if (std::abs(near.X - ox) > 12000 || std::abs(near.Y - oy) > 12000)
                                continue;
                            double bottom = 0.0, top = 0.0;
                            if (Inside(other, solid, ox, oy, &bottom, &top) && bottom < z + 180 && top > z + 50)
                            {
                                ++hits;
                                std::ostringstream where;
                                where << Name(tile) << " way " << street.Way << " at " << x << "," << y << " z " << z << " kind " << static_cast<int>(solid.Kind) << " " << bottom << ".." << top;
                                constexpr std::array<const char*, 6> kinds{"a house", "a bridge", "a bridge barrier", "a pier", "a compound wall", "a tree"};
                                Check(false, std::string("a street line on ") + (street.OnDeck ? "a bridge" : "the ground") + " runs into " + kinds[static_cast<std::size_t>(solid.Kind)], where.str());
                            }
                        }
                    }
                }
            }
        }
    }
    std::cout << "street lines: " << static_cast<int>(metres) << " m, " << samples << " samples, " << hits << " inside a solid\n";
}

void TestSeams(const std::map<Place, CityTile>& tiles, const City& city)
{
    for (const auto& [place, tile] : tiles)
    {
        for (const Place next : {Place{place.first + 1, place.second}, Place{place.first, place.second + 1}})
        {
            const auto found = tiles.find(next);
            if (found == tiles.end())
                continue;
            const bool east = next.first != place.first;
            const V move{east ? Size : 0, east ? 0 : Size, 0};
            const auto notShared = [&](V a, V b) { return east ? a.X != Size || b.X != Size : a.Y != Size || b.Y != Size; };
            std::size_t shared = 0;
            for (std::size_t mine = 0; mine < 3; ++mine)
            {
                Edges alone;
                alone.Mesh(tile.Levels[mine].Ground);
                if (mine == 0)
                    shared = alone.Count(notShared);
                for (std::size_t theirs = 0; theirs < 3; ++theirs)
                {
                    Edges edges;
                    edges.Mesh(tile.Levels[mine].Ground);
                    edges.Mesh(found->second.Levels[theirs].Ground, move);
                    std::string where;
                    // Upright edges at the two corners belong to four tiles, so only the inner part of the seam is judged for them.
                    const std::size_t open = edges.Count([&](V a, V b) {
                        const std::int32_t along = east ? a.Y : a.X;
                        return notShared(a, b) || (a.X == b.X && a.Y == b.Y && (along == 0 || along == Size));
                    }, &where);
                    Check(open == 0, "neighbour tiles meet exactly", Name(tile) + "/" + Name(found->second) + " levels " + std::to_string(mine) + "," + std::to_string(theirs) + " " + where);
                }
            }
            // Bridges and streets that leave one tile arrive in the other at the same height.
            std::set<V> leaving, arriving;
            const auto ends = [&](const CityTile& one, std::int32_t at, V by, std::set<V>& out) {
                for (const CityTileStreet& street : one.Streets)
                    for (const V p : {street.Points.front(), street.Points.back()})
                        if ((east ? p.X : p.Y) == at)
                            out.insert({p.X + by.X, p.Y + by.Y, p.Z});
            };
            ends(tile, Size, {}, leaving);
            ends(found->second, 0, move, arriving);
            const CityPackPoint corner = CityPackTileOrigin(tile.Column, tile.Row);
            for (const std::set<V>* one : {&leaving, &arriving})
            {
                for (const V p : *one)
                {
                    if ((one == &leaving ? arriving : leaving).contains(p))
                        continue;
                    // A street that ends at a Gate plot just beside the seam has nothing left on the other side.
                    const bool stub = std::any_of(city.Gates.begin(), city.Gates.end(), [&](const CityTileGatePlot& plot) {
                        const CityFrame::CityPoint at = CityFrame::ToCity({plot.EastM, plot.NorthM});
                        return std::hypot(p.X + corner.X - at.XCm, p.Y + corner.Y - at.YCm) < std::hypot(plot.WidthCm, plot.DepthCm) / 2.0 + 200.0;
                    });
                    Check(stub, "streets and bridges cross the seam at one height", Name(tile) + "/" + Name(found->second) + " " + std::to_string(p.X) + "," + std::to_string(p.Y) + "," + std::to_string(p.Z));
                }
            }
            if (tiles.size() <= 16)
                std::cout << "seam " << Name(tile) << "/" << Name(found->second) << ": " << shared << " edges, " << leaving.size() << " streets\n";
        }
    }
}

/** Nothing of the city inside the parcel; its ground is exactly the rectangle; the way out exists. */
void TestParcel(const std::map<Place, CityTile>& tiles, CityPackPoint shift)
{
    const CityTileParcel parcel = NabaparaParcel();
    std::int64_t area = 0;
    for (const auto& [place, tile] : tiles)
    {
        const CityPackPoint corner = CityPackTileOrigin(tile.Column, tile.Row);
        const auto inside = [&](std::int32_t x, std::int32_t y) {
            const std::int32_t gx = x + corner.X - shift.X, gy = y + corner.Y - shift.Y;
            return gx > parcel.X0 + 1 && gx < parcel.X1 - 1 && gy > parcel.Y0 + 1 && gy < parcel.Y1 - 1;
        };
        for (const CityTileLevel& level : tile.Levels)
        {
            for (const CityTileMesh* mesh : {&level.Works, &level.Rails, &level.Roofs, &level.Water})
                for (const V& v : mesh->Vertices)
                    Check(!inside(v.X, v.Y), "nothing of the city stands in the parcel", Name(tile));
            for (const CityTileWall& wall : level.Walls)
                Check(!inside(wall.X0, wall.Y0), "no house stands in the parcel", Name(tile));
            Check(TwiceAreaOf(level.Ground, CityTileSurface::Nabapara) == TwiceAreaOf(tile.Levels[0].Ground, CityTileSurface::Nabapara), "the parcel is the same in every level");
        }
        for (const CityTileSolidPoint& p : tile.Collision.Points)
            Check(!inside(p.X, p.Y), "nothing solid in the parcel", Name(tile));
        area += TwiceAreaOf(tile.Levels[0].Ground, CityTileSurface::Nabapara);
        for (std::size_t t = 0; t < tile.Levels[0].Ground.Surfaces.size(); ++t)
            for (std::size_t e = 0; e < 3 && tile.Levels[0].Ground.Surfaces[t] == CityTileSurface::Nabapara; ++e)
                Check(tile.Levels[0].Ground.Vertices[tile.Levels[0].Ground.Triangles[t * 3 + e]].Z == -200, "the parcel's rim lies at the lane's road height");
    }
    Check(area == 2ll * (parcel.X1 - parcel.X0) * (parcel.Y1 - parcel.Y0), "the parcel is cut out exactly");
    const auto home = tiles.find({30, 15});
    if (home == tiles.end())
        return;
    const CityTileJoin& join = home->second.Report.Join;
    Check(join.Found, "Main Road reaches a real street");
    std::cout << "parcel " << (parcel.X1 - parcel.X0) / 100 << " x " << (parcel.Y1 - parcel.Y0) / 100 << " m; Main Road (" << join.From.X << "," << join.From.Y << ") meets way " << join.Way
              << " after " << (join.To.Y - join.From.Y) / 100.0 << " m\n";
}

void TestGates(const City& city)
{
    Check(city.Gates.size() == 14, "fourteen Gate plots");
    for (const CityTileGatePlot& plot : city.Gates)
    {
        const CityFrame::CityPoint game = CityFrame::ToCity({plot.EastM, plot.NorthM});
        const auto at = CityPackTileAt(game.XCm, game.YCm);
        Check(at.has_value(), "the plot lies on the map", plot.Id);
        if (!at)
            continue;
        City one;
        one.Gates = city.Gates;
        for (int i = 0; i < 9; ++i)
        {
            const Place place{at->X + i % 3 - 1, at->Y + i / 3 - 1};
            one.Packs.emplace(place, EmptyTile(place));
        }
        std::int64_t area = 0;
        for (const auto& [place, pack] : one.Packs)
        {
            if (std::max(std::abs(place.first - at->X), std::abs(place.second - at->Y)) > 1)
                continue;
            const CityTileResult built = BuildCityTile(one.Input(place));
            Check(built.Ok, "a tile round a Gate plot is built", plot.Id + " " + built.Error);
            const CityTileMesh& ground = built.Tile.Levels[0].Ground;
            area += TwiceAreaOf(ground, CityTileSurface::GatePlot);
            std::set<std::int32_t> heights;
            for (std::size_t t = 0; t < ground.Surfaces.size(); ++t)
                for (std::size_t e = 0; e < 3 && ground.Surfaces[t] == CityTileSurface::GatePlot; ++e)
                    heights.insert(ground.Vertices[ground.Triangles[t * 3 + e]].Z);
            Check(heights.size() <= 1, "the plot is level", plot.Id);
        }
        const double want = static_cast<double>(plot.WidthCm) * plot.DepthCm;
        Check(std::abs(area / 2.0 - want) < want * 0.002, "the whole plot is kept free", plot.Id + " " + std::to_string(area / 2.0 / 1e4) + " m2");
    }
}

/** The plot of site 1 lies across the edge between two real tiles. */
void TestCanalWorks(const std::map<Place, CityTile>& tiles, const City& city)
{
    const auto plot = std::find_if(city.Gates.begin(), city.Gates.end(), [](const CityTileGatePlot& p) { return p.Id == "gate.kolkata.canal_works"; });
    if (plot == city.Gates.end() || !tiles.contains({30, 15}) || !tiles.contains({30, 16}))
    {
        Check(false, "the Canal Works plot and its tiles are here");
        return;
    }
    const std::int64_t north = TwiceAreaOf(tiles.at({30, 15}).Levels[0].Ground, CityTileSurface::GatePlot), south = TwiceAreaOf(tiles.at({30, 16}).Levels[0].Ground, CityTileSurface::GatePlot);
    Check(north > 0 && south > 0 && std::abs((north + south) / 2.0 - static_cast<double>(plot->WidthCm) * plot->DepthCm) < 40000, "the Canal Works plot is whole over the seam");
    const CityFrame::CityPoint centre = CityFrame::ToCity({plot->EastM, plot->NorthM});
    for (const auto& [place, tile] : tiles)
    {
        const CityPackPoint corner = CityPackTileOrigin(tile.Column, tile.Row);
        for (const CityTileSolid& solid : tile.Collision.Solids)
            for (const double dx : {-1900.0, 0.0, 1900.0})
                for (const double dy : {-2100.0, 0.0, 2100.0})
                    Check(!Inside(tile, solid, centre.XCm - corner.X + dx, centre.YCm - corner.Y + dy), "nothing solid on the Canal Works plot");
    }
}

/** Two crossing streets, a canal with a bridge, a house with a yard, a house over a passage; made by hand, every number known. */
void TestSmallCity()
{
    City city;
    CityPackTile tile = EmptyTile({5, 5});
    const auto road = [&](CityPackPoint a, CityPackPoint b, CityPackRoadClass kind, std::int32_t width) -> CityPackRoad& { return AddRoad(tile, a, b, kind, width); };
    road({2000, 10000}, {30000, 10000}, CityPackRoadClass::Primary, 1000);
    road({10000, 2000}, {10000, 28000}, CityPackRoadClass::Residential, 450);
    road({10000, 28000}, {10000, 32000}, CityPackRoadClass::Residential, 450).Bridge = true;
    road({10000, 32000}, {10000, 45000}, CityPackRoadClass::Residential, 450);
    road({20000, 12000}, {20000, 20000}, CityPackRoadClass::Footway, 200).Passage = true;
    CityPackArea<CityPackWaterKind> canal;
    canal.Kind = CityPackWaterKind::Canal;
    canal.Rings = {{{0, 29000}, {Size, 29000}, {Size, 31000}, {0, 31000}}};
    tile.Water.push_back(canal);
    const auto house = [&](std::vector<CityPackRing> rings, std::int32_t height) { AddHouse(tile, std::move(rings), height); };
    house({{{12000, 12000}, {14000, 12000}, {14000, 14000}, {12000, 14000}}, {{12500, 12500}, {12500, 13500}, {13500, 13500}, {13500, 12500}}}, 930);
    house({{{19000, 14000}, {21000, 14000}, {21000, 15000}, {19000, 15000}}}, 930);
    house({{{21000, 14000}, {22000, 14000}, {22000, 15000}, {21000, 15000}}}, 620);
    city.Packs.emplace(Place{5, 5}, tile);
    const CityTileResult built = BuildCityTile(city.Input({5, 5}));
    Check(built.Ok, "the small city is built", built.Error);
    if (!built.Ok)
        return;
    std::map<Place, CityTile> all;
    all.emplace(Place{5, 5}, built.Tile);
    const CityTile& t = all.at({5, 5});
    TestGround(t);
    TestHouses(t);
    TestSolids(t);
    TestStreetLines(all);
    const CityTileLevel& near = t.Level(CityTileDetail::Near);
    Check(near.Buildings.size() == 3, "three houses");
    Check(t.Report.BuildingsCut == 1, "one house stands over the passage");
    // Yard house: 8 outer and yard walls, no parapet because of the yard. Every wall's normal leaves the solid.
    const auto solidAt = [](double x, double y) { return x > 12000 && x < 14000 && y > 12000 && y < 14000 && !(x > 12500 && x < 13500 && y > 12500 && y < 13500); };
    Check(near.Buildings[0].WallCount == 8, "outer and yard walls");
    for (std::uint32_t w = 0; w < near.Buildings[0].WallCount; ++w)
    {
        const CityTileWall& wall = near.Walls[near.Buildings[0].FirstWall + w];
        const double x = (wall.X0 + wall.X1) / 2.0, y = (wall.Y0 + wall.Y1) / 2.0;
        Check(!solidAt(x + wall.NormalX * 5, y + wall.NormalY * 5) && solidAt(x - wall.NormalX * 5, y - wall.NormalY * 5), "normals leave the house, in the yard too");
        const double right = wall.X0 * -wall.NormalY + wall.Y0 * wall.NormalX, left = wall.X1 * -wall.NormalY + wall.Y1 * wall.NormalX;
        // Facing a wall, map-right is the normal turned by a quarter: for a south wall (0, 1) seen from the south, right is east (+X).
        Check((wall.U0 > wall.U1) && (right - left) * -1 > 0 == true, "U grows to the right for someone facing the wall");
    }
    // The two houses that touch: the shared wall is covered up to the lower roof.
    bool covered = false;
    for (std::uint32_t w = 0; w < near.Buildings[1].WallCount; ++w)
    {
        const CityTileWall& wall = near.Walls[near.Buildings[1].FirstWall + w];
        covered = covered || (wall.X0 == 21000 && wall.X1 == 21000 && wall.CoveredTo == std::min(wall.ZTop, near.Buildings[2].RoofZ));
    }
    Check(covered, "a party wall is marked blank up to the neighbour's roof");
    // Heights: road, footpath, water, bed.
    const auto zAt = [&](const CityTileMesh& mesh, double x, double y) {
        for (std::size_t i = 0; i < mesh.Surfaces.size(); ++i)
        {
            const V a = mesh.Vertices[mesh.Triangles[i * 3]], b = mesh.Vertices[mesh.Triangles[i * 3 + 1]], c = mesh.Vertices[mesh.Triangles[i * 3 + 2]];
            const double det = static_cast<double>(Cross(a, b, c));
            if (det <= 0)
                continue;
            const double u = ((x - a.X) * (c.Y - a.Y) - (y - a.Y) * (c.X - a.X)) / det, v = ((b.X - a.X) * (y - a.Y) - (b.Y - a.Y) * (x - a.X)) / det;
            if (u >= 0 && v >= 0 && u + v <= 1)
                return a.Z + u * (b.Z - a.Z) + v * (c.Z - a.Z);
        }
        return 1e9;
    };
    Check(std::abs(zAt(near.Ground, 5000, 10000) - (400 - 770)) < 3, "a road far from water lies at the mapped height");
    Check(std::abs(zAt(near.Ground, 5000, 10600) - zAt(near.Ground, 5000, 10400) - 15) < 3, "the footpath is 15 cm higher");
    Check(zAt(near.Water, 25000, 30000) == -640 && zAt(near.Ground, 25000, 30000) == -790, "canal water and bed");
    Check(zAt(near.Works, 10000, 30000) > -640 + 150, "the bridge is above the water");
}

void Report(const CityTile& tile, double seconds)
{
    const auto kb = [](std::size_t bytes) { return static_cast<double>(bytes) / 1024.0; };
    std::cout << std::fixed << std::setprecision(1) << Name(tile) << ": " << seconds * 1000.0 << " ms, " << kb(CityTileBytes(tile)) << " KB in memory\n";
    const char* names[] = {"near", "middle", "far"};
    for (std::size_t i = 0; i < 3; ++i)
    {
        const CityTileLevel& l = tile.Levels[i];
        std::cout << "  " << names[i] << ": " << kb(CityTileLevelBytes(l)) << " KB; ground " << l.Ground.Surfaces.size() << ", water " << l.Water.Surfaces.size() << ", works "
                  << l.Works.Surfaces.size() << ", rails " << l.Rails.Surfaces.size() << ", roofs " << l.Roofs.Surfaces.size() << ", walls " << l.Walls.size() * 2 << " triangles; "
                  << l.Buildings.size() << " houses\n";
    }
    std::array<int, 6> kinds{};
    std::array<int, 64> cells{};
    for (const CityTileSolid& solid : tile.Collision.Solids)
    {
        ++kinds[static_cast<std::size_t>(solid.Kind)];
        ++cells[solid.Cell];
    }
    std::cout << "  collision: " << kb(CityTileCollisionBytes(tile)) << " KB + near ground; solids " << tile.Collision.Solids.size() << " (houses " << kinds[0] << ", decks " << kinds[1] << ", deck barriers "
              << kinds[2] << ", piers " << kinds[3] << ", walls " << kinds[4] << ", trees " << kinds[5] << "), most in one 64 m part " << *std::max_element(cells.begin(), cells.end()) << "\n"
              << "  houses removed " << tile.Report.BuildingsRemoved << ", cut " << tile.Report.BuildingsCut << ", without parapet " << tile.Report.ParapetsLeftOut << "; deck pieces removed "
              << tile.Report.DeckPiecesRemoved << ", narrowed " << tile.Report.DeckNarrowed << "; houses in a bridge's way removed " << tile.Report.BridgeHousesRemoved << ", cut " << tile.Report.BridgeHousesCut << "; piers left out " << tile.Report.PiersLeftOut
              << "; bridge ends closed " << tile.Report.BridgeEndsClosed << "; street metres shut " << tile.Report.StreetMetresShut << ", streets too tight for cars " << tile.Report.StreetsTooTightForCars << "; street metres under low ramps " << tile.Report.StreetMetresUnderRamps << "; rounds " << tile.Report.PlanarRounds << "; street pieces " << tile.Streets.size() << "; trees " << tile.Trees.size() << "\n";
}

std::map<Place, CityTile> BuildAll(const City& city, bool report)
{
    std::map<Place, CityTile> out;
    for (const auto& [place, pack] : city.Packs)
    {
        const auto start = std::chrono::steady_clock::now();
        CityTileResult built = BuildCityTile(city.Input(place));
        const double seconds = std::chrono::duration<double>(std::chrono::steady_clock::now() - start).count();
        Check(built.Ok, "tile is built", built.Error);
        if (!built.Ok)
            continue;
        if (report)
            Report(built.Tile, seconds);
        out.emplace(place, std::move(built.Tile));
    }
    return out;
}
/** Every check that holds for any map folder; prints the failures by kind. */
void Sweep(const City& city)
{
    const auto start = std::chrono::steady_clock::now();
    const std::map<Place, CityTile> tiles = BuildOnTwoThreads(city);
    const double seconds = std::chrono::duration<double>(std::chrono::steady_clock::now() - start).count();
    std::size_t bytes = 0;
    CityTileReport sum;
    std::uint32_t tilesShut = 0;
    for (const auto& [place, tile] : tiles)
    {
        TestGround(tile);
        TestHouses(tile);
        TestSolids(tile);
        bytes += CityTileBytes(tile);
        sum.BridgeHousesRemoved += tile.Report.BridgeHousesRemoved;
        sum.BridgeHousesCut += tile.Report.BridgeHousesCut;
        sum.BridgeEndsClosed += tile.Report.BridgeEndsClosed;
        sum.PiersLeftOut += tile.Report.PiersLeftOut;
        sum.StreetMetresShut += tile.Report.StreetMetresShut;
        sum.StreetMetresUnderRamps += tile.Report.StreetMetresUnderRamps;
        sum.StreetsTooTightForCars += tile.Report.StreetsTooTightForCars;
        tilesShut += tile.Report.StreetMetresShut > 0 ? 1u : 0u;
        for (const CityTileStreet& street : tile.Streets)
            if (street.ClearCm < std::min(70, street.WidthCm))
                std::cout << "  shut: " << Name(tile) << " way " << street.Way << (street.OnDeck ? " bridge" : " ground") << (street.Passage ? " passage" : "") << ", " << street.ClearCm << " of " << street.WidthCm
                          << " cm free, from " << street.Points.front().X << "," << street.Points.front().Y << " to " << street.Points.back().X << "," << street.Points.back().Y << "\n";
    }
    std::cout << tiles.size() << " tiles in " << seconds << " s on two threads, " << static_cast<double>(bytes) / 1048576.0 << " MB\n"
              << "houses in a bridge's way: removed " << sum.BridgeHousesRemoved << ", cut " << sum.BridgeHousesCut << "; piers left out " << sum.PiersLeftOut << "; bridge ends closed " << sum.BridgeEndsClosed << "; street metres under low ramps "
              << sum.StreetMetresUnderRamps << "; street metres shut " << sum.StreetMetresShut << " in " << tilesShut << " tiles; streets too tight for cars " << sum.StreetsTooTightForCars << "\n";
    TestSeams(tiles, city);
    TestStreetLines(tiles);
}
} // namespace

int main(int argc, char** argv)
{
    TestSmallCity();
    if (argc < 3)
    {
        Check(false, "give the map tile folder and the Gate site file");
        return Finish("City tile tests");
    }
    City city = Load(argv[1], argv[2]);
    if (argc > 3 && std::string_view(argv[3]) == "sweep")
    {
        Sweep(city);
        return Finish("City tile sweep");
    }
    TestGates(city);
    // The second run tries another game origin (parcel 20 m west, 50 m north), which keeps the parcel clear of the flyovers.
    for (const CityPackPoint shift : {CityPackPoint{0, 0}, CityPackPoint{-2000, -5000}})
    {
        std::cout << "--- parcel moved by " << shift.X << ", " << shift.Y << "\n";
        city.Shift = shift;
        const std::map<Place, CityTile> tiles = BuildAll(city, true);
        for (const auto& [place, tile] : tiles)
        {
            TestGround(tile);
            TestHouses(tile);
            TestSolids(tile);
        }
        TestSeams(tiles, city);
        TestParcel(tiles, shift);
        TestCanalWorks(tiles, city);
        TestStreetLines(tiles);
        TestClearance(tiles);
        const std::map<Place, CityTile> again = BuildAll(city, false);
        for (const auto& [place, tile] : tiles)
            Check(CityTileToBytes(tile) == CityTileToBytes(again.at(place)), "the same input gives the same bytes", Name(tile));
    }
    CityTileInput wrong = city.Input(city.Packs.begin()->first);
    std::swap(wrong.Around[4], wrong.Around[0]);
    Check(!BuildCityTile(wrong).Ok && !BuildCityTile({}).Ok, "a missing or misplaced tile is refused");
    return Finish("City tile tests");
}
