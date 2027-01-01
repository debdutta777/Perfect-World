#pragma once

// Private geometry shared by CampusPlan.cpp and CampusPlanRules.cpp: exact turns, convex overlap and a
// one-metre walking grid. Integers only. Not part of the public API.

#include "CampusPlan.h"

#include <cstdint>
#include <vector>

namespace PerfectWorld::CampusInternal
{
/** cos and sin of a multiple of 15 degrees, times one million. */
CampusPoint TurnVector(std::int32_t degrees);
/** `local` turned about the origin. */
CampusPoint Turned(CampusPoint local, std::int32_t degrees);

CampusOutline RectOutline(CampusPoint centre, std::int32_t length, std::int32_t depth, std::int32_t degrees);
CampusOutline OvalOutline(CampusPoint centre, std::int32_t width, std::int32_t depth, std::int32_t degrees);
CampusOutline StadiumOutline(CampusPoint centre, std::int32_t length, std::int32_t depth, std::int32_t degrees);

/** True when two convex outlines overlap by more than `slack` centimetres; touching is allowed. */
bool OutlinesOverlap(const CampusOutline& a, const CampusOutline& b, std::int32_t slack);
bool PointInPolygon(const std::vector<CampusPoint>& polygon, CampusPoint point);
/** Distance in centimetres from a point to a segment. */
std::int32_t SegmentDistance(CampusPoint a, CampusPoint b, CampusPoint point);
std::int32_t BoundaryDistance(const std::vector<CampusPoint>& boundary, CampusPoint point);
/** Twice the signed area, positive when counter-clockwise. */
std::int64_t TwiceArea(const std::vector<CampusPoint>& polygon);
std::int64_t WholeRoot(std::int64_t value);

enum CellFlag : std::uint8_t
{
    CellInside = 1,  // inside the boundary
    CellHard = 2,    // wall, water, field or a landmark tree's bed
    CellNear = 4,    // close to one of those
    CellPaved = 8,   // a path, a paved ground or an arcade
    CellNoTree = 16,
    CellReached = 32,
    CellDeck = 64     // dry footing over water: a deck, an island or a floating building's apron
};

/** One cell per square metre over the site. */
class CampusGrid
{
public:
    explicit CampusGrid(const std::vector<CampusPoint>& boundary);

    [[nodiscard]] std::int32_t Width() const { return Width_; }
    [[nodiscard]] std::int32_t Height() const { return Height_; }
    [[nodiscard]] std::int32_t CellOf(CampusPoint point) const;
    [[nodiscard]] CampusPoint CentreOf(std::int32_t cell) const;
    [[nodiscard]] bool Has(std::int32_t cell, std::uint8_t flags) const { return (Cells_[static_cast<std::size_t>(cell)] & flags) != 0; }
    void Clear(std::int32_t cell, std::uint8_t flags) { Cells_[static_cast<std::size_t>(cell)] &= static_cast<std::uint8_t>(~flags); }
    void Set(std::int32_t cell, std::uint8_t flags) { Cells_[static_cast<std::size_t>(cell)] |= flags; }

    /** Marks every cell whose centre is within `grow` centimetres of a convex outline. */
    void PaintOutline(const CampusOutline& outline, std::int32_t grow, std::uint8_t flags);
    void PaintLine(const std::vector<CampusPoint>& points, std::int32_t halfWidth, std::uint8_t flags);
    void PaintDisc(CampusPoint centre, std::int32_t radius, std::uint8_t flags);
    [[nodiscard]] std::vector<std::int32_t> CellsNearOutline(const CampusOutline& outline, std::int32_t grow) const;
    [[nodiscard]] std::vector<std::int32_t> CellsNearPoint(CampusPoint point, std::int32_t radius) const;

    /** Marks CellReached on every paved, open cell joined to the paving within `radius` of `start`. */
    void Flood(CampusPoint start, std::int32_t radius);
    /**
     * The cheapest open way from any of `starts` to a cell already joined to the main gate, straightened; empty when
     * there is none. The first point is a start cell's centre and the last lies on joined paving.
     */
    [[nodiscard]] std::vector<CampusPoint> WayToReached(const std::vector<std::int32_t>& starts) const;

private:
    [[nodiscard]] bool ClearLine(std::int32_t from, std::int32_t to) const;

    CampusPoint Origin_;
    std::int32_t Width_ = 0;
    std::int32_t Height_ = 0;
    std::vector<std::uint8_t> Cells_;
};

/** The deck round a floating building. */
constexpr std::int32_t GridApronCm = 400;

/** Paints buildings, grounds, landmark beds and paths. Shared so the builder and the checker see one ground. */
void PaintSolid(CampusGrid& grid, const CampusPlan& plan);
void PaintPaving(CampusGrid& grid, const CampusPlan& plan);
} // namespace PerfectWorld::CampusInternal
