#include "UI/SPWTraitsPage.h"

#include "UI/PWCreationModel.h"
#include "UI/PWForm.h"
#include "UI/PWPieces.h"
#include "UI/PWStyle.h"
#include "UI/PWWidgets.h"
#include "Widgets/Input/SButton.h"
#include "Widgets/Layout/SBox.h"
#include "Widgets/SBoxPanel.h"
#include "Widgets/Text/STextBlock.h"

#define LOCTEXT_NAMESPACE "PerfectWorldTraitsInspector"

namespace
{
using PWUI::EFontWeight;

TSharedRef<SWidget> TiRule(const float Above, const float Below)
{
    return SNew(SBox).Padding(FMargin(0.0f, Above, 0.0f, Below))[PWUI::MakeRule()];
}

/** In a wide window the panel is always this tall, so it does not move while ranks are compared. It fits a 16:9 screen. */
constexpr float TiPanelHeight = 756.0f;

FText TiBaseline() { return LOCTEXT("Baseline", "No added starting effect. This does not prevent learning through play."); }
} // namespace

TSharedRef<SWidget> SPWTraitsPage::BuildEffects(const FPWTraitRankView& Now, const FPWTraitRankView& Then)
{
    const auto& Style = PWUI::FStyle::Get();
    const auto Column = SNew(SVerticalBox);
    const bool bComparing = Now.Rank != Then.Rank;
    // Every subject either rank has: a rank being given up still says what goes with it.
    TArray<FText> Subjects;
    const auto Find = [](const FPWTraitRankView& Rank, const FText& Subject)
    { return Rank.Effects.FindByPredicate([&Subject](const FPWTraitEffectView& Effect) { return Effect.Subject.EqualTo(Subject); }); };
    for (const auto* Rank : {&Then, &Now})
        for (const auto& Effect : Rank->Effects)
            if (!Subjects.ContainsByPredicate([&Effect](const FText& Known) { return Known.EqualTo(Effect.Subject); })) Subjects.Add(Effect.Subject);
    if (Subjects.IsEmpty())
    {
        Column->AddSlot().AutoHeight()[PWUI::MakePx(TiBaseline(), 18, EFontWeight::Regular, Style.TextSecondary, true)];
        return Column;
    }
    for (const FText& Subject : Subjects)
    {
        const auto* Before = Find(Now, Subject);
        const auto* After = Find(Then, Subject);
        const FText None = LOCTEXT("NoEffect", "none");
        const FText BeforeText = Before ? Before->Value : None, AfterText = After ? After->Value : None;
        // One short figure stands large. Two effects, or a figure in words ("3% lower"), are set smaller so they stay on one line.
        const bool bSmall = Subjects.Num() > 1 || BeforeText.ToString().Len() > 5 || AfterText.ToString().Len() > 5;
        Column->AddSlot().AutoHeight().Padding(0, Column->NumSlots() > 0 ? 6 : 0, 0, 0)[PWUI::MakePx(Subject, 17, EFontWeight::Regular, Style.TextSecondary, true)];
        const auto Values = SNew(SHorizontalBox);
        if (bComparing)
        {
            Values->AddSlot().AutoWidth().VAlign(VAlign_Center)[PWUI::MakePx(BeforeText, bSmall ? 22 : 28, EFontWeight::Heading, Style.TextMuted)];
            Values->AddSlot().AutoWidth().VAlign(VAlign_Center).Padding(14, 0)[PWUI::MakePx(LOCTEXT("Arrow", "\u2192"), bSmall ? 20 : 26, EFontWeight::Regular, Style.Teal)];
        }
        Values->AddSlot().AutoWidth().VAlign(VAlign_Center)[PWUI::MakePx(AfterText, bSmall ? 27 : 38, EFontWeight::Heading, bComparing ? Style.TealBright : Style.TextPrimary)];
        Column->AddSlot().AutoHeight()[Values];
        const auto* Noted = After ? After : Before;
        if (Noted && !Noted->Note.IsEmpty())
            Column->AddSlot().AutoHeight().Padding(0, 2, 0, 0)[PWUI::MakePx(Noted->Note, 15, EFontWeight::Regular, Style.TextSecondary, true)];
    }
    return Column;
}

TSharedRef<SWidget> SPWTraitsPage::BuildRankBoxes(const FPWTraitDefinitionView& Definition)
{
    const auto& Style = PWUI::FStyle::Get();
    const auto Row = SNew(SHorizontalBox);
    for (const auto& Rank : Definition.Ranks)
    {
        if (Rank.Rank == 0 || Rank.Effects.IsEmpty()) continue;
        const int32 Number = Rank.Rank;
        const bool bHere = Proposal.ProposedRank == Number;
        const FText Value = Rank.Effects[0].Value;
        const TSharedRef<TWeakPtr<SButton>> Handle = MakeShared<TWeakPtr<SButton>>();
        TSharedPtr<SButton> Box;
        // The same choice as the diamonds, for the pointer only; the keyboard has the diamonds.
        SAssignNew(Box, SButton).ButtonStyle(&Style.NoButton).ContentPadding(0).IsFocusable(false)
            .OnClicked_Lambda([this, Number]() { Propose(SelectedIndex, Number); PWUI::FocusWhenReady(AsShared(), Selectors[SelectedIndex]); return FReply::Handled(); })
            [SNew(SPWPlate).Padding(FMargin(2, 7)).HAlign(HAlign_Center)
                .BorderImage_Lambda([Handle, bHere]() -> const FSlateBrush*
                {
                    const auto& S = PWUI::FStyle::Get();
                    const auto Pinned = Handle->Pin();
                    return bHere ? &S.BrushCardSelected : Pinned.IsValid() && Pinned->IsHovered() ? &S.BrushCardHover : &S.BrushInset;
                })
                [SNew(SVerticalBox)
                    + SVerticalBox::Slot().AutoHeight().HAlign(HAlign_Center)
                    [PWUI::MakePx(FText::Format(LOCTEXT("RankN", "Rank {0}"), FText::AsNumber(Number)), 14, EFontWeight::Medium, bHere ? Style.TealBright : Style.TextSecondary)]
                    + SVerticalBox::Slot().AutoHeight().HAlign(HAlign_Center)
                    [PWUI::MakePx(Value, Value.ToString().Len() > 6 ? 16 : 20, EFontWeight::Bold, bHere ? Style.TealBright : Style.TextPrimary)]]];
        *Handle = Box;
        Row->AddSlot().FillWidth(1).Padding(Row->NumSlots() > 0 ? 8 : 0, 0, 0, 0)[Box.ToSharedRef()];
    }
    return Row;
}

TSharedRef<SWidget> SPWTraitsPage::BuildLadder(const FPWTraitDefinitionView& Definition)
{
    const auto& Style = PWUI::FStyle::Get();
    const auto Column = SNew(SVerticalBox);
    for (const auto& Rank : Definition.Ranks)
    {
        Column->AddSlot().AutoHeight().Padding(0, 10, 0, 0)
        [PWUI::MakePx(FText::Format(LOCTEXT("LadderHead", "Rank {0} · {1} points"), FText::AsNumber(Rank.Rank), FText::AsNumber(Rank.CumulativeCost)), 16, EFontWeight::SemiBold, Style.Accent)];
        Column->AddSlot().AutoHeight()[PWUI::MakePx(Rank.Meaning, 16, EFontWeight::Regular, Style.TextPrimary, true)];
        for (const FText& Line : Rank.EffectLines) Column->AddSlot().AutoHeight()[PWUI::MakePx(Line, 15, EFontWeight::Regular, Style.TextSecondary, true)];
        if (Rank.EffectLines.IsEmpty()) Column->AddSlot().AutoHeight()[PWUI::MakePx(TiBaseline(), 15, EFontWeight::Regular, Style.TextSecondary, true)];
    }
    return Column;
}

TSharedRef<SWidget> SPWTraitsPage::BuildInspector()
{
    const auto* Creator = Model->GetSubsystem();
    if (!Creator || !Model->Traits.IsValidIndex(SelectedIndex)) return SNew(SBox);
    const auto Definition = Creator->GetTraitDefinition(Model->Traits[SelectedIndex].Id);
    if (!Definition.Ranks.IsValidIndex(Proposal.CurrentRank) || !Definition.Ranks.IsValidIndex(Proposal.ProposedRank)) return SNew(SBox);
    const auto& Style = PWUI::FStyle::Get();
    const auto& Now = Definition.Ranks[Proposal.CurrentRank];
    const auto& Then = Definition.Ranks[Proposal.ProposedRank];
    const bool bComparing = Now.Rank != Then.Rank;
    const auto RankText = [](const int32 Rank) { return FText::Format(LOCTEXT("RankN", "Rank {0}"), FText::AsNumber(Rank)); };
    const auto Content = SNew(SVerticalBox);
    const auto* InGroup = FindGroup(Definition.GroupId);
    Content->AddSlot().AutoHeight()
    [SNew(SHorizontalBox)
        + SHorizontalBox::Slot().AutoWidth().VAlign(VAlign_Center).Padding(0, 0, 18, 0)[PWUI::MakeIcon(Definition.Id, 66, FSlateColor(Style.Accent))]
        + SHorizontalBox::Slot().FillWidth(1).VAlign(VAlign_Center)
        [SNew(SVerticalBox)
            + SVerticalBox::Slot().AutoHeight()[PWUI::MakePx(Definition.DisplayName, 27, EFontWeight::Heading, Style.TextPrimary, true)]
            + SVerticalBox::Slot().AutoHeight()[PWUI::MakePx(InGroup ? InGroup->DisplayName : FText::GetEmpty(), 18, EFontWeight::SemiBold, Style.Accent, true)]]];

    LadderToggle = PWUI::MakeFormButton(bShowRanks ? LOCTEXT("Hide", "Hide all ranks") : LOCTEXT("Show", "Show all ranks"), PWUI::EButtonKind::Secondary,
        FOnClicked::CreateLambda([this]()
        {
            bShowRanks = !bShowRanks;
            RefreshInspector();
            PWUI::FocusWhenReady(AsShared(), LadderToggle);
            if (bNarrow) OnRevealInspector.ExecuteIfBound(Inspector);
            return FReply::Handled();
        }), true, 44, 16);
    const auto Framed = [this, &Content]()
    {
        return SNew(SBox).MinDesiredHeight(bNarrow ? 0.0f : TiPanelHeight)[PWUI::MakePanel(Content, bNarrow ? FMargin(24, 20) : FMargin(32, 24, 32, 26))];
    };
    if (bShowRanks)
    {
        // The list takes the place of the comparison, so opening it is always in view and moves nothing.
        Content->AddSlot().AutoHeight().HAlign(HAlign_Left).Padding(0, 14, 0, 4)[LadderToggle.ToSharedRef()];
        Content->AddSlot().AutoHeight()[BuildLadder(Definition)];
        return Framed();
    }

    const auto Compare = SNew(SHorizontalBox)
        + SHorizontalBox::Slot().FillWidth(.45f)
        [SNew(SVerticalBox)
            + SVerticalBox::Slot().AutoHeight()[PWUI::MakePx(LOCTEXT("Now", "Now"), 16, EFontWeight::Medium, Style.TextSecondary)]
            + SVerticalBox::Slot().AutoHeight()[PWUI::MakePx(RankText(Now.Rank), 29, EFontWeight::Heading, Style.TextPrimary)]];
    if (bComparing)
    {
        Compare->AddSlot().AutoWidth().VAlign(VAlign_Center).Padding(0, 0, 20, 0)[PWUI::MakePx(LOCTEXT("Arrow", "\u2192"), 34, EFontWeight::Regular, Style.Teal)];
        Compare->AddSlot().FillWidth(.55f)
        [SNew(SVerticalBox)
            + SVerticalBox::Slot().AutoHeight()[PWUI::MakePx(LOCTEXT("IfChosen", "If you choose this"), 16, EFontWeight::SemiBold, Style.Teal)]
            + SVerticalBox::Slot().AutoHeight()[PWUI::MakePx(RankText(Then.Rank), 29, EFontWeight::Heading, Style.TextPrimary)]];
    }
    else Compare->AddSlot().FillWidth(.55f).VAlign(VAlign_Bottom)
        [PWUI::MakePx(LOCTEXT("PickRank", "Choose another rank to compare it."), 16, EFontWeight::Regular, Style.TextSecondary, true)];
    Content->AddSlot().AutoHeight().Padding(0, 14, 0, 0)[Compare];
    Content->AddSlot().AutoHeight()[TiRule(10, 10)];
    Content->AddSlot().AutoHeight()[PWUI::MakePx(Then.Meaning, 20, EFontWeight::Medium, Style.TextPrimary, true)];
    Content->AddSlot().AutoHeight()[TiRule(10, 10)];
    Content->AddSlot().AutoHeight()[BuildEffects(Now, Then)];
    Content->AddSlot().AutoHeight()[TiRule(10, 10)];
    Content->AddSlot().AutoHeight()[BuildRankBoxes(Definition)];

    if (Definition.Id == FName(TEXT("household_resources")))
    {
        Content->AddSlot().AutoHeight().Padding(0, 12, 0, 0)[PWUI::MakePx(LOCTEXT("OpeningHome", "Your opening home"), 16, EFontWeight::SemiBold, Style.Accent)];
        Content->AddSlot().AutoHeight()[PWUI::MakePx(bNarrow ? Proposal.OpeningHome : Proposal.OpeningHomeName, bNarrow ? 15 : 17, EFontWeight::Medium, Style.TextPrimary, true)];
    }
    // From here down everything keeps its place at the foot of the panel.
    Content->AddSlot().FillHeight(1)[SNew(SBox)];

    FText Label = LOCTEXT("Spent", "Spent on this"), Amount = FText::Format(LOCTEXT("Points", "{0} points"), FText::AsNumber(Proposal.CurrentCost));
    if (Proposal.Charge > 0) { Label = LOCTEXT("Costs", "Costs"); Amount = FText::Format(LOCTEXT("Points", "{0} points"), FText::AsNumber(Proposal.Charge)); }
    else if (Proposal.Refund > 0) { Label = LOCTEXT("Returns", "Gives back"); Amount = FText::Format(LOCTEXT("Points", "{0} points"), FText::AsNumber(Proposal.Refund)); }
    // Why a rank cannot be had, in room that is always kept for it.
    if (!bNarrow || (bComparing && !Proposal.Message.IsEmpty()))
        Content->AddSlot().AutoHeight().Padding(0, 4, 0, 0)
        [SNew(SBox).MinDesiredHeight(bNarrow ? 0.0f : 46.0f).VAlign(VAlign_Bottom)
            [PWUI::MakePx(bComparing ? Proposal.Message : FText::GetEmpty(), 16, EFontWeight::Medium, Proposal.bCanApply ? Style.TextPrimary : Style.Danger, true)]];
    Content->AddSlot().AutoHeight().Padding(0, 8, 0, 0)
    [SNew(SHorizontalBox)
        + SHorizontalBox::Slot().AutoWidth().VAlign(VAlign_Center)[LadderToggle.ToSharedRef()]
        + SHorizontalBox::Slot().FillWidth(1).HAlign(HAlign_Right).VAlign(VAlign_Center).Padding(8, 0, 10, 0)[PWUI::MakePx(Label, 18, EFontWeight::Regular, Style.TextSecondary)]
        + SHorizontalBox::Slot().AutoWidth().VAlign(VAlign_Center)[PWUI::MakePx(Amount, 21, EFontWeight::Bold, Style.Accent)]];
    // The narrow page has the same button at the foot of the screen, always in view.
    Content->AddSlot().AutoHeight().Padding(0, 10, 0, 0)
    [PWUI::MakeFormButton(bComparing ? FText::Format(LOCTEXT("ApplyN", "Apply rank {0}"), FText::AsNumber(Then.Rank)) : LOCTEXT("Apply", "Apply rank"),
        PWUI::EButtonKind::Primary, FOnClicked::CreateLambda([this]() { ApplyRank(); return FReply::Handled(); }), bComparing && Proposal.bCanApply, 58, 21)];
    return Framed();
}

void SPWTraitsPage::RefreshInspector()
{
    if (Inspector.IsValid())
    {
        Inspector->SetContent(BuildInspector());
        PWUI::PlayMotion(InspectorTransition, AsShared());
    }
}

TSharedRef<SWidget> SPWTraitsPage::BuildBudget()
{
    const auto& Style = PWUI::FStyle::Get();
    const auto Row = SNew(SHorizontalBox)
        .RenderTransform_Lambda([this]() { return TOptional<FSlateRenderTransform>(FSlateRenderTransform(FVector2D(LastShake, 0.0))); });
    const auto Add = [&Row](const TSharedRef<SWidget>& Piece, const float Left) { Row->AddSlot().AutoWidth().VAlign(VAlign_Center).Padding(Left, 0, 0, 0)[Piece]; };
    Add(PWUI::MakePx(TAttribute<FText>::CreateLambda([this]()
    { return FText::Format(LOCTEXT("Used", "{0} / {1}"), FText::AsNumber(Model->Summary.Spent), FText::AsNumber(Model->Summary.TotalBudget)); }), 19, EFontWeight::Bold, Style.TextPrimary), 0);
    Add(PWUI::MakePx(LOCTEXT("PointsUsed", "points used"), 19, EFontWeight::Regular, Style.TextSecondary), 6);
    Add(PWUI::MakeShown(PWUI::MakeIcon(TEXT("tick"), 22, FSlateColor(Style.Success)), TAttribute<bool>::CreateLambda([this]() { return Model->Summary.Remaining == 0; })), 6);
    Add(SNew(SBox).HeightOverride(30)[PWUI::MakeUprightRule()], 24);
    Add(PWUI::MakePx(TAttribute<FText>::CreateLambda([this]()
    { return FText::Format(LOCTEXT("Slots", "Rank 4 used {0} / {1}"), FText::AsNumber(Model->Summary.RankFourCount), FText::AsNumber(Model->Summary.MaxRankFour)); }), 19, EFontWeight::Regular, Style.TextSecondary), 24);
    for (int32 Slot = 1; Slot <= Model->Summary.MaxRankFour; ++Slot)
    {
        const auto Pip = SNew(SBox)[PWUI::MakePip(TAttribute<bool>::CreateLambda([this, Slot]() { return Slot <= Model->Summary.RankFourCount; }))];
        const TAttribute<FText> Says = TAttribute<FText>::CreateLambda([this, Slot]()
        { return FText::Format(LOCTEXT("Slot", "Rank 4 slot {0}: {1}"), FText::AsNumber(Slot), Slot <= Model->Summary.RankFourCount ? LOCTEXT("SlotUsed", "Used") : LOCTEXT("SlotFree", "Available")); });
        Pip->SetToolTip(PWUI::MakeTip(Says));
#if WITH_ACCESSIBILITY
        Pip->SetAccessibleBehavior(EAccessibleBehavior::Custom, Says);
#endif
        Add(Pip, Slot == 1 ? 14 : 2);
    }
    // The narrow inspector can be taller than the body viewport. Keep its action available beside the points.
    Row->AddSlot().AutoWidth().VAlign(VAlign_Center).Padding(20, 0, 0, 0)
    [PWUI::MakeShown(PWUI::MakeFormButton(TAttribute<FText>::CreateLambda([this]()
        {
            if (Proposal.Charge > 0) return FText::Format(LOCTEXT("StickyCharge", "Apply rank: \u2212{0}"), FText::AsNumber(Proposal.Charge));
            if (Proposal.Refund > 0) return FText::Format(LOCTEXT("StickyRefund", "Apply rank: +{0}"), FText::AsNumber(Proposal.Refund));
            return LOCTEXT("Apply", "Apply rank");
        }), PWUI::EButtonKind::Primary, FOnClicked::CreateLambda([this]() { ApplyRank(); return FReply::Handled(); }),
        TAttribute<bool>::CreateLambda([this]() { return Proposal.CurrentRank != Proposal.ProposedRank && Proposal.bCanApply; }), 44, 17),
        TAttribute<bool>::CreateLambda([this]() { return bNarrow; }))];
    return Row;
}

#undef LOCTEXT_NAMESPACE
