#include "CityTileWork.h"

#include <algorithm>
#include <array>
#include <cmath>
#include <cstddef>
#include <limits>
#include <utility>

namespace PerfectWorld::CityTileWork
{
namespace
{
constexpr std::int32_t CtlCell = 1600;
constexpr std::int32_t CtlCells = TileCm / CtlCell + 2; // one row of cells outside on each side
constexpr std::int32_t CtlWalkerCm = 70;
constexpr std::int32_t CtlCarCm = 250;

struct CtlFlat
{
    double X = 0.0, Y = 0.0;
};

/** Height over the plan, from three corners that span the most area. */
struct CtlPlane
{
    double X = 0.0, Y = 0.0, Z = 0.0, Dx = 0.0, Dy = 0.0;
    [[nodiscard]] double At(double x, double y) const { return Z + (x - X) * Dx + (y - Y) * Dy; }
};

struct CtlBlock
{
    std::vector<CtlFlat> Points;
    CtlPlane Top, Bottom;
};

CtlBlock CtlMake(const CityTileSolidPoint* p, std::size_t count)
{
    CtlBlock out;
    std::array<std::size_t, 3> best{0, 1, 2};
    double most = 0.0;
    for (std::size_t i = 0; i < count; ++i)
    {
        out.Points.push_back({static_cast<double>(p[i].X), static_cast<double>(p[i].Y)});
        if (i < 2)
            continue;
        const double area = std::abs((static_cast<double>(p[i - 1].X) - p[0].X) * (static_cast<double>(p[i].Y) - p[0].Y) -
                                     (static_cast<double>(p[i - 1].Y) - p[0].Y) * (static_cast<double>(p[i].X) - p[0].X));
        if (area > most)
        {
            most = area;
            best = {0, i - 1, i};
        }
    }
    const CityTileSolidPoint &a = p[best[0]], &b = p[best[1]], &c = p[best[2]];
    const double ax = static_cast<double>(b.X) - a.X, ay = static_cast<double>(b.Y) - a.Y, bx = static_cast<double>(c.X) - a.X, by = static_cast<double>(c.Y) - a.Y;
    const double det = ax * by - ay * bx;
    const auto plane = [&](double za, double zb, double zc) {
        CtlPlane flat{static_cast<double>(a.X), static_cast<double>(a.Y), za, 0.0, 0.0};
        if (std::abs(det) > 1.0)
        {
            flat.Dx = ((zb - za) * by - ay * (zc - za)) / det;
            flat.Dy = (ax * (zc - za) - (zb - za) * bx) / det;
        }
        return flat;
    };
    out.Top = plane(a.ZTop, b.ZTop, c.ZTop);
    out.Bottom = plane(a.ZBottom, b.ZBottom, c.ZBottom);
    return out;
}

/** What stays of a convex shape where x * nx + y * ny <= limit. */
void CtlClip(std::vector<CtlFlat>& shape, double nx, double ny, double limit)
{
    std::vector<CtlFlat> out;
    for (std::size_t i = 0; i < shape.size(); ++i)
    {
        const CtlFlat a = shape[i], b = shape[(i + 1) % shape.size()];
        const double da = a.X * nx + a.Y * ny - limit, db = b.X * nx + b.Y * ny - limit;
        if (da <= 0.0)
            out.push_back(a);
        if ((da < 0.0 && db > 0.0) || (da > 0.0 && db < 0.0))
            out.push_back({a.X + (b.X - a.X) * da / (da - db), a.Y + (b.Y - a.Y) * da / (da - db)});
    }
    shape = std::move(out);
}

struct CtlBlocks
{
    std::vector<CtlBlock> All;
    std::vector<std::vector<std::size_t>> Cells = std::vector<std::vector<std::size_t>>(static_cast<std::size_t>(CtlCells) * static_cast<std::size_t>(CtlCells));

    [[nodiscard]] static std::int32_t Cell(double v) { return std::clamp(static_cast<std::int32_t>(std::floor(v / CtlCell)) + 1, 0, CtlCells - 1); }

    void Add(const CityTileSolidPoint* points, std::size_t count)
    {
        std::int32_t x0 = points[0].X, x1 = x0, y0 = points[0].Y, y1 = y0;
        for (std::size_t i = 1; i < count; ++i)
        {
            x0 = std::min(x0, points[i].X);
            x1 = std::max(x1, points[i].X);
            y0 = std::min(y0, points[i].Y);
            y1 = std::max(y1, points[i].Y);
        }
        for (std::int32_t row = Cell(y0); row <= Cell(y1); ++row)
            for (std::int32_t column = Cell(x0); column <= Cell(x1); ++column)
                Cells[static_cast<std::size_t>(row * CtlCells + column)].push_back(All.size());
        All.push_back(CtlMake(points, count));
    }
};
} // namespace

void MeasureStreets(Context& c, CityTile& tile, const SolidMaker& solids)
{
    CtlBlocks blocks;
    for (const CityTileSolid& solid : solids.Solids)
        blocks.Add(&solids.Points[solid.FirstPoint], solid.PointCount);
    // Houses and bridges of the neighbour tiles, near the edge. A neighbour's house over a passage or a bridge is taken as open.
    constexpr std::int32_t beside = 2000;
    const auto reaches = [](Point low, Point high) { return low.X <= TileCm + beside && high.X >= -beside && low.Y <= TileCm + beside && high.Y >= -beside; };
    const auto put = [&](const Ring& ring, std::int32_t bottom, std::int32_t top) {
        std::vector<CityTileSolidPoint> column;
        for (const Point p : ring)
            column.push_back({p.X, p.Y, bottom, top});
        blocks.Add(column.data(), column.size());
    };
    for (const House& house : c.Houses)
    {
        if (house.Own || house.Removed || !house.BridgeWays.empty() || house.Pack->MinHeightCm > 0 || !reaches(house.Low, house.High))
            continue;
        const bool passage = std::any_of(c.Roads.begin(), c.Roads.end(), [&](const Road& road) {
            if (!road.Pack->Passage || road.Pack->Bridge)
                return false;
            for (std::size_t i = 1; i < road.Points.size(); ++i)
            {
                const Point a = road.Points[i - 1], b = road.Points[i];
                if (std::max(a.X, b.X) >= house.Low.X && std::min(a.X, b.X) <= house.High.X && std::max(a.Y, b.Y) >= house.Low.Y && std::min(a.Y, b.Y) <= house.High.Y)
                    return true;
            }
            return false;
        });
        if (!passage)
            for (const Ring& piece : CityTilePlane::ConvexPieces(CityTilePlane::FillShape(house.Rings)))
                put(piece, house.LowestGround - 50, house.RoofZ);
    }
    for (const DeckPiece& piece : c.Decks)
    {
        const Ring ring = DeckOutline(piece);
        const Shape box = MakeShape({ring}, {});
        if (piece.Own || !reaches(box.Low, box.High) || !CityTilePlane::IsConvex(ring))
            continue;
        std::vector<CityTileSolidPoint> column;
        for (std::size_t i = 0; i < ring.size(); ++i)
        {
            const std::int32_t z = piece.Corner || i == 0 || i == 3 ? piece.Z[0] : piece.Z[1];
            column.push_back({ring[i].X, ring[i].Y, piece.Solid ? c.GroundZ(ring[i]) - 60 : z - SlabCm, z});
        }
        blocks.Add(column.data(), column.size());
    }

    // A bridge may be narrower than its street, to keep off a house.
    const auto deckHalf = [&](std::uint64_t way, double x, double y, double z) {
        double half = 1e9;
        for (const DeckPiece& piece : c.Decks)
            if (piece.Own && piece.RoadIndex >= 0 && piece.Pack->Way == way && CityTilePlane::DistanceToSegment(x, y, piece.Middle[0], piece.Middle[1]) < 2.0 && std::abs(DeckTop(piece, x, y) - z) < 5.0)
                half = std::min({half, CityTilePlane::DistanceToSegment(piece.Middle[0].X, piece.Middle[0].Y, piece.Left[0], piece.Left[1]),
                                 CityTilePlane::DistanceToSegment(piece.Middle[1].X, piece.Middle[1].Y, piece.Left[0], piece.Left[1])});
        return half;
    };

    std::vector<std::size_t> near;
    std::vector<std::pair<double, double>> taken;
    for (CityTileStreet& street : tile.Streets)
    {
        double narrowest = street.WidthCm;
        for (std::size_t i = 1; i < street.Points.size(); ++i)
        {
            const CityTileVertex a = street.Points[i - 1], b = street.Points[i];
            const double dx = static_cast<double>(b.X) - a.X, dy = static_cast<double>(b.Y) - a.Y, length = std::hypot(dx, dy);
            if (length < 1.0)
                continue;
            double half = street.WidthCm / 2.0;
            if (street.OnDeck)
                half = std::min(half, deckHalf(street.Way, a.X + dx / 2.0, a.Y + dy / 2.0, (static_cast<double>(a.Z) + b.Z) / 2.0));
            const double ux = dx / length, uy = dy / length;
            const int parts = std::max(1, static_cast<int>(length / 100.0));
            for (int k = 0; k < parts; ++k)
            {
                // One metre of the street as a strip across it.
                const double t = (k + 0.5) / parts, reach = length / parts / 2.0;
                const double x = a.X + dx * t, y = a.Y + dy * t, z = a.Z + (static_cast<double>(b.Z) - a.Z) * t;
                const double wide = std::max(half, reach);
                near.clear();
                for (std::int32_t row = CtlBlocks::Cell(y - wide); row <= CtlBlocks::Cell(y + wide); ++row)
                    for (std::int32_t column = CtlBlocks::Cell(x - wide); column <= CtlBlocks::Cell(x + wide); ++column)
                    {
                        const std::vector<std::size_t>& cell = blocks.Cells[static_cast<std::size_t>(row * CtlCells + column)];
                        near.insert(near.end(), cell.begin(), cell.end());
                    }
                std::sort(near.begin(), near.end());
                near.erase(std::unique(near.begin(), near.end()), near.end());
                taken.clear();
                for (const std::size_t index : near)
                {
                    const CtlBlock& block = blocks.All[index];
                    double low = std::numeric_limits<double>::max(), high = -low;
                    for (const CtlFlat p : block.Points)
                    {
                        const double across = (p.X - x) * -uy + (p.Y - y) * ux;
                        low = std::min(low, across);
                        high = std::max(high, across);
                    }
                    if (low >= half || high <= -half)
                        continue;
                    std::vector<CtlFlat> shape = block.Points;
                    const double here = x * ux + y * uy;
                    CtlClip(shape, ux, uy, here + reach);
                    CtlClip(shape, -ux, -uy, -here + reach);
                    if (shape.size() < 3)
                        continue;
                    low = std::numeric_limits<double>::max();
                    high = -low;
                    double top = -low, bottom = low;
                    for (const CtlFlat p : shape)
                    {
                        const double across = (p.X - x) * -uy + (p.Y - y) * ux, along = (p.X - x) * ux + (p.Y - y) * uy;
                        const double road = z + (static_cast<double>(b.Z) - a.Z) * along / length;
                        low = std::min(low, across);
                        high = std::max(high, across);
                        top = std::max(top, block.Top.At(p.X, p.Y) - road);
                        bottom = std::min(bottom, block.Bottom.At(p.X, p.Y) - road);
                    }
                    if (top > StepCm && bottom < HeadCm && high - low > 1.0)
                        taken.push_back({low, high});
                }
                std::sort(taken.begin(), taken.end());
                double free = 0.0, from = -half;
                for (const auto& [low, high] : taken)
                {
                    free = std::max(free, std::min(low, half) - from);
                    from = std::max(from, high);
                }
                free = std::max(free, half - from);
                narrowest = std::min(narrowest, free);
                c.Report.StreetMetresShut += free < std::min(CtlWalkerCm, street.WidthCm) ? 1u : 0u;
            }
        }
        street.ClearCm = static_cast<std::int32_t>(std::floor(narrowest));
        c.Report.StreetsTooTightForCars += !street.FootOnly && street.WidthCm >= CtlCarCm && street.ClearCm < CtlCarCm ? 1u : 0u;
    }
}
} // namespace PerfectWorld::CityTileWork
