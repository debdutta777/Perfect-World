#include "UI/PWStyle.h"

#include "Brushes/SlateColorBrush.h"
#include "Brushes/SlateNoResource.h"
#include "Brushes/SlateRoundedBoxBrush.h"
#include "Fonts/CompositeFont.h"
#include "Misc/Paths.h"
#include "Styling/CoreStyle.h"

namespace PWUI
{
namespace
{
FSlateBrush Box(const FLinearColor& Fill, float Radius, const FLinearColor& Edge = FLinearColor::Transparent,
                float EdgeWidth = 0.0f)
{
    FSlateBrush Brush = FSlateRoundedBoxBrush(Fill, Radius);
    if (EdgeWidth > 0.0f)
        Brush.OutlineSettings = FSlateBrushOutlineSettings(Radius, FSlateColor(Edge), EdgeWidth);
    return Brush;
}

/** A picture read straight from a file under Content/UIResources (that folder is staged, so this works in a packaged game). */
struct FPwFileBrush : public FSlateBrush
{
    FPwFileBrush(const FString& Path, ESlateBrushDrawType::Type Draw, const FMargin& InMargin, const FVector2f& Size)
        : FSlateBrush(Draw, FName(*Path), InMargin, ESlateBrushTileType::NoTile, ESlateBrushImageType::FullColor, Size,
                      FLinearColor::White, nullptr, true)
    {
    }
};

FString PwResource(const FString& Name) { return FPaths::ProjectContentDir() / TEXT("UIResources") / Name; }

const TCHAR* WeightName(EFontWeight Weight)
{
    switch (Weight)
    {
    case EFontWeight::Medium: return TEXT("Medium");
    case EFontWeight::SemiBold: return TEXT("SemiBold");
    case EFontWeight::Bold: return TEXT("Bold");
    case EFontWeight::Heading: return TEXT("Heading");
    default: return TEXT("Regular");
    }
}

/** Neither lettering has arrows, ticks or dots, so those come from the engine's own fallback font, which every build carries. */
void AddMarks(FCompositeFont& Font)
{
    const FString Path = FPaths::EngineContentDir() / TEXT("Slate/Fonts/DroidSansFallback.ttf");
    if (!FPaths::FileExists(Path)) return;
    FCompositeSubFont Marks;
    Marks.Typeface.Fonts.Emplace(FName(TEXT("Regular")), Path, EFontHinting::Default, EFontLoadingPolicy::LazyLoad);
    Marks.CharacterRanges.Add(FInt32Range(FInt32Range::BoundsType::Inclusive(0x2190), FInt32Range::BoundsType::Inclusive(0x21FF)));
    Marks.CharacterRanges.Add(FInt32Range(FInt32Range::BoundsType::Inclusive(0x2500), FInt32Range::BoundsType::Inclusive(0x27BF)));
    Font.SubTypefaces.Add(MoveTemp(Marks));
}

TSharedPtr<const FCompositeFont> MakeHindSiliguriFont()
{
    const FString Directory = FPaths::ProjectContentDir() / TEXT("UIResources/Fonts/HindSiliguri");
    const TCHAR* Weights[] = {TEXT("Regular"), TEXT("Medium"), TEXT("SemiBold"), TEXT("Bold")};
    TArray<FTypefaceEntry> Entries;
    for (const TCHAR* Weight : Weights)
    {
        const FString Path = Directory / FString::Printf(TEXT("HindSiliguri-%s.ttf"), Weight);
        if (!FPaths::FileExists(Path))
        {
            UE_LOG(LogTemp, Warning, TEXT("PWUI: Hind Siliguri missing at %s; using engine fallback."), *Path);
            return nullptr;
        }
        Entries.Emplace(FName(Weight), Path, EFontHinting::Default, EFontLoadingPolicy::LazyLoad);
    }
    TSharedPtr<FCompositeFont> Composite = MakeShared<FCompositeFont>();
    Composite->DefaultTypeface.Fonts = MoveTemp(Entries);
    AddMarks(*Composite);
    return Composite;
}

/** Tiro Bangla for headings; a letter it does not have comes from Hind Siliguri. */
TSharedPtr<const FCompositeFont> MakeHeadingFont()
{
    const FString Path = PwResource(TEXT("Fonts/TiroBangla/TiroBangla-Regular.ttf"));
    const FString Fallback = PwResource(TEXT("Fonts/HindSiliguri/HindSiliguri-Regular.ttf"));
    if (!FPaths::FileExists(Path) || !FPaths::FileExists(Fallback))
    {
        UE_LOG(LogTemp, Warning, TEXT("PWUI: Tiro Bangla missing at %s; headings use Hind Siliguri."), *Path);
        return nullptr;
    }
    TSharedPtr<FCompositeFont> Composite = MakeShared<FCompositeFont>();
    Composite->DefaultTypeface.Fonts.Emplace(FName(TEXT("Heading")), Path, EFontHinting::Default, EFontLoadingPolicy::LazyLoad);
    Composite->FallbackTypeface.Typeface.Fonts.Emplace(FName(TEXT("Heading")), Fallback, EFontHinting::Default, EFontLoadingPolicy::LazyLoad);
    AddMarks(*Composite);
    return Composite;
}

FSlateFontInfo PwMakeFont(const FStyle& Style, const float Points, const EFontWeight Weight)
{
    if (Weight == EFontWeight::Heading && Style.HeadingFont.IsValid())
        return FSlateFontInfo(Style.HeadingFont, Points, FName(WeightName(Weight)));
    const EFontWeight Plain = Weight == EFontWeight::Heading ? EFontWeight::SemiBold : Weight;
    if (Style.CompositeFont.IsValid()) return FSlateFontInfo(Style.CompositeFont, Points, FName(WeightName(Plain)));
    const bool bHeavy = Plain == EFontWeight::SemiBold || Plain == EFontWeight::Bold;
    return FCoreStyle::GetDefaultFontStyle(bHeavy ? "Bold" : "Regular", Points);
}
} // namespace

FLinearColor Srgb(uint8 R, uint8 G, uint8 B, uint8 A)
{
    return FLinearColor::FromSRGBColor(FColor(R, G, B, A));
}

FSlateFontInfo Font(int32 Size, EFontWeight Weight)
{
    return PwMakeFont(FStyle::Get(), static_cast<float>(Size), Weight);
}

FSlateFontInfo FontPx(const float Pixels, const EFontWeight Weight)
{
    return PwMakeFont(FStyle::Get(), Pixels * 0.75f, Weight);
}

const FSlateBrush* FPicture::ForHeight(const float ScreenPixels) const
{
    for (const FSlateBrush& Brush : Sizes)
        if (Brush.GetImageSize().Y >= ScreenPixels * 0.98f) return &Brush;
    return Sizes.Num() > 0 ? &Sizes.Last() : nullptr;
}

const FPicture& Picture(const FName Path)
{
    static TMap<FName, TUniquePtr<FPicture>> Loaded;
    TUniquePtr<FPicture>& Entry = Loaded.FindOrAdd(Path);
    if (!Entry.IsValid())
    {
        Entry = MakeUnique<FPicture>();
        // The heights Tools/Art/ui/export_ui.py writes. Only the height matters here: the width follows the box it is drawn in.
        for (const int32 Height : {12, 24, 32, 48, 52, 60, 64, 88, 104, 120, 128, 156, 167, 168, 180, 192, 210, 233, 240, 250, 256, 300, 350, 375, 443, 466, 500, 540, 650, 886, 1080})
        {
            const FString File = PwResource(FString::Printf(TEXT("%s_%d.png"), *Path.ToString(), Height));
            if (FPaths::FileExists(File))
                Entry->Sizes.Add(FPwFileBrush(File, ESlateBrushDrawType::Image, FMargin(0.0f), FVector2f(static_cast<float>(Height))));
        }
        if (Entry->Sizes.IsEmpty()) UE_LOG(LogTemp, Warning, TEXT("PWUI: no picture named %s."), *Path.ToString());
    }
    return *Entry;
}

FSlateFontInfo Font(int32 Size, bool bBold)
{
    // Large bold text is always a heading here, and headings are serif.
    if (bBold && Size >= 26) return Font(Size, EFontWeight::Heading);
    return Font(Size, bBold ? EFontWeight::Bold : EFontWeight::Regular);
}

FSlateFontInfo Font(ETextRole Role)
{
    switch (Role)
    {
    case ETextRole::Title: return Font(60, EFontWeight::Heading);
    case ETextRole::PageHeading: return Font(32, EFontWeight::Heading);
    case ETextRole::SectionHeading: return Font(24, EFontWeight::Heading);
    case ETextRole::Control: return Font(18, EFontWeight::Medium);
    case ETextRole::Meta: return Font(15, EFontWeight::Medium);
    default: return Font(18, EFontWeight::Regular);
    }
}

const FStyle& FStyle::Get()
{
    static const FStyle Instance;
    return Instance;
}

FStyle::FStyle()
{
    CompositeFont = MakeHindSiliguriFont();
    HeadingFont = MakeHeadingFont();
    // The colours of Tools/Art/ui/screens.py.
    Background = Srgb(0x04, 0x17, 0x1B); Panel = Srgb(0x08, 0x27, 0x2E);
    Raised = Srgb(0x10, 0x3A, 0x41); Divider = Srgb(0x4B, 0x6A, 0x6A);
    TextPrimary = Srgb(0xF7, 0xEC, 0xD4); TextSecondary = Srgb(0xB9, 0xCB, 0xC6); TextMuted = Srgb(0x8B, 0xA5, 0xA2);
    Accent = Srgb(0xE0, 0xB5, 0x66); AccentBright = Srgb(0xFF, 0xE3, 0xA6); OnAccent = Srgb(0x1A, 0x14, 0x08);
    Teal = Srgb(0x53, 0xD9, 0xCA); TealBright = Srgb(0x8F, 0xF5, 0xE8);
    Focus = Srgb(0x9C, 0xDC, 0xDD);
    Success = Srgb(0x91, 0xD6, 0xAC); Error = Srgb(0xF4, 0x9C, 0x8C);
    Good = Success; Warn = Accent; Danger = Error;

    // A cut-corner frame: a nine-slice picture, or a plain rounded box when its file is missing. Cut + 4 units stay fixed.
    const auto Frame = [this](const TCHAR* Name, const float Cut, const FLinearColor& Fill, const FLinearColor& Edge) -> FSlateBrush
    {
        const FString Path = PwResource(FString::Printf(TEXT("Look/frame_%s_"), Name));
        if (!FPaths::FileExists(Path + TEXT("1x.png"))) return Box(Fill, 6.0f, Edge, 1.5f);
        const float Units = 2.0f * (Cut + 4.0f) + 24.0f;
        const FMargin Fixed((Cut + 4.0f) / Units);
        const FPwFileBrush Brush(Path + TEXT("1x.png"), ESlateBrushDrawType::Box, Fixed, FVector2f(Units));
        if (FPaths::FileExists(Path + TEXT("2x.png")))
            FineFrames.Add(Brush.GetResourceName(), FPwFileBrush(Path + TEXT("2x.png"), ESlateBrushDrawType::Box, Fixed, FVector2f(Units)));
        return Brush;
    };
    constexpr float ControlCut = 12.0f; // every control has the same cut, so one focus ring fits all of them
    BrushPanel = Frame(TEXT("panel"), 20.0f, Panel, Accent); BrushDialog = BrushPanel;
    BrushInset = Frame(TEXT("inset"), ControlCut, Background, Divider);
    BrushCard = Frame(TEXT("card"), ControlCut, Panel, Divider); BrushCardHover = Frame(TEXT("card_hover"), ControlCut, Raised, Accent);
    BrushCardPressed = Frame(TEXT("card_pressed"), ControlCut, Background, Accent);
    BrushCardSelected = Frame(TEXT("card_lit"), ControlCut, Raised, Teal);
    BrushCardSelectedHover = Frame(TEXT("card_lit_hover"), ControlCut, Raised, TealBright);
    BrushCardDisabled = Frame(TEXT("card_off"), ControlCut, Panel, Divider);
    BrushEdge = Frame(TEXT("edge"), ControlCut, FLinearColor::Transparent, Divider);
    BrushEdgeHover = Frame(TEXT("edge_hover"), ControlCut, FLinearColor::Transparent, Accent);
    BrushEdgeSelected = Frame(TEXT("edge_lit"), ControlCut, FLinearColor::Transparent, Teal);
    BrushTextRow = Box(FLinearColor::Transparent, 6.0f); BrushTextRowHover = Frame(TEXT("row"), ControlCut, Raised, Divider);
    BrushTextRowPressed = Frame(TEXT("row_pressed"), ControlCut, Panel, Accent);
    BrushFocusRing = Frame(TEXT("focus"), ControlCut, FLinearColor::Transparent, TextPrimary);
    BrushPrimary = Frame(TEXT("gold"), ControlCut, Accent, AccentBright);
    BrushPrimaryHover = Frame(TEXT("gold_hover"), ControlCut, AccentBright, AccentBright);
    BrushPrimaryPressed = Frame(TEXT("gold_pressed"), ControlCut, Accent, Accent);
    BrushSecondary = BrushCard; BrushSecondaryHover = BrushCardHover; BrushSecondaryPressed = BrushCardPressed; BrushDisabled = BrushCardDisabled;
    BrushToast = Frame(TEXT("panel"), 20.0f, Panel, Accent); // neutral: most notices are good news (saved, life begun)
    BrushTrack = Box(Background, 4.0f, Divider, 1.0f); BrushFillAccent = Box(Accent, 4.0f);
    BrushFillGood = Box(Success, 4.0f); BrushFillDanger = Box(Error, 4.0f); BrushPipOff = Box(Divider, 3.0f); BrushPipOn = Box(Accent, 3.0f);
    BrushRule = FSlateColorBrush(Srgb(0xE0, 0xB5, 0x66, 0x61)); BrushAccentRule = FSlateColorBrush(Accent);
    BrushScrim = FSlateColorBrush(Background.CopyWithNewOpacity(0.80f)); BrushSideShade = FSlateColorBrush(Background.CopyWithNewOpacity(0.92f));
    {
        const FString Shadow = PwResource(TEXT("Look/frame_shadow.png"));
        BrushShadow = FPaths::FileExists(Shadow) ? FSlateBrush(FPwFileBrush(Shadow, ESlateBrushDrawType::Box, FMargin(48.0f / 112.0f), FVector2f(112.0f)))
                                                 : Box(FLinearColor(0.0f, 0.0f, 0.0f, 0.3f), 20.0f);
    }

    NoButton = FButtonStyle().SetNormal(FSlateNoResource()).SetHovered(FSlateNoResource()).SetPressed(FSlateNoResource())
        .SetDisabled(FSlateNoResource()).SetNormalPadding(FMargin(0.0f)).SetPressedPadding(FMargin(0.0f));
    const auto Diamond = [](const TCHAR* Name, const float Size, const FLinearColor& Else) -> FSlateBrush
    {
        const FString Path = PwResource(FString::Printf(TEXT("Look/diamond_%s.png"), Name));
        if (!FPaths::FileExists(Path)) return FSlateRoundedBoxBrush(Else, Size * 0.5f, FVector2f(Size));
        return FPwFileBrush(Path, ESlateBrushDrawType::Image, FMargin(0.0f), FVector2f(Size));
    };
    Slider = FSliderStyle().SetNormalBarImage(BrushTrack).SetHoveredBarImage(BrushTrack).SetDisabledBarImage(BrushTrack)
        .SetNormalThumbImage(Diamond(TEXT("pip_on_32"), 28.0f, Accent)).SetHoveredThumbImage(Diamond(TEXT("pip_on_32"), 32.0f, AccentBright))
        .SetDisabledThumbImage(Diamond(TEXT("pip_off_32"), 28.0f, Divider)).SetBarThickness(6.0f);

    constexpr float FieldCut = 8.0f;
    TextBox = FCoreStyle::Get().GetWidgetStyle<FEditableTextBoxStyle>("NormalEditableTextBox");
    TextBox.SetBackgroundImageNormal(Frame(TEXT("field"), FieldCut, Background, Divider))
        .SetBackgroundImageHovered(Frame(TEXT("field_hover"), FieldCut, Background, Accent))
        .SetBackgroundImageFocused(Frame(TEXT("field_focus"), FieldCut, Background, TextPrimary))
        .SetBackgroundImageReadOnly(Frame(TEXT("card_off"), ControlCut, Panel, Divider))
        .SetPadding(FMargin(14.0f, 10.0f)).SetForegroundColor(FSlateColor(TextPrimary)).SetFocusedForegroundColor(FSlateColor(TextPrimary))
        .SetReadOnlyForegroundColor(FSlateColor(TextSecondary)).SetBackgroundColor(FSlateColor(FLinearColor::White))
        .SetFont(PwMakeFont(*this, 18.0f, EFontWeight::Regular));
    ScrollBar = FCoreStyle::Get().GetWidgetStyle<FScrollBarStyle>("Scrollbar");
    ScrollBar.SetNormalThumbImage(Box(Divider, 3.0f)).SetHoveredThumbImage(Box(Accent, 3.0f)).SetDraggedThumbImage(Box(AccentBright, 3.0f))
        .SetHorizontalBackgroundImage(Box(Background.CopyWithNewOpacity(0.6f), 3.0f))
        .SetVerticalBackgroundImage(Box(Background.CopyWithNewOpacity(0.6f), 3.0f)).SetThickness(7.0f);
}
} // namespace PWUI
