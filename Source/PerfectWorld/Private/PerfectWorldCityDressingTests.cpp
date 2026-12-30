#include "PerfectWorldCityDressing.h"

#include "Misc/AutomationTest.h"

#if WITH_DEV_AUTOMATION_TESTS && !UE_BUILD_SHIPPING

#include "Engine/World.h"
#include "HAL/FileManager.h"
#include "HAL/PlatformTime.h"
#include "Misc/FileHelper.h"
#include "PerfectWorldCityCollision.h"
#include "PerfectWorldCityGeometry.h"
#include "PerfectWorldCityStreamer.h"

// The plan of the near detail on the staged map tiles, as if every piece were installed. No mesh is loaded.

namespace PWCityDressingTest
{
using namespace PWCity;

bool ReadPack(const FTileKey& Key, PerfectWorld::CityPackTile& Out)
{
    TArray<uint8> Bytes;
    const FString File = DefaultSettings().TileFolder / UTF8_TO_TCHAR(PerfectWorld::CityPackTileFileName(Key.Column, Key.Row).c_str());
    if (!FFileHelper::LoadFileToArray(Bytes, *File, FILEREAD_Silent))
    {
        return false;
    }
    PerfectWorld::CityPackReadResult Read = PerfectWorld::ReadCityPackTile(Bytes.GetData(), static_cast<std::size_t>(Bytes.Num()));
    if (Read.Tile)
    {
        Out = MoveTemp(*Read.Tile);
    }
    return static_cast<bool>(Read.Tile);
}

/** A piece stands on this wall, away from its ends. */
bool IsOnWall(const FDressItem& Item, const PerfectWorld::CityTileWall& Wall)
{
    const FVector2D A(Wall.X0, Wall.Y0);
    const FVector2D B(Wall.X1, Wall.Y1);
    const double Length = (B - A).Size();
    if (Length < 150.0)
    {
        return false;
    }
    const FVector2D Along = (B - A) / Length;
    const FVector2D To = FVector2D(Item.At.X, Item.At.Y) - A;
    const double At = FVector2D::DotProduct(To, Along);
    return FMath::Abs(FVector2D::CrossProduct(To, Along)) < 2.0 && At > 40.0 && At < Length - 40.0;
}
} // namespace PWCityDressingTest

IMPLEMENT_SIMPLE_AUTOMATION_TEST(FPWCityDressingPlanTest, "PerfectWorld.City.DressingPlan", EAutomationTestFlags::EditorContext | EAutomationTestFlags::ProductFilter)
bool FPWCityDressingPlanTest::RunTest(const FString& Parameters)
{
    using namespace PWCityDressingTest;
    FDressingKit Full;
    for (bool& bHas : Full.Has)
    {
        bHas = true;
    }
    for (const FTileKey& Key : {FTileKey{30, 15}, FTileKey{29, 15}})
    {
        PerfectWorld::CityPackTile Packs[9];
        PerfectWorld::CityTileInput Input;
        for (int32 I = 0; I < 9; ++I)
        {
            const FTileKey At{Key.Column + I % 3 - 1, Key.Row + I / 3 - 1};
            Input.Around[static_cast<std::size_t>(I)] = ReadPack(At, Packs[I]) ? &Packs[I] : nullptr;
        }
        if (!TestNotNull(FString::Printf(TEXT("%s is staged"), *Key.ToString()), Input.Around[4]))
        {
            continue;
        }
        const PerfectWorld::CityTileResult Built = PerfectWorld::BuildCityTile(Input);
        if (!TestTrue(TEXT("the tile builds"), Built.Ok))
        {
            continue;
        }
        const PerfectWorld::CityTile& Tile = Built.Tile;
        const PerfectWorld::CityTileLevel& Near = Tile.Level(PerfectWorld::CityTileDetail::Near);
        const uint64 Start = FPlatformTime::Cycles64();
        const FDressingPlanPtr Plan = PlanDressing(Tile, Full, true);
        const double Ms = FPlatformTime::ToMilliseconds64(FPlatformTime::Cycles64() - Start);
        const FDressingPlanPtr Again = PlanDressing(Tile, Full, true);
        const FDressingPlanPtr Middle = PlanDressing(Tile, Full, false);
        if (!TestTrue(TEXT("there is a plan for both rings"), Plan.IsValid() && Again.IsValid() && Middle.IsValid()))
        {
            continue;
        }
        AddInfo(FString::Printf(TEXT("%s: %d small, %d street pieces, %d trees, %d refused, %.1f ms; %d houses, %d streets."), *Key.ToString(), Plan->Num(EDressGroup::Small),
                                Plan->Num(EDressGroup::Street), Plan->Num(EDressGroup::Tree), Plan->Refused, Ms, static_cast<int32>(Near.Buildings.size()),
                                static_cast<int32>(Tile.Streets.size())));
        FString Kinds;
        for (int32 I = 0; I < DressCount; ++I)
        {
            Kinds += FString::Printf(TEXT("%s %d; "), *DressPiece(static_cast<EDress>(I)), Plan->Num(static_cast<EDress>(I)));
        }
        AddInfo(Kinds);

        bool bSame = Plan->Items.Num() == Again->Items.Num() && Plan->First == Again->First;
        bool bFinite = true;
        for (int32 I = 0; I < Plan->Items.Num() && bSame; ++I)
        {
            const FDressItem& A = Plan->Items[I];
            const FDressItem& B = Again->Items[I];
            bSame = A.Kind == B.Kind && A.At == B.At && A.Turn == B.Turn && A.Scale == B.Scale;
            bFinite = bFinite && !A.At.ContainsNaN() && !A.Turn.ContainsNaN() && A.Scale.GetMin() > 0.05f && A.Scale.GetMax() < 3.0f;
        }
        TestTrue(TEXT("the same tile gives the same pieces"), bSame);
        TestTrue(TEXT("every place and size is sound"), bFinite);
        TestEqual(TEXT("every mapped tree is planted"), Plan->Num(EDressGroup::Tree), static_cast<int32>(Tile.Trees.size()));
        bool bSameTrees = Middle->Num(EDressGroup::Tree) == Middle->Items.Num() && Middle->Items.Num() == Plan->Num(EDressGroup::Tree);
        for (int32 Cell = 0; Cell < FDressingPlan::Cells && bSameTrees; ++Cell)
        {
            const TConstArrayView<FDressItem> A = Plan->In(Cell, EDressGroup::Tree);
            const TConstArrayView<FDressItem> B = Middle->In(Cell, EDressGroup::Tree);
            bSameTrees = A.Num() == B.Num();
            for (int32 I = 0; I < A.Num() && bSameTrees; ++I)
            {
                bSameTrees = A[I].Kind == B[I].Kind && A[I].At == B[I].At && A[I].Scale == B[I].Scale;
            }
        }
        TestTrue(TEXT("both rings plant the same trees"), bSameTrees);

        int32 OnWorship = 0;
        for (const PerfectWorld::CityTileBuilding& House : Near.Buildings)
        {
            for (uint32 I = House.FirstWall; I < House.FirstWall + House.WallCount && House.Type == PerfectWorld::CityPackBuildingType::Worship; ++I)
            {
                for (const FDressItem& Item : Plan->Items)
                {
                    OnWorship += GroupOf(Item.Kind) != EDressGroup::Tree && IsOnWall(Item, Near.Walls[I]) ? 1 : 0;
                }
            }
        }
        TestEqual(TEXT("houses of worship get no piece"), OnWorship, 0);

        int32 OnRoad = 0;
        for (const FDressItem& Item : Plan->Items)
        {
            if (Item.Kind != EDress::PolePower && Item.Kind != EDress::PoleTransformer && Item.Kind != EDress::LampPost && Item.Kind != EDress::TeaStall &&
                Item.Kind != EDress::VendorStall && Item.Kind != EDress::VendorCart && Item.Kind != EDress::HandCart)
            {
                continue;
            }
            constexpr int32 Side = PerfectWorld::CityTileCollision::CellSide;
            const int32 Cell = FMath::Clamp(FMath::FloorToInt32(Item.At.Y / CellCm), 0, Side - 1) * Side + FMath::Clamp(FMath::FloorToInt32(Item.At.X / CellCm), 0, Side - 1);
            const FSheetHit Hit = SheetAt(Near.Ground, Tile.Collision.GroundFirst[Cell], Tile.Collision.GroundFirst[Cell + 1], Item.At.X, Item.At.Y);
            const bool bGood = Hit.bHit && FMath::Abs(Hit.Z - Item.At.Z) < 2.0 &&
                               (Hit.Surface == PerfectWorld::CityTileSurface::Open || Hit.Surface == PerfectWorld::CityTileSurface::Footpath ||
                                Hit.Surface == PerfectWorld::CityTileSurface::Green || Hit.Surface == PerfectWorld::CityTileSurface::Works);
            OnRoad += bGood ? 0 : 1;
        }
        TestEqual(TEXT("poles, carts and stalls stand beside the traffic"), OnRoad, 0);
    }

    const FDressingKit Empty;
    TestFalse(TEXT("nothing installed: no plan"), PlanDressing(PerfectWorld::CityTile(), Empty, true).IsValid());
    return true;
}

#endif
