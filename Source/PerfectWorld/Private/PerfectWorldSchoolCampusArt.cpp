#include "PerfectWorldSchoolCampusParts.h"

// Which kit mesh may stand in for which built parts of the campus, by part id. The builders stay as they are: this runs once, after
// them, and only tags boxes (see FLaneBlocks::ReplaceBoxes). The signboard over the gate, the timetable board, the flag and the lined
// room walls keep their blocks, because the text or the colour they carry is drawn on those.

namespace PWSchool
{
namespace
{
using PWArt::FPiece;

const FVector ScSouth(0.0, -1.0, 0.0); // toward the para road: the way most things on the campus face
const FVector ScNorth(0.0, 1.0, 0.0);
const FVector ScEast(1.0, 0.0, 0.0);
const FVector ScWest(-1.0, 0.0, 0.0);

/** Looks parts up by id and hands their boxes to a group of pieces. */
class FScDresser
{
public:
    explicit FScDresser(FScBuilt& InBuilt) : Built(InBuilt)
    {
        Names.Reserve(Built.Parts.Num());
        for (const FScPart& Part : Built.Parts)
        {
            Names.Add(Part.Id.ToString());
        }
    }

    /** The box around every visible part whose id starts with one of these; invalid when there is none. */
    FBox Around(std::initializer_list<FString> Prefixes) const
    {
        FBox Box(ForceInit);
        for (const int32 I : Find(Prefixes))
        {
            Box += Built.Parts[I].Box;
        }
        return Box;
    }

    /** The box of one part, by its whole id (collision parts included); invalid when it does not exist. */
    FBox Of(const FString& Id) const
    {
        const FScPart* Part = Built.FindPart(*Id);
        return Part != nullptr ? Part->Box : FBox(ForceInit);
    }

    /** Group stands in for every visible part whose id starts with one of the prefixes. */
    void Swap(std::initializer_list<FString> Prefixes, TArray<FPiece> Group)
    {
        TArray<TPair<ELaneColour, int32>> Boxes;
        for (const int32 I : Find(Prefixes))
        {
            Boxes.Emplace(Built.Parts[I].Colour, Built.Parts[I].Index);
        }
        Built.Blocks.ReplaceBoxes(Boxes, MoveTemp(Group));
    }

    /** One mesh, or a row of them, that fills Envelope. */
    void Swap(std::initializer_list<FString> Prefixes, const TCHAR* Piece, const FBox& Envelope, const FVector& Front,
              const FLinearColor& Tint = FLinearColor(0.0f, 0.0f, 0.0f, 0.0f))
    {
        if (Envelope.IsValid)
        {
            Swap(Prefixes, PWArt::TilePiece(Piece, Envelope, Front, Tint));
        }
    }

    /** One mesh that fills the box around the parts it replaces. */
    void Swap(std::initializer_list<FString> Prefixes, const TCHAR* Piece, const FVector& Front)
    {
        Swap(Prefixes, Piece, Around(Prefixes), Front);
    }

private:
    TArray<int32> Find(std::initializer_list<FString> Prefixes) const
    {
        TArray<int32> Found;
        for (int32 I = 0; I < Names.Num(); ++I)
        {
            const ELaneColour Colour = Built.Parts[I].Colour;
            if (Colour == ELaneColour::PropBlock || Colour == ELaneColour::Barrier)
            {
                continue;
            }
            for (const FString& Prefix : Prefixes)
            {
                if (Names[I].StartsWith(Prefix, ESearchCase::CaseSensitive))
                {
                    Found.Add(I);
                    break;
                }
            }
        }
        return Found;
    }

    FScBuilt& Built;
    TArray<FString> Names;
};

/** The back of Box as a flat rectangle: where a wall piece that looks along Front is fixed. Its depth is then as modelled. */
FBox ScBackOf(FBox Box, const FVector& Front)
{
    if (Box.IsValid && FMath::Abs(Front.X) > 0.5)
    {
        const double Plane = Front.X > 0.0 ? Box.Min.X : Box.Max.X;
        Box.Min.X = Plane;
        Box.Max.X = Plane;
    }
    else if (Box.IsValid)
    {
        const double Plane = Front.Y > 0.0 ? Box.Min.Y : Box.Max.Y;
        Box.Min.Y = Plane;
        Box.Max.Y = Plane;
    }
    return Box;
}

/** Box without its height, standing at its foot: the piece keeps its modelled height. */
FBox ScFootOf(FBox Box)
{
    Box.Max.Z = Box.Min.Z;
    return Box;
}

void ScDressClassroom(FScDresser& D)
{
    for (int32 Row = 0; Row < 5; ++Row)
    {
        for (int32 Column = 0; Column < 4; ++Column)
        {
            D.Swap({FString::Printf(TEXT("class.desk.r%d_c%d."), Row, Column)}, TEXT("kit.school.desk_double"), ScNorth); // toward the blackboard
        }
    }
    D.Swap({TEXT("class.table.top"), TEXT("class.table.front"), TEXT("class.table.leg_")}, TEXT("kit.school.teacher_table"), ScSouth);
    D.Swap({TEXT("class.table.books")}, TEXT("kit.school.book_pile"), ScSouth);
    D.Swap({TEXT("class.table.bell")}, TEXT("kit.school.bell_school"), ScFootOf(D.Of(TEXT("class.table.bell"))), ScSouth);
    D.Swap({TEXT("class.table.chalk")}, TEXT("kit.school.chalk_box"), ScSouth);
    D.Swap({TEXT("class.chair.")}, TEXT("kit.school.teacher_chair"), ScSouth);
    D.Swap({TEXT("class.blackboard"), TEXT("class.chalk_tray")}, TEXT("kit.school.blackboard"),
           ScBackOf(D.Around({TEXT("class.blackboard"), TEXT("class.chalk_tray")}), ScSouth), ScSouth);
    D.Swap({TEXT("class.cupboard")}, TEXT("kit.school.cupboard"), ScNorth); // modelled turned: its doors look west without a rotation
}

void ScDressOffice(FScDresser& D)
{
    D.Swap({TEXT("office.counter_high")}, TEXT("kit.school.counter_high"), ScSouth);
    D.Swap({TEXT("office.counter_low"), TEXT("office.counter_plate")}, TEXT("kit.school.counter_low"), D.Around({TEXT("office.counter_low")}), ScSouth);
    for (const TCHAR* Desk : {TEXT("office.desk_a"), TEXT("office.desk_b")})
    {
        const FString Id(Desk);
        D.Swap({Id + TEXT(".top"), Id + TEXT(".drawers"), Id + TEXT(".leg")}, TEXT("kit.school.staff_desk"), ScSouth);
        // The block chair has no legs, so its collision box gives the size.
        D.Swap({Id + TEXT(".chair_")}, TEXT("kit.home.dining_chair"), D.Of(Id + TEXT(".chair_collision")), ScSouth);
    }
    for (int32 I = 0; I < 2; ++I)
    {
        D.Swap({FString::Printf(TEXT("office.almirah%d"), I)}, TEXT("kit.shop.cupboard_steel"), ScSouth);
    }
    D.Swap({TEXT("office.bench_")}, TEXT("kit.school.waiting_bench"), ScEast);
    D.Swap({TEXT("office.notice_")}, TEXT("kit.school.notice_board_230"), ScBackOf(D.Around({TEXT("office.notice_")}), ScEast), ScEast);
}

void ScDressBlock(FScDresser& D)
{
    TArray<FString> Windows;
    TArray<FString> Doors;
    for (int32 I = 0; I < 4; ++I)
    {
        Windows.Add(FString::Printf(TEXT("facade.ground_window%d."), I));
        Windows.Add(FString::Printf(TEXT("facade.floor2_window%d."), I));
        Windows.Add(FString::Printf(TEXT("facade.floor3_window%d."), I));
    }
    for (const FString& Id : Windows)
    {
        // The piece is sized by its 200 x 130 opening (the glass) and fixed to the wall behind the frame.
        const FBox Glass = D.Of(Id + TEXT("glass"));
        FBox Wall = ScBackOf(D.Around({Id + TEXT("frame")}), ScSouth);
        if (Glass.IsValid && Wall.IsValid)
        {
            Wall.Min.X = Glass.Min.X;
            Wall.Max.X = Glass.Max.X;
            Wall.Min.Z = Glass.Min.Z;
            Wall.Max.Z = Glass.Max.Z;
            D.Swap({Id}, TEXT("kit.school.window_school"), Wall, ScSouth);
        }
    }
    for (const TCHAR* Side : {TEXT("office_side"), TEXT("class_side")})
    {
        for (int32 Floor = 2; Floor <= 3; ++Floor)
        {
            Doors.Add(FString::Printf(TEXT("facade.floor%d_door_%s.leaf"), Floor, Side));
        }
    }
    for (const FString& Id : Doors)
    {
        D.Swap({Id}, TEXT("kit.school.door_school"), ScBackOf(D.Of(Id), ScSouth), ScSouth);
    }
    for (const TCHAR* Room : {TEXT("office"), TEXT("class")})
    {
        // Folded back into the room; hinged at its west end, which is mesh -X when the piece looks north.
        const FString Id = FString(Room) + TEXT(".lining.door_");
        D.Swap({Id + TEXT("leaf"), Id + TEXT("hinge")}, TEXT("kit.school.door_school"), D.Of(Id + TEXT("leaf")), ScNorth);
    }
    for (const TCHAR* Room : {TEXT("office"), TEXT("classroom")})
    {
        const FString Id = FString::Printf(TEXT("facade.%s_door_"), Room);
        D.Swap({Id}, TEXT("kit.school.door_frame_school"), ScBackOf(D.Around({Id}), ScSouth), ScSouth);
    }

    // Verandah pillars: one block runs through all three storeys, one mesh stands between each floor and the deck above it.
    TArray<FString> Pillars = {TEXT("verandah.pillar_end")};
    for (int32 I = 0; I < 5; ++I)
    {
        Pillars.Add(FString::Printf(TEXT("verandah.pillar%d"), I));
    }
    for (int32 I = 0; I < Pillars.Num(); ++I)
    {
        const FBox Shaft = D.Of(Pillars[I]);
        TArray<FPiece> Stack;
        for (int32 Storey = 0; Storey < 3 && Shaft.IsValid; ++Storey)
        {
            FBox Cell = Shaft;
            Cell.Min.Z = ScFloorZ(Storey);
            Cell.Max.Z = ScFloorZ(Storey + 1) - ScSlab;
            Stack.Add(PWArt::PlacePiece(TEXT("kit.school.pillar_verandah"), Cell, ScSouth));
        }
        const FString Base = I == 0 ? Pillars[I] : FString::Printf(TEXT("verandah.pillar_base%d"), I - 1);
        D.Swap({Pillars[I], Base}, MoveTemp(Stack));
    }
    for (int32 Deck = 1; Deck <= 2; ++Deck)
    {
        const FString Wall = FString::Printf(TEXT("verandah.parapet%d"), Deck);
        D.Swap({Wall, FString::Printf(TEXT("verandah.parapet_cap%d"), Deck)}, TEXT("kit.school.parapet_200"), D.Of(Wall), ScSouth);
    }
}

void ScDressGate(FScDresser& D)
{
    for (const TCHAR* Side : {TEXT("west"), TEXT("east")})
    {
        const FString Pillar = FString(TEXT("gate.pillar_")) + Side;
        D.Swap({Pillar, FString(TEXT("gate.lamp_")) + Side, FString(TEXT("gate.base_")) + Side}, TEXT("kit.school.gate_pillar"), D.Of(Pillar), ScSouth);
        // A leaf folded back against the wall, hinged at the end next to its pillar (mesh -X).
        const FString Leaf = FString(TEXT("gate.leaf_")) + Side;
        FBox Folded = D.Around({Leaf});
        Folded.Min.Z = ScGroundZ;
        D.Swap({Leaf}, TEXT("kit.school.gate_leaf"), Folded, FCString::Strcmp(Side, TEXT("west")) == 0 ? ScSouth : ScNorth);
    }
    D.Swap({TEXT("register.")}, TEXT("kit.school.register_stand"), ScFootOf(D.Around({TEXT("register.")})), ScSouth);

    // The boundary wall, fitted by length and height along its centre line. Its cap and the plinth band belong to the mesh.
    const struct
    {
        const TCHAR* Wall;
        FVector Front;
    } Runs[] = {{TEXT("south_west"), ScSouth}, {TEXT("south_east"), ScSouth}, {TEXT("west"), ScWest}, {TEXT("east"), ScEast}, {TEXT("north"), ScNorth}};
    for (const auto& Run : Runs)
    {
        const FString Id = FString(TEXT("wall.")) + Run.Wall;
        FBox Line = D.Of(Id);
        const FVector Middle = Line.GetCenter();
        if (FMath::Abs(Run.Front.X) > 0.5)
        {
            Line.Min.X = Middle.X;
            Line.Max.X = Middle.X;
        }
        else
        {
            Line.Min.Y = Middle.Y;
            Line.Max.Y = Middle.Y;
        }
        D.Swap({Id, FString(TEXT("wall.cap_")) + Run.Wall, FString(TEXT("wall.plinth_")) + Run.Wall}, TEXT("kit.street.compound_wall_200"), Line, Run.Front,
               PWLane::LaneTint(ELaneColour::WallCream));
    }
}

void ScDressGrounds(FScDresser& D)
{
    D.Swap({TEXT("assembly.dais")}, TEXT("kit.school.dais"), D.Of(TEXT("assembly.dais")), ScSouth);
    D.Swap({TEXT("assembly.lectern")}, TEXT("kit.school.lectern"), ScSouth);
    D.Swap({TEXT("flag.plinth"), TEXT("flag.pole")}, TEXT("kit.school.flag_post"), ScSouth);
    D.Swap({TEXT("tap.trough"), TEXT("tap.basin"), TEXT("tap.post_"), TEXT("tap.pipe"), TEXT("tap.spout"), TEXT("tap.handle")}, TEXT("kit.school.tap_trough"),
           D.Of(TEXT("tap.trough")), ScSouth);
    for (const TCHAR* Tree : {TEXT("neem_gate"), TEXT("neem_forecourt_east"), TEXT("west_a"), TEXT("west_b"), TEXT("field_east_a"), TEXT("field_east_b")})
    {
        const FString Id = FString::Printf(TEXT("tree.%s."), Tree);
        const FBox Trunk = D.Of(Id + TEXT("trunk"));
        if (Trunk.IsValid)
        {
            const FVector Foot(Trunk.GetCenter().X, Trunk.GetCenter().Y, Trunk.Min.Z);
            TArray<FPiece> Group;
            Group.Add(PWArt::PlaceTree(Foot, PWLane::LaneHash(FMath::RoundToInt32(Foot.X), FMath::RoundToInt32(Foot.Y), 71)));
            D.Swap({Id}, MoveTemp(Group));
        }
    }
}
} // namespace

void ScDressCampus(FScBuilt& Built)
{
    FScDresser Dresser(Built);
    ScDressClassroom(Dresser);
    ScDressOffice(Dresser);
    ScDressBlock(Dresser);
    ScDressGate(Dresser);
    ScDressGrounds(Dresser);
}
} // namespace PWSchool
