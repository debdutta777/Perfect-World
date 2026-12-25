#pragma once

#include "CoreMinimal.h"
#include "PerfectWorldAwakeningLayout.h"
#include "PerfectWorldArtCatalogue.h"

class AActor;
class UMaterialInstanceDynamic;
class UMaterialInterface;
class UObject;
class UStaticMesh;
class UWorld;

namespace PWAwakening
{
/** The tag the static blocks actor carries so tests and the acceptance driver can find it. */
extern const FName AwBlocksActorTag;

struct FAwCommitResult
{
    AActor* Actor = nullptr;
    int32 Instances = 0; // parts given, whether drawn or replaced by a mesh piece
    int32 Components = 0;
};

/**
 * Turns the layout's parts into one actor with one instanced cube component per (role, colour): the lane's block method, with the
 * floor's own palette (the reserved Gate-kit ramps cannot go through PWLane::ELaneColour, which is the ordinary world's).
 */
FAwCommitResult AwCommitParts(UWorld& World, const TArray<FAwPart>& Parts, UStaticMesh& Cube, UMaterialInterface* BaseMaterial);

/** Mesh pieces that stand in, all together or not at all, for some of the parts (indices into the part list). */
struct FAwArtGroup
{
    TArray<int32> Parts;
    TArray<PWArt::FPiece> Pieces;
};

/**
 * Which kit meshes may stand in for which parts, by part id and AssetId (PerfectWorldAwakeningArt.cpp). Plain data, no engine calls.
 * Parts whose colour says something the meshes cannot say (withdraw, advance and reset pads, hazard and safe floor) are not in it.
 */
TArray<FAwArtGroup> AwDressParts(const TArray<FAwPart>& Parts);

/** A dynamic copy of the basic shape material painted in a palette colour (null when Base is null). */
UMaterialInstanceDynamic* AwMakePaint(UMaterialInterface* Base, UObject* Outer, EAwColour Colour);
} // namespace PWAwakening
