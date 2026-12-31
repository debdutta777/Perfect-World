#pragma once

#include "CoreMinimal.h"
#include "Widgets/DeclarativeSyntaxSupport.h"
#include "Widgets/SLeafWidget.h"

/**
 * What stands behind the front end's own screens (Docs/UI/RENEWED_SCREENS.md).
 *
 * Title: a render of the game's own Mahakaran across the water, brought to dusk by Tools/Art/ui/export_ui.py. The view
 * drifts very slowly and the reflection in the water moves; both hold still under reduced motion.
 * Soft: a view behind settings, saved games and character creation, dark and out of focus. Place says which: "soft" is the
 * street, "court", "path", "garden" and "water" are the others export_ui.py makes.
 *
 * LiveScene is the place for a real 3D title scene: while it is true no picture is drawn, the world shows through, and only
 * the veils that keep the logo and the menu readable remain. The camera is APWTitleView (PerfectWorldTitleView.h), which the
 * HUD already presents behind this widget.
 */
class SPWBackdrop final : public SLeafWidget
{
public:
    SLATE_BEGIN_ARGS(SPWBackdrop) : _Soft(false), _LiveScene(false), _Place(FName(TEXT("soft"))) { _Visibility = EVisibility::HitTestInvisible; }
        SLATE_ATTRIBUTE(bool, Soft)
        SLATE_ATTRIBUTE(bool, LiveScene)
        SLATE_ATTRIBUTE(FName, Place)
    SLATE_END_ARGS()

    /** The part of the picture shown, in picture fractions. */
    struct FView { FVector2f From = FVector2f::ZeroVector, Size = FVector2f(1.0f, 1.0f); };
    /** Fills a window of any shape without stretching; Seconds moves the view. It never shows past the picture's edge. */
    static FView ComputeView(FVector2f Window, float Seconds);

    void Construct(const FArguments& InArgs);
    virtual FVector2D ComputeDesiredSize(float) const override { return FVector2D::ZeroVector; }
    virtual int32 OnPaint(const FPaintArgs& Args, const FGeometry& Geometry, const FSlateRect& Culling, FSlateWindowElementList& Elements,
                          int32 Layer, const FWidgetStyle& WidgetStyle, bool bParentEnabled) const override;

private:
    TAttribute<bool> Soft;
    TAttribute<bool> LiveScene;
    TAttribute<FName> Place;
    mutable double StartTime = -1.0;
};
