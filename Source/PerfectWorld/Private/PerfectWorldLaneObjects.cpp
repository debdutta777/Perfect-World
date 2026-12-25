#include "PerfectWorldLaneObjects.h"

namespace PWLane
{
TArray<PWArt::FPiece> ObjectPieces(const FLaneObject& Object, const FLaneFrame& Frame, double FloorW)
{
    return PWArt::TilePiece(Object.Piece, Frame.Env(Object.U0, Object.U1, Object.V0, Object.V1, FloorW + Object.H0, FloorW + Object.H1),
                            Frame.U * Object.FrontU + Frame.V * Object.FrontV);
}

TArray<PWArt::FPiece> ObjectPieces(TConstArrayView<FLaneObject> Objects, const TCHAR* Name, const FLaneFrame& Frame, double FloorW)
{
    if (Name != nullptr)
    {
        for (const FLaneObject& Object : Objects)
        {
            if (FCString::Strcmp(Object.Name, Name) == 0)
            {
                return ObjectPieces(Object, Frame, FloorW);
            }
        }
    }
    return TArray<PWArt::FPiece>();
}

PWArt::FPiece CeilingFanPiece(const FLaneFrame& Frame, double U, double V, double CeilingW)
{
    return PWArt::PlacePieceAt(TEXT("kit.home.ceiling_fan"), Frame.Pt(U, V, CeilingW), Frame.Front());
}

PWArt::FPiece CeilingLightPiece(const FLaneFrame& Frame, double U, double V, double CeilingW)
{
    return PWArt::PlacePieceAt(TEXT("kit.home.ceiling_light_round"), Frame.Pt(U, V, CeilingW), Frame.Front());
}
} // namespace PWLane
