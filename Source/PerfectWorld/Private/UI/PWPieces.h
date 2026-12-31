#pragma once

#include "CoreMinimal.h"
#include "Styling/SlateColor.h"
#include "Styling/SlateTypes.h"
#include "Widgets/DeclarativeSyntaxSupport.h"
#include "Widgets/Input/SButton.h"
#include "Widgets/Layout/SBorder.h"
#include "Widgets/Layout/SBox.h"
#include "Widgets/SLeafWidget.h"

/** The drawn pieces of the renewed look (Docs/UI/RENEWED_SCREENS.md): plates, pictures, icons, rank diamonds, steps, key hints. */

/** A border for the cut-corner frame brushes. Same as SBorder, but it draws the finer picture when the interface is scaled up. */
class SPWPlate : public SBorder
{
public:
    void Construct(const FArguments& InArgs) { SBorder::Construct(InArgs); }
    virtual int32 OnPaint(const FPaintArgs& Args, const FGeometry& Geometry, const FSlateRect& Culling, FSlateWindowElementList& Elements,
                          int32 Layer, const FWidgetStyle& WidgetStyle, bool bParentEnabled) const override;
};

/** A button whose content draws its own focus state, without the engine's blue rectangle on top of it. Made with PW_ASSIGN_BUTTON. */
class SPWOwnFocusButton : public SButton
{
public:
    virtual const FSlateBrush* GetFocusBrush() const override { return nullptr; }
};
/** SAssignNew for it. Its type name stays "SButton", by which tests and tools find the buttons of a page. */
#define PW_ASSIGN_BUTTON(ExposeAs) \
    MakeTDecl<SPWOwnFocusButton>("SButton", __FILE__, __LINE__, RequiredArgs::MakeRequiredArgs()).Expose(ExposeAs) <<= SPWOwnFocusButton::FArguments()

/**
 * A box two units wider than the words in it. A wrapping text given exactly the width it asked for can break its line at a
 * fractional interface scale (seen at 1280x720: "Week planner", "Back to title"), so button labels stand in this.
 */
class SPWLabelRoom final : public SBox
{
public:
    void Construct(const FArguments& InArgs) { SBox::Construct(InArgs); }
    virtual FVector2D ComputeDesiredSize(float Scale) const override { return SBox::ComputeDesiredSize(Scale) + FVector2D(2.0, 0.0); }
};

/** A picture of PWUI::Picture at a chosen size in Slate units. Decorative: no hits, no focus, not in the reading order. */
class SPWPicture final : public SLeafWidget
{
public:
    SLATE_BEGIN_ARGS(SPWPicture) : _Size(FVector2D(32.0, 32.0)), _Tint(FSlateColor(FLinearColor::White)), _FlipX(false), _FlipY(false) { _Visibility = EVisibility::HitTestInvisible; }
        SLATE_ATTRIBUTE(FName, Path)
        SLATE_ATTRIBUTE(FVector2D, Size)
        SLATE_ATTRIBUTE(FSlateColor, Tint)
        SLATE_ARGUMENT(bool, FlipX)
        SLATE_ARGUMENT(bool, FlipY)
    SLATE_END_ARGS()

    void Construct(const FArguments& InArgs);
    virtual FVector2D ComputeDesiredSize(float) const override { return Size.Get(); }
    virtual int32 OnPaint(const FPaintArgs& Args, const FGeometry& Geometry, const FSlateRect& Culling, FSlateWindowElementList& Elements,
                          int32 Layer, const FWidgetStyle& WidgetStyle, bool bParentEnabled) const override;

private:
    TAttribute<FName> Path;
    TAttribute<FVector2D> Size;
    TAttribute<FSlateColor> Tint;
    bool bFlipX = false, bFlipY = false;
};

/** The key or controller button that does the same as the control it sits in. Follows the device used last. Decorative. */
class SPWKeyHint final : public SLeafWidget
{
public:
    SLATE_BEGIN_ARGS(SPWKeyHint) { _Visibility = EVisibility::HitTestInvisible; }
        SLATE_ARGUMENT(FText, Key)
        SLATE_ARGUMENT(FText, Pad)
    SLATE_END_ARGS()

    void Construct(const FArguments& InArgs);
    virtual FVector2D ComputeDesiredSize(float) const override;
    virtual int32 OnPaint(const FPaintArgs& Args, const FGeometry& Geometry, const FSlateRect& Culling, FSlateWindowElementList& Elements,
                          int32 Layer, const FWidgetStyle& WidgetStyle, bool bParentEnabled) const override;

private:
    FText Shown() const;
    FText Key, Pad;
    mutable FSlateBrush Edge;
};

namespace PWUI
{
/** An icon of Tools/Art/ui/screens.py by name: "appearance", "family", "cognition", "tick" and so on. */
TSharedRef<SWidget> MakeIcon(FName Name, float Size, const TAttribute<FSlateColor>& Tint);

/** Brass ornament in the four corners of whatever it is laid over. */
TSharedRef<SWidget> MakeCornerWork(const TAttribute<float>& Size, float Inset = 18.0f);

/** What a turned square says. Every one also carries a number or a tick, so colour is never the only sign. */
enum class EDiamond : uint8 { Off, OffHere, Owned, Proposed, StepAhead, StepHere, StepDone };

/** A rank or step mark with its number. Not interactive. */
TSharedRef<SWidget> MakeDiamond(const TAttribute<EDiamond>& State, const TAttribute<FText>& Label, float Size = 52.0f);
/** The same as a real button, with hover, pressed and focus looks. */
TSharedRef<SWidget> MakeDiamondButton(const TAttribute<EDiamond>& State, const TAttribute<FText>& Label, FOnClicked OnClicked,
                                      const TAttribute<bool>& bEnabled = true, float Size = 52.0f);
/** A small counter mark, filled or empty. */
TSharedRef<SWidget> MakePip(const TAttribute<bool>& bOn, float Size = 32.0f);
/** The small brass square between words of a menu. */
TSharedRef<SWidget> MakeMark();

/**
 * The path of numbered steps across the top of a long form. Each step is a button; the current one is Current. A step already
 * passed carries a tick only if IsComplete says so; otherwise it keeps its number and its name is marked.
 */
TSharedRef<SWidget> MakeStepPath(const TArray<FText>& Names, const TAttribute<int32>& Current, TFunction<void(int32)> OnStep,
                                 const TAttribute<bool>& bNumbersOnly = false, TFunction<bool(int32)> IsComplete = nullptr);
} // namespace PWUI
