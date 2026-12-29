#pragma once

#include "CoreMinimal.h"
#include "Chaos/Convex.h"
#include "Chaos/TriangleMeshImplicitObject.h"
#include "CityTile.h"
#include "PerfectWorldCityRings.h"
#include "StaticMeshResources.h"

/**
 * Turns one level of a built map tile into render buffers and collision shapes. Everything here runs on a worker thread: no UObject, no
 * world, no game-thread call. The streamer only has to hand the finished buffers to the engine.
 *
 * Axes: the core's tile and Unreal use the same three axes, so positions are copied as they are. The corner ORDER differs: the core winds
 * triangles so that (B - A) x (C - A) points outward, Unreal draws the opposite order as a front face, so two corners are swapped for drawing.
 * Chaos wants the core's order, so collision keeps it.
 */
namespace PWCity
{
/** One material each. The first four are plaster: with the facade material all houses use the first one and the vertex colour does the rest. */
enum class ESlot : uint8
{
    PlasterPale,
    PlasterWarm,
    PlasterCool,
    PlasterBrick,
    Roof,
    Earth,
    Grass,
    Road,
    Footpath,
    Concrete,
    Steel,
    Water,
    Count
};
constexpr int32 SlotCount = static_cast<int32>(ESlot::Count);

const TCHAR* SlotName(ESlot Slot);
/** sRGB. The flat colour of a slot when no material is installed for it. */
FColor SlotColour(ESlot Slot);
/** The material slot and the vertex colour (sRGB bytes) of a surface. */
ESlot SurfaceSlot(PerfectWorld::CityTileSurface Surface, FColor& OutColour);

struct FPlaster
{
    FColor Colour;
    ESlot Family = ESlot::PlasterPale;
};
/** A house's wall colour, from its stable style seed only. */
FPlaster PlasterOf(uint32 StyleSeed);

/** What a facade vertex carries besides its position. The facade material reads exactly these (Tools/Art/unreal/bake_city.py). */
struct FFacadeUv
{
    FVector2f Along;  // metres from the wall's left end, metres above the ground floor
    FVector2f Limits; // no windows below X (a neighbour stands there), wall top, both metres above the ground floor
    FVector2f House;  // seed 0..1, floor height in metres
    FVector2f Wall;   // wall length in metres, 1 for a place with a street front below (shops)
};

struct FMeshBlock
{
    TUniquePtr<FStaticMeshRenderData> Data;
    TArray<ESlot> Slots; // one per section, in order
    FBox Bounds = FBox(ForceInit); // from the tile's north-west corner
    int32 Vertices = 0;
    int32 Triangles = 0;
    int64 Bytes = 0;
};

struct FMeshOptions
{
    /** The facade material is installed: one plaster section instead of four. */
    bool bFacadeMaterial = true;
    /** Blocks along one side of the tile. The near level uses 2 (256 m blocks, for culling), the others 1. */
    int32 BlocksPerSide = 1;
};

/** Never fails; an empty level gives no block. */
TArray<FMeshBlock> BuildMeshBlocks(const PerfectWorld::CityTileLevel& Level, const FMeshOptions& Options);

/** Collision of one 64 m part, from the corner of that part (Z as in the game). */
struct FCellShapes
{
    Chaos::FTriangleMeshImplicitObjectPtr Ground;
    TArray<Chaos::FConvexPtr> Solids;
    FBox Bounds = FBox(ForceInit);
    int32 Triangles = 0;
    /** Solids that were flat or that Chaos could not close. */
    int32 Refused = 0;
};

/** Cooks one part. The near level holds the ground triangles. */
FCellShapes CookCell(const PerfectWorld::CityTile& Tile, int32 Cell);

/** The ground or water sheet at a point given from the tile's corner. Triangles are searched from First to Last (indices of triangles). */
struct FSheetHit
{
    bool bHit = false;
    double Z = 0.0;
    PerfectWorld::CityTileSurface Surface = PerfectWorld::CityTileSurface::Open;
};
FSheetHit SheetAt(const PerfectWorld::CityTileMesh& Mesh, uint32 First, uint32 Last, double X, double Y);
} // namespace PWCity
