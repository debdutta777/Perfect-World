#pragma once

#include "CityTile.h"
#include "CityTilePlane.h"

#include <cstddef>
#include <cstdint>
#include <utility>
#include <vector>

/**
 * The steps of BuildCityTile. Private to the core.
 *
 * Everything here is in the frame of the tile being made, with neighbours moved by whole tiles. Each rule may look at most a few
 * hundred metres round a point and uses coordinate DIFFERENCES only, so two neighbour tiles work out the same answer on their edge.
 */
namespace PerfectWorld::CityTileWork
{
using CityTilePlane::Point;
using CityTilePlane::Ring;
using CityTilePlane::Segment;

inline constexpr std::int32_t TileCm = CityFrameConstants::TileMetres * 100;
/** Game height of the pack's zero. Chosen so that the ground round Nabapara needs the least reshaping to meet the lane at -200. */
inline constexpr std::int32_t PackZeroZ = -770;
inline constexpr std::int32_t NabaparaZ = -200;
inline constexpr std::int32_t FootpathCm = 15;
inline constexpr std::int32_t BankCm = 300;
/** River and canal stand at one level everywhere: 1.3 m in the pack's heights. */
inline constexpr std::int32_t RiverZ = PackZeroZ + 130;
inline constexpr std::int32_t WaterDepthCm = 150;
/** Clear height that a walker needs below a bridge or through a house. */
inline constexpr std::int32_t PassageCm = 300;
/** Thickness of a bridge that one can pass under. */
inline constexpr std::int32_t SlabCm = 90;
/** Head room of a walker, and the highest step he takes. */
inline constexpr std::int32_t HeadCm = 180;
inline constexpr std::int32_t StepCm = 45;
/** A deck's edge with a deeper drop than this gets a barrier. */
inline constexpr std::int32_t OpenDropCm = 60;

struct Label
{
    CityTileSurface Surface = CityTileSurface::Open;
    /** Index of the water area, or -1 for river, canal and everything dry. */
    std::int32_t Water = -1;
    bool operator==(const Label&) const = default;
    auto operator<=>(const Label&) const = default;
};

struct Shape
{
    std::vector<Ring> Rings;
    Label Kind;
    Point Low, High;
};

struct Lake
{
    /** False: the surface follows the ground 60 cm below it, because the lake reaches another tile and its lowest shore is not known here. */
    bool Flat = false;
    std::int32_t Z = 0;
};

struct Pad
{
    Point Centre;
    double Cos = 1.0, Sin = 0.0;
    std::int32_t HalfWidth = 0, HalfDepth = 0;
    double Z = 0.0;
    Ring Outline;
};

struct House
{
    const CityPackBuilding* Pack = nullptr;
    std::uint32_t Source = 0;
    bool Own = false;
    bool Removed = false;
    std::vector<Ring> Rings;
    Point Low, High;
    std::int32_t LowestGround = 0;
    std::int32_t FloorZ = 0;
    std::int32_t RoofZ = 0;
    /** Bridges through the house, a little wider than they are, and the height from which they need it open. */
    std::vector<Ring> BridgeWays;
    std::int32_t BridgeFrom = 0;
};

struct Road
{
    const CityPackRoad* Pack = nullptr;
    bool Own = false;
    std::vector<Point> Points;
    std::uint32_t KeyA = 0, KeyB = 0;
};

struct DeckPiece
{
    std::array<Point, 2> Left, Right;
    std::array<Point, 2> Middle;
    std::array<std::int32_t, 2> Z{};
    /** Filled to the ground; otherwise a slab one can pass under. */
    bool Solid = false;
    bool Rail = false;
    /** The gap on the outer side of a fork: a level triangle Left[0], Left[1], Right[0]. Its middle line means nothing. */
    bool Corner = false;
    /** The start or the end lies on the edge of a missing tile: it goes on unseen. */
    bool StartUnseen = false, EndUnseen = false;
    bool Own = false;
    std::int32_t Number = 0;
    const CityPackRoad* Pack = nullptr;
    std::int32_t RoadIndex = -1;
};

struct Context
{
    const CityTileInput* Input = nullptr;
    const CityPackTile* Tile = nullptr;
    Point Origin; // game position of the tile corner
    CityTileReport Report;

    Point ParcelLow, ParcelHigh, Exit;
    std::int32_t ExitWidth = 0, ExitFootpath = 0;
    std::vector<Pad> Pads;
    std::vector<Lake> Lakes;
    std::vector<Shape> Waters; // Kind.Water indexes Lakes
    std::vector<Segment> Shores;       // every shore
    std::vector<Segment> RiverShores;  // river and canal only: these shape the ground
    std::vector<House> Houses;
    std::vector<Road> Roads;
    std::vector<DeckPiece> Decks;
    std::vector<Shape> Shapes;

    explicit Context(const CityTileInput& input);

    [[nodiscard]] bool InParcel(double x, double y, double margin = 0.0) const;
    [[nodiscard]] bool HasPack(double x, double y) const;
    /** Ground after shaping: beside water, on Gate plots and round the parcel. */
    [[nodiscard]] double Ground(double x, double y) const;
    [[nodiscard]] std::int32_t GroundZ(Point p) const;
    [[nodiscard]] Label LabelAt(std::int64_t x, std::int64_t y, std::int32_t scale) const;
    [[nodiscard]] bool InWater(Point p) const;
    /** Height of the ground sheet at a point for the surface on one side of it. */
    [[nodiscard]] std::int32_t SheetZ(Point p, Label label) const;
    [[nodiscard]] std::int32_t WaterZ(Point p, std::int32_t water) const;
    /** Houses whose box meets this one. */
    [[nodiscard]] std::vector<std::int32_t> HousesNear(Point low, Point high) const;

private:
    std::vector<std::vector<std::int32_t>> ShapeCells;
    std::vector<std::vector<std::int32_t>> HouseCells;

    void ReadPads();
    void ReadWater();
    void ReadHouses();
    void ReadRoads();
    void FindJoin();
    void RemoveHouses();
    void MakeShapes();
    [[nodiscard]] double MappedGround(double x, double y) const;
    [[nodiscard]] double GroundBesideWater(double x, double y) const;
};

/** Left[0], Left[1], Right[1], Right[0]; three points for a corner. Positive area. */
[[nodiscard]] Ring DeckOutline(const DeckPiece& piece);
/** Height of the road surface at a point in plan. */
[[nodiscard]] double DeckTop(const DeckPiece& piece, double x, double y);
/** Stretches of outline edge i (from corner i to i + 1), as parts of its length, where a walker would fall off. */
[[nodiscard]] std::vector<std::pair<double, double>> OpenStretches(const Context& context, std::size_t piece, std::size_t edge);

[[nodiscard]] CityTileSurface SurfaceOf(CityPackRoadClass kind);
[[nodiscard]] std::int32_t FootpathWidth(const CityPackRoad& road);
[[nodiscard]] Shape MakeShape(std::vector<Ring> rings, Label kind);
[[nodiscard]] std::uint32_t MixSeed(std::uint64_t value);

struct MeshMaker
{
    CityTileMesh& Mesh;
    void Triangle(CityTileVertex a, CityTileVertex b, CityTileVertex c, CityTileSurface surface);
    /** a, b, c, d in order round the outside face. */
    void Quad(CityTileVertex a, CityTileVertex b, CityTileVertex c, CityTileVertex d, CityTileSurface surface);
    /** Merges equal corners. */
    void Finish();
};

/** Collects solids and sorts them by 64 m part at the end. */
struct SolidMaker
{
    std::vector<CityTileSolid> Solids;
    std::vector<CityTileSolidPoint> Points;
    void Add(CityTileSolidKind kind, const std::vector<CityTileSolidPoint>& column);
    void Column(CityTileSolidKind kind, const Ring& ring, std::int32_t bottom, std::int32_t top);
    void Finish(CityTileCollision& out);
};

[[nodiscard]] std::int32_t CellOf(double x, double y);

void MakeDecks(Context& context);
/** Fills Ground, Water and the collision ranges of all levels. False with a reason when the plane could not be divided. */
[[nodiscard]] bool MakeGround(Context& context, CityTile& tile, std::string& error);
void MakeBuildings(Context& context, CityTile& tile, SolidMaker& solids);
/** Bridges, piers, compound walls, rails, streets and trees. */
void MakeWorks(Context& context, CityTile& tile, SolidMaker& solids);
/** Fills ClearCm of every street and the counts that follow from it. Needs all solids. */
void MeasureStreets(Context& context, CityTile& tile, const SolidMaker& solids);
} // namespace PerfectWorld::CityTileWork
