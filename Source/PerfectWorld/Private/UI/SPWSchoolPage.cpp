#include "UI/SPWSchoolPage.h"

#include "Framework/Application/SlateApplication.h"
#include "Input/Events.h"
#include "Input/NavigationReply.h"
#include "InputCoreTypes.h"
#include "UI/PWCreationModel.h"
#include "UI/PWForm.h"
#include "UI/PWPieces.h"
#include "UI/PWSchoolWords.h"
#include "UI/PWStyle.h"
#include "UI/PWWidgets.h"
#include "Widgets/Input/SButton.h"
#include "Widgets/Layout/SBox.h"
#include "Widgets/Layout/SScrollBox.h"
#include "Widgets/Layout/SWrapBox.h"
#include "Widgets/SBoxPanel.h"
#include "Widgets/SOverlay.h"
#include "Widgets/Text/STextBlock.h"

#define LOCTEXT_NAMESPACE "PerfectWorldSchoolPage"

namespace
{
constexpr int32 SpColumns = 3;      // of the wide list
constexpr float SpGap = 12.0f;
constexpr float SpWideCard = 145.0f; // four rows stand on a full page without scrolling

bool SpHasFocus(const TSharedPtr<SWidget>& Widget) { return Widget.IsValid() && (Widget->HasKeyboardFocus() || Widget->HasFocusedDescendants()); }

void SpFocus(const TSharedPtr<SWidget>& Widget)
{
    if (Widget.IsValid() && FSlateApplication::IsInitialized()) FSlateApplication::Get().SetKeyboardFocus(Widget, EFocusCause::Navigation);
}
} // namespace

void SPWSchoolPage::Construct(const FArguments& InArgs, const TSharedRef<FPWCreationModel>& InModel)
{
    Model = InModel;
    FlowSize = InArgs._FlowSize;
    Viewport = InArgs._Viewport;
    OnFocusFooter = InArgs._OnFocusFooter;
    OnReveal = InArgs._OnReveal;
    DetailReveal = DetailTransition.AddCurve(0.0f, 0.16f, ECurveEaseFunction::CubicOut);
    ChildSlot[SAssignNew(Root, SVerticalBox)];
    if (const FPWSchoolView* Chosen = Model->SchoolChoice.Selected()) LookingAt = Chosen->Id;
    Rebuild();
    DetailTransition.JumpToEnd();
}

SPWSchoolPage::ELayout SPWSchoolPage::LayoutNow() const
{
    const double Width = FlowSize.Get(FVector2D(1920.0, 1080.0)).X;
    return Width >= 1440.0 ? ELayout::Wide : Width >= 1000.0 ? ELayout::Narrow : ELayout::Compact;
}

const FPWSchoolView* SPWSchoolPage::Looked() const
{
    const FPWSchoolView* Found = Model->SchoolChoice.Find(LookingAt);
    if (Found == nullptr) Found = Model->SchoolChoice.Selected();
    return Found != nullptr || Model->SchoolChoice.Schools.IsEmpty() ? Found : &Model->SchoolChoice.Schools[0];
}

void SPWSchoolPage::Open()
{
    if (const FPWSchoolView* Chosen = Model->SchoolChoice.Selected()) LookingAt = Chosen->Id;
    Filter = EPWSchoolFilter::All;
    LastFocused = INDEX_NONE;
    Rebuild();
    DetailTransition.JumpToEnd();
}

void SPWSchoolPage::Rebuild()
{
    const bool bLayoutChanged = Layout != LayoutNow() || Cards.IsEmpty();
    Layout = LayoutNow();
    SeenRevision = Model->Revision;
    const TSharedPtr<SWidget> Focused = FSlateApplication::IsInitialized() ? FSlateApplication::Get().GetKeyboardFocusedWidget() : nullptr;
    const int32 WasOnCard = FocusedCard();
    const bool bWasInside = HasFocusedDescendants();
    if (bLayoutChanged || !ListBox.IsValid())
    {
        Cards.Reset();
        for (int32 Index = 0; Index < Model->SchoolChoice.Schools.Num(); ++Index) Cards.Add(BuildCard(Index));
        Root->ClearChildren();
        if (!Model->SchoolChoice.Problem.IsEmpty())
        {
            Root->AddSlot().AutoHeight()[PWUI::MakePanel(PWUI::MakePx(Model->SchoolChoice.Problem, 20.0f, PWUI::EFontWeight::SemiBold, PWUI::FStyle::Get().Danger, true), FMargin(28.0f, 22.0f))];
            return;
        }
        const bool bWide = Layout == ELayout::Wide;
        Root->AddSlot().AutoHeight()[BuildFigures()];
        Root->AddSlot().AutoHeight()[BuildNotice()];
        Root->AddSlot().AutoHeight().Padding(0.0f, 12.0f, 0.0f, 10.0f)[BuildFilters()];
        SAssignNew(ListBox, SBox);
        SAssignNew(DetailBox, SBox);
        if (!bWide)
        {
            ListBox->SetWidthOverride(Layout == ELayout::Narrow ? 404.0f : 306.0f);
            ListBox->SetHeightOverride(TAttribute<FOptionalSize>::CreateLambda([this]() { return FOptionalSize(FMath::Max(260.0f, ViewHeight - 6.0f)); }));
        }
        const TSharedRef<SHorizontalBox> Halves = SNew(SHorizontalBox);
        if (bWide) Halves->AddSlot().FillWidth(1.16f).VAlign(VAlign_Top)[ListBox.ToSharedRef()];
        else Halves->AddSlot().AutoWidth().VAlign(VAlign_Top)[ListBox.ToSharedRef()];
        Halves->AddSlot().FillWidth(1.0f).VAlign(VAlign_Top).Padding(bWide ? 24.0f : Layout == ELayout::Narrow ? 18.0f : 12.0f, 0.0f, 0.0f, 0.0f)[DetailBox.ToSharedRef()];
        Split = Halves;
        Root->AddSlot().AutoHeight()[Halves];
    }
    FillList();
    FillDetails();
    // A card or the school's button that is gone hands its focus to the card of the school being looked at.
    if (!bWasInside || !Focused.IsValid()) return;
    if (WasOnCard != INDEX_NONE) SpFocus(Cards.IsValidIndex(WasOnCard) && Shown.Contains(WasOnCard) ? Cards[WasOnCard] : GetChosenCard());
    else if (!HasFocusedDescendants()) SpFocus(GetChosenCard());
}

bool SPWSchoolPage::Passes(const FPWSchoolView& School) const
{
    switch (Filter)
    {
    case EPWSchoolFilter::Open: return School.State != EPWSchoolState::Closed;
    case EPWSchoolFilter::Scholarship: return School.State == EPWSchoolState::Scholarship;
    case EPWSchoolFilter::Government: return School.bGovernment;
    case EPWSchoolFilter::Private: return !School.bGovernment;
    default: return true;
    }
}

void SPWSchoolPage::FillList()
{
    const PWUI::FStyle& Style = PWUI::FStyle::Get();
    Shown.Reset();
    for (int32 Index = 0; Index < Cards.Num(); ++Index)
        if (Model->SchoolChoice.Schools.IsValidIndex(Index) && Passes(Model->SchoolChoice.Schools[Index])) Shown.Add(Index);
    if (Shown.IsEmpty())
    {
        ListBox->SetContent(SNew(SBox).VAlign(VAlign_Top)[PWUI::MakePanel(PWUI::MakePx(Filter == EPWSchoolFilter::Scholarship
            ? LOCTEXT("NoAward", "No school offers you a scholarship with these traits. Three schools are open to everyone.")
            : LOCTEXT("NoneShown", "No school matches."), 19.0f, PWUI::EFontWeight::Medium, Style.TextSecondary, true), FMargin(24.0f, 20.0f))]);
        return;
    }
    if (Layout == ELayout::Wide)
    {
        const TSharedRef<SVerticalBox> Rows = SNew(SVerticalBox);
        for (int32 First = 0; First < Shown.Num(); First += SpColumns)
        {
            const TSharedRef<SHorizontalBox> Row = SNew(SHorizontalBox);
            for (int32 Column = 0; Column < SpColumns; ++Column)
                Row->AddSlot().FillWidth(1.0f).Padding(Column == 0 ? 0.0f : SpGap, 0.0f, 0.0f, 0.0f)
                [Shown.IsValidIndex(First + Column) ? Cards[Shown[First + Column]].ToSharedRef() : StaticCastSharedRef<SWidget>(SNew(SBox))];
            Rows->AddSlot().AutoHeight().Padding(0.0f, First == 0 ? 0.0f : SpGap, 0.0f, 0.0f)[Row];
        }
        ListBox->SetContent(Rows);
        return;
    }
    // One column in its own scrolling frame, so every school stays beside the description of the one looked at.
    const TSharedRef<SScrollBox> Column = SNew(SScrollBox).ScrollBarStyle(&Style.ScrollBar).ScrollBarThickness(FVector2D(6.0, 6.0))
        .AllowOverscroll(EAllowOverscroll::No).ConsumeMouseWheel(EConsumeMouseWheel::WhenScrollingPossible)
        .NavigationDestination(EDescendantScrollDestination::IntoView).ScrollWhenFocusChanges(EScrollWhenFocusChanges::InstantScroll);
    for (const int32 Index : Shown) Column->AddSlot().Padding(0.0f, 0.0f, 6.0f, 8.0f)[Cards[Index].ToSharedRef()];
    ListBox->SetContent(Column);
}

void SPWSchoolPage::LookAt(const FName Id)
{
    if (LookingAt == Id || Model->SchoolChoice.Find(Id) == nullptr) return;
    LookingAt = Id;
    bReveal = true;
    FillDetails();
    PWUI::PlayMotion(DetailTransition, AsShared());
}

void SPWSchoolPage::Press(const FName Id)
{
    LookAt(Id);
    const FPWSchoolView* School = Model->SchoolChoice.Find(Id);
    if (School == nullptr || School->State == EPWSchoolState::Closed || School->bSelected) return; // the description says why a closed school is closed
    Model->Edit([Id](UPerfectWorldCharacterCreatorSubsystem& Creator) { return Creator.ChooseSchool(Id); });
    Rebuild();
    SpFocus(GetChosenCard());
}

void SPWSchoolPage::SetFilter(const EPWSchoolFilter InFilter)
{
    Filter = InFilter;
    FillList();
    // What is described should be in the list: otherwise the first school shown is.
    const auto InList = [this](const FName Id) { return Shown.ContainsByPredicate([this, Id](const int32 Index) { return Model->SchoolChoice.Schools[Index].Id == Id; }); };
    if (!Shown.IsEmpty() && !InList(LookingAt)) LookAt(Model->SchoolChoice.Schools[Shown[0]].Id);
    bReveal = false; // the filters stay in sight
}

int32 SPWSchoolPage::FocusedCard() const
{
    return Cards.IndexOfByPredicate([](const TSharedPtr<SWidget>& Card) { return SpHasFocus(Card); });
}

TSharedPtr<SWidget> SPWSchoolPage::GetChosenCard() const
{
    for (const int32 Index : Shown) if (Model->SchoolChoice.Schools[Index].Id == LookingAt) return Cards[Index];
    return Shown.IsEmpty() ? (Filters.IsEmpty() ? nullptr : Filters[0]) : Cards[Shown[0]];
}

TSharedPtr<SWidget> SPWSchoolPage::GetFirstFocus() const
{
    return !Model->Summary.SchoolProblem.IsEmpty() && ShowOpenButton.IsValid() ? ShowOpenButton : GetChosenCard();
}

void SPWSchoolPage::Tick(const FGeometry& AllottedGeometry, const double InCurrentTime, const float InDeltaTime)
{
    SCompoundWidget::Tick(AllottedGeometry, InCurrentTime, InDeltaTime);
    if (PWUI::IsReducedMotion()) DetailTransition.JumpToEnd();
    if (LayoutNow() != Layout || SeenRevision != Model->Revision) Rebuild();
    if (!DetailBox.IsValid() || !Split.IsValid()) return;
    DetailBox->SetRenderOpacity(0.35f + 0.65f * PWUI::MotionLerp(DetailReveal.GetLerp()));

    // Walking along the cards with the keyboard or a controller shows each school in turn.
    const int32 Now = FocusedCard();
    if (Now != LastFocused)
    {
        LastFocused = Now;
        if (Model->SchoolChoice.Schools.IsValidIndex(Now)) LookAt(Model->SchoolChoice.Schools[Now].Id);
    }

    const FGeometry View = Viewport.Get(FGeometry());
    if (View.GetLocalSize().Y < 2.0) return;
    const auto Local = [&AllottedGeometry](const FVector2D& Absolute) { return static_cast<float>(AllottedGeometry.AbsoluteToLocal(Absolute).Y); };
    const float Top = Local(View.GetAbsolutePosition()), Bottom = Local(View.LocalToAbsolute(View.GetLocalSize()));
    ViewHeight = Bottom - Top;
    // The list stays beside the description while the page scrolls past it.
    const float SplitTop = Local(Split->GetCachedGeometry().GetAbsolutePosition());
    if (bReveal && (Layout != ELayout::Wide || Top > SplitTop + 1.0f)) OnReveal.ExecuteIfBound(Split);
    bReveal = false;
    const float ListHeight = static_cast<float>(ListBox->GetDesiredSize().Y), DetailHeight = static_cast<float>(DetailBox->GetDesiredSize().Y);
    const float Wanted = ListHeight <= ViewHeight ? Top - SplitTop : Bottom - (SplitTop + ListHeight);
    const float Shift = FMath::RoundToFloat(FMath::Clamp(Wanted, 0.0f, FMath::Max(0.0f, DetailHeight - ListHeight)));
    ListBox->SetRenderTransform(FSlateRenderTransform(FVector2f(0.0f, Shift)));
}

TSharedPtr<SWidget> SPWSchoolPage::StepFrom(const EUINavigation Direction) const
{
    const bool bUp = Direction == EUINavigation::Up, bDown = Direction == EUINavigation::Down;
    const bool bLeft = Direction == EUINavigation::Left, bRight = Direction == EUINavigation::Right;
    if (!bUp && !bDown && !bLeft && !bRight) return nullptr;
    const int32 OnFilter = Filters.IndexOfByPredicate([](const TSharedPtr<SWidget>& Chip) { return SpHasFocus(Chip); });
    if (SpHasFocus(ShowOpenButton)) return bDown && !Filters.IsEmpty() ? Filters[0] : nullptr;
    if (OnFilter != INDEX_NONE)
    {
        if (bDown) return GetChosenCard();
        if (bUp && !Model->Summary.SchoolProblem.IsEmpty()) return ShowOpenButton;
        if (bLeft && OnFilter > 0) return Filters[OnFilter - 1];
        if (bRight && OnFilter + 1 < Filters.Num()) return Filters[OnFilter + 1];
        return nullptr;
    }
    if (SpHasFocus(ChooseButton)) return bLeft ? GetChosenCard() : nullptr;
    const int32 At = Shown.IndexOfByKey(FocusedCard());
    if (At == INDEX_NONE) return nullptr;
    const int32 Columns = Layout == ELayout::Wide ? SpColumns : 1;
    const auto Card = [this](const int32 Place) { return Shown.IsValidIndex(Place) ? Cards[Shown[Place]] : TSharedPtr<SWidget>(); };
    if (bUp) return At >= Columns ? Card(At - Columns) : Filters.IsValidIndex(static_cast<int32>(Filter)) ? Filters[static_cast<int32>(Filter)] : nullptr;
    if (bDown)
    {
        const bool bRowBelow = At / Columns < (Shown.Num() - 1) / Columns;
        return bRowBelow ? Card(FMath::Min(At + Columns, Shown.Num() - 1)) : nullptr;
    }
    if (bLeft) return At % Columns > 0 ? Card(At - 1) : nullptr;
    if (At % Columns + 1 < Columns && Shown.IsValidIndex(At + 1)) return Card(At + 1);
    return ChooseButton;
}

FReply SPWSchoolPage::OnKeyDown(const FGeometry& MyGeometry, const FKeyEvent& InKeyEvent)
{
    const FKey Key = InKeyEvent.GetKey();
    const EUINavigation Direction = Key == EKeys::Up || Key == EKeys::Gamepad_DPad_Up ? EUINavigation::Up
        : Key == EKeys::Down || Key == EKeys::Gamepad_DPad_Down ? EUINavigation::Down
        : Key == EKeys::Left || Key == EKeys::Gamepad_DPad_Left ? EUINavigation::Left
        : Key == EKeys::Right || Key == EKeys::Gamepad_DPad_Right ? EUINavigation::Right : EUINavigation::Invalid;
    if (Direction != EUINavigation::Invalid)
        if (const TSharedPtr<SWidget> Next = StepFrom(Direction))
        {
            SpFocus(Next);
            return FReply::Handled();
        }
    return SCompoundWidget::OnKeyDown(MyGeometry, InKeyEvent);
}

FNavigationReply SPWSchoolPage::OnNavigation(const FGeometry& Geometry, const FNavigationEvent& Event)
{
    if (const TSharedPtr<SWidget> Next = StepFrom(Event.GetNavigationType())) return FNavigationReply::Explicit(Next);
    return SCompoundWidget::OnNavigation(Geometry, Event);
}

void SPWSchoolPage::FocusRegion(const bool bReverse, const bool bFromFooter)
{
    if (FocusedCard() != INDEX_NONE) Region = 1;
    else if (SpHasFocus(ChooseButton)) Region = 2;
    else if (Filters.ContainsByPredicate([](const TSharedPtr<SWidget>& Chip) { return SpHasFocus(Chip); })) Region = 0;
    if (bFromFooter) Region = 3;
    Region = (Region + (bReverse ? 3 : 1)) % 4;
    if (Region == 2 && !ChooseButton.IsValid()) Region = bReverse ? 1 : 3; // the chosen school has no button of its own
    if (Region == 3) { OnFocusFooter.ExecuteIfBound(); return; }
    const TSharedPtr<SWidget> Target = Region == 2 ? ChooseButton : Region == 1 ? GetChosenCard() : Filters.IsValidIndex(static_cast<int32>(Filter)) ? Filters[static_cast<int32>(Filter)] : nullptr;
    if (Target.IsValid()) PWUI::FocusWhenReady(AsShared(), Target);
}

// ---- The character's own figures ----

TSharedRef<SWidget> SPWSchoolPage::BuildFigures()
{
    using PWUI::EFontWeight;
    const PWUI::FStyle& Style = PWUI::FStyle::Get();
    const bool bWide = Layout == ELayout::Wide, bCompact = Layout == ELayout::Compact;
    const TSharedRef<SHorizontalBox> Row = SNew(SHorizontalBox);
    const auto Tile = [&](const TCHAR* Icon, const FText& Label, TFunction<FText()> Value, TFunction<FText()> How)
    {
        if (Row->NumSlots() > 0) Row->AddSlot().AutoWidth().Padding(bWide ? 22.0f : bCompact ? 8.0f : 14.0f, 2.0f)[PWUI::MakeUprightRule()];
        const TSharedRef<SHorizontalBox> Inside = SNew(SHorizontalBox);
        if (!bCompact) Inside->AddSlot().AutoWidth().VAlign(VAlign_Center).Padding(0.0f, 0.0f, bWide ? 16.0f : 10.0f, 0.0f)[PWUI::MakeIcon(FName(Icon), bWide ? 38.0f : 28.0f, FSlateColor(Style.Accent))];
        Inside->AddSlot().FillWidth(1.0f).VAlign(VAlign_Center)
        [SNew(SVerticalBox)
            + SVerticalBox::Slot().AutoHeight()[PWUI::MakePx(Label, bWide ? 17.0f : 16.0f, EFontWeight::Medium, Style.TextSecondary, true)]
            + SVerticalBox::Slot().AutoHeight()[PWUI::MakePx(TAttribute<FText>::CreateLambda(Value), bWide ? 27.0f : bCompact ? 18.0f : 21.0f, EFontWeight::Heading, Style.TextPrimary)]];
        const TSharedRef<SWidget> Box = SNew(SBox).Visibility(EVisibility::Visible)[Inside];
        Box->SetToolTip(PWUI::MakeTip(TAttribute<FText>::CreateLambda(How)));
#if WITH_ACCESSIBILITY
        Box->SetAccessibleBehavior(EAccessibleBehavior::Custom, TAttribute<FText>::CreateLambda([Label, Value, How]() { return FText::Format(LOCTEXT("FigureSaid", "{0}: {1}. {2}"), Label, Value(), How()); }));
#endif
        Row->AddSlot().FillWidth(1.0f)[Box];
    };
    const auto Number = [this](FPWSchoolFigureView FPWSchoolChoiceView::* Figure) { return [this, Figure]() { return FText::AsNumber((Model->SchoolChoice.*Figure).Value); }; };
    const auto Parts = [this](FPWSchoolFigureView FPWSchoolChoiceView::* Figure) { return [this, Figure]() { return PWSchoolWords::FigureParts(Model->SchoolChoice.*Figure); }; };
    Tile(TEXT("household_resources"), bCompact ? LOCTEXT("MoneyShort", "For school") : LOCTEXT("MoneyLabel", "Money for school"),
         [this, bCompact]()
         {
             const int32 Budget = Model->SchoolChoice.MonthlyBudgetRupees;
             return Budget == 0 ? LOCTEXT("MoneyNone", "None") : bCompact ? FText::Format(LOCTEXT("MoneyShortFmt", "\u20B9{0}"), FText::AsNumber(Budget)) : PWSchoolWords::Cost(Budget);
         },
         [this]() { return FText::Format(LOCTEXT("MoneyHow", "What your household can set aside each month. It follows Household Resources (rank {0})."), FText::AsNumber(Model->SchoolChoice.HouseholdRank)); });
    Tile(TEXT("academic_foundation"), LOCTEXT("MarksLabel", "Class X marks"), Number(&FPWSchoolChoiceView::Marks), Parts(&FPWSchoolChoiceView::Marks));
    Tile(TEXT("athletic_aptitude"), LOCTEXT("PhysicalLabel", "Sports trial"), Number(&FPWSchoolChoiceView::Physical), Parts(&FPWSchoolChoiceView::Physical));
    Tile(TEXT("technical_aptitude"), LOCTEXT("TechnicalLabel", "Technical trial"), Number(&FPWSchoolChoiceView::Technical), Parts(&FPWSchoolChoiceView::Technical));
    Tile(TEXT("creative_aptitude"), LOCTEXT("CreativeLabel", "Arts trial"), Number(&FPWSchoolChoiceView::Creative), Parts(&FPWSchoolChoiceView::Creative));
    return SNew(SPWPlate).BorderImage(&Style.BrushInset).Padding(bWide ? FMargin(26.0f, 12.0f, 20.0f, 10.0f) : FMargin(16.0f, 8.0f, 12.0f, 6.0f))[Row];
}

TSharedRef<SWidget> SPWSchoolPage::BuildFilters()
{
    using PWUI::EFontWeight;
    const PWUI::FStyle& Style = PWUI::FStyle::Get();
    Filters.Reset();
    const TSharedRef<SWrapBox> Row = SNew(SWrapBox).UseAllottedSize(true).InnerSlotPadding(FVector2D(10.0, 8.0));
    const auto Chip = [&](const EPWSchoolFilter Which, const FText& Label)
    {
        const TSharedRef<SWidget> Words = SNew(SHorizontalBox)
            + SHorizontalBox::Slot().AutoWidth().VAlign(VAlign_Center)[SNew(SPWLabelRoom)[PWUI::MakePx(Label, 17.0f, EFontWeight::SemiBold, Style.TextPrimary)]]
            + SHorizontalBox::Slot().AutoWidth().VAlign(VAlign_Center).Padding(8.0f, 0.0f, 0.0f, 0.0f)
            [PWUI::MakePx(TAttribute<FText>::CreateLambda([this, Which]()
                {
                    int32 Count = 0;
                    for (const FPWSchoolView& School : Model->SchoolChoice.Schools)
                        Count += Which == EPWSchoolFilter::All || (Which == EPWSchoolFilter::Open && School.State != EPWSchoolState::Closed) ||
                                 (Which == EPWSchoolFilter::Scholarship && School.State == EPWSchoolState::Scholarship) ||
                                 (Which == EPWSchoolFilter::Government && School.bGovernment) || (Which == EPWSchoolFilter::Private && !School.bGovernment);
                    return FText::AsNumber(Count);
                }), 17.0f, EFontWeight::Medium, Style.Accent)];
        const TSharedRef<SWidget> Button = PWUI::MakeContentButton(Words, PWUI::EButtonKind::Chip,
            FOnClicked::CreateLambda([this, Which]() { SetFilter(Which); return FReply::Handled(); }),
            TAttribute<bool>::CreateLambda([this, Which]() { return Filter == Which; }), true, FMargin(16.0f, 8.0f));
        Filters.Add(Button);
        Row->AddSlot()[Button];
    };
    Chip(EPWSchoolFilter::All, LOCTEXT("FilterAll", "All schools"));
    Chip(EPWSchoolFilter::Open, LOCTEXT("FilterOpen", "Open to you"));
    Chip(EPWSchoolFilter::Scholarship, LOCTEXT("FilterAward", "With a scholarship"));
    Chip(EPWSchoolFilter::Government, LOCTEXT("FilterGovernment", "Government"));
    Chip(EPWSchoolFilter::Private, LOCTEXT("FilterPrivate", "Private"));
    if (Layout != ELayout::Wide) return Row;
    return SNew(SHorizontalBox)
        + SHorizontalBox::Slot().FillWidth(1.0f)[Row]
        + SHorizontalBox::Slot().AutoWidth().VAlign(VAlign_Center)
        [PWUI::MakePx(TAttribute<FText>::CreateLambda([this]()
            {
                const FPWSchoolView* Chosen = Model->SchoolChoice.Selected();
                return Chosen != nullptr ? FText::Format(LOCTEXT("YourSchoolFmt", "Your school: {0}"), Chosen->Name) : FText::GetEmpty();
            }), 19.0f, EFontWeight::SemiBold, Style.TextPrimary)];
}

TSharedRef<SWidget> SPWSchoolPage::BuildNotice()
{
    const PWUI::FStyle& Style = PWUI::FStyle::Get();
    const TSharedRef<SWidget> Show = PWUI::MakeFormButton(LOCTEXT("ShowOpen", "Show schools open to you"), PWUI::EButtonKind::Secondary,
        FOnClicked::CreateLambda([this]() { SetFilter(EPWSchoolFilter::Open); SpFocus(GetChosenCard()); return FReply::Handled(); }));
    ShowOpenButton = Show;
    const TSharedRef<SWidget> Words = PWUI::MakePx(TAttribute<FText>::CreateLambda([this]() { return Model->Summary.SchoolProblem; }), 19.0f, PWUI::EFontWeight::SemiBold, Style.Danger, true);
    const TSharedRef<SWidget> Icon = PWUI::MakeIcon(TEXT("closed"), 32.0f, FSlateColor(Style.Danger));
    const TSharedRef<SWidget> Inside = Layout == ELayout::Compact
        ? StaticCastSharedRef<SWidget>(SNew(SVerticalBox) + SVerticalBox::Slot().AutoHeight()[Words] + SVerticalBox::Slot().AutoHeight().HAlign(HAlign_Left).Padding(0.0f, 8.0f, 0.0f, 0.0f)[Show])
        : StaticCastSharedRef<SWidget>(SNew(SHorizontalBox)
            + SHorizontalBox::Slot().AutoWidth().VAlign(VAlign_Center).Padding(0.0f, 0.0f, 18.0f, 0.0f)[Icon]
            + SHorizontalBox::Slot().FillWidth(1.0f).VAlign(VAlign_Center)[Words]
            + SHorizontalBox::Slot().AutoWidth().VAlign(VAlign_Center).Padding(20.0f, 0.0f, 0.0f, 0.0f)[Show]);
    return PWUI::MakeShown(SNew(SBox).Tag(TEXT("SpNotice")).Padding(FMargin(0.0f, 12.0f, 0.0f, 0.0f))
        [SNew(SPWPlate).BorderImage(&Style.BrushCard).Padding(FMargin(22.0f, 14.0f))[Inside]],
        TAttribute<bool>::CreateLambda([this]() { return !Model->Summary.SchoolProblem.IsEmpty(); }));
}

// ---- One school in the list ----

TSharedRef<SWidget> SPWSchoolPage::BuildCard(const int32 Index)
{
    using PWUI::EFontWeight;
    const PWUI::FStyle& Style = PWUI::FStyle::Get();
    const FPWSchoolView& School = Model->SchoolChoice.Schools[Index];
    const FName Id = School.Id;
    const bool bWide = Layout == ELayout::Wide;
    const float Crest = bWide ? 58.0f : Layout == ELayout::Narrow ? 54.0f : 42.0f;
    // The answers change with the traits, so everything but the name is read again each time.
    const auto Now = [this, Index]() -> const FPWSchoolView* { return Model->SchoolChoice.Schools.IsValidIndex(Index) ? &Model->SchoolChoice.Schools[Index] : nullptr; };
    const auto State = [Now]() { const FPWSchoolView* It = Now(); return It != nullptr ? It->State : EPWSchoolState::Closed; };
    const auto Chosen = [Now]() { const FPWSchoolView* It = Now(); return It != nullptr && It->bSelected; };
    const auto Here = [this, Id]() { return LookingAt == Id; };
    const TSharedRef<TWeakPtr<SButton>> Handle = MakeShared<TWeakPtr<SButton>>();
    const auto Hot = [Handle]() { const TSharedPtr<SButton> Pinned = Handle->Pin(); return Pinned.IsValid() && Pinned->IsHovered(); };

    const TSharedRef<SWidget> Emblem = SNew(SBox).WidthOverride(Crest + 6.0f).HeightOverride(Crest + 6.0f)
        [SNew(SOverlay)
            + SOverlay::Slot().HAlign(HAlign_Left).VAlign(VAlign_Top)
            [SNew(SPWPicture).Path(School.CrestPicture).Size(FVector2D(Crest, Crest))
                .Tint_Lambda([State]() { return FSlateColor(State() == EPWSchoolState::Closed ? FLinearColor(0.42f, 0.46f, 0.47f, 0.80f) : FLinearColor::White); })]
            + SOverlay::Slot().HAlign(HAlign_Right).VAlign(VAlign_Bottom)
            [PWUI::MakeShown(SNew(SOverlay)
                + SOverlay::Slot()[PWUI::MakeDiamond(TAttribute<PWUI::EDiamond>::CreateLambda([State]() { return State() == EPWSchoolState::Closed ? PWUI::EDiamond::OffHere : PWUI::EDiamond::Proposed; }), FText::GetEmpty(), 32.0f)]
                + SOverlay::Slot().HAlign(HAlign_Center).VAlign(VAlign_Center)
                [SNew(SPWPicture).Size(FVector2D(15.0, 15.0)) // a chosen school that closed wears a lock, never a tick
                    .Path_Lambda([State]() { return State() == EPWSchoolState::Closed ? FName(TEXT("Look/icon_closed")) : FName(TEXT("Look/icon_tick")); })
                    .Tint_Lambda([State]() { const PWUI::FStyle& S = PWUI::FStyle::Get(); return FSlateColor(State() == EPWSchoolState::Closed ? S.Danger : S.Background); })],
                TAttribute<bool>::CreateLambda(Chosen))]];
    const TSharedRef<STextBlock> Name = PWUI::MakePx(School.Name, 17.0f, EFontWeight::SemiBold, Style.TextPrimary, true);
    Name->SetColorAndOpacity(TAttribute<FSlateColor>::CreateLambda([State]() { const PWUI::FStyle& S = PWUI::FStyle::Get(); return FSlateColor(State() == EPWSchoolState::Closed ? S.TextSecondary : S.TextPrimary); }));
    Name->SetLineHeightPercentage(0.88f);
    const TSharedRef<STextBlock> StateWords = PWUI::MakePx(TAttribute<FText>::CreateLambda([State]() { return PWSchoolWords::StateText(State()); }), 16.0f, EFontWeight::SemiBold, Style.Good);
    StateWords->SetColorAndOpacity(TAttribute<FSlateColor>::CreateLambda([State]() { return FSlateColor(PWSchoolWords::StateColour(State())); }));
    const TSharedRef<SWidget> StateRow = SNew(SHorizontalBox)
        + SHorizontalBox::Slot().AutoWidth().VAlign(VAlign_Center).Padding(0.0f, 0.0f, 8.0f, 0.0f)
        [SNew(SPWPicture).Size(FVector2D(19.0, 19.0)).Path_Lambda([State]() { return FName(*(TEXT("Look/icon_") + PWSchoolWords::StateIcon(State()).ToString())); })
            .Tint_Lambda([State]() { return FSlateColor(PWSchoolWords::StateColour(State())); })]
        + SHorizontalBox::Slot().FillWidth(1.0f).VAlign(VAlign_Center)[StateWords]
        + SHorizontalBox::Slot().AutoWidth().VAlign(VAlign_Center)
        [PWUI::MakePx(TAttribute<FText>::CreateLambda([Now]()
            {
                const FPWSchoolView* It = Now();
                if (It == nullptr) return FText::GetEmpty();
                return It->MonthlyRupees == 0 ? PWSchoolWords::Cost(0) : FText::Format(LOCTEXT("CardFee", "\u20B9{0}"), FText::AsNumber(It->MonthlyRupees));
            }), 16.0f, EFontWeight::Medium, Style.TextSecondary)];
    const TSharedRef<STextBlock> KnownFor = PWUI::MakePx(School.Strengths.IsEmpty() ? FText::GetEmpty() : School.Strengths[0], 16.0f, EFontWeight::Medium, Style.Accent);
    KnownFor->SetColorAndOpacity(TAttribute<FSlateColor>::CreateLambda([State]() { const PWUI::FStyle& S = PWUI::FStyle::Get(); return FSlateColor(State() == EPWSchoolState::Closed ? S.TextMuted : S.Accent); }));
    KnownFor->SetOverflowPolicy(ETextOverflowPolicy::Ellipsis);
    KnownFor->SetLineHeightPercentage(0.88f);
    TSharedPtr<SWidget> Words;
    if (bWide)
        Words = SNew(SVerticalBox)
            + SVerticalBox::Slot().FillHeight(1.0f)
            [SNew(SHorizontalBox)
                + SHorizontalBox::Slot().AutoWidth().VAlign(VAlign_Top).Padding(0.0f, 2.0f, 8.0f, 0.0f)[Emblem]
                + SHorizontalBox::Slot().FillWidth(1.0f).VAlign(VAlign_Top)
                [SNew(SVerticalBox)
                    + SVerticalBox::Slot().AutoHeight()[Name]
                    + SVerticalBox::Slot().AutoHeight()
                    [PWUI::MakePx(FText::Format(School.bGovernment ? LOCTEXT("KindGovernment", "Government \u00B7 {0} away") : LOCTEXT("KindPrivate", "Private \u00B7 {0} away"), PWSchoolWords::Minutes(School.TravelMinutes)), 16.0f, EFontWeight::Regular, Style.TextSecondary)]]]
            + SVerticalBox::Slot().AutoHeight()[KnownFor]
            + SVerticalBox::Slot().AutoHeight().Padding(0.0f, 1.0f, 0.0f, 0.0f)[StateRow];
    else
        Words = SNew(SHorizontalBox)
            + SHorizontalBox::Slot().AutoWidth().VAlign(VAlign_Center).Padding(0.0f, 0.0f, 10.0f, 0.0f)[Emblem]
            + SHorizontalBox::Slot().FillWidth(1.0f).VAlign(VAlign_Center)
            [SNew(SVerticalBox)
                + SVerticalBox::Slot().AutoHeight()[Name]
                + SVerticalBox::Slot().AutoHeight().Padding(0.0f, 4.0f, 0.0f, 0.0f)[StateRow]];

    TSharedPtr<SButton> Button;
    PW_ASSIGN_BUTTON(Button).ButtonStyle(&Style.NoButton).ContentPadding(0).HAlign(HAlign_Fill).VAlign(VAlign_Fill)
        .OnClicked_Lambda([this, Id]() { Press(Id); return FReply::Handled(); })
        [SNew(SBox).MinDesiredHeight(bWide ? SpWideCard : 76.0f)
        [SNew(SOverlay)
            + SOverlay::Slot()
            [SNew(SPWPlate).Padding(bWide ? FMargin(14.0f, 9.0f, 14.0f, 7.0f) : FMargin(14.0f, 10.0f, 14.0f, 9.0f)).VAlign(bWide ? VAlign_Fill : VAlign_Center)
                .BorderImage_Lambda([Handle, Chosen, Here, Hot]() -> const FSlateBrush*
                {
                    const PWUI::FStyle& S = PWUI::FStyle::Get();
                    const TSharedPtr<SButton> Pinned = Handle->Pin();
                    if (Pinned.IsValid() && Pinned->IsPressed()) return &S.BrushCardPressed;
                    if (Chosen()) return Hot() ? &S.BrushCardSelectedHover : &S.BrushCardSelected;
                    return Hot() || Here() ? &S.BrushCardHover : &S.BrushCard;
                })[Words.ToSharedRef()]]
            + SOverlay::Slot()
            [SNew(SPWPlate).BorderImage(&Style.BrushFocusRing)
                .Visibility_Lambda([Handle]() { const TSharedPtr<SButton> Pinned = Handle->Pin(); return Pinned.IsValid() && Pinned->HasKeyboardFocus() ? EVisibility::HitTestInvisible : EVisibility::Collapsed; })]]];
    *Handle = Button;
#if WITH_ACCESSIBILITY
    Button->SetAccessibleBehavior(EAccessibleBehavior::Custom, TAttribute<FText>::CreateLambda([Now]() { const FPWSchoolView* It = Now(); return It != nullptr ? PWSchoolWords::Narration(*It) : FText::GetEmpty(); }));
#endif
    return Button.ToSharedRef();
}

#undef LOCTEXT_NAMESPACE
