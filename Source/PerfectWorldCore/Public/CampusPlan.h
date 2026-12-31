#pragma once

#include "ContentRegistry.h"
#include "SchoolDirectory.h"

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
 * School grounds (Docs/SCHOOLS.md section 7). One `campus_layout` record per school says, in whole
 * metres, where the architect put the buildings, grounds, main paths and special trees.
 * BuildCampusPlan turns it into exact centimetres: rotated outlines, doors with their ramps, rooms
 * by floor, lifts, stairs and toilets, step-free links from every door and ground to the main paths,
 * and every tree. CheckCampusPlan then judges the finished plan on its own, without trusting the builder.
 *
 * Axes: X is east and Y is north, both from the site's south-west corner. Turns are counter-clockwise
 * degrees in steps of 15. Everything is integer arithmetic, so a record gives the same plan on every
 * machine. The Unreal side builds from the plan and adds no layout of its own.
 */
struct CampusPoint
{
    std::int32_t X = 0;
    std::int32_t Y = 0;
    friend bool operator==(const CampusPoint&, const CampusPoint&) = default;
};

/** A convex outline, counter-clockwise. */
using CampusOutline = std::vector<CampusPoint>;

struct CampusGate
{
    std::string Id;
    /** "main" (exactly one), "pod" (school pods and bikes) or "side". */
    std::string Role;
    CampusPoint Position;
    /** Out of the site, scaled to 1000. */
    CampusPoint Outward;
    std::int32_t WidthCm = 0;
    friend bool operator==(const CampusGate&, const CampusGate&) = default;
};

/** One straight wing of a building. An arcade is open at ground level: people walk through under the upper floors. */
struct CampusWing
{
    CampusOutline Outline;
    std::int32_t LengthCm = 0;
    std::int32_t DepthCm = 0;
    /** The direction of the wing's length. */
    std::int32_t TurnDegrees = 0;
    CampusPoint Centre;
    bool IsArcade = false;
    friend bool operator==(const CampusWing&, const CampusWing&) = default;
};

struct CampusDoor
{
    /** On the wall, at the middle of the opening. */
    CampusPoint Position;
    /** Away from the wall, scaled to 1000. */
    CampusPoint Outward;
    /** The level landing in front of the door, where the step-free route arrives. */
    CampusPoint Landing;
    std::int32_t WidthCm = 0;
    /** How far the floor stands above the ground, and the length of the 1 in 12 ramp beside the steps. */
    std::int32_t FloorAboveGroundCm = 0;
    std::int32_t RampLengthCm = 0;
    friend bool operator==(const CampusDoor&, const CampusDoor&) = default;
};

struct CampusRooms
{
    std::string Use;
    std::int32_t Floor = 0;
    std::int32_t Count = 0;
    friend bool operator==(const CampusRooms&, const CampusRooms&) = default;
};

struct CampusBuilding
{
    std::string Id;
    std::string Name;
    /** One tall room instead of storeys. */
    bool IsHall = false;
    std::int32_t Floors = 0;
    std::int32_t HeightCm = 0;
    std::vector<CampusWing> Wings;
    std::vector<CampusDoor> Doors;
    std::vector<CampusRooms> Rooms;
    /** Rail-guarded lift discs, the step-free way between floors. The stairs are the way out when the discs rest. */
    std::int32_t LiftDiscs = 0;
    std::int32_t Stairs = 0;
    /** Toilet groups on each floor, each with a step-free cubicle. */
    std::int32_t ToiletGroupsPerFloor = 0;
    /** The water this building floats over, or empty. A floating building has its own deck all round. */
    std::string OverId;
    friend bool operator==(const CampusBuilding&, const CampusBuilding&) = default;
};

enum class CampusSurface : std::uint8_t
{
    /** Walked on by everyone. */
    Paved,
    /** Grass and beds; paths may cross. */
    Soft,
    /** Kept clear for play; paths go round. */
    Field,
    Water
};

enum class CampusShape : std::uint8_t { Rect, Oval, Stadium };

struct CampusGround
{
    std::string Id;
    std::string Use;
    CampusSurface Surface = CampusSurface::Soft;
    CampusShape Shape = CampusShape::Rect;
    CampusPoint Centre;
    std::int32_t WidthCm = 0;
    std::int32_t DepthCm = 0;
    std::int32_t TurnDegrees = 0;
    CampusOutline Outline;
    /** The ground this one lies in (the football ground in the running track, an island in a lake), or empty. */
    std::string InsideId;
    friend bool operator==(const CampusGround&, const CampusGround&) = default;
};

struct CampusPath
{
    std::string Id;
    /** "avenue" (tree-lined), "road" (pods), "walk", "deck" (may cross water) or "link" (made by the builder). */
    std::string Kind;
    std::int32_t WidthCm = 0;
    std::vector<CampusPoint> Points;
    friend bool operator==(const CampusPath&, const CampusPath&) = default;
};

/** Shared magitech that belongs to the campus rather than to one room (Docs/SCHOOLS_2042_LOOK.md). */
struct CampusDevice
{
    std::string Id;
    /** "heart_spire", "rain_veil", "floating_bridge" or "canopy". */
    std::string Kind;
    /** The spire's middle, or the middle of the canopy or bridge. */
    CampusPoint Position;
    /** The spire's glass shaft with its kerb. */
    std::int32_t RadiusCm = 0;
    /** What a rain veil keeps dry. */
    std::string GroundId;
    /** What a floating bridge joins, its two ends, and the floor it leaves from (0 is the ground floor). */
    std::string FromId;
    std::string ToId;
    CampusPoint From;
    CampusPoint To;
    std::int32_t Floor = 0;
    /** The edge of a canopy roof; people, trees and lower buildings stand under it. */
    CampusOutline Outline;
    friend bool operator==(const CampusDevice&, const CampusDevice&) = default;
};

struct CampusTree
{
    CampusPoint Position;
    std::string Species;
    std::int32_t CanopyRadiusCm = 0;
    std::int32_t HeightCm = 0;
    /** The great tree people know the school by; it stands in its own raised bed. */
    bool IsLandmark = false;
    friend bool operator==(const CampusTree&, const CampusTree&) = default;
};

struct CampusPlan
{
    std::string Id;
    std::string InstitutionId;
    std::string Name;
    /** The kind of plan, not its materials: how a school looks is Docs/SCHOOLS_2042_LOOK.md. */
    std::string Style;
    /** The plan's one idea, in a sentence. */
    std::string Idea;
    /** "public" 8 to 12 hectares, "private" 12 to 20, "elite" 20 to 30. */
    std::string SizeClass;
    /** Convex or not, counter-clockwise. */
    std::vector<CampusPoint> Boundary;
    std::int64_t AreaSquareMetres = 0;
    std::vector<CampusGate> Gates;
    std::vector<CampusBuilding> Buildings;
    std::vector<CampusGround> Grounds;
    std::vector<CampusPath> Paths;
    std::vector<CampusTree> Trees;
    std::vector<CampusDevice> Devices;

    [[nodiscard]] PERFECTWORLDCORE_API std::int32_t CountRooms(std::string_view use) const noexcept;
    [[nodiscard]] PERFECTWORLDCORE_API const CampusGround* FindGround(std::string_view use) const noexcept;
    [[nodiscard]] PERFECTWORLDCORE_API const CampusDevice* FindDevice(std::string_view kind) const noexcept;
    friend bool operator==(const CampusPlan&, const CampusPlan&) = default;
};

struct CampusPlanResult
{
    CampusPlan Plan;
    /** Everything wrong with the record or the finished plan; the plan is still filled as far as possible, for the drawing tool. */
    std::vector<std::string> Problems;
    [[nodiscard]] bool Ok() const noexcept { return Problems.empty(); }
};

/** The practice arena (room use `practice_hall`) is this building in every school, to the centimetre: the same practice for everyone. */
constexpr std::int32_t CampusPracticeHallLengthCm = 5400;
constexpr std::int32_t CampusPracticeHallDepthCm = 3400;
/** Outer size of a 400 metre running track with eight lanes. */
constexpr std::int32_t CampusTrackLengthCm = 17700;
constexpr std::int32_t CampusTrackDepthCm = 9300;

/** Every room use and every ground use a campus must have (Docs/SCHOOLS.md section 7). */
[[nodiscard]] PERFECTWORLDCORE_API const std::vector<std::string_view>& CampusRequiredRooms();
[[nodiscard]] PERFECTWORLDCORE_API const std::vector<std::string_view>& CampusRequiredGrounds();

/** Builds the plan of one campus_layout record and checks it. */
[[nodiscard]] PERFECTWORLDCORE_API CampusPlanResult BuildCampusPlan(const ContentRecord& layout);
/** Finds the school's layout and builds it, with the rules that need the school (enough classrooms, the right size). */
[[nodiscard]] PERFECTWORLDCORE_API CampusPlanResult BuildSchoolCampus(const ContentDb& content, const SchoolProfile& school);

/**
 * The same plan without judging it, many times faster: for drawing it on a screen while the player waits. The judging is
 * done for every school by the content tests. Problems then holds only what stopped the builder.
 */
[[nodiscard]] PERFECTWORLDCORE_API CampusPlanResult DraftSchoolCampus(const ContentDb& content, const SchoolProfile& school);

/**
 * Every rule a finished plan must meet: size, closed boundary, gates on it, nothing outside, no overlaps, every
 * facility and shared magitech, no path through a wall or field, lift discs and ramps, and a step-free way from the main gate to every
 * door, gate and ground.
 */
[[nodiscard]] PERFECTWORLDCORE_API std::vector<std::string> CheckCampusPlan(const CampusPlan& plan);
[[nodiscard]] PERFECTWORLDCORE_API std::vector<std::string> CheckCampusForSchool(const CampusPlan& plan, const SchoolProfile& school);

/** How alike two plans look, 0 to 100: buildings and grounds compared on a grid fitted to each site. For the tests. */
[[nodiscard]] PERFECTWORLDCORE_API std::int32_t CampusLikenessPercent(const CampusPlan& a, const CampusPlan& b);
} // namespace PerfectWorld
