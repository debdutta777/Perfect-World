#pragma once

#include "CoreMinimal.h"
#include "PerfectWorldLaneInteriorKit.h"

namespace PWLane
{
/**
 * The mesh pieces that stand in for one furniture row of an interior layout, found through its AssetId
 * ("asset.lane.furniture.<name>" is kit.shop.<name>). The front is taken from the layout: a counter looks at the street door, a chair
 * away from its approach side, anything with a use zone toward that zone, and the rest away from the nearest wall. Empty when the kit
 * has no such piece or none of its sizes fits the footprint (PWArt::FitPiece); the box then stays.
 */
TArray<PWArt::FPiece> FurniturePieces(const FLaneBuilding& Building, const LI::InteriorLayout& Layout, const LI::Furniture& Piece);
} // namespace PWLane
