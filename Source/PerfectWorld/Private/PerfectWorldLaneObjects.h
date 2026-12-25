#pragma once

#include "CoreMinimal.h"
#include "PerfectWorldLaneBlocks.h"

namespace PWLane
{
/**
 * One object of a room that is written down as a table of boxes: the rows that carry its Name are its blocks, and Piece is the mesh
 * that may stand in for all of them. The bounds are building-local U and V and heights above the finished floor, like the rows'.
 * Equal bounds on an axis leave the mesh as modelled there (see PWArt::PlacePiece).
 */
struct FLaneObject
{
    const TCHAR* Name;
    const TCHAR* Piece;
    double U0;
    double U1;
    double V0;
    double V1;
    double H0;
    double H1;
    double FrontU; // the way its front looks: (1, 0), (-1, 0), (0, 1) or (0, -1)
    double FrontV;
};

/** The mesh (or the meshes side by side) for one object. FloorW is the finished floor above GroundZ. Empty when it does not fit. */
TArray<PWArt::FPiece> ObjectPieces(const FLaneObject& Object, const FLaneFrame& Frame, double FloorW);

/** The same for a row's object name. Empty for a null name; the row is then an ordinary block. */
TArray<PWArt::FPiece> ObjectPieces(TConstArrayView<FLaneObject> Objects, const TCHAR* Name, const FLaneFrame& Frame, double FloorW);

/** The home ceiling fan and the round ceiling fitting, hung from the ceiling at (U, V). CeilingW is its height above GroundZ. */
PWArt::FPiece CeilingFanPiece(const FLaneFrame& Frame, double U, double V, double CeilingW);
PWArt::FPiece CeilingLightPiece(const FLaneFrame& Frame, double U, double V, double CeilingW);
} // namespace PWLane
