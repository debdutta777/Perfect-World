#include "UI/SPWTraitsPage.h"

#include "Framework/Application/SlateApplication.h"
#include "Input/Events.h"
#include "InputCoreTypes.h"
#include "UI/PWCreationModel.h"
#include "UI/PWForm.h"
#include "UI/PWPieces.h"
#include "UI/PWStyle.h"
#include "UI/PWWidgets.h"
#include "UI/SPWRankSelector.h"
#include "UI/SPWTraitWindow.h"
#include "Widgets/Input/SComboButton.h"
#include "Widgets/Layout/SBox.h"
#include "Widgets/Layout/SWrapBox.h"
#include "Widgets/SBoxPanel.h"
#include "Widgets/SNullWidget.h"
#include "Widgets/Text/STextBlock.h"

#define LOCTEXT_NAMESPACE "PerfectWorldTraitsPage"

void SPWTraitsPage::Construct(const FArguments& InArgs, const TSharedRef<FPWCreationModel>& InModel)
{
    Model = InModel;
    NarrowLayout = InArgs._NarrowLayout;
    InspectorReveal = InspectorTransition.AddCurve(0, .16f, ECurveEaseFunction::CubicOut);
    OnOpenModal = InArgs._OnOpenModal;
    OnCloseModal = InArgs._OnCloseModal;
    OnFocusFooter = InArgs._OnFocusFooter;
    OnRevealInspector = InArgs._OnRevealInspector;
    if (!Model->Traits.IsEmpty()) Group = Model->Traits[0].Group;
    Inspector = SNew(SBox);
    Body = SNew(SBox);
    Window = StaticCastSharedRef<SPWTraitWindow>(BuildWindow());
    Selectors.SetNum(Model->Traits.Num());
    for (int32 Index = 0; Index < Model->Traits.Num(); ++Index) Rows.Add(BuildRow(Index));
    Toolbar = BuildToolbar();
    ChildSlot[Body.ToSharedRef()];
    DiscardProposal();
    Reflow();
}

void SPWTraitsPage::Tick(const FGeometry& Geometry, double Time, float Delta)
{
    SCompoundWidget::Tick(Geometry, Time, Delta);
    if (PWUI::IsReducedMotion()) InspectorTransition.JumpToEnd();
    // Descendant rank positions may receive focus directly from Tab, mouse or accessibility.
    for (int32 Index = 0; Index < Selectors.Num(); ++Index)
        if (Selectors[Index].IsValid() && (Selectors[Index]->HasKeyboardFocus() || Selectors[Index]->HasFocusedDescendants()))
        { SelectTrait(Index); break; }
    Inspector->SetRenderOpacity(0.45f + 0.55f * PWUI::MotionLerp(InspectorReveal.GetLerp()));
    TickWindow(static_cast<float>(Geometry.GetLocalSize().X));
    const bool bNewNarrow = NarrowLayout.Get(Geometry.GetLocalSize().X < 1280.0f);
    if (bNewNarrow != bNarrow)
    {
        const auto Focus = FSlateApplication::Get().GetKeyboardFocusedWidget();
        const bool bNavFocused = Navigator.IsValid() && (Navigator->HasKeyboardFocus() || Navigator->HasFocusedDescendants());
        const bool bInspectorFocused = Inspector->HasFocusedDescendants(), bHere = HasFocusedDescendants();
        bNarrow = bNewNarrow;
        RefreshInspector();
        Reflow();
        if (bNavFocused) PWUI::FocusWhenReady(AsShared(), Navigator);
        else if (bInspectorFocused) PWUI::FocusWhenReady(AsShared(), Inspector);
        // Focus still on another page belongs to a request that is under way (Edit Household Resources): leave that alone.
        else if (bHere && Focus.IsValid() && Focus->IsEnabled()) PWUI::FocusWhenReady(AsShared(), Focus);
    }
}

TSharedRef<SWidget> SPWTraitsPage::BuildToolbar()
{
    // The three buttons are made once and moved when the layout changes, so focus on one of them is kept.
    if (Tools.IsEmpty())
    {
        Tools.Add(PWUI::MakeFormButton(LOCTEXT("Background", "Choose a starting background"), PWUI::EButtonKind::Secondary,
            FOnClicked::CreateLambda([this]() { OpenDrawer(Model->Presets.IsEmpty() ? NAME_None : Model->Presets[0].Id, 0); return FReply::Handled(); })));
        for (const bool bRedo : {false, true})
            Tools.Add(PWUI::MakeFormButton(bRedo ? LOCTEXT("Redo", "Redo") : LOCTEXT("Undo", "Undo"), PWUI::EButtonKind::Secondary,
                FOnClicked::CreateLambda([this, bRedo]() { History(bRedo); return FReply::Handled(); }),
                TAttribute<bool>::CreateLambda([this, bRedo]()
                {
                    const auto* Creator = Model->GetSubsystem();
                    if (!Creator) return false;
                    const auto State = Creator->GetAllocationHistory();
                    return bRedo ? State.bCanRedo : State.bCanUndo;
                })));
    }
    if (bNarrow)
    {
        const auto Row = SNew(SWrapBox).UseAllottedSize(true).InnerSlotPadding(FVector2D(10, 8));
        for (const auto& Tool : Tools) Row->AddSlot()[Tool.ToSharedRef()];
        return Row;
    }
    const auto Row = SNew(SHorizontalBox);
    for (const auto& Tool : Tools) Row->AddSlot().AutoWidth().Padding(10, 0, 0, 0)[Tool.ToSharedRef()];
    return Row;
}

const FPWTraitGroupView* SPWTraitsPage::FindGroup(const FName Id) const
{
    return Model->TraitGroups.FindByPredicate([Id](const FPWTraitGroupView& Entry) { return Entry.Id == Id; });
}

void SPWTraitsPage::OpenGroup(const FName Id)
{
    FSlateApplication::Get().DismissAllMenus();
    const int32 First = Model->Traits.IndexOfByPredicate([Id](const FPWTraitView& Trait) { return Trait.Group == Id; });
    if (First == INDEX_NONE) return;
    Group = Id;
    SelectedIndex = First;
    bShowRanks = false;
    DiscardProposal();
    Reflow();
    PWUI::FocusWhenReady(AsShared(), Selectors[SelectedIndex]);
}

TSharedRef<SWidget> SPWTraitsPage::BuildNavigator()
{
    const PWUI::FStyle& Style = PWUI::FStyle::Get();
    const auto List = SNew(SVerticalBox);
    for (const auto& Entry : Model->TraitGroups)
    {
        const FName Id = Entry.Id;
        const auto Points = PWUI::MakePx(TAttribute<FText>::CreateLambda([this, Id]()
        {
            const auto* Item = FindGroup(Id);
            return Item ? FText::AsNumber(Item->AllocatedPoints) : FText::GetEmpty();
        }), 18, PWUI::EFontWeight::SemiBold, Style.Accent);
        const auto Change = PWUI::MakePx(TAttribute<FText>::CreateLambda([this, Id]()
        {
            const int32 Fresh = Window.IsValid() ? Window->GetFreshChange(Id) : 0;
            if (Fresh == 0) return FText::GetEmpty();
            return FText::Format(Fresh > 0 ? LOCTEXT("Rose", "+{0}") : LOCTEXT("Fell", "\u2212{0}"), FText::AsNumber(FMath::Abs(Fresh)));
        }), 16, PWUI::EFontWeight::SemiBold, Style.TealBright);
        const auto Row = SNew(SBox).HeightOverride(34)
            [SNew(SHorizontalBox)
                + SHorizontalBox::Slot().AutoWidth().VAlign(VAlign_Center).Padding(2, 0, 16, 0)[PWUI::MakeIcon(Id == TEXT("appearance_presentation") ? FName(TEXT("appearance"))
                    : Id == TEXT("family_resources_support") ? FName(TEXT("family")) : Id == TEXT("prior_experiences") ? FName(TEXT("prior")) : Id, 26, FSlateColor(Style.Accent))]
                + SHorizontalBox::Slot().FillWidth(1).VAlign(VAlign_Center)[PWUI::MakePx(Entry.DisplayName, 18, PWUI::EFontWeight::SemiBold, Style.TextPrimary)]
                + SHorizontalBox::Slot().AutoWidth().VAlign(VAlign_Center).Padding(8, 0)[Change]
                + SHorizontalBox::Slot().AutoWidth().VAlign(VAlign_Center)[Points]];
        List->AddSlot().AutoHeight().Padding(0, 0, 0, 8)
        [PWUI::MakeContentButton(Row, PWUI::EButtonKind::Row, FOnClicked::CreateLambda([this, Id]() { OpenGroup(Id); return FReply::Handled(); }),
            TAttribute<bool>::CreateLambda([this, Id]() { return Group == Id; }), true, FMargin(20, 10))];
    }
    if (!bNarrow) return List;
    const TSharedRef<TWeakPtr<SComboButton>> Handle = MakeShared<TWeakPtr<SComboButton>>();
    TSharedPtr<SComboButton> Combo;
    SAssignNew(Combo, SComboButton).ButtonStyle(&Style.NoButton).ContentPadding(0).HasDownArrow(false)
        .ButtonContent()
        [SNew(SPWPlate).Padding(FMargin(20, 10))
            .BorderImage_Lambda([Handle]() -> const FSlateBrush*
            {
                const auto Pinned = Handle->Pin();
                const auto& S = PWUI::FStyle::Get();
                return Pinned.IsValid() && (Pinned->IsHovered() || Pinned->IsOpen()) ? &S.BrushSecondaryHover : &S.BrushSecondary;
            })
            [PWUI::MakePx(TAttribute<FText>::CreateLambda([this]()
            {
                const auto* Item = FindGroup(Group);
                return Item ? FText::Format(LOCTEXT("Selector", "{0} · {1} points  \u25BC"), Item->DisplayName, FText::AsNumber(Item->AllocatedPoints)) : FText::GetEmpty();
            }), 18, PWUI::EFontWeight::SemiBold, Style.TextPrimary)]]
        .MenuContent()[SNew(SBox).WidthOverride(400)[SNew(SPWPlate).BorderImage(&Style.BrushDialog).Padding(FMargin(14, 14, 14, 6))[List]]];
    *Handle = Combo;
    return SNew(SOverlay)
        + SOverlay::Slot()[Combo.ToSharedRef()]
        + SOverlay::Slot()
        [SNew(SPWPlate).BorderImage(&Style.BrushFocusRing)
            .Visibility_Lambda([Handle]() { const auto Pinned = Handle->Pin(); return Pinned.IsValid() && (Pinned->HasKeyboardFocus() || Pinned->HasFocusedDescendants()) ? EVisibility::HitTestInvisible : EVisibility::Collapsed; })];
}

TSharedRef<SWidget> SPWTraitsPage::BuildGroupHeading()
{
    const auto* Item = FindGroup(Group);
    const FText Name = Item ? Item->DisplayName : FText::GetEmpty();
    // The two long group names are set smaller so they stand on one line beside the toolbar.
    return SNew(SBox).MinDesiredHeight(46)
        [SNew(SHorizontalBox)
            + SHorizontalBox::Slot().FillWidth(1).VAlign(VAlign_Center)
            [PWUI::MakePx(Name, Name.ToString().Len() > 18 ? 21.0f : 32.0f, PWUI::EFontWeight::Heading, PWUI::FStyle::Get().TextPrimary, true)]
            + SHorizontalBox::Slot().AutoWidth().VAlign(VAlign_Center)[Toolbar.ToSharedRef()]];
}

TSharedRef<SWidget> SPWTraitsPage::BuildNotes()
{
    const auto& Style = PWUI::FStyle::Get();
    const auto Line = [&Style](const TAttribute<FText>& Text) { return PWUI::MakePx(Text, 16, PWUI::EFontWeight::Regular, Style.TextSecondary, true); };
    return SNew(SVerticalBox)
        + SVerticalBox::Slot().AutoHeight()[Line(TAttribute<FText>::CreateLambda([this]()
        {
            FText Name = LOCTEXT("Custom", "Custom");
            for (const auto& Preset : Model->Presets) if (Preset.bMatchesCurrent) Name = Preset.DisplayName;
            FText Status;
            const auto* Creator = Model->GetSubsystem();
            if (!Creator) Status = LOCTEXT("HistoryUnavailable", "Allocation history is unavailable.");
            else if (Model->Summary.bHasStarted) Status = LOCTEXT("FixedBackground", "This life has already started. Its starting background is fixed.");
            else
            {
                const auto State = Creator->GetAllocationHistory();
                if (!State.bCanUndo && !State.bCanRedo) Status = LOCTEXT("NoHistory", "Undo and Redo: no allocation changes yet.");
                else if (!State.bCanUndo) Status = LOCTEXT("NoUndo", "Undo: no earlier allocation.");
                else if (!State.bCanRedo) Status = LOCTEXT("NoRedo", "Redo: no later allocation.");
            }
            return FText::Format(LOCTEXT("InUse", "Background: {0}.  {1}"), Name, Status);
        }))]
        + SVerticalBox::Slot().AutoHeight().Padding(0, 2, 0, 0)[Line(LOCTEXT("InputHints", "← / → Change rank · Enter / A Apply rank · Esc / B Back"))];
}

void SPWTraitsPage::Reflow()
{
    // Detach the shared parts before moving them between the wide and the narrow page.
    Body->SetContent(SNullWidget::NullWidget);
    Toolbar = BuildToolbar();
    Navigator = BuildNavigator();
    const auto List = SNew(SVerticalBox);
    for (int32 Index = 0; Index < Rows.Num(); ++Index) if (Model->Traits[Index].Group == Group)
    {
        List->AddSlot().AutoHeight().Padding(0, 0, 0, 16)[Rows[Index].ToSharedRef()];
        if (bNarrow && Index == SelectedIndex) List->AddSlot().AutoHeight().Padding(0, 0, 0, 16)[Inspector.ToSharedRef()];
    }
    const auto Freedom = PWUI::MakePx(LOCTEXT("Freedom", "These are starting circumstances. They do not choose your career or supernatural ability."),
        16, PWUI::EFontWeight::Regular, PWUI::FStyle::Get().TextSecondary, true);
    if (bNarrow) Body->SetContent(SNew(SVerticalBox)
        + SVerticalBox::Slot().AutoHeight().Padding(0, 0, 0, 16)
        [SNew(SHorizontalBox)
            + SHorizontalBox::Slot().AutoWidth().VAlign(VAlign_Center).Padding(0, 0, 28, 0)[Window.ToSharedRef()]
            + SHorizontalBox::Slot().FillWidth(1).VAlign(VAlign_Center)
            [SNew(SVerticalBox)
                + SVerticalBox::Slot().AutoHeight().HAlign(HAlign_Left).Padding(0, 0, 0, 12)[Navigator.ToSharedRef()]
                + SVerticalBox::Slot().AutoHeight()[Toolbar.ToSharedRef()]]]
        + SVerticalBox::Slot().AutoHeight()[List]
        + SVerticalBox::Slot().AutoHeight()[BuildNotes()]
        + SVerticalBox::Slot().AutoHeight()[Freedom]);
    else Body->SetContent(SNew(SHorizontalBox)
        + SHorizontalBox::Slot().AutoWidth().Padding(0, 0, 38, 0)
        [SNew(SBox).WidthOverride(440)
            [SNew(SVerticalBox)
                + SVerticalBox::Slot().AutoHeight().Padding(0, 0, 0, 8)[Window.ToSharedRef()]
                + SVerticalBox::Slot().AutoHeight()[Navigator.ToSharedRef()]
                + SVerticalBox::Slot().AutoHeight().Padding(0, 6, 0, 0)[Freedom]]]
        + SHorizontalBox::Slot().FillWidth(1).Padding(0, 0, 38, 0)
        [SNew(SVerticalBox)
            + SVerticalBox::Slot().AutoHeight().Padding(0, 0, 0, 18)[BuildGroupHeading()]
            + SVerticalBox::Slot().AutoHeight()[List]
            + SVerticalBox::Slot().AutoHeight()[BuildNotes()]]
        + SHorizontalBox::Slot().AutoWidth()[SNew(SBox).WidthOverride(458)[Inspector.ToSharedRef()]]);
}

TSharedRef<SWidget> SPWTraitsPage::BuildWindow()
{
    return SNew(SPWTraitWindow, Model.ToSharedRef())
        .Width_Lambda([this]() { return PWRadar::WindowWidth(PageWidth > 0.0f ? PageWidth : 800.0f, bNarrow); })
        .Selected_Lambda([this]() { return Group; })
        .OnPick(FPWTraitGroupDelegate::CreateSP(this, &SPWTraitsPage::OpenGroup))
        .Preview_Lambda([this]()
        {
            // A proposal the core allows is drawn as faint light before it is applied; one it refuses is not drawn.
            FPWWindowPreview Trial;
            if (Proposal.bCanApply && Model->Traits.IsValidIndex(SelectedIndex) && Model->Traits[SelectedIndex].Id == Proposal.TraitId)
            {
                Trial.Group = Model->Traits[SelectedIndex].Group;
                Trial.Delta = Proposal.Charge - Proposal.Refund;
            }
            return Trial;
        });
}

void SPWTraitsPage::TickWindow(const float PageWidthNow)
{
    PageWidth = PageWidthNow;
    // A refused edit also shakes the points at the foot of the screen; under reduced motion the offset is 0.
    if (Window.IsValid()) LastShake = Window->GetShakeOffset();
}

TSharedRef<SWidget> SPWTraitsPage::BuildRow(int32 Index)
{
    const auto& Trait = Model->Traits[Index];
    const auto* Creator = Model->GetSubsystem();
    const auto Definition = Creator ? Creator->GetTraitDefinition(Trait.Id) : FPWTraitDefinitionView{};
    const auto& Style = PWUI::FStyle::Get();
    TArray<int32> Costs;
    for (const auto& Rank : Definition.Ranks) Costs.Add(Rank.CumulativeCost);
    const TSharedRef<TWeakPtr<SPWPlate>> Handle = MakeShared<TWeakPtr<SPWPlate>>();
    TSharedPtr<SPWPlate> Card;
    SAssignNew(Card, SPWPlate)
        .Padding_Lambda([this]() { return bNarrow ? FMargin(18, 14) : FMargin(26, 20); })
        .BorderImage_Lambda([this, Index, Handle]() -> const FSlateBrush*
        {
            const auto& S = PWUI::FStyle::Get();
            const auto Pinned = Handle->Pin();
            const bool bHot = Pinned.IsValid() && Pinned->IsHovered();
            if (SelectedIndex == Index) return bHot ? &S.BrushCardSelectedHover : &S.BrushCardSelected;
            return bHot ? &S.BrushCardHover : &S.BrushCard;
        })
        // A click anywhere on a card opens it. Its focus stop is the row of ranks.
        .OnMouseButtonDown_Lambda([this, Index](const FGeometry&, const FPointerEvent& Event)
        {
            if (Event.GetEffectingButton() != EKeys::LeftMouseButton && !Event.IsTouchEvent()) return FReply::Unhandled();
            SelectTrait(Index);
            return FReply::Handled().SetUserFocus(Selectors[Index].ToSharedRef(), EFocusCause::Mouse);
        })
        [SNew(SHorizontalBox)
            + SHorizontalBox::Slot().AutoWidth().VAlign(VAlign_Center).Padding(0, 0, 24, 0)[PWUI::MakeIconTile(Trait.Id, 92, 60)]
            + SHorizontalBox::Slot().FillWidth(1).VAlign(VAlign_Center)
            [SNew(SVerticalBox)
                + SVerticalBox::Slot().AutoHeight()[PWUI::MakePx(Trait.DisplayName, 28, PWUI::EFontWeight::Heading, Style.TextPrimary, true)]
                + SVerticalBox::Slot().AutoHeight().Padding(0, 0, 0, 6)[PWUI::MakePx(Definition.ShortDescription, 18, PWUI::EFontWeight::Regular, Style.TextSecondary, true)]
                + SVerticalBox::Slot().AutoHeight()
                [SNew(SHorizontalBox)
                    + SHorizontalBox::Slot().AutoWidth()
        [SAssignNew(Selectors[Index], SPWRankSelector)
            .Costs(Costs)
            .CurrentRank_Lambda([this, Index]() { return Model->Traits[Index].Rank; })
            .ProposedRank_Lambda([this, Index]() { return Index == SelectedIndex ? Proposal.ProposedRank : Model->Traits[Index].Rank; })
            .OnInspect(FSimpleDelegate::CreateLambda([this, Index]() { SelectTrait(Index); }))
            .OnPropose(FPWProposeRank::CreateLambda([this, Index](int32 Rank) { Propose(Index, Rank); }))
            .OnApply(FSimpleDelegate::CreateSP(this, &SPWTraitsPage::ApplyRank))
            .OnCancel(FSimpleDelegate::CreateSP(this, &SPWTraitsPage::DiscardProposal))
            .OnAnalogGate(FPWRankAnalogGate::CreateLambda([this](bool bHorizontal, float Value)
            {
                bool& bHeld = bHorizontal ? bAnalogHorizontalHeld : bAnalogVerticalHeld;
                if (FMath::Abs(Value) < .35f) { bHeld = false; return false; }
                if (bHeld) return false;
                bHeld = true;
                return true;
            }))
            .OnMoveRow(FPWProposeRank::CreateLambda([this, Index](int32 Direction)
            {
                for (int32 Next = Index + Direction; Model->Traits.IsValidIndex(Next); Next += Direction)
                    if (Model->Traits[Next].Group == Group) { SelectTrait(Next); FSlateApplication::Get().SetKeyboardFocus(Selectors[Next], EFocusCause::Navigation); break; }
            }))
            .OnTraverse(FPWRankTraversal::CreateLambda([this, Index](bool bReverse) { return TraverseRank(Index, bReverse); }))]
                    // What is being looked at, or why it cannot be had, in words beside the diamonds.
                    + SHorizontalBox::Slot().FillWidth(1).VAlign(VAlign_Center).Padding(16, 0, 0, 18)
                    [SNew(STextBlock).Font(PWUI::FontPx(16, PWUI::EFontWeight::Medium)).AutoWrapText(true).TextShapingMethod(ETextShapingMethod::FullShaping)
                        .Text_Lambda([this, Index]()
                        {
                            if (SelectedIndex != Index || Proposal.CurrentRank == Proposal.ProposedRank) return FText::GetEmpty();
                            if (!Proposal.bCanApply) return Proposal.Message;
                            return FText::Format(LOCTEXT("Looking", "Rank {0} proposed"), FText::AsNumber(Proposal.ProposedRank));
                        })
                        .ColorAndOpacity_Lambda([this]() { return FSlateColor(Proposal.bCanApply ? PWUI::FStyle::Get().TealBright : PWUI::FStyle::Get().Danger); })]]]];
    *Handle = Card;
    return Card.ToSharedRef();
}

void SPWTraitsPage::SelectTrait(int32 Index)
{
    if (!Model->Traits.IsValidIndex(Index) || Model->Traits[Index].Group != Group) return;
    if (SelectedIndex == Index) return;
    SelectedIndex = Index;
    bShowRanks = false;
    DiscardProposal();
    if (bNarrow) Reflow();
    if (bNarrow) OnRevealInspector.ExecuteIfBound(Inspector);
}

TSharedPtr<SWidget> SPWTraitsPage::TraverseRank(int32 Index, bool bReverse)
{
    if (bNarrow && !bReverse) return PWUI::FindFirstFocusable(Inspector.ToSharedRef());
    const int32 Direction = bReverse ? -1 : 1;
    for (int32 Next = Index + Direction; Model->Traits.IsValidIndex(Next); Next += Direction)
        if (Model->Traits[Next].Group == Group) return Selectors[Next];
    return PWUI::FindFirstFocusable((bReverse ? Navigator : Inspector).ToSharedRef());
}

void SPWTraitsPage::Propose(int32 Index, int32 Rank)
{
    SelectTrait(Index);
    // Looking at another rank puts the comparison and Apply rank back in place of the list of ranks.
    if (Model->Traits.IsValidIndex(Index) && Model->Traits[Index].Rank != Rank) bShowRanks = false;
    if (const auto* Creator = Model->GetSubsystem()) Proposal = Creator->PreviewTraitRank(Model->Traits[Index].Id, Rank);
    RefreshInspector();
}

void SPWTraitsPage::DiscardProposal()
{
    if (Model->Traits.IsValidIndex(SelectedIndex)) Propose(SelectedIndex, Model->Traits[SelectedIndex].Rank);
}

bool SPWTraitsPage::CancelPendingProposal()
{
    if (Proposal.CurrentRank == Proposal.ProposedRank) return false;
    DiscardProposal();
    return true;
}

void SPWTraitsPage::ApplyRank()
{
    if (Proposal.CurrentRank == Proposal.ProposedRank) return;
    // The core said no: the budget shakes instead of anything moving.
    if (!Proposal.bCanApply) { Model->NoteRejection(); return; }
    const FName Id = Model->Traits[SelectedIndex].Id;
    const int32 Rank = Proposal.ProposedRank;
    if (const auto* Creator = Model->GetSubsystem())
    {
        const auto Fresh = Creator->PreviewTraitRank(Id, Rank);
        if (Fresh.SourceDraftSnapshot != Proposal.SourceDraftSnapshot) { Proposal = Fresh; RefreshInspector(); return; }
        if (!Fresh.bCanApply) { Proposal = Fresh; Model->NoteRejection(); RefreshInspector(); return; }
    }
    Model->Edit([Id, Rank](UPerfectWorldCharacterCreatorSubsystem& Creator) { return Creator.SetTraitRank(Id, Rank); });
    DiscardProposal();
    PWUI::FocusWhenReady(AsShared(), Selectors[SelectedIndex]);
}

void SPWTraitsPage::History(bool bRedo)
{
    Model->Edit([bRedo](UPerfectWorldCharacterCreatorSubsystem& Creator) { return bRedo ? Creator.RedoAllocation() : Creator.UndoAllocation(); });
    DiscardProposal();
}

void SPWTraitsPage::InspectResources()
{
    for (int32 Index = 0; Index < Model->Traits.Num(); ++Index) if (Model->Traits[Index].Id == FName(TEXT("household_resources")))
    {
        Group = Model->Traits[Index].Group;
        SelectedIndex = Index;
        DiscardProposal(); Reflow();
        PWUI::FocusWhenReady(AsShared(), Selectors[Index]);
        break;
    }
}

void SPWTraitsPage::FocusRegion(bool bReverse)
{
    const TSharedPtr<SWidget> CurrentRegions[] = {Toolbar, Navigator, Selectors.IsValidIndex(SelectedIndex) ? Selectors[SelectedIndex] : nullptr, Inspector};
    for (int32 Index = 0; Index < UE_ARRAY_COUNT(CurrentRegions); ++Index)
        if (CurrentRegions[Index].IsValid() && (CurrentRegions[Index]->HasKeyboardFocus() || CurrentRegions[Index]->HasFocusedDescendants())) Region = Index;
    if (!HasKeyboardFocus() && !HasFocusedDescendants()) Region = 4;
    Region = (Region + (bReverse ? 4 : 1)) % 5;
    if (Region == 4) { OnFocusFooter.ExecuteIfBound(); return; }
    const TSharedPtr<SWidget> Targets[] = {Toolbar, Navigator, Selectors.IsValidIndex(SelectedIndex) ? Selectors[SelectedIndex] : nullptr, Inspector};
    if (Targets[Region].IsValid()) PWUI::FocusWhenReady(AsShared(), Targets[Region]);
}

FReply SPWTraitsPage::OnKeyDown(const FGeometry& Geometry, const FKeyEvent& Event)
{
    if (Event.GetKey() == EKeys::F6) { if (!Event.IsRepeat()) FocusRegion(Event.IsShiftDown()); return FReply::Handled(); }
    if (Event.IsControlDown() && !Event.IsRepeat() && (Event.GetKey() == EKeys::Z || Event.GetKey() == EKeys::Y))
    { History(Event.GetKey() == EKeys::Y); return FReply::Handled(); }
    if ((Event.GetKey() == EKeys::Escape || Event.GetKey() == EKeys::Gamepad_FaceButton_Right) && Proposal.CurrentRank != Proposal.ProposedRank)
    { if (!Event.IsRepeat()) CancelPendingProposal(); return FReply::Handled(); }
    return SCompoundWidget::OnKeyDown(Geometry, Event);
}

#undef LOCTEXT_NAMESPACE
