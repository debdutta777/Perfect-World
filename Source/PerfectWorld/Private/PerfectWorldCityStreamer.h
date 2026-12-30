#pragma once

#include "CoreMinimal.h"
#include "PerfectWorldCityDressing.h"
#include "PerfectWorldCityGeometry.h"
#include "PerfectWorldCityMap.h"
#include "PerfectWorldCityRings.h"
#include "Tasks/Task.h"
#include "UObject/StrongObjectPtr.h"

#include <atomic>

class AActor;
class UMaterialInterface;
class UPWCityCollisionComponent;
class UStaticMesh;
class UPrimitiveComponent;
class UWorld;

/**
 * Streams the real city round the viewer (Docs/KOLKATA_CITY_PLAN.md sections 4 and 5).
 *
 *   worker thread   read packed tiles, build the walkable tile, fill the render buffers, cook the collision of all 64 parts
 *   game thread     hand finished blocks and collision parts to the engine, one at a time, until the frame's budget is used
 *
 * A few worker jobs run side by side (WorkerJobs), nearest tile first, and their results are taken one after the other. Moving needs only one;
 * the first load of hundreds of far tiles needs more. Waiting for ground under the player waits for one job only.
 * A tile changes its level in one step: the new blocks are prepared first, over several frames, then all are shown and the old ones removed.
 */
namespace PWCity
{
using FPackPtr = TSharedPtr<const PerfectWorld::CityPackTile, ESPMode::ThreadSafe>;

struct FMarker
{
    PerfectWorld::CityPackPointKind Kind = PerfectWorld::CityPackPointKind::Locality;
    FVector At = FVector::ZeroVector; // game position; Z is 0, not the ground
    FString Name;
};

struct FStreamStats
{
    int32 Jobs = 0;
    int32 FailedTiles = 0;
    double LastJobMs = 0.0;
    double WorstJobMs = 0.0;
    double WorstPublishMs = 0.0; // the longest use of the game thread in one frame
    double TotalPublishMs = 0.0;
    int32 PublishFrames = 0;
    int32 OverBudgetFrames = 0;
    int32 ForcedWaits = 0; // the game thread had to wait for ground under the player
    int32 SolidsRefused = 0;
    int32 LiveTiles = 0;
    int32 LiveMeshes = 0;
    int32 LiveCells = 0;
    int64 Vertices = 0;
    int64 Triangles = 0;
    int64 MeshBytes = 0;
};

struct FStreamerSettings
{
    FString TileFolder;
    FString GateFile;
    FRingPolicy Policy;
    double PublishBudgetMs = 1.5;
    int32 WorkerJobs = 3;
    /** False: flat colours only, whatever is installed (tests). */
    bool bUseArt = true;
    /** Bare land from the edge of the map to the horizon. The played game wants it, tests count meshes without it. */
    bool bHorizon = false;
};

/** <project>/KolkataGeo/tiles and the Gate file of the content tree, in the editor and in a package. */
FStreamerSettings DefaultSettings();
/**
 * The same for the played game: the larger set of tiles with the far bank, <project>/KolkataGeo/river_core, when it is there, and the horizon.
 * -PWCityTiles=<folder> names another set.
 */
FStreamerSettings PlaySettings();

class FCityStreamer
{
public:
    FCityStreamer(UWorld& InWorld, const FStreamerSettings& InSettings);
    ~FCityStreamer();
    FCityStreamer(const FCityStreamer&) = delete;
    FCityStreamer& operator=(const FCityStreamer&) = delete;

    /** Once a frame. Viewer chooses the rings; Feet (the player) chooses the collision, so a flying camera does not take the ground away. */
    void Tick(const FVector& Viewer, const FVector& Feet);
    /** Waits for the worker and removes everything. Safe to call again. */
    void Shutdown();

    /** Ground under this point is solid now. If the tile is not ready the caller waits. False where the map has no tile. */
    bool EnsureCollisionAt(const FVector& Point);

    bool HasTiles() const { return !Available.IsEmpty(); }
    const TArray<FTileKey>& GetAvailable() const { return Available; }
    /** Every tile in range shows its wanted level, the collision round the player is live and the worker is idle. */
    bool IsSettled(const FVector& Viewer, const FVector& Feet) const;
    ERing ShownRing(const FTileKey& Key) const;
    bool IsCellLive(const FVector& Point) const;

    /** Ground and water of the near level at a game position; no hit while the near level is not loaded. */
    FSheetHit GroundAt(double X, double Y) const;
    FSheetHit WaterAt(double X, double Y) const;

    void ForEachStreetTile(TFunctionRef<void(const FTileKey&, const std::vector<PerfectWorld::CityTileStreet>&)> Visit) const;
    /** The minimap's sheets of the near tiles. */
    void ForEachMapSheet(TFunctionRef<void(const FTileKey&, const FMapSheet&)> Visit) const;
    const TArray<FMarker>& GetMarkers() const { return Markers; }
    const FStreamStats& GetStats() const { return Stats; }
    void ResetTimings();
    AActor* GetActor() const { return Root.Get(); }
    /** Kit pieces on houses and streets, and the trees. Null without the art. */
    const FCityDressing* GetDressing() const { return Dressing.Get(); }

private:
    struct FJob;
    struct FJobResult;
    struct FTileRecord;
    using FResultPtr = TSharedPtr<FJobResult, ESPMode::ThreadSafe>;

    static FResultPtr RunJob(const FJob& Job);

    FJob MakeJob(const FTileKey& Key, ERing Ring) const;
    void LaunchNext(const FVector& Viewer, const FVector& Feet);
    void Accept(const FResultPtr& Result);
    /** Takes the first finished job, or with Wanted waits for the job of that tile. False: nothing was taken. */
    bool AcceptFinished(const FTileKey* Wanted = nullptr);
    bool IsRunning(const FTileKey& Key) const;
    /** One piece of work for the game thread; false when there is none. */
    bool PublishOne(const FVector& Feet);
    bool PublishCell(FTileRecord& Tile, int32 Cell);
    bool PublishBlock();
    /** Buffers to the engine; the result is not shown yet. */
    UStaticMesh* MakeMesh(FMeshBlock& Block, AActor& Actor) const;
    void AddHorizon();
    void DropCell(FTileRecord& Tile, int32 Cell);
    void DropMeshes(TArray<TWeakObjectPtr<UPrimitiveComponent>>& Meshes);
    void DropTile(const FTileKey& Key);
    void AddTrees(const FJobResult& Result, TArray<TWeakObjectPtr<UPrimitiveComponent>>& Out);
    void ResolveMaterials();
    AActor* EnsureActor();
    void CountLive();

    TWeakObjectPtr<UWorld> World;
    TWeakObjectPtr<AActor> Root;
    FStreamerSettings Settings;
    TArray<FTileKey> Available;
    TSharedPtr<const std::vector<PerfectWorld::CityTileGatePlot>, ESPMode::ThreadSafe> Gates;
    TMap<FTileKey, FPackPtr> Packs;
    TMap<FTileKey, TUniquePtr<FTileRecord>> Tiles;
    TArray<FMarker> Markers;
    TSet<FTileKey> MarkedTiles;
    TStrongObjectPtr<UMaterialInterface> Paint[SlotCount];
    bool bFacadeMaterial = false;
    bool bGroundMaterial = false;
    bool bHorizonDone = false;
    TUniquePtr<FCityDressing> Dressing;

    struct FRun
    {
        FTileKey Key;
        UE::Tasks::TTask<FResultPtr> Task;
    };
    TArray<FRun> Running; // in the order of their start
    TSharedRef<std::atomic<bool>, ESPMode::ThreadSafe> Cancel;
    /** Finished on the worker, being handed over. At most one. */
    FResultPtr Pending;
    int32 NextBlock = 0;
    TArray<TWeakObjectPtr<UPrimitiveComponent>> Prepared;

    FStreamStats Stats;
    double NextPlanSeconds = 0.0;
    bool bShutDown = false;
};
} // namespace PWCity
