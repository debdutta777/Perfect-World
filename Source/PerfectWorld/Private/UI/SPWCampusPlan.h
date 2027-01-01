#pragma once

#include "CoreMinimal.h"
#include "Rendering/RenderingCommon.h"
#include "Widgets/DeclarativeSyntaxSupport.h"
#include "Widgets/SLeafWidget.h"

namespace PerfectWorld { struct CampusPlan; }

/** One numbered place of a campus, for the key beside the drawing. */
struct FPWCampusMark
{
    /** In plan centimetres, north up. */
    FVector2D At = FVector2D::ZeroVector;
    FText Name;
};

namespace PWCampus
{
/** The places worth finding, in walking order from the main gate: gate, spire, library, practice arena, sports, water and so on. */
TArray<FPWCampusMark> Marks(const PerfectWorld::CampusPlan& Plan);
}

/**
 * A school's grounds from above, drawn from the portable campus plan in the colours of the renewed look: every building, ground,
 * path, tree and shared device stands where the plan says. Nothing is stored as a picture. It keeps the plan's proportions,
 * is centred in its box, and its edges are smoothed for the screen it is drawn on.
 */
class SPWCampusPlan final : public SLeafWidget
{
public:
    SLATE_BEGIN_ARGS(SPWCampusPlan) : _Height(320.0f) { _Visibility = EVisibility::HitTestInvisible; }
        SLATE_ARGUMENT(TSharedPtr<const PerfectWorld::CampusPlan>, Plan)
        SLATE_ATTRIBUTE(float, Height)
    SLATE_END_ARGS()

    void Construct(const FArguments& InArgs);
    virtual FVector2D ComputeDesiredSize(float) const override;
    virtual int32 OnPaint(const FPaintArgs& Args, const FGeometry& Geometry, const FSlateRect& Culling, FSlateWindowElementList& Elements,
                          int32 Layer, const FWidgetStyle& WidgetStyle, bool bParentEnabled) const override;

private:
    void Draw(const FVector2f& Size, float Pixel) const;

    TSharedPtr<const PerfectWorld::CampusPlan> Plan;
    TArray<FPWCampusMark> Marks;
    FColor Roof = FColor::White;
    TAttribute<float> Height;
    FVector2D Low = FVector2D::ZeroVector, High = FVector2D(1.0, 1.0);

    /** The drawing for the last size asked for, in local units. */
    mutable TArray<FVector2f> Points;
    mutable TArray<FColor> Colours;
    mutable TArray<SlateIndex> Indices;
    mutable FVector2f DrawnSize = FVector2f::ZeroVector;
    mutable float DrawnPixel = 0.0f;
};
