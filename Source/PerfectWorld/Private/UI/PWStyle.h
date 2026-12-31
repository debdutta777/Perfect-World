#pragma once

#include "CoreMinimal.h"
#include "Fonts/SlateFontInfo.h"
#include "Styling/SlateBrush.h"
#include "Styling/SlateTypes.h"

namespace PWUI
{
namespace Spacing
{
inline constexpr float XSmall = 4.0f;
inline constexpr float Small = 8.0f;
inline constexpr float Compact = 12.0f;
inline constexpr float Medium = 16.0f;
inline constexpr float Large = 24.0f;
inline constexpr float XLarge = 32.0f;
inline constexpr float Huge = 48.0f;
inline constexpr float Massive = 64.0f;
}
FLinearColor Srgb(uint8 R, uint8 G, uint8 B, uint8 A = 255);

/** Heading is the serif of page and card headings (Tiro Bangla); the others are weights of Hind Siliguri. */
enum class EFontWeight : uint8 { Regular, Medium, SemiBold, Bold, Heading };
enum class ETextRole : uint8 { Title, PageHeading, SectionHeading, Section = SectionHeading, Body, Control, Meta };

FSlateFontInfo Font(int32 Size, EFontWeight Weight = EFontWeight::Regular);
FSlateFontInfo Font(int32 Size, bool bBold);
FSlateFontInfo Font(ETextRole Role);
/** A size given in pixels at 1920x1080, as the design pictures state it (Slate counts in points: 4 pixels are 3 points). */
FSlateFontInfo FontPx(float Pixels, EFontWeight Weight = EFontWeight::Regular);

/** One picture stored in several sizes; the one drawn is the smallest that covers the screen pixels, so nothing is stretched. */
struct FPicture
{
    TArray<FSlateBrush> Sizes;
    const FSlateBrush* ForHeight(float ScreenPixels) const;
};
/** Path is relative to Content/UIResources without the size and ending, for example "Look/icon_family". Empty when missing. */
const FPicture& Picture(FName Path);

struct FStyle
{
    FLinearColor Background, Panel, Raised, Divider;
    FLinearColor TextPrimary, TextSecondary, Accent, OnAccent, Focus, Success, Error, TextMuted;
    FLinearColor Good, Warn, Danger;
    /** Teal marks what is selected or proposed; brass (Accent) marks what is owned and the main action. */
    FLinearColor Teal, TealBright, AccentBright;

    FSlateBrush BrushPanel, BrushInset, BrushDialog, BrushShadow;
    FSlateBrush BrushCard, BrushCardHover, BrushCardPressed, BrushCardSelected, BrushCardSelectedHover, BrushCardDisabled;
    /** The edges of a card without its fill, for drawing over a picture. */
    FSlateBrush BrushEdge, BrushEdgeHover, BrushEdgeSelected;
    FSlateBrush BrushTextRow, BrushTextRowHover, BrushTextRowPressed, BrushFocusRing;
    FSlateBrush BrushPrimary, BrushPrimaryHover, BrushPrimaryPressed;
    FSlateBrush BrushSecondary, BrushSecondaryHover, BrushSecondaryPressed, BrushDisabled;
    FSlateBrush BrushTrack, BrushFillAccent, BrushFillGood, BrushFillDanger, BrushPipOff, BrushPipOn;
    FSlateBrush BrushRule, BrushAccentRule, BrushScrim, BrushSideShade, BrushToast;

    FButtonStyle NoButton;
    FSliderStyle Slider;
    FEditableTextBoxStyle TextBox;
    FScrollBarStyle ScrollBar;
    TSharedPtr<const FCompositeFont> CompositeFont;
    TSharedPtr<const FCompositeFont> HeadingFont;

    /** The two-pixels-per-unit picture of a frame brush, for a scaled-up interface; null for any other brush. */
    const FSlateBrush* FineFrame(const FSlateBrush& Frame) const { return FineFrames.Find(Frame.GetResourceName()); }

    static const FStyle& Get();
private:
    FStyle();
    TMap<FName, FSlateBrush> FineFrames;
};
} // namespace PWUI
