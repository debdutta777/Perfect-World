#include "UI/PWPieces.h"

#include "Brushes/SlateRoundedBoxBrush.h"
#include "Engine/Engine.h"
#include "Fonts/FontMeasure.h"
#include "Framework/Application/SlateApplication.h"
#include "GameFramework/InputDeviceSubsystem.h"
#include "GameFramework/InputSettings.h"
#include "Rendering/DrawElements.h"
#include "UI/PWStyle.h"
#include "UI/PWWidgets.h"
#include "Widgets/Images/SImage.h"
#include "Widgets/Input/SButton.h"
#include "Widgets/Layout/SBox.h"
#include "Widgets/SBoxPanel.h"
#include "Widgets/SOverlay.h"
#include "Widgets/Text/STextBlock.h"

#define LOCTEXT_NAMESPACE "PWPieces"

namespace
{
constexpr float PcFineScale = 1.05f;  // above this many screen pixels per unit the one-pixel frame would be stretched
constexpr float PcKeyPadX = 8.0f;
constexpr float PcKeyPadY = 1.0f;

/** Nine-slice of a picture with two pixels per unit. Slate's own box counts margins in picture pixels, so it cannot do this. */
void PcPaintFine(FSlateWindowElementList& Elements, const int32 Layer, const FGeometry& Geometry, const FSlateBrush& Brush,
                 const FLinearColor& Tint, const ESlateDrawEffect Effects)
{
    const FSlateResourceHandle& Handle = Brush.GetRenderingResource();
    if (!Handle.IsValid()) return;
    const FVector2f Size(Geometry.GetLocalSize());
    const FVector2f Units(Brush.GetImageSize());
    const float M = Brush.GetMargin().Left;
    const float X = FMath::Min(M * Units.X, Size.X * 0.5f), Y = FMath::Min(M * Units.Y, Size.Y * 0.5f);
    const float Xs[4] = {0.0f, X, Size.X - X, Size.X}, Ys[4] = {0.0f, Y, Size.Y - Y, Size.Y}, Uv[4] = {0.0f, M, 1.0f - M, 1.0f};
    const FSlateRenderTransform& Transform = Geometry.GetAccumulatedRenderTransform();
    const FColor Colour = Tint.ToFColor(true);
    TArray<FSlateVertex> Vertices;
    TArray<SlateIndex> Indices;
    Vertices.Reserve(16);
    Indices.Reserve(54);
    for (int32 Row = 0; Row < 4; ++Row)
        for (int32 Column = 0; Column < 4; ++Column)
            Vertices.Add(FSlateVertex::Make<ESlateVertexRounding::Enabled>(Transform, FVector2f(Xs[Column], Ys[Row]), FVector2f(Uv[Column], Uv[Row]), Colour));
    for (int32 Row = 0; Row < 3; ++Row)
        for (int32 Column = 0; Column < 3; ++Column)
        {
            const SlateIndex A = static_cast<SlateIndex>(Row * 4 + Column);
            for (const int32 Offset : {0, 1, 4, 4, 1, 5}) Indices.Add(static_cast<SlateIndex>(A + Offset));
        }
    FSlateDrawElement::MakeCustomVerts(Elements, Layer, Handle, Vertices, Indices, nullptr, 0, 0, Effects);
}

FName PcDiamondPicture(const PWUI::EDiamond State)
{
    switch (State)
    {
    case PWUI::EDiamond::OffHere: return FName(TEXT("Look/diamond_off_here"));
    case PWUI::EDiamond::Owned: return FName(TEXT("Look/diamond_owned"));
    case PWUI::EDiamond::Proposed: return FName(TEXT("Look/diamond_proposed"));
    case PWUI::EDiamond::StepAhead: return FName(TEXT("Look/diamond_step_ahead"));
    case PWUI::EDiamond::StepHere: return FName(TEXT("Look/diamond_step_here"));
    case PWUI::EDiamond::StepDone: return FName(TEXT("Look/diamond_step_done"));
    default: return FName(TEXT("Look/diamond_off"));
    }
}

FLinearColor PcDiamondInk(const PWUI::EDiamond State)
{
    const PWUI::FStyle& Style = PWUI::FStyle::Get();
    switch (State)
    {
    case PWUI::EDiamond::Owned:
    case PWUI::EDiamond::Proposed: return Style.OnAccent;
    case PWUI::EDiamond::StepHere:
    case PWUI::EDiamond::StepDone: return FLinearColor::White;
    case PWUI::EDiamond::StepAhead: return Style.TextMuted;
    default: return Style.TextSecondary;
    }
}

bool PcPadUsedLast()
{
    const UInputDeviceSubsystem* Devices = GEngine != nullptr ? UInputDeviceSubsystem::Get() : nullptr;
    return Devices != nullptr && Devices->GetMostRecentlyUsedHardwareDevice(FPlatformUserId::CreateFromInternalId(0)).PrimaryDeviceType
        == EHardwareDevicePrimaryType::Gamepad;
}
} // namespace

int32 SPWPlate::OnPaint(const FPaintArgs& Args, const FGeometry& Geometry, const FSlateRect& Culling, FSlateWindowElementList& Elements,
                        const int32 Layer, const FWidgetStyle& WidgetStyle, const bool bParentEnabled) const
{
    const FSlateBrush* Brush = GetBorderImage();
    const FSlateBrush* Fine = Brush != nullptr && Geometry.Scale > PcFineScale ? PWUI::FStyle::Get().FineFrame(*Brush) : nullptr;
    if (Fine == nullptr) return SBorder::OnPaint(Args, Geometry, Culling, Elements, Layer, WidgetStyle, bParentEnabled);
    const bool bEnabled = ShouldBeEnabled(bParentEnabled);
    PcPaintFine(Elements, Layer, Geometry, *Fine,
                WidgetStyle.GetColorAndOpacityTint() * GetBorderBackgroundColor().GetColor(WidgetStyle),
                GetShowDisabledEffect() && !bEnabled ? ESlateDrawEffect::DisabledEffect : ESlateDrawEffect::None);
    return SCompoundWidget::OnPaint(Args, Geometry, Culling, Elements, Layer, WidgetStyle, bEnabled);
}

void SPWPicture::Construct(const FArguments& InArgs)
{
    Path = InArgs._Path;
    Size = InArgs._Size;
    Tint = InArgs._Tint;
    bFlipX = InArgs._FlipX;
    bFlipY = InArgs._FlipY;
#if WITH_ACCESSIBILITY
    SetAccessibleBehavior(EAccessibleBehavior::NotAccessible);
#endif
}

int32 SPWPicture::OnPaint(const FPaintArgs&, const FGeometry& Geometry, const FSlateRect&, FSlateWindowElementList& Elements,
                          const int32 Layer, const FWidgetStyle& WidgetStyle, bool) const
{
    const FVector2f Local(Geometry.GetLocalSize());
    const FSlateBrush* Brush = PWUI::Picture(Path.Get()).ForHeight(Local.Y * Geometry.Scale);
    if (Brush == nullptr || Local.X < 1.0f || Local.Y < 1.0f) return Layer;
    const FLinearColor Colour = Tint.Get().GetColor(WidgetStyle) * WidgetStyle.GetColorAndOpacityTint();
    // A mirrored picture is drawn with a mirroring transform about its middle, not from a second file.
    const FGeometry Drawn = bFlipX || bFlipY
        ? Geometry.MakeChild(FSlateRenderTransform(FScale2f(bFlipX ? -1.0f : 1.0f, bFlipY ? -1.0f : 1.0f)), FVector2f(0.5f, 0.5f)) : Geometry;
    FSlateDrawElement::MakeBox(Elements, Layer, Drawn.ToPaintGeometry(), Brush, ESlateDrawEffect::None, Colour);
    return Layer;
}

void SPWKeyHint::Construct(const FArguments& InArgs)
{
    Key = InArgs._Key;
    Pad = InArgs._Pad;
    Edge = FSlateRoundedBoxBrush(FLinearColor::Transparent, 5.0f, FLinearColor::White, 1.5f);
#if WITH_ACCESSIBILITY
    SetAccessibleBehavior(EAccessibleBehavior::NotAccessible);
#endif
}

FText SPWKeyHint::Shown() const { return !Pad.IsEmpty() && PcPadUsedLast() ? Pad : Key; }

FVector2D SPWKeyHint::ComputeDesiredSize(float) const
{
    const FVector2f Text(FSlateApplication::Get().GetRenderer()->GetFontMeasureService()->Measure(Shown(), PWUI::FontPx(14.0f, PWUI::EFontWeight::SemiBold)));
    return FVector2D(FMath::Max(Text.X, 12.0f) + 2.0f * PcKeyPadX, Text.Y + 2.0f * PcKeyPadY);
}

int32 SPWKeyHint::OnPaint(const FPaintArgs&, const FGeometry& Geometry, const FSlateRect&, FSlateWindowElementList& Elements,
                          const int32 Layer, const FWidgetStyle& WidgetStyle, bool) const
{
    const FLinearColor Colour = (WidgetStyle.GetForegroundColor() * WidgetStyle.GetColorAndOpacityTint()).CopyWithNewOpacity(0.75f * WidgetStyle.GetColorAndOpacityTint().A);
    // The tint of a rounded box colours its fill only; the outline takes its colour from the brush, which is copied when drawn.
    Edge.OutlineSettings.Color = FSlateColor(Colour);
    FSlateDrawElement::MakeBox(Elements, Layer, Geometry.ToPaintGeometry(), &Edge, ESlateDrawEffect::None, FLinearColor::Transparent);
    const FSlateFontInfo Font = PWUI::FontPx(14.0f, PWUI::EFontWeight::SemiBold);
    const FText Text = Shown();
    const FVector2f Size(FSlateApplication::Get().GetRenderer()->GetFontMeasureService()->Measure(Text, Font));
    const FVector2f At = (FVector2f(Geometry.GetLocalSize()) - Size) * 0.5f;
    FSlateDrawElement::MakeText(Elements, Layer + 1, Geometry.ToPaintGeometry(Size, FSlateLayoutTransform(At)), Text, Font, ESlateDrawEffect::None, Colour);
    return Layer + 1;
}

namespace PWUI
{
TSharedRef<SWidget> MakeIcon(const FName Name, const float Size, const TAttribute<FSlateColor>& Tint)
{
    return SNew(SPWPicture).Path(FName(*(TEXT("Look/icon_") + Name.ToString()))).Size(FVector2D(Size, Size)).Tint(Tint);
}

TSharedRef<SWidget> MakeCornerWork(const TAttribute<float>& Size, const float Inset)
{
    const TSharedRef<SOverlay> Corners = SNew(SOverlay).Visibility(EVisibility::HitTestInvisible);
    for (int32 Index = 0; Index < 4; ++Index)
    {
        const bool bRight = (Index & 1) != 0, bBottom = (Index & 2) != 0;
        Corners->AddSlot().HAlign(bRight ? HAlign_Right : HAlign_Left).VAlign(bBottom ? VAlign_Bottom : VAlign_Top).Padding(Inset)
        [SNew(SPWPicture).Path(FName(TEXT("Look/corner"))).FlipX(bRight).FlipY(bBottom)
            .Size_Lambda([Size]() { const double S = Size.Get(); return FVector2D(S, S); })];
    }
    return Corners;
}

TSharedRef<SWidget> MakeDiamond(const TAttribute<EDiamond>& State, const TAttribute<FText>& Label, const float Size)
{
    return SNew(SOverlay)
        + SOverlay::Slot().HAlign(HAlign_Center).VAlign(VAlign_Center)
        [SNew(SPWPicture).Size(FVector2D(Size, Size)).Path_Lambda([State]() { return PcDiamondPicture(State.Get()); })]
        + SOverlay::Slot().HAlign(HAlign_Center).VAlign(VAlign_Center)
        [SNew(STextBlock).Text(Label).Font(FontPx(Size * 0.31f, EFontWeight::Bold))
            .ColorAndOpacity_Lambda([State]() { return FSlateColor(PcDiamondInk(State.Get())); })];
}

TSharedRef<SWidget> MakeDiamondButton(const TAttribute<EDiamond>& State, const TAttribute<FText>& Label, FOnClicked OnClicked,
                                      const TAttribute<bool>& bEnabled, const float Size)
{
    const TSharedRef<TWeakPtr<SButton>> Handle = MakeShared<TWeakPtr<SButton>>();
    const float RingSize = Size * 60.0f / 52.0f;
    TSharedPtr<SButton> Button;
    PW_ASSIGN_BUTTON(Button).ButtonStyle(&FStyle::Get().NoButton).ContentPadding(FMargin(0.0f)).OnClicked(OnClicked).IsEnabled(bEnabled)
    [SNew(SBox).WidthOverride(RingSize).HeightOverride(RingSize)
        [SNew(SOverlay)
            + SOverlay::Slot().HAlign(HAlign_Center).VAlign(VAlign_Center)[MakeDiamond(State, Label, Size)]
            + SOverlay::Slot()
            [SNew(SPWPicture).Path(FName(TEXT("Look/diamond_ring"))).Size(FVector2D(RingSize, RingSize))
                .Tint_Lambda([Handle]()
                {
                    // Focus is the full ivory ring; the pointer shows the same ring in brass, softer until pressed.
                    const TSharedPtr<SButton> Pinned = Handle->Pin();
                    if (!Pinned.IsValid()) return FSlateColor(FLinearColor::Transparent);
                    if (Pinned->HasKeyboardFocus()) return FSlateColor(FLinearColor::White);
                    const FLinearColor Brass = FStyle::Get().AccentBright;
                    return FSlateColor(Brass.CopyWithNewOpacity(Pinned->IsPressed() ? 1.0f : Pinned->IsHovered() ? 0.7f : 0.0f));
                })]]];
    *Handle = Button;
    return Button.ToSharedRef();
}

TSharedRef<SWidget> MakePip(const TAttribute<bool>& bOn, const float Size)
{
    return SNew(SPWPicture).Size(FVector2D(Size, Size))
        .Path_Lambda([bOn]() { return bOn.Get() ? FName(TEXT("Look/diamond_pip_on")) : FName(TEXT("Look/diamond_pip_off")); });
}

TSharedRef<SWidget> MakeMark() { return SNew(SPWPicture).Path(FName(TEXT("Look/diamond_mark"))).Size(FVector2D(12.0, 12.0)); }

TSharedRef<SWidget> MakeStepPath(const TArray<FText>& Names, const TAttribute<int32>& Current, TFunction<void(int32)> OnStep,
                                 const TAttribute<bool>& bNumbersOnly, TFunction<bool(int32)> IsComplete)
{
    const TSharedRef<SHorizontalBox> Row = SNew(SHorizontalBox);
    const auto Done = [Current, IsComplete](const int32 Step) { return Step < Current.Get() && (!IsComplete || IsComplete(Step)); };
    const auto Open = [Current, IsComplete](const int32 Step) { return Step < Current.Get() && IsComplete && !IsComplete(Step); };
    for (int32 Step = 0; Step < Names.Num(); ++Step)
    {
        const TAttribute<EDiamond> State = TAttribute<EDiamond>::CreateLambda([Current, Step, Done, Open]()
        {
            return Step == Current.Get() ? EDiamond::StepHere : Done(Step) ? EDiamond::StepDone : Open(Step) ? EDiamond::OffHere : EDiamond::StepAhead;
        });
        const FText Name = Names[Step];
        const TSharedRef<SWidget> Content = SNew(SHorizontalBox)
            + SHorizontalBox::Slot().AutoWidth().VAlign(VAlign_Center)
            [SNew(SOverlay)
                + SOverlay::Slot()
                [MakeDiamond(State, TAttribute<FText>::CreateLambda([Step, Done]()
                    { return Done(Step) ? FText::GetEmpty() : FText::AsNumber(Step + 1); }), 48.0f)]
                + SOverlay::Slot().HAlign(HAlign_Center).VAlign(VAlign_Center)
                [SNew(SPWPicture).Path(FName(TEXT("Look/icon_tick"))).Size(FVector2D(22.0, 22.0))
                    .Tint_Lambda([Step, Done]() { return FSlateColor(FStyle::Get().TextPrimary.CopyWithNewOpacity(Done(Step) ? 1.0f : 0.0f)); })]]
            + SHorizontalBox::Slot().AutoWidth().VAlign(VAlign_Center).Padding(12.0f, 0.0f, 4.0f, 0.0f)
            [SNew(STextBlock).Text(Name)
                .Visibility_Lambda([Current, bNumbersOnly, Step]() { return bNumbersOnly.Get(false) && Step != Current.Get() ? EVisibility::Collapsed : EVisibility::HitTestInvisible; })
                .Font_Lambda([Current, Step]() { return FontPx(18.0f, Step == Current.Get() ? EFontWeight::SemiBold : EFontWeight::Medium); })
                .ColorAndOpacity_Lambda([Current, Step, Open]() { return FSlateColor(Open(Step) ? FStyle::Get().Danger : Step > Current.Get() ? FStyle::Get().TextMuted : FStyle::Get().TextPrimary); })];
        const TSharedRef<SWidget> Button = MakeContentButton(Content, EButtonKind::Word,
            FOnClicked::CreateLambda([OnStep, Step]() { if (OnStep) OnStep(Step); return FReply::Handled(); }), false, true, FMargin(6.0f, 0.0f));
#if WITH_ACCESSIBILITY
        Button->SetAccessibleBehavior(EAccessibleBehavior::Custom, TAttribute<FText>::CreateLambda([Current, Step, Name, Done, Open]()
        {
            const FText Status = Step == Current.Get() ? LOCTEXT("StepCurrent", "Current") : Done(Step) ? LOCTEXT("StepComplete", "Complete")
                : Open(Step) ? LOCTEXT("StepOpen", "Needs attention") : LOCTEXT("StepAhead", "Not yet visited");
            return FText::Format(LOCTEXT("AccessibleStep", "Step {0}: {1}, {2}"), FText::AsNumber(Step + 1), Name, Status);
        }));
#endif
        Row->AddSlot().AutoWidth().VAlign(VAlign_Center)[Button];
        if (Step + 1 < Names.Num())
            Row->AddSlot().AutoWidth().VAlign(VAlign_Center).Padding(6.0f, 0.0f)
            [SNew(SBox).WidthOverride_Lambda([bNumbersOnly]() { return bNumbersOnly.Get(false) ? 20.0f : 40.0f; }).HeightOverride(1.5f).Visibility(EVisibility::HitTestInvisible)
                [SNew(SImage).Image(&FStyle::Get().BrushAccentRule)
                    .ColorAndOpacity_Lambda([Current, Step]() { return FSlateColor(FLinearColor(1.0f, 1.0f, 1.0f, Step < Current.Get() ? 1.0f : 0.28f)); })]];
    }
    return Row;
}
} // namespace PWUI

#undef LOCTEXT_NAMESPACE
