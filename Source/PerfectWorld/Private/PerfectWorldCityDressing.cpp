#include "PerfectWorldCityDressing.h"

#include "Components/SpotLightComponent.h"
#include "Engine/StaticMesh.h"
#include "GameFramework/Actor.h"
#include "HAL/PlatformTime.h"
#include "PerfectWorldArt.h"
#include "PerfectWorldCityGeometry.h"
#include "PerfectWorldCityStreets.h"

DEFINE_LOG_CATEGORY_STATIC(LogPWDressing, Log, All);

namespace PWCity
{
namespace
{
using PerfectWorld::CityPackBuildingType;
using PerfectWorld::CityPackRoadClass;
using PerfectWorld::CityTile;
using PerfectWorld::CityTileBuilding;
using PerfectWorld::CityTileLevel;
using PerfectWorld::CityTileMesh;
using PerfectWorld::CityTileSolidKind;
using PerfectWorld::CityTileStreet;
using PerfectWorld::CityTileSurface;
using PerfectWorld::CityTileWall;

struct FCdRow
{
    EDress Kind;
    const TCHAR* Id;
    EDressGroup Group;
};

constexpr EDressGroup CdSmall = EDressGroup::Small;
constexpr EDressGroup CdStreet = EDressGroup::Street;

const FCdRow CdRows[] = {
    {EDress::WindowBarred, TEXT("kit.facade.window_barred"), CdStreet},
    {EDress::LouvreDoor, TEXT("kit.door.balcony_louvred"), CdStreet},
    {EDress::BalconyIron, TEXT("kit.balcony.iron"), CdStreet},
    {EDress::BalconyCast, TEXT("kit.northfacade.balcony_cast_iron"), CdStreet},
    {EDress::BalconyMasonry, TEXT("kit.northfacade.balcony_masonry"), CdStreet},
    {EDress::BalconySlab, TEXT("kit.northfacade.balcony_plain_slab"), CdStreet},
    {EDress::VerandaLeft, TEXT("kit.northfacade.veranda_left_240"), CdStreet},
    {EDress::VerandaMiddle, TEXT("kit.northfacade.veranda_mid_240"), CdStreet},
    {EDress::VerandaRight, TEXT("kit.northfacade.veranda_right_240"), CdStreet},
    {EDress::ShutterA, TEXT("kit.facade.shutter_closed_a"), CdStreet},
    {EDress::ShutterB, TEXT("kit.facade.shutter_closed_b"), CdStreet},
    {EDress::Awning220, TEXT("kit.facade.awning_canvas_220"), CdStreet},
    {EDress::Awning260, TEXT("kit.facade.awning_canvas_260"), CdStreet},
    {EDress::Awning300, TEXT("kit.facade.awning_canvas_300"), CdStreet},
    {EDress::CanopyTin, TEXT("kit.facade.shop_canopy_tin_260"), CdStreet},
    {EDress::DoorDouble, TEXT("kit.facade.house_door_double"), CdStreet},
    {EDress::DoorSingle, TEXT("kit.facade.house_door_single"), CdStreet},
    {EDress::SignBoard, TEXT("kit.facade.sign_board_300"), CdStreet},
    {EDress::Cornice, TEXT("kit.facade.cornice_200"), CdStreet},
    {EDress::CorniceDentil, TEXT("kit.northfacade.cornice_dentil_200"), CdStreet},
    {EDress::CorniceBracket, TEXT("kit.northfacade.cornice_bracketed_200"), CdStreet},
    {EDress::Ledge, TEXT("kit.northfacade.cornice_chajja_200"), CdStreet},
    {EDress::Band, TEXT("kit.facade.floor_band_200"), CdSmall},
    {EDress::Coping, TEXT("kit.facade.coping_200"), CdStreet},
    {EDress::DrainPipe, TEXT("kit.facade.drain_pipe_300"), CdSmall},
    {EDress::DrainFoot, TEXT("kit.facade.drain_pipe_foot"), CdSmall},
    {EDress::MeterBoard, TEXT("kit.facade.meter_board"), CdSmall},
    {EDress::Conduit, TEXT("kit.facade.wall_conduit_bundle_300"), CdSmall},
    {EDress::QuoinA, TEXT("kit.northfacade.quoin_90_060"), CdSmall},
    {EDress::QuoinB, TEXT("kit.northfacade.quoin_90_060_b"), CdSmall},
    {EDress::AcSplit, TEXT("kit.northfacade.ac_split_outdoor"), CdSmall},
    {EDress::AcWindow, TEXT("kit.wall.window_ac"), CdSmall},
    {EDress::ClothSheet, TEXT("kit.northfacade.balcony_cloth_sheet"), CdSmall},
    {EDress::ClothQuilt, TEXT("kit.northfacade.balcony_cloth_quilt"), CdSmall},
    {EDress::ClothSmall, TEXT("kit.northfacade.balcony_cloth_small"), CdSmall},
    {EDress::PotsA, TEXT("kit.northfacade.pots_a"), CdSmall},
    {EDress::PotsB, TEXT("kit.northfacade.pots_b"), CdSmall},
    {EDress::Scaffold, TEXT("kit.northfacade.scaffold_bay_240"), CdStreet},
    {EDress::TankPlain, TEXT("kit.roof.water_tank"), CdStreet},
    {EDress::TankPoly, TEXT("kit.northfacade.tank_poly_1000"), CdStreet},
    {EDress::TankConcrete, TEXT("kit.northfacade.tank_concrete"), CdStreet},
    {EDress::TankSteel, TEXT("kit.northfacade.tank_riveted_steel"), CdStreet},
    {EDress::StairRoom, TEXT("kit.facade.roof_stair_room"), CdStreet},
    {EDress::Aerial, TEXT("kit.facade.roof_aerial"), CdStreet},
    {EDress::PolePower, TEXT("kit.street.pole_power"), CdStreet},
    {EDress::PoleTransformer, TEXT("kit.street.pole_transformer"), CdStreet},
    {EDress::LampPost, TEXT("kit.street.lamp_post"), CdStreet},
    {EDress::Wire, TEXT("kit.transit.wire_contact_10m"), CdStreet},
    {EDress::Bench, TEXT("kit.street.bench_street"), CdSmall},
    {EDress::Bicycle, TEXT("kit.street.bicycle"), CdSmall},
    {EDress::Sacks, TEXT("kit.street.goods_sack_stack"), CdSmall},
    {EDress::VendorCart, TEXT("kit.street.vendor_cart"), CdSmall},
    {EDress::VendorStall, TEXT("kit.street.vendor_stall"), CdStreet},
    {EDress::TeaStall, TEXT("kit.street.tea_stall"), CdStreet},
    {EDress::HandCart, TEXT("kit.street.handcart"), CdSmall},
    {EDress::RainTree, TEXT("kit.trees.rain_tree"), EDressGroup::Tree},
    {EDress::Krishnachura, TEXT("kit.trees.krishnachura"), EDressGroup::Tree},
    {EDress::Banyan, TEXT("kit.trees.banyan"), EDressGroup::Tree},
    {EDress::CoconutPalm, TEXT("kit.trees.coconut_palm"), EDressGroup::Tree},
};
static_assert(UE_ARRAY_COUNT(CdRows) == DressCount, "one row for each piece, in the order of EDress");

/** 0..1 from up to three numbers; the same on every machine. */
double CdRandom(const uint32 Seed, const uint32 A = 0, const uint32 B = 0)
{
    uint32 H = Seed ^ (A * 0x9E3779B1u) ^ (B * 0x85EBCA77u);
    H ^= H >> 16;
    H *= 0x7FEB352Du;
    H ^= H >> 15;
    H *= 0x846CA68Bu;
    H ^= H >> 16;
    return static_cast<double>(H) / 4294967296.0;
}

// ------------------------------------------------------------------ what stands where

constexpr int32 CdMapSide = 1024;
constexpr double CdMapStep = TileCm / CdMapSide; // 50 cm
constexpr uint16 CdDeck = 0xFFFF;

/** Which house covers a spot, 50 cm cells. Bridges and their piers count as one more house. */
struct FCdMap
{
    TArray<uint16> Owner;
    TArray<int32> Covered; // cells for each house

    void Fill(const CityTile& Tile, const CityTileLevel& Level)
    {
        Owner.SetNumZeroed(CdMapSide * CdMapSide);
        const int32 Houses = FMath::Min(static_cast<int32>(Level.Buildings.size()), CdDeck - 1);
        Covered.SetNumZeroed(Houses);
        for (int32 House = 0; House < Houses; ++House)
        {
            const CityTileBuilding& Building = Level.Buildings[House];
            for (uint32 I = Building.FirstRoof; I < Building.FirstRoof + Building.RoofCount; ++I)
            {
                if (Level.Roofs.Surfaces[I] == CityTileSurface::Underside)
                {
                    continue;
                }
                FVector2D Corner[3];
                for (int32 K = 0; K < 3; ++K)
                {
                    const PerfectWorld::CityTileVertex& V = Level.Roofs.Vertices[Level.Roofs.Triangles[I * 3 + K]];
                    Corner[K] = FVector2D(V.X, V.Y);
                }
                Shape(Corner, static_cast<uint16>(House + 1));
            }
        }
        for (const PerfectWorld::CityTileSolid& Solid : Tile.Collision.Solids)
        {
            if (Solid.Kind == CityTileSolidKind::Deck || Solid.Kind == CityTileSolidKind::DeckBarrier || Solid.Kind == CityTileSolidKind::Pier)
            {
                TArray<FVector2D, TInlineAllocator<16>> Points;
                for (uint32 K = 0; K < Solid.PointCount; ++K)
                {
                    const PerfectWorld::CityTileSolidPoint& P = Tile.Collision.Points[Solid.FirstPoint + K];
                    Points.Emplace(P.X, P.Y);
                }
                Shape(Points, CdDeck);
            }
        }
    }

    /** A convex outline in either direction. */
    void Shape(TConstArrayView<FVector2D> Points, const uint16 Value)
    {
        if (Points.Num() < 3)
        {
            return;
        }
        FBox2D Box(ForceInit);
        for (const FVector2D& P : Points)
        {
            Box += P;
        }
        const int32 X0 = FMath::Max(0, FMath::FloorToInt32(Box.Min.X / CdMapStep)), X1 = FMath::Min(CdMapSide - 1, FMath::FloorToInt32(Box.Max.X / CdMapStep));
        const int32 Y0 = FMath::Max(0, FMath::FloorToInt32(Box.Min.Y / CdMapStep)), Y1 = FMath::Min(CdMapSide - 1, FMath::FloorToInt32(Box.Max.Y / CdMapStep));
        for (int32 Y = Y0; Y <= Y1; ++Y)
        {
            for (int32 X = X0; X <= X1; ++X)
            {
                const FVector2D At((X + 0.5) * CdMapStep, (Y + 0.5) * CdMapStep);
                bool bLeft = false;
                bool bRight = false;
                for (int32 K = 0; K < Points.Num(); ++K)
                {
                    const double Side = FVector2D::CrossProduct(Points[(K + 1) % Points.Num()] - Points[K], At - Points[K]);
                    bLeft |= Side > 0.0;
                    bRight |= Side < 0.0;
                }
                uint16& Cell = Owner[Y * CdMapSide + X];
                if (!(bLeft && bRight) && Cell != Value)
                {
                    if (Value != CdDeck && Cell == 0)
                    {
                        ++Covered[Value - 1];
                    }
                    Cell = Value;
                }
            }
        }
    }

    /** 0: nothing, or outside this tile. */
    uint16 At(const FVector2D& P) const
    {
        const int32 X = FMath::FloorToInt32(P.X / CdMapStep);
        const int32 Y = FMath::FloorToInt32(P.Y / CdMapStep);
        return X >= 0 && Y >= 0 && X < CdMapSide && Y < CdMapSide ? Owner[Y * CdMapSide + X] : 0;
    }

    bool IsFree(const FVector2D& P, const double Radius) const
    {
        for (int32 I = 0; I < 8; ++I)
        {
            const double Angle = I * UE_DOUBLE_PI / 4.0;
            if (At(P + FVector2D(FMath::Cos(Angle), FMath::Sin(Angle)) * Radius) != 0)
            {
                return false;
            }
        }
        return At(P) == 0;
    }
};

struct FCdRoad
{
    FVector2D A;
    FVector2D B;
    double Half = 0.0; // of the carriageway
};

/** Street pieces by 32 m squares, each also in the squares it nearly touches. */
struct FCdRoads
{
    static constexpr int32 Side = FDressingPlan::Side;
    static constexpr double Square = TileCm / Side;
    static constexpr double Reach = 2500.0;
    TArray<FCdRoad> All;
    TArray<int32> In[Side * Side];

    explicit FCdRoads(const std::vector<CityTileStreet>& Streets)
    {
        for (const CityTileStreet& Street : Streets)
        {
            if (Street.OnDeck)
            {
                continue;
            }
            for (std::size_t I = 1; I < Street.Points.size(); ++I)
            {
                const FCdRoad Road{FVector2D(Street.Points[I - 1].X, Street.Points[I - 1].Y), FVector2D(Street.Points[I].X, Street.Points[I].Y), Street.WidthCm * 0.5};
                const int32 Index = All.Add(Road);
                const auto Place = [](const double V) { return FMath::Clamp(FMath::FloorToInt32(V / Square), 0, Side - 1); };
                for (int32 Y = Place(FMath::Min(Road.A.Y, Road.B.Y) - Reach); Y <= Place(FMath::Max(Road.A.Y, Road.B.Y) + Reach); ++Y)
                {
                    for (int32 X = Place(FMath::Min(Road.A.X, Road.B.X) - Reach); X <= Place(FMath::Max(Road.A.X, Road.B.X) + Reach); ++X)
                    {
                        In[Y * Side + X].Add(Index);
                    }
                }
            }
        }
    }

    /** Centimetres from P to the edge of the nearest carriageway that lies in front, looking along Normal; Reach when there is none. */
    double GapInFront(const FVector2D& P, const FVector2D& Normal) const
    {
        double Best = Reach;
        const auto Place = [](const double V) { return FMath::Clamp(FMath::FloorToInt32(V / Square), 0, Side - 1); };
        for (const int32 Index : In[Place(P.Y) * Side + Place(P.X)])
        {
            const FCdRoad& Road = All[Index];
            const FVector2D Along = Road.B - Road.A;
            const double T = FMath::Clamp(FVector2D::DotProduct(P - Road.A, Along) / FMath::Max(Along.SizeSquared(), 1.0), 0.0, 1.0);
            const FVector2D To = Road.A + Along * T - P;
            const double Distance = To.Size();
            if (FVector2D::DotProduct(To, Normal) > Distance * 0.5)
            {
                Best = FMath::Min(Best, FMath::Max(0.0, Distance - Road.Half));
            }
        }
        return Best;
    }
};

// ------------------------------------------------------------------ the painted facade, repeated

struct FCdHouse
{
    EFacade Kind = EFacade::Old;
    bool bUnfinished = false; // a building site; other bare brick is lived in
    uint32 Seed = 0;
    double S1 = 0.0, S2 = 0.0, S4 = 0.0;
    double H = 3.0;   // metres from floor to floor
    double Top = 3.0; // roof level, metres
    int32 Storeys = 1;

    bool Is(const EFacade A) const { return Kind == A; }
};

FCdHouse CdReadHouse(const CityTileBuilding& Building)
{
    FCdHouse Out;
    Out.Kind = FacadeOf(Building);
    Out.bUnfinished = Building.Type == CityPackBuildingType::Construction;
    Out.Seed = Building.StyleSeed;
    const float Seed = static_cast<float>(Building.StyleSeed & 0xFFFFu) / 65536.0f;
    Out.S1 = FMath::Frac(Seed * 7.13f);
    Out.S2 = FMath::Frac(Seed * 23.7f);
    Out.S4 = FMath::Frac(Seed * 131.9f);
    Out.Top = (Building.RoofZ - Building.FloorZ) / 100.0;
    Out.H = FMath::Clamp(Out.Top / FMath::Max(1, Building.Floors), 2.4, 6.0);
    Out.Storeys = FMath::Max(1, FMath::FloorToInt32(Out.Top / Out.H + 0.01));
    return Out;
}

/** One wall, seen from the street: U in metres from its left end, height in metres above the ground floor. */
struct FCdWall
{
    int32 Number = 0;
    FVector2D Left;
    FVector2D Right;
    FVector2D Along;  // to the right
    FVector2D Normal; // out
    double L = 0.0;
    double FloorZ = 0.0;
    double Covered = 0.0; // a neighbour hides it up to here
    double Gap = 0.0;     // centimetres to the carriageway in front
    bool bStreet = false;
    bool bShops = false;
    bool bBare = false; // no piece at all: closed land or a cemetery in front
    int32 Bays = 1;
    double Bw = 1.0;
    double Half = 0.5; // half the painted window's width, for every bay that holds a window

    FVector2D Spot(const double U, const double Out) const { return Left + Along * U * 100.0 + Normal * Out * 100.0; }
    double Middle(const int32 Bay) const { return (Bay + 0.5) * Bw; }
    FQuat Turn() const { return FQuat(FVector::UpVector, FMath::Atan2(Along.Y, Along.X)); }
};

void CdLayBays(const FCdHouse& House, const bool bShops, FCdWall& Wall)
{
    double Wide = 3.0;
    double Half = 0.5;
    switch (House.Kind)
    {
    case EFacade::Old: Wide = FMath::Lerp(1.9, 2.4, House.S1); Half = FMath::Lerp(0.42, 0.55, House.S2); break;
    case EFacade::Walkup:
    case EFacade::BareBrick: Wide = FMath::Lerp(2.5, 3.2, House.S1); Half = FMath::Lerp(0.45, 0.70, House.S2); break;
    case EFacade::Flats: Wide = FMath::Lerp(2.8, 3.4, House.S1); Half = FMath::Lerp(0.60, 0.90, House.S2); break;
    case EFacade::Works: Wide = 4.2; Half = 1.1; break;
    case EFacade::Civic: Wide = FMath::Lerp(2.8, 3.4, House.S1); Half = 0.65; break;
    case EFacade::Office: Wide = 3.2; Half = 1.5; break;
    }
    Wall.Bays = FMath::Max(1, FMath::FloorToInt32(Wall.L / Wide));
    Wall.Bw = Wall.L / Wall.Bays;
    Wall.Half = FMath::Min(Half, Wall.Bw * 0.46);
    Wall.bShops = bShops && Wall.Bw >= 2.2;
}

// ------------------------------------------------------------------ the planner

struct FCdPlanner
{
    const CityTile& Tile;
    const CityTileLevel& Level;
    const FDressingKit& Kit;
    FCdMap Map;
    TArray<FDressItem> Items;
    int32 Refused = 0;

    FCdPlanner(const CityTile& InTile, const FDressingKit& InKit) : Tile(InTile), Level(InTile.Level(PerfectWorld::CityTileDetail::Near)), Kit(InKit)
    {
        Map.Fill(Tile, Level);
    }

    void Put(const EDress Kind, const FVector& At, const FQuat& Turn, const FVector& Scale = FVector::OneVector)
    {
        if (Kit[Kind])
        {
            Items.Add({FQuat4f(Turn), FVector3f(At), FVector3f(Scale), Kind});
        }
    }

    void PutOn(const FCdWall& Wall, const EDress Kind, const double U, const double Height, const FVector& Scale = FVector::OneVector, const double Out = 0.0)
    {
        const FVector2D Spot = Wall.Spot(U, Out);
        Put(Kind, FVector(Spot.X, Spot.Y, Wall.FloorZ + Height * 100.0), Wall.Turn(), Scale);
    }

    /** Copies of a 2 m piece from U0 to U1, side by side. */
    void PutRow(const FCdWall& Wall, const EDress Kind, const double U0, const double U1, const double Height, const double ScaleZ = 1.0, const double Out = 0.0)
    {
        const double Length = U1 - U0;
        const int32 Count = FMath::Max(1, FMath::RoundToInt32(Length / 2.0));
        if (Length < 0.5)
        {
            return;
        }
        for (int32 I = 0; I < Count; ++I)
        {
            PutOn(Wall, Kind, U0 + (I + 0.5) * Length / Count, Height, FVector(Length / Count / 2.0, 1.0, ScaleZ), Out);
        }
    }

    EDress FirstOf(std::initializer_list<EDress> Wanted) const
    {
        for (const EDress Kind : Wanted)
        {
            if (Kit[Kind])
            {
                return Kind;
            }
        }
        return EDress::Count;
    }

    /** No house or bridge stands in front of this part of the wall, out to Depth metres. */
    bool IsOpen(const FCdWall& Wall, const double U, const double Width, const double Depth)
    {
        for (double Out = 0.6; Out < Depth + 0.5; Out += 0.5)
        {
            for (const double Step : {-0.5, 0.0, 0.5})
            {
                if (Map.At(Wall.Spot(U + Width * Step, FMath::Min(Out, Depth))) != 0)
                {
                    ++Refused;
                    return false;
                }
            }
        }
        return true;
    }

    FSheetHit Ground(const FVector2D& P) const
    {
        constexpr int32 Side = PerfectWorld::CityTileCollision::CellSide;
        const int32 Column = FMath::Clamp(FMath::FloorToInt32(P.X / CellCm), 0, Side - 1);
        const int32 Row = FMath::Clamp(FMath::FloorToInt32(P.Y / CellCm), 0, Side - 1);
        return SheetAt(Level.Ground, Tile.Collision.GroundFirst[Row * Side + Column], Tile.Collision.GroundFirst[Row * Side + Column + 1], P.X, P.Y);
    }

    /** Dry, public ground beside the traffic. */
    static bool IsStand(const CityTileSurface Surface)
    {
        return Surface == CityTileSurface::Open || Surface == CityTileSurface::Footpath || Surface == CityTileSurface::Green || Surface == CityTileSurface::Works;
    }

    /** Room for a thing with this radius (cm) at P; OutZ is the ground there. */
    bool FindStand(const FVector2D& P, const double Radius, double& OutZ)
    {
        const double Edge = Radius + 50.0;
        bool bGood = P.X > Edge && P.Y > Edge && P.X < TileCm - Edge && P.Y < TileCm - Edge && Map.IsFree(P, Radius);
        for (int32 I = 0; I < 5 && bGood; ++I)
        {
            const FVector2D Offset = I == 0 ? FVector2D::ZeroVector : FVector2D(I < 3 ? Radius : -Radius, I % 2 == 0 ? Radius : -Radius) * 0.7;
            const FSheetHit Hit = Ground(P + Offset);
            bGood = Hit.bHit && IsStand(Hit.Surface);
            if (I == 0)
            {
                OutZ = Hit.Z;
            }
            bGood = bGood && FMath::Abs(Hit.Z - OutZ) < 12.0;
        }
        Refused += bGood ? 0 : 1;
        return bGood;
    }

    void Houses();
    void OneHouse(int32 Index, const FCdRoads& Roads, const FStreetField& Large);
    void GroundFloor(const FCdHouse& House, const FCdWall& Wall, bool bMain);
    void UpperFloors(const FCdHouse& House, const FCdWall& Wall, bool bMain);
    void Lines(const FCdHouse& House, const FCdWall& Wall, TConstArrayView<FCdWall> All, bool bCoping);
    void Roof(const FCdHouse& House, const CityTileBuilding& Building, int32 Index, TConstArrayView<FCdWall> Walls, double Z);
    void InFront(const FCdHouse& House, const FCdWall& Wall);
    void Streets();
    void Poles(const CityTileStreet& Street, uint32 Seed);
    void Trees();
    FDressingPlanPtr Finish();
};

void FCdPlanner::Houses()
{
    const FCdRoads Roads(Tile.Streets);
    const FStreetField Large(Tile.Streets);
    for (int32 Index = 0; Index < Map.Covered.Num(); ++Index)
    {
        OneHouse(Index, Roads, Large);
    }
}

void FCdPlanner::OneHouse(const int32 Index, const FCdRoads& Roads, const FStreetField& Large)
{
    const CityTileBuilding& Building = Level.Buildings[Index];
    if (Building.Type == CityPackBuildingType::Worship || Building.Shed || Building.BridgeCut || Building.Passage || Building.RoofZ - Building.FloorZ < 230)
    {
        return;
    }
    const FCdHouse House = CdReadHouse(Building);
    TArray<FCdWall, TInlineAllocator<16>> Walls;
    for (uint32 I = Building.FirstWall; I < Building.FirstWall + Building.WallCount; ++I)
    {
        const CityTileWall& Source = Level.Walls[I];
        if (Source.Kind != PerfectWorld::CityTileWallKind::Front)
        {
            continue;
        }
        FCdWall Wall;
        Wall.Number = static_cast<int32>(I - Building.FirstWall);
        Wall.Left = FVector2D(Source.X1, Source.Y1);
        Wall.Right = FVector2D(Source.X0, Source.Y0);
        Wall.L = (Wall.Right - Wall.Left).Size() / 100.0;
        if (Wall.L < 0.3)
        {
            continue;
        }
        Wall.Along = (Wall.Right - Wall.Left) / (Wall.L * 100.0);
        Wall.Normal = FVector2D(Source.NormalX, Source.NormalY);
        Wall.FloorZ = Building.FloorZ;
        Wall.Covered = FMath::Max(0.0, (Source.CoveredTo - Building.FloorZ) / 100.0);
        const FVector2D Middle = Wall.Spot(Wall.L * 0.5, 0.0);
        Wall.Gap = Roads.GapInFront(Middle, Wall.Normal);
        Wall.bStreet = Wall.Gap < 900.0 && Wall.Covered < House.H;
        const FSheetHit Front = Ground(Wall.Spot(Wall.L * 0.5, 0.8));
        Wall.bBare = Wall.L < 1.5 || Wall.Covered >= House.Top - 0.6 ||
                     (Front.bHit && (Front.Surface == CityTileSurface::Closed || Front.Surface == CityTileSurface::Cemetery));
        CdLayBays(House, HasShops(Building, Large.OnShoppingStreet(Source)), Wall);
        Walls.Add(Wall);
    }
    int32 Main = INDEX_NONE;
    for (int32 I = 0; I < Walls.Num(); ++I)
    {
        if (Walls[I].bStreet && !Walls[I].bBare && (Main == INDEX_NONE || Walls[I].L > Walls[Main].L))
        {
            Main = I;
        }
    }
    bool bInset = false;
    for (uint32 I = Building.FirstRoof; I < Building.FirstRoof + Building.RoofCount && !bInset; ++I)
    {
        bInset = Level.Roofs.Surfaces[I] == CityTileSurface::Coping;
    }
    for (int32 I = 0; I < Walls.Num(); ++I)
    {
        if (!Walls[I].bBare)
        {
            GroundFloor(House, Walls[I], I == Main);
            UpperFloors(House, Walls[I], I == Main);
            Lines(House, Walls[I], Walls, bInset);
            InFront(House, Walls[I]);
        }
    }
    if (Main != INDEX_NONE && !House.Is(EFacade::Civic) && !House.Is(EFacade::Works))
    {
        Swap(Walls[0], Walls[Main]);
        Roof(House, Building, Index, Walls, bInset ? Building.RoofZ : Building.RoofZ + Building.ParapetCm);
    }
}

/** Modelled windows are shut and dark. The other bays keep the painted ones, whose rooms are lit after dark. */
constexpr double CdClosedShare = 0.5;

void FCdPlanner::GroundFloor(const FCdHouse& House, const FCdWall& Wall, const bool bMain)
{
    if (Wall.bShops)
    {
        // The openings are painted, open by day and shut at night. Pieces go over them, and only a few shops stay shut for good.
        for (int32 Bay = 0; Bay < Wall.Bays; ++Bay)
        {
            const double U = Wall.Middle(Bay);
            const uint32 Key = static_cast<uint32>(Wall.Number * 64 + Bay);
            if (Wall.Covered > 0.1 || House.Top < 3.1 || !IsOpen(Wall, U, Wall.Bw * 0.8, 0.6))
            {
                continue;
            }
            if (CdRandom(House.Seed, Key, 1) < 0.15)
            {
                const double Wide = Wall.Bw * 0.88 + 0.06;
                const EDress Kind = Wide > 2.42 ? EDress::ShutterA : EDress::ShutterB;
                const double Scale = Wide / (Kind == EDress::ShutterA ? 2.6 : 2.2);
                if (Scale > 0.8 && Scale < 1.25)
                {
                    PutOn(Wall, Kind, U, 0.05, FVector(Scale, 1.0, 1.04));
                }
            }
            if (!Wall.bStreet)
            {
                continue;
            }
            const double Pick = CdRandom(House.Seed, Key, 2);
            const double Lift = House.H >= 3.1 ? 0.25 : 0.0;
            if (Pick < 0.62)
            {
                const double Wide = Wall.Bw * 0.94;
                const int32 Count = Wide > 3.6 ? 2 : 1;
                const double Each = Wide / Count;
                const bool bTin = Pick > 0.45 && Each > 2.2 && Each < 3.1 && Kit[EDress::CanopyTin];
                const EDress Kind = bTin ? EDress::CanopyTin : Each < 2.4 ? EDress::Awning220 : Each < 2.8 ? EDress::Awning260 : EDress::Awning300;
                const double Nominal = Kind == EDress::Awning220 ? 2.2 : Kind == EDress::Awning300 ? 3.0 : 2.6;
                if (Wall.Gap > 60.0 && Each > 1.8 && IsOpen(Wall, U, Wall.Bw * 0.8, 1.5))
                {
                    for (int32 I = 0; I < Count; ++I)
                    {
                        PutOn(Wall, Kind, U + (I - (Count - 1) * 0.5) * Each, Lift, FVector(Each / Nominal, 1.0, 1.0));
                    }
                }
            }
            else if (Pick < 0.85 && House.H >= 3.05 && Wall.Bw < 4.0)
            {
                PutOn(Wall, EDress::SignBoard, U, 2.54, FVector(Wall.Bw * 0.95 / 3.0, 1.0, 1.08));
            }
        }
        return;
    }
    const bool bDwelling = House.Is(EFacade::Old) || House.Is(EFacade::Walkup) || House.Is(EFacade::Flats);
    if (!bDwelling || Wall.Covered > 0.1 || House.Top < 2.75)
    {
        return;
    }
    const double Head = FMath::Min(House.Is(EFacade::Old) ? 2.35 : 2.10, House.H - 0.30);
    const int32 DoorBay = bMain && Wall.Half < 0.72 ? static_cast<int32>(CdRandom(House.Seed, 3) * Wall.Bays) : INDEX_NONE;
    for (int32 Bay = 0; Bay < Wall.Bays; ++Bay)
    {
        const double U = Wall.Middle(Bay);
        if (Wall.Bw < 1.5 || !IsOpen(Wall, U, 1.2, 0.6))
        {
            continue;
        }
        const double Wide = FMath::Max(1.0, (Wall.Half * 2.0 + 0.10) / 1.24);
        if (Bay == DoorBay)
        {
            const EDress Kind = House.Is(EFacade::Old) ? FirstOf({EDress::DoorDouble, EDress::DoorSingle}) : FirstOf({EDress::DoorSingle, EDress::DoorDouble});
            if (Kind != EDress::Count)
            {
                PutOn(Wall, Kind, U, 0.0, FVector(Wide, 1.0, FMath::Clamp((Head + 0.10) / 2.40, 0.85, 1.05)));
            }
            const double Beside = (Bay + 1 < Wall.Bays ? Bay + 1 : Bay) * Wall.Bw;
            if (Beside > 0.4 && Wall.Bw - Wall.Half * 2.0 > 0.75)
            {
                PutOn(Wall, EDress::MeterBoard, Beside, 1.25);
                if (House.Top > 5.3)
                {
                    PutOn(Wall, EDress::Conduit, Beside, 2.12);
                }
            }
        }
        else if (Wide < 1.5 && CdRandom(House.Seed, static_cast<uint32>(Wall.Number * 64 + Bay), 4) < CdClosedShare)
        {
            PutOn(Wall, EDress::WindowBarred, U, 0.89, FVector(Wide, 1.0, (Head - 0.95 + 0.12) / 1.23));
        }
    }
}

void FCdPlanner::UpperFloors(const FCdHouse& House, const FCdWall& Wall, const bool bMain)
{
    const uint32 Row = static_cast<uint32>(Wall.Number + 100);
    if (House.Is(EFacade::BareBrick))
    {
        for (int32 I = 0; I < FMath::Min(4, FMath::FloorToInt32(Wall.L / 2.4)) && bMain; ++I)
        {
            for (int32 Lift = 0; Lift < 2 && House.bUnfinished && (Lift + 1) * 4.0 < House.Top + 1.5; ++Lift)
            {
                if (Wall.Gap > 170.0 && IsOpen(Wall, 1.3 + I * 2.4, 2.4, 1.6))
                {
                    PutOn(Wall, EDress::Scaffold, 1.3 + I * 2.4, Lift * 4.0);
                }
            }
        }
        return;
    }
    const bool bOld = House.Is(EFacade::Old);
    const bool bNew = House.Is(EFacade::Walkup) || House.Is(EFacade::Flats);
    if (House.Storeys < 2 || (!bOld && !bNew && !House.Is(EFacade::Office)))
    {
        return;
    }

    // An old house may carry one long iron veranda on its first floor.
    int32 VerandaBays = 0;
    double VerandaFrom = 0.0;
    if (bOld && bMain && Kit[EDress::VerandaLeft] && Kit[EDress::VerandaMiddle] && Kit[EDress::VerandaRight] && House.H >= 2.9 && House.H <= 3.9 && Wall.L >= 5.6 &&
        Wall.Covered <= House.H * 0.9 && CdRandom(House.Seed, 5) < 0.35)
    {
        VerandaBays = FMath::Clamp(FMath::FloorToInt32((Wall.L - 0.6) / 2.4), 2, 5);
        VerandaFrom = (Wall.L - VerandaBays * 2.4) * 0.5;
        if (!IsOpen(Wall, Wall.L * 0.5, VerandaBays * 2.4, 1.7) || !IsOpen(Wall, Wall.L * 0.5, VerandaBays * 1.2, 1.7))
        {
            VerandaBays = 0;
        }
        for (int32 I = 0; I < VerandaBays; ++I)
        {
            const EDress Kind = I == 0 ? EDress::VerandaLeft : I + 1 == VerandaBays ? EDress::VerandaRight : EDress::VerandaMiddle;
            PutOn(Wall, Kind, VerandaFrom + (I + 0.5) * 2.4, House.H, FVector(1.0, 1.0, FMath::Clamp((House.H - 0.02) / 3.11, 0.88, 1.2)));
        }
    }

    const double Taste = CdRandom(House.Seed, 7);
    const EDress Balcony = !bOld ? FirstOf({EDress::BalconySlab, EDress::BalconyIron})
                           : Taste < 0.45 ? FirstOf({EDress::BalconyCast, EDress::BalconyIron})
                           : Taste < 0.75 ? FirstOf({EDress::BalconyIron, EDress::BalconyCast})
                                          : FirstOf({EDress::BalconyMasonry, EDress::BalconyIron});
    const int32 Stride = Wall.Bays > 5 ? 3 : 2;
    const int32 FirstBalcony = static_cast<int32>(CdRandom(House.Seed, 9) * FMath::Min(Stride, Wall.Bays));
    const bool bBalconies = Wall.bStreet && Balcony != EDress::Count && CdRandom(House.Seed, 8) < (bOld ? 0.70 : 0.45);
    for (int32 Storey = 1; Storey < House.Storeys; ++Storey)
    {
        const double Base = Storey * House.H;
        if (Wall.Covered > Base + 0.08 || Base + 2.45 > House.Top)
        {
            continue;
        }
        for (int32 Bay = 0; Bay < Wall.Bays; ++Bay)
        {
            const double U = Wall.Middle(Bay);
            const uint32 Key = static_cast<uint32>(Storey * 64 + Bay);
            const bool bInVeranda = Storey == 1 && VerandaBays > 0 && U > VerandaFrom && U < VerandaFrom + VerandaBays * 2.4;
            const bool bBalcony = bBalconies && !bInVeranda && !(Storey == 1 && VerandaBays > 0) && Bay % Stride == FirstBalcony && Wall.Bw >= 1.75 && IsOpen(Wall, U, 1.8, 1.6);
            if (bOld)
            {
                if (!bBalcony && !bInVeranda && CdRandom(House.Seed + Row, Key, 10) >= CdClosedShare)
                {
                    continue;
                }
                if (Wall.Bw < 1.4 || !IsOpen(Wall, U, 1.0, 0.6))
                {
                    continue;
                }
                // The painted window is either waist high or down to the floor: a full louvred pair covers both.
                const double Wide = FMath::Max(0.95, (Wall.Half * 2.0 + 0.08) / 1.14);
                PutOn(Wall, EDress::LouvreDoor, U, Base + 0.03, FVector(Wide, 1.0, FMath::Min(2.42, House.H - 0.35) / 2.23));
                if (!bBalcony && !bInVeranda)
                {
                    PutOn(Wall, EDress::BalconyIron, U, Base + 0.03, FVector(Wide * 1.22 / 1.76, 0.24, 0.92)); // a rail at the sill, a hand deep
                }
            }
            if (bBalcony)
            {
                const double Wide = bOld ? 1.0 : FMath::Clamp(Wall.Bw * 0.88 / 1.76, 0.85, 1.75);
                PutOn(Wall, Balcony, U, Base, FVector(Wide, 1.0, 1.0));
                const double Wash = CdRandom(House.Seed + Row, Key, 11);
                if (Wash < 0.40)
                {
                    const EDress Cloth = Wash < 0.14 ? EDress::ClothSheet : Wash < 0.26 ? EDress::ClothQuilt : EDress::ClothSmall;
                    PutOn(Wall, Cloth, U + (CdRandom(House.Seed + Row, Key, 12) - 0.5) * 0.6, Base + 1.0, FVector::OneVector, Balcony == EDress::BalconySlab ? 1.10 : 0.97);
                }
                if (CdRandom(House.Seed + Row, Key, 13) < 0.35)
                {
                    PutOn(Wall, Wash < 0.5 ? EDress::PotsA : EDress::PotsB, U + (Wash < 0.25 ? 0.42 : -0.42) * Wide, Base + 0.01, FVector::OneVector, 0.72);
                }
            }
            // Machines hang on the solid wall between two bays, which no painted opening reaches.
            if (!bOld && Bay + 1 < Wall.Bays && Wall.Bw * 0.12 > 0.25 && CdRandom(House.Seed + Row, Key, 14) < 0.16 && IsOpen(Wall, U + Wall.Bw * 0.5, 0.9, 0.6))
            {
                if (Kit[EDress::AcSplit])
                {
                    PutOn(Wall, EDress::AcSplit, U + Wall.Bw * 0.5, Base + 1.35);
                }
                else
                {
                    PutOn(Wall, EDress::AcWindow, U + Wall.Bw * 0.5, Base + 2.2);
                }
            }
        }
    }
}

void FCdPlanner::Lines(const FCdHouse& House, const FCdWall& Wall, const TConstArrayView<FCdWall> All, const bool bCoping)
{
    const bool bOld = House.Is(EFacade::Old);
    const bool bFine = bOld || House.Is(EFacade::Civic); // broad bands as painted; no ornament of ours on a public building
    if (House.Is(EFacade::Works) || !Wall.bStreet)
    {
        return;
    }
    // Which wall goes on round the corner, and whether that corner points outward.
    const FCdWall* Next = nullptr;
    const FCdWall* Before = nullptr;
    for (const FCdWall& Other : All)
    {
        Next = FVector2D::DistSquared(Other.Left, Wall.Right) < 4.0 ? &Other : Next;
        Before = FVector2D::DistSquared(Other.Right, Wall.Left) < 4.0 ? &Other : Before;
    }
    const bool bOutRight = Next != nullptr && FVector2D::DotProduct(Next->Right - Next->Left, Wall.Normal) < -10.0;
    const bool bOutLeft = Before != nullptr && FVector2D::DotProduct(Before->Left - Before->Right, Wall.Normal) < -10.0;

    if (!House.Is(EFacade::Office))
    {
        for (int32 Storey = 1; Storey < House.Storeys; ++Storey)
        {
            const double Base = Storey * House.H;
            if (Wall.Covered > Base || Base + 0.6 > House.Top)
            {
                continue;
            }
            const bool bLedge = House.Is(EFacade::Flats) && CdRandom(House.Seed, 21) < 0.35 && Kit[EDress::Ledge] && IsOpen(Wall, Wall.L * 0.5, Wall.L * 0.9, 0.9);
            if (bLedge)
            {
                PutRow(Wall, EDress::Ledge, 0.0, Wall.L, Base - 0.12);
            }
            else
            {
                const double Half = bFine ? 0.11 : 0.055;
                PutRow(Wall, EDress::Band, 0.0, Wall.L, Base + 0.02 - Half, Half * 2.0 / 0.12);
            }
        }
    }

    if (House.Top > 2.9 && Wall.Covered < House.Top - 0.5)
    {
        const double Taste = CdRandom(House.Seed, 22);
        EDress Kind = EDress::Cornice;
        double Out = 0.14, Under = 0.16, Tall = 1.27;
        if (bOld && Taste < 0.42 && Kit[EDress::CorniceDentil] && House.H > 2.85)
        {
            Kind = EDress::CorniceDentil;
            Out = 0.31, Under = 0.32, Tall = 1.0;
        }
        else if (bOld && Taste < 0.72 && Kit[EDress::CorniceBracket] && House.H > 2.95)
        {
            Kind = EDress::CorniceBracket;
            Out = 0.55, Under = 0.36, Tall = 1.0;
        }
        if (IsOpen(Wall, Wall.L * 0.5, Wall.L * 0.9, FMath::Max(0.6, Out)))
        {
            // The runs of two walls cross at an outer corner and fill it; a few millimetres keep their tops from fighting.
            const double Hair = (Wall.Number & 1) * 0.004;
            PutRow(Wall, Kind, bOutLeft ? -Out : 0.0, Wall.L + (bOutRight ? Out : 0.0), House.Top - Under - Hair, Tall);
        }
        if (bCoping)
        {
            PutRow(Wall, EDress::Coping, 0.0, Wall.L, House.Top + 0.90, 1.0, -0.075);
        }
    }

    if (Wall.L >= 4.0 && !House.Is(EFacade::Office) && Wall.Covered < 0.1 && House.Top > 3.3)
    {
        // The pipe stands exactly on the painted one.
        const double U = House.S4 > 0.5 ? Wall.L - 0.55 : 0.55;
        const double From = Wall.bShops ? 3.05 : 0.72;
        const double Length = House.Top - 0.12 - From;
        const int32 Count = FMath::RoundToInt32(Length / 3.0);
        for (int32 I = 0; I < Count && IsOpen(Wall, U, 0.2, 0.6); ++I)
        {
            PutOn(Wall, EDress::DrainPipe, U, From + I * Length / Count, FVector(1.0, 1.0, Length / Count / 3.0));
        }
        if (!Wall.bShops && Count > 0)
        {
            PutOn(Wall, EDress::DrainFoot, U, 0.0);
        }
    }

    const bool bSquare = bOutRight && FMath::Abs(FVector2D::DotProduct(Next->Normal, Wall.Normal)) < 0.12;
    if (bOld && bSquare && !Next->bBare && CdRandom(House.Seed, 23) < 0.55 && Wall.Covered < 0.1 && Next->Covered < 0.1 && Wall.L > 2.0 && Next->L > 1.5)
    {
        const double Height = House.Top - 0.35;
        const int32 Count = FMath::Max(1, FMath::RoundToInt32(Height / 0.6));
        for (int32 I = 0; I < Count; ++I)
        {
            const EDress Kind = CdRandom(House.Seed, static_cast<uint32>(I), 24) < 0.3 ? FirstOf({EDress::QuoinB, EDress::QuoinA}) : EDress::QuoinA;
            PutOn(Wall, Kind, Wall.L, I * Height / Count, FVector(1.0, 1.0, Height / Count / 0.6));
        }
    }
}

void FCdPlanner::Roof(const FCdHouse& House, const CityTileBuilding& Building, const int32 Index, const TConstArrayView<FCdWall> Walls, const double Z)
{
    const double Area = Map.Covered[Index] * FMath::Square(CdMapStep / 100.0);
    if (Area < 30.0 || Walls.IsEmpty())
    {
        return;
    }
    TArray<TPair<FVector2D, double>, TInlineAllocator<8>> Taken;
    const FQuat Turn = Walls[0].Turn();
    const auto Place = [&](const EDress Kind, const double Radius, const uint32 Salt)
    {
        if (Kind == EDress::Count || !Kit[Kind])
        {
            return;
        }
        for (uint32 Try = 0; Try < 8; ++Try)
        {
            const FCdWall& From = Walls[static_cast<int32>(CdRandom(House.Seed, Salt, Try * 3) * Walls.Num())];
            const FVector2D P = From.Spot(From.L * CdRandom(House.Seed, Salt, Try * 3 + 1), -(Radius / 100.0 + 0.4 + 3.5 * CdRandom(House.Seed, Salt, Try * 3 + 2)));
            bool bGood = Map.At(P) == Index + 1;
            for (int32 I = 0; I < 8 && bGood; ++I)
            {
                const double Angle = I * UE_DOUBLE_PI / 4.0;
                bGood = Map.At(P + FVector2D(FMath::Cos(Angle), FMath::Sin(Angle)) * (Radius + 30.0)) == Index + 1;
            }
            for (const TPair<FVector2D, double>& Other : Taken)
            {
                bGood = bGood && FVector2D::Distance(P, Other.Key) > Radius + Other.Value + 20.0;
            }
            if (bGood)
            {
                Taken.Emplace(P, Radius);
                Put(Kind, FVector(P.X, P.Y, Z), Turn);
                return;
            }
        }
    };
    if (Area > 70.0 && House.Storeys >= 2 && CdRandom(House.Seed, 31) < 0.45)
    {
        Place(EDress::StairRoom, 190.0, 32);
    }
    const double Taste = CdRandom(House.Seed, 33);
    const EDress Tank = House.Is(EFacade::Old) ? (Taste < 0.35   ? FirstOf({EDress::TankSteel, EDress::TankPlain})
                                                    : Taste < 0.65 ? FirstOf({EDress::TankConcrete, EDress::TankPlain})
                                                                   : FirstOf({EDress::TankPlain, EDress::TankPoly}))
                                                 : (Taste < 0.4 ? FirstOf({EDress::TankPlain, EDress::TankPoly}) : FirstOf({EDress::TankPoly, EDress::TankPlain}));
    const int32 Tanks = Building.Type == CityPackBuildingType::Flats || Area > 220.0 ? 3 : CdRandom(House.Seed, 34) < 0.8 ? 1 : 0;
    for (int32 I = 0; I < Tanks; ++I)
    {
        Place(Tank, 95.0, 35 + static_cast<uint32>(I));
    }
    if (CdRandom(House.Seed, 40) < 0.30)
    {
        Place(EDress::Aerial, 40.0, 41);
    }
    if (CdRandom(House.Seed, 42) < 0.35)
    {
        Place(EDress::PotsB, 45.0, 43);
    }
}

void FCdPlanner::InFront(const FCdHouse& House, const FCdWall& Wall)
{
    if (!Wall.bStreet || Wall.Covered > 0.1 || Wall.Gap < 130.0 || House.Is(EFacade::Civic) || House.Is(EFacade::Works))
    {
        return;
    }
    // Things against the wall stand between two bays, so no door is blocked in the picture.
    for (int32 Bay = 1; Bay < Wall.Bays; ++Bay)
    {
        const double Pick = CdRandom(House.Seed, static_cast<uint32>(Wall.Number * 64 + Bay), 51);
        const double U = Bay * Wall.Bw;
        const EDress Kind = Wall.bShops ? (Pick < 0.14 ? EDress::Sacks : Pick < 0.26 ? EDress::Bicycle : Pick < 0.32 ? EDress::Bench : EDress::Count)
                                        : (Pick < 0.07 ? EDress::Bicycle : Pick < 0.11 ? EDress::Bench : EDress::Count);
        double Z = 0.0;
        const double Out = Kind == EDress::Sacks ? 0.42 : 0.50;
        const FVector2D At = Wall.Spot(U, Out);
        if (Kind != EDress::Count && Map.At(At + Wall.Normal * 40.0) == 0 && Ground(At).bHit && IsStand(Ground(At).Surface))
        {
            Z = Ground(At).Z;
            const FQuat Lean = FQuat(FVector::UpVector, FMath::DegreesToRadians((CdRandom(House.Seed, static_cast<uint32>(Bay), 52) - 0.5) * 8.0));
            Put(Kind, FVector(At.X, At.Y, Z), Wall.Turn() * Lean);
        }
    }
    // Trade on a wide footpath or on the open edge of the street.
    if (Wall.Gap > 330.0 && Wall.L > 3.0)
    {
        const double Pick = CdRandom(House.Seed, static_cast<uint32>(Wall.Number), 53);
        const EDress Kind = Pick < 0.10 ? EDress::TeaStall : Pick < 0.18 ? EDress::VendorStall : Pick < 0.30 ? EDress::VendorCart : Pick < 0.36 ? EDress::HandCart : EDress::Count;
        const double Radius = Kind == EDress::VendorCart ? 65.0 : 135.0;
        const FVector2D At = Wall.Spot(Wall.L * (0.3 + 0.4 * CdRandom(House.Seed, static_cast<uint32>(Wall.Number), 54)), Wall.Gap / 100.0 - Radius / 100.0 - 0.25);
        double Z = 0.0;
        if (Kind != EDress::Count && FindStand(At, Radius, Z))
        {
            Put(Kind, FVector(At.X, At.Y, Z), Wall.Turn());
        }
    }
}

// ------------------------------------------------------------------ along the streets

/** Places every Spacing centimetres along a street: the point on its centre line and the way it runs. */
void CdWalk(const CityTileStreet& Street, const double Start, const double Spacing, TFunctionRef<void(int32, const FVector2D&, const FVector2D&)> Visit)
{
    double Next = Start;
    double Done = 0.0;
    int32 Number = 0;
    for (std::size_t I = 1; I < Street.Points.size(); ++I)
    {
        const FVector2D A(Street.Points[I - 1].X, Street.Points[I - 1].Y);
        const FVector2D B(Street.Points[I].X, Street.Points[I].Y);
        const double Length = (B - A).Size();
        for (; Length > 1.0 && Next <= Done + Length; Next += Spacing)
        {
            Visit(Number++, A + (B - A) * ((Next - Done) / Length), (B - A) / Length);
        }
        Done += Length;
    }
}

void FCdPlanner::Streets()
{
    for (const CityTileStreet& Street : Tile.Streets)
    {
        if (Street.OnDeck || Street.Passage || Street.Points.size() < 2)
        {
            continue;
        }
        const uint32 Seed = static_cast<uint32>(Street.Way) ^ static_cast<uint32>(Street.Way >> 32) ^ static_cast<uint32>(Street.Points[0].X * 31 + Street.Points[0].Y);
        const bool bLit = !Street.FootOnly && Street.WidthCm >= 300 && Street.Class != CityPackRoadClass::Service && Street.Class != CityPackRoadClass::Track;
        const double Edge = Street.WidthCm * 0.5 + (Street.FootpathCm >= 80 ? 38.0 : 28.0);
        const double First = CdRandom(Seed, 1) < 0.5 ? 1.0 : -1.0;
        if (bLit)
        {
            CdWalk(Street, 400.0 + 1200.0 * CdRandom(Seed, 2), 2800.0, [&](const int32 Number, const FVector2D& At, const FVector2D& Way)
            {
                // Lamps stand on alternate sides. Where a door, a stall or a crossing is in the way, the next free place within a few steps takes the lamp.
                for (int32 Try = 0; Try < 6; ++Try)
                {
                    const double Side = (Number + Try) % 2 == 0 ? First : -First;
                    const FVector2D Out = FVector2D(-Way.Y, Way.X) * Side;
                    const FVector2D Foot = At + Way * (Try / 2 * 260.0) + Out * Edge;
                    double Z = 0.0;
                    if (FindStand(Foot, 25.0, Z))
                    {
                        // Its front, mesh +Y, leans over the street.
                        Put(EDress::LampPost, FVector(Foot.X, Foot.Y, Z), FQuat(FVector::UpVector, FMath::Atan2(Out.X, -Out.Y)));
                        break;
                    }
                }
            });
        }
        const bool bWires = !Street.FootOnly && Street.WidthCm >= 260 && Street.WidthCm <= 1000 &&
                            (Street.Class == CityPackRoadClass::Residential || Street.Class == CityPackRoadClass::Unclassified || Street.Class == CityPackRoadClass::LivingStreet ||
                             Street.Class == CityPackRoadClass::Tertiary || Street.Class == CityPackRoadClass::Service || Street.Class == CityPackRoadClass::Road);
        if (bWires)
        {
            Poles(Street, Seed);
        }
    }
}

void FCdPlanner::Poles(const CityTileStreet& Street, const uint32 Seed)
{
    const double Side = CdRandom(Seed, 1) < 0.5 ? -1.0 : 1.0; // where no lamp stands first
    const double Edge = Street.WidthCm * 0.5 + 30.0;
    TOptional<FVector> LastTop;
    FVector2D LastArm = FVector2D::ZeroVector;
    CdWalk(Street, 300.0 + 1400.0 * CdRandom(Seed, 3), 3000.0, [&](const int32 Number, const FVector2D& At, const FVector2D& Way)
    {
        const FVector2D Out = FVector2D(-Way.Y, Way.X) * Side;
        double Z = 0.0;
        const FVector2D Foot = At + Out * Edge;
        if (!FindStand(Foot, 25.0, Z))
        {
            LastTop.Reset();
            return;
        }
        // The cross-arm (mesh X) lies across the street.
        const FQuat Turn(FVector::UpVector, FMath::Atan2(Out.Y, Out.X));
        Put(Number % 7 == 3 ? EDress::PoleTransformer : EDress::PolePower, FVector(Foot.X, Foot.Y, Z), Turn);
        const FVector Top(Foot.X, Foot.Y, Z + 850.0);
        if (LastTop.IsSet() && Kit[EDress::Wire])
        {
            for (const double Arm : {-60.0, 0.0, 60.0})
            {
                const FVector From = LastTop.GetValue() + FVector(LastArm.X, LastArm.Y, 0.0) * Arm;
                const FVector To = Top + FVector(Out.X, Out.Y, 0.0) * Arm;
                constexpr int32 Pieces = 4;
                const auto Cord = [&](const double T) { return FMath::Lerp(From, To, T) - FVector(0.0, 0.0, 4.0 * 45.0 * T * (1.0 - T)); };
                for (int32 I = 0; I < Pieces; ++I)
                {
                    const FVector A = Cord(static_cast<double>(I) / Pieces);
                    const FVector Run = Cord(static_cast<double>(I + 1) / Pieces) - A;
                    const FQuat Lie = FRotator(FMath::RadiansToDegrees(FMath::Atan2(Run.Z, Run.Size2D())), FMath::RadiansToDegrees(FMath::Atan2(Run.Y, Run.X)), 0.0).Quaternion();
                    // The piece is a tram's wire, modelled six metres above its pivot.
                    Put(EDress::Wire, A - Lie.RotateVector(FVector(0.0, 0.0, 599.5)), Lie, FVector(Run.Size() / 1000.0, 1.0, 1.0));
                }
            }
        }
        LastTop = Top;
        LastArm = Out;
    });
}

// ------------------------------------------------------------------ trees

struct FCdTree
{
    EDress Kind;
    double Height; // of the model, centimetres
    double Crown;  // its radius
};
constexpr FCdTree CdRain{EDress::RainTree, 1240.0, 980.0};
constexpr FCdTree CdKrishna{EDress::Krishnachura, 860.0, 555.0};
constexpr FCdTree CdBanyan{EDress::Banyan, 1240.0, 790.0};
constexpr FCdTree CdPalm{EDress::CoconutPalm, 1280.0, 400.0};

void FCdPlanner::Trees()
{
    if (!Kit.HasTrees())
    {
        return;
    }
    for (const PerfectWorld::CityTileTree& Tree : Tile.Trees)
    {
        const FVector2D At(Tree.At.X, Tree.At.Y);
        const double Height = FMath::Clamp(Tree.HeightCm, 250, 2200);
        // Free room for the crown: houses that are lower than its underside do not count.
        const double Underside = Tree.At.Z + Height * 0.45;
        double Room = 900.0;
        for (double R = 100.0; R < Room; R += 100.0)
        {
            for (int32 I = 0; I < 12; ++I)
            {
                const double Angle = I * UE_DOUBLE_PI / 6.0;
                const uint16 Owner = Map.At(At + FVector2D(FMath::Cos(Angle), FMath::Sin(Angle)) * R);
                if (Owner == CdDeck || (Owner != 0 && Level.Buildings[Owner - 1].RoofZ > Underside))
                {
                    Room = R;
                }
            }
        }
        bool bWater = false;
        for (int32 I = 0; I < 6 && !bWater; ++I)
        {
            const double Angle = I * UE_DOUBLE_PI / 3.0;
            const FSheetHit Near = Ground(At + FVector2D(FMath::Cos(Angle), FMath::Sin(Angle)) * 1200.0);
            bWater = Near.bHit && (Near.Surface == CityTileSurface::WaterBank || Near.Surface == CityTileSurface::WaterBed);
        }
        const FSheetHit Here = Ground(At);
        const bool bSoil = Here.bHit && (Here.Surface == CityTileSurface::Green || Here.Surface == CityTileSurface::Wood || Here.Surface == CityTileSurface::Open);

        const double Pick = CdRandom(Tree.Seed, 1);
        FCdTree Kind = CdKrishna;
        if ((Height > 500.0 && Room < 260.0) || Pick < (bWater ? 0.45 : 0.10))
        {
            Kind = CdPalm;
        }
        else if (Height > 850.0 && Room > 450.0)
        {
            const double Again = CdRandom(Tree.Seed, 2);
            Kind = Again < 0.58 ? CdRain : Again < 0.74 && bSoil && Room > 600.0 ? CdBanyan : CdKrishna;
        }
        else if (Height > 600.0 && Room > 350.0 && CdRandom(Tree.Seed, 2) < 0.30)
        {
            Kind = CdRain;
        }
        const double Tall = FMath::Clamp(Height / Kind.Height, 0.30, 1.45);
        // Young trees are slimmer. A crown may touch a wall lightly, but not stand in a room.
        const double Wide = FMath::Clamp(FMath::Min(Tall * FMath::Lerp(0.85, 1.12, CdRandom(Tree.Seed, 3)), (Room + 120.0) / Kind.Crown), Tall * 0.45, Tall * 1.15);
        Put(Kind.Kind, FVector(At.X, At.Y, Tree.At.Z), FQuat(FVector::UpVector, CdRandom(Tree.Seed, 4) * 2.0 * UE_DOUBLE_PI), FVector(Wide, Wide, Tall));
    }
}

FDressingPlanPtr FCdPlanner::Finish()
{
    constexpr double Square = TileCm / FDressingPlan::Side;
    TSharedRef<FDressingPlan, ESPMode::ThreadSafe> Plan = MakeShared<FDressingPlan, ESPMode::ThreadSafe>();
    const auto PartOf = [](const FDressItem& Item)
    {
        const int32 X = FMath::Clamp(FMath::FloorToInt32(Item.At.X / Square), 0, FDressingPlan::Side - 1);
        const int32 Y = FMath::Clamp(FMath::FloorToInt32(Item.At.Y / Square), 0, FDressingPlan::Side - 1);
        return (Y * FDressingPlan::Side + X) * DressGroups + static_cast<int32>(GroupOf(Item.Kind));
    };
    TArray<TPair<int32, int32>> Order; // part and kind together, place in Items
    Order.Reserve(Items.Num());
    for (int32 I = 0; I < Items.Num(); ++I)
    {
        Order.Emplace(PartOf(Items[I]) * DressCount + static_cast<int32>(Items[I].Kind), I);
    }
    Order.Sort([](const TPair<int32, int32>& A, const TPair<int32, int32>& B) { return A.Key != B.Key ? A.Key < B.Key : A.Value < B.Value; });
    Plan->Items.Reserve(Items.Num());
    Plan->First.SetNumZeroed(FDressingPlan::Cells * DressGroups + 1);
    for (const TPair<int32, int32>& Entry : Order)
    {
        Plan->Items.Add(Items[Entry.Value]);
        ++Plan->First[Entry.Key / DressCount + 1];
    }
    for (int32 I = 1; I < Plan->First.Num(); ++I)
    {
        Plan->First[I] += Plan->First[I - 1];
    }
    Plan->Refused = Refused;
    return Plan;
}

// ------------------------------------------------------------------ distances for the game thread

/** Shown from the first number inwards, kept up to the second. */
struct FCdRange
{
    double Show;
    double Keep;
};
constexpr FCdRange CdSmallRange{5500.0, 6500.0};
constexpr FCdRange CdStreetRange{11000.0, 12500.0};
constexpr FCdRange CdTreeRange[TreeLevels] = {{4500.0, 5300.0}, {16000.0, 17500.0}, {75000.0, 80000.0}};
constexpr double CdReplanStep = 400.0;

int8 CdTreeLevel(const double Distance, const int8 Now)
{
    for (int8 Level = 0; Level < TreeLevels; ++Level)
    {
        if (Distance < (Now != INDEX_NONE && Now <= Level ? CdTreeRange[Level].Keep : CdTreeRange[Level].Show))
        {
            return Level;
        }
    }
    return INDEX_NONE;
}

double CdMs(const uint64 From)
{
    return FPlatformTime::ToMilliseconds64(FPlatformTime::Cycles64() - From);
}
} // namespace

EDressGroup GroupOf(const EDress Kind)
{
    return CdRows[static_cast<int32>(Kind)].Group;
}

FString DressPiece(const EDress Kind, const int32 Level)
{
    const FCdRow& Row = CdRows[static_cast<int32>(Kind)];
    checkSlow(Row.Kind == Kind);
    return Row.Group == EDressGroup::Tree ? FString::Printf(TEXT("%s_l%d"), Row.Id, Level) : FString(Row.Id);
}

bool FDressingKit::HasTrees() const
{
    bool bAll = true;
    for (int32 I = FirstTree; I < DressCount; ++I)
    {
        bAll = bAll && Has[I];
    }
    return bAll;
}

TConstArrayView<FDressItem> FDressingPlan::In(const int32 Cell, const EDressGroup Group) const
{
    const int32 Part = Cell * DressGroups + static_cast<int32>(Group);
    return First.IsValidIndex(Part + 1) ? TConstArrayView<FDressItem>(Items).Slice(First[Part], First[Part + 1] - First[Part]) : TConstArrayView<FDressItem>();
}

int32 FDressingPlan::Num(const EDressGroup Group) const
{
    int32 Out = 0;
    for (int32 Cell = 0; Cell < Cells; ++Cell)
    {
        Out += In(Cell, Group).Num();
    }
    return Out;
}

int32 FDressingPlan::Num(const EDress Kind) const
{
    int32 Out = 0;
    for (const FDressItem& Item : Items)
    {
        Out += Item.Kind == Kind ? 1 : 0;
    }
    return Out;
}

FDressingPlanPtr PlanDressing(const CityTile& Tile, const FDressingKit& Kit, const bool bStreets)
{
    TRACE_CPUPROFILER_EVENT_SCOPE(PWCity_PlanDressing);
    bool bAny = false;
    for (const bool bHas : Kit.Has)
    {
        bAny = bAny || bHas;
    }
    if (!bAny || (!bStreets && !Kit.HasTrees()))
    {
        return nullptr;
    }
    FCdPlanner Planner(Tile, Kit);
    if (bStreets)
    {
        Planner.Houses();
        Planner.Streets();
    }
    Planner.Trees();
    return Planner.Finish();
}

// ------------------------------------------------------------------ game thread

int32 FCityDressing::MeshSlot(const EDress Kind, const int32 Level)
{
    const int32 Index = static_cast<int32>(Kind);
    return Index < FirstTree ? Index : FirstTree + (Index - FirstTree) * TreeLevels + Level;
}

FCityDressing::FCityDressing(const bool bUseArt)
{
    TSharedRef<FDressingKit, ESPMode::ThreadSafe> Found = MakeShared<FDressingKit, ESPMode::ThreadSafe>();
    int32 Pieces = 0;
    for (int32 I = 0; I < DressCount && bUseArt; ++I)
    {
        const EDress Kind = static_cast<EDress>(I);
        const int32 Levels = I < FirstTree ? 1 : TreeLevels;
        bool bAll = true;
        for (int32 Level = 0; Level < Levels; ++Level)
        {
            UStaticMesh* const Mesh = PWArt::Piece(FName(*DressPiece(Kind, Level)));
            Meshes[MeshSlot(Kind, Level)].Reset(Mesh);
            bAll = bAll && Mesh != nullptr;
        }
        Found->Has[I] = bAll;
        Pieces += bAll ? 1 : 0;
    }
    Kit = Found;
    UE_LOG(LogPWDressing, Display, TEXT("City dressing: %d of %d pieces installed; trees %s."), Pieces, DressCount, Kit->HasTrees() ? TEXT("modelled") : TEXT("as balls"));
}

FCityDressing::~FCityDressing()
{
    Shutdown();
}

UInstancedStaticMeshComponent* FCityDressing::Component(AActor& Root, const int32 Slot)
{
    if (UInstancedStaticMeshComponent* const Known = Components[Slot].Get())
    {
        return Known;
    }
    UInstancedStaticMeshComponent* const Made = NewObject<UInstancedStaticMeshComponent>(&Root, NAME_None, RF_Transient);
    const bool bTree = Slot >= FirstTree;
    const bool bSmall = !bTree && GroupOf(static_cast<EDress>(Slot)) == EDressGroup::Small;
    Made->SetStaticMesh(Meshes[Slot].Get());
    Made->SetMobility(EComponentMobility::Static);
    Made->SetupAttachment(Root.GetRootComponent());
    Made->SetCollisionEnabled(ECollisionEnabled::NoCollision);
    Made->SetCanEverAffectNavigation(false);
    Made->SetGenerateOverlapEvents(false);
    // The farthest trees are a few cards; their shadows would cost more than they show.
    Made->SetCastShadow(!(bTree && (Slot - FirstTree) % TreeLevels == TreeLevels - 1));
    Made->bAffectDistanceFieldLighting = !bSmall;
    Made->bAffectDynamicIndirectLighting = !bSmall;
    Made->RegisterComponent();
    Components[Slot] = Made;
    return Made;
}

void FCityDressing::Hide(FLivePart& Part, const bool bTree)
{
    for (FLiveRun& Run : Part.Runs)
    {
        if (UInstancedStaticMeshComponent* const At = Components[Run.Mesh].Get())
        {
            At->RemoveInstancesById(Run.Ids, false);
        }
        (bTree ? Stats.Trees : Stats.Instances) -= Run.Ids.Num();
    }
    Part.Runs.Reset();
    Part.Level = INDEX_NONE;
}

void FCityDressing::SetPlan(const FTileKey& Key, const FDressingPlanPtr& Plan)
{
    if (!Plan.IsValid())
    {
        DropTile(Key);
        return;
    }
    FTileDressing& Tile = Tiles.FindOrAdd(Key);
    if (Tile.Parts.IsEmpty())
    {
        Tile.Parts.SetNum(FDressingPlan::Cells * DressGroups);
    }
    for (int32 Part = 0; Part < Tile.Parts.Num(); ++Part)
    {
        const int32 Cell = Part / DressGroups;
        const EDressGroup Group = static_cast<EDressGroup>(Part % DressGroups);
        const bool bTree = Group == EDressGroup::Tree;
        // The same tile always plans the same trees, so equal numbers mean equal trees.
        if (Tile.Parts[Part].Level != INDEX_NONE && !(bTree && Tile.Plan.IsValid() && Tile.Plan->In(Cell, Group).Num() == Plan->In(Cell, Group).Num()))
        {
            Hide(Tile.Parts[Part], bTree);
        }
    }
    Tile.Plan = Plan;
    bReplan = true;
}

void FCityDressing::DropTile(const FTileKey& Key)
{
    FTileDressing Tile;
    if (Tiles.RemoveAndCopyValue(Key, Tile))
    {
        for (int32 Part = 0; Part < Tile.Parts.Num(); ++Part)
        {
            Hide(Tile.Parts[Part], Part % DressGroups == static_cast<int32>(EDressGroup::Tree));
        }
        bReplan = true;
    }
}

void FCityDressing::Replan(const FVector& Viewer)
{
    if (bReplan)
    {
        LampsAt = FVector(1.0e12, 0.0, 0.0); // other tiles, other lamps
    }
    PlannedAt = Viewer;
    bReplan = false;
    Queue.Reset();
    struct FWanted
    {
        FTileKey Key;
        int32 Part;
        int32 Count;
        double Distance;
        bool bShown;
    };
    TArray<FWanted> Near;
    const FVector2D At(Viewer.X, Viewer.Y);
    constexpr double Square = TileCm / FDressingPlan::Side;
    constexpr double Far = 1.0e9;
    for (const auto& Entry : Tiles)
    {
        const FVector Corner = TileOrigin(Entry.Key);
        for (int32 Cell = 0; Cell < FDressingPlan::Cells; ++Cell)
        {
            const FVector2D Low(Corner.X + Cell % FDressingPlan::Side * Square, Corner.Y + Cell / FDressingPlan::Side * Square);
            const double Distance = DistanceTo(FBox2D(Low, Low + FVector2D(Square, Square)), At);
            for (int32 Group = 0; Group < DressGroups; ++Group)
            {
                const int32 Part = Cell * DressGroups + Group;
                const int32 Count = Entry.Value.Plan->In(Cell, static_cast<EDressGroup>(Group)).Num();
                const int8 Now = Entry.Value.Parts[Part].Level;
                if (Count == 0)
                {
                    continue;
                }
                if (Group == static_cast<int32>(EDressGroup::Tree))
                {
                    const int8 Level = CdTreeLevel(Distance, Now);
                    if (Level != Now)
                    {
                        Queue.Add({Entry.Key, Part, Level, Level == INDEX_NONE ? Far : Distance});
                    }
                    continue;
                }
                const FCdRange& Range = Group == static_cast<int32>(EDressGroup::Small) ? CdSmallRange : CdStreetRange;
                if (Distance < (Now != INDEX_NONE ? Range.Keep : Range.Show))
                {
                    Near.Add({Entry.Key, Part, Count, Distance, Now != INDEX_NONE});
                }
                else if (Now != INDEX_NONE)
                {
                    Queue.Add({Entry.Key, Part, INDEX_NONE, Far});
                }
            }
        }
    }
    Near.Sort([](const FWanted& A, const FWanted& B) { return A.Distance < B.Distance; });
    int32 Sum = 0;
    Stats.LeftOut = 0;
    for (const FWanted& Wanted : Near)
    {
        const bool bRoom = Sum + Wanted.Count <= MaxInstances;
        Sum += bRoom ? Wanted.Count : 0;
        Stats.LeftOut += bRoom ? 0 : 1;
        if (bRoom != Wanted.bShown)
        {
            Queue.Add({Wanted.Key, Wanted.Part, static_cast<int8>(bRoom ? 0 : INDEX_NONE), bRoom ? Wanted.Distance : Far});
        }
    }
    Queue.Sort([](const FChange& A, const FChange& B) { return A.Order > B.Order; });
}

bool FCityDressing::Apply(AActor& Root, const FChange& Change)
{
    FTileDressing* const Tile = Tiles.Find(Change.Key);
    if (Tile == nullptr || !Tile->Plan.IsValid() || Tile->Parts[Change.Part].Level == Change.Level)
    {
        return false;
    }
    FLivePart& Part = Tile->Parts[Change.Part];
    const EDressGroup Group = static_cast<EDressGroup>(Change.Part % DressGroups);
    const bool bTree = Group == EDressGroup::Tree;
    Hide(Part, bTree); // a tree's old level goes and its new one comes in the same frame
    Part.Level = Change.Level;
    if (Change.Level == INDEX_NONE)
    {
        return true;
    }
    const FVector Corner = TileOrigin(Change.Key);
    const TConstArrayView<FDressItem> Items = Tile->Plan->In(Change.Part / DressGroups, Group);
    TArray<FTransform> Places;
    for (int32 From = 0; From < Items.Num();)
    {
        int32 To = From;
        Places.Reset();
        for (; To < Items.Num() && Items[To].Kind == Items[From].Kind; ++To)
        {
            Places.Emplace(FQuat(Items[To].Turn), Corner + FVector(Items[To].At), FVector(Items[To].Scale));
        }
        const int32 Slot = MeshSlot(Items[From].Kind, Change.Level);
        FLiveRun& Run = Part.Runs.AddDefaulted_GetRef();
        Run.Mesh = Slot;
        Run.Ids = Component(Root, Slot)->AddInstancesById(Places, false, false);
        (bTree ? Stats.Trees : Stats.Instances) += Run.Ids.Num();
        From = To;
    }
    return true;
}

void FCityDressing::LightLamps(AActor& Root, const FVector& Viewer, const float Night)
{
    constexpr double Reach = 11000.0;    // with the lamp posts themselves
    constexpr double Head = 580.0;       // the lens of kit.street.lamp_post, 90 cm out over the street
    constexpr float Lumens = 7500.0f;    // a 70 W street lamp
    constexpr float Radius = 2400.0f;
    if (Night <= 0.01f ? LampNight <= 0.01f : FMath::IsNearlyEqual(Night, LampNight, 0.02f) && FVector::DistSquared2D(Viewer, LampsAt) < FMath::Square(600.0))
    {
        return;
    }
    LampNight = Night;
    LampsAt = Viewer;
    struct FPost
    {
        FVector At;
        double Distance;
        bool bCool;
    };
    TArray<FPost> Posts;
    constexpr double Square = TileCm / FDressingPlan::Side;
    for (const auto& Entry : Tiles)
    {
        const FVector Corner = TileOrigin(Entry.Key);
        for (int32 Cell = 0; Cell < FDressingPlan::Cells && Night > 0.01f; ++Cell)
        {
            const FVector2D Low(Corner.X + Cell % FDressingPlan::Side * Square, Corner.Y + Cell / FDressingPlan::Side * Square);
            if (DistanceTo(FBox2D(Low, Low + FVector2D(Square, Square)), FVector2D(Viewer.X, Viewer.Y)) > Reach)
            {
                continue;
            }
            for (const FDressItem& Item : Entry.Value.Plan->In(Cell, EDressGroup::Street))
            {
                if (Item.Kind == EDress::LampPost)
                {
                    const FVector At = Corner + FVector(Item.At) + FQuat(Item.Turn).RotateVector(FVector(0.0, 90.0, Head)); // the import turns the model's -Y to +Y
                    Posts.Add({At, FVector::Dist2D(At, Viewer), CdRandom(static_cast<uint32>(Item.At.X), static_cast<uint32>(Item.At.Y)) < 0.45});
                }
            }
        }
    }
    Posts.Sort([](const FPost& A, const FPost& B) { return A.Distance < B.Distance; });
    for (int32 I = 0; I < MaxLamps; ++I)
    {
        USpotLightComponent* Lamp = Lamps[I].Get();
        if (!Posts.IsValidIndex(I))
        {
            if (Lamp != nullptr)
            {
                Lamp->SetVisibility(false);
            }
            continue;
        }
        if (Lamp == nullptr)
        {
            Lamp = NewObject<USpotLightComponent>(&Root, NAME_None, RF_Transient);
            Lamp->SetMobility(EComponentMobility::Movable);
            Lamp->SetupAttachment(Root.GetRootComponent());
            Lamp->SetIntensityUnits(ELightUnits::Lumens);
            Lamp->SetCastShadows(false);
            Lamp->SetAttenuationRadius(Radius);
            Lamp->SetInnerConeAngle(38.0f);
            Lamp->SetOuterConeAngle(78.0f);
            Lamp->SetSourceRadius(12.0f);
            Lamp->SetVolumetricScatteringIntensity(1.5f);
            Lamp->RegisterComponent();
            Lamps[I] = Lamp;
        }
        const double Fade = FMath::Clamp((Reach - Posts[I].Distance) / 2000.0, 0.0, 1.0);
        Lamp->SetWorldLocationAndRotation(Posts[I].At, FRotator(-90.0, 0.0, 0.0));
        Lamp->SetLightColor(Posts[I].bCool ? FLinearColor(0.86f, 0.93f, 1.0f) : FLinearColor(1.0f, 0.66f, 0.34f));
        Lamp->SetIntensity(Lumens * Night * static_cast<float>(Fade));
        Lamp->SetVisibility(true);
    }
}

void FCityDressing::Update(AActor* const Root, const FVector& Viewer, const float Night, const double BudgetMs)
{
    if (Root == nullptr || Tiles.IsEmpty())
    {
        Queue.Reset();
        bReplan = false;
        return;
    }
    TRACE_CPUPROFILER_EVENT_SCOPE(PWCity_Dressing);
    const uint64 Start = FPlatformTime::Cycles64();
    if (bReplan || FVector::DistSquared2D(Viewer, PlannedAt) > FMath::Square(CdReplanStep))
    {
        Replan(Viewer);
    }
    bool bWorked = false;
    while (!Queue.IsEmpty() && (!bWorked || CdMs(Start) < BudgetMs))
    {
        bWorked |= Apply(*Root, Queue.Pop(EAllowShrinking::No));
    }
    Stats.Waiting = Queue.Num();
    if (Queue.IsEmpty())
    {
        LightLamps(*Root, Viewer, Night);
    }
    if (bWorked)
    {
        Stats.Components = 0;
        for (const TWeakObjectPtr<UInstancedStaticMeshComponent>& Known : Components)
        {
            Stats.Components += Known.IsValid() && Known->GetInstanceCount() > 0 ? 1 : 0;
        }
        Stats.WorstMs = FMath::Max(Stats.WorstMs, CdMs(Start));
    }
}

void FCityDressing::Shutdown()
{
    if (Stats.WorstMs > 0.0)
    {
        UE_LOG(LogPWDressing, Display, TEXT("City dressing: closed with %d pieces and %d trees in %d meshes, worst %.2f ms in a frame."), Stats.Instances, Stats.Trees,
               Stats.Components, Stats.WorstMs);
    }
    Tiles.Empty();
    Queue.Empty();
    for (TWeakObjectPtr<UInstancedStaticMeshComponent>& Known : Components)
    {
        Known.Reset();
    }
    for (TStrongObjectPtr<UStaticMesh>& Mesh : Meshes)
    {
        Mesh.Reset();
    }
    Stats = FDressingStats();
}
} // namespace PWCity
