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
    Distant, // everything that lies on the ground of the middle and the far level, in one draw, without textures
    Count
};
constexpr int32 SlotCount = static_cast<int32>(ESlot::Count);

const TCHAR* SlotName(ESlot Slot);
/** sRGB. The flat colour of a slot when no material is installed for it. */
FColor SlotColour(ESlot Slot);
/** The material slot and the vertex colour (sRGB bytes) of a surface. */
ESlot SurfaceSlot(PerfectWorld::CityTileSurface Surface, FColor& OutColour);

/** What the ground material makes of a surface; it reads the number from the vertex alpha (Tools/Art/unreal/city_shaders.py). */
enum class EGround : uint8
{
    Soil = 0,
    Grass,
    MainRoad,
    Lane,
    Footpath,
    Concrete,
    Steel,
    Roof,
    Bank,
    Ballast,
    Kerb
};
EGround GroundOf(PerfectWorld::CityTileSurface Surface);

/** How a house is built. The facade material reads the number: bay widths, windows, balconies and wear follow from it. */
enum class EFacade : uint8
{
    Old = 0, // tall shuttered windows, thick walls
    Walkup,
    Flats,
    BareBrick,
    Works,
    Civic,
    Office
};
/** From type, storeys and seed only, so all levels of detail and the kit pieces agree. */
EFacade FacadeOf(const PerfectWorld::CityTileBuilding& House);
/** Shutters and open shops may stand along the ground floor of this wall. */
bool HasShops(const PerfectWorld::CityTileBuilding& House, bool bShoppingStreet);

struct FPlaster
{
    FColor Colour;
    ESlot Family = ESlot::PlasterPale;
};
/** A house's wall colour, from its stable style seed only. */
FPlaster PlasterOf(uint32 StyleSeed);

/** What a facade vertex carries besides its position. The facade material reads exactly these (Tools/Art/unreal/city_shaders.py). */
struct FFacadeUv
{
    FVector2f Along;  // metres from the wall's left end, metres above the ground floor
    FVector2f Limits; // no windows below X (a neighbour stands there), roof level (the parapet is above), both metres above the ground floor
    FVector2f House;  // seed 0..1, floor height in metres
    FVector2f Wall;   // wall length in metres, 2 * EFacade + (1 where shops may open)
};

/** The same four pairs on the ground, on roofs, bridges and water. */
struct FGroundUv
{
    FVector2f Place;  // metres in the tile
    FVector2f Street = FVector2f::ZeroVector; // metres right of the street's middle, half its width; 0 where there is no street
    FVector2f Line = FVector2f::ZeroVector;   // metres along the street, ELaneMark
    FVector2f Water = FVector2f(100.0f, 0.0f); // metres above the water that stands here (100: none); for water its depth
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
    /** What lies on the ground, by material: every slot its own (no ground material), five textured sections, or one for all. */
    enum class EGroundSlots : uint8
    {
        All,
        Textured,
        One
    };
    EGroundSlots GroundSlots = EGroundSlots::All;
    /** The tile's streets, for lane paint, wheel tracks and shops. Null: none of that. */
    const std::vector<PerfectWorld::CityTileStreet>* Streets = nullptr;
};

/** Never fails; an empty level gives no block. */
TArray<FMeshBlock> BuildMeshBlocks(const PerfectWorld::CityTileLevel& Level, const FMeshOptions& Options);

/**
 * Low land from the edge of the map to the horizon, so that the last tile does not end in the sea. Nothing is invented on it: bare ground in the
 * haze, a hand below the river. Under the mapped tiles it lies deep, where only a tile that is still loading can show it.
 * Positions are game centimetres. No block without tiles.
 */
FMeshBlock BuildHorizon(TConstArrayView<FTileKey> Tiles);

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
