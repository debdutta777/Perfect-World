#pragma once

#include "CoreMinimal.h"
#include "UI/PWAttributeRadarModel.h"
#include "UI/PWAttributeRadarMotion.h"
#include "Widgets/SLeafWidget.h"

class FPWCreationModel;

/** A trial change the player is looking at but has not applied: one domain and the signed points it would add. */
struct FPWWindowPreview
{
    FName Group;
    int32 Delta = 0;
};

DECLARE_DELEGATE_OneParam(FPWTraitGroupDelegate, FName);

/**
 * The seven-pane window (Docs/UI/renewed/2_traits.png): one pane for each trait domain the core publishes. A pane fills with
 * light from the hub as points go into its domain, and the points left stand in the middle. It holds no rules: every value
 * comes from the creation model, which reads the core, and is scaled by the core's own cost table (PWAttributeRadarModel.h).
 *
 * With OnPick bound the panes are buttons. The window is one focus stop: left and right walk the panes, accept opens the
 * domain. The list of domains under it does the same with ordinary buttons. Without OnPick it is a picture.
 *
 * When an edit changes a domain its light moves there in about 200 ms (at once under reduced motion) and the rim over the
 * pane is marked. A mark in the pane shows where the light stood when the player last chose a starting background. When the
 * core refuses an edit the points left shake and flash.
 */
class SPWTraitWindow final : public SLeafWidget
{
public:
    SLATE_BEGIN_ARGS(SPWTraitWindow) : _Width(440.0f) {}
        SLATE_ATTRIBUTE(float, Width)
        /** The domain that is open; its pane is outlined. */
        SLATE_ATTRIBUTE(FName, Selected)
        /** A proposed change to draw as faint light before it is applied. */
        SLATE_ATTRIBUTE(FPWWindowPreview, Preview)
        /** Shows these values and never the live ones: a starting background that is only being looked at. */
        SLATE_ARGUMENT(TOptional<PWRadar::FSnapshot>, Fixed)
        SLATE_EVENT(FPWTraitGroupDelegate, OnPick)
    SLATE_END_ARGS()

    void Construct(const FArguments& Args, const TSharedRef<FPWCreationModel>& InModel);

    virtual void Tick(const FGeometry& Geometry, double CurrentTime, float DeltaTime) override;
    virtual FVector2D ComputeDesiredSize(float) const override;
    virtual bool SupportsKeyboardFocus() const override { return OnPick.IsBound(); }
    virtual const FSlateBrush* GetFocusBrush() const override { return nullptr; } // the pane itself shows it
    virtual int32 OnPaint(const FPaintArgs& Args, const FGeometry& Geometry, const FSlateRect& CullingRect,
                          FSlateWindowElementList& Elements, int32 Layer, const FWidgetStyle& Style, bool bEnabled) const override;
    virtual FReply OnMouseMove(const FGeometry& Geometry, const FPointerEvent& Event) override;
    virtual void OnMouseLeave(const FPointerEvent& Event) override;
    virtual FReply OnMouseButtonDown(const FGeometry& Geometry, const FPointerEvent& Event) override;
    virtual FReply OnMouseButtonDoubleClick(const FGeometry& Geometry, const FPointerEvent& Event) override { return OnMouseButtonDown(Geometry, Event); }
    virtual FReply OnMouseButtonUp(const FGeometry& Geometry, const FPointerEvent& Event) override;
    virtual void OnMouseCaptureLost(const FCaptureLostEvent& Event) override;
    virtual FCursorReply OnCursorQuery(const FGeometry& Geometry, const FPointerEvent& Event) const override;
    virtual FReply OnFocusReceived(const FGeometry& Geometry, const FFocusEvent& Event) override;
    virtual void OnFocusLost(const FFocusEvent& Event) override;
    virtual FReply OnKeyDown(const FGeometry& Geometry, const FKeyEvent& Event) override;
    virtual FReply OnKeyUp(const FGeometry& Geometry, const FKeyEvent& Event) override;
    virtual FNavigationReply OnNavigation(const FGeometry& Geometry, const FNavigationEvent& Event) override;

    /** Reads the model and starts a morph, highlight or shake if anything changed. Tick calls it; tests call it directly. */
    void Sync();
    /** Steps the animation clock. Tick calls it; tests call it with exact steps. */
    void Advance(float DeltaSeconds);
    /** Moves the comparison marks to the current allocation, as when the player chooses a starting background. */
    void CaptureReference();
    /** Opens a pane's domain, as a click or accept does. */
    void Pick(int32 Pane);

    const PWRadar::FSnapshot& GetSnapshot() const { return Current; }
    const PWRadar::FSnapshot& GetReference() const { return Reference; }
    const PWRadar::FMotion& GetMotion() const { return Motion; }
    /** The pane keyboard focus stands on. */
    int32 GetFocusPane() const { return FocusPane; }
    /** Sideways shake for the points; 0 under reduced motion. */
    float GetShakeOffset() const { return Motion.ShakeOffset(); }
    /** The sentence a screen reader gets: each domain's points against its cap, and the points left. */
    FText GetSummaryText() const;
    /** The domain's signed change while its rim is marked, for the list beside the window; 0 otherwise. */
    int32 GetFreshChange(FName Group) const;

private:
    int32 PaneOf(FName Group) const;
    int32 PaneUnder(const FGeometry& Geometry, const FPointerEvent& Event) const;
    void PaintHub(FSlateWindowElementList& Elements, int32 Layer, const FGeometry& Geometry, float Scale, const FLinearColor& Tint) const;

    TSharedPtr<FPWCreationModel> Model;
    TAttribute<float> Width;
    TAttribute<FName> Selected;
    TAttribute<FPWWindowPreview> Preview;
    TOptional<PWRadar::FSnapshot> Fixed;
    FPWTraitGroupDelegate OnPick;
    PWRadar::FSnapshot Current, Reference;
    PWRadar::FMotion Motion;
    int32 SeenRejection = 0;
    int32 Hovered = INDEX_NONE, Pressed = INDEX_NONE, FocusPane = 0;
    /** 0 when the page opens, 1 once the panes have filled. */
    float Reveal = 0.0f;
    double LastTickTime = 0.0;
    bool bHasTicked = false;
};
