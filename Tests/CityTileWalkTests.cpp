// A walker of 35 cm radius on the finished tiles: from Nabapara's Main Road over the canal bridge to the river, and along every street.
// Uses only the collision that the game gets: near ground triangles and solids. Arguments: map tile folder, Gate site file; third, optional:
// "sweep" (only the open bridge edges, over every tile of any map folder) or "report" (the walk, on other tiles than the four of the repository).
#include "CityTileTestSupport.h"

#include <algorithm>
#include <chrono>
#include <cmath>
#include <memory>
#include <optional>
#include <set>
#include <string_view>

using namespace CityTileTest;

namespace
{
constexpr std::int32_t Cell = 25;
constexpr double Radius = 35.0;
constexpr double Head = 180.0;
constexpr double Step = 45.0;
/** Cosine of Unreal's usual steepest floor, 44.765 degrees. */
constexpr double Steepest = 0.71;
constexpr std::int16_t None = -32768;

/** Two floors: the ground and the bridges over it. */
struct Walk
{
    std::int32_t X0 = 0, Y0 = 0, Columns = 0, Rows = 0; // game centimetres
    std::array<std::vector<std::int16_t>, 2> Floor;
    std::array<std::vector<std::uint8_t>, 2> Shut;
    std::array<std::vector<std::uint8_t>, 2> Came; // 0 not reached, 1 start, 2.. direction and floor it came from
    std::size_t Reached = 0;

    std::size_t At(std::int32_t column, std::int32_t row) const { return static_cast<std::size_t>(row) * static_cast<std::size_t>(Columns) + static_cast<std::size_t>(column); }
    double X(std::int32_t column) const { return X0 + (column + 0.5) * Cell; }
    double Y(std::int32_t row) const { return Y0 + (row + 0.5) * Cell; }

    template <typename Function>
    void Each(double lowX, double lowY, double highX, double highY, Function&& call) const
    {
        const std::int32_t c0 = std::max(0, static_cast<std::int32_t>(std::floor((lowX - X0) / Cell - 0.5))), c1 = std::min(Columns - 1, static_cast<std::int32_t>(std::ceil((highX - X0) / Cell)));
        const std::int32_t r0 = std::max(0, static_cast<std::int32_t>(std::floor((lowY - Y0) / Cell - 0.5))), r1 = std::min(Rows - 1, static_cast<std::int32_t>(std::ceil((highY - Y0) / Cell)));
        for (std::int32_t row = r0; row <= r1; ++row)
            for (std::int32_t column = c0; column <= c1; ++column)
                call(column, row);
    }
};

struct Plane
{
    double X = 0, Y = 0, Z = 0, Dx = 0, Dy = 0;
    double At(double x, double y) const { return Z + (x - X) * Dx + (y - Y) * Dy; }
};

Plane Through(const std::array<double, 9>& p)
{
    const double ax = p[3] - p[0], ay = p[4] - p[1], az = p[5] - p[2], bx = p[6] - p[0], by = p[7] - p[1], bz = p[8] - p[2];
    const double det = ax * by - ay * bx;
    return {p[0], p[1], p[2], (az * by - ay * bz) / det, (ax * bz - az * bx) / det};
}

Walk Make(const std::map<Place, CityTile>& tiles, bool whole = true)
{
    Walk w;
    std::int32_t x1 = -(1 << 30), y1 = x1;
    w.X0 = w.Y0 = 1 << 30;
    for (const auto& [place, tile] : tiles)
    {
        const CityPackPoint corner = CityPackTileOrigin(tile.Column, tile.Row);
        w.X0 = std::min(w.X0, corner.X);
        w.Y0 = std::min(w.Y0, corner.Y);
        x1 = std::max(x1, corner.X + Size);
        y1 = std::max(y1, corner.Y + Size);
    }
    w.Columns = (x1 - w.X0) / Cell;
    w.Rows = (y1 - w.Y0) / Cell;
    const std::size_t count = static_cast<std::size_t>(w.Columns) * static_cast<std::size_t>(w.Rows);
    for (int floor = 0; floor < 2; ++floor)
    {
        w.Floor[static_cast<std::size_t>(floor)].assign(count, None);
        w.Shut[static_cast<std::size_t>(floor)].assign(count, 0);
        w.Came[static_cast<std::size_t>(floor)].assign(count, 0);
    }
    std::size_t holes = 0;
    for (const auto& [place, tile] : tiles)
    {
        const CityPackPoint corner = CityPackTileOrigin(tile.Column, tile.Row);
        const CityTileMesh& ground = tile.Level(CityTileDetail::Near).Ground;
        for (std::size_t t = 0; t < tile.Collision.GroundFirst.back(); ++t)
        {
            if (ground.Surfaces[t] == CityTileSurface::Kerb)
                continue;
            std::array<double, 9> p{};
            for (std::size_t e = 0; e < 3; ++e)
            {
                const CityTileVertex v = ground.Vertices[ground.Triangles[t * 3 + e]];
                p[e * 3] = v.X + corner.X;
                p[e * 3 + 1] = v.Y + corner.Y;
                p[e * 3 + 2] = v.Z;
            }
            const Plane plane = Through(p);
            const bool wet = ground.Surfaces[t] == CityTileSurface::WaterBed || ground.Surfaces[t] == CityTileSurface::WaterBank;
            const bool steep = 1.0 / std::sqrt(1.0 + plane.Dx * plane.Dx + plane.Dy * plane.Dy) < Steepest;
            w.Each(std::min({p[0], p[3], p[6]}), std::min({p[1], p[4], p[7]}), std::max({p[0], p[3], p[6]}), std::max({p[1], p[4], p[7]}), [&](std::int32_t column, std::int32_t row) {
                const double x = w.X(column), y = w.Y(row);
                for (std::size_t e = 0; e < 3; ++e)
                {
                    const std::size_t a = e * 3, b = (e + 1) % 3 * 3;
                    if ((p[b] - p[a]) * (y - p[a + 1]) - (p[b + 1] - p[a + 1]) * (x - p[a]) < 0.0)
                        return;
                }
                w.Floor[0][w.At(column, row)] = static_cast<std::int16_t>(std::lround(plane.At(x, y)));
                if (wet || steep) // the bank counts as water: who steps on it is brought back
                    w.Shut[0][w.At(column, row)] = 1;
            });
        }
    }
    const auto eachSolid = [&](auto&& call) {
        for (const auto& [place, tile] : tiles)
        {
            const CityPackPoint corner = CityPackTileOrigin(tile.Column, tile.Row);
            for (const CityTileSolid& solid : tile.Collision.Solids)
            {
                std::vector<CityTileSolidPoint> points(tile.Collision.Points.begin() + solid.FirstPoint, tile.Collision.Points.begin() + solid.FirstPoint + solid.PointCount);
                double lowX = 1e9, lowY = 1e9, highX = -1e9, highY = -1e9;
                for (CityTileSolidPoint& p : points)
                {
                    p.X += corner.X;
                    p.Y += corner.Y;
                    lowX = std::min<double>(lowX, p.X);
                    lowY = std::min<double>(lowY, p.Y);
                    highX = std::max<double>(highX, p.X);
                    highY = std::max<double>(highY, p.Y);
                }
                std::array<double, 9> top{}, bottom{};
                std::size_t third = 2;
                while (third + 1 < points.size() &&
                       std::abs((static_cast<double>(points[1].X) - points[0].X) * (points[third].Y - points[0].Y) - (static_cast<double>(points[1].Y) - points[0].Y) * (points[third].X - points[0].X)) < 1.0)
                    ++third;
                for (std::size_t e = 0; e < 3; ++e)
                {
                    const CityTileSolidPoint& p = points[e == 2 ? third : e];
                    top[e * 3] = bottom[e * 3] = p.X;
                    top[e * 3 + 1] = bottom[e * 3 + 1] = p.Y;
                    top[e * 3 + 2] = p.ZTop;
                    bottom[e * 3 + 2] = p.ZBottom;
                }
                call(solid, points, Through(top), Through(bottom), std::array<double, 4>{lowX, lowY, highX, highY});
            }
        }
    };
    /** Distance from a convex plan shape, 0 inside. */
    const auto distance = [](const std::vector<CityTileSolidPoint>& points, double x, double y) {
        bool inside = true;
        double best = 1e18;
        for (std::size_t i = 0; i < points.size(); ++i)
        {
            const CityTileSolidPoint &a = points[i], &b = points[(i + 1) % points.size()];
            const double dx = b.X - a.X, dy = b.Y - a.Y, px = x - a.X, py = y - a.Y;
            inside = inside && dx * py - dy * px >= 0.0;
            const double along = std::clamp((px * dx + py * dy) / std::max(dx * dx + dy * dy, 1e-9), 0.0, 1.0);
            best = std::min(best, (px - dx * along) * (px - dx * along) + (py - dy * along) * (py - dy * along));
        }
        return inside ? 0.0 : std::sqrt(best);
    };
    eachSolid([&](const CityTileSolid& solid, const auto& points, const Plane& top, const Plane&, const std::array<double, 4>& box) {
        if (solid.Kind != CityTileSolidKind::Deck)
            return;
        w.Each(box[0], box[1], box[2], box[3], [&](std::int32_t column, std::int32_t row) {
            if (distance(points, w.X(column), w.Y(row)) > 0.0)
                return;
            std::int16_t& z = w.Floor[1][w.At(column, row)];
            z = std::max(z, static_cast<std::int16_t>(std::lround(top.At(w.X(column), w.Y(row)))));
        });
    });
    eachSolid([&](const CityTileSolid&, const auto& points, const Plane& top, const Plane& bottom, const std::array<double, 4>& box) {
        w.Each(box[0] - Radius, box[1] - Radius, box[2] + Radius, box[3] + Radius, [&](std::int32_t column, std::int32_t row) {
            const double x = w.X(column), y = w.Y(row);
            const std::size_t i = w.At(column, row);
            if ((w.Shut[0][i] != 0 || w.Floor[0][i] == None) && (w.Shut[1][i] != 0 || w.Floor[1][i] == None))
                return;
            if (distance(points, x, y) >= Radius)
                return;
            const double high = top.At(x, y), low = bottom.At(x, y);
            for (std::size_t floor = 0; floor < 2; ++floor)
                if (w.Floor[floor][i] != None && high > w.Floor[floor][i] + Step && low < w.Floor[floor][i] + Head)
                    w.Shut[floor][i] = 1;
        });
    });
    for (std::int32_t row = 0; row < w.Rows; ++row)
        for (std::int32_t column = 0; column < w.Columns; ++column)
            holes += w.Floor[0][w.At(column, row)] == None ? 1u : 0u;
    const CityTileParcel parcel = NabaparaParcel();
    const double parcelCells = static_cast<double>(parcel.X1 - parcel.X0) * (parcel.Y1 - parcel.Y0) / (Cell * Cell);
    Check(!whole || std::abs(static_cast<double>(holes) - parcelCells) < parcelCells * 0.005, "the only place without ground collision is the parcel", std::to_string(holes) + " cells");
    return w;
}

constexpr std::array<std::array<std::int32_t, 2>, 4> Ways{{{1, 0}, {-1, 0}, {0, 1}, {0, -1}}};

void Flood(Walk& w, std::int32_t column, std::int32_t row, std::size_t floor)
{
    struct Spot
    {
        std::int32_t Column, Row;
        std::uint8_t Floor;
    };
    for (auto& came : w.Came)
        std::fill(came.begin(), came.end(), static_cast<std::uint8_t>(0));
    std::vector<Spot> now{{column, row, static_cast<std::uint8_t>(floor)}}, next;
    w.Came[floor][w.At(column, row)] = 1;
    w.Reached = 1;
    while (!now.empty())
    {
        next.clear();
        for (const Spot& spot : now)
        {
            const double z = w.Floor[spot.Floor][w.At(spot.Column, spot.Row)];
            for (std::size_t d = 0; d < 4; ++d)
            {
                const std::int32_t c = spot.Column + Ways[d][0], r = spot.Row + Ways[d][1];
                if (c < 0 || r < 0 || c >= w.Columns || r >= w.Rows)
                    continue;
                const std::size_t i = w.At(c, r);
                for (std::size_t f = 0; f < 2; ++f)
                {
                    if (w.Floor[f][i] == None || w.Shut[f][i] != 0 || w.Came[f][i] != 0 || std::abs(w.Floor[f][i] - z) > Step)
                        continue;
                    w.Came[f][i] = static_cast<std::uint8_t>(2 + d * 2 + spot.Floor);
                    ++w.Reached;
                    next.push_back({c, r, static_cast<std::uint8_t>(f)});
                }
            }
        }
        std::swap(now, next);
    }
}

struct Goal
{
    std::int32_t Column = 0, Row = 0;
    std::size_t Floor = 0;
    double Metres = 0.0;     // off the wanted spot
    double PathMetres = 0.0; // along the grid, so up to 1.4 times the real way
    double DeckMetres = 0.0;
};

/** The reached cell nearest to a place, and the way back. */
std::optional<Goal> Nearest(const Walk& w, double x, double y, double within)
{
    std::optional<Goal> best;
    w.Each(x - within, y - within, x + within, y + within, [&](std::int32_t column, std::int32_t row) {
        for (std::size_t f = 0; f < 2; ++f)
        {
            const double off = std::hypot(w.X(column) - x, w.Y(row) - y);
            if (w.Came[f][w.At(column, row)] != 0 && off <= within && (!best || off / 100.0 < best->Metres))
                best = Goal{column, row, f, off / 100.0, 0.0, 0.0};
        }
    });
    if (best)
    {
        std::int32_t c = best->Column, r = best->Row;
        std::size_t f = best->Floor;
        while (w.Came[f][w.At(c, r)] != 1)
        {
            const std::size_t code = w.Came[f][w.At(c, r)] - 2u;
            best->PathMetres += Cell / 100.0;
            best->DeckMetres += f == 1 ? Cell / 100.0 : 0.0;
            c -= Ways[code / 2][0];
            r -= Ways[code / 2][1];
            f = code % 2;
        }
    }
    return best;
}

std::map<Place, CityTile> Build(const City& city)
{
    std::map<Place, CityTile> tiles;
    for (const auto& [place, pack] : city.Packs)
    {
        CityTileResult built = BuildCityTile(city.Input(place));
        Check(built.Ok, "tile is built", built.Error);
        if (built.Ok)
            tiles.emplace(place, std::move(built.Tile));
    }
    return tiles;
}

/** Going this way from a bridge cell, within 75 cm the walker's whole circle is clear of every bridge at this height, so that he falls. */
bool Falls(const Walk& w, std::int32_t column, std::int32_t row, const std::array<std::int32_t, 2>& way)
{
    const double z = w.Floor[1][w.At(column, row)];
    const auto bridge = [&](std::int32_t c, std::int32_t r) {
        return c >= 0 && r >= 0 && c < w.Columns && r < w.Rows && w.Floor[1][w.At(c, r)] != None && w.Floor[1][w.At(c, r)] >= z - 100.0;
    };
    for (std::int32_t k = 1; k <= 3; ++k)
    {
        bool clear = true;
        for (std::int32_t r = -1; r <= 1; ++r) // 35 cm to every side, corners included
            for (std::int32_t c = -1; c <= 1; ++c)
                clear = clear && !bridge(column + way[0] * k + c, row + way[1] * k + r);
        if (clear)
            return true;
    }
    return false;
}

/** Places where a walker on a bridge can step off a drop of more than a metre. The last 15 m before a tile that is not here do not count. */
void TestBridgeEdges(const Walk& w, const std::map<Place, CityTile>& tiles, const City& city, bool reachedOnly)
{
    struct Spot
    {
        int Cells = 0;
        double X = 0.0, Y = 0.0, Drop = 0.0;
    };
    std::map<std::pair<std::int32_t, std::int32_t>, Spot> places;
    std::size_t decks = 0;
    const CityTileParcel parcel = NabaparaParcel();
    for (std::int32_t row = 1; row + 1 < w.Rows; ++row)
    {
        for (std::int32_t column = 1; column + 1 < w.Columns; ++column)
        {
            const std::size_t i = w.At(column, row);
            if (w.Floor[1][i] == None || w.Shut[1][i] != 0 || (reachedOnly && w.Came[1][i] == 0))
                continue;
            ++decks;
            for (const auto& way : Ways)
            {
                const std::size_t j = w.At(column + way[0], row + way[1]);
                double below = std::max(w.Floor[0][j], w.Floor[1][j]);
                if (below == None)
                {
                    const double gx = w.X(column + way[0]) - city.Shift.X, gy = w.Y(row + way[1]) - city.Shift.Y;
                    if (gx < parcel.X0 || gx > parcel.X1 || gy < parcel.Y0 || gy > parcel.Y1)
                        continue;
                    below = -200.0;
                }
                const double drop = w.Floor[1][i] - below;
                if (drop <= 100.0)
                    continue;
                // A slit between two bridges that is narrower than the walker does not let him through.
                const bool slit = !Falls(w, column, row, way);
                if (slit)
                    continue;
                // Beside a tile that is not laid out here the bridge goes on unseen.
                bool unknown = false;
                for (const double dx : {-1500.0, 1500.0})
                    for (const double dy : {-1500.0, 1500.0})
                        if (const auto at = CityPackTileAt(w.X(column) + dx, w.Y(row) + dy))
                            unknown = unknown || !tiles.contains({at->X, at->Y});
                if (unknown)
                    continue;
                Spot& spot = places[{column / 40, row / 40}];
                ++spot.Cells;
                spot.X += w.X(column);
                spot.Y += w.Y(row);
                spot.Drop = std::max(spot.Drop, drop);
            }
        }
    }
    for (const auto& [key, spot] : places)
        Check(false, "nobody can step off a bridge", std::to_string(static_cast<int>(spot.X / spot.Cells)) + "," + std::to_string(static_cast<int>(spot.Y / spot.Cells)) + ": " + std::to_string(spot.Cells) +
                                                         " cells, drop " + std::to_string(static_cast<int>(spot.Drop)) + " cm");
    std::cout << "bridge edges: " << decks << " free bridge cells, open in " << places.size() << " places\n";
}

/** Made by hand: a flyover that forks, another bridge high above it, a railway bridge, and a small and a large house in the way. */
void TestFlyovers()
{
    City city;
    CityPackTile tile = EmptyTile({5, 5});
    const auto bridge = [&](CityPackPoint a, CityPackPoint b, std::int32_t width, std::int32_t layer) {
        CityPackRoad& road = AddRoad(tile, a, b, CityPackRoadClass::Primary, width);
        road.Bridge = true;
        road.Layer = static_cast<decltype(road.Layer)>(layer);
    };
    AddRoad(tile, {1000, 25600}, {5000, 25600}, CityPackRoadClass::Primary, 800);
    bridge({5000, 25600}, {25000, 25600}, 800, 1);
    bridge({25000, 25600}, {46000, 18000}, 600, 1);
    bridge({25000, 25600}, {46000, 33000}, 600, 1);
    bridge({15000, 1500}, {15000, 49500}, 700, 2);
    // A low bridge that meets a higher one, and a third branch. Both bend to the north there, which leaves a gap on the south side of the fork.
    bridge({1000, 45000}, {22000, 45000}, 600, 1);
    bridge({22000, 45000}, {50000, 38000}, 600, 2);
    bridge({22000, 45000}, {36000, 36500}, 600, 1);
    AddHouse(tile, {{{35000, 21500}, {35800, 21500}, {35800, 22300}, {35000, 22300}}}, 1240);
    AddHouse(tile, {{{34000, 27000}, {37000, 27000}, {37000, 31000}, {34000, 31000}}}, 1550);
    CityPackArea<CityPackWaterKind> canal;
    canal.Kind = CityPackWaterKind::Canal;
    canal.Rings = {{{0, 5000}, {Size, 5000}, {Size, 7000}, {0, 7000}}};
    tile.Water.push_back(canal);
    for (const std::int32_t x : {30000, 30450})
    {
        CityPackLine<CityPackRailClass> rail;
        rail.Class = CityPackRailClass::Rail;
        rail.Bridge = true;
        rail.Points = {{x, 4000}, {x, 8000}};
        tile.Rails.push_back(rail);
    }
    city.Packs.emplace(Place{5, 5}, tile);
    const std::map<Place, CityTile> tiles = BuildOnTwoThreads(city);
    if (tiles.empty())
        return;
    const CityTile& built = tiles.begin()->second;
    Walk w = Make(tiles, false);
    std::cout << "flyovers by hand: ";
    TestBridgeEdges(w, tiles, city, false);
    Check(built.Report.BridgeHousesRemoved == 1 && built.Report.BridgeHousesCut == 1, "the small house gives way, the large one is cut open");
    Check(built.Report.StreetMetresShut == 0 && built.Report.DeckNarrowed == 0, "nothing stands on the flyovers",
          std::to_string(built.Report.StreetMetresShut) + " m shut, narrowed " + std::to_string(built.Report.DeckNarrowed));
    const CityPackPoint corner = CityPackTileOrigin(5, 5);
    const auto cell = [&](CityPackPoint p) { return std::pair{(p.X + corner.X - w.X0) / Cell, (p.Y + corner.Y - w.Y0) / Cell}; };
    const auto reach = [&](CityPackPoint from, CityPackPoint to, const char* what) {
        const auto [column, row] = cell(from);
        Flood(w, column, row, 0);
        const auto [c, r] = cell(to);
        Check(w.Came[0][w.At(c, r)] != 0 || w.Came[1][w.At(c, r)] != 0, "a walker crosses the flyovers", what);
        return w.Came[1][w.At(cell({24000, 25600}).first, cell({24000, 25600}).second)] != 0;
    };
    // Only over the flyover: the ground beside it is one plain, so the bridge deck itself has to be reached, on both branches.
    Check(reach({3000, 25600}, {40000, 20171}, "to the north branch"), "the fork is reached from the ramp");
    Check(w.Came[1][w.At(cell({40000, 30886}).first, cell({40000, 30886}).second)] != 0, "a walker crosses the flyovers", "to the south branch, through the large house");
    Check(w.Came[1][w.At(cell({35400, 21836}).first, cell({35400, 21836}).second)] != 0, "a walker crosses the flyovers", "where the small house stood");
    Check(w.Came[1][w.At(cell({15000, 25600}).first, cell({15000, 25600}).second)] != 0, "a walker crosses the flyovers", "over the top bridge");
    Check(w.Came[1][w.At(cell({22000, 45000}).first, cell({22000, 45000}).second)] != 0, "a walker crosses the flyovers", "where two layers meet");
    Check(w.Floor[1][w.At(cell({22030, 45270}).first, cell({22030, 45270}).second)] != None, "the gap on the outer side of a fork is closed");
    bool crossing = false;
    for (const CityTileSolid& solid : built.Collision.Solids)
    {
        if (solid.Kind != CityTileSolidKind::Pier)
            continue;
        const CityTileSolidPoint& p = built.Collision.Points[solid.FirstPoint];
        crossing = crossing || (p.ZTop > 400 && std::abs(p.X - 15000) < 100 && std::abs(p.Y - 25600) < 520);
    }
    Check(!crossing, "no pier of the top bridge stands on the lower one");
}

/** The bridge edges of every tile, a square of four by four tiles at a time. */
void SweepEdges(const City& city)
{
    std::map<Place, CityTile> tiles = BuildOnTwoThreads(city);
    std::set<Place> corners;
    for (const auto& [place, tile] : tiles)
        corners.insert({place.first / 3 * 3, place.second / 3 * 3});
    for (const Place corner : corners)
    {
        std::map<Place, CityTile> window;
        bool bridges = false;
        for (std::int32_t row = 0; row < 4; ++row)
        {
            for (std::int32_t column = 0; column < 4; ++column)
            {
                auto node = tiles.extract({corner.first + column, corner.second + row});
                if (node.empty())
                    continue;
                bridges = bridges || std::any_of(node.mapped().Collision.Solids.begin(), node.mapped().Collision.Solids.end(), [](const CityTileSolid& s) { return s.Kind == CityTileSolidKind::Deck; });
                window.insert(std::move(node));
            }
        }
        if (bridges)
        {
            std::cout << "t" << corner.first << "_" << corner.second << " " << std::flush;
            TestBridgeEdges(Make(window, false), window, city, false);
        }
        tiles.merge(window);
    }
}

/** Start 1 m outside the parcel on Main Road. False when that spot is not free. */
bool Start(Walk& w, const City& city)
{
    const CityTileParcel parcel = NabaparaParcel();
    const double x = parcel.Exit.X + city.Shift.X, y = parcel.Exit.Y + city.Shift.Y + 100.0;
    const std::int32_t column = static_cast<std::int32_t>((x - w.X0) / Cell), row = static_cast<std::int32_t>((y - w.Y0) / Cell);
    const std::size_t i = w.At(column, row);
    Check(w.Floor[0][i] != None && w.Shut[0][i] == 0 && std::abs(w.Floor[0][i] + 200) <= 5, "Main Road's end is open and level with the lane", std::to_string(w.Floor[0][i]));
    if (w.Floor[0][i] == None || w.Shut[0][i] != 0)
        return false;
    Flood(w, column, row, 0);
    return true;
}

/** The landing place at the river, from the map's own markers. */
std::vector<std::pair<std::string, CityPackPoint>> Ghats(const City& city)
{
    std::vector<std::pair<std::string, CityPackPoint>> out;
    for (const auto& [place, pack] : city.Packs)
    {
        const CityPackPoint corner = CityPackTileOrigin(pack.Column, pack.Row);
        for (const CityPackMarker& marker : pack.Markers)
            if (marker.Kind == CityPackPointKind::Ghat || marker.Kind == CityPackPointKind::Ferry)
                out.push_back({pack.Names[marker.Name].English, {marker.At.X + corner.X, marker.At.Y + corner.Y}});
    }
    return out;
}

void Run(City city, bool strict)
{
    std::cout << "--- parcel moved by " << city.Shift.X << ", " << city.Shift.Y << "\n";
    const auto start = std::chrono::steady_clock::now();
    const std::map<Place, CityTile> tiles = Build(city);
    Walk w = Make(tiles);
    if (!Start(w, city))
        return;
    std::cout << "reached " << static_cast<int>(static_cast<double>(w.Reached) * Cell * Cell / 1e4) << " m2 of ground and bridges\n";
    const auto ghats = Ghats(city);
    Check(!ghats.empty(), "the map has a landing place in these tiles");
    bool river = false;
    for (const auto& [name, at] : ghats)
    {
        const std::optional<Goal> goal = Nearest(w, at.X, at.Y, 2500.0);
        // Batala Ghat's marker is at the water's edge. The launch ghat's marker lies in the river, on a jetty that the map does not have.
        river = river || (name == "Batala Ghat" && goal && goal->Metres < 2.0 && goal->DeckMetres > 20.0);
        std::cout << "  " << (name.empty() ? "ghat" : name) << ": " << (goal ? "reached to " + std::to_string(goal->Metres) + " m, way " + std::to_string(goal->PathMetres) + " m, on bridges " +
                                                                                   std::to_string(goal->DeckMetres) + " m" : std::string("not reached")) << "\n";
    }
    Check(river, "a walker comes from Main Road over the canal bridge to Batala Ghat at the river");

    // How much of the street net can be walked, sampled every metre; a spot counts when a reached cell lies within its half width.
    std::map<std::uint64_t, std::pair<int, int>> ways;
    int all = 0, good = 0;
    for (const auto& [place, tile] : tiles)
    {
        const CityPackPoint corner = CityPackTileOrigin(tile.Column, tile.Row);
        for (const CityTileStreet& street : tile.Streets)
        {
            for (std::size_t i = 1; i < street.Points.size(); ++i)
            {
                const CityTileVertex a = street.Points[i - 1], b = street.Points[i];
                const int parts = std::max(1, static_cast<int>(std::hypot(b.X - a.X, b.Y - a.Y) / 100.0));
                for (int k = 0; k < parts; ++k)
                {
                    const double t = (k + 0.5) / parts, x = a.X + (b.X - a.X) * t + corner.X, y = a.Y + (b.Y - a.Y) * t + corner.Y, z = a.Z + (b.Z - a.Z) * t;
                    const double reach = std::max(60.0, street.WidthCm / 2.0);
                    bool found = false;
                    w.Each(x - reach, y - reach, x + reach, y + reach, [&](std::int32_t column, std::int32_t row) {
                        for (std::size_t f = 0; f < 2 && !found; ++f)
                            found = w.Came[f][w.At(column, row)] != 0 && std::abs(w.Floor[f][w.At(column, row)] - z) < 60.0;
                    });
                    ++all;
                    good += found ? 1 : 0;
                    auto& way = ways[street.Way];
                    ++way.second;
                    way.first += found ? 1 : 0;
                }
            }
        }
    }
    std::cout << "streets walked: " << good << " of " << all << " m\n";
    for (const auto& [way, sums] : ways)
    {
        if (sums.first + 3 >= sums.second)
            continue;
        std::cout << "  way " << way << ": " << sums.second - sums.first << " of " << sums.second << " m not reached\n";
        // At the provisional origin the parcel cuts Lock Gate Road Flyover (ways 116504876 and 219243648); what lies beyond the cut has no
        // other way up. That is a cost of this origin, not of the map: at the other origin every way must be reached.
        const bool cutOff = city.Shift == CityPackPoint{} && way == 219243648;
        Check(!strict || cutOff, "every street can be walked", std::to_string(way));
    }
    TestBridgeEdges(w, tiles, city, true);
    std::cout << "took " << std::chrono::duration<double>(std::chrono::steady_clock::now() - start).count() << " s\n";

    // Proof that the way really leads over the bridges: without them the river cannot be reached.
    for (auto& [place, pack] : city.Packs)
    {
        std::erase_if(pack.Roads, [](const CityPackRoad& road) { return road.Bridge; });
        std::erase_if(pack.Rails, [](const auto& rail) { return rail.Bridge; });
    }
    Walk without = Make(Build(city));
    if (Start(without, city))
        for (const auto& [name, at] : ghats)
            Check(!Nearest(without, at.X, at.Y, 2500.0), "without bridges the canal cannot be crossed", name);
}
} // namespace

int main(int argc, char** argv)
{
    TestFlyovers();
    if (argc < 3)
    {
        Check(false, "give the map tile folder and the Gate site file");
        return Finish("City tile walk tests");
    }
    City city = Load(argv[1], argv[2]);
    const std::string_view mode = argc > 3 ? argv[3] : "";
    if (mode == "sweep")
    {
        SweepEdges(city);
        return Finish("City tile edge sweep");
    }
    // With "report" as third argument, for other tiles than the four of the repository: streets that are not reached are only printed.
    Run(city, mode != "report");
    city.Shift = {-2000, -5000};
    Run(city, mode != "report");
    return Finish("City tile walk tests");
}
