#include "UI/SPWHouseholdPage.h"

#include "Framework/Application/SlateApplication.h"
#include "Input/Events.h"
#include "Input/NavigationReply.h"
#include "InputCoreTypes.h"
#include "UI/PWCreationModel.h"
#include "UI/PWForm.h"
#include "UI/PWPieces.h"
#include "UI/PWStyle.h"
#include "UI/PWWidgets.h"
#include "UI/SPWDoorway.h"
#include "Widgets/Input/SButton.h"
#include "Widgets/Layout/SBox.h"
#include "Widgets/Layout/SWrapBox.h"
#include "Widgets/SBoxPanel.h"
#include "Widgets/SOverlay.h"
#include "Widgets/Text/STextBlock.h"

#define LOCTEXT_NAMESPACE "PerfectWorldHouseholdPage"


void SPWHouseholdPage::Construct(const FArguments& InArgs, const TSharedRef<FPWCreationModel>& InModel)
{
    Model = InModel;
    NarrowLayout = InArgs._NarrowLayout;
    DetailReveal = DetailTransition.AddCurve(0, .16f, ECurveEaseFunction::CubicOut);
    OnEditResources = InArgs._OnEditResources;
    OnFocusDetails = InArgs._OnFocusDetails;
    OnFocusFooter = InArgs._OnFocusFooter;
    SAssignNew(Root, SVerticalBox);
    ChildSlot[Root.ToSharedRef()];
    for (int32 Index = 0; Index < Model->Households.Num(); ++Index) HouseholdRows.Add(BuildHouseholdCard(Index));
    RebuildLayout(false);
}

void SPWHouseholdPage::Tick(const FGeometry& AllottedGeometry, double InCurrentTime, float InDeltaTime)
{
    SCompoundWidget::Tick(AllottedGeometry, InCurrentTime, InDeltaTime);
    if (PWUI::IsReducedMotion()) DetailTransition.JumpToEnd();
    if (LastHousehold != Model->OpeningHome.HouseholdTemplateId || LastResourceRank != Model->OpeningHome.ResourceRank)
    {
        LastHousehold = Model->OpeningHome.HouseholdTemplateId;
        LastResourceRank = Model->OpeningHome.ResourceRank;
        PWUI::PlayMotion(DetailTransition, AsShared());
    }
    Details->SetRenderOpacity(0.4f + 0.6f * PWUI::MotionLerp(DetailReveal.GetLerp()));
    const bool bShouldBeNarrow = NarrowLayout.Get(AllottedGeometry.GetLocalSize().X < 1280.0f);
    const bool bShouldStack = AllottedGeometry.GetLocalSize().X > 1.0f && AllottedGeometry.GetLocalSize().X < 1000.0f;
    if (!bLayoutInitialized || bShouldBeNarrow != bNarrow || bShouldStack != bStacked)
    {
        bStacked = bShouldStack;
        RebuildLayout(bShouldBeNarrow);
    }
}

void SPWHouseholdPage::RebuildLayout(bool bUseNarrowLayout)
{
    TSharedPtr<SWidget> Focused = FSlateApplication::Get().GetKeyboardFocusedWidget();
    bNarrow = bUseNarrowLayout;
    bLayoutInitialized = true;
    Root->ClearChildren();
    Details = BuildDetails();
    const PWUI::FStyle& Style = PWUI::FStyle::Get();
    if (bStacked)
    {
        for (const TSharedPtr<SWidget>& Row : HouseholdRows) Root->AddSlot().AutoHeight().Padding(0, 0, 0, 10)[Row.ToSharedRef()];
    }
    else
    {
        const TSharedRef<SHorizontalBox> Doors = SNew(SHorizontalBox);
        for (int32 Index = 0; Index < HouseholdRows.Num(); ++Index)
            Doors->AddSlot().FillWidth(1).Padding(Index == 0 ? 0 : (bNarrow ? 14 : 20), 0, 0, 0)[HouseholdRows[Index].ToSharedRef()];
        Root->AddSlot().AutoHeight().Padding(0, bNarrow ? 0 : 8, 0, 0)[Doors];
    }
    Root->AddSlot().AutoHeight()[PWUI::MakeShown(
        PWUI::MakePx(TAttribute<FText>::CreateLambda([this]() { return HouseholdProblem; }), 18, PWUI::EFontWeight::SemiBold, Style.Error, true),
        TAttribute<bool>::CreateLambda([this]() { return !HouseholdProblem.IsEmpty(); }))];
    Root->AddSlot().AutoHeight().Padding(0, bNarrow ? 16 : 24, 0, 0)[Details.ToSharedRef()];
    Root->AddSlot().AutoHeight().HAlign(HAlign_Center).Padding(0, bNarrow ? 12 : 16, 0, 0)
    [SNew(SPWLabelRoom)[PWUI::MakePx(LOCTEXT("CommonCare", "Resources, support and housing security are separate choices. Every starting home has a place to sleep, meals, storage and access to school."),
        18, PWUI::EFontWeight::Regular, Style.TextSecondary, true)]];
    if (Focused.IsValid()) FSlateApplication::Get().SetKeyboardFocus(Focused, EFocusCause::SetDirectly);
}

FReply SPWHouseholdPage::OnKeyDown(const FGeometry& MyGeometry, const FKeyEvent& InKeyEvent)
{
    const FKey Key = InKeyEvent.GetKey();
    int32 FocusedIndex = INDEX_NONE;
    for (int32 Index = 0; Index < HouseholdRows.Num(); ++Index)
    {
        if (HouseholdRows[Index]->HasKeyboardFocus() || HouseholdRows[Index]->HasFocusedDescendants()) FocusedIndex = Index;
    }
    // The arrows follow the doors: left and right along the row, up and down where they are stacked.
    const bool bAlong = bStacked ? (Key == EKeys::Up || Key == EKeys::Down || Key == EKeys::Gamepad_DPad_Up || Key == EKeys::Gamepad_DPad_Down)
                                 : (Key == EKeys::Left || Key == EKeys::Right || Key == EKeys::Gamepad_DPad_Left || Key == EKeys::Gamepad_DPad_Right);
    if (bAlong && FocusedIndex != INDEX_NONE)
    {
        const bool bForward = Key == EKeys::Down || Key == EKeys::Right || Key == EKeys::Gamepad_DPad_Down || Key == EKeys::Gamepad_DPad_Right;
        FSlateApplication::Get().SetKeyboardFocus(HouseholdRows[NextDoor(FocusedIndex, bForward)], EFocusCause::Navigation);
        return FReply::Handled();
    }
    if (Key == EKeys::F6)
    {
        const bool bInRows = FocusedIndex != INDEX_NONE;
        TSharedPtr<SWidget> Target = bInRows ? EditResourcesWidget : (HouseholdRows.Num() ? HouseholdRows[0] : nullptr);
        if (Target.IsValid()) FSlateApplication::Get().SetKeyboardFocus(Target, EFocusCause::Navigation);
        return FReply::Handled();
    }
    return SCompoundWidget::OnKeyDown(MyGeometry, InKeyEvent);
}

int32 SPWHouseholdPage::NextDoor(const int32 From, const bool bForward) const
{
    return (From + (bForward ? 1 : HouseholdRows.Num() - 1)) % HouseholdRows.Num();
}

void SPWHouseholdPage::ChooseHousehold(const FName Id)
{
    const bool bApplied = Model->Edit([Id](UPerfectWorldCharacterCreatorSubsystem& Creator) { return Creator.SetHouseholdTemplate(Id); });
    HouseholdProblem = bApplied ? FText::GetEmpty() : Model->Message;
}

TSharedRef<SWidget> SPWHouseholdPage::BuildHouseholdCard(int32 Index)
{
    using PWUI::EFontWeight;
    const PWUI::FStyle& Style = PWUI::FStyle::Get();
    const FPWHouseholdView& Household = Model->Households[Index];
    const FName Id = Household.Id;
    const auto Selected = [this, Index]() { return Model->Households.IsValidIndex(Index) && Model->Households[Index].bSelected; };
    const TSharedRef<TWeakPtr<SButton>> Handle = MakeShared<TWeakPtr<SButton>>();
    const auto Hot = [Handle]() { const auto Pinned = Handle->Pin(); return Pinned.IsValid() && Pinned->IsHovered(); };
    const auto Doorway = [this, &Style, Id, Selected, Hot](const TAttribute<float>& Height, const float CutBottom)
    {
        // The chosen door is lit. With Household Resources at rank 0 none is: the lit door is the children's home below.
        // The tick lies on the picture, so choosing a door never takes room from its name.
        return SNew(SOverlay)
            + SOverlay::Slot()
            [SNew(SPWDoorway).Household(Id).Height(Height).CutBottom(CutBottom)
                .Lit_Lambda([this, Selected, Hot]() { return !Model->OpeningHome.bGrewUpInCare && (Selected() || Hot()); })]
            + SOverlay::Slot().HAlign(HAlign_Right).VAlign(VAlign_Top).Padding(0, 14, 14, 0)
            [PWUI::MakeShown(SNew(SOverlay)
                + SOverlay::Slot()[PWUI::MakeDiamond(PWUI::EDiamond::Proposed, FText::GetEmpty(), 44.0f)]
                + SOverlay::Slot().HAlign(HAlign_Center).VAlign(VAlign_Center)[PWUI::MakeIcon(TEXT("tick"), 20, FSlateColor(Style.Background))],
                TAttribute<bool>::CreateLambda(Selected))];
    };
    const auto Words = [&]()
    {
        return SNew(SVerticalBox)
            + SVerticalBox::Slot().AutoHeight()
            [SNew(STextBlock).Text(Household.DisplayName).AutoWrapText(true).ColorAndOpacity(FSlateColor(Style.TextPrimary)).TextShapingMethod(ETextShapingMethod::FullShaping)
                .Font_Lambda([this]() { return PWUI::FontPx(bNarrow ? 21.0f : 25.0f, EFontWeight::Heading); })]
            + SVerticalBox::Slot().AutoHeight().Padding(0, 2, 0, 0)[PWUI::MakePx(Household.GuardianExamples, 17, EFontWeight::Regular, Style.TextSecondary, true)]
            + SVerticalBox::Slot().AutoHeight().Padding(0, 4, 0, 0)
            [PWUI::MakeShown(PWUI::MakePx(LOCTEXT("RememberedForRanks", "Remembered for ranks 1–4"), 16, EFontWeight::Medium, Style.Accent, true),
                TAttribute<bool>::CreateLambda([this, Selected]() { return Selected() && Model->OpeningHome.bGrewUpInCare; }))];
    };
    const TAttribute<bool> Upright = TAttribute<bool>::CreateLambda([this]() { return !bStacked; });
    const TAttribute<bool> Lying = TAttribute<bool>::CreateLambda([this]() { return bStacked; });
    TSharedPtr<SButton> Button;
    PW_ASSIGN_BUTTON(Button).ButtonStyle(&Style.NoButton).ContentPadding(0).HAlign(HAlign_Fill).VAlign(VAlign_Fill)
        .OnClicked_Lambda([this, Id]() { ChooseHousehold(Id); return FReply::Handled(); })
        [SNew(SOverlay)
            + SOverlay::Slot()
            [SNew(SPWPlate).Padding(0).BorderImage_Lambda([Handle, Selected, Hot]() -> const FSlateBrush*
                {
                    const PWUI::FStyle& S = PWUI::FStyle::Get();
                    const auto Pinned = Handle->Pin();
                    if (Pinned.IsValid() && Pinned->IsPressed()) return &S.BrushCardPressed;
                    if (Selected()) return Hot() ? &S.BrushCardSelectedHover : &S.BrushCardSelected;
                    return Hot() ? &S.BrushCardHover : &S.BrushCard;
                })
                [SNew(SVerticalBox)
                    + SVerticalBox::Slot().AutoHeight()
                    [PWUI::MakeShown(SNew(SVerticalBox)
                        + SVerticalBox::Slot().AutoHeight()[Doorway(TAttribute<float>::CreateLambda([this]() { return bNarrow ? 178.0f : 244.0f; }), 0)]
                        + SVerticalBox::Slot().AutoHeight()
                        [SNew(SBox).MinDesiredHeight_Lambda([this]() { return bNarrow ? 104.0f : 118.0f; }).Padding(FMargin(20, 16, 18, 12))[Words()]], Upright)]
                    + SVerticalBox::Slot().AutoHeight()
                    [PWUI::MakeShown(SNew(SHorizontalBox)
                        + SHorizontalBox::Slot().AutoWidth()[SNew(SBox).WidthOverride(130).HeightOverride(96)[Doorway(96.0f, 0)]]
                        + SHorizontalBox::Slot().FillWidth(1).VAlign(VAlign_Center).Padding(20, 6)[Words()], Lying)]]]
            + SOverlay::Slot()
            [SNew(SPWPlate).Visibility(EVisibility::HitTestInvisible).BorderImage_Lambda([Selected, Hot]() -> const FSlateBrush*
                {
                    const PWUI::FStyle& S = PWUI::FStyle::Get();
                    return Selected() ? &S.BrushEdgeSelected : Hot() ? &S.BrushEdgeHover : &S.BrushEdge;
                })]
            + SOverlay::Slot()
            [SNew(SPWPlate).BorderImage(&Style.BrushFocusRing)
                .Visibility_Lambda([Handle]() { const auto Pinned = Handle->Pin(); return Pinned.IsValid() && Pinned->HasKeyboardFocus() ? EVisibility::HitTestInvisible : EVisibility::Collapsed; })]];
    *Handle = Button;
#if WITH_ACCESSIBILITY
    const FText Name = Household.DisplayName, Who = Household.GuardianExamples;
    Button->SetAccessibleBehavior(EAccessibleBehavior::Custom, TAttribute<FText>::CreateLambda([Selected, Name, Who]()
    { return FText::Format(Selected() ? LOCTEXT("DoorChosen", "{0}. {1}. Selected") : LOCTEXT("Door", "{0}. {1}"), Name, Who); }));
#endif
    return Button.ToSharedRef();
}

TSharedRef<SWidget> SPWHouseholdPage::BuildDetails()
{
    using PWUI::EFontWeight;
    const PWUI::FStyle& Style = PWUI::FStyle::Get();
    const auto Live = [](TFunction<FText()> Read) { return TAttribute<FText>::CreateLambda(MoveTemp(Read)); };
    const auto InCare = [this]() { return Model->OpeningHome.bGrewUpInCare; };
    const auto Label = [&Style](const TAttribute<FText>& Text) { return PWUI::MakePx(Text, 18, EFontWeight::SemiBold, Style.Accent, true); };
    if (!EditResourcesWidget.IsValid())
        EditResourcesWidget = PWUI::MakeFormButton(LOCTEXT("EditResources", "Edit Household Resources"), PWUI::EButtonKind::Secondary,
            FOnClicked::CreateLambda([this]() { OnEditResources.ExecuteIfBound(); return FReply::Handled(); }));
    const auto Home = SNew(SVerticalBox)
        + SVerticalBox::Slot().AutoHeight()[Label(LOCTEXT("HomeTitle", "Your opening home"))]
        + SVerticalBox::Slot().AutoHeight().Padding(0, 4, 0, 0)[PWUI::MakePx(Live([this, InCare]()
            {
                return InCare() ? LOCTEXT("CareTitle", "Growing up in a children's home")
                    : FText::Format(LOCTEXT("HomeFmt", "{0} · {1}"), Model->OpeningHome.HomeKitName, Model->OpeningHome.DressingTierName);
            }), bNarrow ? 27 : 35, EFontWeight::Heading, Style.TextPrimary, true)]
        + SVerticalBox::Slot().AutoHeight().Padding(0, 8, 0, 0)[PWUI::MakePx(Live([this]() { return Model->OpeningHome.DressingDescription; }), bNarrow ? 18 : 21, EFontWeight::Regular, Style.TextSecondary, true)]
        + SVerticalBox::Slot().AutoHeight().Padding(0, 12, 0, 0)[PWUI::MakePx(Live([this, InCare]()
            {
                if (InCare()) return LOCTEXT("CareExplanation", "Household Resources is rank 0. Your opening home is a children's home. Your household choice is remembered for ranks 1–4.");
                for (const FPWHouseholdView& Household : Model->Households) if (Household.bSelected) return FText::Format(LOCTEXT("StoryFmt", "Story emphasis: {0}"), Household.StoryEmphasis);
                return FText::GetEmpty();
            }), 18, EFontWeight::Regular, Style.TextPrimary, true)];
    const auto Life = SNew(SVerticalBox)
        + SVerticalBox::Slot().AutoHeight()[Label(LOCTEXT("EverydayHeading", "Everyday life"))]
        + SVerticalBox::Slot().AutoHeight().Padding(0, 2, 0, 0)[PWUI::MakePx(Live([this]() { return EverydayText(); }), 19, EFontWeight::Regular, Style.TextPrimary, true)]
        + SVerticalBox::Slot().AutoHeight().Padding(0, 14, 0, 0)[Label(LOCTEXT("CareHeading", "Care and support"))]
        + SVerticalBox::Slot().AutoHeight().Padding(0, 2, 0, 0)[PWUI::MakePx(Live([this, InCare]() { return InCare() ? LOCTEXT("StaffCaregiver", "A staff caregiver") : Model->Summary.GuardianText; }), 19, EFontWeight::Regular, Style.TextPrimary, true)]
        + SVerticalBox::Slot().AutoHeight().Padding(0, 14, 0, 0)
        [SNew(SWrapBox).UseAllottedSize(true).InnerSlotPadding(FVector2D(20, 8))
            + SWrapBox::Slot().VAlign(VAlign_Center)
            [PWUI::MakePx(Live([this]() { return FText::Format(LOCTEXT("ResourceRank", "Household Resources: rank {0}"), FText::AsNumber(Model->OpeningHome.ResourceRank)); }), 18, EFontWeight::Medium, Style.TextSecondary)]
            + SWrapBox::Slot()[EditResourcesWidget.ToSharedRef()]];
    // The children's home has its own lit doorway, as large as the others, in the same panel.
    const auto CareDoor = PWUI::MakeShown(SNew(SBox).Padding(FMargin(0, 0, 32, 0)).VAlign(VAlign_Center)
        [SNew(SOverlay)
            + SOverlay::Slot()[SNew(SPWDoorway).Household(SPWDoorway::ChildrensHome()).Lit(true).Height(bNarrow ? 150.0f : 226.0f).CutBottom(11)]
            + SOverlay::Slot()[SNew(SPWPlate).BorderImage(&Style.BrushEdgeSelected)]], TAttribute<bool>::CreateLambda(InCare));
    if (bStacked) return PWUI::MakePanel(SNew(SVerticalBox)
        + SVerticalBox::Slot().AutoHeight()[SNew(SHorizontalBox) + SHorizontalBox::Slot().AutoWidth()[CareDoor] + SHorizontalBox::Slot().FillWidth(1)[Home]]
        + SVerticalBox::Slot().AutoHeight().Padding(0, 16, 0, 16)[PWUI::MakeRule()]
        + SVerticalBox::Slot().AutoHeight()[Life], FMargin(24, 18));
    return PWUI::MakePanel(SNew(SHorizontalBox)
        + SHorizontalBox::Slot().AutoWidth()[CareDoor]
        + SHorizontalBox::Slot().FillWidth(1.3f)[Home]
        + SHorizontalBox::Slot().AutoWidth().Padding(bNarrow ? 26 : 38, 0)[PWUI::MakeUprightRule()]
        + SHorizontalBox::Slot().FillWidth(1)[Life], bNarrow ? FMargin(28, 22) : FMargin(38, 24));
}

FText SPWHouseholdPage::EverydayText() const
{
    if (Model->OpeningHome.bGrewUpInCare) return LOCTEXT("CareEveryday", "School mornings begin alongside other residents, with staff helping the day get started.");
    for (const FPWHouseholdView& Household : Model->Households)
    {
        if (!Household.bSelected) continue;
        return Household.EverydayText;
    }
    return FText::GetEmpty();
}

FNavigationReply SPWHouseholdPage::OnNavigation(const FGeometry& Geometry, const FNavigationEvent& Event)
{
    const auto Direction = Event.GetNavigationType();
    if (bStacked ? Direction == EUINavigation::Up || Direction == EUINavigation::Down : Direction == EUINavigation::Left || Direction == EUINavigation::Right)
        for (int32 Index = 0; Index < HouseholdRows.Num(); ++Index)
            if (HouseholdRows[Index]->HasKeyboardFocus() || HouseholdRows[Index]->HasFocusedDescendants())
                return FNavigationReply::Explicit(HouseholdRows[NextDoor(Index, Direction == EUINavigation::Down || Direction == EUINavigation::Right)]);
    return SCompoundWidget::OnNavigation(Geometry, Event);
}

TSharedPtr<SWidget> SPWHouseholdPage::GetChosenDoor() const
{
    for (int32 Index = 0; Index < HouseholdRows.Num(); ++Index)
        if (Model->Households.IsValidIndex(Index) && Model->Households[Index].bSelected) return HouseholdRows[Index];
    return HouseholdRows.IsEmpty() ? nullptr : HouseholdRows[0];
}

void SPWHouseholdPage::FocusRegion(bool bReverse, bool bFromFooter)
{
    for (const auto& Row : HouseholdRows) if (Row->HasKeyboardFocus() || Row->HasFocusedDescendants()) Region = 0;
    if (EditResourcesWidget->HasKeyboardFocus() || EditResourcesWidget->HasFocusedDescendants()) Region = 1;
    if (bFromFooter) Region = 2;
    Region = (Region + (bReverse ? 2 : 1)) % 3;
    if (Region == 1) OnFocusDetails.ExecuteIfBound(Details);
    else if (Region == 2) OnFocusFooter.ExecuteIfBound();
    else if (!HouseholdRows.IsEmpty()) PWUI::FocusWhenReady(AsShared(), HouseholdRows[0]);
}

#undef LOCTEXT_NAMESPACE
