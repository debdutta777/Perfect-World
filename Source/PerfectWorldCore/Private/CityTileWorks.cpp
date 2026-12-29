#include "CityTileWork.h"

#include <algorithm>
#include <cmath>
#include <cstddef>
#include <utility>

namespace PerfectWorld::CityTileWork
{
namespace
{
/** Least height of a pier; a lower bridge needs none. */
constexpr std::int32_t CtwPierCm = 100;
constexpr std::int32_t CtwBarrierCm = 100;
constexpr std::int32_t CtwBarrierThickCm = 20;
constexpr std::int32_t CtwEndWallThickCm = 30;
constexpr std::int32_t CtwRailWidthCm = 7;

using CtwColumn = std::vector<CityTileSolidPoint>;

Point CtwTowards(Point from, Point to, double by)
{
    const double dx = static_cast<double>(to.X) - from.X, dy = static_cast<double>(to.Y) - from.Y;
    const double length = std::max(std::hypot(dx, dy), 1e-9);
    return {from.X + static_cast<std::int32_t>(std::lround(dx / length * by)), from.Y + static_cast<std::int32_t>(std::lround(dy / length * by))};
}

/** Upright faces and top of a column; the bottom only when it can be seen. */
void CtwDraw(MeshMaker& mesh, const CtwColumn& c, CityTileSurface top, CityTileSurface side, bool bottom, const std::vector<bool>& skip = {})
{
    const std::size_t n = c.size();
    const auto high = [&](std::size_t i) { return CityTileVertex{c[i % n].X, c[i % n].Y, c[i % n].ZTop}; };
    const auto low = [&](std::size_t i) { return CityTileVertex{c[i % n].X, c[i % n].Y, c[i % n].ZBottom}; };
    for (std::size_t i = 2; i < n; ++i)
    {
        mesh.Triangle(high(0), high(i - 1), high(i), top);
        if (bottom)
            mesh.Triangle(low(0), low(i), low(i - 1), CityTileSurface::Underside);
    }
    for (std::size_t i = 0; i < n; ++i)
        if (skip.empty() || !skip[i])
            mesh.Quad(low(i), low(i + 1), high(i + 1), high(i), side);
}

struct CtwMaker
{
    Context& C;
    CityTile& Tile;
    SolidMaker& Solids;
    std::array<MeshMaker, 3> Works;
    std::array<MeshMaker, 3> Rails;
    struct DeckShape
    {
        std::vector<Ring> Outline; // one ring
        Point Low, High;
        std::int32_t Lowest = 0;   // of its road surface
    };
    std::vector<DeckShape> DeckShapes{}; // as Context::Decks
    /** Start and end of each piece: closed by a wall across its middle. */
    std::vector<std::array<bool, 2>> Closed{};

    void ReadDecks()
    {
        for (const DeckPiece& piece : C.Decks)
        {
            const Shape shape = MakeShape({DeckOutline(piece)}, {});
            DeckShapes.push_back({shape.Rings, shape.Low, shape.High, std::min(piece.Z[0], piece.Z[1])});
        }
        Closed.assign(DeckShapes.size(), {false, false});
    }

    /** A bridge other than this one stands at the point with its road surface below the given height or, if solid, at any height. */
    [[nodiscard]] bool DeckAt(Point p, std::int32_t below, std::size_t except) const
    {
        for (std::size_t i = 0; i < DeckShapes.size(); ++i)
        {
            const DeckShape& deck = DeckShapes[i];
            if (i != except && p.X >= deck.Low.X && p.X <= deck.High.X && p.Y >= deck.Low.Y && p.Y <= deck.High.Y && (C.Decks[i].Solid || deck.Lowest < below) &&
                CityTilePlane::Contains(deck.Outline, p.X, p.Y, 1))
                return true;
        }
        return false;
    }

    void Block(const CtwColumn& column, CityTileSurface surface, CityTileSolidKind kind, bool far)
    {
        for (std::size_t level = 0; level < (far ? 3u : 2u); ++level)
            CtwDraw(Works[level], column, surface, surface, false);
        Solids.Add(kind, column);
    }

    void Deck(std::size_t index)
    {
        const DeckPiece& piece = C.Decks[index];
        const Ring& at = DeckShapes[index].Outline[0];
        const std::size_t sides = at.size();
        const auto top = [&](Point p) { return static_cast<std::int32_t>(std::lround(DeckTop(piece, p.X, p.Y))); };
        const std::array<std::int32_t, 4> z{piece.Z[0], piece.Z[1], piece.Corner ? piece.Z[0] : piece.Z[1], piece.Z[0]};
        // Left, end, right, start. A corner is only open on its outer side; a railway goes on over the bank as a track.
        std::array<std::vector<std::pair<double, double>>, 4> open;
        open[0] = OpenStretches(C, index, 0);
        if (!piece.Corner)
            open[2] = OpenStretches(C, index, 2);
        if (!piece.Corner && !piece.Rail && !piece.EndUnseen)
            open[1] = OpenStretches(C, index, 1);
        if (!piece.Corner && !piece.Rail && !piece.StartUnseen)
            open[3] = OpenStretches(C, index, 3);
        const auto across = [](const std::vector<std::pair<double, double>>& runs) {
            return std::any_of(runs.begin(), runs.end(), [](const auto& run) { return run.first < 0.5 && run.second > 0.5; });
        };
        if (!piece.Corner)
            Closed[index] = {across(open[3]), across(open[1])};
        C.Report.BridgeEndsClosed += (Closed[index][0] ? 1u : 0u) + (Closed[index][1] ? 1u : 0u);

        CtwColumn column;
        for (std::size_t i = 0; i < sides; ++i)
            column.push_back({at[i].X, at[i].Y, piece.Solid ? C.GroundZ(at[i]) - 60 : z[i] - SlabCm, z[i]});
        const std::vector<bool> hidden = piece.Corner ? std::vector<bool>{false, true, true}
                                                      : std::vector<bool>{false, !piece.Solid && open[1].empty(), false, !piece.Solid && open[3].empty()};
        for (std::size_t level = 0; level < 3; ++level)
            CtwDraw(Works[level], column, CityTileSurface::DeckTop, CityTileSurface::DeckSide, !piece.Solid && level < 2, hidden);
        if (CityTilePlane::IsConvex(at))
            Solids.Add(CityTileSolidKind::Deck, column);
        else
        {
            Solids.Add(CityTileSolidKind::Deck, {column[0], column[1], column[2]});
            Solids.Add(CityTileSolidKind::Deck, {column[0], column[2], column[3]});
        }
        for (std::size_t edge = 0; edge < sides; ++edge)
        {
            const double thick = edge % 2 == 0 ? CtwBarrierThickCm : CtwEndWallThickCm;
            const Point a = at[edge], b = at[(edge + 1) % sides];
            const Point d = CtwTowards(a, at[(edge + sides - 1) % sides], thick), e = CtwTowards(b, at[(edge + 2) % sides], thick);
            for (const auto& [from, to] : open[edge])
            {
                const auto along = [](Point p, Point q, double t) {
                    return Point{p.X + static_cast<std::int32_t>(std::lround((static_cast<double>(q.X) - p.X) * t)),
                                 p.Y + static_cast<std::int32_t>(std::lround((static_cast<double>(q.Y) - p.Y) * t))};
                };
                const Ring foot{along(a, b, from), along(a, b, to), along(d, e, to), along(d, e, from)};
                if (!CityTilePlane::IsConvex(foot) || CityTilePlane::TwiceArea(foot) < 100)
                    continue; // the inner side of a very sharp bend: the next piece closes it
                CtwColumn barrier;
                for (const Point p : foot)
                    barrier.push_back({p.X, p.Y, top(p), top(p) + CtwBarrierCm});
                // Level across, so that top and bottom are flat faces.
                barrier[3].ZBottom = barrier[0].ZBottom;
                barrier[2].ZBottom = barrier[1].ZBottom;
                barrier[3].ZTop = barrier[0].ZTop;
                barrier[2].ZTop = barrier[1].ZTop;
                Block(barrier, CityTileSurface::DeckBarrier, CityTileSolidKind::DeckBarrier, false);
            }
        }
    }

    void Pier(std::size_t index)
    {
        const DeckPiece& piece = C.Decks[index];
        const Point centre{(piece.Middle[0].X + piece.Middle[1].X) / 2, (piece.Middle[0].Y + piece.Middle[1].Y) / 2};
        const double dx = static_cast<double>(piece.Middle[1].X) - piece.Middle[0].X, dy = static_cast<double>(piece.Middle[1].Y) - piece.Middle[0].Y;
        const double length = std::max(std::hypot(dx, dy), 1.0);
        const std::int32_t top = std::min(piece.Z[0], piece.Z[1]) - SlabCm + 5;
        const auto place = [&](double u, double v) {
            return Point{centre.X + static_cast<std::int32_t>(std::lround((dx * u - dy * v) / length)), centre.Y + static_cast<std::int32_t>(std::lround((dy * u + dx * v) / length))};
        };
        // Keep a walker's width off every carriageway, lane, track, house, water and lower bridge: test a wider square than the pier.
        for (const double u : {-120.0, 0.0, 120.0})
        {
            for (const double v : {-120.0, 0.0, 120.0})
            {
                const Point wide = place(u, v);
                const CityTileSurface surface = C.LabelAt(wide.X, wide.Y, 1).Surface;
                const bool standing = surface == CityTileSurface::Footpath || (surface <= CityTileSurface::Works && surface != CityTileSurface::Cemetery) || surface == CityTileSurface::RailLand;
                bool free = standing && !C.InParcel(wide.X, wide.Y, 100.0) && !DeckAt(wide, top, index) && C.GroundZ(wide) + CtwPierCm <= top;
                for (const std::int32_t i : C.HousesNear(wide, wide))
                    free = free && (C.Houses[static_cast<std::size_t>(i)].Removed || !CityTilePlane::Contains(C.Houses[static_cast<std::size_t>(i)].Rings, wide.X, wide.Y, 1));
                if (!free)
                {
                    ++C.Report.PiersLeftOut;
                    return;
                }
            }
        }
        CtwColumn column;
        for (const Point p : {place(-60.0, -60.0), place(60.0, -60.0), place(60.0, 60.0), place(-60.0, 60.0)})
            column.push_back({p.X, p.Y, C.GroundZ(p) - 50, top});
        Block(column, CityTileSurface::Pier, CityTileSolidKind::Pier, true);
    }

    /** A wall on the outer side of a line that runs round an area. Only pieces whose middle lies in this tile are made here. */
    template <typename Skip>
    void Wall(Point a, Point b, std::int32_t thick, std::int32_t height, Skip&& skip)
    {
        const double dx = static_cast<double>(b.X) - a.X, dy = static_cast<double>(b.Y) - a.Y;
        const double length = std::hypot(dx, dy);
        if (length < 1.0)
            return;
        const int parts = std::max(1, static_cast<int>(std::ceil(length / 400.0)));
        const Point out{static_cast<std::int32_t>(std::lround(dy / length * thick)), static_cast<std::int32_t>(std::lround(-dx / length * thick))};
        Point last = a;
        for (int i = 1; i <= parts; ++i)
        {
            const Point next = i == parts ? b
                : Point{a.X + static_cast<std::int32_t>(std::lround(dx * i / parts)), a.Y + static_cast<std::int32_t>(std::lround(dy * i / parts))};
            const Point p = std::exchange(last, next);
            const Point middle{(p.X + next.X) / 2, (p.Y + next.Y) / 2};
            if (p == next || middle.X < 0 || middle.X >= TileCm || middle.Y < 0 || middle.Y >= TileCm || skip(p) || skip(middle) || skip(next))
                continue;
            const auto corner = [&](Point q) {
                const std::int32_t z = C.GroundZ(q);
                return CityTileSolidPoint{q.X, q.Y, z - 30, z + height};
            };
            Block({corner({p.X + out.X, p.Y + out.Y}), corner({next.X + out.X, next.Y + out.Y}), corner(next), corner(p)}, CityTileSurface::BoundaryWall,
                  CityTileSolidKind::BoundaryWall, false);
        }
    }

    void Walls()
    {
        const Point a = C.ParcelLow, d{C.ParcelLow.X, C.ParcelHigh.Y}, b{C.ParcelHigh.X, C.ParcelLow.Y}, e = C.ParcelHigh;
        const auto never = [](Point) { return false; };
        Wall(a, b, 20, 240, never);
        Wall(b, e, 20, 240, never);
        Wall(d, a, 20, 240, never);
        if (C.Report.Join.Found)
        {
            const std::int32_t half = C.ExitWidth / 2 + C.ExitFootpath;
            Wall(e, {C.Exit.X + half, C.Exit.Y}, 20, 240, never);
            Wall({C.Exit.X - half, C.Exit.Y}, d, 20, 240, never);
        }
        else
            Wall(e, d, 20, 240, never);

        const auto way = [&](Point p) {
            const CityTileSurface surface = C.LabelAt(p.X, p.Y, 1).Surface;
            return (surface >= CityTileSurface::MainRoad && surface <= CityTileSurface::Track) || surface == CityTileSurface::RailBed ||
                surface == CityTileSurface::WaterBed || surface == CityTileSurface::Nabapara || surface == CityTileSurface::GatePlot ||
                DeckAt(p, C.GroundZ(p) + 250 + SlabCm, DeckShapes.size());
        };
        for (const CityPackArea<CityPackLandKind>& land : C.Tile->Land)
        {
            if (land.Kind != CityPackLandKind::Closed)
                continue;
            for (std::size_t r = 0; r < land.Rings.size(); ++r)
            {
                Ring ring;
                for (const CityPackPoint& p : land.Rings[r])
                    ring.push_back({p.X, p.Y});
                if ((CityTilePlane::TwiceArea(ring) > 0) != (r == 0))
                    std::reverse(ring.begin(), ring.end());
                for (std::size_t i = 0; i < ring.size(); ++i)
                {
                    const Point p = ring[i], q = ring[(i + 1) % ring.size()];
                    if (!((p.X == q.X && (p.X == 0 || p.X == TileCm)) || (p.Y == q.Y && (p.Y == 0 || p.Y == TileCm))))
                        Wall(p, q, 20, 250, way);
                }
            }
        }
    }

    void Tracks()
    {
        for (const CityPackLine<CityPackRailClass>& rail : C.Tile->Rails)
        {
            const bool tram = rail.Class == CityPackRailClass::Tram;
            if (rail.Tunnel || rail.Class == CityPackRailClass::Subway || rail.Class == CityPackRailClass::Construction || rail.Class == CityPackRailClass::Abandoned)
                continue;
            const double gauge = tram ? 71.75 : 83.8; // half of 1,435 mm and of 1,676 mm
            for (std::size_t i = 1; i < rail.Points.size(); ++i)
            {
                const Point a{rail.Points[i - 1].X, rail.Points[i - 1].Y}, b{rail.Points[i].X, rail.Points[i].Y};
                const double dx = static_cast<double>(b.X) - a.X, dy = static_cast<double>(b.Y) - a.Y;
                const double length = std::hypot(dx, dy);
                if (length < 1.0)
                    continue;
                // Long pieces, but short ones where the line meets ground that is kept free, so that it stops at its edge.
                const bool nearFree = Meets(a, b);
                const int parts = std::max(1, static_cast<int>(std::ceil(length / (nearFree ? 100.0 : 1600.0))));
                for (int k = 0; k < parts; ++k)
                {
                    const auto along = [&](int step) {
                        return Point{a.X + static_cast<std::int32_t>(std::lround(dx * step / parts)), a.Y + static_cast<std::int32_t>(std::lround(dy * step / parts))};
                    };
                    const Point p = along(k), q = along(k + 1), middle{(p.X + q.X) / 2, (p.Y + q.Y) / 2};
                    if (nearFree && (Blocked(p, 100.0) || Blocked(q, 100.0)))
                        continue;
                    const CityTileSurface surface = C.LabelAt(middle.X, middle.Y, 1).Surface;
                    const bool flush = tram || (surface >= CityTileSurface::MainRoad && surface <= CityTileSurface::Track);
                    const std::int32_t rise = (flush ? 1 : 12) + (rail.Bridge ? 2 : 0);
                    const std::int32_t zp = C.GroundZ(p) + rise, zq = C.GroundZ(q) + rise;
                    for (const double side : {-gauge - CtwRailWidthCm, gauge})
                    {
                        const auto beside = [&](Point at, double by) {
                            return Point{at.X + static_cast<std::int32_t>(std::lround(-dy / length * by)), at.Y + static_cast<std::int32_t>(std::lround(dx / length * by))};
                        };
                        const Point p0 = beside(p, side), q0 = beside(q, side), q1 = beside(q, side + CtwRailWidthCm), p1 = beside(p, side + CtwRailWidthCm);
                        const CtwColumn column{{p0.X, p0.Y, zp - 12, zp}, {q0.X, q0.Y, zq - 12, zq}, {q1.X, q1.Y, zq - 12, zq}, {p1.X, p1.Y, zp - 12, zp}};
                        const CityTileSurface look = tram ? CityTileSurface::TramRail : CityTileSurface::Rail;
                        for (std::size_t level = 0; level < 2; ++level)
                            CtwDraw(Rails[level], column, look, look, false, {flush || level > 0, true, flush || level > 0, true});
                    }
                }
            }
        }
    }

    /** The line comes near the parcel or a Gate plot. */
    [[nodiscard]] bool Meets(Point a, Point b) const
    {
        const Point low{C.ParcelLow.X - 100, C.ParcelLow.Y - 100}, high{C.ParcelHigh.X + 100, C.ParcelHigh.Y + 100};
        return CityTilePlane::RingsMeet({a, b}, {low, {high.X, low.Y}, high, {low.X, high.Y}}) ||
            std::any_of(C.Pads.begin(), C.Pads.end(), [&](const Pad& pad) { return CityTilePlane::RingsMeet({a, b}, pad.Outline); });
    }

    [[nodiscard]] bool Blocked(Point p, double margin) const
    {
        return C.InParcel(p.X, p.Y, margin) || std::any_of(C.Pads.begin(), C.Pads.end(), [p](const Pad& pad) { return CityTilePlane::Contains({pad.Outline}, p.X, p.Y, 1); });
    }

    /** A street that the map leads through the filled part of a ramp ends there. */
    [[nodiscard]] bool UnderRamp(Point p) const
    {
        return std::any_of(C.Decks.begin(), C.Decks.end(), [&](const DeckPiece& piece) {
            return piece.Solid && std::max(piece.Z[0], piece.Z[1]) > C.GroundZ(p) + 45 &&
                CityTilePlane::Contains({DeckOutline(piece)}, p.X, p.Y, 1);
        });
    }

    void Street(CityTileStreet street, const std::vector<Point>& points, double margin)
    {
        std::vector<CityTileVertex> run;
        double since = 0.0;
        const auto vertex = [&](Point p) { return CityTileVertex{p.X, p.Y, C.GroundZ(p)}; };
        Point last = points[0];
        const auto finish = [&] {
            if (!run.empty() && !(run.back() == vertex(last)))
                run.push_back(vertex(last));
            if (run.size() > 1)
            {
                street.Points = run;
                Tile.Streets.push_back(street);
            }
            run.clear();
        };
        for (std::size_t i = 1; i < points.size(); ++i)
        {
            const Point a = points[i - 1], b = points[i];
            const double dx = static_cast<double>(b.X) - a.X, dy = static_cast<double>(b.Y) - a.Y;
            const int parts = std::max(1, static_cast<int>(std::ceil(std::hypot(dx, dy) / 100.0)));
            for (int k = i == 1 ? 0 : 1; k <= parts; ++k)
            {
                const Point p{a.X + static_cast<std::int32_t>(std::lround(dx * k / parts)), a.Y + static_cast<std::int32_t>(std::lround(dy * k / parts))};
                const bool ramp = C.LabelAt(p.X, p.Y, 1).Surface == CityTileSurface::UnderRamp && UnderRamp(p);
                C.Report.StreetMetresUnderRamps += ramp ? 1u : 0u;
                if (ramp || Blocked(p, margin) || p.X < 0 || p.X > TileCm || p.Y < 0 || p.Y > TileCm)
                {
                    finish();
                    last = p;
                    continue;
                }
                since += 100.0;
                last = p;
                if (run.empty() || k == parts || since >= 800.0)
                {
                    run.push_back(vertex(p));
                    since = 0.0;
                }
            }
        }
        finish();
    }

    void Streets()
    {
        for (std::size_t i = 0; i < C.Roads.size(); ++i)
        {
            const Road& road = C.Roads[i];
            if (!road.Own)
                continue;
            CityTileStreet street;
            street.Way = road.Pack->Way;
            street.Class = road.Pack->Class;
            street.OneWay = road.Pack->OneWay;
            street.FootOnly = road.Pack->FootOnly;
            street.Passage = road.Pack->Passage;
            street.Tight = road.Pack->Tight;
            street.WidthCm = road.Pack->WidthCm;
            street.FootpathCm = FootpathWidth(*road.Pack);
            street.Name = road.Pack->Name;
            if (!road.Pack->Bridge)
            {
                Street(street, road.Points, 100.0); // ends a metre before the parcel's wall
                continue;
            }
            street.OnDeck = true;
            std::int32_t expected = -1;
            const auto finish = [&] {
                if (street.Points.size() > 1)
                    Tile.Streets.push_back(street);
                street.Points.clear();
            };
            for (std::size_t d = 0; d < C.Decks.size(); ++d)
            {
                const DeckPiece& piece = C.Decks[d];
                if (piece.RoadIndex != static_cast<std::int32_t>(i))
                    continue;
                // At a closed end the street stops before the wall.
                const bool shortPiece = std::hypot(static_cast<double>(piece.Middle[1].X) - piece.Middle[0].X, static_cast<double>(piece.Middle[1].Y) - piece.Middle[0].Y) < 200.0;
                const Point from = Closed[d][0] && !shortPiece ? CtwTowards(piece.Middle[0], piece.Middle[1], 60.0) : piece.Middle[0];
                const Point to = Closed[d][1] && !shortPiece ? CtwTowards(piece.Middle[1], piece.Middle[0], 60.0) : piece.Middle[1];
                const auto on = [&](Point p) { return CityTileVertex{p.X, p.Y, static_cast<std::int32_t>(std::lround(DeckTop(piece, p.X, p.Y)))}; };
                if (piece.Number != expected)
                {
                    finish();
                    street.Points.push_back(on(from));
                }
                street.Points.push_back(on(to));
                expected = piece.Number + 1;
            }
            finish();
        }
        if (C.Report.Join.Found)
        {
            CityTileStreet street;
            street.Class = CityPackRoadClass::Primary;
            street.WidthCm = C.ExitWidth;
            street.FootpathCm = C.ExitFootpath;
            Street(street, {C.Exit, {C.Exit.X, C.Report.Join.To.Y - C.Origin.Y}}, 0.0);
        }
    }

    void Trees()
    {
        for (const CityPackTree& tree : C.Tile->Trees)
        {
            const Point at{tree.At.X, tree.At.Y};
            bool free = !C.InParcel(at.X, at.Y, 50.0);
            for (const Point by : {Point{0, 0}, Point{30, 0}, Point{-30, 0}, Point{0, 30}, Point{0, -30}})
            {
                const Point p{at.X + by.X, at.Y + by.Y};
                const CityTileSurface surface = C.LabelAt(p.X, p.Y, 1).Surface;
                free = free && (surface <= CityTileSurface::Closed || surface == CityTileSurface::Footpath) && !C.InWater(p);
                for (const std::int32_t i : C.HousesNear(p, p))
                    free = free && (C.Houses[static_cast<std::size_t>(i)].Removed || !CityTilePlane::Contains(C.Houses[static_cast<std::size_t>(i)].Rings, p.X, p.Y, 1));
                free = free && !DeckAt(p, 1 << 30, DeckShapes.size());
            }
            if (!free)
                continue;
            CityTileTree out;
            out.At = {at.X, at.Y, C.GroundZ(at) + (C.LabelAt(at.X, at.Y, 1).Surface == CityTileSurface::Footpath ? FootpathCm : 0)};
            out.HeightCm = tree.HeightCm;
            out.Seed = MixSeed(static_cast<std::uint64_t>(static_cast<std::uint32_t>(at.X + C.Origin.X)) << 32 | static_cast<std::uint32_t>(at.Y + C.Origin.Y));
            Tile.Trees.push_back(out);
            Solids.Column(CityTileSolidKind::Tree, {{at.X - 15, at.Y - 15}, {at.X + 15, at.Y - 15}, {at.X + 15, at.Y + 15}, {at.X - 15, at.Y + 15}},
                          out.At.Z - 20, out.At.Z + std::clamp(tree.HeightCm / 2, 100, 400));
        }
    }
};
} // namespace

void MakeWorks(Context& context, CityTile& tile, SolidMaker& solids)
{
    CtwMaker make{context, tile, solids,
                  {{{tile.Levels[0].Works}, {tile.Levels[1].Works}, {tile.Levels[2].Works}}},
                  {{{tile.Levels[0].Rails}, {tile.Levels[1].Rails}, {tile.Levels[2].Rails}}},
                  {}};
    make.ReadDecks();
    for (std::size_t i = 0; i < context.Decks.size(); ++i)
    {
        const DeckPiece& piece = context.Decks[i];
        if (!piece.Own)
            continue;
        make.Deck(i);
        if (!piece.Solid && !piece.Rail && !piece.Corner && piece.Number % 3 == 1)
            make.Pier(i);
    }
    make.Walls();
    make.Tracks();
    make.Streets();
    make.Trees();
    for (std::size_t level = 0; level < 3; ++level)
    {
        make.Works[level].Finish();
        make.Rails[level].Finish();
    }
}
} // namespace PerfectWorld::CityTileWork
