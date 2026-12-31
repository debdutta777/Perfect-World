#include "UI/SPWTraitWindow.h"

#include "Fonts/FontMeasure.h"
#include "Framework/Application/SlateApplication.h"
#include "Input/Events.h"
#include "Input/NavigationReply.h"
#include "InputCoreTypes.h"
#include "Rendering/DrawElements.h"
#include "Rendering/SlateRenderer.h"
#include "UI/PWCreationModel.h"
#include "UI/PWStyle.h"
#include "UI/PWWidgets.h"

#define LOCTEXT_NAMESPACE "PerfectWorldTraitWindow"

namespace
{
constexpr float TwRevealSeconds = 0.7f;
constexpr int32 TwSteps = 10;          // pieces of one pane's arc
constexpr float TwRimAt = 221.0f;      // the ring between the panes and the frame, where changes and focus are marked

/** A piece of one of the window's pictures: from Inner to Outer between two angles, with a soft outer edge of one screen pixel. */
struct FTwSector
{
    float Right = 0.0f, Left = 0.0f, Inner = 0.0f, Outer = 0.0f;
    FLinearColor Colour = FLinearColor::White;
};

void TwPaintSectors(FSlateWindowElementList& Elements, const int32 Layer, const FGeometry& Geometry, const TCHAR* Picture,
                    const TArray<FTwSector>& Sectors)
{
    const float Units = static_cast<float>(Geometry.GetLocalSize().X) / PWRadar::WindowBox.X;
    const FSlateBrush* Brush = PWUI::Picture(FName(Picture)).ForHeight(static_cast<float>(Geometry.GetLocalSize().Y) * Geometry.Scale);
    if (Brush == nullptr || Sectors.IsEmpty() || Units <= 0.0f) return;
    const FSlateResourceHandle& Handle = Brush->GetRenderingResource();
    if (!Handle.IsValid()) return;
    const float Soft = 1.0f / FMath::Max(0.1f, Units * Geometry.Scale);
    const FSlateRenderTransform& Transform = Geometry.GetAccumulatedRenderTransform();
    TArray<FSlateVertex> Vertices;
    TArray<SlateIndex> Indices;
    for (const FTwSector& Sector : Sectors)
    {
        const FColor Full = Sector.Colour.ToFColor(true);
        const FColor Clear(Full.R, Full.G, Full.B, 0);
        const int32 First = Vertices.Num();
        for (int32 Step = 0; Step <= TwSteps; ++Step)
        {
            const float Degrees = FMath::Lerp(Sector.Right, Sector.Left, static_cast<float>(Step) / TwSteps);
            const float Radii[3] = {Sector.Inner, FMath::Max(Sector.Inner, Sector.Outer - Soft * 0.5f), Sector.Outer + Soft * 0.5f};
            for (int32 Ring = 0; Ring < 3; ++Ring)
            {
                const FVector2f At = PWRadar::WindowPoint(Radii[Ring], Degrees);
                Vertices.Add(FSlateVertex::Make<ESlateVertexRounding::Disabled>(Transform, At * Units, At / PWRadar::WindowBox, Ring == 2 ? Clear : Full));
            }
        }
        for (int32 Step = 0; Step < TwSteps; ++Step)
            for (int32 Ring = 0; Ring < 2; ++Ring)
            {
                const int32 A = First + Step * 3 + Ring;
                for (const int32 Index : {A, A + 1, A + 3, A + 3, A + 1, A + 4}) Indices.Add(static_cast<SlateIndex>(Index));
            }
    }
    FSlateDrawElement::MakeCustomVerts(Elements, Layer, Handle, Vertices, Indices, nullptr, 0, 0);
}

void TwRimMark(FSlateWindowElementList& Elements, const int32 Layer, const FGeometry& Geometry, const FVector2f Angles,
               const FLinearColor& Colour, const float Thickness)
{
    const float Units = static_cast<float>(Geometry.GetLocalSize().X) / PWRadar::WindowBox.X;
    TArray<FVector2f> Points;
    for (int32 Step = 0; Step <= TwSteps * 2; ++Step)
        Points.Add(PWRadar::WindowPoint(TwRimAt, FMath::Lerp(Angles.X + 3.0f, Angles.Y - 3.0f, static_cast<float>(Step) / (TwSteps * 2))) * Units);
    FSlateDrawElement::MakeLines(Elements, Layer, Geometry.ToPaintGeometry(), MoveTemp(Points), ESlateDrawEffect::None, Colour, true, Thickness * Units);
}

bool TwIsAccept(const FKey& Key)
{
    return Key == EKeys::Enter || Key == EKeys::SpaceBar || Key == EKeys::Gamepad_FaceButton_Bottom || Key == EKeys::Virtual_Gamepad_Accept.GetVirtualKey();
}
} // namespace

void SPWTraitWindow::Construct(const FArguments& Args, const TSharedRef<FPWCreationModel>& InModel)
{
    Model = InModel;
    Width = Args._Width;
    Selected = Args._Selected;
    Preview = Args._Preview;
    Fixed = Args._Fixed;
    OnPick = Args._OnPick;
    if (!OnPick.IsBound()) SetVisibility(EVisibility::HitTestInvisible);
    else SetToolTip(PWUI::MakeTip(TAttribute<FText>::CreateSPLambda(this, [this]()
    {
        if (!Current.Axes.IsValidIndex(Hovered)) return FText::GetEmpty();
        const PWRadar::FAxis& Axis = Current.Axes[Hovered];
        return FText::Format(LOCTEXT("PaneTip", "{0}: {1} points"), Axis.FullName, FText::AsNumber(Axis.Points));
    })));
#if WITH_ACCESSIBILITY
    SetAccessibleBehavior(EAccessibleBehavior::Custom, TAttribute<FText>::CreateSP(this, &SPWTraitWindow::GetSummaryText));
#endif
    Current = Fixed.IsSet() ? Fixed.GetValue() : PWRadar::ReadSnapshot(*Model);
    Reference = Current;
    Motion.Snap(Current.Fractions(), Current.Points());
    SeenRejection = Model->RejectionSerial;
}

FVector2D SPWTraitWindow::ComputeDesiredSize(float) const
{
    const float Wide = Width.Get(440.0f);
    return FVector2D(Wide, Wide * PWRadar::WindowBox.Y / PWRadar::WindowBox.X);
}

void SPWTraitWindow::CaptureReference()
{
    Reference = Current;
    Invalidate(EInvalidateWidgetReason::Paint);
}

void SPWTraitWindow::Sync()
{
    if (!Model.IsValid() || Fixed.IsSet()) return;
    const bool bReduced = PWUI::IsReducedMotion();
    if (bReduced) Motion.SettleForReducedMotion();
    const PWRadar::FSnapshot Fresh = PWRadar::ReadSnapshot(*Model);
    if (!Fresh.SameValues(Current))
    {
        const bool bWasEmpty = Current.Axes.IsEmpty();
        Current = Fresh;
        if (bWasEmpty)
        {
            Reference = Fresh;
            Motion.Snap(Fresh.Fractions(), Fresh.Points());
        }
        else
        {
            Motion.Retarget(Fresh.Fractions(), Fresh.Points(), bReduced);
        }
        Invalidate(EInvalidateWidgetReason::Paint);
    }
    if (Model->RejectionSerial != SeenRejection)
    {
        SeenRejection = Model->RejectionSerial;
        Motion.Reject(bReduced);
    }
}

void SPWTraitWindow::Advance(const float DeltaSeconds)
{
    Motion.Advance(DeltaSeconds);
    if (Reveal < 1.0f)
    {
        Reveal = PWUI::IsReducedMotion() ? 1.0f : FMath::Min(1.0f, Reveal + DeltaSeconds / TwRevealSeconds);
        Invalidate(EInvalidateWidgetReason::Paint);
    }
    if (Motion.IsActive()) Invalidate(EInvalidateWidgetReason::Paint);
}

void SPWTraitWindow::Tick(const FGeometry&, const double CurrentTime, const float DeltaTime)
{
    // A page that was hidden is not ticked. After such a gap, show what is true now without replaying old news.
    const bool bResumed = !bHasTicked || (CurrentTime - LastTickTime) > 0.25;
    bHasTicked = true;
    LastTickTime = CurrentTime;
    if (bResumed && Model.IsValid())
    {
        if (!Fixed.IsSet()) Current = PWRadar::ReadSnapshot(*Model);
        Motion.Snap(Current.Fractions(), Current.Points());
        SeenRejection = Model->RejectionSerial;
        Reveal = 0.0f;
    }
    else
    {
        Sync();
    }
    // The first frame of a page can be a long one; the light still takes its time.
    Advance(FMath::Min(DeltaTime, 0.05f));
    // Selection and preview are attributes of the page. Painting them costs six draw calls, so they are not tracked one by one.
    Invalidate(EInvalidateWidgetReason::Paint);
}

int32 SPWTraitWindow::PaneOf(const FName Group) const
{
    return Current.Axes.IndexOfByPredicate([Group](const PWRadar::FAxis& Axis) { return Axis.Id == Group; });
}

int32 SPWTraitWindow::GetFreshChange(const FName Group) const
{
    const int32 Pane = PaneOf(Group);
    return Pane != INDEX_NONE && Motion.Signal(Pane) != PWRadar::EAxisSignal::None ? Motion.SignalDelta(Pane) : 0;
}

void SPWTraitWindow::PaintHub(FSlateWindowElementList& Elements, const int32 Layer, const FGeometry& Geometry, const float Units, const FLinearColor& Tint) const
{
    const PWUI::FStyle& Style = PWUI::FStyle::Get();
    const TSharedRef<FSlateFontMeasure> Measure = FSlateApplication::Get().GetRenderer()->GetFontMeasureService();
    const FLinearColor Flash = Style.Error;
    const auto Line = [&](const FText& Text, const FSlateFontInfo& Font, const float CentreY, const FLinearColor& Colour)
    {
        const FVector2f Size(Measure->Measure(Text, Font));
        const FVector2f At = FVector2f(PWRadar::WindowHub.X + Motion.ShakeOffset(), CentreY) * Units - Size * 0.5f;
        FSlateDrawElement::MakeText(Elements, Layer, Geometry.ToPaintGeometry(Size, FSlateLayoutTransform(At)), Text, Font, ESlateDrawEffect::None,
                                    FMath::Lerp(Colour, Flash, Motion.RejectFlash()) * Tint);
    };
    Line(FText::AsNumber(Current.Remaining), PWUI::FontPx(32.0f * Units, PWUI::EFontWeight::SemiBold), PWRadar::WindowHub.Y - 34.0f, Style.TextPrimary);
    Line(LOCTEXT("PointsLeft", "POINTS LEFT"), PWUI::FontPx(14.0f * Units, PWUI::EFontWeight::SemiBold), PWRadar::WindowHub.Y - 12.0f, Style.Accent);
}

int32 SPWTraitWindow::OnPaint(const FPaintArgs&, const FGeometry& Geometry, const FSlateRect&, FSlateWindowElementList& Elements,
                              const int32 Layer, const FWidgetStyle& WidgetStyle, bool) const
{
    const FVector2f Size(Geometry.GetLocalSize());
    if (Size.X < 1.0f || Size.Y < 1.0f) return Layer;
    const PWUI::FStyle& Style = PWUI::FStyle::Get();
    const FLinearColor Tint = WidgetStyle.GetColorAndOpacityTint();
    const float Units = Size.X / PWRadar::WindowBox.X;
    const int32 Count = Current.Axes.Num();
    const auto Whole = [&](const TCHAR* Name, const int32 At)
    {
        if (const FSlateBrush* Brush = PWUI::Picture(FName(Name)).ForHeight(Size.Y * Geometry.Scale))
            FSlateDrawElement::MakeBox(Elements, At, Geometry.ToPaintGeometry(), Brush, ESlateDrawEffect::None, Tint);
    };
    Whole(TEXT("Look/window_base"), Layer);

    const float Shown = PWUI::IsReducedMotion() ? 1.0f : PWRadar::EaseOut(Reveal);
    const FPWWindowPreview Trial = Preview.Get(FPWWindowPreview());
    TArray<FTwSector> Light;
    for (int32 Pane = 0; Pane < Count; ++Pane)
    {
        const PWRadar::FAxis& Axis = Current.Axes[Pane];
        const FVector2f Angles = PWRadar::PaneAngles(Pane, Count);
        const auto Add = [&](const float Inner, const float Outer, const float Alpha)
        {
            FTwSector& Sector = Light.AddDefaulted_GetRef();
            Sector.Right = Angles.X; Sector.Left = Angles.Y; Sector.Inner = Inner; Sector.Outer = Outer;
            Sector.Colour = Tint.CopyWithNewOpacity(Tint.A * Alpha);
        };
        const float Now = PWRadar::FillRadius(Motion.Displayed(Pane) * Shown);
        float Solid = Now, Faint = Now;
        if (Trial.Delta != 0 && Trial.Group == Axis.Id)
        {
            const float Then = PWRadar::FillRadius(PWRadar::Fraction(Axis.Points + Trial.Delta, Axis.Cap) * Shown);
            Solid = FMath::Min(Now, Then);
            Faint = FMath::Max(Now, Then);
        }
        if (Solid > PWRadar::HubRadius) Add(PWRadar::HubRadius - 4.0f, Solid, 1.0f);
        if (Faint > Solid)
        {
            Add(Solid, Faint, 0.38f);
            Add(Faint - 2.5f, Faint, 0.9f);
        }
        // Where the light stood in the starting background the player last chose, once it has moved from there.
        if (Reference.Axes.IsValidIndex(Pane) && Reference.Axes[Pane].Points != Axis.Points && Reveal >= 1.0f && !Motion.IsMorphing())
        {
            const float Was = PWRadar::FillRadius(PWRadar::Fraction(Reference.Axes[Pane].Points, Reference.Axes[Pane].Cap));
            if (Was > Faint + 3.0f) Add(Was - 1.6f, Was, 0.6f);
        }
    }
    TwPaintSectors(Elements, Layer + 1, Geometry, TEXT("Look/window_lit"), Light);
    Whole(TEXT("Look/window_lines"), Layer + 2);

    const auto Outline = [&](const int32 Pane, const FLinearColor& Colour)
    {
        if (Pane < 0 || Pane >= Count) return;
        const FVector2f Angles = PWRadar::PaneAngles(Pane, Count);
        FTwSector Sector;
        // Only every second pane is in each picture, so half a pane of room on both sides never shows a neighbour's outline.
        Sector.Right = Angles.X - 8.0f; Sector.Left = Angles.Y + 8.0f;
        Sector.Inner = PWRadar::HubRadius - 6.0f; Sector.Outer = PWRadar::RimRadius + 8.0f;
        Sector.Colour = Colour * Tint;
        TwPaintSectors(Elements, Layer + 3, Geometry, (Pane & 1) != 0 ? TEXT("Look/window_pick_odd") : TEXT("Look/window_pick_even"), {Sector});
    };
    const int32 Open = PaneOf(Selected.Get(NAME_None));
    if (Hovered != Open) Outline(Hovered, Style.AccentBright.CopyWithNewOpacity(Pressed == Hovered ? 1.0f : 0.75f));
    Outline(Open, Hovered == Open ? FLinearColor::White : PWUI::Srgb(0xDF, 0xFF, 0xF9));

    for (int32 Pane = 0; Pane < Count; ++Pane)
    {
        const PWRadar::EAxisSignal Signal = Motion.Signal(Pane);
        if (Signal == PWRadar::EAxisSignal::None) continue;
        const FLinearColor Mark = Signal == PWRadar::EAxisSignal::Rose ? Style.TealBright : Style.Error;
        TwRimMark(Elements, Layer + 3, Geometry, PWRadar::PaneAngles(Pane, Count), (Mark * Tint).CopyWithNewOpacity(Tint.A * Motion.SignalStrength(Pane)), 4.0f);
    }
    if (HasKeyboardFocus() && Count > 0) TwRimMark(Elements, Layer + 4, Geometry, PWRadar::PaneAngles(FMath::Clamp(FocusPane, 0, Count - 1), Count), FLinearColor::White * Tint, 6.0f);
    PaintHub(Elements, Layer + 4, Geometry, Units, Tint);
    return Layer + 4;
}

int32 SPWTraitWindow::PaneUnder(const FGeometry& Geometry, const FPointerEvent& Event) const
{
    return PWRadar::PaneAt(FVector2f(Geometry.AbsoluteToLocal(Event.GetScreenSpacePosition())), static_cast<float>(Geometry.GetLocalSize().X), Current.Axes.Num());
}

void SPWTraitWindow::Pick(const int32 Pane)
{
    if (!Current.Axes.IsValidIndex(Pane)) return;
    FocusPane = Pane;
    OnPick.ExecuteIfBound(Current.Axes[Pane].Id);
}

FReply SPWTraitWindow::OnMouseMove(const FGeometry& Geometry, const FPointerEvent& Event)
{
    Hovered = PaneUnder(Geometry, Event);
    return FReply::Unhandled();
}

void SPWTraitWindow::OnMouseLeave(const FPointerEvent& Event)
{
    SLeafWidget::OnMouseLeave(Event);
    Hovered = INDEX_NONE;
}

FReply SPWTraitWindow::OnMouseButtonDown(const FGeometry& Geometry, const FPointerEvent& Event)
{
    if (!OnPick.IsBound() || (Event.GetEffectingButton() != EKeys::LeftMouseButton && !Event.IsTouchEvent())) return FReply::Unhandled();
    Hovered = Pressed = PaneUnder(Geometry, Event);
    return Pressed == INDEX_NONE ? FReply::Unhandled() : FReply::Handled().CaptureMouse(AsShared());
}

FReply SPWTraitWindow::OnMouseButtonUp(const FGeometry& Geometry, const FPointerEvent& Event)
{
    if (Pressed == INDEX_NONE) return FReply::Unhandled();
    const int32 Was = Pressed;
    Pressed = INDEX_NONE;
    if (PaneUnder(Geometry, Event) == Was) Pick(Was);
    return FReply::Handled().ReleaseMouseCapture();
}

void SPWTraitWindow::OnMouseCaptureLost(const FCaptureLostEvent&) { Pressed = INDEX_NONE; }

FCursorReply SPWTraitWindow::OnCursorQuery(const FGeometry& Geometry, const FPointerEvent& Event) const
{
    return OnPick.IsBound() && PaneUnder(Geometry, Event) != INDEX_NONE ? FCursorReply::Cursor(EMouseCursor::Hand) : FCursorReply::Unhandled();
}

FReply SPWTraitWindow::OnFocusReceived(const FGeometry& Geometry, const FFocusEvent& Event)
{
    const int32 Open = PaneOf(Selected.Get(NAME_None));
    if (Open != INDEX_NONE) FocusPane = Open;
    return SLeafWidget::OnFocusReceived(Geometry, Event);
}

void SPWTraitWindow::OnFocusLost(const FFocusEvent& Event) { SLeafWidget::OnFocusLost(Event); }

FReply SPWTraitWindow::OnKeyDown(const FGeometry& Geometry, const FKeyEvent& Event)
{
    if (OnPick.IsBound() && TwIsAccept(Event.GetKey()))
    {
        if (!Event.IsRepeat()) Pick(FocusPane);
        return FReply::Handled();
    }
    return SLeafWidget::OnKeyDown(Geometry, Event);
}

FReply SPWTraitWindow::OnKeyUp(const FGeometry& Geometry, const FKeyEvent& Event)
{
    return TwIsAccept(Event.GetKey()) ? FReply::Handled() : SLeafWidget::OnKeyUp(Geometry, Event);
}

FNavigationReply SPWTraitWindow::OnNavigation(const FGeometry& Geometry, const FNavigationEvent& Event)
{
    const EUINavigation Way = Event.GetNavigationType();
    const int32 Next = FocusPane + (Way == EUINavigation::Left ? -1 : Way == EUINavigation::Right ? 1 : 0);
    if (Next != FocusPane && Current.Axes.IsValidIndex(Next))
        return FNavigationReply::Custom(FNavigationDelegate::CreateSPLambda(this, [this, Next](EUINavigation) -> TSharedPtr<SWidget>
        {
            FocusPane = Next;
            return AsShared();
        }));
    return SLeafWidget::OnNavigation(Geometry, Event);
}

FText SPWTraitWindow::GetSummaryText() const
{
    FString Parts;
    for (const PWRadar::FAxis& Axis : Current.Axes)
    {
        if (!Parts.IsEmpty()) Parts += TEXT("; ");
        Parts += FText::Format(LOCTEXT("SummaryAxis", "{0}: {1} of {2} points"), Axis.FullName, FText::AsNumber(Axis.Points),
                               FText::AsNumber(Axis.Cap)).ToString();
    }
    return FText::Format(LOCTEXT("Summary", "Points by trait group. {0}. {1} points remaining."), FText::FromString(Parts),
                         FText::AsNumber(Current.Remaining));
}

#undef LOCTEXT_NAMESPACE
