#pragma once

#include "CoreMinimal.h"
#include "UI/PWStyle.h"
#include "UI/PWWidgets.h"
#include "Widgets/Images/SImage.h"
#include "Widgets/Layout/SBox.h"
#include "Widgets/SBoxPanel.h"
#include "Widgets/Text/STextBlock.h"

/** Words and rules shared by the status pages. Sizes are the project's text roles: 30, 22, 18 and 15, never less. */
namespace PWStatusParts
{
inline const PWUI::FStyle& Look() { return PWUI::FStyle::Get(); }
inline TSharedRef<STextBlock> Words(const TAttribute<FText>& Text, const int32 Size, const FLinearColor& Colour, const PWUI::EFontWeight Weight = PWUI::EFontWeight::Regular,
                                    const bool bWrap = true)
{
    return SNew(STextBlock).Text(Text).Font(PWUI::Font(Size, Weight)).ColorAndOpacity(FSlateColor(Colour))
        .TextShapingMethod(ETextShapingMethod::FullShaping).AutoWrapText(bWrap);
}
inline TSharedRef<STextBlock> Body(const TAttribute<FText>& Text) { return Words(Text, 18, Look().TextPrimary); }
inline TSharedRef<STextBlock> Small(const TAttribute<FText>& Text) { return Words(Text, 15, Look().TextSecondary); }
inline TSharedRef<STextBlock> Label(const FText& Text) { return Words(Text, 15, Look().Accent, PWUI::EFontWeight::Medium, false); }
inline TSharedRef<STextBlock> Heading(const FText& Text) { return Words(Text, 22, Look().TextPrimary, PWUI::EFontWeight::SemiBold); }
/** A hairline across. */
inline TSharedRef<SWidget> Rule()
{
    return SNew(SBox).HeightOverride(1.0f)[SNew(SImage).Image(&Look().BrushRule).ColorAndOpacity(FLinearColor(1.0f, 1.0f, 1.0f, 0.75f))];
}
/** A hairline down. */
inline TSharedRef<SWidget> Divide()
{
    return SNew(SBox).WidthOverride(1.0f)[SNew(SImage).Image(&Look().BrushRule).ColorAndOpacity(FLinearColor(1.0f, 1.0f, 1.0f, 0.75f))];
}
} // namespace PWStatusParts
