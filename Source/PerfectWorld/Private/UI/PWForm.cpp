#include "UI/PWForm.h"

#include "Internationalization/BreakIterator.h"
#include "UI/PWPieces.h"
#include "Widgets/Images/SImage.h"
#include "Widgets/Input/SEditableTextBox.h"
#include "Widgets/Layout/SBox.h"
#include "Widgets/SBoxPanel.h"
#include "Widgets/Text/STextBlock.h"

#define LOCTEXT_NAMESPACE "PWForm"

namespace PWUI
{
TSharedRef<STextBlock> MakePx(const TAttribute<FText>& Text, const float Pixels, const EFontWeight Weight, const FLinearColor& Colour, const bool bWrap)
{
    // The heading face asks for very open lines; closed up a little it stands as in the design.
    return SNew(STextBlock).Text(Text).Font(FontPx(Pixels, Weight)).ColorAndOpacity(FSlateColor(Colour))
        .LineHeightPercentage(Weight == EFontWeight::Heading ? 0.86f : 1.0f)
        .Margin(FMargin(0.0f, 0.0f, 0.0f, Weight == EFontWeight::Heading ? Pixels * 0.14f : 0.0f)) // room for the last line's descenders
        .TextShapingMethod(ETextShapingMethod::FullShaping).AutoWrapText(bWrap);
}

TSharedRef<SWidget> MakeFormButton(const TAttribute<FText>& Label, const EButtonKind Kind, FOnClicked OnClicked, const TAttribute<bool>& bEnabled,
                                   const float Height, const float Pixels, TSharedPtr<SWidget> Hint, const bool bHintFirst, const float MinWidth)
{
    const TSharedRef<SHorizontalBox> Row = SNew(SHorizontalBox);
    const auto AddHint = [&Row, &Hint](const FMargin& Padding) { if (Hint.IsValid()) Row->AddSlot().AutoWidth().VAlign(VAlign_Center).Padding(Padding)[Hint.ToSharedRef()]; };
    if (bHintFirst) AddHint(FMargin(0.0f, 0.0f, 14.0f, 0.0f));
    Row->AddSlot().AutoWidth().VAlign(VAlign_Center)
    [SNew(SPWLabelRoom)[SNew(STextBlock).Text(Label).Font(FontPx(Pixels, EFontWeight::SemiBold)).ColorAndOpacity(FSlateColor::UseForeground())]];
    if (!bHintFirst) AddHint(FMargin(14.0f, 0.0f, 0.0f, 0.0f));
    return MakeContentButton(SNew(SBox).HeightOverride(FMath::Max(1.0f, Height - 12.0f)).MinDesiredWidth(FMath::Max(0.0f, MinWidth - 40.0f)).HAlign(HAlign_Center).VAlign(VAlign_Center)[Row],
                             Kind, OnClicked, false, bEnabled, FMargin(MinWidth > 0.0f || Pixels > 16.0f ? 20.0f : 14.0f, 6.0f));
}

TSharedRef<SWidget> MakeShown(TSharedRef<SWidget> Content, const TAttribute<bool>& bShown)
{
    return SNew(SBox).Visibility_Lambda([bShown]() { return bShown.Get(true) ? EVisibility::SelfHitTestInvisible : EVisibility::Collapsed; })[Content];
}

TSharedRef<SWidget> MakeIconTile(const TAttribute<FName>& Icon, const float Tile, const float Size)
{
    const FName Fixed = Icon.IsBound() ? NAME_None : Icon.Get(NAME_None);
    const TSharedRef<SPWPicture> Picture = SNew(SPWPicture).Size(FVector2D(Size, Size)).Tint(FSlateColor(FStyle::Get().Accent))
        .Path_Lambda([Icon, Fixed]() { return FName(*(TEXT("Look/icon_") + (Fixed.IsNone() ? Icon.Get(NAME_None) : Fixed).ToString())); });
    return SNew(SBox).WidthOverride(Tile).HeightOverride(Tile).Visibility(EVisibility::HitTestInvisible)
        [SNew(SPWPlate).BorderImage(&FStyle::Get().BrushInset).Padding(0.0f).HAlign(HAlign_Center).VAlign(VAlign_Center)[Picture]];
}

TSharedRef<SWidget> MakeUprightRule()
{
    return SNew(SBox).WidthOverride(1.5f).Visibility(EVisibility::HitTestInvisible)[SNew(SImage).Image(&FStyle::Get().BrushRule)];
}

int32 CountCharacters(const FString& Text)
{
    int32 Count = 0;
    for (const TCHAR Unit : Text) if (Unit < 0xDC00 || Unit > 0xDFFF) ++Count; // the second half of a pair belongs to the first
    return Count;
}

FString LimitCharacters(const FString& Text, const int32 Max)
{
    int32 Count = 0, End = 0;
    for (; End < Text.Len(); ++End)
    {
        if (Text[End] >= 0xDC00 && Text[End] <= 0xDFFF) continue;
        if (++Count > Max) break;
    }
    if (End >= Text.Len()) return Text;
    const TSharedRef<IBreakIterator> Letters = FBreakIterator::CreateCharacterBoundaryIterator();
    Letters->SetString(Text);
    const int32 Boundary = Letters->MoveToCandidateBefore(End + 1);
    return Text.Left(Boundary > 0 ? Boundary : End);
}

FLimitedText MakeLimitedText(const FString& Initial, const FText& Hint, const int32 Max, const bool bAlwaysCount, TFunction<void(const FString&)> OnChanged)
{
    struct FState { FString Kept; int32 Count = 0; bool bFull = false; bool bRestoring = false; TWeakPtr<SEditableTextBox> Box; };
    const TSharedRef<FState> State = MakeShared<FState>();
    State->Kept = Initial;
    State->Count = CountCharacters(Initial);
    FLimitedText Made;
    SAssignNew(Made.Box, SEditableTextBox)
        .Style(&FStyle::Get().TextBox)
        .TextShapingMethod(ETextShapingMethod::FullShaping)
        .Text(FText::FromString(Initial))
        .HintText(Hint)
        .OnTextChanged_Lambda([State, Max, OnChanged = MoveTemp(OnChanged)](const FText& Fresh)
        {
            if (State->bRestoring) return;
            FString Value = Fresh.ToString();
            const bool bOver = CountCharacters(Value) > Max;
            if (bOver)
            {
                // At the limit one more letter changes nothing. A long paste keeps as much as fits.
                Value = State->Count >= Max ? State->Kept : LimitCharacters(Value, Max);
                if (const TSharedPtr<SEditableTextBox> Box = State->Box.Pin())
                {
                    TGuardValue<bool> Guard(State->bRestoring, true);
                    Box->SetText(FText::FromString(Value));
                }
            }
            State->bFull = bOver;
            State->Count = CountCharacters(Value);
            if (Value == State->Kept) return;
            State->Kept = Value;
            OnChanged(Value);
        });
    State->Box = Made.Box;
    Made.Note = SNew(SBox).HeightOverride(24.0f).HAlign(HAlign_Right).VAlign(VAlign_Center).Visibility(EVisibility::HitTestInvisible)
    [
        SNew(STextBlock).Font(FontPx(15.0f, EFontWeight::Medium)).TextShapingMethod(ETextShapingMethod::FullShaping)
        .Text_Lambda([State, Max, bAlwaysCount]()
        {
            if (State->bFull) return FText::Format(LOCTEXT("Full", "That is all that fits: {0} characters."), FText::AsNumber(Max));
            if (!bAlwaysCount && State->Count * 4 < Max * 3) return FText::GetEmpty();
            return FText::Format(LOCTEXT("Count", "{0} / {1}"), FText::AsNumber(State->Count), FText::AsNumber(Max));
        })
        .ColorAndOpacity_Lambda([State]() { return FSlateColor(State->bFull ? FStyle::Get().Danger : FStyle::Get().TextSecondary); })
    ];
    return Made;
}
} // namespace PWUI

#undef LOCTEXT_NAMESPACE
