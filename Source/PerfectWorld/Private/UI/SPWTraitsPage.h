#pragma once

#include "CoreMinimal.h"
#include "Animation/CurveSequence.h"
#include "PerfectWorldCharacterCreatorSubsystem.h"
#include "Widgets/SCompoundWidget.h"

class FPWCreationModel;
class SBox;
class SPWTraitWindow;
DECLARE_DELEGATE_TwoParams(FPWCreationModalDelegate, TSharedRef<SWidget>, TSharedPtr<SWidget>);
DECLARE_DELEGATE_OneParam(FPWCreationRevealDelegate, TSharedPtr<SWidget>);

/**
 * The traits page (Docs/UI/renewed/2_traits.png): the window and the groups, the open group's cards, and what the chosen rank
 * means. Proposals are local; every ledger edit goes through the subsystem.
 */
class SPWTraitsPage : public SCompoundWidget
{
public:
    SLATE_BEGIN_ARGS(SPWTraitsPage) {}
        SLATE_ATTRIBUTE(bool, NarrowLayout)
        SLATE_EVENT(FPWCreationModalDelegate, OnOpenModal)
        SLATE_EVENT(FSimpleDelegate, OnCloseModal)
        SLATE_EVENT(FSimpleDelegate, OnFocusFooter)
        SLATE_EVENT(FPWCreationRevealDelegate, OnRevealInspector)
    SLATE_END_ARGS()
    void Construct(const FArguments& InArgs, const TSharedRef<FPWCreationModel>& InModel);
    virtual void Tick(const FGeometry&, double, float) override;
    virtual FReply OnKeyDown(const FGeometry&, const FKeyEvent&) override;
    TSharedRef<SWidget> BuildBudget();
    void InspectResources();
    void DiscardProposal();
    bool CancelPendingProposal();
    void FocusRegion(bool bReverse);

private:
    TSharedRef<SWidget> BuildToolbar();
    TSharedRef<SWidget> BuildNavigator();
    TSharedRef<SWidget> BuildRow(int32 Index);
    TSharedRef<SWidget> BuildInspector();
    TSharedRef<SWidget> BuildWindow();
    /** The heading over the cards: the open group's name, and in a wide window the toolbar beside it. */
    TSharedRef<SWidget> BuildGroupHeading();
    /** What the page says once under the cards: the keys, the history and the background in use. */
    TSharedRef<SWidget> BuildNotes();
    void TickWindow(float PageWidthNow);
    TSharedRef<SWidget> BuildEffects(const FPWTraitRankView& Now, const FPWTraitRankView& Then);
    TSharedRef<SWidget> BuildRankBoxes(const FPWTraitDefinitionView& Definition);
    TSharedRef<SWidget> BuildLadder(const FPWTraitDefinitionView& Definition);
    void OpenGroup(FName Id);
    const FPWTraitGroupView* FindGroup(FName Id) const;
    void Reflow();
    void RefreshInspector();
    void SelectTrait(int32 Index);
    TSharedPtr<SWidget> TraverseRank(int32 Index, bool bReverse);
    void Propose(int32 Index, int32 Rank);
    void ApplyRank();
    void History(bool bRedo);
    TSharedRef<SWidget> BuildDrawerChoices();
    void OpenDrawer(FName Preset, int32 Operation);
    void RefreshDrawer();
    void CloseDrawer();
    void ApplyDrawer();

    TSharedPtr<FPWCreationModel> Model;
    TSharedPtr<SBox> Body, Inspector, DrawerPreview;
    TSharedPtr<SPWTraitWindow> Window;
    TSharedPtr<SWidget> Toolbar, Navigator, LadderToggle;
    TArray<TSharedPtr<SWidget>> Tools;
    TArray<TSharedPtr<SWidget>> Selectors, Rows;
    FPWTraitChangePreview Proposal;
    FPWAllocationPreview Allocation;
    FCurveSequence InspectorTransition;
    FCurveHandle InspectorReveal;
    FPWCreationModalDelegate OnOpenModal;
    FSimpleDelegate OnCloseModal;
    FSimpleDelegate OnFocusFooter;
    FPWCreationRevealDelegate OnRevealInspector;
    FName Group, DrawerPreset;
    int32 SelectedIndex = 0, DrawerOperation = 0, Region = 0;
    float PageWidth = 0.0f, LastShake = 0.0f;
    bool bNarrow = false, bShowRanks = false;
    bool bAnalogHorizontalHeld = false, bAnalogVerticalHeld = false;
    TAttribute<bool> NarrowLayout;
};
