#include "CampusGrid.h"

#include <algorithm>
#include <array>
#include <functional>
#include <limits>
#include <queue>
#include <utility>

namespace PerfectWorld::CampusInternal
{
namespace
{
constexpr std::int32_t GridCellCm = 100;
constexpr std::int32_t GridLandmarkBedCm = 300;
constexpr std::int32_t GridNearBuildingCm = 160;
constexpr std::int32_t GridNearFieldCm = 120;
/** cos of 0, 15 .. 90 degrees times one million. */
constexpr std::array<std::int32_t, 7> GridCosines{1'000'000, 965'926, 866'025, 707'107, 500'000, 258'819, 0};

std::int32_t GridRounded(std::int64_t value, std::int64_t divisor)
{
    return static_cast<std::int32_t>(value >= 0 ? (value + divisor / 2) / divisor : -((-value + divisor / 2) / divisor));
}

std::int64_t GridCross(CampusPoint a, CampusPoint b, CampusPoint p)
{
    return static_cast<std::int64_t>(b.X - a.X) * (p.Y - a.Y) - static_cast<std::int64_t>(b.Y - a.Y) * (p.X - a.X);
}

std::int64_t GridLength(CampusPoint a, CampusPoint b)
{
    const std::int64_t x = b.X - a.X;
    const std::int64_t y = b.Y - a.Y;
    return WholeRoot(x * x + y * y);
}

/** Within `grow` of a counter-clockwise convex outline, measured square to each side. */
bool GridNearOutline(const CampusOutline& outline, CampusPoint point, std::int32_t grow)
{
    for (std::size_t i = 0; i < outline.size(); ++i)
    {
        const CampusPoint a = outline[i];
        const CampusPoint b = outline[(i + 1) % outline.size()];
        if (GridCross(a, b, point) < -static_cast<std::int64_t>(grow) * GridLength(a, b))
            return false;
    }
    return true;
}

bool GridAxisSeparates(const CampusOutline& a, const CampusOutline& b, std::int32_t slack)
{
    for (std::size_t i = 0; i < a.size(); ++i)
    {
        const CampusPoint p = a[i];
        const CampusPoint q = a[(i + 1) % a.size()];
        std::int64_t nearest = std::numeric_limits<std::int64_t>::min();
        // Inside is positive; b is clear of this side when its innermost point is not past the slack.
        for (const CampusPoint& corner : b)
            nearest = std::max(nearest, GridCross(p, q, corner));
        if (nearest <= static_cast<std::int64_t>(slack) * GridLength(p, q))
            return true;
    }
    return false;
}
} // namespace

std::int64_t WholeRoot(std::int64_t value)
{
    if (value <= 0)
        return 0;
    std::int64_t root = value;
    std::int64_t next = (root + 1) / 2;
    while (next < root)
    {
        root = next;
        next = (root + value / root) / 2;
    }
    return root;
}

CampusPoint TurnVector(std::int32_t degrees)
{
    const std::int32_t turn = ((degrees % 360) + 360) % 360;
    const auto cosine = [](std::int32_t angle) {
        angle = ((angle % 360) + 360) % 360;
        if (angle > 180)
            angle = 360 - angle;
        return angle <= 90 ? GridCosines[static_cast<std::size_t>(angle / 15)] : -GridCosines[static_cast<std::size_t>((180 - angle) / 15)];
    };
    return {cosine(turn), cosine(turn - 90)};
}

CampusPoint Turned(CampusPoint local, std::int32_t degrees)
{
    const CampusPoint v = TurnVector(degrees);
    return {GridRounded(static_cast<std::int64_t>(local.X) * v.X - static_cast<std::int64_t>(local.Y) * v.Y, 1'000'000),
            GridRounded(static_cast<std::int64_t>(local.X) * v.Y + static_cast<std::int64_t>(local.Y) * v.X, 1'000'000)};
}

CampusOutline RectOutline(CampusPoint centre, std::int32_t length, std::int32_t depth, std::int32_t degrees)
{
    const std::int32_t x = length / 2;
    const std::int32_t y = depth / 2;
    CampusOutline out;
    for (const CampusPoint corner : {CampusPoint{-x, -y}, CampusPoint{x, -y}, CampusPoint{x, y}, CampusPoint{-x, y}})
    {
        const CampusPoint turned = Turned(corner, degrees);
        out.push_back({centre.X + turned.X, centre.Y + turned.Y});
    }
    return out;
}

CampusOutline OvalOutline(CampusPoint centre, std::int32_t width, std::int32_t depth, std::int32_t degrees)
{
    CampusOutline out;
    for (std::int32_t angle = 0; angle < 360; angle += 15)
    {
        const CampusPoint v = TurnVector(angle);
        const CampusPoint local{GridRounded(static_cast<std::int64_t>(width) * v.X, 2'000'000), GridRounded(static_cast<std::int64_t>(depth) * v.Y, 2'000'000)};
        const CampusPoint turned = Turned(local, degrees);
        out.push_back({centre.X + turned.X, centre.Y + turned.Y});
    }
    return out;
}

CampusOutline StadiumOutline(CampusPoint centre, std::int32_t length, std::int32_t depth, std::int32_t degrees)
{
    const std::int32_t radius = depth / 2;
    const std::int32_t half = length / 2 - radius;
    CampusOutline out;
    for (const std::int32_t side : {1, -1})
    {
        for (std::int32_t angle = -90; angle <= 90; angle += 15)
        {
            const CampusPoint v = TurnVector(angle);
            const CampusPoint local{side * (half + GridRounded(static_cast<std::int64_t>(radius) * v.X, 1'000'000)),
                                    side * GridRounded(static_cast<std::int64_t>(radius) * v.Y, 1'000'000)};
            const CampusPoint turned = Turned(local, degrees);
            out.push_back({centre.X + turned.X, centre.Y + turned.Y});
        }
    }
    return out;
}

bool OutlinesOverlap(const CampusOutline& a, const CampusOutline& b, std::int32_t slack)
{
    // For convex shapes, separated along some side of one of them or not at all. Inside is positive, so the
    // side test asks how far the other shape comes in past each side.
    return !GridAxisSeparates(a, b, slack) && !GridAxisSeparates(b, a, slack);
}

bool PointInPolygon(const std::vector<CampusPoint>& polygon, CampusPoint point)
{
    bool inside = false;
    for (std::size_t i = 0, j = polygon.size() - 1; i < polygon.size(); j = i++)
    {
        const CampusPoint a = polygon[i];
        const CampusPoint b = polygon[j];
        if ((a.Y > point.Y) == (b.Y > point.Y))
            continue;
        const std::int64_t left = static_cast<std::int64_t>(point.X - a.X) * (b.Y - a.Y);
        const std::int64_t right = static_cast<std::int64_t>(b.X - a.X) * (point.Y - a.Y);
        if (b.Y > a.Y ? left < right : left > right)
            inside = !inside;
    }
    return inside;
}

std::int32_t SegmentDistance(CampusPoint a, CampusPoint b, CampusPoint point)
{
    const std::int64_t x = b.X - a.X;
    const std::int64_t y = b.Y - a.Y;
    const std::int64_t along = x * (point.X - a.X) + y * (point.Y - a.Y);
    const std::int64_t length = x * x + y * y;
    if (length == 0 || along <= 0)
        return static_cast<std::int32_t>(GridLength(a, point));
    if (along >= length)
        return static_cast<std::int32_t>(GridLength(b, point));
    const std::int64_t cross = GridCross(a, b, point);
    return static_cast<std::int32_t>((cross < 0 ? -cross : cross) / std::max<std::int64_t>(1, WholeRoot(length)));
}

std::int32_t BoundaryDistance(const std::vector<CampusPoint>& boundary, CampusPoint point)
{
    std::int32_t nearest = std::numeric_limits<std::int32_t>::max();
    for (std::size_t i = 0; i < boundary.size(); ++i)
        nearest = std::min(nearest, SegmentDistance(boundary[i], boundary[(i + 1) % boundary.size()], point));
    return nearest;
}

std::int64_t TwiceArea(const std::vector<CampusPoint>& polygon)
{
    std::int64_t sum = 0;
    for (std::size_t i = 0; i < polygon.size(); ++i)
    {
        const CampusPoint a = polygon[i];
        const CampusPoint b = polygon[(i + 1) % polygon.size()];
        sum += static_cast<std::int64_t>(a.X) * b.Y - static_cast<std::int64_t>(b.X) * a.Y;
    }
    return sum;
}

CampusGrid::CampusGrid(const std::vector<CampusPoint>& boundary)
{
    if (boundary.size() < 3)
        return;
    CampusPoint low = boundary.front();
    CampusPoint high = low;
    for (const CampusPoint& p : boundary)
    {
        low = {std::min(low.X, p.X), std::min(low.Y, p.Y)};
        high = {std::max(high.X, p.X), std::max(high.Y, p.Y)};
    }
    Origin_ = low;
    Width_ = (high.X - low.X + GridCellCm - 1) / GridCellCm;
    Height_ = (high.Y - low.Y + GridCellCm - 1) / GridCellCm;
    Cells_.assign(static_cast<std::size_t>(Width_) * static_cast<std::size_t>(Height_), 0);
    for (std::int32_t cell = 0; cell < Width_ * Height_; ++cell)
        if (PointInPolygon(boundary, CentreOf(cell)))
            Set(cell, CellInside);
}

std::int32_t CampusGrid::CellOf(CampusPoint point) const
{
    const std::int32_t x = (point.X - Origin_.X) / GridCellCm;
    const std::int32_t y = (point.Y - Origin_.Y) / GridCellCm;
    return point.X < Origin_.X || point.Y < Origin_.Y || x >= Width_ || y >= Height_ ? -1 : y * Width_ + x;
}

CampusPoint CampusGrid::CentreOf(std::int32_t cell) const
{
    return {Origin_.X + (cell % Width_) * GridCellCm + GridCellCm / 2, Origin_.Y + (cell / Width_) * GridCellCm + GridCellCm / 2};
}

std::vector<std::int32_t> CampusGrid::CellsNearOutline(const CampusOutline& outline, std::int32_t grow) const
{
    std::vector<std::int32_t> out;
    if (outline.size() < 3 || Cells_.empty())
        return out;
    CampusPoint low = outline.front();
    CampusPoint high = low;
    for (const CampusPoint& p : outline)
    {
        low = {std::min(low.X, p.X), std::min(low.Y, p.Y)};
        high = {std::max(high.X, p.X), std::max(high.Y, p.Y)};
    }
    const auto index = [](std::int32_t value, std::int32_t limit) { return std::clamp(value / GridCellCm, 0, limit - 1); };
    const std::int32_t x0 = index(low.X - grow - Origin_.X, Width_), x1 = index(high.X + grow - Origin_.X, Width_);
    const std::int32_t y0 = index(low.Y - grow - Origin_.Y, Height_), y1 = index(high.Y + grow - Origin_.Y, Height_);
    for (std::int32_t y = y0; y <= y1; ++y)
        for (std::int32_t x = x0; x <= x1; ++x)
            if (GridNearOutline(outline, CentreOf(y * Width_ + x), grow))
                out.push_back(y * Width_ + x);
    return out;
}

std::vector<std::int32_t> CampusGrid::CellsNearPoint(CampusPoint point, std::int32_t radius) const
{
    const CampusOutline box{{point.X - radius, point.Y - radius}, {point.X + radius, point.Y - radius}, {point.X + radius, point.Y + radius}, {point.X - radius, point.Y + radius}};
    std::vector<std::int32_t> out;
    for (const std::int32_t cell : CellsNearOutline(box, 0))
        if (GridLength(CentreOf(cell), point) <= radius)
            out.push_back(cell);
    return out;
}

void CampusGrid::PaintOutline(const CampusOutline& outline, std::int32_t grow, std::uint8_t flags)
{
    for (const std::int32_t cell : CellsNearOutline(outline, grow))
        Set(cell, flags);
}

void CampusGrid::PaintDisc(CampusPoint centre, std::int32_t radius, std::uint8_t flags)
{
    for (const std::int32_t cell : CellsNearPoint(centre, radius))
        Set(cell, flags);
}

void CampusGrid::PaintLine(const std::vector<CampusPoint>& points, std::int32_t halfWidth, std::uint8_t flags)
{
    for (std::size_t i = 1; i < points.size(); ++i)
    {
        const CampusPoint a = points[i - 1];
        const CampusPoint b = points[i];
        const CampusOutline box{{std::min(a.X, b.X), std::min(a.Y, b.Y)}, {std::max(a.X, b.X), std::min(a.Y, b.Y)},
                                {std::max(a.X, b.X), std::max(a.Y, b.Y)}, {std::min(a.X, b.X), std::max(a.Y, b.Y)}};
        const std::int32_t x0 = std::max(0, (box[0].X - halfWidth - Origin_.X) / GridCellCm), x1 = std::min(Width_ - 1, (box[2].X + halfWidth - Origin_.X) / GridCellCm);
        const std::int32_t y0 = std::max(0, (box[0].Y - halfWidth - Origin_.Y) / GridCellCm), y1 = std::min(Height_ - 1, (box[2].Y + halfWidth - Origin_.Y) / GridCellCm);
        for (std::int32_t y = y0; y <= y1; ++y)
            for (std::int32_t x = x0; x <= x1; ++x)
                if (SegmentDistance(a, b, CentreOf(y * Width_ + x)) <= halfWidth)
                    Set(y * Width_ + x, flags);
    }
}

void CampusGrid::Flood(CampusPoint start, std::int32_t radius)
{
    std::vector<std::int32_t> open;
    const auto visit = [&](std::int32_t cell) {
        if (cell >= 0 && Has(cell, CellPaved) && Has(cell, CellInside) && !Has(cell, CellHard | CellReached))
        {
            Set(cell, CellReached);
            open.push_back(cell);
        }
    };
    for (const std::int32_t cell : CellsNearPoint(start, radius))
        visit(cell);
    while (!open.empty())
    {
        const std::int32_t cell = open.back();
        open.pop_back();
        const std::int32_t x = cell % Width_;
        const std::int32_t y = cell / Width_;
        if (x > 0) visit(cell - 1);
        if (x + 1 < Width_) visit(cell + 1);
        if (y > 0) visit(cell - Width_);
        if (y + 1 < Height_) visit(cell + Width_);
    }
}

bool CampusGrid::ClearLine(std::int32_t from, std::int32_t to) const
{
    const CampusPoint a = CentreOf(from);
    const CampusPoint b = CentreOf(to);
    const std::int32_t steps = static_cast<std::int32_t>(GridLength(a, b) / 40) + 1;
    for (std::int32_t i = 0; i <= steps; ++i)
    {
        const CampusPoint p{a.X + static_cast<std::int32_t>(static_cast<std::int64_t>(b.X - a.X) * i / steps),
                            a.Y + static_cast<std::int32_t>(static_cast<std::int64_t>(b.Y - a.Y) * i / steps)};
        const std::int32_t cell = CellOf(p);
        if (cell < 0 || !Has(cell, CellInside) || Has(cell, CellHard | CellNear))
            return false;
    }
    return true;
}

std::vector<CampusPoint> CampusGrid::WayToReached(const std::vector<std::int32_t>& starts) const
{
    constexpr std::int32_t Unseen = std::numeric_limits<std::int32_t>::max();
    std::vector<std::int32_t> cost(Cells_.size(), Unseen);
    std::vector<std::int32_t> from(Cells_.size(), -1);
    using Step = std::pair<std::int32_t, std::int32_t>; // cost, cell: ties settle by cell, so the way is always the same one
    std::priority_queue<Step, std::vector<Step>, std::greater<Step>> open;
    for (const std::int32_t cell : starts)
        if (cell >= 0 && Has(cell, CellInside) && !Has(cell, CellHard) && cost[static_cast<std::size_t>(cell)] != 0)
        {
            cost[static_cast<std::size_t>(cell)] = 0;
            open.push({0, cell});
        }
    std::int32_t goal = -1;
    while (!open.empty())
    {
        const auto [sofar, cell] = open.top();
        open.pop();
        if (sofar != cost[static_cast<std::size_t>(cell)])
            continue;
        if (Has(cell, CellReached))
        {
            goal = cell;
            break;
        }
        const std::int32_t x = cell % Width_;
        const std::int32_t y = cell / Width_;
        for (std::int32_t dy = -1; dy <= 1; ++dy)
            for (std::int32_t dx = -1; dx <= 1; ++dx)
            {
                const std::int32_t nx = x + dx, ny = y + dy;
                if ((dx == 0 && dy == 0) || nx < 0 || ny < 0 || nx >= Width_ || ny >= Height_)
                    continue;
                const std::int32_t next = ny * Width_ + nx;
                if (!Has(next, CellInside) || Has(next, CellHard) || (dx != 0 && dy != 0 && (Has(y * Width_ + nx, CellHard) || Has(ny * Width_ + x, CellHard))))
                    continue;
                const std::int32_t step = (dx != 0 && dy != 0 ? 14 : 10) * (Has(next, CellNear) ? 4 : 1);
                if (sofar + step < cost[static_cast<std::size_t>(next)])
                {
                    cost[static_cast<std::size_t>(next)] = sofar + step;
                    from[static_cast<std::size_t>(next)] = cell;
                    open.push({sofar + step, next});
                }
            }
    }
    std::vector<CampusPoint> way;
    if (goal < 0)
        return way;
    std::vector<std::int32_t> cells;
    for (std::int32_t cell = goal; cell >= 0; cell = from[static_cast<std::size_t>(cell)])
        cells.push_back(cell);
    std::reverse(cells.begin(), cells.end());
    for (std::size_t i = 0; i < cells.size();)
    {
        way.push_back(CentreOf(cells[i]));
        std::size_t next = i + 1;
        for (std::size_t far = cells.size() - 1; far > i + 1; --far)
            if (ClearLine(cells[i], cells[far]))
            {
                next = far;
                break;
            }
        i = next;
    }
    return way;
}

void PaintSolid(CampusGrid& grid, const CampusPlan& plan)
{
    // Water first, then whatever gives dry footing over it, then everything that stands on either.
    for (const CampusGround& ground : plan.Grounds)
        if (ground.Surface == CampusSurface::Water)
        {
            grid.PaintOutline(ground.Outline, 0, CellHard);
            grid.PaintOutline(ground.Outline, GridNearFieldCm, CellNear);
        }
    for (const CampusPath& path : plan.Paths)
        if (path.Kind == "deck")
            grid.PaintLine(path.Points, path.WidthCm / 2, CellDeck);
    for (const CampusGround& ground : plan.Grounds)
        if (ground.Surface == CampusSurface::Paved && !ground.InsideId.empty())
            grid.PaintOutline(ground.Outline, 0, CellDeck);
    for (const CampusBuilding& building : plan.Buildings)
        if (!building.OverId.empty())
            for (const CampusWing& wing : building.Wings)
                grid.PaintOutline(wing.Outline, GridApronCm, CellDeck);
    for (std::int32_t cell = 0; cell < grid.Width() * grid.Height(); ++cell)
        if (grid.Has(cell, CellDeck))
            grid.Clear(cell, CellHard);
    // Water that lies inside an island or a court is still water.
    for (const CampusGround& ground : plan.Grounds)
        if (ground.Surface == CampusSurface::Water && !ground.InsideId.empty())
            grid.PaintOutline(ground.Outline, 0, CellHard);
    for (const CampusBuilding& building : plan.Buildings)
        for (const CampusWing& wing : building.Wings)
            if (!wing.IsArcade)
            {
                grid.PaintOutline(wing.Outline, 0, CellHard);
                grid.PaintOutline(wing.Outline, GridNearBuildingCm, CellNear);
            }
    for (const CampusGround& ground : plan.Grounds)
        if (ground.Surface == CampusSurface::Field)
        {
            grid.PaintOutline(ground.Outline, 0, CellHard);
            grid.PaintOutline(ground.Outline, GridNearFieldCm, CellNear);
        }
    for (const CampusTree& tree : plan.Trees)
        if (tree.IsLandmark)
            grid.PaintDisc(tree.Position, GridLandmarkBedCm, CellHard | CellNear);
    for (const CampusDevice& device : plan.Devices)
        if (device.Kind == "heart_spire")
            grid.PaintDisc(device.Position, device.RadiusCm, CellHard | CellNear);
}

void PaintPaving(CampusGrid& grid, const CampusPlan& plan)
{
    for (const CampusBuilding& building : plan.Buildings)
        for (const CampusWing& wing : building.Wings)
            if (wing.IsArcade || !building.OverId.empty())
                grid.PaintOutline(wing.Outline, building.OverId.empty() ? 60 : GridApronCm, CellPaved);
    for (const CampusGround& ground : plan.Grounds)
        if (ground.Surface == CampusSurface::Paved)
            grid.PaintOutline(ground.Outline, 0, CellPaved);
    for (const CampusPath& path : plan.Paths)
        grid.PaintLine(path.Points, path.WidthCm / 2, CellPaved);
}
} // namespace PerfectWorld::CampusInternal
