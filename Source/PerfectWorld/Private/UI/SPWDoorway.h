#pragma once

#include "CoreMinimal.h"
#include "Widgets/DeclarativeSyntaxSupport.h"
#include "Widgets/SLeafWidget.h"

/**
 * A lit or dim doorway with the people who live behind it (Docs/UI/renewed/3_household.png). The pictures are made by
 * Tools/Art/ui/creation_art.py, one pair for each household's stable ID and one for the children's home. The picture fills
 * whatever box it is given and is cropped, never stretched; its corners are cut to sit inside a card's frame.
 */
class SPWDoorway final : public SLeafWidget
{
public:
    SLATE_BEGIN_ARGS(SPWDoorway) : _Lit(true), _Height(250.0f), _CutTop(11.0f), _CutBottom(0.0f) { _Visibility = EVisibility::HitTestInvisible; }
        SLATE_ATTRIBUTE(FName, Household)
        SLATE_ATTRIBUTE(bool, Lit)
        SLATE_ATTRIBUTE(float, Height)
        SLATE_ARGUMENT(float, CutTop)
        SLATE_ARGUMENT(float, CutBottom)
    SLATE_END_ARGS()

    /** The picture shown for Household Resources rank 0. */
    static FName ChildrensHome() { return FName(TEXT("childrens_home")); }

    void Construct(const FArguments& InArgs);
    virtual void Tick(const FGeometry& Geometry, double CurrentTime, float DeltaTime) override;
    virtual FVector2D ComputeDesiredSize(float) const override;
    virtual int32 OnPaint(const FPaintArgs& Args, const FGeometry& Geometry, const FSlateRect& Culling, FSlateWindowElementList& Elements,
                          int32 Layer, const FWidgetStyle& WidgetStyle, bool bParentEnabled) const override;

private:
    TAttribute<FName> Household;
    TAttribute<bool> Lit;
    TAttribute<float> Height;
    float CutTop = 0.0f, CutBottom = 0.0f;
    float Glow = -1.0f;
};
