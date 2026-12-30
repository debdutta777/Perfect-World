#include "UI/PWStatusPaint.h"

#include "Brushes/SlateRoundedBoxBrush.h"
#include "Fonts/FontMeasure.h"
#include "Framework/Application/SlateApplication.h"
#include "Rendering/DrawElements.h"
#include "Styling/CoreStyle.h"
#include "UI/PWStyle.h"

namespace
{
using PerfectWorld::ClassFamily;

constexpr float StStitchStep = 13.0f;
constexpr float StStitchInset = 13.0f;

FLinearColor StFade(const FLinearColor& Colour, const float Alpha, const FWidgetStyle& Style)
{
    return Colour.CopyWithNewOpacity(Colour.A * Alpha) * Style.GetColorAndOpacityTint();
}

/** Draws with one geometry, one layer and one tint, so that a figure is one short list of strokes. */
struct FStInk
{
    FSlateWindowElementList& Elements;
    const FGeometry& Geometry;
    int32 Layer;
    const FWidgetStyle& Style;

    void Line(TArray<FVector2f> Points, const FLinearColor& Colour, const float Alpha = 1.0f, const float Thickness = 1.0f) const
    {
        if (Points.Num() > 1)
        {
            FSlateDrawElement::MakeLines(Elements, Layer, Geometry.ToPaintGeometry(), MoveTemp(Points), ESlateDrawEffect::None,
                                         StFade(Colour, Alpha, Style), true, Thickness);
        }
    }
    void Dot(const FVector2f& At, const float Radius, const FLinearColor& Colour, const float Alpha = 1.0f) const
    {
        Line({At - FVector2f(Radius * 0.5f, 0.0f), At + FVector2f(Radius * 0.5f, 0.0f)}, Colour, Alpha, Radius * 2.0f);
    }
    void Ring(const FVector2f& At, const float Radius, const FLinearColor& Colour, const float Alpha = 1.0f, const float Thickness = 1.0f) const
    {
        const int32 Steps = FMath::Clamp(FMath::CeilToInt(Radius * 1.4f), 12, 72);
        TArray<FVector2f> Points;
        for (int32 Index = 0; Index <= Steps; ++Index)
        {
            const float Angle = 2.0f * PI * static_cast<float>(Index) / static_cast<float>(Steps);
            Points.Add(At + Radius * FVector2f(FMath::Cos(Angle), FMath::Sin(Angle)));
        }
        Line(MoveTemp(Points), Colour, Alpha, Thickness);
    }
    /** A knot: a full small disc with a ring, so it is read by shape. */
    void Knot(const FVector2f& At, const float Radius, const FLinearColor& Colour, const float Alpha = 1.0f) const
    {
        Ring(At, Radius, Colour, Alpha, 1.5f);
        Ring(At, Radius * 0.55f, Colour, Alpha, FMath::Max(1.5f, Radius * 0.6f));
    }
    void Text(const FText& Words, const FVector2f& At, const FSlateFontInfo& Font, const FLinearColor& Colour) const
    {
        FSlateDrawElement::MakeText(Elements, Layer, Geometry.ToPaintGeometry(Geometry.GetLocalSize(), FSlateLayoutTransform(FVector2D(At))), Words, Font,
                                    ESlateDrawEffect::None, StFade(Colour, 1.0f, Style));
    }
};

FVector2f StMeasure(const FText& Words, const FSlateFontInfo& Font)
{
    return FVector2f(FSlateApplication::Get().GetRenderer()->GetFontMeasureService()->Measure(Words, Font));
}

/** The two families with a turning thread need to know which stitch they are at. */
void StStitch(const FStInk& Ink, const ClassFamily Family, const int32 Index, const FVector2f& At, const FVector2f& Along, const FLinearColor& Colour,
              const float Alpha)
{
    const FVector2f Out(Along.Y, -Along.X);
    constexpr float A = 3.6f;
    constexpr float Width = 1.6f;
    switch (Family)
    {
    case ClassFamily::Karigar: // cross
        Ink.Line({At - (Along + Out) * A, At + (Along + Out) * A}, Colour, Alpha, Width);
        Ink.Line({At - (Along - Out) * A, At + (Along - Out) * A}, Colour, Alpha, Width);
        break;
    case ClassFamily::Rakshi: // straight
        Ink.Line({At - Along * 4.4f, At + Along * 4.4f}, Colour, Alpha, 2.2f);
        break;
    case ClassFamily::Arogya: // chain: links that touch
    {
        TArray<FVector2f> Link;
        for (int32 Step = 0; Step <= 12; ++Step)
        {
            const float Angle = 2.0f * PI * static_cast<float>(Step) / 12.0f;
            Link.Add(At + Along * (6.6f * FMath::Cos(Angle)) + Out * (3.2f * FMath::Sin(Angle)));
        }
        Ink.Line(MoveTemp(Link), Colour, Alpha, 1.4f);
        break;
    }
    case ClassFamily::Pathik: // zigzag
    {
        const float Side = Index % 2 == 0 ? A : -A;
        Ink.Line({At - Along * 6.5f - Out * Side, At + Along * 6.5f + Out * Side}, Colour, Alpha, Width);
        break;
    }
    case ClassFamily::Vidya: // dots
        Ink.Dot(At, 1.9f, Colour, Alpha);
        break;
    case ClassFamily::Sabha: // loops
    {
        TArray<FVector2f> Loop;
        for (int32 Step = 0; Step <= 8; ++Step)
        {
            const float Angle = PI * static_cast<float>(Step) / 8.0f;
            Loop.Add(At - Along * (6.5f * FMath::Cos(Angle)) + Out * (6.0f * FMath::Sin(Angle) - 3.0f));
        }
        Ink.Line(MoveTemp(Loop), Colour, Alpha, Width);
        break;
    }
    }
}

/** A point and direction on a rectangle with round corners, walked clockwise from the top left. */
void StWalk(const FVector2f& Size, const float Inset, const float Radius, float Distance, FVector2f& OutAt, FVector2f& OutAlong)
{
    const float W = Size.X - 2.0f * (Inset + Radius);
    const float H = Size.Y - 2.0f * (Inset + Radius);
    const float Corner = 0.5f * PI * Radius;
    const float Sides[4] = {W, H, W, H};
    const FVector2f Starts[4] = {{Inset + Radius, Inset}, {Size.X - Inset, Inset + Radius}, {Size.X - Inset - Radius, Size.Y - Inset}, {Inset, Size.Y - Inset - Radius}};
    const FVector2f Ways[4] = {{1, 0}, {0, 1}, {-1, 0}, {0, -1}};
    for (int32 Side = 0; Side < 4; ++Side)
    {
        if (Distance <= Sides[Side])
        {
            OutAt = Starts[Side] + Ways[Side] * Distance;
            OutAlong = Ways[Side];
            return;
        }
        Distance -= Sides[Side];
        if (Distance <= Corner)
        {
            const FVector2f In(-Ways[Side].Y, Ways[Side].X);
            const FVector2f Centre = Starts[Side] + Ways[Side] * Sides[Side] + In * Radius;
            const float Angle = Distance / FMath::Max(1.0f, Radius);
            OutAt = Centre + Radius * (Ways[Side] * FMath::Sin(Angle) - In * FMath::Cos(Angle));
            OutAlong = Ways[Side] * FMath::Cos(Angle) + In * FMath::Sin(Angle);
            return;
        }
        Distance -= Corner;
    }
    OutAt = Starts[0];
    OutAlong = Ways[0];
}

void StFillFan(FSlateWindowElementList& Elements, const int32 Layer, const FGeometry& Geometry, const TArray<FVector2f>& Rim, const FVector2f& Centre,
               const FLinearColor& Middle, const FLinearColor& Edge)
{
    const FSlateBrush* White = FCoreStyle::Get().GetBrush("GenericWhiteBox");
    const FSlateResourceHandle Handle = White != nullptr ? White->GetRenderingResource() : FSlateResourceHandle();
    const FSlateShaderResourceProxy* Proxy = Handle.GetResourceProxy();
    if (Proxy == nullptr || Rim.Num() < 3)
    {
        return;
    }
    const FVector2f UV = Proxy->StartUV + Proxy->SizeUV * 0.5f;
    const FSlateRenderTransform& Transform = Geometry.GetAccumulatedRenderTransform();
    TArray<FSlateVertex> Vertices;
    TArray<SlateIndex> Indices;
    Vertices.Add(FSlateVertex::Make<ESlateVertexRounding::Disabled>(Transform, Centre, UV, Middle.ToFColor(true)));
    for (int32 Index = 0; Index < Rim.Num(); ++Index)
    {
        Vertices.Add(FSlateVertex::Make<ESlateVertexRounding::Disabled>(Transform, Rim[Index], UV, Edge.ToFColor(true)));
        Indices.Append({static_cast<SlateIndex>(0), static_cast<SlateIndex>(Index + 1), static_cast<SlateIndex>(Index + 1 == Rim.Num() ? 1 : Index + 2)});
    }
    FSlateDrawElement::MakeCustomVerts(Elements, Layer, Handle, Vertices, Indices, nullptr, 0, 0);
}
} // namespace

// ---- The page ----

void SPWStatusPage::Construct(const FArguments& InArgs)
{
    Family = InArgs._Family;
    Progress = InArgs._Progress;
    Lit = InArgs._Lit;
    bLeaf = InArgs._Leaf;
    Radius = InArgs._Radius;
    SetVisibility(EVisibility::HitTestInvisible);
    const PWUI::FStyle& Look = PWUI::FStyle::Get();
    for (int32 Index = 0; Index < UE_ARRAY_COUNT(Shadow); ++Index)
    {
        Shadow[Index] = FSlateRoundedBoxBrush(FLinearColor(0.0f, 0.0f, 0.0f, 0.10f), Radius + 18.0f - static_cast<float>(Index) * 4.0f);
    }
    Under = FSlateRoundedBoxBrush(PWUI::Srgb(0x13, 0x1F, 0x22), Radius, Look.Divider.CopyWithNewOpacity(0.7f), 1.0f);
    Edge = FSlateRoundedBoxBrush(FLinearColor::Transparent, Radius, Look.TextPrimary.CopyWithNewOpacity(0.26f), 1.0f);
}

int32 SPWStatusPage::OnPaint(const FPaintArgs&, const FGeometry& Geometry, const FSlateRect&, FSlateWindowElementList& Elements, int32 Layer,
                             const FWidgetStyle& Style, bool) const
{
    const PWUI::FStyle& Look = PWUI::FStyle::Get();
    const FVector2f Size(Geometry.GetLocalSize());
    const FLinearColor Tint = Style.GetColorAndOpacityTint();
    if (bLeaf)
    {
        for (int32 Index = 0; Index < UE_ARRAY_COUNT(Shadow); ++Index)
        {
            const float Spread = 22.0f - static_cast<float>(Index) * 4.5f;
            FSlateDrawElement::MakeBox(Elements, Layer, Geometry.ToPaintGeometry(FVector2D(Size.X + 2.0f * Spread, Size.Y + 2.0f * Spread),
                                       FSlateLayoutTransform(FVector2D(-Spread, 10.0f - Spread))), &Shadow[Index], ESlateDrawEffect::None, FLinearColor::White * Tint);
        }
        ++Layer;
        FSlateDrawElement::MakeBox(Elements, Layer, Geometry.ToPaintGeometry(FVector2D(Size.X - 8.0f, Size.Y), FSlateLayoutTransform(FVector2D(8.0f, 7.0f))),
                                   &Under, ESlateDrawEffect::None, FLinearColor::White * Tint);
        ++Layer;
    }
    // Cloth under a lamp: a little lighter where the page begins.
    TArray<FSlateGradientStop> Stops;
    Stops.Emplace(FVector2D(0, 0), PWUI::Srgb(0x1F, 0x30, 0x35) * Tint);
    Stops.Emplace(FVector2D(0, Size.Y * 0.35f), PWUI::Srgb(0x19, 0x28, 0x2C) * Tint);
    Stops.Emplace(FVector2D(0, Size.Y), PWUI::Srgb(0x15, 0x22, 0x26) * Tint);
    FSlateDrawElement::MakeGradient(Elements, Layer, Geometry.ToPaintGeometry(), Stops, Orient_Horizontal, ESlateDrawEffect::None, FVector4f(Radius, Radius, Radius, Radius));
    FSlateDrawElement::MakeBox(Elements, ++Layer, Geometry.ToPaintGeometry(), &Edge, ESlateDrawEffect::None, FLinearColor::White * Tint);

    const FStInk Ink{Elements, Geometry, ++Layer, Style};
    const float Bend = FMath::Max(3.0f, Radius - 4.0f);
    const float Around = 2.0f * (Size.X + Size.Y - 4.0f * (StStitchInset + Bend)) + 2.0f * PI * Bend;
    const int32 Count = FMath::Max(8, FMath::FloorToInt(Around / StStitchStep / 2.0f) * 2);
    const float Step = Around / static_cast<float>(Count);
    const float Share = FMath::Clamp(Progress.Get(0.0f), 0.0f, 1.0f);
    const int32 Sewn = FMath::FloorToInt(Share * static_cast<float>(Count) + 0.001f);
    const ClassFamily Which = Family.Get(ClassFamily::Karigar);
    const bool bHoles = Lit.Get(true);
    for (int32 Index = 0; Index < Count; ++Index)
    {
        FVector2f At;
        FVector2f Along;
        StWalk(Size, StStitchInset, Bend, (static_cast<float>(Index) + 0.5f) * Step, At, Along);
        if (Index < Sewn)
        {
            StStitch(Ink, Which, Index, At, Along, Look.Accent, 0.92f);
        }
        else if (bHoles)
        {
            Ink.Dot(At, 0.9f, Look.TextSecondary, 0.34f);
        }
    }
    if (Sewn > 0 && Sewn < Count)
    {
        FVector2f At;
        FVector2f Along;
        StWalk(Size, StStitchInset, Bend, (static_cast<float>(Sewn) + 0.5f) * Step, At, Along);
        Ink.Knot(At, 4.5f, Look.Accent);
    }
    return Layer;
}

// ---- The class mark ----

void SPWClassMark::Construct(const FArguments& InArgs)
{
    ClassId = InArgs._ClassId;
    Size = InArgs._Size;
    Reveal = InArgs._Reveal;
    bRing = InArgs._Ring;
    SetVisibility(EVisibility::HitTestInvisible);
}

int32 SPWClassMark::OnPaint(const FPaintArgs&, const FGeometry& Geometry, const FSlateRect&, FSlateWindowElementList& Elements, int32 Layer,
                            const FWidgetStyle& Style, bool) const
{
    const PWUI::FStyle& Look = PWUI::FStyle::Get();
    const FStInk Ink{Elements, Geometry, Layer, Style};
    const FVector2f Box(Geometry.GetLocalSize());
    const float Side = FMath::Min(Box.X, Box.Y);
    const FVector2f Centre = Box * 0.5f;
    const float Share = FMath::Clamp(Reveal.Get(1.0f), 0.0f, 1.0f);
    const float Scale = Side / 100.0f * (bRing ? 0.60f : 0.92f);
    const float Weight = FMath::Clamp(Side / 64.0f, 1.3f, 2.4f);
    if (bRing)
    {
        Ink.Ring(Centre, Side * 0.485f, Look.TextPrimary, 0.34f * Share, 1.0f);
        // Twelve small ticks, like the marks on a measuring dial: a tool, not a halo.
        for (int32 Index = 0; Index < 12; ++Index)
        {
            const float Angle = PI * static_cast<float>(Index) / 6.0f;
            const FVector2f Way(FMath::Cos(Angle), FMath::Sin(Angle));
            Ink.Line({Centre + Way * (Side * 0.445f), Centre + Way * (Side * 0.465f)}, Look.TextPrimary, 0.5f * Share, 1.0f);
        }
    }
    for (const PWStatusPaint::FStroke& Stroke : PWStatusPaint::ClassMark(ClassId))
    {
        TArray<FVector2f> Points;
        // The line grows along its own length.
        const float Reach = Share * static_cast<float>(Stroke.Points.Num() - 1);
        for (int32 Index = 0; Index < Stroke.Points.Num(); ++Index)
        {
            if (static_cast<float>(Index) <= Reach + 0.0001f)
            {
                Points.Add(Centre + (Stroke.Points[Index] - FVector2f(50.0f, 50.0f)) * Scale);
            }
            else
            {
                const FVector2f Part = FMath::Lerp(Stroke.Points[Index - 1], Stroke.Points[Index], Reach - static_cast<float>(Index - 1));
                Points.Add(Centre + (Part - FVector2f(50.0f, 50.0f)) * Scale);
                break;
            }
        }
        Ink.Line(MoveTemp(Points), Stroke.bAccent ? Look.Accent : Look.TextPrimary, 1.0f, Weight);
    }
    return Layer;
}

// ---- The six-sided shape ----

void SPWStatusShape::Construct(const FArguments& InArgs)
{
    Points = InArgs._Points;
    Size = InArgs._Size;
    Reveal = InArgs._Reveal;
    Marked = InArgs._Marked;
    bLabels = InArgs._Labels;
    SetVisibility(EVisibility::HitTestInvisible);
}

FVector2D SPWStatusShape::ComputeDesiredSize(float) const { return FVector2D(bLabels ? Size * 1.5f : Size, Size); }

int32 SPWStatusShape::OnPaint(const FPaintArgs&, const FGeometry& Geometry, const FSlateRect&, FSlateWindowElementList& Elements, int32 Layer,
                              const FWidgetStyle& Style, bool) const
{
    const PWUI::FStyle& Look = PWUI::FStyle::Get();
    const FVector2f Box(Geometry.GetLocalSize());
    const FVector2f Centre = Box * 0.5f;
    const float Radius = FMath::Max(10.0f, FMath::Min(Box.X, Box.Y) * 0.5f - (bLabels ? 26.0f : 4.0f));
    const int32 Count = Points.Num();
    if (Count < 3)
    {
        return Layer;
    }
    const auto Way = [Count](const int32 Index)
    {
        const float Angle = 2.0f * PI * static_cast<float>(Index % Count) / static_cast<float>(Count) - 0.5f * PI;
        return FVector2f(FMath::Cos(Angle), FMath::Sin(Angle));
    };
    float Most = 1.0f;
    for (const FPoint& Point : Points)
    {
        Most = FMath::Max(Most, Point.Total);
    }
    const float Share = FMath::Clamp(Reveal.Get(1.0f), 0.0f, 1.0f);
    const auto Figure = [&](const bool bTotal)
    {
        TArray<FVector2f> Rim;
        for (int32 Index = 0; Index < Count; ++Index)
        {
            // Only a picture of the numbers beside it: the longest arm is the largest number.
            const float Value = (bTotal ? Points[Index].Total : Points[Index].Practised) / Most;
            Rim.Add(Centre + Way(Index) * (Radius * (0.06f + 0.94f * Value) * Share));
        }
        return Rim;
    };
    const FStInk Net{Elements, Geometry, Layer, Style};
    for (int32 Band = 1; Band <= 4; ++Band)
    {
        TArray<FVector2f> Rim;
        for (int32 Index = 0; Index <= Count; ++Index)
        {
            Rim.Add(Centre + Way(Index) * (Radius * static_cast<float>(Band) / 4.0f));
        }
        Net.Line(MoveTemp(Rim), Look.TextPrimary, Band == 4 ? 0.30f : 0.11f);
    }
    const int32 Here = Marked.Get(-1);
    for (int32 Index = 0; Index < Count; ++Index)
    {
        Net.Line({Centre, Centre + Way(Index) * Radius}, Look.TextPrimary, Index == Here ? 0.6f : 0.13f);
    }
    TArray<FVector2f> Whole = Figure(true);
    TArray<FVector2f> Practice = Figure(false);
    StFillFan(Elements, ++Layer, Geometry, Whole, Centre, StFade(Look.Accent, 0.05f, Style), StFade(Look.Accent, 0.24f, Style));
    const FStInk Ink{Elements, Geometry, ++Layer, Style};
    for (int32 Index = 0; Index < Count; ++Index)
    {
        Ink.Knot(Whole[Index], Index == Here ? 6.0f : 3.4f, Look.Accent);
    }
    Whole.Add(FVector2f(Whole[0]));
    Practice.Add(FVector2f(Practice[0]));
    Ink.Line(MoveTemp(Whole), Look.Accent, 1.0f, 1.8f);
    Ink.Line(MoveTemp(Practice), Look.TextPrimary, 0.85f, 1.2f);
    if (bLabels)
    {
        const FSlateFontInfo Font = PWUI::Font(15, PWUI::EFontWeight::Medium);
        for (int32 Index = 0; Index < Count; ++Index)
        {
            const FVector2f Dir = Way(Index);
            const FVector2f Words = StMeasure(Points[Index].Name, Font);
            FVector2f At = Centre + Dir * (Radius + 9.0f);
            At.X += Dir.X > 0.3f ? 0.0f : Dir.X < -0.3f ? -Words.X : -0.5f * Words.X;
            At.Y += Dir.Y < -0.7f ? -Words.Y + 4.0f : Dir.Y > 0.7f ? -5.0f : -0.5f * Words.Y;
            Ink.Text(Points[Index].Name, At, Font, Index == Here ? Look.TextPrimary : Look.TextSecondary);
        }
    }
    return Layer;
}

// ---- Thread, grade, rhythm, knots ----

void SPWStatusThread::Construct(const FArguments& InArgs)
{
    Family = InArgs._Family;
    Value = InArgs._Value;
    Height = InArgs._Height;
    SetVisibility(EVisibility::HitTestInvisible);
}

int32 SPWStatusThread::OnPaint(const FPaintArgs&, const FGeometry& Geometry, const FSlateRect&, FSlateWindowElementList& Elements, int32 Layer,
                               const FWidgetStyle& Style, bool) const
{
    const PWUI::FStyle& Look = PWUI::FStyle::Get();
    const FStInk Ink{Elements, Geometry, Layer, Style};
    const FVector2f Size(Geometry.GetLocalSize());
    const float Y = Size.Y * 0.5f;
    const int32 Count = FMath::Max(1, FMath::FloorToInt(Size.X / StStitchStep));
    const float Step = Size.X / static_cast<float>(Count);
    const float Share = FMath::Clamp(Value.Get(0.0f), 0.0f, 1.0f);
    const int32 Sewn = FMath::FloorToInt(Share * static_cast<float>(Count) + 0.001f);
    for (int32 Index = 0; Index < Count; ++Index)
    {
        const FVector2f At((static_cast<float>(Index) + 0.5f) * Step, Y);
        if (Index < Sewn)
        {
            StStitch(Ink, Family.Get(ClassFamily::Karigar), Index, At, FVector2f(1.0f, 0.0f), Look.Accent, 0.95f);
        }
        else if (Index > Sewn || Sewn == 0)
        {
            Ink.Dot(At, 1.0f, Look.TextSecondary, 0.45f);
        }
    }
    if (Sewn > 0 && Sewn < Count)
    {
        Ink.Knot({(static_cast<float>(Sewn) + 0.5f) * Step, Y}, 4.5f, Look.Accent);
    }
    return Layer;
}

void SPWGradeLabel::Construct(const FArguments& InArgs)
{
    Letter = InArgs._Letter;
    Grade = InArgs._Grade;
    Size = InArgs._Size;
    SetVisibility(EVisibility::HitTestInvisible);
}

int32 SPWGradeLabel::OnPaint(const FPaintArgs&, const FGeometry& Geometry, const FSlateRect&, FSlateWindowElementList& Elements, int32 Layer,
                             const FWidgetStyle& Style, bool) const
{
    const PWUI::FStyle& Look = PWUI::FStyle::Get();
    const FStInk Ink{Elements, Geometry, Layer, Style};
    const float S = Size;
    const float Cut = S * 0.16f;
    Ink.Line({{Cut, 0.5f}, {S, 0.5f}, {S, S - 0.5f}, {Cut, S - 0.5f}, {0.5f, S - Cut}, {0.5f, Cut}, {Cut, 0.5f}}, Look.TextPrimary, 0.55f, 1.2f);
    Ink.Line({{Cut + 4.0f, 5.0f}, {S - 5.0f, 5.0f}, {S - 5.0f, S - 5.0f}, {Cut + 4.0f, S - 5.0f}, {5.0f, S - Cut - 3.0f}, {5.0f, Cut + 3.0f}, {Cut + 4.0f, 5.0f}}, Look.TextPrimary, 0.16f, 1.0f);
    const int32 Tabs = FMath::Clamp(Grade + 1, 1, 7);
    const float Room = S / 7.0f;
    for (int32 Index = 0; Index < Tabs; ++Index)
    {
        const float Y = (static_cast<float>(Index) + 0.5f) * Room;
        Ink.Line({{S + 2.0f, Y}, {S + 11.0f, Y}}, Look.Accent, 1.0f, FMath::Max(3.0f, Room * 0.42f));
    }
    const FSlateFontInfo Font = PWUI::Font(FMath::RoundToInt(S * 0.44f), PWUI::EFontWeight::SemiBold);
    const FVector2f Words = StMeasure(Letter, Font);
    Ink.Text(Letter, {(S - Words.X) * 0.5f, (S - Words.Y) * 0.5f + S * 0.03f}, Font, Look.TextPrimary);
    return Layer;
}

void SPWSkillRhythm::Construct(const FArguments& InArgs)
{
    Startup = FMath::Max(1, InArgs._Startup);
    Active = FMath::Max(1, InArgs._Active);
    Recovery = FMath::Max(1, InArgs._Recovery);
    SetVisibility(EVisibility::HitTestInvisible);
}

int32 SPWSkillRhythm::OnPaint(const FPaintArgs&, const FGeometry& Geometry, const FSlateRect&, FSlateWindowElementList& Elements, int32 Layer,
                              const FWidgetStyle& Style, bool) const
{
    const PWUI::FStyle& Look = PWUI::FStyle::Get();
    const FStInk Ink{Elements, Geometry, Layer, Style};
    const FVector2f Size(Geometry.GetLocalSize());
    const float Total = static_cast<float>(Startup + Active + Recovery);
    const float X0 = 5.0f;
    const float Room = Size.X - 10.0f;
    const float A = X0 + Room * static_cast<float>(Startup) / Total;
    const float B = X0 + Room * static_cast<float>(Startup + Active) / Total;
    const float X1 = X0 + Room;
    const float Low = 40.0f;
    const float High = 10.0f;
    // Getting ready: dots that climb.
    for (int32 Index = 0; Index <= 7; ++Index)
    {
        const float T = static_cast<float>(Index) / 7.0f;
        Ink.Dot({FMath::Lerp(X0, A, T), FMath::Lerp(Low, High, T * T)}, 1.5f, Look.TextPrimary, 0.9f);
    }
    // Acting: one full line.
    Ink.Line({{A, High}, {B, High}}, Look.Accent, 1.0f, 4.0f);
    Ink.Line({{A, Low}, {A, High}}, Look.TextPrimary, 0.22f);
    Ink.Line({{B, Low}, {B, High}}, Look.TextPrimary, 0.22f);
    // Settling: dashes that come down.
    for (int32 Index = 0; Index < 5; ++Index)
    {
        const float T0 = static_cast<float>(Index) / 5.0f;
        const float T1 = T0 + 0.12f;
        Ink.Line({{FMath::Lerp(B, X1, T0), FMath::Lerp(High, Low, FMath::Sqrt(T0))}, {FMath::Lerp(B, X1, T1), FMath::Lerp(High, Low, FMath::Sqrt(T1))}}, Look.TextPrimary, 0.9f, 1.6f);
    }
    Ink.Line({{X0, Low + 5.0f}, {X1, Low + 5.0f}}, Look.TextPrimary, 0.25f);
    return Layer;
}

void SPWKnots::Construct(const FArguments& InArgs)
{
    Total = FMath::Max(1, InArgs._Total);
    Filled = InArgs._Filled;
    Size = InArgs._Size;
    Gap = InArgs._Gap;
    bThread = InArgs._Thread;
    SetVisibility(EVisibility::HitTestInvisible);
}

int32 SPWKnots::OnPaint(const FPaintArgs&, const FGeometry& Geometry, const FSlateRect&, FSlateWindowElementList& Elements, int32 Layer,
                        const FWidgetStyle& Style, bool) const
{
    const PWUI::FStyle& Look = PWUI::FStyle::Get();
    const FStInk Ink{Elements, Geometry, Layer, Style};
    const float Y = static_cast<float>(Geometry.GetLocalSize().Y) * 0.5f;
    const float R = Size * 0.5f - 1.0f;
    const int32 Tied = Filled.Get(0);
    for (int32 Index = 0; Index < Total; ++Index)
    {
        const FVector2f At(R + 1.0f + static_cast<float>(Index) * (Size + Gap), Y);
        if (Index < Tied)
        {
            Ink.Knot(At, R, Look.Accent);
        }
        else
        {
            Ink.Ring(At, R, Look.TextSecondary, 0.6f, 1.2f);
        }
        if (bThread && Index + 1 < Total)
        {
            Ink.Line({At + FVector2f(R + 1.5f, 0.0f), At + FVector2f(R + Gap + 0.5f, 0.0f)}, Index + 1 < Tied ? Look.Accent : Look.TextSecondary,
                     Index + 1 < Tied ? 0.9f : 0.3f, 1.2f);
        }
    }
    return Layer;
}

// ---- The figure ----

void SPWStatusFigure::Construct(const FArguments& InArgs)
{
    Marked = InArgs._Marked;
    SetVisibility(EVisibility::HitTestInvisible);
}

int32 SPWStatusFigure::OnPaint(const FPaintArgs&, const FGeometry& Geometry, const FSlateRect&, FSlateWindowElementList& Elements, int32 Layer,
                               const FWidgetStyle& Style, bool) const
{
    const PWUI::FStyle& Look = PWUI::FStyle::Get();
    const FStInk Ink{Elements, Geometry, Layer, Style};
    const FVector2f Box(Geometry.GetLocalSize());
    const float Scale = FMath::Min(Box.X / 110.0f, Box.Y / 210.0f);
    const FVector2f Origin((Box.X - 110.0f * Scale) * 0.5f, (Box.Y - 210.0f * Scale) * 0.5f);
    const auto At = [&](const float X, const float Y) { return Origin + FVector2f(X, Y) * Scale; };
    const auto Draw = [&](std::initializer_list<FVector2f> Raw, const float Alpha, const float Width, const bool bBoth)
    {
        TArray<FVector2f> Left;
        TArray<FVector2f> Right;
        for (const FVector2f& Point : Raw)
        {
            Left.Add(At(Point.X, Point.Y));
            Right.Add(At(110.0f - Point.X, Point.Y));
        }
        Ink.Line(MoveTemp(Left), Look.TextPrimary, Alpha, Width);
        if (bBoth)
        {
            Ink.Line(MoveTemp(Right), Look.TextPrimary, Alpha, Width);
        }
    };
    // Head and hair, neck, a long shirt with sleeves, trousers, shoes: one side drawn and mirrored.
    Ink.Ring(At(55, 22), 12.5f * Scale, Look.TextPrimary, 0.9f, 1.5f);
    Draw({{43, 20}, {44, 12}, {50, 7}, {55, 6}}, 0.9f, 1.5f, true);
    Draw({{43, 20}, {48, 15}, {55, 13}}, 0.6f, 1.1f, true);
    Draw({{51, 34}, {51, 40}, {44, 43}, {36, 46}, {31, 52}, {27, 78}, {24, 100}, {29, 102}, {34, 80}, {37, 64}}, 0.9f, 1.5f, true);
    Draw({{37, 64}, {37, 86}, {34, 122}, {55, 124}}, 0.9f, 1.5f, true);
    Draw({{24, 100}, {23, 107}, {26, 112}, {29, 109}, {29, 102}}, 0.9f, 1.3f, true);
    Draw({{38, 123}, {40, 160}, {41, 192}}, 0.9f, 1.5f, true);
    Draw({{53, 128}, {51, 160}, {50, 192}}, 0.9f, 1.5f, true);
    Draw({{41, 192}, {36, 200}, {50, 200}, {50, 192}, {41, 192}}, 0.9f, 1.5f, true);
    Draw({{51, 40}, {55, 48}}, 0.6f, 1.1f, true);
    Draw({{55, 48}, {55, 122}}, 0.35f, 1.0f, false);
    // The strap of a field bag.
    Draw({{42, 44}, {73, 98}}, 0.45f, 1.0f, false);
    Draw({{70, 98}, {84, 98}, {83, 112}, {71, 112}, {70, 98}}, 0.6f, 1.2f, false);
    Ink.Line({At(14, 206), At(96, 206)}, Look.TextPrimary, 0.25f);

    struct FStPlace
    {
        const TCHAR* Id;
        float X;
        float Y;
    };
    static const FStPlace Places[] = {{TEXT("main"), 26, 106}, {TEXT("second"), 84, 106}, {TEXT("coat"), 46, 62}, {TEXT("boots"), 43, 196},
                                      {TEXT("fit_one"), 31, 70}, {TEXT("fit_two"), 79, 70}, {TEXT("kit"), 77, 105}};
    const FName Here = Marked.Get(NAME_None);
    for (const FStPlace& Place : Places)
    {
        const FVector2f Point = At(Place.X, Place.Y);
        if (Here == FName(Place.Id))
        {
            Ink.Ring(Point, 11.0f, Look.Accent, 0.9f, 1.6f);
            Ink.Knot(Point, 4.5f, Look.Accent);
            const float Side = Place.X < 55.0f ? Origin.X - 6.0f : Origin.X + 110.0f * Scale + 6.0f;
            Ink.Line({FVector2f(Point.X + (Side < Point.X ? -11.0f : 11.0f), Point.Y), FVector2f(Side, Point.Y)}, Look.Accent, 0.6f, 1.2f);
        }
        else
        {
            Ink.Ring(Point, 3.5f, Look.TextSecondary, 0.7f, 1.2f);
        }
    }
    return Layer;
}
