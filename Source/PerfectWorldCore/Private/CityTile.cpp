#include "CityTile.h"

#include "CityFrame.h"
#include "CityTileWork.h"
#include "Json.h"
#include "NeighbourhoodPlan.h"

#include <algorithm>
#include <cstddef>
#include <map>
#include <utility>

namespace PerfectWorld
{
namespace CityTileWork
{
void MeshMaker::Triangle(CityTileVertex a, CityTileVertex b, CityTileVertex c, CityTileSurface surface)
{
    if (a == b || b == c || c == a)
        return;
    const std::uint32_t first = static_cast<std::uint32_t>(Mesh.Vertices.size());
    Mesh.Vertices.insert(Mesh.Vertices.end(), {a, b, c});
    Mesh.Triangles.insert(Mesh.Triangles.end(), {first, first + 1, first + 2});
    Mesh.Surfaces.push_back(surface);
}

void MeshMaker::Quad(CityTileVertex a, CityTileVertex b, CityTileVertex c, CityTileVertex d, CityTileSurface surface)
{
    Triangle(a, b, c, surface);
    Triangle(a, c, d, surface);
}

void MeshMaker::Finish()
{
    std::map<CityTileVertex, std::uint32_t> known;
    std::vector<CityTileVertex> vertices;
    for (std::uint32_t& index : Mesh.Triangles)
    {
        const CityTileVertex vertex = Mesh.Vertices[index];
        const auto [place, added] = known.try_emplace(vertex, static_cast<std::uint32_t>(vertices.size()));
        if (added)
            vertices.push_back(vertex);
        index = place->second;
    }
    vertices.shrink_to_fit();
    Mesh.Vertices = std::move(vertices);
    Mesh.Triangles.shrink_to_fit();
    Mesh.Surfaces.shrink_to_fit();
}

std::int32_t CellOf(double x, double y)
{
    constexpr double part = TileCm / static_cast<double>(CityTileCollision::CellSide);
    const auto cell = [part](double v) { return std::clamp(static_cast<std::int32_t>(v / part), 0, CityTileCollision::CellSide - 1); };
    return cell(y) * CityTileCollision::CellSide + cell(x);
}

void SolidMaker::Add(CityTileSolidKind kind, const std::vector<CityTileSolidPoint>& column)
{
    double x = 0.0, y = 0.0;
    for (const CityTileSolidPoint& p : column)
    {
        x += p.X / static_cast<double>(column.size());
        y += p.Y / static_cast<double>(column.size());
    }
    CityTileSolid solid;
    solid.Kind = kind;
    solid.Cell = static_cast<std::uint8_t>(CellOf(x, y));
    solid.PointCount = static_cast<std::uint16_t>(column.size());
    solid.FirstPoint = static_cast<std::uint32_t>(Points.size());
    Solids.push_back(solid);
    Points.insert(Points.end(), column.begin(), column.end());
}

void SolidMaker::Column(CityTileSolidKind kind, const Ring& ring, std::int32_t bottom, std::int32_t top)
{
    std::vector<CityTileSolidPoint> column;
    for (const Point p : ring)
        column.push_back({p.X, p.Y, bottom, top});
    Add(kind, column);
}

void SolidMaker::Finish(CityTileCollision& out)
{
    std::stable_sort(Solids.begin(), Solids.end(), [](const CityTileSolid& a, const CityTileSolid& b) { return a.Cell < b.Cell; });
    out.Points.reserve(Points.size());
    out.Solids.reserve(Solids.size());
    for (CityTileSolid solid : Solids)
    {
        const std::uint32_t from = std::exchange(solid.FirstPoint, static_cast<std::uint32_t>(out.Points.size()));
        out.Points.insert(out.Points.end(), Points.begin() + from, Points.begin() + from + solid.PointCount);
        out.Solids.push_back(solid);
    }
}
} // namespace CityTileWork

namespace
{
template <typename Type>
std::size_t CtSize(const std::vector<Type>& items)
{
    return items.size() * sizeof(Type);
}

std::size_t CtMeshBytes(const CityTileMesh& mesh)
{
    return CtSize(mesh.Vertices) + CtSize(mesh.Triangles) + CtSize(mesh.Surfaces);
}

struct CtWriter
{
    std::vector<std::uint8_t> Out;

    void Put(std::uint64_t value, int count)
    {
        for (int i = 0; i < count; ++i)
            Out.push_back(static_cast<std::uint8_t>(value >> (8 * i)));
    }
    void Int(std::int32_t value) { Put(static_cast<std::uint32_t>(value), 4); }
    void Count(std::size_t value) { Put(value, 4); }
    void Vertex(const CityTileVertex& v)
    {
        Int(v.X);
        Int(v.Y);
        Int(v.Z);
    }
    void Mesh(const CityTileMesh& mesh)
    {
        Count(mesh.Vertices.size());
        for (const CityTileVertex& v : mesh.Vertices)
            Vertex(v);
        Count(mesh.Surfaces.size());
        for (const std::uint32_t i : mesh.Triangles)
            Put(i, 4);
        for (const CityTileSurface surface : mesh.Surfaces)
            Put(static_cast<std::uint8_t>(surface), 1);
    }
};
} // namespace

CityTileParcel NabaparaParcel()
{
    static const CityTileParcel parcel = [] {
        const NeighbourhoodPlan plan = BuildNeighbourhoodPlan(0);
        CityTileParcel out;
        const NeighbourhoodFeature* main = FindNeighbourhoodFeature(plan, "street.nabapara.main");
        const NeighbourhoodFeature* path = FindNeighbourhoodFeature(plan, "street.nabapara.main.footpath_right");
        const NeighbourhoodFeature* para = FindNeighbourhoodFeature(plan, "street.nabapara.para");
        if (main == nullptr || path == nullptr || para == nullptr)
            return out;
        // The frontages behind Main Road's east footpath are made in Unreal (PerfectWorldNeighbourhoodFrontages.cpp): a 1 m apron, a row
        // 10 m deep, a 1 m gap and a second row 8 m deep. Everywhere else the plan's own streets are the outer edge.
        constexpr std::int32_t rowsBehind = 100 + 1000 + 100 + 800;
        out.X0 = para->Bounds.X0;
        out.Y0 = main->Bounds.Y0;
        out.X1 = path->Bounds.X1 + rowsBehind;
        out.Y1 = main->Bounds.Y1;
        out.Exit = {main->Bounds.X0, main->Bounds.Y1};
        out.ExitWidthCm = main->WidthCm;
        out.ExitFootpathCm = path->WidthCm;
        return out;
    }();
    return parcel;
}

CityTileGatePlots ReadCityTileGatePlots(std::string_view json)
{
    CityTileGatePlots out;
    const JsonParseResult parsed = ParseJson(json);
    const JsonValue* sites = parsed.Value ? parsed.Value->Find("sites") : nullptr;
    if (sites == nullptr || !sites->IsArray())
    {
        out.Error = parsed.Value ? "no list of sites" : parsed.Error;
        return out;
    }
    for (const JsonValue& site : sites->Array)
    {
        const auto number = [&site](std::string_view key, double& value) {
            const JsonValue* found = site.Find(key);
            if (found == nullptr || found->Type != JsonValue::Kind::Number)
                return false;
            value = found->Number;
            return true;
        };
        const JsonValue* id = site.Find("id");
        const JsonValue* rank = site.Find("rank");
        CityTileGatePlot plot;
        if (id == nullptr || !id->IsString() || rank == nullptr || !rank->IsString() || !number("e", plot.EastM) || !number("n", plot.NorthM) ||
            !number("yawDegrees", plot.YawDeg))
        {
            out.Error = "a site lacks id, rank, e, n or yawDegrees";
            out.Plots.clear();
            return out;
        }
        plot.Id = id->String;
        struct Size
        {
            std::string_view Rank;
            std::int32_t WidthM, DepthM;
        };
        constexpr std::array<Size, 5> sizes{{{"F", 40, 44}, {"E", 48, 56}, {"D", 56, 72}, {"C", 72, 80}, {"B", 80, 84}}}; // plan section 6.2
        for (const Size& size : sizes)
        {
            if (rank->String == size.Rank)
            {
                plot.WidthCm = size.WidthM * 100;
                plot.DepthCm = size.DepthM * 100;
            }
        }
        if (plot.WidthCm == 0)
        {
            out.Error = plot.Id + " has a rank without a plot size";
            out.Plots.clear();
            return out;
        }
        out.Plots.push_back(std::move(plot));
    }
    return out;
}

CityTileResult BuildCityTile(const CityTileInput& input)
{
    CityTileResult result;
    const CityPackTile* centre = input.Around[4];
    if (centre == nullptr)
    {
        result.Error = "no tile given";
        return result;
    }
    for (int i = 0; i < 9; ++i)
    {
        const CityPackTile* tile = input.Around[static_cast<std::size_t>(i)];
        if (tile == nullptr)
            continue;
        if (tile->Column != centre->Column + i % 3 - 1 || tile->Row != centre->Row + i / 3 - 1 || tile->Revision != centre->Revision)
        {
            result.Error = "a neighbour is the wrong tile or from another map revision";
            return result;
        }
        for (const CityPackRoad& road : tile->Roads)
        {
            if (road.NodeA >= tile->Nodes.size() || road.NodeB >= tile->Nodes.size())
            {
                result.Error = "a street points to a missing node";
                return result;
            }
        }
    }
    CityTile& tile = result.Tile;
    tile.Column = centre->Column;
    tile.Row = centre->Row;
    tile.Revision = centre->Revision;
    CityTileWork::Context context(input);
    if (!CityTileWork::MakeGround(context, tile, result.Error))
        return result;
    CityTileWork::SolidMaker solids;
    CityTileWork::MakeBuildings(context, tile, solids);
    CityTileWork::MakeWorks(context, tile, solids);
    CityTileWork::MeasureStreets(context, tile, solids);
    solids.Finish(tile.Collision);
    tile.Report = context.Report;
    result.Ok = true;
    return result;
}

std::size_t CityTileLevelBytes(const CityTileLevel& level)
{
    return CtMeshBytes(level.Ground) + CtMeshBytes(level.Water) + CtMeshBytes(level.Works) + CtMeshBytes(level.Rails) + CtMeshBytes(level.Roofs) +
        CtSize(level.Buildings) + CtSize(level.Walls);
}

std::size_t CityTileCollisionBytes(const CityTile& tile)
{
    return sizeof(tile.Collision.GroundFirst) + CtSize(tile.Collision.Solids) + CtSize(tile.Collision.Points);
}

std::size_t CityTileBytes(const CityTile& tile)
{
    std::size_t bytes = CityTileCollisionBytes(tile) + CtSize(tile.Trees) + CtSize(tile.Streets);
    for (const CityTileLevel& level : tile.Levels)
        bytes += CityTileLevelBytes(level);
    for (const CityTileStreet& street : tile.Streets)
        bytes += CtSize(street.Points);
    return bytes;
}

std::vector<std::uint8_t> CityTileToBytes(const CityTile& tile)
{
    CtWriter w;
    w.Int(tile.Column);
    w.Int(tile.Row);
    w.Put(tile.Revision, 4);
    for (const CityTileLevel& level : tile.Levels)
    {
        for (const CityTileMesh* mesh : {&level.Ground, &level.Water, &level.Works, &level.Rails, &level.Roofs})
            w.Mesh(*mesh);
        w.Count(level.Buildings.size());
        for (const CityTileBuilding& b : level.Buildings)
        {
            w.Put(b.Source, 4);
            w.Put(b.StyleSeed, 4);
            w.Put(static_cast<std::uint8_t>(b.Type), 1);
            w.Put((b.Shed ? 1u : 0u) | (b.Passage ? 2u : 0u) | (b.BridgeCut ? 4u : 0u), 1);
            for (const std::int32_t value : {b.Floors, b.FloorZ, b.RoofZ, b.ParapetCm})
                w.Int(value);
            for (const std::uint32_t value : {b.FirstWall, b.WallCount, b.FirstRoof, b.RoofCount})
                w.Put(value, 4);
        }
        w.Count(level.Walls.size());
        for (const CityTileWall& wall : level.Walls) // the normal follows from the points
        {
            for (const std::int32_t value : {wall.X0, wall.Y0, wall.X1, wall.Y1, wall.ZBottom, wall.ZTop, wall.U0, wall.U1, wall.CoveredTo})
                w.Int(value);
            w.Put(wall.Building, 4);
            w.Put(static_cast<std::uint8_t>(wall.Kind), 1);
        }
    }
    for (const std::uint32_t value : tile.Collision.GroundFirst)
        w.Put(value, 4);
    w.Count(tile.Collision.Solids.size());
    for (const CityTileSolid& solid : tile.Collision.Solids)
    {
        w.Put(static_cast<std::uint8_t>(solid.Kind), 1);
        w.Put(solid.Cell, 1);
        w.Put(solid.PointCount, 2);
        w.Put(solid.FirstPoint, 4);
    }
    w.Count(tile.Collision.Points.size());
    for (const CityTileSolidPoint& p : tile.Collision.Points)
        for (const std::int32_t value : {p.X, p.Y, p.ZBottom, p.ZTop})
            w.Int(value);
    w.Count(tile.Streets.size());
    for (const CityTileStreet& street : tile.Streets)
    {
        w.Put(street.Way, 8);
        w.Put(static_cast<std::uint8_t>(street.Class), 1);
        w.Put((street.OneWay ? 1u : 0u) | (street.FootOnly ? 2u : 0u) | (street.OnDeck ? 4u : 0u) | (street.Passage ? 8u : 0u) | (street.Tight ? 16u : 0u), 1);
        w.Int(street.WidthCm);
        w.Int(street.FootpathCm);
        w.Int(street.ClearCm);
        w.Put(street.Name, 4);
        w.Count(street.Points.size());
        for (const CityTileVertex& v : street.Points)
            w.Vertex(v);
    }
    w.Count(tile.Trees.size());
    for (const CityTileTree& tree : tile.Trees)
    {
        w.Vertex(tree.At);
        w.Int(tree.HeightCm);
        w.Put(tree.Seed, 4);
    }
    return std::move(w.Out);
}

std::array<CityTileVertex, 4> CityTileWallCorners(const CityTileWall& wall)
{
    return {{{wall.X0, wall.Y0, wall.ZBottom}, {wall.X1, wall.Y1, wall.ZBottom}, {wall.X1, wall.Y1, wall.ZTop}, {wall.X0, wall.Y0, wall.ZTop}}};
}
} // namespace PerfectWorld
