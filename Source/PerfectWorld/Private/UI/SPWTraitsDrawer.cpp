#include "UI/SPWTraitsPage.h"

#include "Framework/Application/SlateApplication.h"
#include "Input/Events.h"
#include "Input/NavigationReply.h"
#include "InputCoreTypes.h"
#include "UI/PWCreationModel.h"
#include "UI/PWForm.h"
#include "UI/PWPieces.h"
#include "UI/PWStyle.h"
#include "UI/PWWidgets.h"
#include "UI/SPWTraitWindow.h"
#include "Widgets/Layout/SBox.h"
#include "Widgets/Layout/SScrollBox.h"
#include "Widgets/SBoxPanel.h"
#include "Widgets/Text/STextBlock.h"

#define LOCTEXT_NAMESPACE "PerfectWorldTraitsDrawer"

namespace
{
class SPWDrawerScroll final : public SScrollBox
{
public:
    virtual FReply OnAnalogValueChanged(const FGeometry& Geometry, const FAnalogInputEvent& Event) override
    {
        if (Event.GetKey() == EKeys::Gamepad_LeftX || Event.GetKey() == EKeys::Gamepad_LeftY)
            return FReply::Unhandled();
        return SScrollBox::OnAnalogValueChanged(Geometry, Event);
    }

    virtual FNavigationReply OnNavigation(const FGeometry& Geometry, const FNavigationEvent& Event) override
    {
        // The flow owns the explicit preset -> preview -> actions sequence.
        return SCompoundWidget::OnNavigation(Geometry, Event);
    }
};
}

TSharedRef<SWidget> SPWTraitsPage::BuildDrawerChoices()
{
    const auto& Style = PWUI::FStyle::Get();
    const auto List = SNew(SVerticalBox);
    const auto Row = [&](const FText& Name, const FName Id, const int32 Operation)
    {
        List->AddSlot().AutoHeight().Padding(0, 0, 0, 8)
        [PWUI::MakeContentButton(SNew(SBox).MinDesiredHeight(34).VAlign(VAlign_Center)[PWUI::MakePx(Name, 19, PWUI::EFontWeight::SemiBold, Style.TextPrimary, true)],
            PWUI::EButtonKind::Card, FOnClicked::CreateLambda([this, Id, Operation]() { DrawerPreset = Id; DrawerOperation = Operation; RefreshDrawer(); return FReply::Handled(); }),
            TAttribute<bool>::CreateLambda([this, Id, Operation]() { return DrawerPreset == Id && DrawerOperation == Operation; }), true, FMargin(20, 12))];
    };
    for (const auto& Entry : Model->Presets) Row(Entry.DisplayName, Entry.Id, 0);
    List->AddSlot().AutoHeight().Padding(0, 10, 0, 8)[PWUI::MakePx(LOCTEXT("OrEmpty", "Or begin from nothing"), 16, PWUI::EFontWeight::Regular, Style.TextSecondary, true)];
    Row(LOCTEXT("ClearRow", "Clear allocation"), NAME_None, 1);
    return List;
}

void SPWTraitsPage::OpenDrawer(FName Preset, int32 Operation)
{
    if (!OnOpenModal.IsBound()) return;
    DiscardProposal();
    DrawerPreset = Preset;
    DrawerOperation = Operation;
    DrawerPreview = SNew(SBox);
    const auto& Style = PWUI::FStyle::Get();
    const auto Content = SNew(SVerticalBox);
    Content->AddSlot().AutoHeight()[PWUI::MakePx(LOCTEXT("Title", "Choose a starting background"), bNarrow ? 28 : 36, PWUI::EFontWeight::Heading, Style.TextPrimary, true)];
    Content->AddSlot().AutoHeight().Padding(0, 2, 0, 0)
    [PWUI::MakePx(TAttribute<FText>::CreateLambda([this]()
    {
        return DrawerOperation == 1 ? LOCTEXT("Clear", "All traits will be rank 0. Your opening home will be a children's home. Allocate 1,000 points before starting.")
            : LOCTEXT("Intro", "Start with an allocation, then make it your own.");
    }), 18, PWUI::EFontWeight::Regular, Style.TextSecondary, true)];
    Content->AddSlot().AutoHeight().Padding(0, 14, 0, 18)[PWUI::MakeRule()];
    const auto Scroll = [&Style](const TSharedRef<SWidget>& Inside)
    {
        return SNew(SPWDrawerScroll).ScrollBarStyle(&Style.ScrollBar).AllowOverscroll(EAllowOverscroll::No)
            .NavigationDestination(EDescendantScrollDestination::IntoView).ScrollWhenFocusChanges(EScrollWhenFocusChanges::InstantScroll)
            + SScrollBox::Slot()[Inside];
    };
    if (bNarrow) Content->AddSlot().FillHeight(1)
        [Scroll(SNew(SVerticalBox)
            + SVerticalBox::Slot().AutoHeight()[BuildDrawerChoices()]
            + SVerticalBox::Slot().AutoHeight().Padding(0, 12, 0, 0)[DrawerPreview.ToSharedRef()])];
    else Content->AddSlot().FillHeight(1)
        [SNew(SHorizontalBox)
            + SHorizontalBox::Slot().AutoWidth()[SNew(SBox).WidthOverride(330)[BuildDrawerChoices()]]
            + SHorizontalBox::Slot().AutoWidth().Padding(28, 0)[PWUI::MakeUprightRule()]
            + SHorizontalBox::Slot().FillWidth(1)[Scroll(DrawerPreview.ToSharedRef())]];
    const auto Cancel = PWUI::MakeFormButton(LOCTEXT("Cancel", "Cancel"), PWUI::EButtonKind::Secondary,
        FOnClicked::CreateLambda([this]() { CloseDrawer(); return FReply::Handled(); }), true, bNarrow ? 50 : 60, 20,
        SNew(SPWKeyHint).Key(LOCTEXT("CancelKey", "Esc")).Pad(LOCTEXT("CancelPad", "B")), true, 190);
    Content->AddSlot().AutoHeight().Padding(0, 18, 0, 0)
    [SNew(SHorizontalBox)
        + SHorizontalBox::Slot().AutoWidth()[Cancel]
        + SHorizontalBox::Slot().FillWidth(1)
        + SHorizontalBox::Slot().AutoWidth()
        [PWUI::MakeFormButton(TAttribute<FText>::CreateLambda([this]() { return DrawerOperation == 1 ? LOCTEXT("ApplyClear", "Clear allocation") : LOCTEXT("ApplyBackground", "Apply background"); }),
            PWUI::EButtonKind::Primary, FOnClicked::CreateLambda([this]() { ApplyDrawer(); return FReply::Handled(); }),
            TAttribute<bool>::CreateLambda([this]() { return Allocation.bCanApply; }), bNarrow ? 50 : 60, 20, nullptr, false, 240)]];
    RefreshDrawer();
    OnOpenModal.Execute(PWUI::MakeDialog(Content, bNarrow ? FMargin(24, 18) : FMargin(40, 32)), Cancel);
}

void SPWTraitsPage::RefreshDrawer()
{
    const auto* Creator = Model->GetSubsystem();
    if (!Creator || !DrawerPreview.IsValid()) return;
    Allocation = DrawerOperation == 1 ? Creator->PreviewClearAllocation() : Creator->PreviewPreset(DrawerPreset);
    const auto& Style = PWUI::FStyle::Get();
    using PWUI::EFontWeight;
    const auto Content = SNew(SVerticalBox);
    const auto Heading = [&Style](const FText& Text) { return PWUI::MakePx(Text, 18, EFontWeight::SemiBold, Style.Accent, true); };
    const auto Pair = [&Style](const FText& Left, const FText& Right, const FName Icon)
    {
        const auto Line = SNew(SHorizontalBox);
        if (!Icon.IsNone()) Line->AddSlot().AutoWidth().VAlign(VAlign_Center).Padding(0, 0, 14, 0)[PWUI::MakeIcon(Icon, 26, FSlateColor(Style.Accent))];
        Line->AddSlot().FillWidth(1).VAlign(VAlign_Center)[PWUI::MakePx(Left, 18, EFontWeight::Regular, Style.TextPrimary, true)];
        Line->AddSlot().AutoWidth().VAlign(VAlign_Center).Padding(12, 0, 0, 0)[PWUI::MakePx(Right, 18, EFontWeight::SemiBold, Style.TextSecondary)];
        return Line;
    };
    // The window as it would look: the core's group totals for this allocation.
    PWRadar::FSnapshot After = PWRadar::ReadSnapshot(*Model);
    for (int32 Index = 0; Index < After.Axes.Num(); ++Index) After.Axes[Index].Points = Allocation.GroupPoints.IsValidIndex(Index) ? Allocation.GroupPoints[Index] : 0;
    After.Remaining = Allocation.Remaining;
    const auto Strongest = SNew(SVerticalBox) + SVerticalBox::Slot().AutoHeight().Padding(0, 0, 0, 6)[Heading(LOCTEXT("Strongest", "Strongest backgrounds"))];
    if (Allocation.StrongestTraits.IsEmpty()) Strongest->AddSlot().AutoHeight()[PWUI::MakePx(LOCTEXT("NoStrongest", "None yet"), 18, EFontWeight::Regular, Style.TextSecondary)];
    for (const auto& Trait : Allocation.StrongestTraits)
        Strongest->AddSlot().AutoHeight().Padding(0, 5)[Pair(Trait.DisplayName, FText::Format(LOCTEXT("RankN", "Rank {0}"), FText::AsNumber(Trait.AfterRank)), Trait.TraitId)];
    Content->AddSlot().AutoHeight()
    [SNew(SHorizontalBox)
        + SHorizontalBox::Slot().AutoWidth().VAlign(VAlign_Center).Padding(0, 0, 32, 0)
        [SNew(SPWTraitWindow, Model.ToSharedRef()).Width(bNarrow ? 240.0f : 360.0f).Fixed(After)]
        + SHorizontalBox::Slot().FillWidth(1).VAlign(VAlign_Center)[Strongest]];
    Content->AddSlot().AutoHeight().Padding(0, 22, 0, 4)[Heading(LOCTEXT("Home", "Your opening home"))];
    Content->AddSlot().AutoHeight()[PWUI::MakePx(Allocation.OpeningHome, 19, EFontWeight::Regular, Style.TextPrimary, true)];
    if (Allocation.bGrewUpInCare) Content->AddSlot().AutoHeight().Padding(0, 6, 0, 0)
    [PWUI::MakePx(LOCTEXT("Care", "This background starts with Household Resources at rank 0: you grew up in a children's home."), 18, EFontWeight::Regular, Style.TextSecondary, true)];
    Content->AddSlot().AutoHeight().Padding(0, 22, 0, 4)[Heading(LOCTEXT("Difference", "Changes from your allocation"))];
    if (Allocation.Changes.IsEmpty()) Content->AddSlot().AutoHeight()[PWUI::MakePx(LOCTEXT("NoChange", "No allocation changes"), 18, EFontWeight::Regular, Style.TextSecondary)];
    // Two columns where there is room, so the whole list is seen at once.
    const int32 Columns = bNarrow ? 1 : 2, Each = FMath::DivideAndRoundUp(Allocation.Changes.Num(), Columns);
    const auto Lists = SNew(SHorizontalBox);
    for (int32 Column = 0; Column < Columns; ++Column)
    {
        const auto Lines = SNew(SVerticalBox);
        for (int32 Index = Column * Each; Index < FMath::Min((Column + 1) * Each, Allocation.Changes.Num()); ++Index)
        {
            const auto& Change = Allocation.Changes[Index];
            Lines->AddSlot().AutoHeight().Padding(0, 3)
            [Pair(Change.DisplayName, FText::Format(LOCTEXT("Change", "Rank {0} \u2192 {1}"), FText::AsNumber(Change.BeforeRank), FText::AsNumber(Change.AfterRank)), NAME_None)];
        }
        Lists->AddSlot().FillWidth(1).Padding(Column == 0 ? 0 : 36, 0, 0, 0)[Lines];
    }
    Content->AddSlot().AutoHeight()[Lists];
    Content->AddSlot().AutoHeight().Padding(0, 20, 0, 4)
    [PWUI::MakePx(FText::Format(LOCTEXT("Totals", "{0} / {1} points used · {2} points left · Rank 4 used {3} / {4}"),
        FText::AsNumber(Allocation.Spent), FText::AsNumber(Allocation.TotalBudget), FText::AsNumber(Allocation.Remaining),
        FText::AsNumber(Allocation.RankFourCount), FText::AsNumber(Allocation.MaxRankFour)), 18, EFontWeight::SemiBold, Style.TextPrimary, true)];
    if (!Allocation.Message.IsEmpty()) Content->AddSlot().AutoHeight()[PWUI::MakePx(Allocation.Message, 18, EFontWeight::Regular, Style.TextSecondary, true)];
    DrawerPreview->SetContent(SNew(SBox).Padding(FMargin(0, 0, 14, 0))[Content]);
}

void SPWTraitsPage::ApplyDrawer()
{
    // Re-preview against the live draft; an old preview is never applied silently.
    const auto Previous = Allocation;
    RefreshDrawer();
    if (Previous.SourceDraftSnapshot != Allocation.SourceDraftSnapshot || !Allocation.bCanApply) return;
    const auto Preset = DrawerPreset;
    const auto Operation = DrawerOperation;
    const bool bApplied = Model->Edit([Preset, Operation](UPerfectWorldCharacterCreatorSubsystem& Creator)
    { return Operation == 1 ? Creator.ClearAllocation() : Creator.ApplyPreset(Preset); });
    if (!bApplied) { RefreshDrawer(); return; }
    if (Operation == 0) for (const auto& Entry : Model->Presets) if (Entry.Id == Preset)
    {
        Model->Message = FText::Format(LOCTEXT("Applied", "{0} applied. You can undo this change."), Entry.DisplayName);
        Model->bMessageIsGood = true;
    }
    // A chosen background, or a clear, is a new starting point for the window's faint comparison marks.
    if (Window.IsValid()) { Window->Sync(); Window->CaptureReference(); }
    DiscardProposal();
    CloseDrawer();
}

void SPWTraitsPage::CloseDrawer()
{
    OnCloseModal.ExecuteIfBound();
    DrawerPreview.Reset();
}

#undef LOCTEXT_NAMESPACE
