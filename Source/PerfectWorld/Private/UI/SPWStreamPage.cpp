#include "UI/SPWStreamPage.h"

#include "Framework/Application/SlateApplication.h"
#include "Input/Events.h"
#include "Input/NavigationReply.h"
#include "InputCoreTypes.h"
#include "UI/PWCreationModel.h"
#include "UI/PWForm.h"
#include "UI/PWPieces.h"
#include "UI/PWStyle.h"
#include "UI/PWWidgets.h"
#include "Widgets/Images/SImage.h"
#include "Widgets/Input/SEditableTextBox.h"
#include "Widgets/Layout/SBox.h"
#include "Widgets/SBoxPanel.h"
#include "Widgets/Text/STextBlock.h"

#define LOCTEXT_NAMESPACE "PerfectWorldStreamPage"


void SPWStreamPage::Construct(const FArguments& InArgs, const TSharedRef<FPWCreationModel>& InModel)
{
    Model = InModel;
    NarrowLayout = InArgs._NarrowLayout;
    OnFocusDetails = InArgs._OnFocusDetails;
    OnFocusFooter = InArgs._OnFocusFooter;
    DetailReveal = DetailTransition.AddCurve(0, .16f, ECurveEaseFunction::CubicOut);
    const PWUI::FLimitedText Reason = PWUI::MakeLimitedText(Model->SchoolReason, LOCTEXT("ReasonHint", "What draws you to this stream?"),
        Model->Identity.MaxReasonCharacters, true, [this](const FString& Value) { KeepReason(Value); });
    ReasonBox = Reason.Box;
    ReasonNote = Reason.Note;
    for (int32 Index = 0; Index < Model->Streams.Num(); ++Index) Cards.Add(BuildCard(Index));
    Details = BuildDetails();
    SAssignNew(Root, SVerticalBox);
    ChildSlot[Root.ToSharedRef()];
    RebuildLayout(false);
}

void SPWStreamPage::Tick(const FGeometry& AllottedGeometry, double InCurrentTime, float InDeltaTime)
{
    SCompoundWidget::Tick(AllottedGeometry, InCurrentTime, InDeltaTime);
    if (PWUI::IsReducedMotion()) DetailTransition.JumpToEnd();
    if (LastStream != SelectedStreamId())
    {
        LastStream = SelectedStreamId();
        PopulateSampleRows();
        PWUI::PlayMotion(DetailTransition, AsShared());
    }
    Details->SetRenderOpacity(0.4f + 0.6f * PWUI::MotionLerp(DetailReveal.GetLerp()));
    const bool bShouldBeNarrow = NarrowLayout.Get(AllottedGeometry.GetLocalSize().X < 1280.0f);
    if (!bLayoutInitialized || bShouldBeNarrow != bNarrow) RebuildLayout(bShouldBeNarrow);
}

void SPWStreamPage::RebuildLayout(bool bUseNarrowLayout)
{
    TSharedPtr<SWidget> Focused = FSlateApplication::Get().GetKeyboardFocusedWidget();
    bNarrow = bUseNarrowLayout;
    bLayoutInitialized = true;
    Root->ClearChildren();
    Details.Reset();
    Details = BuildDetails();
    const PWUI::FStyle& Style = PWUI::FStyle::Get();
    if (bNarrow)
    {
        const TSharedRef<SVerticalBox> Body = SNew(SVerticalBox);
        for (const TSharedPtr<SWidget>& Card : Cards) Body->AddSlot().AutoHeight().Padding(0, 0, 0, 8)[Card.ToSharedRef()];
        Body->AddSlot().AutoHeight()[PWUI::MakePx(TAttribute<FText>::CreateLambda([this]() { return StreamProblem; }), 18, PWUI::EFontWeight::SemiBold, Style.Error, true)];
        Body->AddSlot().AutoHeight().Padding(0, 10, 0, 0)[Details.ToSharedRef()];
        Root->AddSlot().AutoHeight()[Body];
    }
    else
    {
        const TSharedRef<SHorizontalBox> CardRow = SNew(SHorizontalBox);
        for (int32 Index = 0; Index < Cards.Num(); ++Index) CardRow->AddSlot().FillWidth(1).Padding(Index == 0 ? 0 : 20, 0, 0, 0)[Cards[Index].ToSharedRef()];
        Root->AddSlot().AutoHeight().Padding(0, 8, 0, 0)[CardRow];
        Root->AddSlot().AutoHeight()[PWUI::MakePx(TAttribute<FText>::CreateLambda([this]() { return StreamProblem; }), 18, PWUI::EFontWeight::SemiBold, Style.Error, true)];
        Root->AddSlot().AutoHeight().Padding(0, 28, 0, 0)[Details.ToSharedRef()];
    }
    if (Focused.IsValid()) FSlateApplication::Get().SetKeyboardFocus(Focused, EFocusCause::SetDirectly);
}

FReply SPWStreamPage::OnKeyDown(const FGeometry& MyGeometry, const FKeyEvent& InKeyEvent)
{
    const FKey Key = InKeyEvent.GetKey();
    int32 FocusedIndex = INDEX_NONE;
    for (int32 Index = 0; Index < Cards.Num(); ++Index)
    {
        if (Cards[Index]->HasKeyboardFocus() || Cards[Index]->HasFocusedDescendants()) FocusedIndex = Index;
    }
    const bool bCardDirection = bNarrow
        ? (Key == EKeys::Up || Key == EKeys::Down || Key == EKeys::Gamepad_DPad_Up || Key == EKeys::Gamepad_DPad_Down)
        : (Key == EKeys::Left || Key == EKeys::Right || Key == EKeys::Gamepad_DPad_Left || Key == EKeys::Gamepad_DPad_Right);
    if (bCardDirection && FocusedIndex != INDEX_NONE)
    {
        const bool bForward = Key == EKeys::Down || Key == EKeys::Right || Key == EKeys::Gamepad_DPad_Down || Key == EKeys::Gamepad_DPad_Right;
        FSlateApplication::Get().SetKeyboardFocus(Cards[(FocusedIndex + (bForward ? 1 : -1) + Cards.Num()) % Cards.Num()], EFocusCause::Navigation);
        return FReply::Handled();
    }
    if (Key == EKeys::F6)
    {
        TSharedPtr<SWidget> Target;
        if (FocusedIndex != INDEX_NONE) Target = ReasonBox;
        else if (Cards.Num()) Target = Cards[0];
        if (Target.IsValid()) FSlateApplication::Get().SetKeyboardFocus(Target, EFocusCause::Navigation);
        return FReply::Handled();
    }
    return SCompoundWidget::OnKeyDown(MyGeometry, InKeyEvent);
}

TSharedRef<SWidget> SPWStreamPage::BuildCard(int32 Index)
{
    const PWUI::FStyle& Style = PWUI::FStyle::Get();
    const FPWStreamView& Stream = Model->Streams[Index];
    const FName Id = Stream.Id;
    const TSharedRef<SWidget> Content = SNew(SHorizontalBox)
        + SHorizontalBox::Slot().AutoWidth().VAlign(VAlign_Center).Padding(0, 0, 24, 0)[PWUI::MakeIconTile(Id, 92, 60)]
        + SHorizontalBox::Slot().FillWidth(1).VAlign(VAlign_Center)
        [SNew(SVerticalBox)
            + SVerticalBox::Slot().AutoHeight()[PWUI::MakePx(Stream.DisplayName, 30, PWUI::EFontWeight::Heading, Style.TextPrimary, true)]
            + SVerticalBox::Slot().AutoHeight().Padding(0, 2, 0, 0)[PWUI::MakePx(Stream.CardSummary.IsEmpty() ? Stream.TimetableSummary : Stream.CardSummary, 18, PWUI::EFontWeight::Regular, Style.TextSecondary, true)]];
    CardContents.Add(Content);
    return PWUI::MakeContentButton(SNew(SBox).MinDesiredHeight_Lambda([this]()
        {
            float Height = bNarrow ? 92.f : 124.f;
            for (const auto& Item : CardContents) Height = FMath::Max(Height, static_cast<float>(Item->GetDesiredSize().Y));
            return Height;
        })[Content], PWUI::EButtonKind::Card,
        FOnClicked::CreateLambda([this, Id]()
        {
            const FString Reason = ReasonBox.IsValid() ? ReasonBox->GetText().ToString() : Model->SchoolReason;
            const bool bApplied = Model->Edit([Id, Reason](UPerfectWorldCharacterCreatorSubsystem& Creator) { return Creator.SetSchoolStream(Id, Reason); });
            StreamProblem = bApplied ? FText::GetEmpty() : Model->Message;
            return FReply::Handled();
        }), TAttribute<bool>::CreateLambda([this, Index]() { return Model->Streams.IsValidIndex(Index) && Model->Streams[Index].bSelected; }), true, FMargin(26, 20));
}

TSharedRef<SWidget> SPWStreamPage::BuildDetails()
{
    const PWUI::FStyle& Style = PWUI::FStyle::Get();
    // The sample day is core-authored. When the view carries none, the whole region collapses:
    // a timetable summary is never relabelled as a sample day.
    const auto HasSampleDay = [this]()
    {
        const FPWStreamView* Stream = SelectedStream();
        return Stream && !Stream->SampleDay.IsEmpty();
    };
    const auto TextOf = [this](FText FPWStreamView::* Member)
    {
        return TAttribute<FText>::CreateLambda([this, Member]() { const FPWStreamView* Stream = SelectedStream(); return Stream ? Stream->*Member : FText::GetEmpty(); });
    };
    const auto VisibleWhenNotEmpty = [this](FText FPWStreamView::* Member)
    {
        return TAttribute<EVisibility>::CreateLambda([this, Member]() { const FPWStreamView* Stream = SelectedStream(); return Stream && !(Stream->*Member).IsEmpty() ? EVisibility::Visible : EVisibility::Collapsed; });
    };
    SAssignNew(SampleRowsBox, SVerticalBox);
    PopulateSampleRows();
    SampleDayRegion = SNew(SBox).Visibility_Lambda([HasSampleDay]() { return HasSampleDay() ? EVisibility::Visible : EVisibility::Collapsed; })
        [PWUI::MakePanel(SNew(SVerticalBox)
            + SVerticalBox::Slot().AutoHeight()[PWUI::MakePx(LOCTEXT("SampleHeading", "A sample school day"), 27, PWUI::EFontWeight::Heading, Style.TextPrimary)]
            + SVerticalBox::Slot().AutoHeight().Padding(0, 6, 0, 0)[SNew(SBox).Visibility(VisibleWhenNotEmpty(&FPWStreamView::SampleDayCaption))
                [PWUI::MakePx(TextOf(&FPWStreamView::SampleDayCaption), 16, PWUI::EFontWeight::Regular, Style.TextSecondary, true)]]
            + SVerticalBox::Slot().AutoHeight().Padding(0, 22, 0, 0)[SampleRowsBox.ToSharedRef()]
            + SVerticalBox::Slot().AutoHeight().Padding(0, 22, 0, 0)[SNew(SBox).Visibility(VisibleWhenNotEmpty(&FPWStreamView::ClosingCaption))
                [PWUI::MakePx(TextOf(&FPWStreamView::ClosingCaption), 18, PWUI::EFontWeight::Regular, Style.TextSecondary, true)]], bNarrow ? FMargin(24, 18) : FMargin(36, 28))];
    const TSharedRef<SWidget> ReasonPanel = PWUI::MakePanel(SNew(SVerticalBox)
            + SVerticalBox::Slot().AutoHeight()[SNew(SBox).Visibility(VisibleWhenNotEmpty(&FPWStreamView::RouteHeading))
                [PWUI::MakePx(TextOf(&FPWStreamView::RouteHeading), 27, PWUI::EFontWeight::Heading, Style.TextPrimary)]]
            + SVerticalBox::Slot().AutoHeight().Padding(0, 6, 0, 0)[SNew(SBox).Visibility(VisibleWhenNotEmpty(&FPWStreamView::EqualStartingXPText))
                [PWUI::MakePx(TextOf(&FPWStreamView::EqualStartingXPText), 19, PWUI::EFontWeight::Regular, Style.TextSecondary, true)]]
            + SVerticalBox::Slot().AutoHeight().Padding(0, 6, 0, 0)[SNew(SBox).Visibility(VisibleWhenNotEmpty(&FPWStreamView::RouteFlexibilityText))
                [PWUI::MakePx(TextOf(&FPWStreamView::RouteFlexibilityText), 19, PWUI::EFontWeight::Regular, Style.TextSecondary, true)]]
            + SVerticalBox::Slot().AutoHeight().Padding(0, 16, 0, 6)[PWUI::MakePx(LOCTEXT("ReasonLabel", "Your reason (optional)"), 18, PWUI::EFontWeight::SemiBold, Style.Accent)]
            + SVerticalBox::Slot().AutoHeight()[ReasonBox.ToSharedRef()]
            + SVerticalBox::Slot().AutoHeight()[ReasonNote.ToSharedRef()]
            + SVerticalBox::Slot().AutoHeight()[PWUI::MakePx(LOCTEXT("ReasonHelper", "This is your note. It does not change your stats."), 16, PWUI::EFontWeight::Regular, Style.TextSecondary, true)]
            + SVerticalBox::Slot().AutoHeight().Padding(0, 8, 0, 0)[PWUI::MakePx(TAttribute<FText>::CreateLambda([this]() { return ReasonProblem; }), 18, PWUI::EFontWeight::SemiBold, Style.Error, true)], bNarrow ? FMargin(24, 18) : FMargin(36, 28));
    if (bNarrow) return SNew(SVerticalBox)
        + SVerticalBox::Slot().AutoHeight()[SampleDayRegion.ToSharedRef()]
        + SVerticalBox::Slot().AutoHeight().Padding(0, 14, 0, 0)[ReasonPanel];
    return SNew(SHorizontalBox)
        + SHorizontalBox::Slot().FillWidth(.6f).Padding(0, 0, 28, 0)[SampleDayRegion.ToSharedRef()]
        + SHorizontalBox::Slot().FillWidth(.4f)[ReasonPanel];
}

void SPWStreamPage::PopulateSampleRows()
{
    if (!SampleRowsBox.IsValid()) return;
    const PWUI::FStyle& Style = PWUI::FStyle::Get();
    SampleRowsBox->ClearChildren();
    const FPWStreamView* Stream = SelectedStream();
    if (!Stream) return;
    // Four moments of the day on one line; down the page where there is no room across it.
    const int32 Count = Stream->SampleDay.Num();
    const TSharedRef<SHorizontalBox> Across = SNew(SHorizontalBox);
    for (int32 Index = 0; Index < Count; ++Index)
    {
        const FPWStreamSampleDayView& Row = Stream->SampleDay[Index];
        const TSharedRef<SWidget> Words = SNew(SVerticalBox)
            + SVerticalBox::Slot().AutoHeight()[PWUI::MakePx(Row.Label, 20, PWUI::EFontWeight::SemiBold, Style.TextPrimary, true)]
            + SVerticalBox::Slot().AutoHeight()[PWUI::MakePx(Row.Description, 18, PWUI::EFontWeight::Regular, Style.TextSecondary, true)];
        if (bNarrow)
        {
            SampleRowsBox->AddSlot().AutoHeight().Padding(0, 0, 0, 12)
            [SNew(SHorizontalBox)
                + SHorizontalBox::Slot().AutoWidth().VAlign(VAlign_Top).Padding(0, 8, 16, 0)[PWUI::MakeMark()]
                + SHorizontalBox::Slot().FillWidth(1)[Words]];
            continue;
        }
        Across->AddSlot().FillWidth(1)
        [SNew(SVerticalBox)
            + SVerticalBox::Slot().AutoHeight().Padding(0, 0, 0, 12)
            [SNew(SHorizontalBox)
                + SHorizontalBox::Slot().AutoWidth()[PWUI::MakeMark()]
                + SHorizontalBox::Slot().FillWidth(1).VAlign(VAlign_Center).Padding(8, 0)
                [SNew(SBox).HeightOverride(1.5f)[SNew(SImage).Image(Index + 1 < Count ? &Style.BrushRule : FStyleDefaults::GetNoBrush())]]]
            + SVerticalBox::Slot().AutoHeight().Padding(0, 0, 24, 0)[Words]];
    }
    if (!bNarrow) SampleRowsBox->AddSlot().AutoHeight()[Across];
}

void SPWStreamPage::KeepReason(const FString& Reason)
{
    const FName Id = SelectedStreamId();
    const bool bApplied = Model->Edit([Id, Reason](UPerfectWorldCharacterCreatorSubsystem& Creator) { return Creator.SetSchoolStream(Id, Reason); });
    ReasonProblem = bApplied ? FText::GetEmpty() : Model->Message;
}

TSharedPtr<SWidget> SPWStreamPage::GetChosenCard() const
{
    for (int32 Index = 0; Index < Cards.Num(); ++Index)
        if (Model->Streams.IsValidIndex(Index) && Model->Streams[Index].bSelected) return Cards[Index];
    return Cards.IsEmpty() ? nullptr : Cards[0];
}

FName SPWStreamPage::SelectedStreamId() const
{
    for (const FPWStreamView& Stream : Model->Streams) if (Stream.bSelected) return Stream.Id;
    return Model->Streams.Num() > 0 ? Model->Streams[0].Id : NAME_None;
}

const FPWStreamView* SPWStreamPage::SelectedStream() const
{
    for (const FPWStreamView& Stream : Model->Streams) if (Stream.bSelected) return &Stream;
    return Model->Streams.Num() > 0 ? &Model->Streams[0] : nullptr;
}

FNavigationReply SPWStreamPage::OnNavigation(const FGeometry& Geometry, const FNavigationEvent& Event)
{
    const auto Direction = Event.GetNavigationType();
    const bool bAlongCards = bNarrow ? Direction == EUINavigation::Up || Direction == EUINavigation::Down
        : Direction == EUINavigation::Left || Direction == EUINavigation::Right;
    if (bAlongCards) for (int32 Index = 0; Index < Cards.Num(); ++Index)
        if (Cards[Index]->HasKeyboardFocus() || Cards[Index]->HasFocusedDescendants())
        {
            const bool bForward = Direction == EUINavigation::Down || Direction == EUINavigation::Right;
            return FNavigationReply::Explicit(Cards[(Index + (bForward ? 1 : Cards.Num() - 1)) % Cards.Num()]);
        }
    return SCompoundWidget::OnNavigation(Geometry, Event);
}

void SPWStreamPage::FocusRegion(bool bReverse, bool bFromFooter)
{
    for (const auto& Card : Cards) if (Card->HasKeyboardFocus() || Card->HasFocusedDescendants()) Region = 0;
    if (ReasonBox->HasKeyboardFocus() || ReasonBox->HasFocusedDescendants()) Region = 2;
    if (bFromFooter) Region = 3;
    Region = (Region + (bReverse ? 3 : 1)) % 4;
    if (Region == 1) OnFocusDetails.ExecuteIfBound(SampleDayRegion);
    else if (Region == 2) PWUI::FocusWhenReady(AsShared(), ReasonBox);
    else if (Region == 3) OnFocusFooter.ExecuteIfBound();
    else if (!Cards.IsEmpty()) PWUI::FocusWhenReady(AsShared(), Cards[0]);
}

#undef LOCTEXT_NAMESPACE
