#include "PerfectWorldCityRoute.h"

#include <algorithm>
#include <cmath>
#include <limits>
#include <queue>

namespace PWCity
{
namespace
{
using PerfectWorld::CityTile;
using PerfectWorld::CityTileSolid;
using PerfectWorld::CityTileSolidKind;
using PerfectWorld::CityTileSolidPoint;
using PerfectWorld::CityTileSurface;

constexpr double CrCell = 50.0;
constexpr int CrLayers = 3;             // ground, a bridge, a bridge above it
constexpr double CrRadius = 45.0;       // the capsule has 34 cm
constexpr double CrWary = 130.0;        // nearer than this to a wall costs more
constexpr double CrHeight = 175.0;      // the capsule has 165 cm
constexpr double CrStep = 38.0;         // the character climbs 45 cm
constexpr float CrNone = -1.0e9f;

struct FCrGrid
{
    double X0 = 0.0;
    double Y0 = 0.0;
    int Columns = 0;
    int Rows = 0;
    std::vector<float> Floor[CrLayers];
    std::vector<std::uint8_t> Shut[CrLayers]; // 1 a wall is near, 2 closed

    std::size_t At(const int Column, const int Row) const { return static_cast<std::size_t>(Row) * static_cast<std::size_t>(Columns) + static_cast<std::size_t>(Column); }
    int ColumnOf(const double X) const { return std::clamp(static_cast<int>(std::floor((X - X0) / CrCell)), 0, Columns - 1); }
    int RowOf(const double Y) const { return std::clamp(static_cast<int>(std::floor((Y - Y0) / CrCell)), 0, Rows - 1); }
    double CentreX(const int Column) const { return X0 + (Column + 0.5) * CrCell; }
    double CentreY(const int Row) const { return Y0 + (Row + 0.5) * CrCell; }
    bool Free(const int Layer, const std::size_t I) const { return Floor[Layer][I] > CrNone && (Shut[Layer][I] & 2u) == 0; }
};

struct FCrPoint
{
    double X = 0.0;
    double Y = 0.0;
    double Bottom = 0.0;
    double Top = 0.0;
};

/** Visits the cells whose centre lies in the triangle, with the height there. */
template <typename TVisit>
void CrTriangle(const FCrGrid& Grid, const FCrPoint& A, const FCrPoint& B, const FCrPoint& C, TVisit&& Visit)
{
    const double Area = (B.X - A.X) * (C.Y - A.Y) - (B.Y - A.Y) * (C.X - A.X);
    if (std::abs(Area) < 1.0)
    {
        return;
    }
    const int C0 = Grid.ColumnOf(std::min({A.X, B.X, C.X}));
    const int C1 = Grid.ColumnOf(std::max({A.X, B.X, C.X}));
    const int R0 = Grid.RowOf(std::min({A.Y, B.Y, C.Y}));
    const int R1 = Grid.RowOf(std::max({A.Y, B.Y, C.Y}));
    for (int Row = R0; Row <= R1; ++Row)
    {
        for (int Column = C0; Column <= C1; ++Column)
        {
            const double X = Grid.CentreX(Column) - A.X;
            const double Y = Grid.CentreY(Row) - A.Y;
            const double Wb = (X * (C.Y - A.Y) - Y * (C.X - A.X)) / Area;
            const double Wc = ((B.X - A.X) * Y - (B.Y - A.Y) * X) / Area;
            if (Wb < -1.0e-9 || Wc < -1.0e-9 || Wb + Wc > 1.0 + 1.0e-9)
            {
                continue;
            }
            Visit(Grid.At(Column, Row), A.Bottom + Wb * (B.Bottom - A.Bottom) + Wc * (C.Bottom - A.Bottom), A.Top + Wb * (B.Top - A.Top) + Wc * (C.Top - A.Top));
        }
    }
}

/** 0 inside a convex polygon. */
double CrDistance(const std::vector<FCrPoint>& Ring, const double X, const double Y)
{
    bool bLeft = false;
    bool bRight = false;
    double Best = std::numeric_limits<double>::max();
    for (std::size_t I = 0; I < Ring.size(); ++I)
    {
        const FCrPoint& A = Ring[I];
        const FCrPoint& B = Ring[(I + 1) % Ring.size()];
        const double Dx = B.X - A.X;
        const double Dy = B.Y - A.Y;
        const double Side = Dx * (Y - A.Y) - Dy * (X - A.X);
        bLeft = bLeft || Side > 0.0;
        bRight = bRight || Side < 0.0;
        const double Length = Dx * Dx + Dy * Dy;
        const double T = Length > 0.0 ? std::clamp(((X - A.X) * Dx + (Y - A.Y) * Dy) / Length, 0.0, 1.0) : 0.0;
        Best = std::min(Best, std::hypot(A.X + T * Dx - X, A.Y + T * Dy - Y));
    }
    return bLeft && bRight ? Best : 0.0;
}

template <typename TVisit>
void CrSolids(const std::vector<const CityTile*>& Tiles, TVisit&& Visit)
{
    std::vector<FCrPoint> Ring;
    for (const CityTile* const Tile : Tiles)
    {
        const PerfectWorld::CityPackPoint Origin = PerfectWorld::CityPackTileOrigin(Tile->Column, Tile->Row);
        for (const CityTileSolid& Solid : Tile->Collision.Solids)
        {
            Ring.clear();
            for (std::uint32_t K = 0; K < Solid.PointCount; ++K)
            {
                const CityTileSolidPoint& P = Tile->Collision.Points[Solid.FirstPoint + K];
                Ring.push_back({static_cast<double>(P.X) + Origin.X, static_cast<double>(P.Y) + Origin.Y, static_cast<double>(P.ZBottom), static_cast<double>(P.ZTop)});
            }
            if (Ring.size() >= 3)
            {
                Visit(Solid.Kind, Ring);
            }
        }
    }
}

void CrFill(FCrGrid& Grid, const std::vector<const CityTile*>& Tiles)
{
    const std::size_t Cells = static_cast<std::size_t>(Grid.Columns) * static_cast<std::size_t>(Grid.Rows);
    for (int Layer = 0; Layer < CrLayers; ++Layer)
    {
        Grid.Floor[Layer].assign(Cells, CrNone);
        Grid.Shut[Layer].assign(Cells, 0);
    }
    for (const CityTile* const Tile : Tiles)
    {
        const PerfectWorld::CityPackPoint Origin = PerfectWorld::CityPackTileOrigin(Tile->Column, Tile->Row);
        const PerfectWorld::CityTileMesh& Ground = Tile->Level(PerfectWorld::CityTileDetail::Near).Ground;
        for (std::size_t I = 0; I < Ground.Surfaces.size(); ++I)
        {
            const CityTileSurface Surface = Ground.Surfaces[I];
            if (Surface == CityTileSurface::Nabapara || Surface == CityTileSurface::Kerb)
            {
                continue;
            }
            FCrPoint Corner[3];
            for (std::size_t K = 0; K < 3; ++K)
            {
                const PerfectWorld::CityTileVertex& V = Ground.Vertices[Ground.Triangles[I * 3 + K]];
                Corner[K] = {static_cast<double>(V.X) + Origin.X, static_cast<double>(V.Y) + Origin.Y, static_cast<double>(V.Z), static_cast<double>(V.Z)};
            }
            const bool bWater = Surface == CityTileSurface::WaterBank || Surface == CityTileSurface::WaterBed;
            CrTriangle(Grid, Corner[0], Corner[1], Corner[2], [&](const std::size_t At, double, const double Z)
            {
                Grid.Floor[0][At] = std::max(Grid.Floor[0][At], static_cast<float>(Z));
                Grid.Shut[0][At] = bWater ? 2 : 0;
            });
        }
    }
    // Decks: floors above the ground, and a low roof over it.
    CrSolids(Tiles, [&](const CityTileSolidKind Kind, const std::vector<FCrPoint>& Ring)
    {
        if (Kind != CityTileSolidKind::Deck)
        {
            return;
        }
        for (std::size_t K = 1; K + 1 < Ring.size(); ++K)
        {
            CrTriangle(Grid, Ring[0], Ring[K], Ring[K + 1], [&](const std::size_t At, double, const double Top)
            {
                float& Low = Grid.Floor[1][At];
                float& High = Grid.Floor[2][At];
                const float Z = static_cast<float>(Top);
                if (Low <= CrNone || std::abs(Z - Low) < 100.0f)
                {
                    Low = std::max(Low, Z);
                }
                else if (Z < Low)
                {
                    High = std::max(High, Low);
                    Low = Z;
                }
                else
                {
                    High = std::max(High, Z);
                }
            });
        }
    });
    // Everything solid closes the floors it reaches, decks included (from below), grown by the walker's radius.
    CrSolids(Tiles, [&](const CityTileSolidKind, const std::vector<FCrPoint>& Ring)
    {
        double X0 = Ring[0].X;
        double X1 = X0;
        double Y0 = Ring[0].Y;
        double Y1 = Y0;
        double Bottom = Ring[0].Bottom;
        double Top = Ring[0].Top;
        for (const FCrPoint& P : Ring)
        {
            X0 = std::min(X0, P.X);
            X1 = std::max(X1, P.X);
            Y0 = std::min(Y0, P.Y);
            Y1 = std::max(Y1, P.Y);
            Bottom = std::min(Bottom, P.Bottom);
            Top = std::max(Top, P.Top);
        }
        // The slope of a deck piece at the nearest point: its own floor must not close itself.
        const auto Heights = [&Ring, Bottom, Top](const double X, const double Y, double& OutBottom, double& OutTop)
        {
            double Sum = 0.0;
            OutBottom = OutTop = 0.0;
            for (const FCrPoint& P : Ring)
            {
                const double Weight = 1.0 / (1.0 + (P.X - X) * (P.X - X) + (P.Y - Y) * (P.Y - Y));
                Sum += Weight;
                OutBottom += Weight * P.Bottom;
                OutTop += Weight * P.Top;
            }
            OutBottom = std::clamp(OutBottom / Sum, Bottom, Top);
            OutTop = std::clamp(OutTop / Sum, Bottom, Top);
        };
        for (int Row = Grid.RowOf(Y0 - CrWary); Row <= Grid.RowOf(Y1 + CrWary); ++Row)
        {
            for (int Column = Grid.ColumnOf(X0 - CrWary); Column <= Grid.ColumnOf(X1 + CrWary); ++Column)
            {
                const double X = Grid.CentreX(Column);
                const double Y = Grid.CentreY(Row);
                const double Distance = CrDistance(Ring, X, Y);
                if (Distance >= CrWary)
                {
                    continue;
                }
                double Low = 0.0;
                double High = 0.0;
                Heights(X, Y, Low, High);
                const std::size_t At = Grid.At(Column, Row);
                for (int Layer = 0; Layer < CrLayers; ++Layer)
                {
                    const float Floor = Grid.Floor[Layer][At];
                    if (Floor > CrNone && Low < Floor + CrHeight && High > Floor + CrStep)
                    {
                        Grid.Shut[Layer][At] = static_cast<std::uint8_t>(Grid.Shut[Layer][At] | (Distance < CrRadius ? 2u : 1u));
                    }
                }
            }
        }
    });
}

/** The layer of the neighbour cell that a step from height Z reaches; -1 when there is none. */
int CrStepTo(const FCrGrid& Grid, const std::size_t At, const float Z, const double Reach)
{
    int Best = -1;
    double BestDrop = Reach;
    for (int Layer = 0; Layer < CrLayers; ++Layer)
    {
        if (Grid.Free(Layer, At))
        {
            const double Drop = std::abs(static_cast<double>(Grid.Floor[Layer][At]) - Z);
            if (Drop <= BestDrop)
            {
                Best = Layer;
                BestDrop = Drop;
            }
        }
    }
    return Best;
}

/** Walks the straight line in half-cell steps; false when it meets a closed cell or a high step. Layer follows the way. */
bool CrStraight(const FCrGrid& Grid, const FWalkPoint& A, const FWalkPoint& B)
{
    const double Length = std::hypot(B.X - A.X, B.Y - A.Y);
    const int Steps = std::max(1, static_cast<int>(std::ceil(Length / (CrCell * 0.5))));
    float Z = static_cast<float>(A.Z);
    for (int I = 0; I <= Steps; ++I)
    {
        const double T = static_cast<double>(I) / Steps;
        const std::size_t At = Grid.At(Grid.ColumnOf(A.X + (B.X - A.X) * T), Grid.RowOf(A.Y + (B.Y - A.Y) * T));
        const int Layer = CrStepTo(Grid, At, Z, CrStep);
        if (Layer < 0 || ((Grid.Shut[Layer][At] & 1u) != 0 && I != 0 && I != Steps) || (Layer > 0) != A.bDeck)
        {
            return false;
        }
        Z = Grid.Floor[Layer][At];
    }
    return std::abs(Z - B.Z) <= CrStep;
}
} // namespace

FWalkRoute FindWalk(const std::vector<const CityTile*>& Tiles, const double FromX, const double FromY, const double ToX, const double ToY)
{
    FWalkRoute Route;
    constexpr double Side = PerfectWorld::CityFrameConstants::TileMetres * 100.0;
    if (Tiles.empty())
    {
        return Route;
    }
    FCrGrid Grid;
    double X1 = -std::numeric_limits<double>::max();
    double Y1 = X1;
    Grid.X0 = Grid.Y0 = -X1;
    for (const CityTile* const Tile : Tiles)
    {
        const PerfectWorld::CityPackPoint Origin = PerfectWorld::CityPackTileOrigin(Tile->Column, Tile->Row);
        Grid.X0 = std::min(Grid.X0, static_cast<double>(Origin.X));
        Grid.Y0 = std::min(Grid.Y0, static_cast<double>(Origin.Y));
        X1 = std::max(X1, Origin.X + Side);
        Y1 = std::max(Y1, Origin.Y + Side);
    }
    if (X1 - Grid.X0 > 4.0 * Side || Y1 - Grid.Y0 > 4.0 * Side)
    {
        return Route;
    }
    Grid.Columns = static_cast<int>((X1 - Grid.X0) / CrCell);
    Grid.Rows = static_cast<int>((Y1 - Grid.Y0) / CrCell);
    CrFill(Grid, Tiles);

    const std::size_t Cells = static_cast<std::size_t>(Grid.Columns) * static_cast<std::size_t>(Grid.Rows);
    struct FOpen
    {
        float Guess;
        float Cost;
        std::uint32_t State;
        bool operator>(const FOpen& Other) const { return Guess != Other.Guess ? Guess > Other.Guess : State > Other.State; }
    };
    std::vector<float> Cost(Cells * CrLayers, std::numeric_limits<float>::max());
    std::vector<std::uint32_t> Came(Cells * CrLayers, 0xFFFFFFFFu);
    const auto Left = [&](const std::size_t Cell)
    {
        const double X = Grid.CentreX(static_cast<int>(Cell % static_cast<std::size_t>(Grid.Columns)));
        const double Y = Grid.CentreY(static_cast<int>(Cell / static_cast<std::size_t>(Grid.Columns)));
        return std::hypot(X - ToX, Y - ToY);
    };
    // The first free floor near the start.
    const std::size_t First = Grid.At(Grid.ColumnOf(FromX), Grid.RowOf(FromY));
    if (!Grid.Free(0, First))
    {
        return Route;
    }
    std::priority_queue<FOpen, std::vector<FOpen>, std::greater<FOpen>> Open;
    Cost[First] = 0.0f;
    Open.push({static_cast<float>(Left(First)), 0.0f, static_cast<std::uint32_t>(First)});
    std::uint32_t Best = static_cast<std::uint32_t>(First);
    double BestLeft = Left(First);
    while (!Open.empty())
    {
        const FOpen Next = Open.top();
        Open.pop();
        if (Next.Cost > Cost[Next.State])
        {
            continue;
        }
        const int Layer = static_cast<int>(Next.State / Cells);
        const std::size_t Cell = Next.State % Cells;
        const double Distance = Left(Cell);
        if (Distance < BestLeft)
        {
            BestLeft = Distance;
            Best = Next.State;
            if (Distance <= CrCell)
            {
                break;
            }
        }
        const int Column = static_cast<int>(Cell % static_cast<std::size_t>(Grid.Columns));
        const int Row = static_cast<int>(Cell / static_cast<std::size_t>(Grid.Columns));
        const float Z = Grid.Floor[Layer][Cell];
        for (int Dy = -1; Dy <= 1; ++Dy)
        {
            for (int Dx = -1; Dx <= 1; ++Dx)
            {
                if ((Dx == 0 && Dy == 0) || Column + Dx < 0 || Row + Dy < 0 || Column + Dx >= Grid.Columns || Row + Dy >= Grid.Rows)
                {
                    continue;
                }
                const std::size_t To = Grid.At(Column + Dx, Row + Dy);
                const int Reached = CrStepTo(Grid, To, Z, CrStep);
                if (Reached < 0)
                {
                    continue;
                }
                const double Length = CrCell * (Dx != 0 && Dy != 0 ? 1.41421356 : 1.0);
                const float Through = Next.Cost + static_cast<float>(Length * ((Grid.Shut[Reached][To] & 1u) != 0 ? 3.0 : 1.0));
                const std::uint32_t State = static_cast<std::uint32_t>(To + static_cast<std::size_t>(Reached) * Cells);
                if (Through < Cost[State])
                {
                    Cost[State] = Through;
                    Came[State] = Next.State;
                    Open.push({Through + static_cast<float>(Left(To)), Through, State});
                }
            }
        }
    }
    std::vector<FWalkPoint> Way;
    for (std::uint32_t State = Best; State != 0xFFFFFFFFu; State = Came[State])
    {
        const std::size_t Cell = State % Cells;
        const int Layer = static_cast<int>(State / Cells);
        Way.push_back({Grid.CentreX(static_cast<int>(Cell % static_cast<std::size_t>(Grid.Columns))), Grid.CentreY(static_cast<int>(Cell / static_cast<std::size_t>(Grid.Columns))),
                       static_cast<double>(Grid.Floor[Layer][Cell]), Layer > 0});
    }
    std::reverse(Way.begin(), Way.end());
    for (std::size_t I = 1; I < Way.size(); ++I)
    {
        const double Length = std::hypot(Way[I].X - Way[I - 1].X, Way[I].Y - Way[I - 1].Y);
        Route.LengthCm += Length;
        Route.DeckCm += Way[I].bDeck ? Length : 0.0;
    }
    // Pull the string tight, but look at most 40 m ahead: long stairs of cells become straight pieces.
    std::size_t At = 0;
    Route.Points.push_back(Way.front());
    while (At + 1 < Way.size())
    {
        std::size_t Next = std::min(At + 80, Way.size() - 1);
        while (Next > At + 1 && !CrStraight(Grid, Way[At], Way[Next]))
        {
            --Next;
        }
        At = Next;
        Route.Points.push_back(Way[At]);
    }
    Route.MissCm = BestLeft;
    Route.bFound = Way.size() > 1;
    return Route;
}

int FWalkRoute::MiddleOfFirstDeck(const double MinLengthCm) const
{
    const int Count = static_cast<int>(Points.size());
    for (int First = 1; First < Count; ++First)
    {
        if (!Points[First].bDeck)
        {
            continue;
        }
        double Length = 0.0;
        int Last = First;
        for (; Last < Count && Points[Last].bDeck; ++Last)
        {
            Length += std::hypot(Points[Last].X - Points[Last - 1].X, Points[Last].Y - Points[Last - 1].Y);
        }
        if (Length >= MinLengthCm)
        {
            double Walked = 0.0;
            for (int I = First; I < Last; ++I)
            {
                Walked += std::hypot(Points[I].X - Points[I - 1].X, Points[I].Y - Points[I - 1].Y);
                if (Walked >= Length * 0.5)
                {
                    return I;
                }
            }
        }
        First = Last;
    }
    return -1;
}
} // namespace PWCity
