#include "PerfectWorldCityRings.h"

namespace PWCity
{
const TCHAR* RingName(const ERing Ring)
{
    switch (Ring)
    {
    case ERing::Near: return TEXT("near");
    case ERing::Middle: return TEXT("middle");
    case ERing::Far: return TEXT("far");
    default: return TEXT("none");
    }
}

PerfectWorld::CityTileDetail RingDetail(const ERing Ring)
{
    switch (Ring)
    {
    case ERing::Near: return PerfectWorld::CityTileDetail::Near;
    case ERing::Middle: return PerfectWorld::CityTileDetail::Middle;
    default: return PerfectWorld::CityTileDetail::Far;
    }
}

FVector TileOrigin(const FTileKey& Key)
{
    const PerfectWorld::CityPackPoint At = PerfectWorld::CityPackTileOrigin(Key.Column, Key.Row);
    return FVector(At.X, At.Y, 0.0);
}

FBox2D TileBounds(const FTileKey& Key)
{
    const FVector Origin = TileOrigin(Key);
    return FBox2D(FVector2D(Origin.X, Origin.Y), FVector2D(Origin.X + TileCm, Origin.Y + TileCm));
}

bool TileAt(const double X, const double Y, FTileKey& Out)
{
    const auto Found = PerfectWorld::CityPackTileAt(X, Y);
    if (!Found)
    {
        return false;
    }
    Out = FTileKey{Found->X, Found->Y};
    return true;
}

int32 CellAt(const FTileKey& Key, const double X, const double Y)
{
    constexpr int32 Side = PerfectWorld::CityTileCollision::CellSide;
    const FVector Origin = TileOrigin(Key);
    const int32 Column = FMath::Clamp(FMath::FloorToInt32((X - Origin.X) / CellCm), 0, Side - 1);
    const int32 Row = FMath::Clamp(FMath::FloorToInt32((Y - Origin.Y) / CellCm), 0, Side - 1);
    return Row * Side + Column;
}

FBox2D CellBounds(const FTileKey& Key, const int32 Cell)
{
    constexpr int32 Side = PerfectWorld::CityTileCollision::CellSide;
    const FVector Origin = TileOrigin(Key);
    const FVector2D Min(Origin.X + (Cell % Side) * CellCm, Origin.Y + (Cell / Side) * CellCm);
    return FBox2D(Min, Min + FVector2D(CellCm, CellCm));
}

double DistanceTo(const FBox2D& Box, const FVector2D& Point)
{
    const double X = FMath::Max3(Box.Min.X - Point.X, 0.0, Point.X - Box.Max.X);
    const double Y = FMath::Max3(Box.Min.Y - Point.Y, 0.0, Point.Y - Box.Max.Y);
    return FMath::Sqrt(X * X + Y * Y);
}

ERing RingFor(const double Distance, const ERing Now, const FRingPolicy& Policy)
{
    // A tile keeps a level up to its Keep distance only when it already shows that level or a finer one.
    if (Distance <= (Now == ERing::Near ? Policy.NearKeep : Policy.NearLoad))
    {
        return ERing::Near;
    }
    if (Distance <= (Now <= ERing::Middle ? Policy.MiddleKeep : Policy.MiddleLoad))
    {
        return ERing::Middle;
    }
    if (Distance <= (Now <= ERing::Far ? Policy.FarKeep : Policy.FarLoad))
    {
        return ERing::Far;
    }
    return ERing::None;
}

bool WantsCollision(const double Distance, const bool bHasIt, const FRingPolicy& Policy)
{
    return Distance <= (bHasIt ? Policy.CollisionKeep : Policy.CollisionLoad);
}

TArray<FRingChange> PlanRings(const TArray<FTileKey>& Available, const TMap<FTileKey, ERing>& Now, TConstArrayView<FVector2D> Viewers, const FRingPolicy& Policy)
{
    TArray<FRingChange> Changes;
    for (const FTileKey& Key : Available)
    {
        const ERing* Found = Now.Find(Key);
        const ERing Shown = Found != nullptr ? *Found : ERing::None;
        double Distance = TNumericLimits<double>::Max();
        for (const FVector2D& Viewer : Viewers)
        {
            Distance = FMath::Min(Distance, DistanceTo(TileBounds(Key), Viewer));
        }
        const ERing Wanted = RingFor(Distance, Shown, Policy);
        if (Wanted != Shown)
        {
            Changes.Add({Key, Wanted, Distance});
        }
    }
    Changes.Sort([](const FRingChange& A, const FRingChange& B)
    {
        if (A.Wanted != B.Wanted)
        {
            return A.Wanted < B.Wanted;
        }
        if (A.Distance != B.Distance)
        {
            return A.Distance < B.Distance;
        }
        return A.Key.Column != B.Key.Column ? A.Key.Column < B.Key.Column : A.Key.Row < B.Key.Row;
    });
    return Changes;
}
} // namespace PWCity
