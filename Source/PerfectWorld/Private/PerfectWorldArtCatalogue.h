#pragma once

#include "CoreMinimal.h"

/**
 * The realistic art kit as plain data (prefix PWArt): every mesh piece the world may ask for, its nominal size, where its pivot
 * is, and the maths that turns "this box, facing that way" into a mesh transform. Nothing here touches a UObject, so emitters may
 * use it on a worker thread. PerfectWorldArt.h is the only place that turns an id into an asset.
 *
 * Mesh axes after import (Tools/Art/KIT_RULES.md): the front of a piece looks along +Y, and +X is to the right of someone
 * standing in front of it and looking at it. Vehicles drive along +X. Units are centimetres.
 */
namespace PWArt
{
enum class EPiecePivot : uint8
{
    Wall,    // bottom centre, on the wall plane (the back of the piece)
    WallTop, // top centre, on the wall plane
    Floor,   // bottom, centre of the footprint
    Ceiling, // top, centre of the footprint
    Hinge,   // bottom, at the -X edge, mid thickness (door leaves)
    Vehicle, // bottom, centre of the footprint; "front" is the way it drives, which is mesh +X
    Line     // left end of a span that runs along +X (use PlaceSpan)
};

/** One row of the kit. Width is along mesh X, Depth along mesh Y, Height along Z. */
struct FPieceSpec
{
    const TCHAR* Id;
    double Width;
    double Depth;
    double Height;
    EPiecePivot Pivot;
};

/** All rows, in id order by family. */
TConstArrayView<FPieceSpec> AllPieces();
/** The row with this id, or null when the kit has no such piece. */
const FPieceSpec* FindPieceSpec(const TCHAR* Id);
/** kit.<family>.<piece> is the package /Game/PW/Kit/SM_<family>_<piece>; a piece that is a scan becomes SM_scan_<scan id>. */
FString PieceAssetPath(const FString& Id);

/** A mesh piece asked for at a place. Plain data; an unset one (no id) means "keep the boxes". */
struct FPiece
{
    FName Id;
    FTransform At = FTransform::Identity;
    /** Linear colour for per-instance custom data 0..2; black (all zero) leaves the material's own colour. */
    FLinearColor Tint = FLinearColor(0.0f, 0.0f, 0.0f, 0.0f);

    bool IsSet() const { return !Id.IsNone(); }
};

/** A piece may be stretched by at most this much on any axis. */
constexpr double MaxStretch = 0.15;

/**
 * The one decision whether a mesh may stand in for boxes of another size. Each axis is scaled to Wanted / Nominal and must stay
 * within MaxStretch; a Wanted axis of zero or less is "as modelled" (scale 1). False: skip the swap and leave the boxes.
 */
bool FitPiece(const FVector& Wanted, const FVector& Nominal, FVector& OutScale);

/** Mesh +Y (the front) turned to look along Front. A pure rotation about Z: never a mirror. Front must be horizontal. */
FQuat FacingRotation(const FVector& Front);
/** The same for something that drives along Heading (mesh +X). */
FQuat HeadingRotation(const FVector& Heading);

/**
 * The piece that fills Envelope and looks along Front (one of the four world axis directions; the driving direction for a
 * vehicle). An axis on which the envelope has no extent is left as modelled, so a wall piece may be given its wall rectangle only:
 * its back then lies on that plane. Unset when the id is unknown or FitPiece refuses the size.
 */
FPiece PlacePiece(const TCHAR* Id, const FBox& Envelope, const FVector& Front, const FLinearColor& Tint = FLinearColor(0.0f, 0.0f, 0.0f, 0.0f));

/** The piece at a pivot point at its modelled size. Unset when the id is unknown. */
FPiece PlacePieceAt(const TCHAR* Id, const FVector& Pivot, const FVector& Front, const FLinearColor& Tint = FLinearColor(0.0f, 0.0f, 0.0f, 0.0f));

/**
 * As many copies of a tileable piece as fill Envelope along its width, side by side, each within MaxStretch. Empty when the
 * height or depth does not fit or the run is too short.
 */
TArray<FPiece> TilePiece(const TCHAR* Id, const FBox& Envelope, const FVector& Front, const FLinearColor& Tint = FLinearColor(0.0f, 0.0f, 0.0f, 0.0f));

/** TilePiece with whichever of the ids needs the least stretch along the width. Empty when none of them fits. */
TArray<FPiece> TileBest(TConstArrayView<const TCHAR*> Ids, const FBox& Envelope, const FVector& Front);

/** Copies of a Line piece laid end to end along a cord hanging from From to To with Sag at its middle. Empty when they cannot fit. */
TArray<FPiece> PlaceSpan(const TCHAR* Id, const FVector& From, const FVector& To, double Sag);

/** A street tree rooted at Foot: which one, how big and how it is turned all come from Hash. */
FPiece PlaceTree(const FVector& Foot, uint32 Hash);

/** One of Count variants chosen by a layout hash, so a street does not repeat one model and never changes between runs. */
template <SIZE_T Count>
inline const TCHAR* PickVariant(uint32 Hash, const TCHAR* const (&Ids)[Count])
{
    return Ids[(Hash >> 5) % static_cast<uint32>(Count)];
}
} // namespace PWArt
