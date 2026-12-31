#pragma once

#include "CoreMinimal.h"
#include "UI/PWStyle.h"
#include "UI/PWWidgets.h"

class SEditableTextBox;

/** Pieces shared by the pages of New Life. Sizes are pixels at 1920x1080, as Docs/UI/renewed states them. */
namespace PWUI
{
TSharedRef<STextBlock> MakePx(const TAttribute<FText>& Text, float Pixels, EFontWeight Weight, const FLinearColor& Colour, bool bWrap = false);

/** A button of a set height; Hint is laid before (Back) or after (Next) the words. */
TSharedRef<SWidget> MakeFormButton(const TAttribute<FText>& Label, EButtonKind Kind, FOnClicked OnClicked, const TAttribute<bool>& bEnabled = true,
                                   float Height = 46.0f, float Pixels = 17.0f, TSharedPtr<SWidget> Hint = nullptr, bool bHintFirst = false,
                                   float MinWidth = 0.0f);

/** Collapses a widget while bShown is false. */
TSharedRef<SWidget> MakeShown(TSharedRef<SWidget> Content, const TAttribute<bool>& bShown);

/** An icon in brass on a dark cut square. */
TSharedRef<SWidget> MakeIconTile(const TAttribute<FName>& Icon, float Tile, float Size);

/** Characters as the core counts them (Unicode code points). */
int32 CountCharacters(const FString& Text);
/** Text cut to Max characters, never inside a letter and its signs. */
FString LimitCharacters(const FString& Text, int32 Max);

/** A text box that stops at a number of characters, and the line under it that says so in the page's own look. */
struct FLimitedText
{
    TSharedPtr<SEditableTextBox> Box;
    TSharedPtr<SWidget> Note;
};
/** The count is always shown when bAlwaysCount, otherwise only near the limit. OnChanged never gets text over the limit. */
FLimitedText MakeLimitedText(const FString& Initial, const FText& Hint, int32 Max, bool bAlwaysCount, TFunction<void(const FString&)> OnChanged);

/** A thin upright line between two halves of a panel. */
TSharedRef<SWidget> MakeUprightRule();
} // namespace PWUI
