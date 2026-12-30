#pragma once

#include "CoreMinimal.h"
#include "CityTile.h"

/**
 * The city on the minimap: the ground, water and houses of one near tile seen from above, as flat coloured triangles. Made on the worker from
 * the simpler middle level, then only read. It holds no rule and no name; the lane keeps its own map.
 */
namespace PWCity
{
enum class EMapRole : uint8
{
    Open,
    Green,
    Water,
    Road,
    Footpath,
    Rail,
    House,
    Bridge,
    Count
};

/** One 64 m part. */
struct FMapPart
{
    TArray<FVector2f> Points; // centimetres from the tile's north-west corner
    TArray<EMapRole> Roles;   // one per point
    TArray<uint32> Ground;    // three per triangle: what lies on the ground
    TArray<uint32> Above;     // houses, then bridges
    FBox2f Bounds = FBox2f(ForceInit);
};

struct FMapSheet
{
    FMapPart Parts[PerfectWorld::CityTileCollision::Cells];
    int32 Triangles = 0;
};
using FMapSheetPtr = TSharedPtr<const FMapSheet, ESPMode::ThreadSafe>;

/** The tile must still hold its middle level. */
FMapSheetPtr BuildMapSheet(const PerfectWorld::CityTile& Tile);
} // namespace PWCity
