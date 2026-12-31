#include "UI/SPWRankSelector.h"

#include "Framework/Application/SlateApplication.h"
#include "Input/Events.h"
#include "Input/NavigationReply.h"
#include "InputCoreTypes.h"
#include "UI/PWPieces.h"
#include "UI/PWStyle.h"
#include "Widgets/Input/SButton.h"
#include "Widgets/Layout/SBox.h"
#include "Widgets/SBoxPanel.h"
#include "Widgets/SOverlay.h"
#include "Widgets/Text/STextBlock.h"

#define LOCTEXT_NAMESPACE "PerfectWorldRankSelector"

namespace
{
class SPWRankPosition final : public SPWOwnFocusButton
{
public:
    virtual FReply OnAnalogValueChanged(const FGeometry& Geometry, const FAnalogInputEvent& Event) override
    {
        // Bubble these axes to the composite before SWidget converts them into navigation.
        if (Event.GetKey() == EKeys::Gamepad_LeftX || Event.GetKey() == EKeys::Gamepad_LeftY)
            return FReply::Unhandled();
        return SButton::OnAnalogValueChanged(Geometry, Event);
    }
};
}

void SPWRankSelector::Construct(const FArguments& InArgs)
{
    CurrentRank = InArgs._CurrentRank;
    ProposedRank = InArgs._ProposedRank;
    OnInspect = InArgs._OnInspect;
    OnPropose = InArgs._OnPropose;
    OnApply = InArgs._OnApply;
    OnCancel = InArgs._OnCancel;
    OnMoveRow = InArgs._OnMoveRow;
    OnTraverse = InArgs._OnTraverse;
    OnAnalogGate = InArgs._OnAnalogGate;
    Costs = InArgs._Costs;
    Positions.Reset();

    const TSharedRef<SHorizontalBox> PositionRow = SNew(SHorizontalBox);
    for (int32 Rank = 0; Rank <= 4; ++Rank) PositionRow->AddSlot().AutoWidth().Padding(1.0f, 0.0f)[BuildPosition(Rank)];
    ChildSlot[PositionRow];
}

TSharedRef<SWidget> SPWRankSelector::BuildPosition(int32 Rank)
{
    const TSharedRef<TWeakPtr<SButton>> Handle = MakeShared<TWeakPtr<SButton>>();
    TSharedPtr<SButton> Button;
    SAssignNew(Button, SPWRankPosition)
        .ButtonStyle(&PWUI::FStyle::Get().NoButton)
        .ContentPadding(0.0f)
        .IsFocusable(true)
        .AccessibleText_Lambda([this, Rank]()
        {
            const bool bCurrent = CurrentRank.Get(0) == Rank;
            const bool bProposed = ProposedRank.Get(0) == Rank;
            if (bCurrent && bProposed)
            {
                return FText::Format(LOCTEXT("AccessibleCurrentProposed", "Rank {0}, Current rank, Selected"),
                                     FText::AsNumber(Rank));
            }
            if (bCurrent)
            {
                return FText::Format(LOCTEXT("AccessibleCurrent", "Rank {0}, Current rank, Selected"), FText::AsNumber(Rank));
            }
            if (bProposed)
            {
                return FText::Format(LOCTEXT("AccessibleProposed", "Rank {0}, Proposed"), FText::AsNumber(Rank));
            }
            return FText::Format(LOCTEXT("AccessibleRank", "Rank {0}"), FText::AsNumber(Rank));
        })
        .OnClicked_Lambda([this, Rank]() { return FocusAndPropose(Rank); })
        [
            SNew(SVerticalBox)
            + SVerticalBox::Slot().AutoHeight()
            [
                SNew(SBox).WidthOverride(60.0f).HeightOverride(60.0f)
                [
                    SNew(SOverlay)
                    + SOverlay::Slot().HAlign(HAlign_Center).VAlign(VAlign_Center)
                    [
                        PWUI::MakeDiamond(TAttribute<PWUI::EDiamond>::CreateLambda([this, Rank]()
                        {
                            // Brass is what the player has, teal what is being looked at, an outline what would be given back.
                            const int32 Now = CurrentRank.Get(0), Then = ProposedRank.Get(0);
                            if (Rank == Then && Then != Now) return PWUI::EDiamond::Proposed;
                            if (Rank == 0) return Now == 0 ? PWUI::EDiamond::OffHere : PWUI::EDiamond::Off;
                            if (Rank <= FMath::Min(Now, Then)) return PWUI::EDiamond::Owned;
                            return Rank <= Now ? PWUI::EDiamond::OffHere : PWUI::EDiamond::Off;
                        }), FText::AsNumber(Rank), 52.0f)
                    ]
                    + SOverlay::Slot()
                    [
                        SNew(SPWPicture).Path(FName(TEXT("Look/diamond_ring"))).Size(FVector2D(60.0, 60.0))
                        .Tint_Lambda([Handle]()
                        {
                            const TSharedPtr<SButton> Position = Handle->Pin();
                            if (!Position.IsValid()) return FSlateColor(FLinearColor::Transparent);
                            if (Position->HasKeyboardFocus()) return FSlateColor(FLinearColor::White);
                            return FSlateColor(PWUI::FStyle::Get().AccentBright.CopyWithNewOpacity(Position->IsPressed() ? 1.0f : Position->IsHovered() ? 0.7f : 0.0f));
                        })
                    ]
                ]
            ]
            + SVerticalBox::Slot().AutoHeight().HAlign(HAlign_Center)
            [
                SNew(STextBlock)
                .Text(Costs.IsValidIndex(Rank) ? FText::AsNumber(Costs[Rank]) : FText::GetEmpty())
                .Font(PWUI::FontPx(14.0f, PWUI::EFontWeight::Medium))
                .ColorAndOpacity_Lambda([this, Rank]()
                {
                    return FSlateColor(ProposedRank.Get(0) == Rank ? PWUI::FStyle::Get().TextPrimary : PWUI::FStyle::Get().TextMuted);
                })
            ]
        ];
    *Handle = Button;
    Positions.Add(Button);
    return Button.ToSharedRef();
}

void SPWRankSelector::Tick(const FGeometry& Geometry, const double Time, const float Delta)
{
    SCompoundWidget::Tick(Geometry, Time, Delta);
    // A cancelled proposal, an undo or a starting background changes the rank from outside: the focus ring goes with it.
    const int32 Rank = ProposedRank.Get(0);
    if (ShownRank == INDEX_NONE) ShownRank = Rank;
    // Changed while the drawer had focus: it is put right once, when focus comes back.
    if (ShownRank == Rank || !HasFocusedDescendants()) return;
    ShownRank = Rank;
    FocusPosition(Rank, EFocusCause::SetDirectly);
}

FReply SPWRankSelector::OnFocusReceived(const FGeometry& Geometry, const FFocusEvent& FocusEvent)
{
    OnInspect.ExecuteIfBound();
    const int32 Rank = FMath::Clamp(ProposedRank.Get(0), 0, Positions.Num() - 1);
    return Positions.IsValidIndex(Rank)
        ? FReply::Handled().SetUserFocus(Positions[Rank].ToSharedRef(), FocusEvent.GetCause())
        : FReply::Handled();
}

FReply SPWRankSelector::OnPreviewKeyDown(const FGeometry& Geometry, const FKeyEvent& Event)
{
    // Rank buttons are true accessible focus targets, but the composite owns their keyboard behavior.
    // Handling Accept here prevents SButton from arming a second click for key release.
    if (Event.GetKey() == EKeys::Tab)
    {
        if (Event.IsRepeat()) return FReply::Handled();
        if (OnTraverse.IsBound())
            if (const auto Target = OnTraverse.Execute(Event.IsShiftDown()))
                return FReply::Handled().SetUserFocus(Target.ToSharedRef(), EFocusCause::Navigation);
        return FReply::Handled();
    }
    return OnKeyDown(Geometry, Event);
}

FReply SPWRankSelector::OnKeyDown(const FGeometry& Geometry, const FKeyEvent& Event)
{
    const FKey Key = Event.GetKey();
    if (Event.IsRepeat() && (Key == EKeys::Left || Key == EKeys::Right || Key == EKeys::Up || Key == EKeys::Down ||
        Key == EKeys::Gamepad_DPad_Left || Key == EKeys::Gamepad_DPad_Right ||
        Key == EKeys::Gamepad_DPad_Up || Key == EKeys::Gamepad_DPad_Down)) return FReply::Handled();
    if (Key == EKeys::Left || Key == EKeys::Gamepad_DPad_Left)
    {
        const int32 Rank = FMath::Clamp(ProposedRank.Get(0) - 1, 0, 4);
        FocusPosition(Rank, EFocusCause::Navigation);
        return Propose(Rank);
    }
    if (Key == EKeys::Right || Key == EKeys::Gamepad_DPad_Right)
    {
        const int32 Rank = FMath::Clamp(ProposedRank.Get(0) + 1, 0, 4);
        FocusPosition(Rank, EFocusCause::Navigation);
        return Propose(Rank);
    }
    if (Key == EKeys::Up || Key == EKeys::Gamepad_DPad_Up)
    {
        OnMoveRow.ExecuteIfBound(-1);
        return FReply::Handled();
    }
    if (Key == EKeys::Down || Key == EKeys::Gamepad_DPad_Down)
    {
        OnMoveRow.ExecuteIfBound(1);
        return FReply::Handled();
    }
    if (IsActivationKey(Key))
    {
        if (!Event.IsRepeat()) OnApply.ExecuteIfBound();
        return FReply::Handled();
    }
    if (Key == EKeys::Escape || Key == EKeys::Gamepad_FaceButton_Right)
    {
        if (!HasPendingProposal()) return FReply::Unhandled();
        if (!Event.IsRepeat()) OnCancel.ExecuteIfBound();
        return FReply::Handled();
    }
    return SCompoundWidget::OnKeyDown(Geometry, Event);
}

FReply SPWRankSelector::OnKeyUp(const FGeometry& Geometry, const FKeyEvent& Event)
{
    // The activation belongs to this composite until release, so it cannot reach a rebuilt row underneath it.
    if (IsActivationKey(Event.GetKey())) return FReply::Handled();
    return SCompoundWidget::OnKeyUp(Geometry, Event);
}

FReply SPWRankSelector::OnAnalogValueChanged(const FGeometry& Geometry, const FAnalogInputEvent& Event)
{
    const float Value = Event.GetAnalogValue();
    if (Event.GetKey() == EKeys::Gamepad_LeftX)
    {
        if (OnAnalogGate.IsBound() && OnAnalogGate.Execute(true, Value))
        {
            const int32 Rank = FMath::Clamp(ProposedRank.Get(0) + (Value < 0.0f ? -1 : 1), 0, 4);
            FocusPosition(Rank, EFocusCause::Navigation);
            return Propose(Rank);
        }
        return FReply::Handled();
    }
    if (Event.GetKey() == EKeys::Gamepad_LeftY)
    {
        if (OnAnalogGate.IsBound() && OnAnalogGate.Execute(false, Value))
        {
            OnMoveRow.ExecuteIfBound(Value > 0.0f ? -1 : 1);
        }
        return FReply::Handled();
    }
    return SCompoundWidget::OnAnalogValueChanged(Geometry, Event);
}

FNavigationReply SPWRankSelector::OnNavigation(const FGeometry& Geometry, const FNavigationEvent& Event)
{
    // Treat the five roving descendants as one Tab stop: sequential traversal escapes this subtree.
    if (Event.GetNavigationType() == EUINavigation::Next || Event.GetNavigationType() == EUINavigation::Previous)
    {
        return OnTraverse.IsBound()
            ? FNavigationReply::Explicit(OnTraverse.Execute(Event.GetNavigationType() == EUINavigation::Previous))
            : FNavigationReply::Stop();
    }
    return FNavigationReply::Stop();
}

FReply SPWRankSelector::Propose(int32 Rank)
{
    OnPropose.ExecuteIfBound(FMath::Clamp(Rank, 0, 4));
    return FReply::Handled();
}

FReply SPWRankSelector::FocusAndPropose(int32 Rank)
{
    FocusPosition(Rank, EFocusCause::Mouse);
    OnInspect.ExecuteIfBound();
    return Propose(Rank);
}

void SPWRankSelector::FocusPosition(int32 Rank, EFocusCause Cause)
{
    if (FSlateApplication::IsInitialized() && Positions.IsValidIndex(Rank))
    {
        FSlateApplication::Get().SetKeyboardFocus(Positions[Rank], Cause);
    }
}

bool SPWRankSelector::HasPendingProposal() const
{
    return ProposedRank.Get(0) != CurrentRank.Get(0);
}

bool SPWRankSelector::IsActivationKey(const FKey& Key) const
{
    return Key == EKeys::Enter || Key == EKeys::Gamepad_FaceButton_Bottom;
}

#undef LOCTEXT_NAMESPACE
