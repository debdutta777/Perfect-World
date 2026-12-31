#include "UI/SPWBackdrop.h"

#include "Rendering/DrawElements.h"
#include "UI/PWStyle.h"
#include "UI/PWWidgets.h"

namespace
{
constexpr float BdAspect = 1920.0f / 1080.0f;
constexpr float BdOverscan = 1.02f;        // the spare edge that the drift moves within
constexpr float BdDriftPeriod = 96.0f;     // seconds for one slow sway
constexpr float BdShore = 0.7235f;         // the waterline, as a fraction of the picture's height
constexpr int32 BdWaterRows = 72;
constexpr int32 BdWaterColumns = 20;

void BdAddGrid(TArray<SlateIndex>& Indices, const int32 First, const int32 Rows, const int32 Columns)
{
    for (int32 Row = 0; Row < Rows; ++Row)
        for (int32 Column = 0; Column < Columns; ++Column)
        {
            const int32 A = First + Row * (Columns + 1) + Column, B = A + Columns + 1;
            for (const int32 Index : {A, A + 1, B, B, A + 1, B + 1}) Indices.Add(static_cast<SlateIndex>(Index));
        }
}

/** How far the reflection at (U, V) is moved at a moment. Nothing at the shore, more towards the viewer. */
FVector2f BdRipple(const float U, const float V, const float Seconds)
{
    const float Near = FMath::Clamp((V - BdShore) / (1.0f - BdShore), 0.0f, 1.0f);
    const float Strength = FMath::SmoothStep(0.0f, 0.10f, Near) * (0.0005f + 0.0017f * Near);
    // Waves are long close by and short near the far shore, so the phase follows the square root of the distance down.
    const float Phase = FMath::Sqrt(Near) * 95.0f;
    const float Across = FMath::Sin(Phase - Seconds * 1.1f + U * 9.0f) + 0.6f * FMath::Sin(Phase * 0.61f + Seconds * 0.7f - U * 17.0f);
    return FVector2f(Across * Strength, FMath::Sin(Phase * 0.8f - Seconds * 0.9f + U * 23.0f) * Strength * 0.45f);
}

void BdVeil(FSlateWindowElementList& Elements, const int32 Layer, const FGeometry& Geometry, const FLinearColor& Tint)
{
    const float H = static_cast<float>(Geometry.GetLocalSize().Y);
    TArray<FSlateGradientStop> Stops;
    Stops.Emplace(FVector2D(0.0, 0.0), PWUI::Srgb(4, 32, 42, 235) * Tint);
    Stops.Emplace(FVector2D(0.0, H * 0.40), PWUI::Srgb(4, 32, 42, 40) * Tint);
    Stops.Emplace(FVector2D(0.0, H * 0.62), PWUI::Srgb(3, 26, 32, 20) * Tint);
    Stops.Emplace(FVector2D(0.0, H), PWUI::Srgb(2, 18, 22, 240) * Tint);
    // Slate names the colour bands, not the fade: stops along Y are Orient_Horizontal.
    FSlateDrawElement::MakeGradient(Elements, Layer, Geometry.ToPaintGeometry(), Stops, Orient_Horizontal);
}
} // namespace

SPWBackdrop::FView SPWBackdrop::ComputeView(const FVector2f Window, const float Seconds)
{
    FView View;
    if (Window.X < 1.0f || Window.Y < 1.0f) return View;
    const float Aspect = Window.X / Window.Y;
    View.Size = (Aspect >= BdAspect ? FVector2f(1.0f, BdAspect / Aspect) : FVector2f(Aspect / BdAspect, 1.0f)) / BdOverscan;
    const float Spare = (1.0f - 1.0f / BdOverscan) * 0.5f;
    const float Turn = Seconds * 2.0f * PI / BdDriftPeriod;
    // A very wide window loses picture at top and bottom alike.
    View.From = (FVector2f(1.0f, 1.0f) - View.Size) * 0.5f + FVector2f(FMath::Sin(Turn) * Spare * 0.9f, FMath::Sin(Turn * 2.0f) * Spare * 0.25f);
    return View;
}

void SPWBackdrop::Construct(const FArguments& InArgs)
{
    Soft = InArgs._Soft;
    LiveScene = InArgs._LiveScene;
    Place = InArgs._Place;
    ForceVolatile(true);
#if WITH_ACCESSIBILITY
    SetAccessibleBehavior(EAccessibleBehavior::NotAccessible);
#endif
}

int32 SPWBackdrop::OnPaint(const FPaintArgs& Args, const FGeometry& Geometry, const FSlateRect&, FSlateWindowElementList& Elements,
                           const int32 Layer, const FWidgetStyle& WidgetStyle, bool) const
{
    const FVector2f Size(Geometry.GetLocalSize());
    if (Size.X < 1.0f || Size.Y < 1.0f) return Layer;
    const FLinearColor Tint = WidgetStyle.GetColorAndOpacityTint();
    const bool bSoft = Soft.Get(false);
    if (!bSoft && LiveScene.Get(false))
    {
        BdVeil(Elements, Layer, Geometry, Tint);
        return Layer;
    }
    const FSlateBrush* Brush = PWUI::Picture(bSoft ? FName(*(TEXT("Brand/backdrop_") + Place.Get().ToString())) : FName(TEXT("Brand/backdrop_title"))).ForHeight(1.0f);
    const FSlateResourceHandle Handle = Brush != nullptr ? Brush->GetRenderingResource() : FSlateResourceHandle();
    if (!Handle.IsValid())
    {
        BdVeil(Elements, Layer, Geometry, Tint);
        return Layer;
    }
    if (PWUI::IsReducedMotion()) StartTime = -1.0;
    else if (StartTime < 0.0) StartTime = Args.GetCurrentTime();
    const float Seconds = StartTime < 0.0 ? 0.0f : static_cast<float>(Args.GetCurrentTime() - StartTime);
    const FView View = ComputeView(Size, bSoft ? 0.0f : Seconds);

    // The picture as a mesh, so the drift can move by parts of a pixel and the water can bend.
    const FSlateRenderTransform& Transform = Geometry.GetAccumulatedRenderTransform();
    const FColor Colour = Tint.ToFColor(true);
    TArray<FSlateVertex> Vertices;
    TArray<SlateIndex> Indices;
    const auto Add = [&](const float X, const float Y, const FVector2f Shift)
    {
        const FVector2f Uv = View.From + FVector2f(X, Y) * View.Size + Shift;
        Vertices.Add(FSlateVertex::Make<ESlateVertexRounding::Disabled>(Transform, FVector2f(X, Y) * Size, FVector2f(FMath::Clamp(Uv.X, 0.001f, 0.999f), FMath::Clamp(Uv.Y, 0.001f, 0.999f)), Colour));
    };
    const float Shore = bSoft ? 1.0f : FMath::Clamp((BdShore - View.From.Y) / View.Size.Y, 0.0f, 1.0f);
    for (const float Y : {0.0f, Shore}) for (const float X : {0.0f, 1.0f}) Add(X, Y, FVector2f::ZeroVector);
    BdAddGrid(Indices, 0, 1, 1);
    if (Shore < 1.0f)
    {
        Vertices.Reserve(4 + (BdWaterRows + 1) * (BdWaterColumns + 1));
        for (int32 Row = 0; Row <= BdWaterRows; ++Row)
            for (int32 Column = 0; Column <= BdWaterColumns; ++Column)
            {
                const float X = static_cast<float>(Column) / BdWaterColumns, Y = FMath::Lerp(Shore, 1.0f, static_cast<float>(Row) / BdWaterRows);
                Add(X, Y, StartTime < 0.0 ? FVector2f::ZeroVector : BdRipple(View.From.X + X * View.Size.X, View.From.Y + Y * View.Size.Y, Seconds));
            }
        BdAddGrid(Indices, 4, BdWaterRows, BdWaterColumns);
    }
    FSlateDrawElement::MakeCustomVerts(Elements, Layer, Handle, Vertices, Indices, nullptr, 0, 0);
    return Layer;
}
