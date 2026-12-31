#include "Misc/AutomationTest.h"

#if WITH_DEV_AUTOMATION_TESTS && !UE_BUILD_SHIPPING

#include "CityFrame.h"
#include "Components/InstancedStaticMeshComponent.h"
#include "Engine/World.h"
#include "GameFramework/Actor.h"
#include "HAL/FileManager.h"
#include "HAL/PlatformProcess.h"
#include "Misc/FileHelper.h"
#include "Misc/Paths.h"
#include "PerfectWorldCityCollision.h"
#include "PerfectWorldCityGeometry.h"
#include "PerfectWorldCityRoute.h"
#include "PerfectWorldCityStreamer.h"
#include "PerfectWorldCityStreets.h"
#include "PerfectWorldCitySubsystem.h"
#include "PerfectWorldNeighbourhoodStreetsTestSupport.h"

// The city's Unreal side: rings, coordinates, buffers, cooked collision, streaming in a throw-away world, clean unload, and the way out of
// Nabapara. The portable tile itself is tested by CTest (CityTileTests, CityTileWalkTests). These tests read the staged map tiles of the project.

namespace PWCityTest
{
using namespace PWCity;

constexpr EAutomationTestFlags Flags = EAutomationTestFlags::EditorContext | EAutomationTestFlags::ProductFilter;
const FTileKey ExitTile{30, 15};

struct FWorld
{
    UWorld* World = UWorld::CreateWorld(EWorldType::Game, false);
    FWorld() = default;
    ~FWorld()
    {
        if (World != nullptr)
        {
            World->DestroyWorld(false);
        }
    }
    FWorld(const FWorld&) = delete;
    FWorld& operator=(const FWorld&) = delete;
};

FStreamerSettings Plain()
{
    FStreamerSettings Settings = DefaultSettings();
    Settings.bUseArt = false;
    return Settings;
}

/** Runs the streamer as frames would, until it has nothing left to do. */
bool Settle(FCityStreamer& Streamer, const FVector& Viewer, const FVector& Feet, const double Seconds = 60.0)
{
    const double End = FPlatformTime::Seconds() + Seconds;
    while (FPlatformTime::Seconds() < End)
    {
        Streamer.Tick(Viewer, Feet);
        if (Streamer.IsSettled(Viewer, Feet))
        {
            return true;
        }
        FPlatformProcess::Sleep(0.002f);
    }
    return false;
}

/** The committed tiles, built once by the core. */
struct FBuiltCity
{
    TMap<FTileKey, PerfectWorld::CityPackTile> Packs;
    std::vector<PerfectWorld::CityTile> Tiles;
    FString Error;

    const PerfectWorld::CityTile* Find(const FTileKey& Key) const
    {
        for (const PerfectWorld::CityTile& Tile : Tiles)
        {
            if (Tile.Column == Key.Column && Tile.Row == Key.Row)
            {
                return &Tile;
            }
        }
        return nullptr;
    }
};

const FBuiltCity& Built()
{
    static const TUniquePtr<FBuiltCity> City = []
    {
        TUniquePtr<FBuiltCity> Out = MakeUnique<FBuiltCity>();
        const FString Folder = DefaultSettings().TileFolder;
        TArray<FString> Files;
        IFileManager::Get().FindFiles(Files, *(Folder / TEXT("*.pwtile")), true, false);
        for (const FString& File : Files)
        {
            TArray<uint8> Bytes;
            FFileHelper::LoadFileToArray(Bytes, *(Folder / File));
            PerfectWorld::CityPackReadResult Read = PerfectWorld::ReadCityPackTile(Bytes.GetData(), static_cast<std::size_t>(Bytes.Num()));
            if (Read.Tile)
            {
                const FTileKey Key{Read.Tile->Column, Read.Tile->Row};
                Out->Packs.Add(Key, MoveTemp(*Read.Tile));
            }
            else
            {
                Out->Error += File + TEXT(": ") + UTF8_TO_TCHAR(Read.Error.c_str());
            }
        }
        for (const auto& Pack : Out->Packs)
        {
            PerfectWorld::CityTileInput Input;
            for (int32 I = 0; I < 9; ++I)
            {
                Input.Around[static_cast<std::size_t>(I)] = Out->Packs.Find(FTileKey{Pack.Key.Column + I % 3 - 1, Pack.Key.Row + I / 3 - 1});
            }
            PerfectWorld::CityTileResult Result = PerfectWorld::BuildCityTile(Input);
            if (Result.Ok)
            {
                Out->Tiles.push_back(MoveTemp(Result.Tile));
            }
            else
            {
                Out->Error += UTF8_TO_TCHAR(Result.Error.c_str());
            }
        }
        return Out;
    }();
    return *City;
}
} // namespace PWCityTest

IMPLEMENT_SIMPLE_AUTOMATION_TEST(FPWCityRingsTest, "PerfectWorld.City.Rings", PWCityTest::Flags)
bool FPWCityRingsTest::RunTest(const FString&)
{
    using namespace PWCity;
    const FRingPolicy Policy;
    TestTrue(TEXT("every ring keeps longer than it loads"), Policy.NearKeep > Policy.NearLoad && Policy.MiddleKeep > Policy.MiddleLoad && Policy.FarKeep > Policy.FarLoad &&
                                                                 Policy.CollisionKeep > Policy.CollisionLoad);
    TestTrue(TEXT("collision ends well inside the near ring"), Policy.CollisionKeep < Policy.NearLoad);
    for (const ERing Now : {ERing::Near, ERing::Middle, ERing::Far, ERing::None})
    {
        TestTrue(TEXT("inside the tile is near, whatever it was"), RingFor(0.0, Now, Policy) == ERing::Near);
        TestTrue(TEXT("out of range is gone, whatever it was"), RingFor(Policy.FarKeep + 1.0, Now, Policy) == ERing::None);
        TestTrue(TEXT("the middle of a band has one answer"), RingFor(80000.0, Now, Policy) == ERing::Middle && RingFor(300000.0, Now, Policy) == ERing::Far);
    }
    TestTrue(TEXT("near keeps in the gap"), RingFor(Policy.NearLoad + 1.0, ERing::Near, Policy) == ERing::Near);
    TestTrue(TEXT("middle does not become near in the gap"), RingFor(Policy.NearLoad + 1.0, ERing::Middle, Policy) == ERing::Middle);
    TestTrue(TEXT("a near tile that jumps to the middle gap keeps middle"), RingFor(Policy.MiddleLoad + 1.0, ERing::Near, Policy) == ERing::Middle);
    TestTrue(TEXT("a far tile does not become middle in the gap"), RingFor(Policy.MiddleLoad + 1.0, ERing::Far, Policy) == ERing::Far);
    TestTrue(TEXT("nothing is loaded in the outer gap"), RingFor(Policy.FarLoad + 1.0, ERing::None, Policy) == ERing::None);
    TestTrue(TEXT("far keeps in the outer gap"), RingFor(Policy.FarLoad + 1.0, ERing::Far, Policy) == ERing::Far);
    TestTrue(TEXT("collision follows the same rule"), WantsCollision(20000.0, true, Policy) && !WantsCollision(20000.0, false, Policy) && !WantsCollision(26000.0, true, Policy));

    // A walker who steps to and fro on the line changes a tile once, not every time.
    TArray<FTileKey> Tiles;
    for (int32 Row = 0; Row < 40; ++Row)
    {
        for (int32 Column = 10; Column < 50; ++Column)
        {
            Tiles.Add(FTileKey{Column, Row});
        }
    }
    const FTileKey Home{30, 15};
    const FBox2D Box = TileBounds(Home);
    TMap<FTileKey, ERing> Now;
    int32 Changes = 0;
    for (int32 Step = 0; Step < 200; ++Step)
    {
        const FVector2D At(Box.Max.X + Policy.NearLoad + (Step % 2 == 0 ? -100.0 : 100.0), Box.GetCenter().Y);
        for (const FRingChange& Change : PlanRings(Tiles, Now, {At}, Policy))
        {
            Changes += Step > 0 && Change.Key == Home ? 1 : 0;
            Now.Add(Change.Key, Change.Wanted);
        }
    }
    TestEqual(TEXT("no flicker on the line"), Changes, 0);

    // The order: finer first, then nearer; and the same whatever the order of the list.
    const FVector2D Middle = Box.GetCenter();
    TArray<FRingChange> Plan = PlanRings(Tiles, {}, {Middle}, Policy);
    TestTrue(TEXT("the player's own tile comes first"), !Plan.IsEmpty() && Plan[0].Key == Home && Plan[0].Wanted == ERing::Near);
    for (int32 I = 1; I < Plan.Num(); ++I)
    {
        if (Plan[I - 1].Wanted > Plan[I].Wanted || (Plan[I - 1].Wanted == Plan[I].Wanted && Plan[I - 1].Distance > Plan[I].Distance))
        {
            AddError(FString::Printf(TEXT("the plan is out of order at %d"), I));
            break;
        }
    }
    TArray<FTileKey> Turned = Tiles;
    Algo::Reverse(Turned);
    const TArray<FRingChange> Again = PlanRings(Turned, {}, {Middle}, Policy);
    TestEqual(TEXT("the same number of tiles"), Again.Num(), Plan.Num());
    for (int32 I = 0; I < FMath::Min(Again.Num(), Plan.Num()); ++I)
    {
        if (!(Again[I].Key == Plan[I].Key))
        {
            AddError(TEXT("the plan depends on the order of the list"));
            break;
        }
    }
    // A camera far away does not take the detail from the player.
    const TArray<FRingChange> Two = PlanRings({Home}, {}, {Middle + FVector2D(1.0e6, 0.0), Middle}, Policy);
    TestTrue(TEXT("the nearest of camera and player counts"), Two.Num() == 1 && Two[0].Wanted == ERing::Near);
    return true;
}

IMPLEMENT_SIMPLE_AUTOMATION_TEST(FPWCityCoordinatesTest, "PerfectWorld.City.Coordinates", PWCityTest::Flags)
bool FPWCityCoordinatesTest::RunTest(const FString&)
{
    using namespace PWCity;
    const FTileKey Key{30, 15};
    const FVector Origin = TileOrigin(Key);
    TestEqual(TEXT("one column further is 512 m to the east (+X)"), TileOrigin(FTileKey{31, 15}) - Origin, FVector(51200.0, 0.0, 0.0));
    TestEqual(TEXT("one row further is 512 m to the south (+Y)"), TileOrigin(FTileKey{30, 16}) - Origin, FVector(0.0, 51200.0, 0.0));
    FTileKey Found;
    TestTrue(TEXT("the corner belongs to its own tile"), TileAt(Origin.X, Origin.Y, Found) && Found == Key);
    TestTrue(TEXT("a millimetre to the west is the next tile"), TileAt(Origin.X - 0.1, Origin.Y, Found) && Found == FTileKey{29, 15});
    TestTrue(TEXT("a millimetre to the north is the next tile"), TileAt(Origin.X, Origin.Y - 0.1, Found) && Found == FTileKey{30, 14});
    TestFalse(TEXT("outside the grid there is none"), TileAt(1.0e9, 0.0, Found));
    TestFalse(TEXT("not a number has no tile"), TileAt(std::numeric_limits<double>::quiet_NaN(), 0.0, Found));
    for (const int32 Cell : {0, 7, 8, 63, 29})
    {
        const FBox2D Box = CellBounds(Key, Cell);
        TestEqual(TEXT("a part's own middle lies in it"), CellAt(Key, Box.GetCenter().X, Box.GetCenter().Y), Cell);
        TestTrue(TEXT("a part lies in its tile"), TileBounds(Key).IsInsideOrOn(Box.Min) && TileBounds(Key).IsInsideOrOn(Box.Max));
    }
    TestTrue(TEXT("Main Road's end lies in t30_15"), TileAt(ExitPoint().X, ExitPoint().Y, Found) && Found == Key);

    // Real places: Batala Ghat is on the Hooghly, west and south of Nabapara's exit. A mirrored city would fail here.
    const FVector2D Exit(ExitPoint().X, ExitPoint().Y);
    bool bGhat = false;
    for (const auto& Pack : PWCityTest::Built().Packs)
    {
        for (const PerfectWorld::CityPackMarker& Marker : Pack.Value.Markers)
        {
            if (Pack.Value.Names[Marker.Name].English == "Batala Ghat")
            {
                const FVector At = TileOrigin(Pack.Key) + FVector(Marker.At.X, Marker.At.Y, 0.0);
                bGhat = true;
                TestTrue(TEXT("Batala Ghat lies west (-X) and south (+Y) of Main Road's end"), At.X < Exit.X - 50000.0 && At.Y > Exit.Y + 40000.0);
                const PerfectWorld::CityFrame::GeoPoint Geo = PerfectWorld::CityFrame::CityToGeo({At.X, At.Y});
                TestTrue(TEXT("and its latitude and longitude are in north Kolkata"), Geo.LatitudeDeg > 22.59 && Geo.LatitudeDeg < 22.62 && Geo.LongitudeDeg > 88.35 && Geo.LongitudeDeg < 88.38);
            }
        }
    }
    TestTrue(TEXT("the tiles hold Batala Ghat"), bGhat);

    // The buffers: ground faces up in Unreal's order, east stays east.
    PerfectWorld::CityTileLevel Level;
    Level.Ground.Vertices = {{0, 0, 0}, {1000, 0, 0}, {1000, 500, 0}};
    Level.Ground.Triangles = {0, 1, 2}; // (B - A) x (C - A) points up
    Level.Ground.Surfaces = {PerfectWorld::CityTileSurface::MainRoad};
    const TArray<FMeshBlock> Blocks = BuildMeshBlocks(Level, FMeshOptions());
    if (TestTrue(TEXT("one block"), Blocks.Num() == 1 && Blocks[0].Data.IsValid()))
    {
        const FStaticMeshLODResources& Lod = Blocks[0].Data->LODResources[0];
        const FIndexArrayView Index = Lod.IndexBuffer.GetArrayView();
        const auto At = [&](const int32 I) { return FVector(Lod.VertexBuffers.PositionVertexBuffer.VertexPosition(Index[I])); };
        // Unreal draws a triangle whose plain cross product points AWAY from the viewer.
        TestTrue(TEXT("the ground's front face looks up"), FVector::CrossProduct(At(1) - At(0), At(2) - At(0)).Z < 0.0);
        TestTrue(TEXT("its normal is up"), Lod.VertexBuffers.StaticMeshVertexBuffer.VertexTangentZ(0).Z > 0.99f);
        TestEqual(TEXT("positions are copied, not turned"), Blocks[0].Bounds.Max, FVector(1000.0, 500.0, 0.0));
        TestTrue(TEXT("a road is a road"), Blocks[0].Slots.Num() == 1 && Blocks[0].Slots[0] == ESlot::Road);
    }
    return true;
}

IMPLEMENT_SIMPLE_AUTOMATION_TEST(FPWCityGeometryTest, "PerfectWorld.City.Geometry", PWCityTest::Flags)
bool FPWCityGeometryTest::RunTest(const FString&)
{
    using namespace PWCity;
    const PWCityTest::FBuiltCity& City = PWCityTest::Built();
    TestTrue(TEXT("all map tiles read and build: ") + City.Error, City.Error.IsEmpty() && City.Tiles.size() >= 4);
    TSet<uint32> Colours;
    int32 Families[SlotCount] = {};
    int32 Houses = 0;
    for (const PerfectWorld::CityTile& Tile : City.Tiles)
    {
        const FString Name = FTileKey{Tile.Column, Tile.Row}.ToString();
        for (const ERing Ring : {ERing::Near, ERing::Middle, ERing::Far})
        {
            const PerfectWorld::CityTileLevel& Level = Tile.Level(RingDetail(Ring));
            FMeshOptions Options;
            Options.BlocksPerSide = Ring == ERing::Near ? 2 : 1;
            const TArray<FMeshBlock> Blocks = BuildMeshBlocks(Level, Options);
            TestTrue(Name + TEXT(": blocks"), !Blocks.IsEmpty() && Blocks.Num() <= Options.BlocksPerSide * Options.BlocksPerSide);
            int64 Wanted = static_cast<int64>(Level.Walls.size()) * 2;
            for (const PerfectWorld::CityTileMesh* Mesh : {&Level.Ground, &Level.Water, &Level.Works, &Level.Rails, &Level.Roofs})
            {
                for (const PerfectWorld::CityTileSurface Surface : Mesh->Surfaces)
                {
                    Wanted += Surface != PerfectWorld::CityTileSurface::Nabapara ? 1 : 0;
                }
            }
            int64 Have = 0;
            int64 Bytes = 0;
            for (const FMeshBlock& Block : Blocks)
            {
                Have += Block.Triangles;
                Bytes += Block.Bytes;
                const FStaticMeshLODResources& Lod = Block.Data->LODResources[0];
                TestEqual(Name + TEXT(": a slot for each section"), Lod.Sections.Num(), Block.Slots.Num());
                TestEqual(Name + TEXT(": all buffers have one length"), static_cast<int32>(Lod.VertexBuffers.ColorVertexBuffer.GetNumVertices()), Block.Vertices);
                TestTrue(Name + TEXT(": the block is near its tile"), Block.Bounds.Min.X > -20000.0 && Block.Bounds.Max.X < TileCm + 20000.0 && Block.Bounds.Min.Y > -20000.0 &&
                                                                          Block.Bounds.Max.Y < TileCm + 20000.0);
            }
            // Only triangles without an area may be left out.
            TestTrue(FString::Printf(TEXT("%s %s: %lld of %lld triangles drawn"), *Name, RingName(Ring), Have, Wanted), Have <= Wanted && Have >= Wanted - Wanted / 200);
            AddInfo(FString::Printf(TEXT("%s %s: %lld triangles, %.1f MB, %d blocks"), *Name, RingName(Ring), Have, static_cast<double>(Bytes) / 1048576.0, Blocks.Num()));
        }
        for (const PerfectWorld::CityTileBuilding& House : Tile.Level(PerfectWorld::CityTileDetail::Near).Buildings)
        {
            const FPlaster Plaster = PlasterOf(House.StyleSeed);
            Colours.Add(Plaster.Colour.DWColor());
            ++Families[static_cast<int32>(Plaster.Family)];
            ++Houses;
        }
    }
    TestTrue(FString::Printf(TEXT("%d houses have %d wall colours"), Houses, Colours.Num()), Houses > 1000 && Colours.Num() > 100);
    TestTrue(TEXT("not all one yellow: warm colours are a minority, every family appears"),
             Families[static_cast<int32>(ESlot::PlasterWarm)] * 2 < Houses && Families[static_cast<int32>(ESlot::PlasterPale)] * 10 > Houses * 3 &&
                 Families[static_cast<int32>(ESlot::PlasterCool)] * 20 > Houses && Families[static_cast<int32>(ESlot::PlasterBrick)] * 50 > Houses);
    return true;
}

IMPLEMENT_SIMPLE_AUTOMATION_TEST(FPWCityLookTest, "PerfectWorld.City.Look", PWCityTest::Flags)
bool FPWCityLookTest::RunTest(const FString&)
{
    using namespace PWCity;
    using EGroundSlots = FMeshOptions::EGroundSlots;
    using PerfectWorld::CityTileSurface;

    // A road of 12 m along X with its middle at Y = 1000, and a river beside it: bank from Y = 2000 (1 m above the water) to 2300 (1.5 m below it).
    PerfectWorld::CityTileLevel Level;
    Level.Ground.Vertices = {{0, 400, 0}, {4000, 400, 0}, {4000, 1600, 0}, {0, 2000, -540}, {4000, 2000, -540}, {4000, 2300, -790}};
    Level.Ground.Triangles = {0, 1, 2, 3, 4, 5};
    Level.Ground.Surfaces = {CityTileSurface::MainRoad, CityTileSurface::WaterBank};
    Level.Water.Vertices = {{0, 2000, -640}, {4000, 2000, -640}, {4000, 2300, -640}};
    Level.Water.Triangles = {0, 1, 2};
    Level.Water.Surfaces = {CityTileSurface::Water};
    std::vector<PerfectWorld::CityTileStreet> Streets(1);
    Streets[0].Class = PerfectWorld::CityPackRoadClass::Secondary;
    Streets[0].WidthCm = 1200;
    Streets[0].Points = {{-1000, 1000, 0}, {5000, 1000, 0}};
    FMeshOptions Options;
    Options.GroundSlots = EGroundSlots::Textured;
    Options.Streets = &Streets;
    const TArray<FMeshBlock> Blocks = BuildMeshBlocks(Level, Options);
    if (TestTrue(TEXT("one block with road, bank and water"), Blocks.Num() == 1 && Blocks[0].Slots == TArray<ESlot>({ESlot::Earth, ESlot::Road, ESlot::Water})))
    {
        const FStaticMeshLODResources& Lod = Blocks[0].Data->LODResources[0];
        const FStaticMeshVertexBuffer& Uv = Lod.VertexBuffers.StaticMeshVertexBuffer;
        int32 Seen = 0;
        for (uint32 I = 0; I < Lod.VertexBuffers.PositionVertexBuffer.GetNumVertices(); ++I)
        {
            const FVector3f At = Lod.VertexBuffers.PositionVertexBuffer.VertexPosition(I);
            const int32 Kind = Lod.VertexBuffers.ColorVertexBuffer.VertexColor(I).A / 16;
            const FVector2f Street = Uv.GetVertexUV(I, 1);
            const FVector2f Line = Uv.GetVertexUV(I, 2);
            const float Water = Uv.GetVertexUV(I, 3).X;
            if (Kind == static_cast<int32>(EGround::MainRoad) && At.Y < 1700.0f && At.Z == 0.0f)
            {
                ++Seen;
                TestTrue(TEXT("metres from the middle of the street, and half its width"), FMath::IsNearlyEqual(Street.X, (At.Y - 1000.0f) / 100.0f, 0.01f) && FMath::IsNearlyEqual(Street.Y, 6.0f, 0.01f));
                TestTrue(TEXT("metres along it, and a double line for two ways on 12 m"), FMath::IsNearlyEqual(Line.X, (At.X + 1000.0f) / 100.0f, 0.01f) && Line.Y == static_cast<float>(ELaneMark::Double));
            }
            else if (At.Z == -640.0f)
            {
                ++Seen;
                TestTrue(TEXT("water knows its depth"), FMath::IsNearlyEqual(Water, At.Y > 2100.0f ? 1.5f : -1.0f, 0.01f));
            }
            else
            {
                ++Seen;
                TestTrue(TEXT("the bank knows its height above the water"), Kind == static_cast<int32>(EGround::Bank) && FMath::IsNearlyEqual(Water, At.Y > 2100.0f ? -1.5f : 1.0f, 0.01f));
            }
        }
        TestEqual(TEXT("nine corners"), Seen, 9);
        for (int32 I = 0; I < Lod.Sections.Num(); ++I)
        {
            TestFalse(TEXT("ground and water throw no shadow"), Lod.Sections[I].bCastShadow);
        }
    }
    Options.GroundSlots = EGroundSlots::One;
    const TArray<FMeshBlock> Far = BuildMeshBlocks(Level, Options);
    TestTrue(TEXT("far away one section holds all ground, water stays water"), Far.Num() == 1 && Far[0].Slots == TArray<ESlot>({ESlot::Water, ESlot::Distant}));

    // A second large street that crosses takes the paint away at the crossing and nowhere else.
    Streets.push_back(Streets[0]);
    Streets[1].Way = 7;
    Streets[1].Points = {{2000, -3000, 0}, {2000, 5000, 0}};
    const FStreetField Field(Streets);
    const FStreetPlace Away = Field.At(-500.0, 1100.0, false);
    const FStreetPlace Crossing = Field.At(1700.0, 1000.0, false);
    TestTrue(TEXT("paint away from the crossing"), Away.IsValid() && Field.MarkAt(Away, -500.0, 1100.0) == ELaneMark::Double);
    TestTrue(TEXT("no paint on the crossing"), Crossing.IsValid() && Field.MarkAt(Crossing, 1700.0, 1000.0) == ELaneMark::None);
    TestFalse(TEXT("no street far from any"), Field.At(-500.0, 3500.0, false).IsValid());
    TestFalse(TEXT("a street on the ground is not on a bridge"), Field.At(-500.0, 1100.0, true).IsValid());

    // The horizon: outside the tiles just below the river, under them deep, and it faces up.
    const FTileKey Only{25, 20};
    FMeshBlock Horizon = BuildHorizon(MakeArrayView(&Only, 1));
    if (TestTrue(TEXT("a horizon in one section"), Horizon.Data.IsValid() && Horizon.Slots.Num() == 1 && Horizon.Slots[0] == ESlot::Distant))
    {
        TestEqual(TEXT("nine squares and four strips"), Horizon.Triangles, 26);
        TestTrue(TEXT("it lies below the river and reaches 20 km"), Horizon.Bounds.Max.Z < -640.0 && Horizon.Bounds.GetSize().X > 4000000.0);
        const FStaticMeshLODResources& Lod = Horizon.Data->LODResources[0];
        const FIndexArrayView Index = Lod.IndexBuffer.GetArrayView();
        bool bUp = true;
        for (int32 I = 0; I < Index.Num(); I += 3)
        {
            const auto At = [&](const int32 K) { return FVector(Lod.VertexBuffers.PositionVertexBuffer.VertexPosition(Index[I + K])); };
            bUp &= FVector::CrossProduct(At(1) - At(0), At(2) - At(0)).Z < 0.0;
        }
        TestTrue(TEXT("every part looks up"), bUp);
    }
    TestFalse(TEXT("no tiles, no horizon"), BuildHorizon({}).Data.IsValid());

    // Real houses: many kinds, and the larger streets have the shops.
    const PWCityTest::FBuiltCity& City = PWCityTest::Built();
    int32 Kinds[7] = {};
    int32 LargeFronts = 0, LargeShops = 0, OtherFronts = 0, OtherShops = 0, MapTriangles = 0;
    for (const PerfectWorld::CityTile& Tile : City.Tiles)
    {
        const FStreetField TileStreets(Tile.Streets);
        const PerfectWorld::CityTileLevel& Near = Tile.Level(PerfectWorld::CityTileDetail::Near);
        for (const PerfectWorld::CityTileBuilding& House : Near.Buildings)
        {
            ++Kinds[static_cast<int32>(FacadeOf(House))];
        }
        for (const PerfectWorld::CityTileWall& Wall : Near.Walls)
        {
            const bool bLarge = TileStreets.OnShoppingStreet(Wall);
            const bool bShops = HasShops(Near.Buildings[Wall.Building], bLarge);
            (bLarge ? LargeFronts : OtherFronts) += 1;
            (bLarge ? LargeShops : OtherShops) += bShops ? 1 : 0;
        }
        const FMapSheetPtr Sheet = BuildMapSheet(Tile);
        MapTriangles += Sheet->Triangles;
        for (const FMapPart& Part : Sheet->Parts)
        {
            bool bGood = Part.Points.Num() == Part.Roles.Num();
            for (const TArray<uint32>* const List : {&Part.Ground, &Part.Above})
            {
                for (const uint32 Index : *List)
                {
                    bGood &= Part.Points.IsValidIndex(static_cast<int32>(Index));
                }
            }
            if (!bGood)
            {
                AddError(FTileKey{Tile.Column, Tile.Row}.ToString() + TEXT(": a map part points at a corner it does not have"));
            }
        }
    }
    TestTrue(FString::Printf(TEXT("houses: %d old, %d walk-up, %d flats, %d bare brick, %d works, %d civic, %d office"), Kinds[0], Kinds[1], Kinds[2], Kinds[3], Kinds[4], Kinds[5], Kinds[6]),
             Kinds[0] > 0 && Kinds[1] > 0 && Kinds[2] > 0 && Kinds[3] > 0);
    TestTrue(FString::Printf(TEXT("shops on %d of %d fronts of large streets, %d of %d elsewhere"), LargeShops, LargeFronts, OtherShops, OtherFronts),
             LargeFronts > 0 && static_cast<int64>(LargeShops) * OtherFronts > static_cast<int64>(OtherShops) * LargeFronts * 2);
    TestTrue(FString::Printf(TEXT("%d map triangles"), MapTriangles), MapTriangles > 1000);
    return true;
}

IMPLEMENT_SIMPLE_AUTOMATION_TEST(FPWCityWalkRouteTest, "PerfectWorld.City.WalkRoute", PWCityTest::Flags)
bool FPWCityWalkRouteTest::RunTest(const FString&)
{
    std::vector<const PerfectWorld::CityTile*> Tiles;
    FVector2D Ghat = FVector2D::ZeroVector;
    for (const PerfectWorld::CityTile& Tile : PWCityTest::Built().Tiles)
    {
        Tiles.push_back(&Tile);
    }
    for (const auto& Pack : PWCityTest::Built().Packs)
    {
        for (const PerfectWorld::CityPackMarker& Marker : Pack.Value.Markers)
        {
            if (Pack.Value.Names[Marker.Name].English == "Batala Ghat")
            {
                const FVector Origin = PWCity::TileOrigin(Pack.Key);
                Ghat = FVector2D(Origin.X + Marker.At.X, Origin.Y + Marker.At.Y);
            }
        }
    }
    const FVector Exit = PWCity::ExitPoint();
    const PWCity::FWalkRoute Route = PWCity::FindWalk(Tiles, Exit.X, Exit.Y + 100.0, Ghat.X, Ghat.Y);
    TestTrue(TEXT("there is a way on foot from Main Road to Batala Ghat"), Route.bFound && Route.MissCm < 300.0);
    TestTrue(TEXT("it crosses the canal on a bridge"), Route.MiddleOfFirstDeck(1000.0) > 0);
    TestTrue(TEXT("and is short enough for the scenario"), Route.LengthCm > 80000.0 && Route.LengthCm < 160000.0);
    AddInfo(FString::Printf(TEXT("%.0f m, %.0f m on bridges, %d corners"), Route.LengthCm / 100.0, Route.DeckCm / 100.0, static_cast<int32>(Route.Points.size())));
    return true;
}

IMPLEMENT_SIMPLE_AUTOMATION_TEST(FPWCityStreamingTest, "PerfectWorld.City.StreamingAndUnload", PWCityTest::Flags)
bool FPWCityStreamingTest::RunTest(const FString&)
{
    using namespace PWCity;
    PWCityTest::FWorld Test;
    if (!TestNotNull(TEXT("a world"), Test.World))
    {
        return false;
    }
    TWeakObjectPtr<AActor> Root;
    TWeakObjectPtr<UPrimitiveComponent> OneMesh;
    {
        FCityStreamer Streamer(*Test.World, PWCityTest::Plain());
        if (!TestTrue(TEXT("map tiles are there"), Streamer.HasTiles()))
        {
            return false;
        }
        const FVector Exit = ExitPoint() + FVector(0.0, 1500.0, 0.0);
        TestFalse(TEXT("nothing is solid at first"), Streamer.IsCellLive(Exit));
        TestTrue(TEXT("it settles"), PWCityTest::Settle(Streamer, Exit, Exit));
        const FStreamStats Near = Streamer.GetStats();
        TestTrue(TEXT("the exit's tile is near"), Streamer.ShownRing(PWCityTest::ExitTile) == ERing::Near);
        TestEqual(TEXT("every tile of the set is in range"), Near.LiveTiles, Streamer.GetAvailable().Num());
        TestEqual(TEXT("no tile failed"), Near.FailedTiles, 0);
        TestTrue(TEXT("collision only round the player"), Near.LiveCells > 0 && Near.LiveCells <= 81 && Streamer.IsCellLive(Exit));
        TestTrue(FString::Printf(TEXT("few solids refused (%d)"), Near.SolidsRefused), Near.SolidsRefused < 20);
        AddInfo(FString::Printf(TEXT("%d parts, %lld triangles, %.1f MB, %d collision parts; worst job %.0f ms, worst publish %.2f ms, %d of %d frames over budget"), Near.LiveMeshes,
                                Near.Triangles, static_cast<double>(Near.MeshBytes) / 1048576.0, Near.LiveCells, Near.WorstJobMs, Near.WorstPublishMs, Near.OverBudgetFrames, Near.PublishFrames));

        // What the player stands on is what the core says is there.
        int32 Asked = 0;
        int32 Wrong = 0;
        for (double Y = 14100.0; Y < 30000.0; Y += 750.0)
        {
            for (double X = 14000.0; X < 18000.0; X += 750.0)
            {
                const FSheetHit Ground = Streamer.GroundAt(X, Y);
                if (!Ground.bHit)
                {
                    continue;
                }
                FHitResult Hit;
                ++Asked;
                // From just above the ground, so that roofs and bridges over it do not answer.
                const bool bHit = Test.World->LineTraceSingleByChannel(Hit, FVector(X, Y, Ground.Z + 20.0), FVector(X, Y, Ground.Z - 60.0), ECC_Pawn);
                Wrong += !bHit || (!Hit.bStartPenetrating && FMath::Abs(Hit.ImpactPoint.Z - Ground.Z) > 21.0) ? 1 : 0;
            }
        }
        TestTrue(TEXT("enough ground was asked"), Asked > 60);
        TestEqual(TEXT("the ground is solid where it is drawn"), Wrong, 0);
        FHitResult Capsule;
        const bool bCapsule = Test.World->SweepSingleByChannel(Capsule, ExitPoint() + FVector(0.0, 1500.0, 200.0), ExitPoint() + FVector(0.0, 1500.0, -600.0), FQuat::Identity, ECC_Pawn,
                                                               FCollisionShape::MakeCapsule(34.0f, 82.5f));
        TestTrue(TEXT("a falling capsule lands on the street"), bCapsule && !Capsule.bStartPenetrating && Capsule.ImpactNormal.Z > 0.9);

        Root = Streamer.GetActor();
        if (Root.IsValid())
        {
            TArray<UPrimitiveComponent*> All;
            Root->GetComponents(All);
            OneMesh = All.IsEmpty() ? nullptr : All[0];
            int32 Solid = 0;
            for (const UPrimitiveComponent* Component : All)
            {
                Solid += Component->IsA<UPWCityCollisionComponent>() ? 1 : 0;
            }
            TestTrue(TEXT("a collision part has one or two bodies"), Solid >= Near.LiveCells / 2 && Solid <= Near.LiveCells * 2);
        }

        // Five kilometres away everything is far and nothing is solid; ten kilometres away nothing is left.
        const FVector Away = Exit + FVector(450000.0, 0.0, 0.0);
        TestTrue(TEXT("it settles far away"), PWCityTest::Settle(Streamer, Away, Away));
        TestTrue(TEXT("far away the tile is only a shape"), Streamer.ShownRing(PWCityTest::ExitTile) == ERing::Far);
        TestEqual(TEXT("no collision is left"), Streamer.GetStats().LiveCells, 0);
        TestTrue(TEXT("the far level is much lighter"), Streamer.GetStats().Triangles * 2 < Near.Triangles);
        TestFalse(TEXT("the near mesh is gone"), OneMesh.IsValid());
        const FVector Gone = Exit + FVector(1500000.0, 0.0, 0.0);
        TestTrue(TEXT("it settles out of range"), PWCityTest::Settle(Streamer, Gone, Gone));
        TestEqual(TEXT("no tile is left"), Streamer.GetStats().LiveTiles, 0);
        if (Root.IsValid())
        {
            TArray<UPrimitiveComponent*> All;
            Root->GetComponents(All);
            TestEqual(TEXT("no component is left"), All.Num(), 0);
        }

        // A sudden jump back: the game waits rather than letting the player fall.
        TestTrue(TEXT("ground at once after a jump"), Streamer.EnsureCollisionAt(Exit) && Streamer.IsCellLive(Exit));
        TestEqual(TEXT("and it is counted"), Streamer.GetStats().ForcedWaits, 1);
        TestFalse(TEXT("no ground is promised where the map has no tile"), Streamer.EnsureCollisionAt(Gone));

        // Leave while a job is on the worker.
        Streamer.Tick(Exit, Exit);
    }
    TestFalse(TEXT("the city's actor is gone with the streamer"), Root.IsValid());

    // Again in the same world, as after Continue; closing twice and a late tick must do no harm.
    FCityStreamer Second(*Test.World, PWCityTest::Plain());
    const FVector Exit = ExitPoint() + FVector(0.0, 1500.0, 0.0);
    TestTrue(TEXT("a second city settles"), PWCityTest::Settle(Second, Exit, Exit));
    Second.Shutdown();
    Second.Shutdown();
    Second.Tick(Exit, Exit);
    TestEqual(TEXT("closed"), Second.GetStats().LiveTiles, 0);
    return true;
}

IMPLEMENT_SIMPLE_AUTOMATION_TEST(FPWCityEntranceTest, "PerfectWorld.City.Entrance", PWCityTest::Flags)
bool FPWCityEntranceTest::RunTest(const FString&)
{
    using namespace PWCity;
    const PWNsTest::FFixture& Shut = PWNsTest::Get();
    PWNs::FNsContext Ctx;
    Ctx.Plan = PerfectWorld::BuildNeighbourhoodPlan(0);
    Ctx.Lane = &Shut.Lane;
    Ctx.bCityOpen = true;
    PWLane::FLaneBlocks Blocks;
    TArray<PWNs::FNsBox> Open;
    PWNs::FNsSink Sink(Blocks, &Open);
    PWNs::NsBuildAll(Sink, Ctx);

    const FVector Exit = ExitPoint();
    const auto BlockedAt = [&](const TArray<PWNs::FNsBox>& Boxes, const double X)
    {
        for (double Y = Exit.Y - 1500.0; Y <= Exit.Y + 200.0; Y += 10.0)
        {
            if (PWNsTest::SolidAt(Boxes, X, Y, PWNsTest::CapsuleRadius, PWNsTest::WalkLo, PWNsTest::WalkHi))
            {
                return true;
            }
        }
        return false;
    };
    TestTrue(TEXT("without the city Main Road's south end stays shut"), BlockedAt(Shut.Log, Exit.X));
    TestFalse(TEXT("with the city it is open"), BlockedAt(Open, Exit.X));
    TestTrue(TEXT("beside the road the boundary stays"), PWNsTest::SolidAt(Open, Exit.X + ExitWidth(), Exit.Y + 30.0, PWNsTest::CapsuleRadius, PWNsTest::WalkLo, PWNsTest::WalkHi) &&
                                                              PWNsTest::SolidAt(Open, Exit.X - ExitWidth(), Exit.Y + 30.0, PWNsTest::CapsuleRadius, PWNsTest::WalkLo, PWNsTest::WalkHi));

    // The join: right across the opening the lane's paving reaches the parcel's edge and the city's ground goes on there, without a step the
    // player could not take.
    const PerfectWorld::CityTile* const Tile = PWCityTest::Built().Find(PWCityTest::ExitTile);
    if (TestNotNull(TEXT("the tile at the exit"), Tile))
    {
        const PerfectWorld::CityTileMesh& Ground = Tile->Level(PerfectWorld::CityTileDetail::Near).Ground;
        const FVector Origin = TileOrigin(PWCityTest::ExitTile);
        double WorstStep = 0.0;
        int32 Holes = 0;
        for (double X = Exit.X - ExitWidth() * 0.5 + 40.0; X <= Exit.X + ExitWidth() * 0.5 - 40.0; X += 20.0)
        {
            double Paving = -1.0e9;
            for (const PWNs::FNsBox& Box : Open)
            {
                const bool bPaving = Box.Colour == PWLane::ELaneColour::Asphalt || Box.Colour == PWLane::ELaneColour::Footpath;
                if (bPaving && X >= Box.Min.X && X <= Box.Max.X && Exit.Y - 1.0 >= Box.Min.Y && Exit.Y - 1.0 <= Box.Max.Y)
                {
                    Paving = FMath::Max(Paving, Box.Max.Z);
                }
            }
            const FSheetHit City = SheetAt(Ground, 0, MAX_uint32, X - Origin.X, Exit.Y + 1.0 - Origin.Y);
            if (Paving < -1.0e8 || !City.bHit)
            {
                ++Holes;
                continue;
            }
            WorstStep = FMath::Max(WorstStep, FMath::Abs(Paving - City.Z));
        }
        TestEqual(TEXT("holes in the join of lane and city"), Holes, 0);
        TestTrue(FString::Printf(TEXT("the step at the join is walkable (%.0f cm)"), WorstStep), WorstStep < 40.0);
    }

    // Nothing visible of the lane stands on the city's ground.
    const FBox2D Parcel = ParcelBounds();
    int32 Outside = 0;
    for (const PWNs::FNsBox& Box : Open)
    {
        const bool bInvisible = Box.Colour == PWLane::ELaneColour::Barrier || Box.Colour == PWLane::ELaneColour::PropBlock;
        if (!bInvisible && (Box.Min.X < Parcel.Min.X - 1.0 || Box.Min.Y < Parcel.Min.Y - 1.0 || Box.Max.X > Parcel.Max.X + 1.0 || Box.Max.Y > Parcel.Max.Y + 1.0))
        {
            if (++Outside <= 5)
            {
                AddInfo(FString::Printf(TEXT("%s leaves the parcel: (%.0f, %.0f) to (%.0f, %.0f)"), PWLane::LaneColourName(Box.Colour), Box.Min.X, Box.Min.Y, Box.Max.X, Box.Max.Y));
            }
        }
    }
    TestEqual(TEXT("visible boxes of the neighbourhood outside the parcel"), Outside, 0);
    const FBox Slab = ClipToParcel(FBox(FVector(-30000.0, -30000.0, -600.0), FVector(40000.0, 30000.0, -205.0)));
    TestTrue(TEXT("the lane's ground ends at the parcel"), Slab.Min.X == Parcel.Min.X && Slab.Max.Y == Parcel.Max.Y && Slab.Max.Z == -205.0);
    TestTrue(TEXT("a skyline house outside is left out, one inside stays"), LeavesParcel(-7600.0, 0.0, -5000.0, 500.0) && !LeavesParcel(0.0, 0.0, 500.0, 500.0));
    return true;
}

IMPLEMENT_SIMPLE_AUTOMATION_TEST(FPWCityFilesTest, "PerfectWorld.City.StagedFiles", PWCityTest::Flags)
bool FPWCityFilesTest::RunTest(const FString&)
{
    const FString Project = FPaths::ConvertRelativePathToFull(FPaths::ProjectDir());
    for (const TCHAR* const File : {TEXT("KolkataGeo/tiles/t29_15.pwtile"), TEXT("KolkataGeo/tiles/t29_16.pwtile"), TEXT("KolkataGeo/tiles/t30_15.pwtile"), TEXT("KolkataGeo/tiles/t30_16.pwtile"),
                                    TEXT("KolkataGeo/LICENSE"), TEXT("KolkataGeo/ATTRIBUTION")})
    {
        TestTrue(FString(File) + TEXT(" is there"), IFileManager::Get().FileExists(*(Project / File)));
    }
    TestTrue(TEXT("the Gate plots are there"), IFileManager::Get().FileExists(*PWCity::DefaultSettings().GateFile));
    FString Config;
    FFileHelper::LoadFileToString(Config, *(Project / TEXT("Config/DefaultGame.ini")));
    TestTrue(TEXT("the package takes the map folder and its licence note"), Config.Contains(TEXT("+DirectoriesToAlwaysStageAsNonUFS=(Path=\"../KolkataGeo\")")));
    TestTrue(TEXT("the credit names OpenStreetMap"), FString(UTF8_TO_TCHAR(std::string(PerfectWorld::CityMapCredit).c_str())).Contains(TEXT("OpenStreetMap contributors")));
    return true;
}

#endif
