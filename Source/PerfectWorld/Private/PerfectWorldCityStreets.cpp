#include "PerfectWorldCityStreets.h"

#include "PerfectWorldCityRings.h"

namespace PWCity
{
FVector2f FStreetPlace::Coordinates(const double X, const double Y) const
{
    const FVector2D To = FVector2D(X, Y) - From;
    return FVector2f(static_cast<float>((To.Y * Along.X - To.X * Along.Y) / 100.0), static_cast<float>((FVector2D::DotProduct(To, Along) + Before) / 100.0));
}

bool FStreetField::IsLarge(const PerfectWorld::CityPackRoadClass Class)
{
    return Class <= PerfectWorld::CityPackRoadClass::TertiaryLink;
}

FStreetField::FStreetField(const std::vector<PerfectWorld::CityTileStreet>& InStreets) : Streets(InStreets)
{
    constexpr double CellSize = TileCm / Side;
    for (std::size_t I = 0; I < Streets.size(); ++I)
    {
        const PerfectWorld::CityTileStreet& Street = Streets[I];
        double Before = 0.0;
        for (std::size_t P = 1; P < Street.Points.size(); ++P)
        {
            const FVector2D A(Street.Points[P - 1].X, Street.Points[P - 1].Y);
            const FVector2D B(Street.Points[P].X, Street.Points[P].Y);
            const double Length = FVector2D::Distance(A, B);
            if (Length < 1.0)
            {
                continue;
            }
            const int32 At = Pieces.Add({A, (B - A) / Length, Length, Before, Street.WidthCm / 2.0, static_cast<int32>(I), static_cast<int32>(P)});
            Before += Length;
            const double Grow = Street.WidthCm / 2.0 + Reach;
            const auto Cell = [CellSize](const double Value) { return FMath::Clamp(FMath::FloorToInt32(Value / CellSize), 0, Side - 1); };
            for (int32 Row = Cell(FMath::Min(A.Y, B.Y) - Grow); Row <= Cell(FMath::Max(A.Y, B.Y) + Grow); ++Row)
            {
                for (int32 Column = Cell(FMath::Min(A.X, B.X) - Grow); Column <= Cell(FMath::Max(A.X, B.X) + Grow); ++Column)
                {
                    Cells[Row * Side + Column].Add(At);
                }
            }
        }
    }
}

const TArray<int32>& FStreetField::CellAt(const double X, const double Y) const
{
    constexpr double CellSize = TileCm / Side;
    return Cells[FMath::Clamp(FMath::FloorToInt32(Y / CellSize), 0, Side - 1) * Side + FMath::Clamp(FMath::FloorToInt32(X / CellSize), 0, Side - 1)];
}

double FStreetField::Distance(const FPiece& Piece, const double X, const double Y)
{
    const FVector2D To = FVector2D(X, Y) - Piece.A;
    const double T = FMath::Clamp(FVector2D::DotProduct(To, Piece.Along), 0.0, Piece.Length);
    return FVector2D::Distance(To, Piece.Along * T);
}

FStreetPlace FStreetField::At(const double X, const double Y, const bool bOnDeck, const double Slack) const
{
    FStreetPlace Best;
    double BestScore = TNumericLimits<double>::Max();
    for (const int32 I : CellAt(X, Y))
    {
        const FPiece& Piece = Pieces[I];
        const PerfectWorld::CityTileStreet& Street = Streets[Piece.Street];
        if (Street.OnDeck != bOnDeck || Street.FootOnly)
        {
            continue;
        }
        const double Off = Distance(Piece, X, Y);
        if (Off > Piece.Half + Slack)
        {
            continue;
        }
        // Where two carriageways overlap the wider one is the road and the lane ends at its edge.
        const double Score = Off - Piece.Half * 1.5;
        if (Score < BestScore)
        {
            BestScore = Score;
            Best = {Piece.Street, Piece.Piece, Piece.A, Piece.Along, Piece.Before, Piece.Half};
        }
    }
    return Best;
}

ELaneMark FStreetField::MarkAt(const FStreetPlace& Place, const double X, const double Y) const
{
    if (!Place.IsValid())
    {
        return ELaneMark::None;
    }
    const PerfectWorld::CityTileStreet& Street = Streets[Place.Street];
    if (!IsLarge(Street.Class) || Street.WidthCm < 600)
    {
        return ELaneMark::None;
    }
    for (const int32 I : CellAt(X, Y))
    {
        const FPiece& Piece = Pieces[I];
        const PerfectWorld::CityTileStreet& Other = Streets[Piece.Street];
        if (Piece.Street == Place.Street || Other.OnDeck != Street.OnDeck || !IsLarge(Other.Class) || Distance(Piece, X, Y) > Piece.Half + 200.0)
        {
            continue;
        }
        // The same road goes on in the next piece of the map: same direction, same line.
        const FVector2D To = Piece.A - Place.From;
        const bool bSameWay = FMath::Abs(FVector2D::DotProduct(Piece.Along, Place.Along)) > 0.97;
        const bool bSameLine = FMath::Abs(To.X * Place.Along.Y - To.Y * Place.Along.X) < 100.0;
        if (!bSameWay || !bSameLine)
        {
            return ELaneMark::None;
        }
    }
    return !Street.OneWay && Street.WidthCm >= 1000 ? ELaneMark::Double : ELaneMark::Dashed;
}

bool FStreetField::OnShoppingStreet(const PerfectWorld::CityTileWall& Wall) const
{
    const double X = (static_cast<double>(Wall.X0) + Wall.X1) / 2.0;
    const double Y = (static_cast<double>(Wall.Y0) + Wall.Y1) / 2.0;
    for (const int32 I : CellAt(X, Y))
    {
        const FPiece& Piece = Pieces[I];
        const PerfectWorld::CityTileStreet& Street = Streets[Piece.Street];
        if (Street.OnDeck || !IsLarge(Street.Class) || Distance(Piece, X, Y) > Piece.Half + Street.FootpathCm + 600.0)
        {
            continue;
        }
        const FVector2D To = Piece.A + Piece.Along * FMath::Clamp(FVector2D::DotProduct(FVector2D(X, Y) - Piece.A, Piece.Along), 0.0, Piece.Length) - FVector2D(X, Y);
        if (To.X * Wall.NormalX + To.Y * Wall.NormalY > 0.7 * To.Size()) // it looks at the street
        {
            return true;
        }
    }
    return false;
}
} // namespace PWCity
