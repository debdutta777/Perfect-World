#include "PerfectWorldLaneFurniturePieces.h"

namespace PWLane
{
namespace
{
// File-local names start with Fu (furniture pieces): the module builds in unity blobs.
struct FFuRow
{
    const char* Name;        // after "asset.lane.furniture."
    const TCHAR* Pieces[2];  // the sizes the kit has; the one that needs the least stretch wins
};

// Ids without a row (goods_heap, awning_cloth) have no mesh yet and stay as boxes.
constexpr FFuRow FuRows[] = {
    {"bench_hall", {TEXT("kit.shop.bench_hall"), nullptr}},
    {"stool_wood", {TEXT("kit.shop.stool_wood"), nullptr}},
    {"table_wood", {TEXT("kit.shop.table_wood"), nullptr}},
    {"chair_wood", {TEXT("kit.shop.chair_wood"), nullptr}},
    {"papers", {TEXT("kit.shop.papers"), nullptr}},
    {"carrom_board", {TEXT("kit.shop.carrom_board_top"), nullptr}}, // the board alone: the layout has a table under it
    {"cupboard_steel", {TEXT("kit.shop.cupboard_steel"), nullptr}},
    {"water_pot", {TEXT("kit.shop.water_pot"), nullptr}},
    {"stage_dais", {TEXT("kit.shop.stage_dais"), nullptr}},
    {"curtain_stage", {TEXT("kit.shop.curtain_stage"), nullptr}},
    {"lectern", {TEXT("kit.shop.lectern"), nullptr}},
    {"notice_board", {TEXT("kit.shop.notice_board"), nullptr}},
    {"display_table", {TEXT("kit.shop.display_table"), TEXT("kit.shop.display_table_small")}},
    {"counter_shop", {TEXT("kit.shop.counter_shop"), TEXT("kit.shop.counter_shop_market")}},
    {"bed_frame", {TEXT("kit.shop.bed_frame"), nullptr}},
    {"shelf_wall", {TEXT("kit.shop.shelf_wall"), nullptr}},
    {"rack_steel", {TEXT("kit.shop.rack_steel"), nullptr}},
    {"rack_tools", {TEXT("kit.shop.rack_tools"), nullptr}},
    {"table_weigh", {TEXT("kit.shop.table_weigh"), nullptr}},
    {"bin_grain", {TEXT("kit.shop.bin_grain"), nullptr}},
    {"sack_stack", {TEXT("kit.shop.sack_stack"), nullptr}},
    {"carton_stack", {TEXT("kit.shop.carton_stack"), nullptr}},
    {"bench_work", {TEXT("kit.shop.bench_work"), nullptr}},
    {"table_finishing", {TEXT("kit.shop.table_finishing"), nullptr}},
    {"bolts_cloth", {TEXT("kit.shop.bolts_cloth"), nullptr}},
    {"bin_offcut", {TEXT("kit.shop.bin_offcut"), nullptr}},
    {"desk_packing", {TEXT("kit.shop.desk_packing"), nullptr}},
    {"trunk_wood", {TEXT("kit.shop.trunk_wood"), nullptr}},
};

const FFuRow* FuFind(const std::string& AssetId)
{
    static const std::string Prefix = "asset.lane.furniture.";
    if (AssetId.compare(0, Prefix.size(), Prefix) != 0)
    {
        return nullptr;
    }
    const std::string Name = AssetId.substr(Prefix.size());
    for (const FFuRow& Row : FuRows)
    {
        if (Name == Row.Name)
        {
            return &Row;
        }
    }
    return nullptr;
}

/** From the piece toward the zone somebody uses it from, as (1, 0), (-1, 0), (0, 1) or (0, -1); (0, 0) when it has none. */
FIntPoint FuUseSide(const LI::InteriorLayout& L, const LI::Furniture& P)
{
    for (const LI::Zone& Z : L.Zones)
    {
        if (Z.OwnerId != P.Id || (Z.Kind != LI::ZoneKind::Standing && Z.Kind != LI::ZoneKind::SeatApproach))
        {
            continue;
        }
        const int32 Du = (Z.Area.U0 + Z.Area.U1) - (P.Footprint.U0 + P.Footprint.U1);
        const int32 Dv = (Z.Area.V0 + Z.Area.V1) - (P.Footprint.V0 + P.Footprint.V1);
        return FMath::Abs(Dv) >= FMath::Abs(Du) ? FIntPoint(0, Dv >= 0 ? 1 : -1) : FIntPoint(Du >= 0 ? 1 : -1, 0);
    }
    return FIntPoint(0, 0);
}

/** How far the piece's back is from the room's wall when it looks toward Side. */
int32 FuBackGap(const LI::InteriorLayout& L, const LI::Furniture& P, const FIntPoint& Side)
{
    const LI::Room* Room = LI::FindRoom(L, P.RoomId);
    const LI::Rect Area = Room != nullptr ? Room->Area : L.Interior;
    if (Side.X != 0)
    {
        return Side.X > 0 ? P.Footprint.U0 - Area.U0 : Area.U1 - P.Footprint.U1;
    }
    return Side.Y > 0 ? P.Footprint.V0 - Area.V0 : Area.V1 - P.Footprint.V1;
}
} // namespace

TArray<PWArt::FPiece> FurniturePieces(const FLaneBuilding& B, const LI::InteriorLayout& L, const LI::Furniture& P)
{
    TArray<PWArt::FPiece> Best;
    const FFuRow* Row = FuFind(P.AssetId);
    if (Row == nullptr)
    {
        return Best;
    }
    const TConstArrayView<const TCHAR*> Ids(Row->Pieces, Row->Pieces[1] != nullptr ? 2 : 1);
    FIntPoint Wanted = FuUseSide(L, P);
    if (P.Kind == LI::FurnitureKind::Counter)
    {
        Wanted = FIntPoint(0, -1); // its use zone is the keeper's; the front is the customers'
    }
    else if (P.Kind == LI::FurnitureKind::Chair)
    {
        Wanted = FIntPoint(-Wanted.X, -Wanted.Y); // one sits down from the approach side and looks the other way
    }
    const double W0 = static_cast<double>(L.FinishedFloorCm + P.H0);
    const double W1 = static_cast<double>(L.FinishedFloorCm + P.H1);
    const FBox Envelope = B.Frame.Env(P.Footprint.U0, P.Footprint.U1, P.Footprint.V0, P.Footprint.V1, W0, W1);

    // Only the directions in which the piece fits its footprint are candidates, so a long piece always lies along its long side.
    int32 BestScore = MAX_int32;
    for (const FIntPoint& Side : {FIntPoint(0, -1), FIntPoint(0, 1), FIntPoint(1, 0), FIntPoint(-1, 0)})
    {
        const int32 Score = Side == Wanted ? -1 : FMath::Max(0, FuBackGap(L, P, Side));
        if (Score >= BestScore)
        {
            continue;
        }
        const FVector Front = B.Frame.U * static_cast<double>(Side.X) + B.Frame.V * static_cast<double>(Side.Y);
        TArray<PWArt::FPiece> Run = PWArt::TileBest(Ids, Envelope, Front);
        if (!Run.IsEmpty())
        {
            BestScore = Score;
            Best = MoveTemp(Run);
        }
    }
    return Best;
}
} // namespace PWLane
