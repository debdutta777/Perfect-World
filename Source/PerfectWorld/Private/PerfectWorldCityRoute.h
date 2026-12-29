#pragma once

#ifdef WITH_ENGINE // defined by Unreal's build tool, which also needs its own macros here
#include "CoreMinimal.h"
#endif

#include "CityTile.h"

#include <cstdint>
#include <vector>

/**
 * Finds a way on foot through the built tiles for the acceptance walk and its tests, on the same collision data the player walks on.
 *
 * The street lines alone are not enough: where the map leads a street under a low ramp the line has a gap and people go round over open
 * ground. So this lays a 50 cm grid over ground and bridge decks and searches there. Development tool: about 100 MB and a second for four
 * tiles, on a worker thread. Standard C++ only, so that it can also be compiled and run without Unreal.
 */
namespace PWCity
{
struct FWalkPoint
{
    double X = 0.0; // game centimetres
    double Y = 0.0;
    double Z = 0.0;
    bool bDeck = false; // stands on a bridge
};

struct FWalkRoute
{
    bool bFound = false;
    /** Straight pieces between corners, each free for a walker 90 cm wide. */
    std::vector<FWalkPoint> Points;
    double LengthCm = 0.0;
    double DeckCm = 0.0;
    /** How far the end stays from the wanted point. */
    double MissCm = 0.0;

    /** The middle of the first stretch of at least this length on a bridge; -1 without one. */
    int MiddleOfFirstDeck(double MinLengthCm) const;
};

/** Tiles must form a small block; the grid spans all of them. */
FWalkRoute FindWalk(const std::vector<const PerfectWorld::CityTile*>& Tiles, double FromX, double FromY, double ToX, double ToY);
} // namespace PWCity
