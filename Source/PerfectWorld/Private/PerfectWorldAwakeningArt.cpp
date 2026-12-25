#include "PerfectWorldAwakeningBlocks.h"

// Which kit mesh may stand in for which parts of the virtual floor and its terminal. The layout stays as it is; AwCommitParts asks for
// this list and swaps a group only when every mesh in it is installed.
//
// Colour is a signal on this floor, and the kit's own surfaces cannot take a block colour. So the green, violet and dark pads, the
// hazard stripes, the safe floor, the plates and the bay edges keep their blocks, and so do the movers (separate actors).

namespace PWAwakening
{
namespace
{
using PWArt::FPiece;

const FVector AwArtSouth(0.0, -1.0, 0.0); // toward the player: every console, screen and pad is read from -Y

/** The parts whose ids satisfy Match, and the box around them. */
template <typename TMatch>
FBox AwArtFind(const TArray<FAwPart>& Parts, TArray<int32>& Out, const TMatch& Match)
{
    FBox Box(ForceInit);
    for (int32 I = 0; I < Parts.Num(); ++I)
    {
        if (Parts[I].Role != EAwRole::Prop && Match(Parts[I].Id.ToString()))
        {
            Out.Add(I);
            Box += Parts[I].Box;
        }
    }
    return Box;
}

void AwArtAdd(TArray<FAwArtGroup>& Out, TArray<int32> Parts, TArray<FPiece> Pieces)
{
    if (!Parts.IsEmpty() && !Pieces.IsEmpty() && !Pieces.ContainsByPredicate([](const FPiece& Piece) { return !Piece.IsSet(); }))
    {
        FAwArtGroup& Group = Out.AddDefaulted_GetRef();
        Group.Parts = MoveTemp(Parts);
        Group.Pieces = MoveTemp(Pieces);
    }
}

/** One mesh for all the parts whose ids start with one of the prefixes. */
void AwArtSwap(const TArray<FAwPart>& Parts, TArray<FAwArtGroup>& Out, std::initializer_list<FString> Prefixes, const TCHAR* Piece, const FVector& Front)
{
    TArray<int32> Found;
    const FBox Box = AwArtFind(Parts, Found,
                               [&Prefixes](const FString& Id)
                               {
                                   for (const FString& Prefix : Prefixes)
                                   {
                                       if (Id.StartsWith(Prefix, ESearchCase::CaseSensitive))
                                       {
                                           return true;
                                       }
                                   }
                                   return false;
                               });
    if (Box.IsValid)
    {
        AwArtAdd(Out, MoveTemp(Found), PWArt::TilePiece(Piece, Box, Front));
    }
}

/** A floor or ceiling of 200 x 200 panels over Room, at the height Z. */
TArray<FPiece> AwArtPanels(const TCHAR* Piece, const FBox& Room, const double Z)
{
    TArray<FPiece> Out;
    const FVector Size = Room.GetSize();
    const int32 Rows = FMath::Max(1, FMath::RoundToInt32(Size.Y / 200.0));
    for (int32 I = 0; I < Rows; ++I)
    {
        const FBox Row(FVector(Room.Min.X, Room.Min.Y + Size.Y * I / Rows, Z), FVector(Room.Max.X, Room.Min.Y + Size.Y * (I + 1) / Rows, Z));
        TArray<FPiece> Tiles = PWArt::TilePiece(Piece, Row, AwArtSouth);
        if (Tiles.IsEmpty())
        {
            return Tiles;
        }
        Out.Append(MoveTemp(Tiles));
    }
    return Out;
}

/** The room: floor with its grid, four walls with their light strip, ceiling. The solid slabs stay as hidden collision. */
void AwArtRoom(const TArray<FAwPart>& Parts, TArray<FAwArtGroup>& Out)
{
    TArray<int32> Floor;
    const FBox FloorBox = AwArtFind(Parts, Floor, [](const FString& Id) { return Id == TEXT("floor.panel"); });
    TArray<int32> Ceiling;
    const FBox CeilingBox = AwArtFind(Parts, Ceiling, [](const FString& Id) { return Id == TEXT("ceiling.panel"); });
    if (!FloorBox.IsValid || !CeilingBox.IsValid)
    {
        return;
    }
    AwArtFind(Parts, Floor, [](const FString& Id) { return Id.StartsWith(TEXT("grid.")); });
    AwArtAdd(Out, MoveTemp(Floor), AwArtPanels(TEXT("kit.hall.floor_panel_200"), FloorBox, FloorBox.Max.Z));
    AwArtAdd(Out, MoveTemp(Ceiling), AwArtPanels(TEXT("kit.hall.ceiling_panel_200"), FloorBox, CeilingBox.Min.Z));

    const struct
    {
        const TCHAR* Name;
        FVector Front;
    } Walls[] = {{TEXT("west"), FVector(1.0, 0.0, 0.0)},
                 {TEXT("east"), FVector(-1.0, 0.0, 0.0)},
                 {TEXT("south"), FVector(0.0, 1.0, 0.0)},
                 {TEXT("north"), FVector(0.0, -1.0, 0.0)}};
    for (const auto& Wall : Walls)
    {
        TArray<int32> Found;
        const FString Slab = FString(TEXT("wall.")) + Wall.Name;
        const FString Strip = FString(TEXT("accent.")) + Wall.Name;
        AwArtFind(Parts, Found, [&](const FString& Id) { return Id == Slab || Id == Strip; });
        // The inner face of the wall: the edge of the floor on that side, from the floor to the ceiling.
        FBox Face(FVector(FloorBox.Min.X, FloorBox.Min.Y, FloorBox.Max.Z), FVector(FloorBox.Max.X, FloorBox.Max.Y, CeilingBox.Min.Z));
        if (Wall.Front.X != 0.0)
        {
            Face.Min.X = Face.Max.X = Wall.Front.X > 0.0 ? FloorBox.Min.X : FloorBox.Max.X;
        }
        else
        {
            Face.Min.Y = Face.Max.Y = Wall.Front.Y > 0.0 ? FloorBox.Min.Y : FloorBox.Max.Y;
        }
        AwArtAdd(Out, MoveTemp(Found), PWArt::TilePiece(TEXT("kit.hall.wall_panel_200x520"), Face, Wall.Front));
    }
}

/** Every light barrier, by asset id: a post for each upright, padded rails between them. */
void AwArtBarriers(const TArray<FAwPart>& Parts, TArray<FAwArtGroup>& Out)
{
    const FName Barrier(AwAssetIds::LightBarrier);
    for (int32 I = 0; I < Parts.Num(); ++I)
    {
        if (Parts[I].AssetId != Barrier)
        {
            continue;
        }
        FBox Box = Parts[I].Box;
        const FVector Size = Box.GetSize();
        TArray<int32> One;
        One.Add(I);
        if (Size.Z > Size.X && Size.Z > Size.Y)
        {
            AwArtAdd(Out, MoveTemp(One), PWArt::TilePiece(TEXT("kit.hall.barrier_post"), Box, AwArtSouth));
        }
        else
        {
            Box.Min.Z = Box.Max.Z - 90.0; // the rail mesh is measured from the floor it hangs over
            AwArtAdd(Out, MoveTemp(One), PWArt::TilePiece(TEXT("kit.hall.barrier_rail_200"), Box, Size.X > Size.Y ? AwArtSouth : FVector(1.0, 0.0, 0.0)));
        }
    }
}

/** The mesh whose raised mark is the one these boxes draw on the plate, or null. */
const TCHAR* AwArtPadFor(const TArray<FAwPart>& Parts, const TArray<int32>& Marks, const FVector& Foot)
{
    static const TCHAR* const Pads[] = {TEXT("kit.hall.pad_a"), TEXT("kit.hall.pad_b"), TEXT("kit.hall.pad_c"), TEXT("kit.hall.pad_d"),
                                        TEXT("kit.hall.pad_e"), TEXT("kit.hall.pad_f"), TEXT("kit.hall.pad_g"), TEXT("kit.hall.pad_h")};
    static_assert(UE_ARRAY_COUNT(Pads) == static_cast<int32>(EAwShape::Ring) + 1, "one pad mesh for each EAwShape, in order");
    for (int32 S = 0; S < UE_ARRAY_COUNT(Pads); ++S)
    {
        TArray<TPair<FVector, FVector>> Boxes;
        AwShapeBoxes(static_cast<EAwShape>(S), Boxes);
        bool bSame = Boxes.Num() == Marks.Num();
        for (int32 K = 0; K < Boxes.Num() && bSame; ++K)
        {
            const FBox& Mark = Parts[Marks[K]].Box;
            bSame = Mark.GetCenter().Equals(Foot + Boxes[K].Key, 0.1) && Mark.GetSize().Equals(Boxes[K].Value, 0.1);
        }
        if (bSame)
        {
            return Pads[S];
        }
    }
    return nullptr;
}

/** The choice pads. The mesh's plate is teal, so only teal plates are swapped: withdraw, advance and reset must stay green, violet and dark. */
void AwArtPads(const TArray<FAwPart>& Parts, TArray<FAwArtGroup>& Out)
{
    for (int32 I = 0; I < Parts.Num(); ++I)
    {
        FString Pad = Parts[I].Id.ToString();
        if (Parts[I].Colour != EAwColour::PadTeal || !Pad.StartsWith(TEXT("pad.")) || !Pad.RemoveFromEnd(TEXT(".plate")))
        {
            continue;
        }
        const FBox& Plate = Parts[I].Box;
        const FVector Foot(Plate.GetCenter().X, Plate.GetCenter().Y, Plate.Min.Z);
        TArray<int32> Marks;
        const FString Shape = Pad + TEXT(".shape");
        AwArtFind(Parts, Marks, [&Shape](const FString& Id) { return Id.StartsWith(Shape); });
        if (const TCHAR* Piece = AwArtPadFor(Parts, Marks, Foot))
        {
            TArray<FPiece> One;
            One.Add(PWArt::PlacePieceAt(Piece, Foot, AwArtSouth));
            Marks.Add(I);
            AwArtAdd(Out, MoveTemp(Marks), MoveTemp(One));
        }
    }
}
} // namespace

TArray<FAwArtGroup> AwDressParts(const TArray<FAwPart>& Parts)
{
    TArray<FAwArtGroup> Out;
    AwArtRoom(Parts, Out);
    AwArtBarriers(Parts, Out);
    AwArtPads(Parts, Out);
    for (int32 Station = 1; Station <= 3; ++Station)
    {
        AwArtSwap(Parts, Out, {FString::Printf(TEXT("s%d.console."), Station)}, TEXT("kit.hall.console"), AwArtSouth);
    }
    AwArtSwap(Parts, Out, {TEXT("s2.wall.north")}, TEXT("kit.hall.wall_corridor"), AwArtSouth);
    AwArtSwap(Parts, Out, {TEXT("s2.wall.south")}, TEXT("kit.hall.wall_corridor"), AwArtSouth);
    AwArtSwap(Parts, Out, {TEXT("s3.desk.")}, TEXT("kit.hall.desk_delivery"), AwArtSouth);
    AwArtSwap(Parts, Out, {TEXT("terminal.body"), TEXT("terminal.frame."), TEXT("terminal.screen")}, TEXT("kit.hall.kiosk"), AwArtSouth);
    return Out;
}
} // namespace PWAwakening
