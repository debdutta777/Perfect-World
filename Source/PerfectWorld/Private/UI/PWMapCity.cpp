#include "UI/PWMapCity.h"

#include "Framework/Application/SlateApplication.h"
#include "Layout/Geometry.h"
#include "PerfectWorldCitySubsystem.h"
#include "Rendering/DrawElements.h"
#include "Rendering/RenderingCommon.h"
#include "Rendering/SlateRenderer.h"
#include "Styling/CoreStyle.h"
#include "UI/PWMapPainter.h"
#include "UI/PWStyle.h"

namespace
{
constexpr double McCityRadiusCm = 9000.0;
constexpr double McBlendCm = 3000.0; // the view opens over this way out of the parcel

FLinearColor McColour(const PWCity::EMapRole Role)
{
    const PWUI::FStyle& Style = PWUI::FStyle::Get();
    const PWMap::FMapPalette& Map = PWMap::GetPalette();
    const auto Mix = [](const FLinearColor& From, const FLinearColor& To, const float Amount) { return From + (To - From) * Amount; };
    switch (Role)
    {
    case PWCity::EMapRole::Green: return Mix(Style.Background, Style.Success, 0.22f);
    case PWCity::EMapRole::Water: return Mix(Style.Background, Style.Focus, 0.38f);
    case PWCity::EMapRole::Road: return Map.Road;
    case PWCity::EMapRole::Footpath: return Mix(Map.Road, Map.Footpath, 0.5f);
    case PWCity::EMapRole::Rail: return Mix(Style.Background, Style.Divider, 0.35f);
    case PWCity::EMapRole::House: return Mix(Style.Panel, Style.Divider, 0.80f);
    case PWCity::EMapRole::Bridge: return Mix(Map.Road, Style.TextSecondary, 0.25f);
    default: return Mix(Style.Background, Style.Panel, 0.60f);
    }
}
} // namespace

namespace PWMap
{
double CityViewRadiusCm(const PerfectWorld::LaneMap::Point PlayerCm)
{
    const FBox2D Parcel = PWCity::ParcelBounds();
    const double Out = FMath::Sqrt(Parcel.ComputeSquaredDistanceToPoint(FVector2D(PlayerCm.X, PlayerCm.Y)));
    return FMath::Lerp(PerfectWorld::LaneMap::MinimapRadiusCm, McCityRadiusCm, FMath::SmoothStep(0.0, 1.0, Out / McBlendCm));
}

int32 PaintCity(const UWorld* World, const PerfectWorld::LaneMap::View& View, const FVector2f& WidgetSize, const FGeometry& Geometry, FSlateWindowElementList& Elements,
                const int32 Layer, const FLinearColor& Tint)
{
    const UPWCitySubsystem* const City = UPWCitySubsystem::Get(World);
    const PWCity::FCityStreamer* const Streamer = City != nullptr ? City->GetStreamer() : nullptr;
    if (Streamer == nullptr || View.PixelsPerCm <= 0.0 || !FSlateApplication::IsInitialized() || FSlateApplication::Get().GetRenderer() == nullptr)
    {
        return 0;
    }
    FColor Colours[static_cast<int32>(PWCity::EMapRole::Count)];
    for (int32 I = 0; I < UE_ARRAY_COUNT(Colours); ++I)
    {
        Colours[I] = (McColour(static_cast<PWCity::EMapRole>(I)) * Tint).ToFColor(true);
    }
    // One affine map from the world to the widget, taken from the shared rule at three points: near the centre no digits are lost.
    const PerfectWorld::LaneMap::Size Widget{WidgetSize.X, WidgetSize.Y};
    const auto Project = [&](const double X, const double Y)
    {
        const PerfectWorld::LaneMap::Point P = PerfectWorld::LaneMap::WorldToWidget(View, Widget, {View.CentreCm.X + X, View.CentreCm.Y + Y});
        return FVector2D(P.X, P.Y);
    };
    const FVector2D Zero = Project(0.0, 0.0);
    const FVector2D East = (Project(10000.0, 0.0) - Zero) / 10000.0;
    const FVector2D South = (Project(0.0, 10000.0) - Zero) / 10000.0;
    const double Reach = FMath::Sqrt(static_cast<double>(WidgetSize.X) * WidgetSize.X + static_cast<double>(WidgetSize.Y) * WidgetSize.Y) * 0.5 / View.PixelsPerCm;

    TArray<FSlateVertex> Vertices;
    TArray<SlateIndex> Ground;
    TArray<SlateIndex> Above;
    const FSlateRenderTransform Transform = Geometry.ToPaintGeometry().GetAccumulatedRenderTransform();
    Streamer->ForEachMapSheet([&](const PWCity::FTileKey& Key, const PWCity::FMapSheet& Sheet)
    {
        const FVector Corner = PWCity::TileOrigin(Key);
        const FVector2D Offset(Corner.X - View.CentreCm.X, Corner.Y - View.CentreCm.Y);
        for (const PWCity::FMapPart& Part : Sheet.Parts)
        {
            if (Part.Points.IsEmpty() || FBox2D(FVector2D(Part.Bounds.Min) + Offset, FVector2D(Part.Bounds.Max) + Offset).ComputeSquaredDistanceToPoint(FVector2D::ZeroVector) > Reach * Reach)
            {
                continue;
            }
            const SlateIndex First = static_cast<SlateIndex>(Vertices.Num());
            for (int32 I = 0; I < Part.Points.Num(); ++I)
            {
                const FVector2D At = FVector2D(Part.Points[I]) + Offset;
                Vertices.Add(FSlateVertex::Make<ESlateVertexRounding::Disabled>(Transform, FVector2f(Zero + East * At.X + South * At.Y), FVector2f(0.5f, 0.5f),
                                                                                Colours[static_cast<int32>(Part.Roles[I])]));
            }
            for (const uint32 Index : Part.Ground)
            {
                Ground.Add(static_cast<SlateIndex>(First + Index));
            }
            for (const uint32 Index : Part.Above)
            {
                Above.Add(static_cast<SlateIndex>(First + Index));
            }
        }
    });
    // Houses of one part may lie over the ground of the next one: all ground first.
    Ground.Append(Above);
    if (Ground.IsEmpty())
    {
        return 0;
    }
    const FSlateResourceHandle White = FSlateApplication::Get().GetRenderer()->GetResourceHandle(*FCoreStyle::Get().GetBrush("WhiteBrush"));
    FSlateDrawElement::MakeCustomVerts(Elements, static_cast<uint32>(Layer), White, Vertices, Ground, nullptr, 0, 0);
    return Ground.Num() / 3;
}
} // namespace PWMap
