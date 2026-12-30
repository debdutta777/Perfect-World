#include "PerfectWorldCityGeometry.h"

#include "PerfectWorldCityStreets.h"
#include "StaticMeshResources.h"

#include <algorithm>

namespace PWCity
{
namespace
{
using PerfectWorld::CityTileMesh;
using PerfectWorld::CityTileSurface;
using PerfectWorld::CityTileVertex;
using PerfectWorld::CityTileWall;

constexpr int32 CgUvChannels = 4;

/** Height of a sheet at the corners of its triangles: the river, its slope and its bed have the same corners seen from above. */
using FCgHeights = TMap<FIntPoint, int32>;

FCgHeights CgHeights(const CityTileMesh& Mesh, const bool bWater)
{
    FCgHeights Out;
    for (std::size_t I = 0; I < Mesh.Surfaces.size(); ++I)
    {
        const CityTileSurface Surface = Mesh.Surfaces[I];
        if (bWater ? Surface != CityTileSurface::Water : Surface != CityTileSurface::WaterBank && Surface != CityTileSurface::WaterBed)
        {
            continue;
        }
        for (std::size_t K = 0; K < 3; ++K)
        {
            const CityTileVertex& V = Mesh.Vertices[Mesh.Triangles[I * 3 + K]];
            Out.Add(FIntPoint(V.X, V.Y), V.Z);
        }
    }
    return Out;
}

/** What a mesh of the tile is painted with, besides its own corners. */
struct FCgLook
{
    const FStreetField* Streets = nullptr;
    /** The other sheet: water for the ground, the bed for the water. */
    const FCgHeights* Other = nullptr;
    FMeshOptions::EGroundSlots Slots = FMeshOptions::EGroundSlots::All;
};

ESlot CgMerged(const ESlot Slot, const FMeshOptions::EGroundSlots Slots)
{
    if (Slot == ESlot::Water || Slots == FMeshOptions::EGroundSlots::All)
    {
        return Slot;
    }
    if (Slots == FMeshOptions::EGroundSlots::One)
    {
        return ESlot::Distant;
    }
    return Slot == ESlot::Grass ? ESlot::Earth : Slot == ESlot::Roof || Slot == ESlot::Steel ? ESlot::Concrete : Slot;
}

struct FCgVertex
{
    FVector3f Position;
    FVector3f Normal;
    FVector3f Tangent;
    FColor Colour;
    FFacadeUv Uv;
};

/** Collects the vertices and the triangles of one block, sorted by material slot. */
struct FCgBlock
{
    TArray<FCgVertex> Vertices;
    TArray<uint32> Triangles[SlotCount];

    /** Corners in the CORE's order; the swap to Unreal's front face happens here and nowhere else. */
    void Triangle(const ESlot Slot, const uint32 A, const uint32 B, const uint32 C)
    {
        TArray<uint32>& List = Triangles[static_cast<int32>(Slot)];
        List.Add(A);
        List.Add(C);
        List.Add(B);
    }
};

int32 CgBlockIndex(const double X, const double Y, const int32 PerSide)
{
    const double Size = TileCm / PerSide;
    const int32 Column = FMath::Clamp(FMath::FloorToInt32(X / Size), 0, PerSide - 1);
    const int32 Row = FMath::Clamp(FMath::FloorToInt32(Y / Size), 0, PerSide - 1);
    return Row * PerSide + Column;
}

FVector3f CgPoint(const CityTileVertex& V)
{
    return FVector3f(static_cast<float>(V.X), static_cast<float>(V.Y), static_cast<float>(V.Z));
}

/** Equal corners of the ground share a vertex when their normal and colour agree too. */
struct FCgKey
{
    uint32 Vertex = 0;
    uint32 Colour = 0;
    int32 Normal = 0;
    int32 Street = 0; // piece of a street and its paint
    bool operator==(const FCgKey&) const = default;
    friend uint32 GetTypeHash(const FCgKey& Key)
    {
        return HashCombineFast(HashCombineFast(::GetTypeHash(Key.Vertex), ::GetTypeHash(Key.Colour)), HashCombineFast(::GetTypeHash(Key.Normal), ::GetTypeHash(Key.Street)));
    }
};

void CgAddMesh(TArray<FCgBlock>& Blocks, const int32 PerSide, const CityTileMesh& Mesh, const FCgLook& Look)
{
    TArray<TMap<FCgKey, uint32>> Known;
    Known.SetNum(Blocks.Num());
    const int32 Count = static_cast<int32>(Mesh.Surfaces.size());
    for (int32 I = 0; I < Count; ++I)
    {
        const CityTileSurface Surface = Mesh.Surfaces[I];
        if (Surface == CityTileSurface::Nabapara)
        {
            continue; // the lane has its own ground
        }
        const uint32 Index[3] = {Mesh.Triangles[I * 3], Mesh.Triangles[I * 3 + 1], Mesh.Triangles[I * 3 + 2]};
        const CityTileVertex& A = Mesh.Vertices[Index[0]];
        const CityTileVertex& B = Mesh.Vertices[Index[1]];
        const CityTileVertex& C = Mesh.Vertices[Index[2]];
        const FVector Cross = FVector::CrossProduct(FVector(B.X - A.X, B.Y - A.Y, B.Z - A.Z), FVector(C.X - A.X, C.Y - A.Y, C.Z - A.Z));
        const double Length = Cross.Size();
        if (Length < 1.0)
        {
            continue;
        }
        FColor Colour;
        const ESlot Slot = CgMerged(SurfaceSlot(Surface, Colour), Look.Slots);
        const EGround Kind = GroundOf(Surface);
        Colour.A = static_cast<uint8>(static_cast<int32>(Kind) * 16 + 8);
        // Steps of 1/32 let almost level ground share its vertices; the difference in shading is under two degrees.
        const FIntVector Step(FMath::RoundToInt32(Cross.X / Length * 32.0), FMath::RoundToInt32(Cross.Y / Length * 32.0), FMath::RoundToInt32(Cross.Z / Length * 32.0));
        const FVector3f Normal = FVector3f(FVector(Step.X, Step.Y, Step.Z).GetSafeNormal());
        const FVector3f Side = FMath::Abs(Normal.X) < 0.9f ? FVector3f(1.0f, 0.0f, 0.0f) : FVector3f(0.0f, 1.0f, 0.0f);
        const FVector3f Tangent = (Side - Normal * FVector3f::DotProduct(Side, Normal)).GetSafeNormal();
        const double MidX = (static_cast<double>(A.X) + B.X + C.X) / 3.0;
        const double MidY = (static_cast<double>(A.Y) + B.Y + C.Y) / 3.0;
        const int32 At = CgBlockIndex(MidX, MidY, PerSide);
        FStreetPlace Street;
        ELaneMark Mark = ELaneMark::None;
        if (Look.Streets != nullptr && (Kind == EGround::MainRoad || Kind == EGround::Lane))
        {
            Street = Look.Streets->At(MidX, MidY, Surface == CityTileSurface::DeckTop);
            Mark = Kind == EGround::MainRoad ? Look.Streets->MarkAt(Street, MidX, MidY) : ELaneMark::None;
        }
        FCgBlock& Block = Blocks[At];
        uint32 Out[3];
        for (int32 Corner = 0; Corner < 3; ++Corner)
        {
            const FCgKey Key{Index[Corner], Colour.DWColor(), (Step.X + 32) * 65 * 65 + (Step.Y + 32) * 65 + Step.Z + 32,
                              Street.IsValid() ? (Street.Street << 14 ^ Street.Piece << 2) + static_cast<int32>(Mark) + 1 : 0};
            if (const uint32* Found = Known[At].Find(Key))
            {
                Out[Corner] = *Found;
                continue;
            }
            const FVector3f Position = CgPoint(Mesh.Vertices[Index[Corner]]);
            FCgVertex Vertex{Position, Normal, Tangent, Colour, FFacadeUv{}};
            FGroundUv Uv;
            Uv.Place = FVector2f(Position.X / 100.0f, Position.Y / 100.0f);
            const CityTileVertex& Point = Mesh.Vertices[Index[Corner]];
            if (Street.IsValid())
            {
                const FVector2f Place = Street.Coordinates(Point.X, Point.Y);
                Uv.Street = FVector2f(Place.X, static_cast<float>(Street.HalfWidth / 100.0));
                Uv.Line = FVector2f(Place.Y, static_cast<float>(Mark));
            }
            if (Surface == CityTileSurface::Water)
            {
                const int32* const Bed = Look.Other != nullptr ? Look.Other->Find(FIntPoint(Point.X, Point.Y)) : nullptr;
                Uv.Water.X = Bed != nullptr ? static_cast<float>(Point.Z - *Bed) / 100.0f : 1.5f;
            }
            else if (Kind == EGround::Bank && Look.Other != nullptr)
            {
                if (const int32* const Level = Look.Other->Find(FIntPoint(Point.X, Point.Y)))
                {
                    Uv.Water.X = static_cast<float>(Point.Z - *Level) / 100.0f;
                }
            }
            Vertex.Uv = {Uv.Place, Uv.Street, Uv.Line, Uv.Water};
            Out[Corner] = static_cast<uint32>(Block.Vertices.Add(Vertex));
            Known[At].Add(Key, Out[Corner]);
        }
        Block.Triangle(Slot, Out[0], Out[1], Out[2]);
    }
}

void CgAddWalls(TArray<FCgBlock>& Blocks, const PerfectWorld::CityTileLevel& Level, const FMeshOptions& Options, const FStreetField* Streets)
{
    for (const CityTileWall& Wall : Level.Walls)
    {
        const PerfectWorld::CityTileBuilding& House = Level.Buildings[Wall.Building];
        const FPlaster Plaster = PlasterOf(House.StyleSeed);
        const float Length = static_cast<float>(FMath::Abs(Wall.U1 - Wall.U0)) / 100.0f;
        const float Left = static_cast<float>(FMath::Min(Wall.U0, Wall.U1));
        const float Top = CityTileWall::VMetres(House.RoofZ, House.FloorZ);
        const float FloorHeight = FMath::Clamp(Top / FMath::Max(1, House.Floors), 2.4f, 6.0f);
        const bool bPlain = Wall.Kind != PerfectWorld::CityTileWallKind::Front;
        FFacadeUv Uv;
        // A covered height above the top means "no window anywhere".
        Uv.Limits = FVector2f(bPlain ? Top + 100.0f : FMath::Max(0.0f, CityTileWall::VMetres(Wall.CoveredTo, House.FloorZ)), Top);
        Uv.House = FVector2f(static_cast<float>(House.StyleSeed & 0xFFFFu) / 65536.0f, FloorHeight);
        const bool bShops = !bPlain && HasShops(House, Streets != nullptr && Streets->OnShoppingStreet(Wall));
        Uv.Wall = FVector2f(Length, 2.0f * static_cast<float>(FacadeOf(House)) + (bShops ? 1.0f : 0.0f));

        const FVector3f Normal(Wall.NormalX, Wall.NormalY, 0.0f);
        // Seen from outside, point 1 is on the left and U grows to the right: from point 1 to point 0.
        const FVector3f Tangent = FVector3f(static_cast<float>(Wall.X0 - Wall.X1), static_cast<float>(Wall.Y0 - Wall.Y1), 0.0f).GetSafeNormal();
        const std::array<CityTileVertex, 4> Corners = PerfectWorld::CityTileWallCorners(Wall);
        FCgBlock& Block = Blocks[CgBlockIndex((static_cast<double>(Wall.X0) + Wall.X1) / 2.0, (static_cast<double>(Wall.Y0) + Wall.Y1) / 2.0, Options.BlocksPerSide)];
        uint32 Out[4];
        for (int32 Corner = 0; Corner < 4; ++Corner)
        {
            const bool bPoint0 = Corner == 0 || Corner == 3;
            Uv.Along = FVector2f((static_cast<float>(bPoint0 ? Wall.U0 : Wall.U1) - Left) / 100.0f, CityTileWall::VMetres(Corners[Corner].Z, House.FloorZ));
            Out[Corner] = static_cast<uint32>(Block.Vertices.Add(FCgVertex{CgPoint(Corners[Corner]), Normal, Tangent, Plaster.Colour, Uv}));
        }
        const ESlot Slot = Options.bFacadeMaterial ? ESlot::PlasterPale : Plaster.Family;
        Block.Triangle(Slot, Out[0], Out[1], Out[2]);
        Block.Triangle(Slot, Out[0], Out[2], Out[3]);
    }
}

FMeshBlock CgFinish(const FCgBlock& Source)
{
    FMeshBlock Out;
    TArray<uint32> Indices;
    TArray<FStaticMeshSection> Sections;
    for (int32 Slot = 0; Slot < SlotCount; ++Slot)
    {
        const TArray<uint32>& List = Source.Triangles[Slot];
        if (List.IsEmpty())
        {
            continue;
        }
        FStaticMeshSection& Section = Sections.AddDefaulted_GetRef();
        Section.MaterialIndex = Out.Slots.Num();
        Section.FirstIndex = static_cast<uint32>(Indices.Num());
        Section.NumTriangles = static_cast<uint32>(List.Num() / 3);
        Section.MinVertexIndex = MAX_uint32;
        Section.MaxVertexIndex = 0;
        for (const uint32 Index : List)
        {
            Section.MinVertexIndex = FMath::Min(Section.MinVertexIndex, Index);
            Section.MaxVertexIndex = FMath::Max(Section.MaxVertexIndex, Index);
        }
        // The ground is the lowest thing there is: its shadow falls on nothing, and it would fill whole shadow pages.
        const ESlot Kind = static_cast<ESlot>(Slot);
        Section.bCastShadow = Kind != ESlot::Water && Kind != ESlot::Earth && Kind != ESlot::Grass && Kind != ESlot::Road && Kind != ESlot::Footpath;
        Indices.Append(List);
        Out.Slots.Add(static_cast<ESlot>(Slot));
    }
    if (Indices.IsEmpty())
    {
        return Out;
    }

    const int32 Count = Source.Vertices.Num();
    Out.Data = MakeUnique<FStaticMeshRenderData>();
    Out.Data->AllocateLODResources(1);
    FStaticMeshLODResources& Lod = Out.Data->LODResources[0];
    FPositionVertexBuffer& Positions = Lod.VertexBuffers.PositionVertexBuffer;
    FStaticMeshVertexBuffer& Attributes = Lod.VertexBuffers.StaticMeshVertexBuffer;
    FColorVertexBuffer& Colours = Lod.VertexBuffers.ColorVertexBuffer;
    Positions.Init(static_cast<uint32>(Count), false);
    // Half floats have steps of 6 cm at 100 m, which would bend every window: full floats, and this must be said before Init.
    Attributes.SetUseFullPrecisionUVs(true);
    Attributes.Init(static_cast<uint32>(Count), CgUvChannels, false);
    Colours.Init(static_cast<uint32>(Count), false);
    for (int32 I = 0; I < Count; ++I)
    {
        const FCgVertex& Vertex = Source.Vertices[I];
        const uint32 At = static_cast<uint32>(I);
        Positions.VertexPosition(At) = Vertex.Position;
        Attributes.SetVertexTangents(At, Vertex.Tangent, FVector3f::CrossProduct(Vertex.Normal, Vertex.Tangent), Vertex.Normal);
        Attributes.SetVertexUV(At, 0, Vertex.Uv.Along);
        Attributes.SetVertexUV(At, 1, Vertex.Uv.Limits);
        Attributes.SetVertexUV(At, 2, Vertex.Uv.House);
        Attributes.SetVertexUV(At, 3, Vertex.Uv.Wall);
        Colours.VertexColor(At) = Vertex.Colour;
        Out.Bounds += FVector(Vertex.Position);
    }
    Lod.bHasColorVertexData = true;
    Lod.IndexBuffer.SetIndices(Indices, Count > MAX_uint16 ? EIndexBufferStride::Force32Bit : EIndexBufferStride::Force16Bit);
    for (const FStaticMeshSection& Section : Sections)
    {
        Lod.Sections.Add(Section);
    }
    Out.Data->Bounds = FBoxSphereBounds(Out.Bounds);
    Out.Data->ScreenSize[0].Default = 1.0f;
    Out.Vertices = Count;
    Out.Triangles = Indices.Num() / 3;
    // Position 12, tangents 8, four full UV pairs 32, colour 4.
    Out.Bytes = static_cast<int64>(Count) * (12 + 8 + 8 * CgUvChannels + 4) + static_cast<int64>(Indices.Num()) * (Count > MAX_uint16 ? 4 : 2);
    return Out;
}
} // namespace

const TCHAR* SlotName(const ESlot Slot)
{
    static const TCHAR* const Names[] = {TEXT("PlasterPale"), TEXT("PlasterWarm"), TEXT("PlasterCool"), TEXT("PlasterBrick"), TEXT("Roof"), TEXT("Earth"),
                                         TEXT("Grass"), TEXT("Road"), TEXT("Footpath"), TEXT("Concrete"), TEXT("Steel"), TEXT("Water"), TEXT("Distant")};
    static_assert(UE_ARRAY_COUNT(Names) == SlotCount, "one name per slot");
    return Names[static_cast<int32>(Slot)];
}

FColor SlotColour(const ESlot Slot)
{
    static const FColor Colours[] = {FColor(214, 208, 192), FColor(214, 178, 122), FColor(164, 190, 188), FColor(160, 92, 70), FColor(132, 127, 119), FColor(108, 97, 81),
                                     FColor(84, 98, 54), FColor(72, 71, 70), FColor(126, 121, 112), FColor(136, 133, 126), FColor(104, 92, 84), FColor(84, 76, 58),
                                     FColor(104, 98, 84)};
    static_assert(UE_ARRAY_COUNT(Colours) == SlotCount, "one colour per slot");
    return Colours[static_cast<int32>(Slot)];
}

ESlot SurfaceSlot(const PerfectWorld::CityTileSurface Surface, FColor& OutColour)
{
    ESlot Slot = ESlot::Earth;
    switch (Surface)
    {
    case CityTileSurface::Green: Slot = ESlot::Grass; OutColour = FColor(84, 98, 54); return Slot;
    case CityTileSurface::Wood: Slot = ESlot::Grass; OutColour = FColor(62, 78, 42); return Slot;
    case CityTileSurface::Farm: Slot = ESlot::Grass; OutColour = FColor(100, 104, 58); return Slot;
    case CityTileSurface::Wetland: Slot = ESlot::Grass; OutColour = FColor(74, 84, 52); return Slot;
    case CityTileSurface::Cemetery: Slot = ESlot::Grass; OutColour = FColor(88, 98, 60); return Slot;
    case CityTileSurface::Closed: Slot = ESlot::Grass; OutColour = FColor(86, 92, 60); return Slot;
    case CityTileSurface::Works: OutColour = FColor(112, 104, 93); return Slot;
    case CityTileSurface::RailLand:
    case CityTileSurface::RailBed: OutColour = FColor(98, 91, 83); return Slot;
    case CityTileSurface::Track:
    case CityTileSurface::GatePlot: OutColour = FColor(122, 109, 89); return Slot;
    case CityTileSurface::WaterBank: OutColour = FColor(102, 91, 73); return Slot;
    case CityTileSurface::WaterBed: OutColour = FColor(66, 58, 43); return Slot;
    case CityTileSurface::MainRoad:
    case CityTileSurface::Lane:
    case CityTileSurface::DeckTop: Slot = ESlot::Road; break;
    case CityTileSurface::FootStreet:
    case CityTileSurface::Footpath:
    case CityTileSurface::Kerb: Slot = ESlot::Footpath; break;
    case CityTileSurface::Water: Slot = ESlot::Water; break;
    case CityTileSurface::Roof: Slot = ESlot::Roof; break;
    case CityTileSurface::Coping:
    case CityTileSurface::Underside:
    case CityTileSurface::DeckSide:
    case CityTileSurface::DeckBarrier:
    case CityTileSurface::Pier:
    case CityTileSurface::BoundaryWall: Slot = ESlot::Concrete; break;
    case CityTileSurface::Rail:
    case CityTileSurface::TramRail: Slot = ESlot::Steel; break;
    default: break; // Open, UnderRamp and anything new: earth
    }
    OutColour = SlotColour(Slot);
    return Slot;
}

EGround GroundOf(const PerfectWorld::CityTileSurface Surface)
{
    switch (Surface)
    {
    case CityTileSurface::Green:
    case CityTileSurface::Wood:
    case CityTileSurface::Farm:
    case CityTileSurface::Wetland:
    case CityTileSurface::Cemetery:
    case CityTileSurface::Closed: return EGround::Grass;
    case CityTileSurface::RailBed: return EGround::Ballast;
    case CityTileSurface::WaterBank:
    case CityTileSurface::WaterBed: return EGround::Bank;
    case CityTileSurface::MainRoad:
    case CityTileSurface::DeckTop: return EGround::MainRoad;
    case CityTileSurface::Lane: return EGround::Lane;
    case CityTileSurface::FootStreet:
    case CityTileSurface::Footpath: return EGround::Footpath;
    case CityTileSurface::Kerb: return EGround::Kerb;
    case CityTileSurface::Roof: return EGround::Roof;
    case CityTileSurface::Coping:
    case CityTileSurface::Underside:
    case CityTileSurface::DeckSide:
    case CityTileSurface::DeckBarrier:
    case CityTileSurface::Pier:
    case CityTileSurface::BoundaryWall: return EGround::Concrete;
    case CityTileSurface::Rail:
    case CityTileSurface::TramRail: return EGround::Steel;
    default: return EGround::Soil;
    }
}

EFacade FacadeOf(const PerfectWorld::CityTileBuilding& House)
{
    using EType = PerfectWorld::CityPackBuildingType;
    const uint32 Pick = (House.StyleSeed >> 20) % 100u;
    if (House.Shed)
    {
        return EFacade::Works;
    }
    // The shares are a believable mix chosen by eye: the map gives storeys and use, never the year of a house.
    switch (House.Type)
    {
    case EType::Works:
    case EType::Roof: return EFacade::Works;
    case EType::Construction: return EFacade::BareBrick;
    case EType::Civic:
    case EType::Worship: return EFacade::Civic;
    case EType::Hut: return Pick < 60u ? EFacade::BareBrick : EFacade::Walkup;
    case EType::Commercial: return House.Floors >= 5 || Pick < 35u ? EFacade::Office : Pick < 70u ? EFacade::Old : EFacade::Walkup;
    default: break;
    }
    if (House.Floors >= 5)
    {
        return Pick < 88u ? EFacade::Flats : EFacade::Walkup;
    }
    if (House.Floors == 4)
    {
        return Pick < 12u ? EFacade::Old : Pick < 60u ? EFacade::Walkup : EFacade::Flats;
    }
    return Pick < 32u ? EFacade::Old : Pick < 88u ? EFacade::Walkup : EFacade::BareBrick;
}

bool HasShops(const PerfectWorld::CityTileBuilding& House, const bool bShoppingStreet)
{
    using EType = PerfectWorld::CityPackBuildingType;
    if (House.Shed || House.Type == EType::Works || House.Type == EType::Roof || House.Type == EType::Construction || House.Type == EType::Civic || House.Type == EType::Worship)
    {
        return false;
    }
    const uint32 Pick = (House.StyleSeed >> 16) % 16u;
    return House.Type == EType::Commercial || (bShoppingStreet ? Pick < 13u : Pick < 3u);
}

FPlaster PlasterOf(const uint32 StyleSeed)
{
    struct FRow
    {
        FColor Colour;
        ESlot Family;
        uint32 Weight;
    };
    // Weathered limewash and cement paint. The weights are a believable mix chosen by eye, not a survey.
    static const FRow Rows[] = {
        {FColor(222, 218, 206), ESlot::PlasterPale, 16}, {FColor(212, 203, 182), ESlot::PlasterPale, 14}, {FColor(190, 186, 176), ESlot::PlasterPale, 12},
        {FColor(168, 164, 156), ESlot::PlasterPale, 8},  {FColor(218, 194, 148), ESlot::PlasterWarm, 9},  {FColor(206, 160, 96), ESlot::PlasterWarm, 6},
        {FColor(214, 168, 152), ESlot::PlasterWarm, 7},  {FColor(196, 138, 122), ESlot::PlasterWarm, 4},  {FColor(170, 192, 170), ESlot::PlasterCool, 6},
        {FColor(148, 182, 184), ESlot::PlasterCool, 5},  {FColor(160, 178, 200), ESlot::PlasterCool, 5},  {FColor(164, 92, 70), ESlot::PlasterBrick, 5},
        {FColor(142, 78, 62), ESlot::PlasterBrick, 3}};
    uint32 Total = 0;
    for (const FRow& Row : Rows)
    {
        Total += Row.Weight;
    }
    // The seed is already a hash, but neighbours in the same row must not follow each other through the table.
    uint32 Mixed = StyleSeed;
    Mixed ^= Mixed >> 16;
    Mixed *= 0x7FEB352Du;
    Mixed ^= Mixed >> 15;
    Mixed *= 0x846CA68Bu;
    Mixed ^= Mixed >> 16;
    uint32 Pick = Mixed % Total;
    const FRow* Chosen = &Rows[0];
    for (const FRow& Row : Rows)
    {
        Chosen = &Row;
        if (Pick < Row.Weight)
        {
            break;
        }
        Pick -= Row.Weight;
    }
    // Age: up to 9 % darker or lighter, and a slight lean to grey.
    const float Light = 0.91f + 0.18f * static_cast<float>((Mixed >> 8) & 0xFFu) / 255.0f;
    const float Grey = 0.16f * static_cast<float>((Mixed >> 16) & 0xFFu) / 255.0f;
    const float Mean = (Chosen->Colour.R + Chosen->Colour.G + Chosen->Colour.B) / 3.0f;
    const auto Channel = [Light, Grey, Mean](const uint8 Value)
    {
        return static_cast<uint8>(FMath::Clamp(FMath::RoundToInt32(FMath::Lerp(static_cast<float>(Value), Mean, Grey) * Light), 0, 255));
    };
    return {FColor(Channel(Chosen->Colour.R), Channel(Chosen->Colour.G), Channel(Chosen->Colour.B)), Chosen->Family};
}

TArray<FMeshBlock> BuildMeshBlocks(const PerfectWorld::CityTileLevel& Level, const FMeshOptions& Options)
{
    const int32 PerSide = FMath::Clamp(Options.BlocksPerSide, 1, 8);
    TArray<FCgBlock> Blocks;
    Blocks.SetNum(PerSide * PerSide);
    TOptional<FStreetField> Streets;
    if (Options.Streets != nullptr)
    {
        Streets.Emplace(*Options.Streets);
    }
    const FCgHeights Water = CgHeights(Level.Water, true);
    const FCgHeights Bed = CgHeights(Level.Ground, false);
    FCgLook Look;
    Look.Streets = Streets.IsSet() ? &Streets.GetValue() : nullptr;
    Look.Slots = Options.GroundSlots;
    Look.Other = &Water;
    CgAddMesh(Blocks, PerSide, Level.Ground, Look);
    Look.Other = &Bed;
    CgAddMesh(Blocks, PerSide, Level.Water, Look);
    Look.Other = nullptr;
    CgAddMesh(Blocks, PerSide, Level.Works, Look);
    CgAddMesh(Blocks, PerSide, Level.Rails, Look);
    CgAddMesh(Blocks, PerSide, Level.Roofs, Look);
    FMeshOptions Walls = Options;
    Walls.BlocksPerSide = PerSide;
    CgAddWalls(Blocks, Level, Walls, Look.Streets);

    TArray<FMeshBlock> Out;
    for (FCgBlock& Block : Blocks)
    {
        FMeshBlock Finished = CgFinish(Block);
        Block = FCgBlock(); // give the memory back before the next block's buffers are made
        if (Finished.Data.IsValid())
        {
            Out.Add(MoveTemp(Finished));
        }
    }
    return Out;
}

FMeshBlock BuildHorizon(const TConstArrayView<FTileKey> Tiles)
{
    constexpr int32 Margin = 40; // tiles, 20 km: the haze has long closed there
    constexpr double RiverLevel = -640.0; // RiverZ of the core
    constexpr double LandZ = RiverLevel - 12.0;
    constexpr double DeepZ = RiverLevel - 900.0;
    if (Tiles.IsEmpty())
    {
        return FMeshBlock();
    }
    FIntPoint Low(MAX_int32, MAX_int32);
    FIntPoint High(MIN_int32, MIN_int32);
    TSet<FTileKey> Mapped;
    for (const FTileKey& Key : Tiles)
    {
        Low = Low.ComponentMin(FIntPoint(Key.Column, Key.Row));
        High = High.ComponentMax(FIntPoint(Key.Column, Key.Row));
        Mapped.Add(Key);
    }
    FCgBlock Block;
    FColor Colour = SlotColour(ESlot::Distant);
    Colour.A = static_cast<uint8>(static_cast<int32>(EGround::Soil) * 16 + 8);
    const auto Sheet = [&Block, Colour](const FVector2D& From, const FVector2D& To, const double Z)
    {
        uint32 Out[4];
        for (int32 I = 0; I < 4; ++I)
        {
            const FVector3f At(static_cast<float>(I == 1 || I == 2 ? To.X : From.X), static_cast<float>(I >= 2 ? To.Y : From.Y), static_cast<float>(Z));
            FFacadeUv Uv{FVector2f(At.X / 100.0f, At.Y / 100.0f), FVector2f::ZeroVector, FVector2f::ZeroVector, FVector2f(100.0f, 0.0f)};
            Out[I] = static_cast<uint32>(Block.Vertices.Add(FCgVertex{At, FVector3f::UpVector, FVector3f::ForwardVector, Colour, Uv}));
        }
        Block.Triangle(ESlot::Distant, Out[0], Out[1], Out[2]);
        Block.Triangle(ESlot::Distant, Out[0], Out[2], Out[3]);
    };
    for (int32 Row = Low.Y - 1; Row <= High.Y + 1; ++Row)
    {
        for (int32 Column = Low.X - 1; Column <= High.X + 1; ++Column)
        {
            const FVector Corner = TileOrigin(FTileKey{Column, Row});
            Sheet(FVector2D(Corner), FVector2D(Corner) + FVector2D(TileCm, TileCm), Mapped.Contains(FTileKey{Column, Row}) ? DeepZ : LandZ);
        }
    }
    // Four wide strips round that field.
    const FVector2D Inner0(TileOrigin(FTileKey{Low.X - 1, Low.Y - 1}));
    const FVector2D Inner1 = FVector2D(TileOrigin(FTileKey{High.X + 1, High.Y + 1})) + FVector2D(TileCm, TileCm);
    const FVector2D Outer0 = Inner0 - FVector2D(TileCm, TileCm) * Margin;
    const FVector2D Outer1 = Inner1 + FVector2D(TileCm, TileCm) * Margin;
    Sheet(Outer0, FVector2D(Outer1.X, Inner0.Y), LandZ);
    Sheet(FVector2D(Outer0.X, Inner1.Y), Outer1, LandZ);
    Sheet(FVector2D(Outer0.X, Inner0.Y), FVector2D(Inner0.X, Inner1.Y), LandZ);
    Sheet(FVector2D(Inner1.X, Inner0.Y), FVector2D(Outer1.X, Inner1.Y), LandZ);
    return CgFinish(Block);
}

FCellShapes CookCell(const PerfectWorld::CityTile& Tile, const int32 Cell)
{
    using FReal3 = Chaos::TVec3<Chaos::FRealSingle>;
    constexpr int32 Side = PerfectWorld::CityTileCollision::CellSide;
    constexpr int32 CellSize = static_cast<int32>(CellCm);
    const int32 X0 = (Cell % Side) * CellSize;
    const int32 Y0 = (Cell / Side) * CellSize;
    FCellShapes Out;

    const CityTileMesh& Ground = Tile.Level(PerfectWorld::CityTileDetail::Near).Ground;
    TMap<uint32, int32> Known;
    TArray<FReal3> Points;
    TArray<Chaos::TVec3<int32>> Faces;
    for (uint32 I = Tile.Collision.GroundFirst[Cell]; I < Tile.Collision.GroundFirst[Cell + 1]; ++I)
    {
        int32 Corner[3];
        for (uint32 K = 0; K < 3; ++K)
        {
            const uint32 Index = Ground.Triangles[I * 3 + K];
            const int32* Found = Known.Find(Index);
            if (Found == nullptr)
            {
                const CityTileVertex& V = Ground.Vertices[Index];
                Corner[K] = Points.Add(FReal3(static_cast<float>(V.X - X0), static_cast<float>(V.Y - Y0), static_cast<float>(V.Z)));
                Known.Add(Index, Corner[K]);
                Out.Bounds += FVector(V.X - X0, V.Y - Y0, V.Z);
            }
            else
            {
                Corner[K] = *Found;
            }
        }
        const FVector A(Points[Corner[0]]);
        const FVector B(Points[Corner[1]]);
        const FVector C(Points[Corner[2]]);
        if (FVector::CrossProduct(B - A, C - A).SizeSquared() >= 1.0) // whole centimetres: anything smaller is a line
        {
            Faces.Emplace(Corner[0], Corner[1], Corner[2]);
        }
    }
    Out.Triangles = Faces.Num();
    if (!Faces.IsEmpty())
    {
        Chaos::FTriangleMeshImplicitObject::ParticlesType Particles(MoveTemp(Points));
        TArray<uint16> Materials;
        if (Particles.Size() <= MAX_uint16)
        {
            TArray<Chaos::TVec3<uint16>> Small;
            Small.Reserve(Faces.Num());
            for (const Chaos::TVec3<int32>& Face : Faces)
            {
                Small.Emplace(static_cast<uint16>(Face[0]), static_cast<uint16>(Face[1]), static_cast<uint16>(Face[2]));
            }
            Out.Ground = new Chaos::FTriangleMeshImplicitObject(MoveTemp(Particles), MoveTemp(Small), MoveTemp(Materials));
        }
        else
        {
            Out.Ground = new Chaos::FTriangleMeshImplicitObject(MoveTemp(Particles), MoveTemp(Faces), MoveTemp(Materials));
        }
    }

    const auto& Solids = Tile.Collision.Solids; // sorted by part
    const auto Before = [](const PerfectWorld::CityTileSolid& Solid, const int32 Value) { return Solid.Cell < Value; };
    for (auto It = std::lower_bound(Solids.begin(), Solids.end(), Cell, Before); It != Solids.end() && It->Cell == Cell; ++It)
    {
        TArray<Chaos::FConvex::FVec3Type> Hull;
        FBox Box(ForceInit);
        for (uint32 K = 0; K < It->PointCount; ++K)
        {
            const PerfectWorld::CityTileSolidPoint& P = Tile.Collision.Points[It->FirstPoint + K];
            for (const int32 Z : {P.ZBottom, P.ZTop})
            {
                Hull.Emplace(static_cast<float>(P.X - X0), static_cast<float>(P.Y - Y0), static_cast<float>(Z));
                Box += FVector(P.X - X0, P.Y - Y0, Z);
            }
        }
        const FVector Size = Hull.IsEmpty() ? FVector::ZeroVector : Box.GetSize();
        if (It->PointCount < 3 || Size.GetMin() < 1.0)
        {
            ++Out.Refused;
            continue;
        }
        Chaos::FConvexPtr Convex(new Chaos::FConvex(Hull, 0.0f));
        if (Convex->NumVertices() < 4 || Convex->NumPlanes() < 4)
        {
            ++Out.Refused;
            continue;
        }
        Out.Solids.Add(MoveTemp(Convex));
        Out.Bounds += Box;
    }
    return Out;
}

FSheetHit SheetAt(const PerfectWorld::CityTileMesh& Mesh, const uint32 First, const uint32 Last, const double X, const double Y)
{
    FSheetHit Best;
    const uint32 End = FMath::Min(Last, static_cast<uint32>(Mesh.Surfaces.size()));
    for (uint32 I = First; I < End; ++I)
    {
        const CityTileVertex& A = Mesh.Vertices[Mesh.Triangles[I * 3]];
        const CityTileVertex& B = Mesh.Vertices[Mesh.Triangles[I * 3 + 1]];
        const CityTileVertex& C = Mesh.Vertices[Mesh.Triangles[I * 3 + 2]];
        const double Area = static_cast<double>(B.X - A.X) * (C.Y - A.Y) - static_cast<double>(B.Y - A.Y) * (C.X - A.X);
        if (Area <= 0.0)
        {
            continue; // upright or facing down
        }
        const double Wb = ((X - A.X) * (C.Y - A.Y) - (Y - A.Y) * (C.X - A.X)) / Area;
        const double Wc = ((B.X - A.X) * (Y - A.Y) - (B.Y - A.Y) * (X - A.X)) / Area;
        if (Wb < -1.0e-9 || Wc < -1.0e-9 || Wb + Wc > 1.0 + 1.0e-9)
        {
            continue;
        }
        const double Z = A.Z + Wb * (B.Z - A.Z) + Wc * (C.Z - A.Z);
        if (!Best.bHit || Z > Best.Z)
        {
            Best = {true, Z, Mesh.Surfaces[I]};
        }
    }
    return Best;
}
} // namespace PWCity
