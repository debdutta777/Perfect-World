// The finished look of the opening homes as plain data (PerfectWorldLaneHomeDress.h). Run under "PerfectWorld.Home".

#include "PerfectWorldLaneHomeDress.h"

#include "Misc/AutomationTest.h"

#if WITH_DEV_AUTOMATION_TESTS

#include "Components/InstancedStaticMeshComponent.h"
#include "Engine/StaticMesh.h"
#include "PerfectWorldArt.h"
#include "PerfectWorldHomeDressing.h"
#include "PerfectWorldHomeLayoutTestSupport.h"
#include "PerfectWorldLaneCareInterior.h"
#include "PerfectWorldSchoolTestSupport.h"

IMPLEMENT_SIMPLE_AUTOMATION_TEST(FPWHomeDressItemsTest, "PerfectWorld.Home.DressingStaysClearOfTheDoors",
                                 EAutomationTestFlags::EditorContext | EAutomationTestFlags::ProductFilter)

bool FPWHomeDressItemsTest::RunTest(const FString& Parameters)
{
    for (const bool bCare : {false, true})
    {
        for (const PWLane::FHomeDressItem& Item : bCare ? PWLane::CareDressItems() : PWLane::FamilyDressItems())
        {
            TestNotNull(*FString::Printf(TEXT("%s is in the kit"), Item.Piece), PWArt::FindPieceSpec(Item.Piece));
            TestTrue(*FString::Printf(TEXT("%s has a direction"), Item.Piece), FMath::Abs(Item.FrontU) + FMath::Abs(Item.FrontV) > 0.5);
        }
    }
    // The leaves swing through the dressing's own space nowhere: only the room trim, flat on the walls, and the mat may lie in a swing.
    PWHomeLayoutTest::FHome Home;
    PWHomeLayoutTest::BuildHome(Home);
    TestTrue(TEXT("the family home was built"), Home.bBuilt);
    for (const PWLane::FHomeDressItem& Item : PWLane::FamilyDressItems())
    {
        const PWArt::FPieceSpec* const Spec = PWArt::FindPieceSpec(Item.Piece);
        const bool bFlat = Spec == nullptr || Spec->Width > 300.0 || Spec->Height < 2.0 || Spec->Depth < 6.0;
        const bool bUnderCeiling = Spec != nullptr && Spec->Pivot == PWArt::EPiecePivot::Ceiling;
        if (!bFlat && !bUnderCeiling && Item.H < 210.0)
        {
            const double Half = 0.5 * FMath::Min(Spec->Width, Spec->Depth);
            TestTrue(*FString::Printf(TEXT("%s is out of the doors' way"), Item.Piece), PWHomeLayoutTest::MinDistToZones(Home, Item.U, Item.V) >= Half - 0.1);
        }
    }
    return true;
}

IMPLEMENT_SIMPLE_AUTOMATION_TEST(FPWHomeWakingTest, "PerfectWorld.Home.WakingPlacesAreFree",
                                 EAutomationTestFlags::EditorContext | EAutomationTestFlags::ProductFilter)

bool FPWHomeWakingTest::RunTest(const FString& Parameters)
{
    PWHomeLayoutTest::FHome Home;
    PWHomeLayoutTest::BuildHome(Home);
    TestTrue(TEXT("the family home was built"), Home.bBuilt);
    const double Clear = PWHomeLayoutTest::MinDistToBodyBlocks(Home, PWLane::FamilyWakeU, PWLane::FamilyWakeV);
    TestTrue(*FString::Printf(TEXT("a waking person touches nothing (%.0f cm)"), Clear), Clear > 42.0);
    TestTrue(TEXT("and stands clear of the door's swing"), PWHomeLayoutTest::MinDistToZones(Home, PWLane::FamilyWakeU, PWLane::FamilyWakeV) >= 42.0);

    PWLane::FLaneScene Scene;
    PWLane::FLaneBuilding Care;
    Care.Frame = PWLane::CareHomeFrame();
    Care.Width = 1100.0;
    Care.Depth = 900.0;
    Care.Setback = 0.0;
    Care.Storeys = 3;
    Care.Side = -1;
    Care.Index = 1;
    Care.Wall = PWLane::ELaneColour::WallButter;
    Care.Seed = PWLane::CareGeneratorSeed;
    PWLane::BuildCareHome(Scene, Care);
    const FVector Feet = PWLane::CareWorldPoint(Care.Frame, PWLane::CareWakeU, PWLane::CareWakeV, 0.0);
    const FBox Body(Feet + FVector(-42.0, -42.0, 5.0), Feet + FVector(42.0, 42.0, 180.0));
    TestTrue(TEXT("the children's home was built"), Scene.Blocks.BlockingBoxes().Num() > 20);
    for (const FBox& Box : Scene.Blocks.BlockingBoxes())
    {
        TestFalse(TEXT("the child waking in the dormitory touches nothing"), Box.Intersect(Body));
    }
    return true;
}

IMPLEMENT_SIMPLE_AUTOMATION_TEST(FPWHomeJoineryTest, "PerfectWorld.Home.JoineryAndCourt",
                                 EAutomationTestFlags::EditorContext | EAutomationTestFlags::ProductFilter)

bool FPWHomeJoineryTest::RunTest(const FString& Parameters)
{
    const FVector Face(10.0, 20.0, 30.0);
    const FVector Inner(0.0, 1.0, 0.0);
    TestEqual(TEXT("a room window is a frame and its glass"), PWLane::HomeWindowPieces(Face, Inner, 60.0, 135.0).Num(), 2);
    TestEqual(TEXT("a vent too"), PWLane::HomeWindowPieces(Face, Inner, 30.0, 60.0).Num(), 2);
    TestEqual(TEXT("another size keeps its blocks"), PWLane::HomeWindowPieces(Face, Inner, 75.0, 135.0).Num(), 0);
    TestTrue(TEXT("a thick wall gets the deep frame"), PWLane::HomeDoorFramePiece(Face, Inner, 25.0).Id != PWLane::HomeDoorFramePiece(Face, Inner, 12.0).Id);

    TestTrue(TEXT("the court takes the lots behind the homes"), PWLane::HomeCourtTakesLot(-1, 2000, -900.0, 100.0));
    TestFalse(TEXT("not across the lane"), PWLane::HomeCourtTakesLot(1, 2000, -900.0, 100.0));
    TestFalse(TEXT("not the third row"), PWLane::HomeCourtTakesLot(-1, 3000, -900.0, 100.0));

    TestTrue(TEXT("at night the lamps give their full light"), APWHomeDressing::DayShare(-20.0) < 0.001);
    TestTrue(TEXT("on the first morning the day has taken over"), APWHomeDressing::DayShare(35.0) > 0.999);
    return true;
}

IMPLEMENT_SIMPLE_AUTOMATION_TEST(FPWHomeRanksTest, "PerfectWorld.Home.RanksAndClock",
                                 EAutomationTestFlags::EditorContext | EAutomationTestFlags::ProductFilter)

bool FPWHomeRanksTest::RunTest(const FString& Parameters)
{
    for (int32 Rank = 1; Rank <= 4; ++Rank)
    {
        TSet<FString> Places;
        int32 Skins = 0;
        int32 Curtains = 0;
        for (const PWLane::FHomeDressItem& Item : PWLane::FamilyDressItems())
        {
            TestTrue(TEXT("a span of ranks runs upwards"), Item.MinRank <= Item.MaxRank);
            if (Rank < Item.MinRank || Rank > Item.MaxRank)
            {
                continue;
            }
            bool bAlready = false;
            Places.Add(FString::Printf(TEXT("%s %.0f %.0f %.0f"), Item.Piece, Item.U, Item.V, Item.H), &bAlready);
            TestFalse(*FString::Printf(TEXT("rank %d has %s once"), Rank, Item.Piece), bAlready);
            Skins += FString(Item.Piece).Contains(TEXT(".skin_")) ? 1 : 0;
            Curtains += FString(Item.Piece).Contains(TEXT("curtain_pair")) || FString(Item.Piece).Contains(TEXT("curtain_print")) ? 1 : 0;
        }
        TestEqual(*FString::Printf(TEXT("rank %d: one paint and floor for each of three rooms, or none"), Rank), Skins, Rank >= 3 ? 3 : 0);
        TestEqual(*FString::Printf(TEXT("rank %d: three street windows with one pair of curtains each"), Rank), Curtains, 3);
    }
    for (const PWLane::FHomeDressItem& Item : PWLane::CareDressItems())
    {
        TestTrue(TEXT("the children's home does not depend on a rank"), Item.MinRank == 0 && Item.MaxRank == 4);
    }
    TestTrue(TEXT("a quarter past nine"), APWHomeDressing::ClockHands(9 * 60 + 15).Equals(FVector2D(277.5, 90.0), 0.01));
    TestTrue(TEXT("three in the afternoon"), APWHomeDressing::ClockHands(15 * 60).Equals(FVector2D(90.0, 0.0), 0.01));
    return true;
}

/** With the art installed (a cube stands in for every mesh) nothing in the two homes may still be drawn as a coloured block of furniture. */
IMPLEMENT_SIMPLE_AUTOMATION_TEST(FPWHomeNoBlocksTest, "PerfectWorld.Home.NoBlockFurnitureLeft",
                                 EAutomationTestFlags::EditorContext | EAutomationTestFlags::ProductFilter)

bool FPWHomeNoBlocksTest::RunTest(const FString& Parameters)
{
    using PWLane::ELaneColour;
    PWLane::FLaneScene CareScene;
    PWLane::FLaneBuilding Care;
    Care.Frame = PWLane::CareHomeFrame();
    Care.Width = 1100.0;
    Care.Depth = 900.0;
    Care.Setback = 0.0;
    Care.Storeys = 3;
    Care.Side = -1;
    Care.Index = 1;
    Care.Wall = ELaneColour::WallButter;
    Care.Seed = PWLane::CareGeneratorSeed;
    PWLane::BuildCareHome(CareScene, Care);
    PWHomeLayoutTest::FHome Home;
    PWHomeLayoutTest::BuildHome(Home);
    TestTrue(TEXT("the family home was built"), Home.bBuilt);

    // What a building is made of: walls, plinth, trim outside, floors and ceiling. Every other colour belongs to a thing.
    const TSet<ELaneColour> Building = {ELaneColour::Plinth, ELaneColour::TrimLight, ELaneColour::PlasterWarm, ELaneColour::PlasterPale, ELaneColour::TileKitchen,
                                        ELaneColour::TileWash, ELaneColour::FloorOxide, ELaneColour::FloorTile, ELaneColour::CeilingWhite, ELaneColour::PropBlock, ELaneColour::Barrier};
    UStaticMesh* const Cube = LoadObject<UStaticMesh>(nullptr, TEXT("/Engine/BasicShapes/Cube.Cube"));
    if (!TestNotNull(TEXT("the engine cube"), Cube))
    {
        return false;
    }
    for (PWLane::FLaneBlocks* const Blocks : {&CareScene.Blocks, &Home.Scene.Blocks})
    {
        PWSchoolTest::FScTestWorld Holder;
        const PWArt::FScopedTestArt Art(Cube);
        PWLane::FLaneBlocks Copy = *Blocks;
        AActor* Actor = nullptr;
        int32 Instances = 0;
        Copy.Commit(*Holder.World, *Cube, nullptr, Instances, &Actor);
        TestNotNull(TEXT("the blocks were built"), Actor);
        for (int32 I = PWLane::WallColourCount; I < PWLane::ColourCount && Actor != nullptr; ++I)
        {
            const ELaneColour Colour = static_cast<ELaneColour>(I);
            if (Building.Contains(Colour))
            {
                continue;
            }
            const FString Name = FString(TEXT("Lane_")) + PWLane::LaneColourName(Colour);
            for (const UActorComponent* const Component : Actor->GetComponents())
            {
                const UInstancedStaticMeshComponent* const Drawn = Cast<UInstancedStaticMeshComponent>(Component);
                if (Drawn != nullptr && Drawn->GetName() == Name)
                {
                    TestEqual(*FString::Printf(TEXT("%s: boxes of %s still drawn"), Blocks == &CareScene.Blocks ? TEXT("children's home") : TEXT("family home"), *Name),
                              Drawn->GetInstanceCount(), 0);
                }
            }
        }
    }
    return true;
}

#endif // WITH_DEV_AUTOMATION_TESTS
