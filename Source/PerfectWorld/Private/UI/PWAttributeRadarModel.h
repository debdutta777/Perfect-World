#pragma once

#include "CoreMinimal.h"
#include "PerfectWorldCharacterCreatorSubsystem.h"
#include "PerfectWorldCreationViews.h"

class FPWCreationModel;

/**
 * Pure data and geometry for the seven-pane window on the traits page (it took the place of the radar chart, whose
 * name the files keep). Nothing here knows about Slate, so every rule the window relies on is testable without one.
 * There is one pane for each trait domain the core publishes. Values are the core's own per-domain point totals and
 * each is scaled by a cap taken from the core's own rank cost table. The UI invents no rule.
 */
namespace PWRadar
{
/** One trait domain as the window shows it. */
struct FAxis
{
    FName Id;
    /** The short chart label; the core's full domain name is kept for tooltips and the spoken summary. */
    FText Label;
    FText FullName;
    /** The core's allocated points for the domain. */
    int32 Points = 0;
    /** The most points the domain can hold by the core's cost table, never above the whole budget. */
    int32 Cap = 0;
};

struct FSnapshot
{
    TArray<FAxis> Axes;
    int32 Remaining = 0;
    int32 Budget = 0;

    /** Same domains, points, caps and remaining points; labels are ignored. */
    bool SameValues(const FSnapshot& Other) const;
    TArray<float> Fractions() const;
    TArray<int32> Points() const;
};

/** The chart's short name for a domain, falling back to the core's own name for one it does not know. */
FText ShortLabel(FName GroupId, const FText& CoreName);

/** The cap of a domain: the sum of its traits' top-rank cumulative costs, clamped to the budget. */
int32 AxisCap(int32 SumOfTraitMaxCosts, int32 Budget);

/**
 * Builds the chart's values. Group totals come from the core's group views; TraitMaxCost returns the core's
 * cumulative cost at the top rank for one trait id. Axes keep the core's display order.
 */
FSnapshot BuildSnapshot(const TArray<FPWTraitGroupView>& Groups, const TArray<FPWTraitView>& Traits,
                        TFunctionRef<int32(FName)> TraitMaxCost, int32 Budget, int32 Remaining);

/** Reads the live creator model. Needs the model's subsystem for the cost table; empty when it is gone. */
FSnapshot ReadSnapshot(const FPWCreationModel& Model);

/** Points over cap, 0 to 1; 0 when the cap is not positive. */
float Fraction(int32 Points, int32 Cap);

/**
 * How far out an axis value is drawn. A gentle curve (power 0.6) so that one rank step, which is a few percent of
 * a domain's cap, still moves the light visibly. It is monotonic, 0 at 0 and 1 at 1, and display only.
 */
float DisplayRadius(float Fraction);

/** The window's picture in its own units, as Tools/Art/ui/creation_art.py draws it: its size, the hub, and the panes' two radii. */
inline const FVector2f WindowBox(472.0f, 250.0f);
inline const FVector2f WindowHub(236.0f, 236.0f);
inline constexpr float HubRadius = 66.0f;
inline constexpr float RimRadius = 212.0f;

/** How far from the hub the light reaches in a pane at a value fraction: the hub at 0, the rim at 1. */
float FillRadius(float Fraction);

/** A pane's right and left edges in degrees, counted anticlockwise from the right. Pane 0 is at the far left. */
FVector2f PaneAngles(int32 Index, int32 Count);

/** A point of the picture, in its own units. */
FVector2f WindowPoint(float Radius, float Degrees);

/** The pane under a point of a window drawn Width wide, or INDEX_NONE for the hub, the frame and outside. */
int32 PaneAt(FVector2f At, float Width, int32 Count);

/** The width the traits page gives the window. */
float WindowWidth(float PageWidth, bool bNarrow);

/** Cubic ease-out, 0 to 1. */
float EaseOut(float T);
} // namespace PWRadar
