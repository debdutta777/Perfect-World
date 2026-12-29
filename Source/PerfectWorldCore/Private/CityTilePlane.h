#pragma once

#include <array>
#include <cstdint>
#include <vector>

/** Flat geometry on whole centimetres for CityTile: exact side tests, crossing lines, and triangles that keep given lines. Private to the core. */
namespace PerfectWorld::CityTilePlane
{
struct Point
{
    std::int32_t X = 0;
    std::int32_t Y = 0;
    bool operator==(const Point&) const = default;
    auto operator<=>(const Point&) const = default;
};

struct Segment
{
    Point A;
    Point B;
    bool operator==(const Segment&) const = default;
    auto operator<=>(const Segment&) const = default;
};

using Ring = std::vector<Point>;

/** Twice the signed area of a, b, c. Positive when c lies on the inner side of a ring with positive area. */
[[nodiscard]] inline std::int64_t Side(Point a, Point b, Point c)
{
    return (static_cast<std::int64_t>(b.X) - a.X) * (static_cast<std::int64_t>(c.Y) - a.Y) -
        (static_cast<std::int64_t>(b.Y) - a.Y) * (static_cast<std::int64_t>(c.X) - a.X);
}

[[nodiscard]] std::int64_t TwiceArea(const Ring& ring);
[[nodiscard]] double DistanceToSegment(double x, double y, Point a, Point b);
/** Even-odd test over all rings together; the test point is x/scale, y/scale. Points on an edge belong to exactly one side. */
[[nodiscard]] bool Contains(const std::vector<Ring>& rings, std::int64_t x, std::int64_t y, std::int32_t scale);
[[nodiscard]] bool SegmentsTouch(Point a, Point b, Point c, Point d);
/** True when the areas or outlines meet. */
[[nodiscard]] bool RingsMeet(const Ring& a, const Ring& b);
[[nodiscard]] bool IsSimple(const Ring& ring);
[[nodiscard]] bool IsConvex(const Ring& ring);
/** A line with a round end on both sides, as one ring of positive area. */
[[nodiscard]] Ring Capsule(Point a, Point b, std::int32_t halfWidth);

struct Arrangement
{
    /** Lines that meet only at their ends. */
    std::vector<Segment> Segments;
    /** Every point where an input line meets the square's edge. Depends only on the input line, never on the other lines. */
    std::vector<Point> Border;
    int Rounds = 0;
    bool Settled = false;
};

/** Cuts lines to the square 0..size and splits them wherever they cross. Crossings are rounded to whole centimetres until nothing crosses. */
[[nodiscard]] Arrangement Arrange(const std::vector<Segment>& lines, std::int32_t size);

struct Triangulation
{
    std::vector<Point> Points;
    /** Positive area. Edge i runs from corner i to corner i + 1. */
    std::vector<std::array<std::int32_t, 3>> Corners;
    /** Triangle across edge i, or -1. */
    std::vector<std::array<std::int32_t, 3>> Across;
    std::vector<std::array<bool, 3>> Fixed;
    bool Complete = true;
};

/** Fills the rectangle low..high (its corners are added) with triangles that keep every given line. */
[[nodiscard]] Triangulation Triangulate(std::vector<Point> points, const std::vector<Segment>& lines, Point low, Point high);
/** Triangles of a shape with holes, using only its own corners. */
[[nodiscard]] std::vector<std::array<Point, 3>> FillShape(const std::vector<Ring>& rings);
/** Joins triangles into convex pieces, greedily. */
[[nodiscard]] std::vector<Ring> ConvexPieces(const std::vector<std::array<Point, 3>>& triangles);
} // namespace PerfectWorld::CityTilePlane
