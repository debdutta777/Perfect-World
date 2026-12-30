#pragma once

#include "CoreMinimal.h"
#include "CityTile.h"
#include "Components/InstancedStaticMeshComponent.h"
#include "PerfectWorldCityRings.h"
#include "UObject/StrongObjectPtr.h"

class AActor;
class UStaticMesh;
class USpotLightComponent;

/**
 * The near detail of the real city: kit pieces on the mapped houses and along the mapped streets, and real trees instead of balls.
 *
 *   worker thread   PlanDressing: every piece of one tile, from the built tile and its fixed seeds only (no UObject, no random source)
 *   game thread     FCityDressing::Update: the pieces round the viewer as instances, one component for each mesh, within a time budget
 *
 * It only adds pictures. Nothing here has collision, nothing changes what the map says, and houses of worship, closed land and cemeteries
 * get no piece at all. Pieces that are not installed are left out by the plan itself, so a part of the kit is enough.
 *
 * Walls carry their windows in the facade material (Tools/Art/unreal/city_shaders.py). Bay widths and heights follow the same formulas
 * from the same seed. What a single bay holds is a GPU hash that no CPU can repeat, so a piece is put only where it fits, or covers,
 * everything that bay may show.
 */
namespace PWCity
{
/** One row of the table in the .cpp for each. A tree has one kind; its three levels are chosen by distance. */
enum class EDress : uint8
{
    WindowBarred,
    LouvreDoor,
    BalconyIron,
    BalconyCast,
    BalconyMasonry,
    BalconySlab,
    VerandaLeft,
    VerandaMiddle,
    VerandaRight,
    ShutterA,
    ShutterB,
    Awning220,
    Awning260,
    Awning300,
    CanopyTin,
    DoorDouble,
    DoorSingle,
    SignBoard,
    Cornice,
    CorniceDentil,
    CorniceBracket,
    Ledge,
    Band,
    Coping,
    DrainPipe,
    DrainFoot,
    MeterBoard,
    Conduit,
    QuoinA,
    QuoinB,
    AcSplit,
    AcWindow,
    ClothSheet,
    ClothQuilt,
    ClothSmall,
    PotsA,
    PotsB,
    Scaffold,
    TankPlain,
    TankPoly,
    TankConcrete,
    TankSteel,
    StairRoom,
    Aerial,
    PolePower,
    PoleTransformer,
    LampPost,
    Wire,
    Bench,
    Bicycle,
    Sacks,
    VendorCart,
    VendorStall,
    TeaStall,
    HandCart,
    RainTree,
    Krishnachura,
    Banyan,
    CoconutPalm,
    Count
};
constexpr int32 DressCount = static_cast<int32>(EDress::Count);
constexpr int32 FirstTree = static_cast<int32>(EDress::RainTree);
constexpr int32 TreeLevels = 3;

/** How far a piece is shown. Small things end sooner. */
enum class EDressGroup : uint8
{
    Small,  // 55 m
    Street, // 110 m
    Tree,   // all of the near and the middle ring
    Count
};
constexpr int32 DressGroups = static_cast<int32>(EDressGroup::Count);

EDressGroup GroupOf(EDress Kind);
/** The kit piece, kit.<family>.<piece>. Level matters for trees only. */
FString DressPiece(EDress Kind, int32 Level = 0);

/** Which pieces this game has. Read by the worker, so it is filled once and then never changed. */
struct FDressingKit
{
    bool Has[DressCount] = {};
    bool operator[](const EDress Kind) const { return Has[static_cast<int32>(Kind)]; }
    bool HasTrees() const;
};
using FDressingKitPtr = TSharedPtr<const FDressingKit, ESPMode::ThreadSafe>;

struct FDressItem
{
    FQuat4f Turn = FQuat4f::Identity;
    FVector3f At = FVector3f::ZeroVector; // centimetres from the tile's north-west corner; Z as in the game
    FVector3f Scale = FVector3f::OneVector;
    EDress Kind = EDress::Count;
};

/** Everything on one tile, sorted by part (32 m), group and kind. */
struct FDressingPlan
{
    static constexpr int32 Side = 16;
    static constexpr int32 Cells = Side * Side;
    TArray<FDressItem> Items;
    /** Items of part C and group G: First[C * DressGroups + G] up to the next number. */
    TArray<int32> First;
    /** Pieces left out because a street, a house, a bridge or water is in the way. */
    int32 Refused = 0;

    TConstArrayView<FDressItem> In(int32 Cell, EDressGroup Group) const;
    int32 Num(EDressGroup Group) const;
    int32 Num(EDress Kind) const;
};
using FDressingPlanPtr = TSharedPtr<const FDressingPlan, ESPMode::ThreadSafe>;

/** The tile must still hold its near level. bStreets false: trees only, for the middle ring; the trees are the same either way. */
FDressingPlanPtr PlanDressing(const PerfectWorld::CityTile& Tile, const FDressingKit& Kit, bool bStreets);

struct FDressingStats
{
    int32 Instances = 0;
    int32 Trees = 0;
    int32 Components = 0; // with at least one instance: about one draw for each material of these meshes
    int32 Waiting = 0;    // parts still to be changed
    int32 LeftOut = 0;    // parts not shown because MaxInstances was reached
    double WorstMs = 0.0;
};

class FCityDressing
{
public:
    /** Pieces besides trees; the nearest come first. */
    static constexpr int32 MaxInstances = 16000;

    /** Finds and loads the pieces. Game thread. */
    explicit FCityDressing(bool bUseArt);
    ~FCityDressing();
    FCityDressing(const FCityDressing&) = delete;
    FCityDressing& operator=(const FCityDressing&) = delete;

    const FDressingKitPtr& GetKit() const { return Kit; }
    /** The tree meshes are installed: the streamer leaves its trunk boxes and crown balls out. */
    bool ReplacesTrees() const { return Kit->HasTrees(); }

    /** A tile shows a new level. Trees that stay the same are not touched. */
    void SetPlan(const FTileKey& Key, const FDressingPlanPtr& Plan);
    void DropTile(const FTileKey& Key);
    /** Once a frame, after the tiles. Uses at most about BudgetMs, but always finishes one part. Night 0..1 lights the nearest lamp posts. */
    void Update(AActor* Root, const FVector& Viewer, float Night = 0.0f, double BudgetMs = 0.5);
    /** Forgets everything; the components belong to the root actor and go with it. */
    void Shutdown();

    bool IsSettled() const { return Queue.IsEmpty() && !bReplan; }
    const FDressingStats& GetStats() const { return Stats; }

private:
    struct FLiveRun
    {
        int32 Mesh = INDEX_NONE;
        TArray<FPrimitiveInstanceId> Ids;
    };
    struct FLivePart
    {
        /** -1: not shown. For trees the level, for the others 0. */
        int8 Level = INDEX_NONE;
        TArray<FLiveRun> Runs;
    };
    struct FTileDressing
    {
        FDressingPlanPtr Plan;
        TArray<FLivePart> Parts; // Cells * DressGroups
    };
    struct FChange
    {
        FTileKey Key;
        int32 Part = 0;
        int8 Level = INDEX_NONE;
        double Order = 0.0;
    };

    static int32 MeshSlot(EDress Kind, int32 Level);
    void Replan(const FVector& Viewer);
    bool Apply(AActor& Root, const FChange& Change);
    void Hide(FLivePart& Part, bool bTree);
    UInstancedStaticMeshComponent* Component(AActor& Root, int32 Slot);
    void LightLamps(AActor& Root, const FVector& Viewer, float Night);

    /** Real lights for the posts nearest the viewer, without shadows; the rest only show their lit lens. */
    static constexpr int32 MaxLamps = 14;
    TWeakObjectPtr<USpotLightComponent> Lamps[MaxLamps];
    FVector LampsAt = FVector(1.0e12, 0.0, 0.0);
    float LampNight = 0.0f;
    static constexpr int32 Slots = FirstTree + (DressCount - FirstTree) * TreeLevels;
    FDressingKitPtr Kit;
    TStrongObjectPtr<UStaticMesh> Meshes[Slots];
    TWeakObjectPtr<UInstancedStaticMeshComponent> Components[Slots];
    TMap<FTileKey, FTileDressing> Tiles;
    TArray<FChange> Queue; // the most urgent last
    FVector PlannedAt = FVector::ZeroVector;
    bool bReplan = false;
    FDressingStats Stats;
};
} // namespace PWCity
