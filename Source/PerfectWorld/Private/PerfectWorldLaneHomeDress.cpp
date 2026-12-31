#include "PerfectWorldLaneHomeDress.h"

#include "Engine/World.h"
#include "PerfectWorldHomeDressing.h"
#include "PerfectWorldLaneCareInterior.h"

namespace PWLane
{
namespace
{
// Family home: sleeping room U 25-374, V 443-875; living room U 25-614, V 25-431; entry U 626-975, V 25-431.
constexpr FHomeDressItem HdFamily[] = {
    {TEXT("kit.homeroom.trim_sleeping"), 199.5, 659.0, 0.0, 0.0, -1.0},
    {TEXT("kit.homeroom.trim_living"), 319.5, 228.0, 0.0, 0.0, -1.0},
    {TEXT("kit.homeroom.trim_entry"), 800.5, 228.0, 0.0, 0.0, -1.0},
    {TEXT("kit.homeroom.trim_kitchen"), 560.0, 659.0, 0.0, 0.0, -1.0},
    // Sleeping room: the window wall, the west wall over the bed, the east wall, the floor.
    {TEXT("kit.homeroom.curtain_side"), 300.0, 875.0, 75.0, 0.0, -1.0},
    {TEXT("kit.homeroom.hanging_planter"), 168.0, 828.0, 274.0, 0.0, -1.0},
    {TEXT("kit.homeroom.picture_dome"), 72.0, 875.0, 132.0, 0.0, -1.0},
    {TEXT("kit.homeroom.shelf_books"), 25.0, 690.0, 134.0, 1.0, 0.0},
    {TEXT("kit.homeroom.picture_child"), 25.0, 530.0, 156.0, 1.0, 0.0},
    {TEXT("kit.homeroom.wall_lamp"), 374.0, 780.0, 190.0, -1.0, 0.0},
    {TEXT("kit.homeroom.picture_flower"), 374.0, 715.0, 128.0, -1.0, 0.0},
    {TEXT("kit.homeroom.hooks_tote"), 374.0, 636.0, 168.0, -1.0, 0.0},
    {TEXT("kit.homeroom.mat_reed"), 212.0, 655.0, 0.0, 1.0, 0.03},
    {TEXT("kit.homeroom.gamcha_chair"), 296.0, 779.0, 0.0, 0.0, 1.0},
    {TEXT("kit.homeroom.basket_stool"), 262.0, 842.0, 0.0, 0.0, -1.0},
    {TEXT("kit.homeroom.plant_pot"), 262.0, 879.5, 75.0, 0.3, -1.0},
    {TEXT("kit.home.switchboard"), 122.0, 443.0, 130.0, 0.0, 1.0},
    // Living room and entry: curtains over the street windows, a picture, a plant.
    {TEXT("kit.home.window_curtain_pair"), 170.0, 25.0, 75.0, 0.0, 1.0, 0, 2},
    {TEXT("kit.home.window_curtain_pair"), 450.0, 25.0, 75.0, 0.0, 1.0, 0, 2},
    {TEXT("kit.home.window_curtain_pair"), 880.0, 25.0, 75.0, 0.0, 1.0, 0, 2},
    {TEXT("kit.homeroom.picture_river"), 614.0, 170.0, 136.0, -1.0, 0.0},
    {TEXT("kit.homeroom.picture_flower"), 25.0, 285.0, 185.0 - 45.0, 1.0, 0.0},
    {TEXT("kit.homeroom.hanging_planter"), 60.0, 62.0, 274.0, 0.0, 1.0},
    {TEXT("kit.home.switchboard"), 300.0, 431.0, 130.0, 0.0, -1.0},
    {TEXT("kit.homeroom.wall_lamp"), 320.0, 431.0, 196.0, 0.0, -1.0},
    {TEXT("kit.homeroom.clock_wall"), 310.0, 25.0, 178.0, 0.0, 1.0},
    // Entry: a mirror by the way out, a printed cloth over the stair's floor, a plant in the window. Kitchen and washroom.
    {TEXT("kit.homeroom.mirror_shelf"), 975.0, 262.0, 104.0, -1.0, 0.0},
    {TEXT("kit.homeroom.textile_tree"), 975.0, 135.0, 108.0, -1.0, 0.0, 0, 3},
    {TEXT("kit.homeroom.veg_basket"), 420.0, 636.0, 90.0, 1.0, 0.0},
    {TEXT("kit.homeroom.towel_rail"), 746.0, 655.0, 152.0, 1.0, 0.0},
    {TEXT("kit.homeroom.soap_dish"), 966.0, 540.0, 90.0, -1.0, 0.0},
    // What better means bring. Everything lies flat, hangs or stands on furniture: no rank changes where one can walk.
    {TEXT("kit.homeroom.cushions_divan"), 62.0, 185.0, 0.0, 1.0, 0.0, 2, 4},
    {TEXT("kit.homeroom.table_runner"), 360.0, 85.0, 76.0, 0.0, 1.0, 2, 4},
    {TEXT("kit.homeroom.vase_flowers"), 360.0, 66.0, 76.4, 0.0, 1.0, 3, 4},
    {TEXT("kit.homeroom.rug_jute"), 246.0, 246.0, 0.7, 0.0, 1.0, 3, 4},
    {TEXT("kit.homeroom.pendant_cane"), 360.0, 85.0, 274.0, 0.0, 1.0, 3, 4},
    {TEXT("kit.homeroom.curtain_print"), 170.0, 25.0, 75.0, 0.0, 1.0, 3, 4},
    {TEXT("kit.homeroom.curtain_print"), 450.0, 25.0, 75.0, 0.0, 1.0, 3, 4},
    {TEXT("kit.homeroom.curtain_print"), 880.0, 25.0, 75.0, 0.0, 1.0, 3, 4},
    {TEXT("kit.homeroom.skin_living_3"), 319.5, 228.0, 0.0, 0.0, -1.0, 3, 3},
    {TEXT("kit.homeroom.skin_sleeping_3"), 199.5, 659.0, 0.0, 0.0, -1.0, 3, 3},
    {TEXT("kit.homeroom.skin_entry_3"), 800.5, 228.0, 0.0, 0.0, -1.0, 3, 3},
    {TEXT("kit.homeroom.skin_living_4"), 319.5, 228.0, 0.0, 0.0, -1.0, 4, 4},
    {TEXT("kit.homeroom.skin_sleeping_4"), 199.5, 659.0, 0.0, 0.0, -1.0, 4, 4},
    {TEXT("kit.homeroom.skin_entry_4"), 800.5, 228.0, 0.0, 0.0, -1.0, 4, 4},
    {TEXT("kit.homeroom.textile_abstract"), 975.0, 128.0, 92.0, -1.0, 0.0, 4, 4},
    {TEXT("kit.homeroom.sconce_globe"), 25.0, 102.0, 176.0, 1.0, 0.0, 4, 4},
    {TEXT("kit.homeroom.sconce_globe"), 25.0, 268.0, 176.0, 1.0, 0.0, 4, 4},
};

// Children's home: dormitory U 25-814, V 513-875; entry U 25-500, V 25-501; common room U 512-1075, V 25-501.
constexpr FHomeDressItem HdCare[] = {
    {TEXT("kit.homeroom.trim_dormitory"), 419.5, 694.0, 0.0, 0.0, -1.0},
    {TEXT("kit.homeroom.trim_care_entry"), 262.5, 263.0, 0.0, 0.0, -1.0},
    {TEXT("kit.homeroom.trim_care_common"), 793.5, 263.0, 0.0, 0.0, -1.0},
    // Dormitory: two windows, a lamp between them, the resident's corner by bed 2.
    {TEXT("kit.homeroom.curtain_side"), 250.0, 875.0, 75.0, 0.0, -1.0},
    {TEXT("kit.homeroom.curtain_side"), 620.0, 875.0, 75.0, 0.0, -1.0},
    {TEXT("kit.homeroom.wall_lamp"), 355.0, 875.0, 189.0, 0.0, -1.0},
    {TEXT("kit.homeroom.picture_flower"), 437.0, 875.0, 128.0, 0.0, -1.0},
    {TEXT("kit.homeroom.picture_river"), 756.0, 875.0, 132.0, 0.0, -1.0},
    {TEXT("kit.homeroom.hanging_planter"), 160.0, 838.0, 274.0, 0.0, -1.0},
    {TEXT("kit.homeroom.hanging_planter"), 520.0, 842.0, 274.0, 1.0, -0.4},
    {TEXT("kit.homeroom.picture_dome"), 25.0, 610.0, 132.0, 1.0, 0.0},
    {TEXT("kit.homeroom.plant_pot"), 585.0, 879.5, 75.0, 0.3, -1.0},
    {TEXT("kit.homeroom.mat_reed"), 345.0, 586.0, 0.0, 0.04, -1.0},
    {TEXT("kit.homeroom.picture_child"), 505.0, 513.0, 150.0, 0.0, 1.0},
    {TEXT("kit.homeroom.hooks_tote"), 610.0, 513.0, 168.0, 0.0, 1.0},
    {TEXT("kit.homeroom.picture_dome"), 814.0, 640.0, 138.0, -1.0, 0.0},
    // Entry and common room.
    {TEXT("kit.home.window_curtain_pair"), 95.0, 25.0, 75.0, 0.0, 1.0},
    {TEXT("kit.home.window_curtain_pair"), 600.0, 25.0, 75.0, 0.0, 1.0},
    {TEXT("kit.home.window_curtain_pair"), 755.0, 25.0, 75.0, 0.0, 1.0},
    {TEXT("kit.homeroom.picture_river"), 700.0, 501.0, 140.0, 0.0, -1.0},
    {TEXT("kit.homeroom.picture_pond"), 912.0, 501.0, 128.0, 0.0, -1.0},
    {TEXT("kit.homeroom.picture_flower"), 512.0, 300.0, 132.0, 1.0, 0.0},
    {TEXT("kit.homeroom.hanging_planter"), 548.0, 462.0, 274.0, 1.0, -0.5},
    {TEXT("kit.homeroom.textile_tree"), 500.0, 118.0, 108.0, -1.0, 0.0},
    {TEXT("kit.homeroom.mirror_shelf"), 500.0, 330.0, 104.0, -1.0, 0.0},
};

constexpr double HdCourtX0 = -1820.0;
constexpr double HdCourtX1 = 650.0;
constexpr double HdHouseY = -2020.0; // the fronts of the two neighbour houses

/** One neighbour house: the mesh, or a painted block with dark windows. */
void HdHouse(FLaneBlocks& K, const TCHAR* Piece, ELaneColour Wall, double Centre, double Width)
{
    const FLaneFrame F = MakeLaneFrame(Centre - 0.5 * Width, HdHouseY, FVector(1.0, 0.0, 0.0), FVector(0.0, -1.0, 0.0));
    const FLanePieceScope Art(K, PWArt::PlacePieceAt(Piece, F.Pt(0.5 * Width, 0.0, 0.0), F.Front()));
    F.Add(K, Wall, 0.0, Width, 0.0, 500.0, 0.0, 1040.0);
    F.Add(K, ELaneColour::Plinth, 0.0, Width, -4.0, 0.0, 0.0, 55.0);
    for (int32 Storey = 0; Storey < 3; ++Storey)
    {
        for (int32 Column = 0; Column < 5; ++Column)
        {
            const double Uc = Width * (Column + 0.5) / 5.0;
            const double W = 150.0 + 330.0 * Storey;
            F.Add(K, ELaneColour::ShutterGreen, Uc - 60.0, Uc + 60.0, -4.0, 0.0, W, W + 150.0);
        }
    }
}

void HdPlant(FLaneBlocks& K, const TCHAR* Piece, double X, double Y, double Turn, double Half, double Height)
{
    const FVector Foot(X, Y, GroundZ);
    const FLanePieceScope Art(K, PWArt::PlacePieceAt(Piece, Foot, FVector(FMath::Sin(Turn), FMath::Cos(Turn), 0.0)));
    K.Box(ELaneColour::LeafDark, Foot + FVector(-Half, -Half, Height > 200.0 ? 0.45 * Height : 0.0), Foot + FVector(Half, Half, Height));
    if (Height > 200.0)
    {
        K.Box(ELaneColour::Trunk, Foot + FVector(-8.0, -8.0, 0.0), Foot + FVector(8.0, 8.0, 0.45 * Height));
    }
}
} // namespace

TConstArrayView<FHomeDressItem> FamilyDressItems()
{
    return MakeArrayView(HdFamily);
}

TConstArrayView<FHomeDressItem> CareDressItems()
{
    return MakeArrayView(HdCare);
}

FLaneFrame FamilyHomeFrame()
{
    return MakeLaneFrame(-300.0, -400.0, FVector(1.0, 0.0, 0.0), FVector(0.0, -1.0, 0.0));
}

FLaneFrame CareHomeFrame()
{
    return MakeLaneFrame(-1400.0, -400.0, FVector(1.0, 0.0, 0.0), FVector(0.0, -1.0, 0.0));
}

TArray<PWArt::FPiece> HomeWindowPieces(const FVector& Face, const FVector& Inner, double HalfWidth, double Height)
{
    TArray<PWArt::FPiece> Out;
    const bool bWide = FMath::IsNearlyEqual(HalfWidth, 60.0) && FMath::IsNearlyEqual(Height, 135.0);
    if (bWide || (FMath::IsNearlyEqual(HalfWidth, 30.0) && FMath::IsNearlyEqual(Height, 60.0)))
    {
        Out.Add(PWArt::PlacePieceAt(bWide ? TEXT("kit.homeroom.window_set") : TEXT("kit.homeroom.window_vent"), Face, Inner));
        Out.Add(PWArt::PlacePieceAt(bWide ? TEXT("kit.homeroom.window_glass") : TEXT("kit.homeroom.window_vent_glass"), Face, Inner));
    }
    return Out;
}

PWArt::FPiece HomeDoorFramePiece(const FVector& MidWall, const FVector& Inner, double Wall)
{
    return PWArt::PlacePieceAt(Wall > 20.0 ? TEXT("kit.homeroom.door_frame_deep") : TEXT("kit.homeroom.door_frame"), MidWall, Inner);
}

PWArt::FPiece HomeStairCloth(const FLaneFrame& Frame, const FHomeStairSpec& Stair)
{
    return PWArt::PlacePieceAt(TEXT("kit.homeroom.durrie_hall"), Frame.Pt(0.5 * (Stair.U0 + Stair.U1), 0.5 * (Stair.V0 + Stair.V1), HomeFloorW), Frame.U);
}

TArray<FHomeClockSpot> HomeClockSpots()
{
    const FLaneFrame Family = FamilyHomeFrame();
    const FLaneFrame Care = CareHomeFrame();
    return {FHomeClockSpot{Family.Pt(310.0, 25.0, HomeFloorW + 178.0), Family.V}, FHomeClockSpot{Care.Pt(500.0, 210.0, HomeFloorW + 205.0), -Care.U}};
}

PWArt::FPiece HomeFanBodyPiece(const FLaneFrame& Frame, const FHomeFanSpec& Fan)
{
    return PWArt::PlacePieceAt(TEXT("kit.home.ceiling_fan_body"), Frame.Pt(Fan.U, Fan.V, HomeCeilingW), Frame.Front());
}

bool HomeCourtTakesLot(int32 Sign, int32 SeedBase, double X0, double X1)
{
    return Sign == -1 && SeedBase == 2000 && X0 > HdCourtX0 - 1.0 && X1 < HdCourtX1 + 1.0;
}

void BuildHomeCourt(FLaneScene& S)
{
    FLaneBlocks& K = S.Blocks;
    HdHouse(K, TEXT("kit.homecourt.house_ochre"), ELaneColour::WallOchre, 0.0, 1200.0);
    HdHouse(K, TEXT("kit.homecourt.house_rose"), ELaneColour::WallPink, -1180.0, 1100.0);
    for (double X = HdCourtX0 + 250.0; X < HdCourtX1; X += 480.0)
    {
        const FVector Foot(X, -1770.0, GroundZ);
        const FLanePieceScope Art(K, PWArt::PlacePieceAt(TEXT("kit.homecourt.garden_wall"), Foot, FVector(0.0, 1.0, 0.0)));
        K.Box(ELaneColour::Concrete, Foot + FVector(-240.0, -11.0, 0.0), Foot + FVector(240.0, 11.0, 60.0));
        K.Box(ELaneColour::TrimDark, Foot + FVector(-240.0, -2.0, 110.0), Foot + FVector(240.0, 2.0, 116.0));
    }
    // Trees and shrubs: green to the left of each bedroom window as one looks out, the house to the right.
    HdPlant(K, TEXT("kit.mahakaran.tree_small"), -190.0, -1580.0, 0.7, 150.0, 520.0);
    HdPlant(K, TEXT("kit.mahakaran.tree_small"), -1330.0, -1590.0, 2.6, 150.0, 520.0);
    HdPlant(K, TEXT("kit.renewtrees.neem_l0"), -620.0, -1880.0, 1.1, 300.0, 950.0);
    int32 Index = 0;
    for (const double X : {-1690.0, -1540.0, -1420.0, -1240.0, -1120.0, -985.0, -860.0, -700.0, -540.0, -330.0, -90.0, 95.0, 235.0, 400.0, 560.0})
    {
        static const TCHAR* const Shrubs[] = {TEXT("kit.mahakaran.bush_round"), TEXT("kit.mahakaran.bush_low"), TEXT("kit.mahakaran.bush_flower")};
        HdPlant(K, Shrubs[Index % 3], X, -1705.0 + 34.0 * ((Index * 7) % 3), 1.7 * Index, 45.0, 80.0);
        ++Index;
    }
    for (const double X : {-1010.0, -640.0, 150.0, 480.0})
    {
        HdPlant(K, TEXT("kit.homecourt.pots"), X, -1590.0, 0.05, 40.0, 70.0);
    }
}

void SpawnHomeDressing(UWorld& World)
{
    FActorSpawnParameters Params;
    Params.SpawnCollisionHandlingOverride = ESpawnActorCollisionHandlingMethod::AlwaysSpawn;
    if (APWHomeDressing* const Dressing = World.SpawnActor<APWHomeDressing>(FVector::ZeroVector, FRotator::ZeroRotator, Params))
    {
        Dressing->Build();
    }
}
} // namespace PWLane
