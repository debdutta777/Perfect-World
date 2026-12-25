#include "PerfectWorldLaneFacadeParts.h"

namespace PWLane
{
PWArt::FPiece WindowPiece(const FLaneFrame& F, double Uc, double Z, EWindowLook Look, bool bLit)
{
    const TCHAR* Id = TEXT("kit.window.shutters_closed");
    if (Look == EWindowLook::Shuttered)
    {
        Id = bLit ? TEXT("kit.window.shuttered_lit") : TEXT("kit.window.shuttered_dusk");
    }
    else if (Look == EWindowLook::Plain)
    {
        Id = bLit ? TEXT("kit.window.plain_lit") : TEXT("kit.window.plain_dusk");
    }
    return PWArt::PlacePiece(Id, F.Env(Uc - 60.0, Uc + 60.0, 0.0, 0.0, Z + 75.0, Z + 210.0), F.Front());
}

PWArt::FPiece BalconyDoorPiece(const FLaneFrame& F, double Uc, double Z)
{
    return PWArt::PlacePieceAt(TEXT("kit.door.balcony_louvred"), F.Pt(Uc, 0.0, Z), F.Front());
}

PWArt::FPiece BalconyPiece(const FLaneFrame& F, double Uc, double Z)
{
    return PWArt::PlacePiece(TEXT("kit.balcony.iron"), F.Env(Uc - 88.0, Uc + 88.0, -100.0, 0.0, Z, Z + 100.0), F.Front());
}

PWArt::FPiece WindowAcPiece(const FLaneFrame& F, double Uc, double Z)
{
    return PWArt::PlacePiece(TEXT("kit.wall.window_ac"), F.Env(Uc - 30.0, Uc + 30.0, -34.0, 0.0, Z + 22.0, Z + 67.0), F.Front());
}

PWArt::FPiece FarWindowPiece(const FLaneFrame& F, double Uc, double Z)
{
    return PWArt::PlacePiece(TEXT("kit.facade.window_far"), F.Env(Uc - 60.0, Uc + 60.0, 0.0, 0.0, Z + 75.0, Z + 210.0), F.Front());
}

PWArt::FPiece RoofTankPiece(const FLaneFrame& F, double Uc, double Vc, double H)
{
    return PWArt::PlacePiece(TEXT("kit.roof.water_tank"), F.Env(Uc - 65.0, Uc + 65.0, Vc - 65.0, Vc + 65.0, H, H + 160.0), F.Front());
}

PWArt::FPiece RoofStairRoomPiece(const FLaneFrame& F, double Uc, double Vc, double H, ELaneColour Wall)
{
    return PWArt::PlacePiece(TEXT("kit.facade.roof_stair_room"),
                             F.Env(Uc - 130.0, Uc + 130.0, Vc - 120.0, Vc + 120.0, H, H + 235.0), F.Front(), LaneTint(Wall));
}

PWArt::FPiece RoofAerialPiece(const FLaneFrame& F, double Uc, double Vc, double H)
{
    return PWArt::PlacePieceAt(TEXT("kit.facade.roof_aerial"), F.Pt(Uc, Vc, H), F.Front());
}

TArray<PWArt::FPiece> ShutterPieces(const FLaneFrame& F, double U0, double U1, double Z0, double Z1)
{
    static const TCHAR* const Ids[] = {TEXT("kit.facade.shutter_closed_a"), TEXT("kit.facade.shutter_closed_b")};
    return PWArt::TileBest(Ids, F.Env(U0, U1, 0.0, 0.0, Z0, Z1), F.Front());
}

TArray<PWArt::FPiece> AwningPieces(const FLaneFrame& F, double U0, double U1, double Reach, double GroundW)
{
    static const TCHAR* const Ids[] = {TEXT("kit.facade.awning_canvas_260"), TEXT("kit.facade.awning_canvas_220"),
                                       TEXT("kit.facade.awning_canvas_300")};
    // Never scaled in height: the valance hem is modelled at exactly 210 above the footpath, the headroom contract.
    return PWArt::TileBest(Ids, F.Env(U0, U1, -Reach, 0.0, GroundW, GroundW), F.Front());
}

namespace
{
// File-local names start with Fp (facade parts): the module builds in unity blobs.
/**
 * A window, to the contract in ASSET_PIPELINE.md: a 120 x 135 opening with its sill 75 above the room floor, a pale
 * sill slab, a 45 cm chhajja (concrete sunshade) above, glass (warm if someone is up), mullions, and green shutters
 * on some buildings. Z is the finished floor level of the room (FLaneBuilding::FloorZ).
 */
void FpWindow(FLaneBlocks& K, const FLaneFrame& F, double Uc, double Z, bool bLit, bool bShutters)
{
    constexpr double SillZ = 75.0;
    constexpr double TopZ = SillZ + 135.0;
    const FLanePieceScope Art(K, WindowPiece(F, Uc, Z, bShutters ? EWindowLook::Shuttered : EWindowLook::Plain, bLit));
    F.Add(K, ELaneColour::TrimDark, Uc - 60.0, Uc + 60.0, -3.0, 0.0, Z + SillZ, Z + TopZ);
    F.Add(K, bLit ? ELaneColour::GlassLit : ELaneColour::GlassDusk, Uc - 53.0, Uc + 53.0, -5.0, -3.0, Z + SillZ + 7.0, Z + TopZ - 7.0);
    F.Add(K, ELaneColour::TrimDark, Uc - 2.0, Uc + 2.0, -7.0, -4.0, Z + SillZ + 7.0, Z + TopZ - 7.0);
    F.Add(K, ELaneColour::TrimDark, Uc - 53.0, Uc + 53.0, -7.0, -4.0, Z + 140.0, Z + 144.0);
    F.Add(K, ELaneColour::TrimLight, Uc - 66.0, Uc + 66.0, -9.0, -2.0, Z + SillZ - 8.0, Z + SillZ);
    F.Add(K, ELaneColour::TrimLight, Uc - 70.0, Uc + 70.0, -45.0, 0.0, Z + TopZ + 2.0, Z + TopZ + 8.0);
    if (bShutters)
    {
        F.Add(K, ELaneColour::ShutterGreen, Uc - 96.0, Uc - 60.0, -5.0, 0.0, Z + SillZ, Z + TopZ);
        F.Add(K, ELaneColour::ShutterGreen, Uc + 60.0, Uc + 96.0, -5.0, 0.0, Z + SillZ, Z + TopZ);
    }
}

/** A balcony: door, slab, railing with balusters, and sometimes a pot plant and washing on the rail. Z is the room's floor level. */
void FpBalcony(FLaneBlocks& K, const FLaneFrame& F, double Uc, double Z, uint32 R)
{
    // A 90 x 210 door (the leaf is the clear opening) in a 7 cm frame, standing on the slab.
    {
        const FLanePieceScope Art(K, BalconyDoorPiece(F, Uc, Z));
        F.Add(K, ELaneColour::TrimDark, Uc - 52.0, Uc + 52.0, -3.0, 0.0, Z + 2.0, Z + 219.0);
        F.Add(K, ELaneColour::DoorWood, Uc - 45.0, Uc + 45.0, -5.0, -3.0, Z + 2.0, Z + 212.0);
        F.Add(K, ELaneColour::TrimDark, Uc - 2.0, Uc + 2.0, -8.0, -5.0, Z + 2.0, Z + 212.0);
        F.Add(K, (R & 4u) != 0u ? ELaneColour::GlassLit : ELaneColour::GlassDusk, Uc - 34.0, Uc + 34.0, -7.0, -5.0, Z + 120.0, Z + 198.0);
    }

    // The slab, and a 100 cm railing: top rail at 100, a mid rail, and balusters.
    {
        const FLanePieceScope Art(K, BalconyPiece(F, Uc, Z));
        F.Add(K, ELaneColour::Concrete, Uc - 88.0, Uc + 88.0, -100.0, 0.0, Z - 14.0, Z);
        F.Add(K, ELaneColour::Rail, Uc - 88.0, Uc + 88.0, -100.0, -94.0, Z + 92.0, Z + 100.0);
        F.Add(K, ELaneColour::Rail, Uc - 88.0, Uc + 88.0, -100.0, -96.0, Z + 50.0, Z + 55.0);
        F.Add(K, ELaneColour::Rail, Uc - 88.0, Uc - 82.0, -100.0, 0.0, Z + 92.0, Z + 100.0);
        F.Add(K, ELaneColour::Rail, Uc + 82.0, Uc + 88.0, -100.0, 0.0, Z + 92.0, Z + 100.0);
        for (int32 I = 0; I < 6; ++I)
        {
            const double A = Uc - 80.0 + I * 31.0;
            F.Add(K, ELaneColour::Rail, A, A + 4.0, -100.0, -96.0, Z, Z + 92.0);
        }
    }

    if ((R & 1u) != 0u)
    {
        const FLanePieceScope Art(K, PWArt::PlacePiece(TEXT("kit.plant.pot_b"), F.Env(Uc - 84.0, Uc - 48.0, -94.0, -58.0, Z, Z + 76.0), F.Front()));
        F.Add(K, ELaneColour::PotTerracotta, Uc - 80.0, Uc - 52.0, -90.0, -62.0, Z, Z + 28.0);
        F.Add(K, ELaneColour::LeafDark, Uc - 84.0, Uc - 48.0, -94.0, -58.0, Z + 28.0, Z + 76.0);
    }
    if (((R >> 3) & 3u) == 1u)
    {
        static const ELaneColour Cloth[] = {ELaneColour::ClothMagenta, ELaneColour::ClothMustard, ELaneColour::ClothTeal,
                                            ELaneColour::TrimLight};
        F.Add(K, Cloth[(R >> 6) % UE_ARRAY_COUNT(Cloth)], Uc - 40.0, Uc - 4.0, -103.0, -101.0, Z + 20.0, Z + 100.0);
        F.Add(K, Cloth[(R >> 9) % UE_ARRAY_COUNT(Cloth)], Uc + 8.0, Uc + 60.0, -103.0, -101.0, Z + 30.0, Z + 100.0);
    }
}
} // namespace

void AddLaneRoof(FLaneBlocks& K, const FLaneFrame& F, const FLaneBuilding& B, double H, bool bClutter)
{
    const double W = B.Width;
    const double D = B.Depth;
    const uint32 R = B.Seed;

    // A roof parapet 100 cm high (90 of wall and a 10 cm coping), the same as a railing.
    F.Add(K, B.Wall, 0.0, W, -2.0, 12.0, H, H + 90.0);
    F.Add(K, B.Wall, 0.0, W, D - 14.0, D, H, H + 90.0);
    F.Add(K, B.Wall, 0.0, 14.0, 12.0, D - 14.0, H, H + 90.0);
    F.Add(K, B.Wall, W - 14.0, W, 12.0, D - 14.0, H, H + 90.0);
    {
        TArray<PWArt::FPiece> Coping;
        if (bClutter)
        {
            Coping = PWArt::TilePiece(TEXT("kit.facade.coping_200"), F.Env(0.0, W, -8.0, 18.0, H + 90.0, H + 100.0), F.Front());
        }
        const FLanePieceScope Art(K, MoveTemp(Coping));
        F.Add(K, ELaneColour::TrimLight, 0.0, W, -8.0, 18.0, H + 90.0, H + 100.0);
    }

    // Tanks: a 1000 litre block tank on a concrete stand, 110 x 110 and 110 high with a 10 cm lid (120 above its stand).
    const int32 Tanks = ((R >> 3) % 3u == 0u) ? 2 : 1;
    if (W >= 400.0 || Tanks == 1)
    {
        for (int32 T = 0; T < Tanks; ++T)
        {
            const double Uc = (Tanks == 1) ? W * (0.25 + 0.5 * LaneUnit(R >> 5)) : W * (0.25 + 0.5 * T);
            const double Vc = 120.0 + 60.0 * LaneUnit(LaneHash(static_cast<int32>(R), T));
            const FLanePieceScope Art(K, RoofTankPiece(F, Uc, Vc, H));
            F.Add(K, ELaneColour::Concrete, Uc - 65.0, Uc + 65.0, Vc - 65.0, Vc + 65.0, H, H + 40.0);
            F.Add(K, ELaneColour::TankBlack, Uc - 55.0, Uc + 55.0, Vc - 55.0, Vc + 55.0, H + 40.0, H + 150.0);
            F.Add(K, ELaneColour::TankLid, Uc - 35.0, Uc + 35.0, Vc - 35.0, Vc + 35.0, H + 150.0, H + 160.0);
        }
    }

    if (!bClutter)
    {
        return;
    }
    if (W >= 500.0 && ((R >> 7) % 3u) == 0u)
    {
        const double Um = W * 0.62;
        const FLanePieceScope Art(K, RoofStairRoomPiece(F, Um, D - 180.0, H, B.Wall));
        F.Add(K, B.Wall, Um - 130.0, Um + 130.0, D - 300.0, D - 60.0, H, H + 235.0);
        F.Add(K, ELaneColour::TrimDark, Um - 140.0, Um + 140.0, D - 310.0, D - 50.0, H + 235.0, H + 247.0);
        F.Add(K, ELaneColour::DoorWood, Um - 45.0, Um + 45.0, D - 302.0, D - 300.0, H, H + 210.0);
    }
    if (((R >> 11) & 1u) != 0u)
    {
        const double Ua = W * 0.2;
        const double Va = D * 0.5;
        const FLanePieceScope Art(K, RoofAerialPiece(F, Ua, Va, H));
        F.Add(K, ELaneColour::WireBlack, Ua - 2.0, Ua + 2.0, Va - 2.0, Va + 2.0, H, H + 260.0);
        F.Add(K, ELaneColour::WireBlack, Ua - 35.0, Ua + 35.0, Va - 1.5, Va + 1.5, H + 220.0, H + 224.0);
        F.Add(K, ELaneColour::WireBlack, Ua - 28.0, Ua + 28.0, Va - 1.5, Va + 1.5, H + 245.0, H + 249.0);
    }
}

void AddLaneUpperFloors(FLaneBlocks& K, const FLaneFrame& F, const FLaneBuilding& B)
{
    const double W = B.Width;
    const uint32 Seed = B.Seed;
    const int32 Bays = FMath::Max(1, FMath::FloorToInt32(W / 230.0));
    const double Pitch = W / Bays;
    const bool bBalconies = (Seed % 10u) < 6u && Pitch >= 190.0;
    const bool bShutters = ((Seed >> 4) % 10u) < 5u && Pitch >= 200.0;

    for (int32 Floor = 1; Floor < B.Storeys; ++Floor)
    {
        const double Z = B.FloorZ(Floor);
        for (int32 Bay = 0; Bay < Bays; ++Bay)
        {
            const double Uc = (Bay + 0.5) * Pitch;
            const uint32 R = LaneHash(static_cast<int32>(Seed), Floor, Bay);
            if (bBalconies && ((Bay + Floor) % 2 == 0) && (R % 4u != 0u))
            {
                FpBalcony(K, F, Uc, Z, R >> 2);
                continue;
            }
            FpWindow(K, F, Uc, Z, ((R >> 8) % 100u) < 30u, bShutters);
            if (R % 7u == 0u)
            {
                // A window air-conditioner hung under the sill.
                const FLanePieceScope Art(K, WindowAcPiece(F, Uc, Z));
                F.Add(K, ELaneColour::AcUnit, Uc - 30.0, Uc + 30.0, -34.0, 0.0, Z + 22.0, Z + 67.0);
            }
        }
    }

    // Damp stains running down from the cornice.
    const double H = B.RoofZ();
    for (int32 I = 0; I < 2; ++I)
    {
        const uint32 R = LaneHash(static_cast<int32>(Seed), 77, I);
        const double Us = 20.0 + LaneUnit(R) * (W - 40.0);
        const double Length = 100.0 + static_cast<double>((R >> 8) % 120u);
        F.Add(K, ELaneColour::Stain, Us - 12.0, Us + 12.0, -1.5, 0.0, H - 30.0 - Length, H - 30.0);
    }
}
} // namespace PWLane
