#include "UI/SPWDoorway.h"

#include "Rendering/DrawElements.h"
#include "UI/PWStyle.h"
#include "UI/PWWidgets.h"

namespace
{
constexpr float DwAspect = 336.0f / 250.0f;
constexpr float DwLightSeconds = 0.22f;

void DwPaint(FSlateWindowElementList& Elements, const int32 Layer, const FGeometry& Geometry, const FName Picture, const FLinearColor& Tint,
             const float CutTop, const float CutBottom)
{
    const FVector2f Size(Geometry.GetLocalSize());
    const float Aspect = Size.X / Size.Y;
    // The part of the picture that fills the box. The doorstep always stays in view.
    const FVector2f Part = Aspect > DwAspect ? FVector2f(1.0f, DwAspect / Aspect) : FVector2f(Aspect / DwAspect, 1.0f);
    const FVector2f From((1.0f - Part.X) * 0.5f, 1.0f - Part.Y);
    const FSlateBrush* Brush = PWUI::Picture(Picture).ForHeight(Size.Y / Part.Y * Geometry.Scale);
    if (Brush == nullptr) return;
    const FSlateResourceHandle& Handle = Brush->GetRenderingResource();
    if (!Handle.IsValid()) return;
    const FVector2f Points[] = {{CutTop, 0.0f}, {Size.X - CutTop, 0.0f}, {Size.X, CutTop}, {Size.X, Size.Y - CutBottom},
                                {Size.X - CutBottom, Size.Y}, {CutBottom, Size.Y}, {0.0f, Size.Y - CutBottom}, {0.0f, CutTop}};
    const FSlateRenderTransform& Transform = Geometry.GetAccumulatedRenderTransform();
    const FColor Colour = Tint.ToFColor(true);
    TArray<FSlateVertex> Vertices;
    for (const FVector2f& Point : Points)
        Vertices.Add(FSlateVertex::Make<ESlateVertexRounding::Disabled>(Transform, Point, From + Point / Size * Part, Colour));
    TArray<SlateIndex> Indices;
    for (int32 Index = 1; Index + 1 < Vertices.Num(); ++Index)
        for (const int32 Corner : {0, Index, Index + 1}) Indices.Add(static_cast<SlateIndex>(Corner));
    FSlateDrawElement::MakeCustomVerts(Elements, Layer, Handle, Vertices, Indices, nullptr, 0, 0);
}
} // namespace

void SPWDoorway::Construct(const FArguments& InArgs)
{
    Household = InArgs._Household;
    Lit = InArgs._Lit;
    Height = InArgs._Height;
    CutTop = InArgs._CutTop;
    CutBottom = InArgs._CutBottom;
#if WITH_ACCESSIBILITY
    SetAccessibleBehavior(EAccessibleBehavior::NotAccessible); // the card says the same in words
#endif
}

FVector2D SPWDoorway::ComputeDesiredSize(float) const
{
    const float Tall = Height.Get(250.0f);
    return FVector2D(Tall * DwAspect, Tall);
}

void SPWDoorway::Tick(const FGeometry&, double, const float DeltaTime)
{
    const float Target = Lit.Get(true) ? 1.0f : 0.0f;
    if (Glow == Target) return;
    Glow = Glow < 0.0f || PWUI::IsReducedMotion() ? Target : FMath::FInterpConstantTo(Glow, Target, DeltaTime, 1.0f / DwLightSeconds);
    Invalidate(EInvalidateWidgetReason::Paint);
}

int32 SPWDoorway::OnPaint(const FPaintArgs&, const FGeometry& Geometry, const FSlateRect&, FSlateWindowElementList& Elements, const int32 Layer,
                          const FWidgetStyle& WidgetStyle, bool) const
{
    const FVector2D Size(Geometry.GetLocalSize());
    const FName Id = Household.Get(NAME_None);
    if (Size.X < 1.0 || Size.Y < 1.0 || Id.IsNone()) return Layer;
    const FLinearColor Tint = WidgetStyle.GetColorAndOpacityTint();
    const float Light = Glow < 0.0f ? (Lit.Get(true) ? 1.0f : 0.0f) : Glow;
    const FString Path = TEXT("Look/door_") + Id.ToString();
    if (Light < 1.0f) DwPaint(Elements, Layer, Geometry, FName(*(Path + TEXT("_dim"))), Tint, CutTop, CutBottom);
    if (Light > 0.0f) DwPaint(Elements, Layer + 1, Geometry, FName(*(Path + TEXT("_lit"))), Tint.CopyWithNewOpacity(Tint.A * Light), CutTop, CutBottom);
    return Layer + 1;
}
