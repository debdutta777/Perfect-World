#include "PerfectWorldCityMap.h"

#include "PerfectWorldCityRings.h"

namespace PWCity
{
namespace
{
using PerfectWorld::CityTileMesh;
using PerfectWorld::CityTileSurface;
using PerfectWorld::CityTileVertex;

/** Count: not on the map. */
EMapRole CmRole(const CityTileSurface Surface)
{
    switch (Surface)
    {
    case CityTileSurface::Green:
    case CityTileSurface::Wood:
    case CityTileSurface::Farm:
    case CityTileSurface::Wetland:
    case CityTileSurface::Cemetery: return EMapRole::Green;
    case CityTileSurface::MainRoad:
    case CityTileSurface::Lane: return EMapRole::Road;
    case CityTileSurface::FootStreet:
    case CityTileSurface::Footpath: return EMapRole::Footpath;
    case CityTileSurface::RailBed: return EMapRole::Rail;
    case CityTileSurface::Water: return EMapRole::Water;
    case CityTileSurface::Roof: return EMapRole::House;
    case CityTileSurface::DeckTop: return EMapRole::Bridge;
    case CityTileSurface::Nabapara: // the lane's own map shows it
    case CityTileSurface::Kerb:
    case CityTileSurface::Coping:
    case CityTileSurface::Underside:
    case CityTileSurface::DeckSide:
    case CityTileSurface::DeckBarrier:
    case CityTileSurface::Pier:
    case CityTileSurface::Rail:
    case CityTileSurface::TramRail:
    case CityTileSurface::BoundaryWall:
    case CityTileSurface::Count: return EMapRole::Count;
    default: return EMapRole::Open;
    }
}
} // namespace

FMapSheetPtr BuildMapSheet(const PerfectWorld::CityTile& Tile)
{
    constexpr int32 Side = PerfectWorld::CityTileCollision::CellSide;
    const PerfectWorld::CityTileLevel& Level = Tile.Level(PerfectWorld::CityTileDetail::Middle);
    TSharedPtr<FMapSheet, ESPMode::ThreadSafe> Out = MakeShared<FMapSheet, ESPMode::ThreadSafe>();
    TArray<TMap<FIntVector, uint32>> Known;
    Known.SetNum(PerfectWorld::CityTileCollision::Cells);
    // Water after the ground, bridges after the houses: later triangles are painted over earlier ones.
    for (const CityTileMesh* const Mesh : {&Level.Ground, &Level.Water, &Level.Roofs, &Level.Works})
    {
        for (std::size_t I = 0; I < Mesh->Surfaces.size(); ++I)
        {
            const EMapRole Role = CmRole(Mesh->Surfaces[I]);
            if (Role == EMapRole::Count)
            {
                continue;
            }
            const CityTileVertex* Corner[3];
            for (std::size_t K = 0; K < 3; ++K)
            {
                Corner[K] = &Mesh->Vertices[Mesh->Triangles[I * 3 + K]];
            }
            const double Area = static_cast<double>(Corner[1]->X - Corner[0]->X) * (Corner[2]->Y - Corner[0]->Y) -
                                static_cast<double>(Corner[1]->Y - Corner[0]->Y) * (Corner[2]->X - Corner[0]->X);
            if (Area < 100.0)
            {
                continue; // upright, facing down, or too thin to see
            }
            const auto Cell = [](const double Value) { return FMath::Clamp(FMath::FloorToInt32(Value / CellCm), 0, Side - 1); };
            const int32 At = Cell((static_cast<double>(Corner[0]->Y) + Corner[1]->Y + Corner[2]->Y) / 3.0) * Side +
                             Cell((static_cast<double>(Corner[0]->X) + Corner[1]->X + Corner[2]->X) / 3.0);
            FMapPart& Part = Out->Parts[At];
            TArray<uint32>& List = Role == EMapRole::House || Role == EMapRole::Bridge ? Part.Above : Part.Ground;
            for (const CityTileVertex* const V : Corner)
            {
                const FIntVector Key(V->X, V->Y, static_cast<int32>(Role));
                const uint32* const Found = Known[At].Find(Key);
                if (Found != nullptr)
                {
                    List.Add(*Found);
                    continue;
                }
                const FVector2f Point(static_cast<float>(V->X), static_cast<float>(V->Y));
                const uint32 Index = static_cast<uint32>(Part.Points.Add(Point));
                Part.Roles.Add(Role);
                Part.Bounds += Point;
                Known[At].Add(Key, Index);
                List.Add(Index);
            }
            ++Out->Triangles;
        }
    }
    return Out;
}
} // namespace PWCity
