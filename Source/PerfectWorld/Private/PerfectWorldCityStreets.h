#pragma once

#include "CoreMinimal.h"
#include "CityTile.h"

/**
 * Finds the street a piece of ground or a house front belongs to, for the look of one tile: wheel tracks, gutters and lane paint follow the
 * street, and houses on the large streets have shops below. Worker thread; no UObject. It only reads the tile's own list of streets.
 */
namespace PWCity
{
struct FStreetPlace
{
    /** Index in the list and the piece of the line; both INDEX_NONE where no street is near. */
    int32 Street = INDEX_NONE;
    int32 Piece = INDEX_NONE;
    /** The street's line at the start of the piece, its direction (length one) and the length from the street's start to there. Centimetres. */
    FVector2D From = FVector2D::ZeroVector;
    FVector2D Along = FVector2D(1.0, 0.0);
    double Before = 0.0;
    double HalfWidth = 0.0;

    bool IsValid() const { return Street != INDEX_NONE; }
    /** Metres to the right of the line, and metres along the street. */
    FVector2f Coordinates(double X, double Y) const;
};

/** What is painted on the middle of a road. The ground material reads the number. */
enum class ELaneMark : uint8
{
    None = 0,
    Dashed = 1,
    Double = 2
};

class FStreetField
{
public:
    explicit FStreetField(const std::vector<PerfectWorld::CityTileStreet>& InStreets);

    /** The carriageway under a point given from the tile's corner. Slack is how far outside its edge still counts. */
    FStreetPlace At(double X, double Y, bool bOnDeck, double Slack = 60.0) const;
    /** Lane paint at a point of that street: large streets only, and none where another large street crosses or joins. */
    ELaneMark MarkAt(const FStreetPlace& Place, double X, double Y) const;
    /** The front stands on a large street: at most 6 m from the edge of its footpath. */
    bool OnShoppingStreet(const PerfectWorld::CityTileWall& Wall) const;

    static bool IsLarge(PerfectWorld::CityPackRoadClass Class);

private:
    struct FPiece
    {
        FVector2D A;
        FVector2D Along;
        double Length = 0.0;
        double Before = 0.0;
        double Half = 0.0;
        int32 Street = 0;
        int32 Piece = 0;
    };
    static constexpr int32 Side = 16; // 32 m cells
    static constexpr double Reach = 1300.0; // a piece is listed in every cell it could matter to
    const TArray<int32>& CellAt(double X, double Y) const;
    static double Distance(const FPiece& Piece, double X, double Y);

    const std::vector<PerfectWorld::CityTileStreet>& Streets;
    TArray<FPiece> Pieces;
    TArray<int32> Cells[Side * Side];
};
} // namespace PWCity
