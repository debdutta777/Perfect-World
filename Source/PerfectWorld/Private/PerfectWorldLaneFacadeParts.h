#pragma once

#include "CoreMinimal.h"
#include "PerfectWorldLaneBuildings.h"

/**
 * The parts of a facade that repeat on every building: windows, balconies, air conditioners and roof clutter, with the mesh piece
 * each one asks for (see FLanePieceScope). The lane and the neighbourhood overlay share the piece placements; each keeps its own boxes.
 */
namespace PWLane
{
/** Which window mesh a window asks for. */
enum class EWindowLook : uint8
{
    Plain,
    Shuttered,
    ShuttersClosed
};

// Uc is the centre of the part along the frontage; Z is the finished floor level of the room behind it (above GroundZ).
PWArt::FPiece WindowPiece(const FLaneFrame& F, double Uc, double Z, EWindowLook Look, bool bLit);
PWArt::FPiece BalconyDoorPiece(const FLaneFrame& F, double Uc, double Z);
PWArt::FPiece BalconyPiece(const FLaneFrame& F, double Uc, double Z);
PWArt::FPiece WindowAcPiece(const FLaneFrame& F, double Uc, double Z);
/** A back-row window, which is one cheap merged mesh. */
PWArt::FPiece FarWindowPiece(const FLaneFrame& F, double Uc, double Z);
/** Roof parts: (Uc, Vc) is the centre of the footprint and H the roof level. */
PWArt::FPiece RoofTankPiece(const FLaneFrame& F, double Uc, double Vc, double H);
PWArt::FPiece RoofStairRoomPiece(const FLaneFrame& F, double Uc, double Vc, double H, ELaneColour Wall);
PWArt::FPiece RoofAerialPiece(const FLaneFrame& F, double Uc, double Vc, double H);

/** One or more closed roller shutters side by side over [U0, U1], from Z0 (the footpath) to Z1 (the top of the drum). */
TArray<PWArt::FPiece> ShutterPieces(const FLaneFrame& F, double U0, double U1, double Z0, double Z1);
/** One or more canvas awnings side by side over [U0, U1], reaching Reach out from the wall. GroundW is the footpath's height. */
TArray<PWArt::FPiece> AwningPieces(const FLaneFrame& F, double U0, double U1, double Reach, double GroundW);

/** Parapet and coping, and (for the near buildings) black water tanks, a stair room and a TV aerial. */
void AddLaneRoof(FLaneBlocks& K, const FLaneFrame& F, const FLaneBuilding& B, double H, bool bClutter);

/** Storeys above the ground floor with window bays, balconies, and the weathering of an old block. */
void AddLaneUpperFloors(FLaneBlocks& K, const FLaneFrame& F, const FLaneBuilding& B);
} // namespace PWLane
