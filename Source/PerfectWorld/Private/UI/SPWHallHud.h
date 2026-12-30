#pragma once

#include "CoreMinimal.h"
#include "PerfectWorldHallYard.h"
#include "Widgets/DeclarativeSyntaxSupport.h"
#include "Widgets/SCompoundWidget.h"

class APWHallHUD;
class SBox;

/**
 * The screen of the practice hall: resolve and breath, what stands opposite, the warning with the time that is left of it, what lies open,
 * the keys, and three cards (before the turn, after it, and the menu). It reads the yard once a frame and decides nothing. Every state is
 * said in words or shown by a shape as well as by a colour.
 */
class SPWHallHud : public SCompoundWidget
{
public:
    SLATE_BEGIN_ARGS(SPWHallHud) {}
        SLATE_ARGUMENT(TWeakObjectPtr<APWHallHUD>, Hud)
    SLATE_END_ARGS()

    void Construct(const FArguments& InArgs);
    virtual void Tick(const FGeometry& AllottedGeometry, double InCurrentTime, float InDeltaTime) override;
    virtual int32 OnPaint(const FPaintArgs& Args, const FGeometry& AllottedGeometry, const FSlateRect& MyCullingRect, FSlateWindowElementList& OutDrawElements,
                          int32 LayerId, const FWidgetStyle& InWidgetStyle, bool bParentEnabled) const override;
    virtual FReply OnKeyDown(const FGeometry& MyGeometry, const FKeyEvent& InKeyEvent) override;
    virtual bool SupportsKeyboardFocus() const override { return true; }

    void ShowMenu(bool bOpen);
    bool IsMenuShown() const { return bMenuShown; }
    const FPWHallView& GetView() const { return View; }

private:
    TSharedRef<SWidget> BuildReadyCard();
    TSharedRef<SWidget> BuildEndCard();
    TSharedRef<SWidget> BuildMenu();
    TSharedRef<SWidget> Words(TAttribute<FText> Text, int32 Size, const FLinearColor& Colour, bool bBold = false, bool bWrap = false) const;
    TSharedRef<SWidget> KeyLine(TAttribute<FText> Keys, const FText& Does) const;
    void RefreshCards();
    /** Where a place in the room is on the screen; false when it is behind the camera or outside. OutAngle points to it from the middle. */
    bool Project(const FGeometry& Geometry, const FVector& At, FVector2D& Out, float& OutAngle) const;

    TWeakObjectPtr<APWHallHUD> Hud;
    FPWHallView View;
    TSharedPtr<SBox> CardHolder;
    TSharedPtr<SWidget> MenuCard;
    FPWHallView::EState CardState = FPWHallView::EState::Fight;
    bool bMenuShown = false, bGamepad = false;
    bool bCardLamp = false, bCardPad = false;
    float CardScale = 0.0f;
    float ResolveTrail = 1.0f, HintsLeft = 30.0f, Clock = 0.0f;
    float FoeTrail[2] = {1.0f, 1.0f};
};
