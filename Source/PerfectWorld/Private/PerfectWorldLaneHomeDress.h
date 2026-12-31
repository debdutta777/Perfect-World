#pragma once

#include "CoreMinimal.h"
#include "PerfectWorldLaneHomeFurniture.h"
#include "PerfectWorldLaneObjects.h"

class UWorld;

/**
 * The finished look of the two opening homes (family home and children's home): window sets, door joinery, cornices and skirting,
 * curtains, plants, pictures and small things, the garden court behind them, and the light that belongs to the rooms.
 *
 * All of it is a picture. Nothing here adds, moves or removes collision, a seat, a prompt, a door or an id; without the art the
 * homes are the blocks they were. Coordinates are the interior files': U, V in the building, H above the finished floor.
 */
namespace PWLane
{
/** One thing that stands for no box of the layout: a piece at its pivot, seen from (FrontU, FrontV), any horizontal direction. */
struct FHomeDressItem
{
    const TCHAR* Piece;
    double U;
    double V;
    double H;
    double FrontU;
    double FrontV;
    int32 MinRank = 0; // the Household Resources ranks that have it; a home without a known rank shows rank 1
    int32 MaxRank = 4;
};

/** Everything that is added to the family home and to the children's home when its mesh is installed. */
TConstArrayView<FHomeDressItem> FamilyDressItems();
TConstArrayView<FHomeDressItem> CareDressItems();

/** Where a new life opens its eyes (feet): a family life in the sleeping room, a children's home life by the resident's own bed. */
constexpr double FamilyWakeU = 212.0;
constexpr double FamilyWakeV = 572.0;
constexpr double CareWakeU = 345.0;
constexpr double CareWakeV = 580.0;

/** The frames of the two built homes. */
FLaneFrame FamilyHomeFrame();
FLaneFrame CareHomeFrame();

/**
 * The window or door set for one opening of a run of wall. Inner is the unit vector from the wall into the room, Wall its thickness;
 * Face is the point on the room's face of the wall, in the middle of the clear opening at its foot. Empty for a size with no piece.
 */
TArray<PWArt::FPiece> HomeWindowPieces(const FVector& Face, const FVector& Inner, double HalfWidth, double Height);
PWArt::FPiece HomeDoorFramePiece(const FVector& MidWall, const FVector& Inner, double Wall);

/** The striped cloth that lies on the floor kept for the upper floor's stair, in both homes. */
PWArt::FPiece HomeStairCloth(const FLaneFrame& Frame, const FHomeStairSpec& Stair);

/** The round clock with working hands in each home: the wall's face, the middle of the dial, and the way it looks. */
struct FHomeClockSpot
{
    FVector At;
    FVector Front;
};
TArray<FHomeClockSpot> HomeClockSpots();

/** The fan's still part; its blades turn on the dressing actor. */
PWArt::FPiece HomeFanBodyPiece(const FLaneFrame& Frame, const FHomeFanSpec& Fan);

/** The court behind the homes: a garden wall, trees and two neighbour houses in place of two of the decorative back blocks. */
void BuildHomeCourt(FLaneScene& Scene);
/** True for the back-row lots that the court takes the place of (Sign -1, second row). */
bool HomeCourtTakesLot(int32 Sign, int32 SeedBase, double X0, double X1);

/** Spawns the dressing: meshes, turning fan blades, and the room lamps' day and night. RoomLamps are the homes' ceiling lights. */
void SpawnHomeDressing(UWorld& World);
} // namespace PWLane
