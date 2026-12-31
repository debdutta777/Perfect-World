#pragma once

#ifndef PERFECTWORLDCORE_API
#define PERFECTWORLDCORE_API
#endif

/**
 * The one compass and the one map projection of Kolkata (Docs/KOLKATA_CITY_PLAN.md section 3).
 *
 * East is +X, SOUTH is +Y, up is +Z. Unreal's axes are left-handed, so putting north on +Y would show the city as its mirror image.
 * Nabapara's own coordinates never move: the city is placed round them. Ids that say "north" or "east" are names, not directions.
 */
namespace PerfectWorld::CityFrame
{
/** WGS84 degrees; north and east are positive. */
struct GeoPoint
{
    double LatitudeDeg = 0.0;
    double LongitudeDeg = 0.0;
};
/** Metres in the project's projection: +proj=tmerc +lat_0=22.555 +lon_0=88.37 +k=1 +ellps=WGS84. */
struct ProjectedPoint
{
    double EastM = 0.0;
    double NorthM = 0.0;
};
/** Centimetres in the game's world, the same frame as NeighbourhoodPlan. Double on purpose: the far corner is 25 km away. */
struct CityPoint
{
    double XCm = 0.0;
    double YCm = 0.0;
};
/** A level unit direction in the game's world. */
struct CityDirection
{
    double X = 0.0;
    double Y = 0.0;
};

inline constexpr GeoPoint ProjectionOrigin{22.555, 88.37};
/** Where the game's (0, 0) lies in the projection. PROVISIONAL: the plan freezes these two numbers in Stage 1. */
inline constexpr ProjectedPoint GameOrigin{-65.0, 6164.0};
/** The mapped rectangle, 854 square kilometres. */
inline constexpr GeoPoint MapSouthWest{22.43, 88.22};
inline constexpr GeoPoint MapNorthEast{22.68, 88.52};

/** The conversions are good to far below a millimetre inside the rectangle and a few kilometres round it; they are not a world projection. */
[[nodiscard]] PERFECTWORLDCORE_API ProjectedPoint Project(GeoPoint point) noexcept;
[[nodiscard]] PERFECTWORLDCORE_API GeoPoint Unproject(ProjectedPoint point) noexcept;
[[nodiscard]] PERFECTWORLDCORE_API CityPoint ToCity(ProjectedPoint point) noexcept;
[[nodiscard]] PERFECTWORLDCORE_API ProjectedPoint FromCity(CityPoint point) noexcept;
[[nodiscard]] PERFECTWORLDCORE_API CityPoint GeoToCity(GeoPoint point) noexcept;
[[nodiscard]] PERFECTWORLDCORE_API GeoPoint CityToGeo(CityPoint point) noexcept;
/** Edges included; false for anything that is not a number. */
[[nodiscard]] PERFECTWORLDCORE_API bool IsInsideMap(GeoPoint point) noexcept;

/** Compass bearings run clockwise from north, in degrees: 90 is east. */
[[nodiscard]] PERFECTWORLDCORE_API CityDirection DirectionOfBearing(double bearingDeg) noexcept;
/** The Unreal yaw (0 is +X, 90 is +Y) that faces a bearing, in -180..180. */
[[nodiscard]] PERFECTWORLDCORE_API double YawOfBearing(double bearingDeg) noexcept;
} // namespace PerfectWorld::CityFrame
