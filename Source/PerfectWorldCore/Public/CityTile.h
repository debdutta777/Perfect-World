#pragma once

#include "CityPack.h"

#include <array>
#include <cstddef>
#include <cstdint>
#include <string>
#include <string_view>
#include <vector>

#ifndef PERFECTWORLDCORE_API
#define PERFECTWORLDCORE_API
#endif

namespace PerfectWorld
{
/**
 * Walkable geometry of one 512 m tile, made from the map pack and the overlays (Docs/KOLKATA_CITY_PLAN.md sections 5 and 8).
 *
 * Positions are whole centimetres from the tile's NORTH-WEST corner: X east, Y SOUTH, Z up in the game's own height.
 * Add CityPackTileOrigin(column, row) to X and Y for the game position; Z needs nothing (the Nabapara road is -200).
 *
 * Winding: for corners A, B, C the plain cross product (B - A) x (C - A) points OUT of the solid (up, for ground).
 * Unreal's own mesh code takes the opposite corner order for a front face, so an importer must swap two corners.
 *
 * The same input gives the same bytes. No engine type, no exception, no random source. A call uses only its arguments,
 * so tiles may be built on several threads at once.
 */

/** Must be on screen wherever the map or the city is shown (UTF-8). */
inline constexpr std::string_view CityMapCredit = "\xC2\xA9 OpenStreetMap contributors";

enum class CityTileSurface : std::uint8_t
{
    Open = 0, Green, Wood, Farm, Wetland, Cemetery, Works, RailLand, Closed,
    MainRoad, Lane, FootStreet, Track, Footpath, RailBed, GatePlot,
    /** Ground hidden below a solid bridge ramp, 20 cm low so that it never fights with the ramp's top. */
    UnderRamp,
    /** The slope from the shore to the bed, and the bed. Falling in here means "bring the player back to the bank". */
    WaterBank, WaterBed,
    /** The invented parcel. Closes the ground sheet for checks; never draw or collide it: the lane has its own ground. */
    Nabapara,
    /** Upright faces of the ground sheet. */
    Kerb,
    Water, Roof, Coping, Underside, DeckTop, DeckSide, DeckBarrier, Pier, Rail, TramRail, BoundaryWall, Count
};

struct CityTileVertex
{
    std::int32_t X = 0;
    std::int32_t Y = 0;
    std::int32_t Z = 0;
    bool operator==(const CityTileVertex&) const = default;
    auto operator<=>(const CityTileVertex&) const = default;
};

struct CityTileMesh
{
    std::vector<CityTileVertex> Vertices;
    std::vector<std::uint32_t> Triangles;  // three per triangle
    std::vector<CityTileSurface> Surfaces; // one per triangle
    bool operator==(const CityTileMesh&) const = default;
};

enum class CityTileWallKind : std::uint8_t { Front = 0, ParapetInside };

/** One upright rectangle. Seen from outside, point 1 is on the LEFT and point 0 on the right. */
struct CityTileWall
{
    std::int32_t X0 = 0, Y0 = 0, X1 = 0, Y1 = 0;
    std::int32_t ZBottom = 0, ZTop = 0;
    /** Centimetres along the outline at each point; grows from left to right seen from outside, so lettering reads correctly. */
    std::int32_t U0 = 0, U1 = 0;
    /** Up to this height a neighbour house stands against the wall: keep it blank. Equal to ZBottom when it is free. */
    std::int32_t CoveredTo = 0;
    /** Outward, length one, level. */
    float NormalX = 0.0f, NormalY = 0.0f;
    std::uint32_t Building = 0;
    CityTileWallKind Kind = CityTileWallKind::Front;
    bool operator==(const CityTileWall&) const = default;

    /** Metres. V is measured from the building's ground floor. */
    [[nodiscard]] float UMetres(bool atPoint1) const { return static_cast<float>(atPoint1 ? U1 : U0) / 100.0f; }
    [[nodiscard]] static float VMetres(std::int32_t z, std::int32_t floorZ) { return static_cast<float>(z - floorZ) / 100.0f; }
};

struct CityTileBuilding
{
    /** Index in the pack tile, for its ID, type and height rule. */
    std::uint32_t Source = 0;
    /** From the building's stable ID only, so a style survives a map refresh and is equal in every level of detail. */
    std::uint32_t StyleSeed = 0;
    CityPackBuildingType Type = CityPackBuildingType::Unknown;
    /** Large hall on works land: flat roof without a parapet. */
    bool Shed = false;
    /** A street runs through it: the lower three metres are cut away there. */
    bool Passage = false;
    /** A bridge runs through it: everything from below the bridge upwards is cut away there, in the near level only. */
    bool BridgeCut = false;
    std::int32_t Floors = 1;
    std::int32_t FloorZ = 0;
    std::int32_t RoofZ = 0;
    std::int32_t ParapetCm = 0;
    std::uint32_t FirstWall = 0, WallCount = 0;
    /** Triangle range in Roofs. */
    std::uint32_t FirstRoof = 0, RoofCount = 0;
    bool operator==(const CityTileBuilding&) const = default;
};

enum class CityTileDetail : std::uint8_t { Near = 0, Middle, Far, Count };

struct CityTileLevel
{
    /** Closed from edge to edge. Every level has the same outer edge, so any two levels of neighbour tiles meet exactly. */
    CityTileMesh Ground;
    CityTileMesh Water;
    /** Bridges, ramps, piers, compound walls. */
    CityTileMesh Works;
    CityTileMesh Rails;
    CityTileMesh Roofs;
    std::vector<CityTileBuilding> Buildings;
    std::vector<CityTileWall> Walls;
    bool operator==(const CityTileLevel&) const = default;
};

enum class CityTileSolidKind : std::uint8_t { Building = 0, Deck, DeckBarrier, Pier, BoundaryWall, Tree };

struct CityTileSolidPoint
{
    std::int32_t X = 0, Y = 0, ZBottom = 0, ZTop = 0;
    bool operator==(const CityTileSolidPoint&) const = default;
};

/** An upright convex column; its top and bottom may slope. */
struct CityTileSolid
{
    CityTileSolidKind Kind = CityTileSolidKind::Building;
    /** 64 m part, row * 8 + column. */
    std::uint8_t Cell = 0;
    std::uint16_t PointCount = 0;
    std::uint32_t FirstPoint = 0;
    bool operator==(const CityTileSolid&) const = default;
};

struct CityTileCollision
{
    static constexpr std::int32_t CellSide = 8;
    static constexpr std::int32_t Cells = CellSide * CellSide;
    /** Ground collision is the near ground mesh: the triangles of cell i are GroundFirst[i] .. GroundFirst[i + 1]. What follows the last is Nabapara. */
    std::array<std::uint32_t, Cells + 1> GroundFirst{};
    /** Sorted by cell. */
    std::vector<CityTileSolid> Solids;
    std::vector<CityTileSolidPoint> Points;
    bool operator==(const CityTileCollision&) const = default;
};

/** One street piece that can be used, already cut at the parcel and the Gate plots. For the lane graph, the map and tests. */
struct CityTileStreet
{
    std::uint64_t Way = 0; // 0: the joining road of Nabapara
    CityPackRoadClass Class = CityPackRoadClass::Residential;
    bool OneWay = false;
    bool FootOnly = false;
    bool OnDeck = false;
    bool Passage = false;
    bool Tight = false;
    std::int32_t WidthCm = 0;
    std::int32_t FootpathCm = 0; // each side
    /**
     * Widest free gap across the carriageway at its narrowest metre, at most WidthCm: houses, piers, barriers and other bridges take
     * from it. Below 250 no car fits, below 70 no walker. Barriers and piers that stand in a neighbour tile are not known here.
     */
    std::int32_t ClearCm = 0;
    std::uint32_t Name = 0;      // in the pack tile
    std::vector<CityTileVertex> Points;
    bool operator==(const CityTileStreet&) const = default;
};

struct CityTileTree
{
    CityTileVertex At;
    std::int32_t HeightCm = 0;
    std::uint32_t Seed = 0;
    bool operator==(const CityTileTree&) const = default;
};

/** Ground kept free for a Gate tower. Its fence, cordon and tower are not made here. */
struct CityTileGatePlot
{
    std::string Id;
    /** City projection metres. */
    double EastM = 0.0, NorthM = 0.0;
    /** Clockwise from north, seen from above. */
    double YawDeg = 0.0;
    std::int32_t WidthCm = 0, DepthCm = 0;
};

struct CityTileGatePlots
{
    std::vector<CityTileGatePlot> Plots;
    std::string Error;
};

/** Reads Data/Content/city_site/city_site.kolkata.json (still a draft). Plot sizes follow the rank, plan section 6.2. */
PERFECTWORLDCORE_API CityTileGatePlots ReadCityTileGatePlots(std::string_view json);

/** The invented parcel in the lane's own coordinates (CityFrame game centimetres). Nothing of the city is drawn inside. */
struct CityTileParcel
{
    std::int32_t X0 = 0, Y0 = 0, X1 = 0, Y1 = 0;
    /** Centre of Main Road's south end, on the parcel's edge, its road width and its footpath width. */
    CityPackPoint Exit;
    std::int32_t ExitWidthCm = 0, ExitFootpathCm = 0;
};

PERFECTWORLDCORE_API CityTileParcel NabaparaParcel();

/** Main Road from the parcel's edge straight south to the first real street. */
struct CityTileJoin
{
    bool Found = false;
    CityPackPoint From, To; // game centimetres
    std::uint64_t Way = 0;  // the street it meets
};

struct CityTileInput
{
    /** The tile (index 4) and its eight neighbours, row by row from the north-west. Null where there is no pack; a missing neighbour is an open edge. */
    std::array<const CityPackTile*, 9> Around{};
    const std::vector<CityTileGatePlot>* Gates = nullptr;
    /** Moves the parcel over the map, to try another game origin before it is frozen. Zero in the game. */
    CityPackPoint ParcelShift;
};

/** What the rules had to do; for logs and tests. */
struct CityTileReport
{
    std::uint32_t BuildingsRemoved = 0;
    std::uint32_t BuildingsCut = 0;
    std::uint32_t ParapetsLeftOut = 0;
    std::uint32_t DeckPiecesRemoved = 0;
    std::uint32_t DeckNarrowed = 0;
    /** Houses that a bridge runs through: small ones are taken away, large ones cut open. */
    std::uint32_t BridgeHousesRemoved = 0;
    std::uint32_t BridgeHousesCut = 0;
    /** Piers not made because a street, a house, another bridge or too little height is in the way. */
    std::uint32_t PiersLeftOut = 0;
    /** Bridge ends in the air that got a wall across: where the parcel cuts a bridge, or where the map's pieces do not meet. */
    std::uint32_t BridgeEndsClosed = 0;
    /** Metres of street line, bridges too, where the free gap is under 70 cm. Should be 0; a bake may refuse the tile. */
    std::uint32_t StreetMetresShut = 0;
    /** Street pieces for vehicles whose ClearCm is under 250. */
    std::uint32_t StreetsTooTightForCars = 0;
    /** The map leads a street through a ramp that is still too low to pass under; it is left out there. */
    std::uint32_t StreetMetresUnderRamps = 0;
    std::uint32_t PlanarRounds = 0;
    CityTileJoin Join;
};

struct CityTile
{
    std::int32_t Column = 0, Row = 0;
    std::uint32_t Revision = 0;
    std::array<CityTileLevel, static_cast<std::size_t>(CityTileDetail::Count)> Levels;
    CityTileCollision Collision;
    std::vector<CityTileStreet> Streets;
    std::vector<CityTileTree> Trees;
    CityTileReport Report;

    [[nodiscard]] const CityTileLevel& Level(CityTileDetail detail) const { return Levels[static_cast<std::size_t>(detail)]; }
};

struct CityTileResult
{
    bool Ok = false;
    std::string Error;
    CityTile Tile;
};

PERFECTWORLDCORE_API CityTileResult BuildCityTile(const CityTileInput& input);

/** Bytes of the stored arrays, without spare capacity. */
PERFECTWORLDCORE_API std::size_t CityTileLevelBytes(const CityTileLevel& level);
PERFECTWORLDCORE_API std::size_t CityTileCollisionBytes(const CityTile& tile);
PERFECTWORLDCORE_API std::size_t CityTileBytes(const CityTile& tile);
/** Every number of the tile in a fixed order, little-endian: for hashes and for files on disk. */
PERFECTWORLDCORE_API std::vector<std::uint8_t> CityTileToBytes(const CityTile& tile);

/** Two triangles of a wall, in the winding given above: 0, 1, 2 and 0, 2, 3. */
PERFECTWORLDCORE_API std::array<CityTileVertex, 4> CityTileWallCorners(const CityTileWall& wall);
} // namespace PerfectWorld
