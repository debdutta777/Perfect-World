#pragma once

#include "CoreMinimal.h"
#include "CityTile.h"

/**
 * Which map tile is shown in which detail, and where a tile lies in the world. Plain functions with no world and no engine object, so that
 * the tests drive them directly. The numbers follow Docs/KOLKATA_CITY_PLAN.md section 5.2.
 *
 * One tile is 512 m. East is +X, south is +Y, and the packed tile already uses both, so a tile only has to be moved, never turned or mirrored.
 */
namespace PWCity
{
constexpr double TileCm = PerfectWorld::CityFrameConstants::TileMetres * 100.0;
constexpr double CellCm = TileCm / PerfectWorld::CityTileCollision::CellSide; // one 64 m collision part

/** Column counts from the west, row from the north. */
struct FTileKey
{
    int32 Column = 0;
    int32 Row = 0;
    bool operator==(const FTileKey&) const = default;
    friend uint32 GetTypeHash(const FTileKey& Key)
    {
        return HashCombineFast(::GetTypeHash(Key.Column), ::GetTypeHash(Key.Row));
    }
    FString ToString() const { return FString::Printf(TEXT("t%02d_%02d"), Column, Row); }
};

/** The order is the order of detail: a smaller value shows more. */
enum class ERing : uint8
{
    Near,
    Middle,
    Far,
    None
};

const TCHAR* RingName(ERing Ring);
PerfectWorld::CityTileDetail RingDetail(ERing Ring);

/**
 * Distances from the viewer to the nearest point of a tile, or of a collision part. "Load" is where the ring begins on the way in, "Keep" where
 * it ends on the way out. The gap stops a walker on the line from making a tile change its level again and again.
 */
struct FRingPolicy
{
    double NearLoad = 38400.0;
    double NearKeep = 48000.0;
    double MiddleLoad = 120000.0;
    double MiddleKeep = 129600.0;
    double FarLoad = 600000.0;
    double FarKeep = 612800.0;
    double CollisionLoad = 19200.0;
    double CollisionKeep = 25600.0;
};

/** Game centimetres of the tile's north-west corner. */
FVector TileOrigin(const FTileKey& Key);
FBox2D TileBounds(const FTileKey& Key);
/** The tile a game position lies in; false outside the grid. */
bool TileAt(double X, double Y, FTileKey& Out);
/** The 64 m part (row * 8 + column) of a position inside the tile; positions outside are moved to its edge. */
int32 CellAt(const FTileKey& Key, double X, double Y);
FBox2D CellBounds(const FTileKey& Key, int32 Cell);

/** Level distance to a box, 0 inside. */
double DistanceTo(const FBox2D& Box, const FVector2D& Point);

/** The ring for this distance, given the ring the tile has now. */
ERing RingFor(double Distance, ERing Now, const FRingPolicy& Policy);
/** The same question for a collision part. */
bool WantsCollision(double Distance, bool bHasIt, const FRingPolicy& Policy);

struct FRingChange
{
    FTileKey Key;
    ERing Wanted = ERing::None;
    double Distance = 0.0;
};

/**
 * Every tile of Available whose ring differs from Now, most urgent first: a finer level before a coarser one, then the nearer tile,
 * then column and row, so the order never depends on a hash table. Tiles that must go come last. The distance is to the nearest of Viewers
 * (the camera and the player): the ground stays under a player whose camera is somewhere else.
 */
TArray<FRingChange> PlanRings(const TArray<FTileKey>& Available, const TMap<FTileKey, ERing>& Now, TConstArrayView<FVector2D> Viewers, const FRingPolicy& Policy);
} // namespace PWCity
