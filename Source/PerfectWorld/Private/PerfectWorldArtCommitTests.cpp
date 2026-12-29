// What a commit does with the mesh pieces (PerfectWorldLaneBlocks.h, PerfectWorldAwakeningBlocks.h): without the art everything is drawn
// exactly as it was before there was any, and with it the blocks that go away are decoration only. The engine cube stands in for every
// mesh, so the result does not depend on what is installed. Run in the editor under "PerfectWorld.Art".

#include "PerfectWorldArt.h"

#include "Misc/AutomationTest.h"

#if WITH_DEV_AUTOMATION_TESTS && !UE_BUILD_SHIPPING

#include "Components/InstancedStaticMeshComponent.h"
#include "Engine/StaticMesh.h"
#include "Materials/MaterialInterface.h"
#include "PerfectWorldAwakeningBlocks.h"
#include "PerfectWorldLaneInteriorKit.h"
#include "PerfectWorldNeighbourhoodStreetsTestSupport.h"
#include "PerfectWorldSchoolCampus.h"
#include "PerfectWorldSchoolTestSupport.h"

namespace PWArtTest
{
/** The instanced components of a commit, sorted into what is drawn, what only collides, and the meshes. */
struct FCommitted
{
    TArray<FString> Names;        // components drawn as blocks
    TArray<FTransform> Drawn;     // instances of those
    TArray<FBox> Solid;           // the world box of every instance that collides, drawn or hidden
    TArray<FTransform> Meshes;    // instances of mesh pieces
    bool bMeshesTouchNothing = true;
};

static FCommitted Read(const AActor* Actor)
{
    FCommitted Out;
    if (Actor == nullptr)
    {
        return Out;
    }
    TArray<UInstancedStaticMeshComponent*> Components;
    Actor->GetComponents(Components);
    for (const UInstancedStaticMeshComponent* Component : Components)
    {
        const FString Name = Component->GetName();
        const bool bMesh = Name.StartsWith(TEXT("Mesh_"));
        const bool bCollides = Component->GetCollisionEnabled() != ECollisionEnabled::NoCollision;
        const bool bKept = Name.EndsWith(TEXT("_Kept"));
        if (!bMesh && !bKept)
        {
            Out.Names.Add(Name);
        }
        for (int32 I = 0; I < Component->GetInstanceCount(); ++I)
        {
            FTransform At;
            Component->GetInstanceTransform(I, At, false);
            if (bMesh)
            {
                Out.Meshes.Add(At);
                Out.bMeshesTouchNothing = Out.bMeshesTouchNothing && !bCollides;
                continue;
            }
            if (!bKept)
            {
                Out.Drawn.Add(At);
            }
            if (bCollides)
            {
                Out.Solid.Add(FBox::BuildAABB(At.GetLocation(), At.GetScale3D() * 50.0));
            }
        }
    }
    Out.Solid.Sort([](const FBox& A, const FBox& B)
                   {
                       const double Left[] = {A.Min.X, A.Min.Y, A.Min.Z, A.Max.X, A.Max.Y, A.Max.Z};
                       const double Right[] = {B.Min.X, B.Min.Y, B.Min.Z, B.Max.X, B.Max.Y, B.Max.Z};
                       for (int32 I = 0; I < 6; ++I)
                       {
                           if (FMath::Abs(Left[I] - Right[I]) > 0.02)
                           {
                               return Left[I] < Right[I];
                           }
                       }
                       return false;
                   });
    return Out;
}

static bool SameBoxes(const TArray<FBox>& A, const TArray<FBox>& B)
{
    bool bSame = A.Num() == B.Num();
    for (int32 I = 0; I < A.Num() && bSame; ++I)
    {
        bSame = A[I].Min.Equals(B[I].Min, 0.05) && A[I].Max.Equals(B[I].Max, 0.05);
    }
    return bSame;
}

static UStaticMesh* LoadCube()
{
    return LoadObject<UStaticMesh>(nullptr, TEXT("/Engine/BasicShapes/Cube.Cube"));
}

/** Commits a copy of Blocks, with the cube as every mesh or with no mesh installed. */
static FCommitted Commit(const PWLane::FLaneBlocks& Blocks, bool bWithArt, int32& OutInstances, PWLane::FLaneArtStats& OutArt)
{
    PWSchoolTest::FScTestWorld Holder;
    UStaticMesh* Cube = LoadCube();
    if (Holder.World == nullptr || Cube == nullptr)
    {
        return FCommitted();
    }
    const PWArt::FScopedTestArt Art(bWithArt ? Cube : nullptr);
    PWLane::FLaneBlocks Copy = Blocks;
    AActor* Actor = nullptr;
    Copy.Commit(*Holder.World, *Cube, nullptr, OutInstances, &Actor);
    OutArt = Copy.LastArt();
    return Read(Actor);
}

static int32 Count(const PWLane::FLaneBlocks& Blocks)
{
    int32 Total = 0;
    for (int32 I = 0; I < PWLane::ColourCount; ++I)
    {
        Total += Blocks.NumOf(static_cast<PWLane::ELaneColour>(I));
    }
    return Total;
}

/** The two commits of one set of blocks: without art every block is drawn, with it the same things are solid. */
static void CheckBlocks(FAutomationTestBase& Test, const TCHAR* Name, const PWLane::FLaneBlocks& Blocks)
{
    int32 PlainInstances = 0;
    int32 ArtInstances = 0;
    PWLane::FLaneArtStats PlainArt;
    PWLane::FLaneArtStats Art;
    const FCommitted Plain = Commit(Blocks, false, PlainInstances, PlainArt);
    const FCommitted Dressed = Commit(Blocks, true, ArtInstances, Art);
    const int32 Total = Count(Blocks);
    Test.TestTrue(*FString::Printf(TEXT("%s: something asks for meshes"), Name), Blocks.PieceGroups().Num() > 0 && Art.Meshes > 0 && Art.Replaced > 0);
    Test.TestEqual(*FString::Printf(TEXT("%s: without art every block is drawn"), Name), Plain.Drawn.Num(), Total);
    Test.TestTrue(*FString::Printf(TEXT("%s: and no mesh is"), Name),
                  Plain.Meshes.IsEmpty() && PlainArt.Meshes == 0 && PlainArt.Replaced == 0 && PlainArt.Hidden == 0);
    Test.TestEqual(*FString::Printf(TEXT("%s: the reported count does not depend on the art"), Name), ArtInstances, PlainInstances);
    Test.TestEqual(*FString::Printf(TEXT("%s: it is the number of blocks"), Name), PlainInstances, Total);
    Test.TestEqual(*FString::Printf(TEXT("%s: every other block is still drawn"), Name), Dressed.Drawn.Num(), Total - Art.Replaced - Art.Hidden);
    Test.TestEqual(*FString::Printf(TEXT("%s: the meshes are placed"), Name), Dressed.Meshes.Num(), Art.Meshes);
    Test.TestTrue(*FString::Printf(TEXT("%s: a mesh never collides"), Name), Dressed.bMeshesTouchNothing);
    Test.TestTrue(*FString::Printf(TEXT("%s: exactly the same boxes are solid"), Name), SameBoxes(Plain.Solid, Dressed.Solid));
}

/** One wall with a window and a pot, with or without the scopes. */
static PWLane::FLaneBlocks SmallScene(bool bScopes)
{
    using PWLane::ELaneColour;
    PWLane::FLaneBlocks Blocks;
    const auto Pieces = [bScopes](const TCHAR* Id, const FVector& At)
    {
        return bScopes ? PWArt::PlacePieceAt(Id, At, FVector(0.0, -1.0, 0.0), PWLane::LaneTint(ELaneColour::WallCream)) : PWArt::FPiece();
    };
    Blocks.Box(ELaneColour::WallTeal, FVector(0.0, 0.0, 0.0), FVector(400.0, 20.0, 300.0));
    {
        const PWLane::FLanePieceScope Outer(Blocks, Pieces(TEXT("kit.street.compound_wall_200"), FVector(500.0, 0.0, 0.0)));
        Blocks.Box(ELaneColour::WallCream, FVector(400.0, 0.0, 0.0), FVector(600.0, 20.0, 220.0)); // solid: stays as hidden collision
        Blocks.Box(ELaneColour::TrimLight, FVector(400.0, -2.0, 220.0), FVector(600.0, 22.0, 226.0));
        {
            const PWLane::FLanePieceScope Inner(Blocks, Pieces(TEXT("kit.hall.barrier_post"), FVector(420.0, -30.0, 0.0)));
            Blocks.Wire(ELaneColour::WireBlack, FVector(410.0, -30.0, 0.0), FVector(430.0, -30.0, 90.0), 2.0);
            Blocks.PropCollision(FVector(410.0, -40.0, 0.0), FVector(430.0, -20.0, 90.0));
            Blocks.Barrier(FVector(400.0, -60.0, 0.0), FVector(600.0, -58.0, 200.0));
        }
        Blocks.Tilted(ELaneColour::Chrome, FVector(450.0, -5.0, 100.0), FVector(20.0, 2.0, 40.0), FRotator(0.0, 30.0, 0.0));
    }
    Blocks.Box(ELaneColour::PotTerracotta, FVector(700.0, 0.0, 0.0), FVector(730.0, 30.0, 30.0));
    return Blocks;
}
} // namespace PWArtTest

IMPLEMENT_SIMPLE_AUTOMATION_TEST(FPWArtScopesTest, "PerfectWorld.Art.Scopes",
                                 EAutomationTestFlags::EditorContext | EAutomationTestFlags::ProductFilter)

bool FPWArtScopesTest::RunTest(const FString& Parameters)
{
    using namespace PWArtTest;
    const PWLane::FLaneBlocks Scoped = SmallScene(true);
    const PWLane::FLaneBlocks Bare = SmallScene(false);
    TestEqual(TEXT("two scopes, two groups"), Scoped.PieceGroups().Num(), 2);
    TestEqual(TEXT("an unset piece opens nothing"), Bare.PieceGroups().Num(), 0);
    TestTrue(TEXT("the same blocking boxes with and without scopes"), SameBoxes(Scoped.BlockingBoxes(), Bare.BlockingBoxes()) && Scoped.BlockingBoxes().Num() == 2);

    int32 Instances = 0;
    PWLane::FLaneArtStats Art;
    const FCommitted Today = Commit(Bare, false, Instances, Art);
    const FCommitted Fallback = Commit(Scoped, false, Instances, Art);
    TestTrue(TEXT("without art the scopes change no component"), Fallback.Names == Today.Names);
    bool bSame = Fallback.Drawn.Num() == Today.Drawn.Num();
    for (int32 I = 0; I < Today.Drawn.Num() && bSame; ++I)
    {
        bSame = Fallback.Drawn[I].Equals(Today.Drawn[I], 0.001);
    }
    TestTrue(TEXT("and no block, in the same order"), bSame);
    CheckBlocks(*this, TEXT("small scene"), Scoped);

    const FCommitted Dressed = Commit(Scoped, true, Instances, Art);
    TestEqual(TEXT("one mesh for each scope"), Art.Meshes, 2);
    TestEqual(TEXT("the trim, the wire and the tilted box are replaced"), Art.Replaced, 3);
    TestEqual(TEXT("the wall is hidden and stays solid"), Art.Hidden, 1);
    TestTrue(TEXT("with art too"), SameBoxes(Dressed.Solid, Today.Solid));

    // Replacing named boxes afterwards is the same as having had a scope round them; collision that hugs a prop is never replaced.
    PWLane::FLaneBlocks After;
    After.Box(PWLane::ELaneColour::Chrome, FVector::ZeroVector, FVector(10.0, 10.0, 10.0));
    After.Box(PWLane::ELaneColour::Chrome, FVector(20.0, 0.0, 0.0), FVector(30.0, 10.0, 10.0));
    After.PropCollision(FVector::ZeroVector, FVector(30.0, 10.0, 10.0));
    TArray<PWArt::FPiece> Group;
    Group.Add(PWArt::PlacePieceAt(TEXT("kit.hall.barrier_post"), FVector::ZeroVector, FVector::RightVector));
    After.ReplaceBoxes({TPair<PWLane::ELaneColour, int32>(PWLane::ELaneColour::Chrome, 1), TPair<PWLane::ELaneColour, int32>(PWLane::ELaneColour::PropBlock, 0)}, Group);
    CheckBlocks(*this, TEXT("named boxes"), After);
    Commit(After, true, Instances, Art);
    TestTrue(TEXT("one block replaced, nothing solid"), Art.Replaced == 1 && Art.Hidden == 0);
    return true;
}

IMPLEMENT_SIMPLE_AUTOMATION_TEST(FPWArtTintTest, "PerfectWorld.Art.Tint", EAutomationTestFlags::EditorContext | EAutomationTestFlags::ProductFilter)

bool FPWArtTintTest::RunTest(const FString& Parameters)
{
    PWSchoolTest::FScTestWorld Holder;
    UStaticMesh* Cube = PWArtTest::LoadCube();
    if (!TestNotNull(TEXT("a test world"), Holder.World) || !TestNotNull(TEXT("the engine cube"), Cube))
    {
        return false;
    }
    const FLinearColor Cream = PWLane::LaneTint(PWLane::ELaneColour::WallCream);
    PWLane::FLaneBlocks Blocks;
    for (int32 I = 0; I < 2; ++I)
    {
        const FLinearColor Tint = I == 0 ? Cream : FLinearColor(0.0f, 0.0f, 0.0f, 0.0f);
        const PWLane::FLanePieceScope Scope(Blocks, PWArt::PlacePieceAt(TEXT("kit.hall.barrier_post"), FVector(100.0 * I, 0.0, 0.0), FVector::RightVector, Tint));
        Blocks.Box(PWLane::ELaneColour::Chrome, FVector(100.0 * I, 0.0, 0.0), FVector(100.0 * I + 6.0, 6.0, 90.0));
    }
    const PWArt::FScopedTestArt Art(Cube);
    int32 Instances = 0;
    AActor* Actor = nullptr;
    Blocks.Commit(*Holder.World, *Cube, nullptr, Instances, &Actor);
    const UInstancedStaticMeshComponent* Mesh = Actor != nullptr ? Actor->FindComponentByClass<UInstancedStaticMeshComponent>() : nullptr;
    if (!TestNotNull(TEXT("one mesh component"), Mesh))
    {
        return false;
    }
    TestEqual(TEXT("both posts are in it"), Mesh->GetInstanceCount(), 2);
    TestEqual(TEXT("three floats for each instance"), Mesh->PerInstanceSMCustomData.Num(), 6);
    if (Mesh->PerInstanceSMCustomData.Num() == 6)
    {
        TestTrue(TEXT("the first is cream"), FMath::IsNearlyEqual(Mesh->PerInstanceSMCustomData[0], Cream.R, 0.001f) &&
                                                 FMath::IsNearlyEqual(Mesh->PerInstanceSMCustomData[2], Cream.B, 0.001f));
        TestTrue(TEXT("the second keeps the mesh's own colours"), Mesh->PerInstanceSMCustomData[3] == 0.0f && Mesh->PerInstanceSMCustomData[5] == 0.0f);
    }
    return true;
}

IMPLEMENT_SIMPLE_AUTOMATION_TEST(FPWArtPlacesTest, "PerfectWorld.Art.Places", EAutomationTestFlags::EditorContext | EAutomationTestFlags::ProductFilter)

bool FPWArtPlacesTest::RunTest(const FString& Parameters)
{
    using namespace PWArtTest;
    const PWNsTest::FFixture& F = PWNsTest::Get();
    CheckBlocks(*this, TEXT("the lane"), F.Lane.Blocks);
    CheckBlocks(*this, TEXT("the neighbourhood"), F.Blocks);

    PWSchool::FScBuilt School;
    const PWSchool::FScCampus Campus = PWSchool::ScReadCampus();
    if (TestTrue(TEXT("the campus is built"), Campus.bValid && PWSchool::ScBuildCampus(School, Campus)))
    {
        const int32 Parts = School.Parts.Num();
        PWSchool::ScDressCampus(School);
        TestEqual(TEXT("dressing adds no part"), School.Parts.Num(), Parts);
        CheckBlocks(*this, TEXT("the school"), School.Blocks);
    }
    return true;
}

IMPLEMENT_SIMPLE_AUTOMATION_TEST(FPWArtAwakeningTest, "PerfectWorld.Art.AwakeningFloor",
                                 EAutomationTestFlags::EditorContext | EAutomationTestFlags::ProductFilter)

bool FPWArtAwakeningTest::RunTest(const FString& Parameters)
{
    using namespace PWArtTest;
    using namespace PWAwakening;
    FAwFloorLayout Layout;
    UStaticMesh* Cube = LoadCube();
    if (!TestTrue(TEXT("the floor is laid out"), AwBuildLayout(Layout, AwSiteFromCampus(), FAwCast())) || !TestNotNull(TEXT("the engine cube"), Cube))
    {
        return false;
    }
    TSet<int32> Taken;
    for (const FAwArtGroup& Group : AwDressParts(Layout.Parts))
    {
        for (const int32 I : Group.Parts)
        {
            TestFalse(TEXT("a part belongs to one group"), Taken.Contains(I));
            TestTrue(TEXT("invisible collision is never replaced"), Layout.Parts[I].Role != EAwRole::Prop);
            Taken.Add(I);
        }
    }
    TestTrue(TEXT("most of the floor has meshes"), Taken.Num() > 100);

    FCommitted Results[2];
    for (int32 WithArt = 0; WithArt < 2; ++WithArt)
    {
        PWSchoolTest::FScTestWorld Holder;
        if (!TestNotNull(TEXT("a test world"), Holder.World))
        {
            return false;
        }
        const PWArt::FScopedTestArt Art(WithArt != 0 ? Cube : nullptr);
        const FAwCommitResult Result = AwCommitParts(*Holder.World, Layout.Parts, *Cube, nullptr);
        TestEqual(TEXT("the reported count is the number of parts"), Result.Instances, Layout.Parts.Num());
        Results[WithArt] = Read(Result.Actor);
    }
    TestTrue(TEXT("without art every part is drawn and no mesh is"), Results[0].Drawn.Num() == Layout.Parts.Num() && Results[0].Meshes.IsEmpty());
    TestTrue(TEXT("with it the meshes are there and touch nothing"), Results[1].Meshes.Num() > 100 && Results[1].bMeshesTouchNothing);
    TestTrue(TEXT("exactly the same boxes are solid"), SameBoxes(Results[0].Solid, Results[1].Solid));
    return true;
}

#endif
