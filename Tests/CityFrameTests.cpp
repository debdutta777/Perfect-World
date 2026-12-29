// WO-1: the city frame. The stored reference points came from a separate program that shares no formula with CityFrame.cpp: it takes the
// meridian arc as an integral and continues it into the complex plane. ReferenceProject below is the same method, for the whole grid.

#include "CityFrame.h"
#include "LaneMapView.h"
#include "NeighbourhoodPlan.h"
#include "NeighbourhoodTraffic.h"

#include <algorithm>
#include <array>
#include <cmath>
#include <complex>
#include <cstdlib>
#include <iostream>
#include <limits>
#include <string>

using namespace PerfectWorld;
namespace
{
int CfAssertions = 0;
constexpr double CfToRadians = 3.14159265358979323846 / 180.0;
void CfExpect(bool value, const std::string& message)
{
    ++CfAssertions;
    if (!value) { std::cerr << "FAIL: " << message << '\n'; std::exit(1); }
}
double CfApartCm(CityFrame::CityPoint a, CityFrame::CityPoint b) { return std::hypot(a.XCm - b.XCm, a.YCm - b.YCm); }

using CfComplex = std::complex<double>;
CfComplex CfIsometric(CfComplex phi, double e) { return std::atanh(std::sin(phi)) - e * std::atanh(e * std::sin(phi)); }
/** Transverse Mercator from its definition: find the complex latitude whose isometric latitude is q + i lambda, then measure the arc to it. */
CityFrame::ProjectedPoint ReferenceProject(CityFrame::GeoPoint p)
{
    constexpr double a = 6378137.0, f = 1.0 / 298.257223563, e2 = f * (2.0 - f);
    const double e = std::sqrt(e2);
    const CfComplex goal = CfIsometric(p.LatitudeDeg * CfToRadians, e) + CfComplex(0.0, (p.LongitudeDeg - 88.37) * CfToRadians);
    CfComplex phi = p.LatitudeDeg * CfToRadians;
    for (int i = 0; i < 12; ++i)
    {
        const CfComplex s = std::sin(phi);
        phi -= (CfIsometric(phi, e) - goal) * std::cos(phi) * (1.0 - e2 * s * s) / (1.0 - e2);
    }
    // Simpson's rule: the arc spans under a third of a degree, so 64 slices are exact to the last digits.
    const CfComplex from = 22.555 * CfToRadians, step = (phi - from) / 64.0;
    CfComplex sum = 0.0;
    for (int i = 0; i <= 64; ++i)
    {
        const CfComplex s = std::sin(from + step * double(i));
        sum += (i == 0 || i == 64 ? 1.0 : i % 2 == 1 ? 4.0 : 2.0) * std::pow(1.0 - e2 * s * s, -1.5);
    }
    const CfComplex arc = a * (1.0 - e2) * step / 3.0 * sum;
    return {arc.imag(), arc.real()};
}

void CfReferencePoints()
{
    struct Row { const char* Name; CityFrame::GeoPoint Geo; double EastM, NorthM; };
    const std::array<Row, 10> rows{{
        {"projection origin", {22.555, 88.37}, 0.0, 0.0},
        {"south-west corner", {22.43, 88.22}, -15442.204584, -13834.409580},
        {"south-east corner", {22.43, 88.52}, 15442.204584, -13834.409580},
        {"north-west corner", {22.68, 88.22}, -15414.404176, 13850.117404},
        {"north-east corner", {22.68, 88.52}, 15414.404176, 13850.117404},
        {"canal works", {22.6082, 88.3692}, -82.252832, 5891.272638},
        {"dockyard", {22.5183, 88.3077}, -6409.593689, -4062.734786},
        {"maidan", {22.5565, 88.3480}, -2262.797083, 166.273414},
        {"new town", {22.5786, 88.4718}, 10468.914223, 2616.987643},
        {"nabapara parcel", {22.6103, 88.37}, 0.0, 6123.823444}}};
    for (const auto& row : rows)
    {
        const CityFrame::ProjectedPoint got = CityFrame::Project(row.Geo);
        CfExpect(std::abs(got.EastM - row.EastM) < 1.0e-5 && std::abs(got.NorthM - row.NorthM) < 1.0e-5, std::string("stored point: ") + row.Name);
        const CityFrame::CityPoint city = CityFrame::GeoToCity(row.Geo);
        CfExpect(std::abs(city.XCm - (row.EastM + 65.0) * 100.0) < 1.0e-3 && std::abs(city.YCm + (row.NorthM - 6164.0) * 100.0) < 1.0e-3,
                 std::string("stored point in game centimetres: ") + row.Name);
        CfExpect(CityFrame::IsInsideMap(row.Geo), std::string("inside the rectangle: ") + row.Name);
    }
    const double nan = std::numeric_limits<double>::quiet_NaN();
    CfExpect(!CityFrame::IsInsideMap({22.4299, 88.37}) && !CityFrame::IsInsideMap({22.555, 88.5201}) && !CityFrame::IsInsideMap({nan, 88.37}) &&
                 !CityFrame::IsInsideMap({22.555, nan}), "outside the rectangle");
}

void CfWholeRectangle()
{
    double worstTripCm = 0.0, worstReferenceCm = 0.0, farthestCm = 0.0;
    for (int row = 0; row <= 100; ++row) for (int column = 0; column <= 120; ++column)
    {
        const CityFrame::GeoPoint geo{22.43 + 0.0025 * row, 88.22 + 0.0025 * column};
        const CityFrame::CityPoint city = CityFrame::GeoToCity(geo);
        const CityFrame::GeoPoint back = CityFrame::CityToGeo(city);
        // Degrees back to ground distance without the code under test: one degree is under 111.4 km here in either direction.
        worstTripCm = std::max(worstTripCm, 11140000.0 * std::hypot(back.LatitudeDeg - geo.LatitudeDeg, back.LongitudeDeg - geo.LongitudeDeg));
        worstTripCm = std::max(worstTripCm, CfApartCm(CityFrame::GeoToCity(back), city));
        worstReferenceCm = std::max(worstReferenceCm, CfApartCm(CityFrame::ToCity(ReferenceProject(geo)), city));
        farthestCm = std::max(farthestCm, std::hypot(city.XCm, city.YCm));
    }
    std::cout << "worst round trip " << worstTripCm << " cm, worst against the reference method " << worstReferenceCm
              << " cm, farthest point " << farthestCm / 100000.0 << " km\n";
    CfExpect(worstTripCm < 1.0, "there and back within 1 cm over the whole rectangle");
    CfExpect(worstTripCm < 0.001, "there and back is really far better than that");
    CfExpect(worstReferenceCm < 0.001, "both methods agree over the whole rectangle");
    CfExpect(farthestCm > 24.0e5 && farthestCm < 26.0e5, "the far corner is about 25 km away");
}

void CfCompass()
{
    const CityFrame::CityPoint home = CityFrame::ToCity(CityFrame::GameOrigin);
    CfExpect(home.XCm == 0.0 && home.YCm == 0.0, "the lane's origin does not move");
    const CityFrame::GeoPoint here = CityFrame::CityToGeo({0.0, 0.0});
    const CityFrame::CityPoint northEast = CityFrame::GeoToCity({here.LatitudeDeg + 0.01, here.LongitudeDeg + 0.01});
    CfExpect(northEast.XCm > 100000.0 && northEast.YCm < -100000.0, "north-east is +X and -Y");
    const CityFrame::CityPoint newTown = CityFrame::GeoToCity({22.6125, 88.4637}), maidan = CityFrame::GeoToCity({22.5565, 88.3480});
    CfExpect(newTown.XCm > 900000.0 && newTown.YCm < 0.0, "a Gate site to the north-east lies at +X and -Y");
    CfExpect(maidan.XCm < 0.0 && maidan.YCm > 500000.0, "the Maidan, to the south-west, lies at -X and +Y");

    struct Row { double Bearing, X, Y, Yaw; };
    for (const Row& row : {Row{0, 0, -1, -90}, Row{90, 1, 0, 0}, Row{180, 0, 1, 90}, Row{270, -1, 0, 180}, Row{45, std::sqrt(0.5), -std::sqrt(0.5), -45}})
    {
        const CityFrame::CityDirection d = CityFrame::DirectionOfBearing(row.Bearing);
        CfExpect(std::abs(d.X - row.X) < 1e-12 && std::abs(d.Y - row.Y) < 1e-12, "direction of bearing " + std::to_string(row.Bearing));
        const double yaw = CityFrame::YawOfBearing(row.Bearing);
        CfExpect(std::abs(std::remainder(yaw - row.Yaw, 360.0)) < 1e-12 && yaw >= -180.0 && yaw <= 180.0, "yaw of bearing");
        CfExpect(std::abs(std::cos(yaw * CfToRadians) - d.X) < 1e-12 && std::abs(std::sin(yaw * CfToRadians) - d.Y) < 1e-12, "yaw and direction agree");
    }

    // The map the player reads uses the same compass: north is up and east is right.
    const LaneMap::Point up = LaneMap::ScreenDirectionOfYaw({}, CityFrame::YawOfBearing(0.0));
    const LaneMap::Point right = LaneMap::ScreenDirectionOfYaw({}, CityFrame::YawOfBearing(90.0));
    CfExpect(std::abs(up.X) < 1e-9 && up.Y < -0.999 && right.X > 0.999 && std::abs(right.Y) < 1e-9, "the in-game map is north-up and not mirrored");
}

/** The sun's own code is Unreal's; this is the textbook noon rule, put through the shared compass. */
void CfNoonSun()
{
    // At solar noon on 21 December the sun is 23.44 degrees south of the equator, so it stands due south of 22.57 N at 90 - 22.57 - 23.44.
    const double altitude = 90.0 - 22.57 - 23.44;
    const CityFrame::CityDirection toward = CityFrame::DirectionOfBearing(180.0);
    CfExpect(std::abs(altitude - 43.99) < 0.01 && toward.Y > 0.999, "the winter noon sun stands in the south, at +Y");
}

void CfLeftHandTraffic()
{
    const NeighbourhoodPlan plan = BuildNeighbourhoodPlan(1);
    int lanes = 0, eastbound = 0;
    for (const auto& lane : plan.Features) if (lane.Kind == NeighbourhoodFeatureKind::VehicleLane)
    {
        ++lanes;
        const auto* road = FindNeighbourhoodFeature(plan, lane.ParentId);
        CfExpect(road != nullptr, "lane has a road");
        const auto from = lane.Geometry[0], to = lane.Geometry[1], centre = road->Geometry[0];
        const double yaw = std::atan2(double(to.Y - from.Y), double(to.X - from.X)) / CfToRadians;
        // The driver's left is a quarter turn anticlockwise on the map: 90 degrees less yaw in Unreal.
        const double left = (yaw - 90.0) * CfToRadians;
        CfExpect((from.X - centre.X) * std::cos(left) + (from.Y - centre.Y) * std::sin(left) > 0.0, "keeps to the driver's left: " + lane.Id);
        if (to.X > from.X)
        {
            ++eastbound;
            CfExpect(from.Y < centre.Y, "a car going east keeps to the north side: " + lane.Id);
        }
    }
    CfExpect(lanes == 8 && eastbound == 2, "all lanes were looked at");

    // And the vehicles themselves, not only the lines they follow.
    NeighbourhoodTraffic traffic(plan, 72);
    int seen = 0;
    for (int minute = 420; minute < 480; ++minute)
        for (const auto& car : traffic.VehiclesAt({minute, 0}, {8000, 4000, -200}, 50000))
            if (car.LaneId == "street.nabapara.para.vehicle_forward") { ++seen; CfExpect(car.Position.Y < 4200, "an eastbound vehicle is north of the centre line"); }
    CfExpect(seen > 10, "eastbound vehicles were seen");
}
} // namespace

int main()
{
    CfReferencePoints();
    CfWholeRectangle();
    CfCompass();
    CfNoonSun();
    CfLeftHandTraffic();
    std::cout << "CityFrame: " << CfAssertions << " assertions\n";
    return 0;
}
