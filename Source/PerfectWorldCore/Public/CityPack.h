#pragma once

#include <cstddef>
#include <cstdint>
#include <optional>
#include <string>
#include <vector>

#ifndef PERFECTWORLDCORE_API
#define PERFECTWORLDCORE_API
#endif

namespace PerfectWorld
{
// ===== CITY FRAME CONSTANTS (Docs/KOLKATA_CITY_PLAN.md section 3) =================================
// The only C++ definition in this branch. Tools/Geo/citygeo.py holds the same numbers for the
// pipeline, and Tools/Geo/test_geo.py fails if the two differ. When CityFrame.h is in the same
// branch, test_geo.py compares it too; then take the first four values from CityFrame.h
// (ProjectionOrigin, GameOrigin) and keep only the tile grid here.
namespace CityFrameConstants
{
/** Transverse Mercator on WGS84, scale 1, no false easting or northing. */
inline constexpr double ProjectionLatitude = 22.555;
inline constexpr double ProjectionLongitude = 88.37;
/** Game origin in projection metres. Provisional until Stage 1 freezes it. */
inline constexpr std::int32_t OriginE = -65;
inline constexpr std::int32_t OriginN = 6164;
/** Tile grid. Columns count from the west (+X), rows count from the NORTH (+Y), as in the game. */
inline constexpr std::int32_t TileMetres = 512;
inline constexpr std::int32_t TileColumns = 61;
inline constexpr std::int32_t TileRows = 55;
inline constexpr std::int32_t GridWestE = -15616;
inline constexpr std::int32_t GridNorthN = 14080;
} // namespace CityFrameConstants
// ===== END CITY FRAME CONSTANTS ===================================================================

/**
 * Reader for one 512 m tile of the real map (city plan section 4.2 step 8), written by
 * Tools/Geo/pack.py. The pack holds real geography only: Nabapara, Gate sites and landmarks are
 * separate overlays. All coordinates are whole centimetres from the tile's NORTH-WEST corner, X east
 * and Y south, so a game position is the tile's game corner plus the local point, with no flip.
 * Shapes that belong to a building may reach outside the tile; everything else is cut at its edge.
 *
 * The reader has no dependency, throws nothing, and refuses a damaged file with a reason.
 */
struct CityPackPoint
{
    std::int32_t X = 0;
    std::int32_t Y = 0;
    bool operator==(const CityPackPoint&) const = default;
};

/** Open ring: the last point joins the first. In a shape the first ring is the outside, the rest are holes. */
using CityPackRing = std::vector<CityPackPoint>;

enum class CityPackBuildingType : std::uint8_t
{
    Unknown = 0, House, Flats, Hut, Commercial, Works, Civic, Worship, Roof, Construction, Count
};

/** Which rule gave the height, best first. Default means nobody measured it. */
enum class CityPackHeightRule : std::uint8_t { MapHeight = 0, MapFloors, Raster, Default, HandList, Count };

enum class CityPackRoadClass : std::uint8_t
{
    Motorway = 0, Trunk, Primary, Secondary, Tertiary, MotorwayLink, TrunkLink, PrimaryLink, SecondaryLink, TertiaryLink,
    Unclassified, Residential, LivingStreet, Service, Road, Pedestrian, Track, Cycleway, Footway, Path, Steps, Count
};

enum class CityPackRailClass : std::uint8_t
{
    Rail = 0, Tram, Subway, LightRail, NarrowGauge, Construction, Disused, Abandoned, Count
};

enum class CityPackWaterwayClass : std::uint8_t { River = 0, Canal, Stream, Drain, Ditch, Count };
enum class CityPackWaterKind : std::uint8_t { River = 0, Canal, Lake, Pond, Count };

enum class CityPackLandKind : std::uint8_t
{
    /** Blanked ground: draw a wall, trees and a shut gate. Nothing inside is in the pack. */
    Closed = 0,
    Park, Pitch, Grass, Scrub, Wood, Farm, Wetland, Mud, Cemetery, Industrial, Railway, Construction, Commercial,
    Residential, Paved, Count
};

enum class CityPackPointKind : std::uint8_t
{
    Suburb = 0, Neighbourhood, Quarter, Village, Town, Locality, City, Hamlet, Ghat, BusStop, Signals, Lamp, Station,
    MetroStation, TramStop, MetroEntrance, Ferry, Tree, Count
};

struct CityPackName
{
    std::string English;
    std::string Bengali;
};

struct CityPackBuilding
{
    /** Last part of the ID, 48 bits. */
    std::uint64_t Hash = 0;
    /** The tile in the ID. Normally this tile; a refreshed map may have moved the outline's centre. */
    std::int32_t IdColumn = 0;
    std::int32_t IdRow = 0;
    CityPackBuildingType Type = CityPackBuildingType::Unknown;
    CityPackHeightRule HeightRule = CityPackHeightRule::Default;
    /** Outline drawn by machine from pictures, not mapped by a person. */
    bool MachineOutline = false;
    /** One plot of a long street outline, cut by rule. */
    bool SplitPlot = false;
    /** The raster is at its 100 m ceiling here: HeightCm is a lower bound, not the real height. */
    bool TallUnknown = false;
    std::int32_t HeightCm = 0;
    std::int32_t MinHeightCm = 0;
    std::int32_t Floors = 1;
    std::vector<CityPackRing> Rings;
};

struct CityPackNode
{
    CityPackPoint At;
    /** Zero inside the tile. On the tile edge, the same number at the same place in the neighbour tile. */
    std::uint32_t BorderKey = 0;
};

struct CityPackRoad
{
    /** OpenStreetMap way number. */
    std::uint64_t Way = 0;
    std::uint32_t NodeA = 0;
    std::uint32_t NodeB = 0;
    CityPackRoadClass Class = CityPackRoadClass::Residential;
    bool OneWay = false; // A to B
    bool Bridge = false;
    bool Tunnel = false;
    bool Private = false;
    /** The map draws this street through or against a building: treat it as a covered passage. */
    bool Passage = false;
    /** Not joined to the main street net in the source map. */
    bool Island = false;
    bool FootOnly = false;
    /** A mapped house stands inside WidthCm, the least width for this class: the overlay has to settle it. */
    bool Tight = false;
    std::int32_t Layer = 0;
    std::int32_t WidthCm = 0;
    std::int32_t Lanes = 0; // 0 when the map does not say
    std::uint32_t Name = 0;
    /** Points between the two nodes. */
    std::vector<CityPackPoint> Inner;
};

template <typename ClassType>
struct CityPackLine
{
    ClassType Class{};
    bool Bridge = false;
    bool Tunnel = false;
    /** Rail: yard or siding track. */
    bool Yard = false;
    /** Waterway: the water area already covers this line, so do not draw it again. */
    bool InWaterArea = false;
    std::int32_t Layer = 0;
    std::uint32_t Name = 0;
    std::vector<CityPackPoint> Points;
};

template <typename KindType>
struct CityPackArea
{
    KindType Kind{};
    std::uint32_t Name = 0;
    std::vector<CityPackRing> Rings;
};

struct CityPackMarker
{
    CityPackPointKind Kind = CityPackPointKind::Locality;
    CityPackPoint At;
    std::uint32_t Name = 0;
};

struct CityPackTree
{
    CityPackPoint At;
    std::int32_t HeightCm = 0;
};

struct CityPackTile
{
    /** Ground samples along one side, 16 m apart, first and last on the tile edges. Row by row from the north. */
    static constexpr std::int32_t GroundSide = 33;
    static constexpr std::int32_t GroundStepCm = 1600;
    /** Ground cover cells along one side, 8 m each, ESA WorldCover codes. */
    static constexpr std::int32_t CoverSide = 64;

    std::int32_t Column = 0;
    std::int32_t Row = 0;
    std::uint32_t Revision = 0;
    std::vector<CityPackName> Names; // index 0 is the empty name
    std::vector<CityPackBuilding> Buildings;
    std::vector<CityPackNode> Nodes;
    std::vector<CityPackRoad> Roads;
    std::vector<CityPackLine<CityPackRailClass>> Rails;
    std::vector<CityPackLine<CityPackWaterwayClass>> Waterways;
    std::vector<CityPackArea<CityPackWaterKind>> Water;
    std::vector<CityPackArea<CityPackLandKind>> Land;
    std::vector<CityPackMarker> Markers;
    std::vector<CityPackTree> Trees;
    std::vector<std::int32_t> GroundCm; // GroundSide squared
    std::vector<std::uint8_t> Cover;    // CoverSide squared

    /** Ground level by straight-line mixing of the four nearest samples; positions outside are moved to the edge. */
    PERFECTWORLDCORE_API double GroundAt(double localXCm, double localYCm) const;
};

struct CityPackReadResult
{
    std::optional<CityPackTile> Tile;
    std::string Error;
};

PERFECTWORLDCORE_API CityPackReadResult ReadCityPackTile(const std::uint8_t* data, std::size_t size);

/** "t29_15.pwtile" */
PERFECTWORLDCORE_API std::string CityPackTileFileName(std::int32_t column, std::int32_t row);
/** "bldg.kolkata.t29_15.0123456789ab" */
PERFECTWORLDCORE_API std::string CityPackBuildingId(const CityPackBuilding& building);
/** Game position in centimetres of the tile's north-west corner. */
PERFECTWORLDCORE_API CityPackPoint CityPackTileOrigin(std::int32_t column, std::int32_t row);
/** The tile that holds a game position in centimetres, or nullopt outside the grid. */
PERFECTWORLDCORE_API std::optional<CityPackPoint> CityPackTileAt(double gameX, double gameY);
} // namespace PerfectWorld
