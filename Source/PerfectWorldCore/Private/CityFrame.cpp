#include "CityFrame.h"

#include <array>
#include <cmath>
#include <cstddef>

namespace PerfectWorld::CityFrame
{
namespace
{
constexpr double CfRadians = 3.14159265358979323846 / 180.0;
constexpr double CfSemiMajorM = 6378137.0;
constexpr double CfFlattening = 1.0 / 298.257223563;
constexpr double CfN = CfFlattening / (2.0 - CfFlattening); // third flattening
constexpr double CfN2 = CfN * CfN, CfN3 = CfN2 * CfN, CfN4 = CfN3 * CfN;
constexpr double CfRectifyingM = CfSemiMajorM / (1.0 + CfN) * (1.0 + CfN2 / 4.0 + CfN4 / 64.0);
/** Krueger's series, to the fourth power of n: the first dropped term is far below a micrometre this near the central meridian. */
constexpr std::array<double, 4> CfForward{
    CfN / 2.0 - 2.0 * CfN2 / 3.0 + 5.0 * CfN3 / 16.0 + 41.0 * CfN4 / 180.0,
    13.0 * CfN2 / 48.0 - 3.0 * CfN3 / 5.0 + 557.0 * CfN4 / 1440.0,
    61.0 * CfN3 / 240.0 - 103.0 * CfN4 / 140.0,
    49561.0 * CfN4 / 161280.0};
constexpr std::array<double, 4> CfInverse{
    CfN / 2.0 - 2.0 * CfN2 / 3.0 + 37.0 * CfN3 / 96.0 - CfN4 / 360.0,
    CfN2 / 48.0 + CfN3 / 15.0 - 437.0 * CfN4 / 1440.0,
    17.0 * CfN3 / 480.0 - 37.0 * CfN4 / 840.0,
    4397.0 * CfN4 / 161280.0};

double CfEccentricity() noexcept
{
    return std::sqrt(CfFlattening * (2.0 - CfFlattening));
}

struct CfPlane
{
    double Xi = 0.0;  // northward
    double Eta = 0.0; // eastward
};

/** Metres from the equator and from the central meridian, over the rectifying radius. */
CfPlane CfFromGeo(GeoPoint point) noexcept
{
    const double e = CfEccentricity();
    const double s = std::sin(point.LatitudeDeg * CfRadians);
    const double lambda = (point.LongitudeDeg - ProjectionOrigin.LongitudeDeg) * CfRadians;
    const double t = std::sinh(std::atanh(s) - e * std::atanh(e * s));
    const double xi = std::atan2(t, std::cos(lambda));
    const double eta = std::asinh(std::sin(lambda) / std::hypot(t, std::cos(lambda)));
    CfPlane out{xi, eta};
    for (std::size_t i = 0; i < CfForward.size(); ++i)
    {
        const double k = 2.0 * static_cast<double>(i + 1);
        out.Xi += CfForward[i] * std::sin(k * xi) * std::cosh(k * eta);
        out.Eta += CfForward[i] * std::cos(k * xi) * std::sinh(k * eta);
    }
    return out;
}

double CfOriginXi() noexcept
{
    static const double xi = CfFromGeo(ProjectionOrigin).Xi;
    return xi;
}
} // namespace

ProjectedPoint Project(GeoPoint point) noexcept
{
    const CfPlane plane = CfFromGeo(point);
    return {CfRectifyingM * plane.Eta, CfRectifyingM * (plane.Xi - CfOriginXi())};
}

GeoPoint Unproject(ProjectedPoint point) noexcept
{
    const double xi = point.NorthM / CfRectifyingM + CfOriginXi();
    const double eta = point.EastM / CfRectifyingM;
    double xiSphere = xi;
    double etaSphere = eta;
    for (std::size_t i = 0; i < CfInverse.size(); ++i)
    {
        const double k = 2.0 * static_cast<double>(i + 1);
        xiSphere -= CfInverse[i] * std::sin(k * xi) * std::cosh(k * eta);
        etaSphere -= CfInverse[i] * std::cos(k * xi) * std::sinh(k * eta);
    }
    const double lambda = std::atan2(std::sinh(etaSphere), std::cos(xiSphere));
    const double isometric = std::asinh(std::sin(xiSphere) / std::hypot(std::sinh(etaSphere), std::cos(xiSphere)));
    // Each pass shrinks the error by the square of the eccentricity (about 1/150), so eight reach the last digit.
    const double e = CfEccentricity();
    double s = std::tanh(isometric);
    for (int pass = 0; pass < 8; ++pass)
    {
        s = std::tanh(isometric + e * std::atanh(e * s));
    }
    return {std::asin(s) / CfRadians, ProjectionOrigin.LongitudeDeg + lambda / CfRadians};
}

CityPoint ToCity(ProjectedPoint point) noexcept
{
    return {(point.EastM - GameOrigin.EastM) * 100.0, (GameOrigin.NorthM - point.NorthM) * 100.0};
}

ProjectedPoint FromCity(CityPoint point) noexcept
{
    return {GameOrigin.EastM + point.XCm / 100.0, GameOrigin.NorthM - point.YCm / 100.0};
}

CityPoint GeoToCity(GeoPoint point) noexcept
{
    return ToCity(Project(point));
}

GeoPoint CityToGeo(CityPoint point) noexcept
{
    return Unproject(FromCity(point));
}

bool IsInsideMap(GeoPoint point) noexcept
{
    return point.LatitudeDeg >= MapSouthWest.LatitudeDeg && point.LatitudeDeg <= MapNorthEast.LatitudeDeg &&
        point.LongitudeDeg >= MapSouthWest.LongitudeDeg && point.LongitudeDeg <= MapNorthEast.LongitudeDeg;
}

CityDirection DirectionOfBearing(double bearingDeg) noexcept
{
    const double bearing = bearingDeg * CfRadians;
    return {std::sin(bearing), -std::cos(bearing)};
}

double YawOfBearing(double bearingDeg) noexcept
{
    return std::remainder(bearingDeg - 90.0, 360.0);
}
} // namespace PerfectWorld::CityFrame
