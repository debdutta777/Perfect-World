// The mesh pieces that may stand in for blocks, as plain data (PerfectWorldArtCatalogue.h, PerfectWorldLaneObjects.h): how a mesh is
// turned, how far it may be stretched, and that every id the layouts name exists and fits. PerfectWorldArtCommitTests.cpp covers what a
// commit does with them. Run in the editor under "PerfectWorld.Art".

#include "PerfectWorldArtCatalogue.h"

#include "Misc/AutomationTest.h"

#if WITH_DEV_AUTOMATION_TESTS

#include "PerfectWorldLaneBuildings.h"
#include "PerfectWorldLaneCareInterior.h"
#include "PerfectWorldLaneEndInteriors.h"
#include "PerfectWorldLaneObjects.h"
#include "PerfectWorldLaneTeaShop.h"
#include "PerfectWorldNeighbourhoodSink.h"

namespace PWArtTest
{
/** Mesh +Y looks out of the wall, mesh +X is Y cross Z, up stays up, and nothing is mirrored. */
static void CheckFrame(FAutomationTestBase& Test, const TCHAR* Name, const PWLane::FLaneFrame& Frame)
{
    const FQuat Turn = PWArt::FacingRotation(Frame.Front());
    const FVector X = Turn.RotateVector(FVector(1.0, 0.0, 0.0));
    const FVector Y = Turn.RotateVector(FVector(0.0, 1.0, 0.0));
    const FVector Z = Turn.RotateVector(FVector(0.0, 0.0, 1.0));
    Test.TestTrue(*FString::Printf(TEXT("%s: the front looks out of the wall"), Name), Y.Equals(-Frame.V, 0.001));
    Test.TestTrue(*FString::Printf(TEXT("%s: mesh X is Y cross Z"), Name), X.Equals(FVector::CrossProduct(-Frame.V, FVector::UpVector), 0.001));
    Test.TestTrue(*FString::Printf(TEXT("%s: up stays up"), Name), Z.Equals(FVector::UpVector, 0.001));
    // Mesh X runs along the frontage, one way or the other; a frame that runs the other way must not turn into a mirrored mesh.
    Test.TestTrue(*FString::Printf(TEXT("%s: mesh X runs along the frontage"), Name), FMath::IsNearlyEqual(FMath::Abs(X | Frame.U), 1.0, 0.001));
    Test.TestTrue(*FString::Printf(TEXT("%s: a pure rotation"), Name), FVector::DotProduct(FVector::CrossProduct(X, Y), Z) > 0.999);

    // A window-sized wall rectangle keeps its pivot on the wall plane, at the middle of its foot, whichever way the frame runs.
    const PWArt::FPiece Piece = PWArt::PlacePiece(TEXT("kit.hall.wall_panel_200x520"), Frame.Env(100.0, 310.0, 0.0, 0.0, 20.0, 540.0), Frame.Front());
    Test.TestTrue(*FString::Printf(TEXT("%s: the piece is placed"), Name), Piece.IsSet());
    Test.TestTrue(*FString::Printf(TEXT("%s: the pivot is on the wall"), Name), Piece.At.GetLocation().Equals(Frame.Pt(205.0, 0.0, 20.0), 0.01));
    Test.TestTrue(*FString::Printf(TEXT("%s: stretched along the wall only"), Name), Piece.At.GetScale3D().Equals(FVector(1.05, 1.0, 1.0), 0.001));
}
} // namespace PWArtTest

IMPLEMENT_SIMPLE_AUTOMATION_TEST(FPWArtTransformTest, "PerfectWorld.Art.Transform",
                                 EAutomationTestFlags::EditorContext | EAutomationTestFlags::ProductFilter)

bool FPWArtTransformTest::RunTest(const FString& Parameters)
{
    PWArtTest::CheckFrame(*this, TEXT("lane, +Y side"), PWLane::MakeLaneFrame(0.0, 520.0, FVector(1.0, 0.0, 0.0), FVector(0.0, 1.0, 0.0)));
    PWArtTest::CheckFrame(*this, TEXT("lane, -Y side"), PWLane::MakeLaneFrame(0.0, -520.0, FVector(1.0, 0.0, 0.0), FVector(0.0, -1.0, 0.0)));
    PWArtTest::CheckFrame(*this, TEXT("west end hall"), PWLane::MakeLaneEndBuilding(PWLane::LE::EndHall::CommunityHall).Frame);
    PWArtTest::CheckFrame(*this, TEXT("east end hall"), PWLane::MakeLaneEndBuilding(PWLane::LE::EndHall::MarketHall).Frame);
    PWNs::FNsRect Lot;
    Lot.X0 = 1000.0;
    Lot.Y0 = 2000.0;
    Lot.X1 = 1700.0;
    Lot.Y1 = 2900.0;
    const TPair<PWNs::ENsFace, const TCHAR*> Faces[] = {{PWNs::ENsFace::PlusY, TEXT("neighbourhood, +Y face")},
                                                        {PWNs::ENsFace::MinusY, TEXT("neighbourhood, -Y face")},
                                                        {PWNs::ENsFace::PlusX, TEXT("neighbourhood, +X face")},
                                                        {PWNs::ENsFace::MinusX, TEXT("neighbourhood, -X face")}};
    for (const TPair<PWNs::ENsFace, const TCHAR*>& Face : Faces)
    {
        double Width = 0.0;
        double Depth = 0.0;
        PWArtTest::CheckFrame(*this, Face.Value, PWNs::NsFaceFrame(Lot, Face.Key, Width, Depth));
    }
    for (const FVector& Heading : {FVector(1.0, 0.0, 0.0), FVector(-1.0, 0.0, 0.0), FVector(0.0, 1.0, 0.0), FVector(0.0, -1.0, 0.0)})
    {
        TestTrue(TEXT("a vehicle drives along its mesh +X"), PWArt::HeadingRotation(Heading).RotateVector(FVector(1.0, 0.0, 0.0)).Equals(Heading, 0.001));
    }
    return true;
}

IMPLEMENT_SIMPLE_AUTOMATION_TEST(FPWArtFitTest, "PerfectWorld.Art.Fit", EAutomationTestFlags::EditorContext | EAutomationTestFlags::ProductFilter)

bool FPWArtFitTest::RunTest(const FString& Parameters)
{
    const FVector Nominal(100.0, 40.0, 200.0);
    FVector Scale;
    TestTrue(TEXT("the same size"), PWArt::FitPiece(Nominal, Nominal, Scale) && Scale.Equals(FVector::OneVector, 0.0001));
    TestTrue(TEXT("14% more on every axis"), PWArt::FitPiece(Nominal * 1.14, Nominal, Scale) && Scale.Equals(FVector(1.14, 1.14, 1.14), 0.0001));
    TestTrue(TEXT("14% less on every axis"), PWArt::FitPiece(Nominal * 0.86, Nominal, Scale));
    TestFalse(TEXT("16% wider is refused"), PWArt::FitPiece(FVector(116.0, 40.0, 200.0), Nominal, Scale));
    TestFalse(TEXT("16% shallower is refused"), PWArt::FitPiece(FVector(100.0, 33.6, 200.0), Nominal, Scale));
    TestFalse(TEXT("16% taller is refused"), PWArt::FitPiece(FVector(100.0, 40.0, 232.0), Nominal, Scale));
    TestTrue(TEXT("an axis without a wanted size stays as modelled"),
             PWArt::FitPiece(FVector(110.0, 0.0, 0.0), Nominal, Scale) && Scale.Equals(FVector(1.1, 1.0, 1.0), 0.0001));
    TestFalse(TEXT("an unknown id places nothing"), PWArt::PlacePieceAt(TEXT("kit.no.such_piece"), FVector::ZeroVector, FVector::RightVector).IsSet());
    TestEqual(TEXT("a run that is far too short is empty"),
              PWArt::TilePiece(TEXT("kit.hall.barrier_rail_200"), FBox(FVector(0.0, 0.0, 0.0), FVector(60.0, 4.0, 90.0)), FVector::RightVector).Num(), 0);
    TestEqual(TEXT("seven metres is four rails"),
              PWArt::TilePiece(TEXT("kit.hall.barrier_rail_200"), FBox(FVector(0.0, 0.0, 0.0), FVector(700.0, 4.0, 90.0)), FVector::RightVector).Num(), 4);
    return true;
}

IMPLEMENT_SIMPLE_AUTOMATION_TEST(FPWArtCatalogueTest, "PerfectWorld.Art.Catalogue",
                                 EAutomationTestFlags::EditorContext | EAutomationTestFlags::ProductFilter)

bool FPWArtCatalogueTest::RunTest(const FString& Parameters)
{
    TSet<FName> Seen;
    for (const PWArt::FPieceSpec& Spec : PWArt::AllPieces())
    {
        const FName Id(Spec.Id);
        TestFalse(*FString::Printf(TEXT("%s is listed once"), Spec.Id), Seen.Contains(Id));
        Seen.Add(Id);
        TestTrue(*FString::Printf(TEXT("%s is a kit id"), Spec.Id), FString(Spec.Id).StartsWith(TEXT("kit.")));
        TestTrue(*FString::Printf(TEXT("%s has a package"), Spec.Id), PWArt::PieceAssetPath(Spec.Id).StartsWith(TEXT("/Game/PW/Kit/SM_")));
    }
    TestEqual(TEXT("the path rule"), PWArt::PieceAssetPath(TEXT("kit.window.shuttered")), FString(TEXT("/Game/PW/Kit/SM_window_shuttered")));

    // The rooms written as tables: every named object has a mesh that fits, and every name a row uses is in the table.
    const PWLane::FLaneFrame Frame = PWLane::MakeLaneFrame(0.0, 0.0, FVector(1.0, 0.0, 0.0), FVector(0.0, 1.0, 0.0));
    const auto CheckTable = [&](const TCHAR* Room, TConstArrayView<PWLane::FLaneObject> Objects)
    {
        for (const PWLane::FLaneObject& Object : Objects)
        {
            TestTrue(*FString::Printf(TEXT("%s: %s fits %s"), Room, Object.Piece, Object.Name), !PWLane::ObjectPieces(Object, Frame, 15.0).IsEmpty());
        }
    };
    CheckTable(TEXT("care home"), PWLane::CareData::ObjectTable);
    CheckTable(TEXT("tea shop"), PWLane::TeaShopData::ObjectTable);
    return true;
}

#endif // WITH_DEV_AUTOMATION_TESTS
