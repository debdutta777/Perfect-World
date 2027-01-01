#include "UI/SPWCreationFlow.h"

#include "Framework/Application/SlateApplication.h"
#include "Input/Events.h"
#include "InputCoreTypes.h"
#include "PerfectWorldCharacterCreatorSubsystem.h"
#include "UI/PWCreationModel.h"
#include "UI/PWStyle.h"
#include "UI/PWWidgets.h"
#include "UI/SPWHouseholdPage.h"
#include "UI/SPWIdentityPage.h"
#include "UI/SPWReviewPage.h"
#include "UI/SPWSchoolPage.h"
#include "UI/SPWStreamPage.h"
#include "UI/SPWTraitsPage.h"
#include "UI/PWForm.h"
#include "UI/PWPieces.h"
#include "UI/SPWBackdrop.h"
#include "Widgets/Layout/SBorder.h"
#include "Widgets/Layout/SBox.h"
#include "Widgets/Layout/SWidgetSwitcher.h"
#include "Widgets/Layout/SScrollBar.h"
#include "Widgets/Layout/SScrollBox.h"
#include "Widgets/SBoxPanel.h"
#include "Widgets/SOverlay.h"
#include "Widgets/Text/STextBlock.h"

#define LOCTEXT_NAMESPACE "PerfectWorldCreationFlowUI"

// Header and footer rules of the creation flow, linked by name so the PerfectWorld.CreationPause automation can exercise
// them without a header (UP-06). The widget calls these same functions; sizes are the flow's own logical size.
namespace
{
FVector2D CpFlowSpaceOverride = FVector2D::ZeroVector;

/** The flow's own logical size; before the first layout it reports a roomy window so nothing starts squeezed. */
FVector2D CpFlowSpace(const SWidget& Flow)
{
    if (CpFlowSpaceOverride.X > 0.0 && CpFlowSpaceOverride.Y > 0.0) return CpFlowSpaceOverride;
    const FVector2D Size(Flow.GetCachedGeometry().GetLocalSize());
    return Size.X > 1.0 && Size.Y > 1.0 ? Size : FVector2D(1920.0, 1080.0);
}

/** The page's scroll region with the game's own focus ring. Its type name stays "SScrollBox", by which tools and tests find it. */
class SPWPageScroll final : public SScrollBox
{
public:
    virtual const FSlateBrush* GetFocusBrush() const override { return &PWUI::FStyle::Get().BrushFocusRing; }
};
} // namespace

namespace PWCreationPause
{
FText CreationStepName(const int32 Step)
{
    switch (Step)
    {
    case 0: return LOCTEXT("StepHousehold", "Household");
    case 1: return LOCTEXT("StepTraits", "Traits");
    case 2: return LOCTEXT("StepSchool", "School");
    case 3: return LOCTEXT("StepIdentity", "Identity");
    case 4: return LOCTEXT("StepStream", "Stream");
    default: return LOCTEXT("StepReview", "Review");
    }
}

/** The question each step asks: the heading of its page. */
FText CreationHeading(const int32 Step)
{
    switch (Step)
    {
    case 0: return LOCTEXT("HeadHousehold", "Where did you grow up?");
    case 1: return LOCTEXT("HeadTraits", "What is your background?");
    case 2: return LOCTEXT("HeadSchool", "Which school will you attend?");
    case 3: return LOCTEXT("HeadIdentity", "Who are you?");
    case 4: return LOCTEXT("HeadStream", "Which stream will you study?");
    default: return LOCTEXT("HeadReview", "Ready to begin?");
    }
}

FText CreationSubtitle(const int32 Step)
{
    switch (Step)
    {
    case 0: return LOCTEXT("SubHousehold", "Choose your starting household. This choice costs no points. Household Resources can change your opening home.");
    case 1: return LOCTEXT("SubTraits", "Spend exactly 1,000 points across twenty traits. You can change any choice before starting.");
    case 2: return LOCTEXT("SubSchool", "Twelve schools in Kolkata. Your money, marks and trials decide which will take you. Three are always open.");
    case 3: return LOCTEXT("SubIdentity", "None of this costs points or changes your stats. You are 16 and in Class XI when the story opens in Kolkata on 2 June 2042.");
    case 4: return LOCTEXT("SubStream", "A stream sets a timetable, not a destiny.");
    default: return LOCTEXT("SubReview", "Everything you chose, in one place. You can still change any of it.");
    }
}

/** From 1660 units wide the path of steps stands beside the heading. */
bool CreationPathBeside(const float Width) { return Width >= 1660.0f; }

/** Below 1000 units wide, steps other than the current one show their number alone, so the current name keeps its room. */
bool CreationRailNumbersOnly(const float Width) { return Width < 1000.0f; }

/** When the flow is short (1280x720 at 150% is 480 units tall) the heading scrolls with the page and the spacing closes up. */
bool CreationCompactChrome(const float Height) { return Height < 560.0f; }

/** The label of the forward button: it names the page it leads to. */
FText CreationNextLabel(const int32 Step)
{
    return FText::Format(LOCTEXT("NextFmt", "Next: {0}"), CreationStepName(FMath::Min(Step + 1, PWUI::CreationStepCount - 1)));
}

void SetCreationSpaceForTest(const float Width, const float Height) { CpFlowSpaceOverride = FVector2D(Width, Height); }
} // namespace PWCreationPause

void SPWCreationFlow::Construct(const FArguments& InArgs, UPerfectWorldCharacterCreatorSubsystem* InSubsystem)
{
    const PWUI::FStyle& Style = PWUI::FStyle::Get();
    Model = MakeShared<FPWCreationModel>(InSubsystem);
    NarrowLayout = InArgs._NarrowLayout;
    OnStartLife = InArgs._OnStartLife;
    OnBackToTitle = InArgs._OnBackToTitle;
    CurrentStep = FMath::Clamp(InArgs._InitialStep, 0, PWUI::CreationStepCount - 1);
    PageReveal = PageTransition.AddCurve(0.0f, 0.16f, ECurveEaseFunction::CubicOut);
    ModalReveal = ModalTransition.AddCurve(0.0f, 0.18f, ECurveEaseFunction::CubicOut);

    const auto Compact = [this]() { return PWCreationPause::CreationCompactChrome(static_cast<float>(CpFlowSpace(*this).Y)); };
    const auto Narrow = [this]() { return NarrowLayout.Get(false); };
    const auto Shown = [](TFunction<bool()> When) { return TAttribute<bool>::CreateLambda(MoveTemp(When)); };

    Pages = SNew(SWidgetSwitcher)
        .WidgetIndex_Lambda([this]() { return CurrentStep; })
        + SWidgetSwitcher::Slot()[SAssignNew(HouseholdPage, SPWHouseholdPage, Model.ToSharedRef())
            .NarrowLayout(NarrowLayout)
            .OnEditResources(FSimpleDelegate::CreateSP(this, &SPWCreationFlow::EditResources))
            .OnFocusDetails(FPWWidgetDelegate::CreateSP(this, &SPWCreationFlow::FocusDetails))
            .OnFocusFooter(FSimpleDelegate::CreateLambda([this]() { PWUI::FocusWhenReady(AsShared(), FooterControls); }))]
        + SWidgetSwitcher::Slot()[SAssignNew(TraitsPage, SPWTraitsPage, Model.ToSharedRef())
            .NarrowLayout(NarrowLayout)
            .OnOpenModal(FPWCreationModalDelegate::CreateSP(this, &SPWCreationFlow::OpenAllocationModal))
            .OnCloseModal(FSimpleDelegate::CreateSP(this, &SPWCreationFlow::CloseAllocationModal))
            .OnFocusFooter(FSimpleDelegate::CreateLambda([this]() { PWUI::FocusWhenReady(AsShared(), FooterControls); }))
            .OnRevealInspector(FPWCreationRevealDelegate::CreateLambda([this](TSharedPtr<SWidget> Target)
            {
                if (PageBody.IsValid()) PageBody->ScrollDescendantIntoView(Target, false, EDescendantScrollDestination::TopOrLeft);
            }))]
        + SWidgetSwitcher::Slot()[SAssignNew(SchoolPage, SPWSchoolPage, Model.ToSharedRef())
            .FlowSize_Lambda([this]() { return CpFlowSpace(*this); })
            .Viewport_Lambda([this]() { return PageBody.IsValid() ? PageBody->GetCachedGeometry() : FGeometry(); })
            .OnReveal(FPWWidgetDelegate::CreateLambda([this](TSharedPtr<SWidget> Target)
            {
                if (PageBody.IsValid()) PageBody->ScrollDescendantIntoView(Target, false, EDescendantScrollDestination::TopOrLeft);
            }))
            .OnFocusFooter(FSimpleDelegate::CreateLambda([this]() { PWUI::FocusWhenReady(AsShared(), FooterControls); }))]
        + SWidgetSwitcher::Slot()[SNew(SPWIdentityPage, Model.ToSharedRef())]
        + SWidgetSwitcher::Slot()[SAssignNew(StreamPage, SPWStreamPage, Model.ToSharedRef())
            .NarrowLayout(NarrowLayout)
            .OnFocusDetails(FPWWidgetDelegate::CreateSP(this, &SPWCreationFlow::FocusDetails))
            .OnFocusFooter(FSimpleDelegate::CreateLambda([this]() { PWUI::FocusWhenReady(AsShared(), FooterControls); }))]
        + SWidgetSwitcher::Slot()
        [
            SNew(SPWReviewPage, Model.ToSharedRef())
            .OnJumpToStep(FPWStepDelegate::CreateSP(this, &SPWCreationFlow::GoToStep))
        ];

    const auto Heading = [this, &Style, Compact, Narrow]()
    {
        return SNew(STextBlock).Tag(TEXT("CpStepHeader"))
            .Text_Lambda([this]() { return PWCreationPause::CreationHeading(CurrentStep); })
            .Font_Lambda([Compact, Narrow]() { return PWUI::FontPx(Compact() ? 28.0f : Narrow() ? 36.0f : 46.0f, PWUI::EFontWeight::Heading); })
            .LineHeightPercentage(0.86f).Margin(FMargin(0.0f, 0.0f, 0.0f, 8.0f)).ColorAndOpacity(FSlateColor(Style.TextPrimary));
    };
    const auto Subtitle = [this, &Style, Compact, Narrow]()
    {
        return SNew(STextBlock)
            .Text_Lambda([this]() { return PWCreationPause::CreationSubtitle(CurrentStep); })
            .Font_Lambda([Compact, Narrow]() { return PWUI::FontPx(Compact() ? 16.0f : Narrow() ? 18.0f : 20.0f); })
            .ColorAndOpacity(FSlateColor(Style.TextSecondary)).AutoWrapText(true);
    };
    TArray<FText> StepNames;
    for (int32 Step = 0; Step < PWUI::CreationStepCount; ++Step) StepNames.Add(PWCreationPause::CreationStepName(Step));
    const auto StepPath = [this, StepNames]()
    {
        return PWUI::MakeStepPath(StepNames, TAttribute<int32>::CreateLambda([this]() { return CurrentStep; }), [this](const int32 Step) { GoToStep(Step); },
            TAttribute<bool>::CreateLambda([this]() { return PWCreationPause::CreationRailNumbersOnly(static_cast<float>(CpFlowSpace(*this).X)); }),
            // Every page but Traits starts with an answer that stands. The points must all be spent, and a chosen school can close.
            [this](const int32 Step)
            {
                if (Step == static_cast<int32>(PWUI::ECreationStep::School)) return Model->Summary.SchoolProblem.IsEmpty();
                return Step != static_cast<int32>(PWUI::ECreationStep::Traits) || Model->Summary.Remaining == 0;
            });
    };
    // The steps stand beside the heading when the window has room for both, and above it otherwise.
    const auto PathBeside = [this]() { return PWCreationPause::CreationPathBeside(static_cast<float>(CpFlowSpace(*this).X)); };

    const auto HintUnlessCompact = [Compact](const FText& Key, const FText& Pad) -> TSharedRef<SWidget>
    { return PWUI::MakeShown(SNew(SPWKeyHint).Key(Key).Pad(Pad), TAttribute<bool>::CreateLambda([Compact]() { return !Compact(); })); };
    const auto FooterButton = [](const TAttribute<FText>& Label, const PWUI::EButtonKind Kind, TFunction<void()> Act, const TAttribute<bool>& bEnabled,
                                 TSharedPtr<SWidget> Hint, const bool bHintFirst, const float MinWidth)
    {
        return PWUI::MakeFormButton(Label, Kind, FOnClicked::CreateLambda([Act = MoveTemp(Act)]() { Act(); return FReply::Handled(); }),
                                    bEnabled, 62.0f, 21.0f, Hint, bHintFirst, MinWidth);
    };
    const TSharedRef<SWidget> BackButton = FooterButton(
        TAttribute<FText>::CreateLambda([this]() { return CurrentStep == 0 ? LOCTEXT("BackToTitle", "Back to title") : LOCTEXT("Back", "Back"); }),
        PWUI::EButtonKind::Secondary, [this]() { GoBack(); }, true, HintUnlessCompact(LOCTEXT("BackKey", "Esc"), LOCTEXT("BackPad", "B")), true, 150.0f);
    BackButton->SetVisibility(TAttribute<EVisibility>::CreateLambda([this]() { return IsConfirming() ? EVisibility::Collapsed : EVisibility::Visible; }));

    const TSharedRef<SWidget> NextButton = FooterButton(
        TAttribute<FText>::CreateLambda([this]() { return PWCreationPause::CreationNextLabel(CurrentStep); }),
        PWUI::EButtonKind::Primary, [this]() { GoToStep(CurrentStep + 1); }, true,
        // On a narrow page the points and Apply rank need the room of the key's name.
        PWUI::MakeShown(SNew(SPWKeyHint).Key(LOCTEXT("NextKey", "Ctrl+Enter")).Pad(LOCTEXT("NextPad", "RB")),
            TAttribute<bool>::CreateLambda([this, Compact, Narrow]() { return !Compact() && !(Narrow() && CurrentStep == static_cast<int32>(PWUI::ECreationStep::Traits)); })), false, 190.0f);
    NextButton->SetVisibility(TAttribute<EVisibility>::CreateLambda(
        [this]() { return CurrentStep < PWUI::CreationStepCount - 1 && !bConfirmingLeave ? EVisibility::Visible : EVisibility::Collapsed; }));

    const TSharedRef<SWidget> StartButton = FooterButton(LOCTEXT("StartLife", "Start Life"), PWUI::EButtonKind::Primary, [this]() { BeginStartConfirmation(); },
        TAttribute<bool>::CreateLambda([this]() { return Model->Summary.bReadyToStart; }), nullptr, false, 220.0f);
    StartButton->SetVisibility(TAttribute<EVisibility>::CreateLambda([this]()
    {
        return CurrentStep == PWUI::CreationStepCount - 1 && !bConfirmingStart ? EVisibility::Visible : EVisibility::Collapsed;
    }));

    const TSharedRef<SWidget> CancelButton = FooterButton(LOCTEXT("CancelStart", "Not yet"), PWUI::EButtonKind::Secondary,
        [this]() { CancelStartConfirmation(); }, true, HintUnlessCompact(LOCTEXT("BackKey", "Esc"), LOCTEXT("BackPad", "B")), true, 150.0f);
    CancelButton->SetVisibility(TAttribute<EVisibility>::CreateLambda([this]() { return bConfirmingStart ? EVisibility::Visible : EVisibility::Collapsed; }));
    CancelStartButton = CancelButton;

    const TSharedRef<SWidget> Stay = FooterButton(LOCTEXT("Stay", "Stay"), PWUI::EButtonKind::Secondary,
        [this]() { CancelLeaveConfirmation(); }, true, HintUnlessCompact(LOCTEXT("BackKey", "Esc"), LOCTEXT("BackPad", "B")), true, 150.0f);
    Stay->SetVisibility(TAttribute<EVisibility>::CreateLambda([this]() { return bConfirmingLeave ? EVisibility::Visible : EVisibility::Collapsed; }));
    StayButton = Stay;
    const TSharedRef<SWidget> LeaveButton = FooterButton(LOCTEXT("Leave", "Leave this character"), PWUI::EButtonKind::Secondary,
        [this]() { OnBackToTitle.ExecuteIfBound(); }, true, nullptr, false, 220.0f);
    LeaveButton->SetVisibility(TAttribute<EVisibility>::CreateLambda([this]() { return bConfirmingLeave ? EVisibility::Visible : EVisibility::Collapsed; }));

    // The confirmation stays up while Start Life runs (a slot chooser remembers a visible button to return to).
    const TSharedRef<SWidget> ConfirmButton = FooterButton(LOCTEXT("ConfirmStart", "Begin this life"), PWUI::EButtonKind::Primary,
        [this]() { RequestStartLife(); }, true, nullptr, false, 220.0f);
    ConfirmButton->SetVisibility(TAttribute<EVisibility>::CreateLambda([this]() { return bConfirmingStart ? EVisibility::Visible : EVisibility::Collapsed; }));

    // What the core said last. In a wide window it stands in the footer over the points, so the page never moves for it.
    // A chosen school that has closed is said on every page but its own and the review, which both say it themselves.
    const auto FooterMessage = [this]()
    {
        const bool bSaidThere = CurrentStep == static_cast<int32>(PWUI::ECreationStep::School) || CurrentStep == static_cast<int32>(PWUI::ECreationStep::Review);
        return Model->Message.IsEmpty() && !bSaidThere ? Model->Summary.SchoolProblem : Model->Message;
    };
    const auto MessageLine = [this, FooterMessage](const float Pixels)
    {
        return SNew(STextBlock)
            .Text_Lambda([this, FooterMessage]() { return Model->bMessageIsGood ? FText::Format(LOCTEXT("GoodFmt", "\u2713  {0}"), Model->Message) : FooterMessage(); })
            .Font(PWUI::FontPx(Pixels, PWUI::EFontWeight::SemiBold))
            .ColorAndOpacity_Lambda([this]() { return FSlateColor(Model->bMessageIsGood ? PWUI::FStyle::Get().Good : PWUI::FStyle::Get().Danger); })
            .AutoWrapText(true).Justification(ETextJustify::Center);
    };
    // The bar hangs in the page's margin: the page has the same width whether or not it scrolls.
    TSharedPtr<SScrollBar> PageBar;
    SAssignNew(PageBar, SScrollBar).Style(&Style.ScrollBar).Thickness(FVector2D(8.0, 8.0)).Padding(FMargin(2.0f, 0.0f));

    ChildSlot
    [
        SNew(SOverlay)
        + SOverlay::Slot()
        [
            SNew(SPWBackdrop).Soft(true)
            .Place_Lambda([this]()
            {
                static const FName Places[PWUI::CreationStepCount] = {TEXT("court"), TEXT("soft"), TEXT("court"), TEXT("garden"), TEXT("path"), TEXT("water")};
                return Places[CurrentStep];
            })
        ]
        + SOverlay::Slot()[PWUI::MakeCornerWork(TAttribute<float>::CreateLambda([Narrow]() { return Narrow() ? 0.0f : 84.0f; }))]
        + SOverlay::Slot()[PWUI::MakeCornerWork(TAttribute<float>::CreateLambda([Narrow, Compact]() { return Narrow() && !Compact() ? 60.0f : 0.0f; }), 8.0f)]
        + SOverlay::Slot()
        .Padding(TAttribute<FMargin>::CreateLambda([this, Narrow, Compact]()
        {
            if (Compact()) return FMargin(20, 8, 20, 10);
            if (Narrow()) return FMargin(56, 26, 56, 26);
            // On a wider screen than 16:9 the page keeps its width and stands in the middle.
            const float Side = FMath::Max(88.0f, static_cast<float>((CpFlowSpace(*this).X - 1920.0) * 0.5));
            return FMargin(Side, 46, Side, 46);
        }))
        [
            SNew(SBox).IsEnabled_Lambda([this]() { return !bAllocationModal; })
            [
                SNew(SVerticalBox)
                + SVerticalBox::Slot().AutoHeight()
                .Padding(TAttribute<FMargin>::CreateLambda([Compact]() { return Compact() ? FMargin(0, 0, 0, 4) : FMargin(0, 0, 0, 8); }))
                [SNew(SBox).Tag(TEXT("CpStepPath"))[PWUI::MakeShown(StepPath(), Shown([PathBeside]() { return !PathBeside(); }))]]
                + SVerticalBox::Slot().AutoHeight()
                [
                    PWUI::MakeShown(SNew(SOverlay)
                        + SOverlay::Slot()
                        [
                            SNew(SVerticalBox)
                            + SVerticalBox::Slot().AutoHeight()[Heading()]
                            + SVerticalBox::Slot().AutoHeight()[PWUI::MakeShown(Subtitle(), Shown([Narrow]() { return !Narrow(); }))]
                        ]
                        + SOverlay::Slot().HAlign(HAlign_Right).VAlign(VAlign_Top).Padding(0.0f, 8.0f, 0.0f, 0.0f)
                        [PWUI::MakeShown(StepPath(), Shown(PathBeside))],
                        Shown([Compact]() { return !Compact(); }))
                ]
                + SVerticalBox::Slot().AutoHeight()
                .Padding(TAttribute<FMargin>::CreateLambda([Compact, Narrow]() { return Compact() ? FMargin(0, 2, 0, 6) : Narrow() ? FMargin(0, 8, 0, 14) : FMargin(0, 8, 0, 20); }))
                [PWUI::MakeRule()]
                + SVerticalBox::Slot().FillHeight(1.0f)
                [
                    SNew(SOverlay)
                    + SOverlay::Slot().HAlign(HAlign_Right)
                    .Padding(TAttribute<FMargin>::CreateLambda([Narrow]() { return FMargin(0.0f, 0.0f, Narrow() ? -17.0f : -30.0f, 0.0f); }))
                    [PageBar.ToSharedRef()]
                    + SOverlay::Slot()
                    [
                    MakeTDecl<SPWPageScroll>("SScrollBox", __FILE__, __LINE__, RequiredArgs::MakeRequiredArgs()).Expose(PageBody) <<= SPWPageScroll::FArguments()
                    .ExternalScrollbar(PageBar)
                    .AllowOverscroll(EAllowOverscroll::No)
                    .NavigationDestination(EDescendantScrollDestination::IntoView)
                    .ScrollWhenFocusChanges(EScrollWhenFocusChanges::InstantScroll)
                    + SScrollBox::Slot()[PWUI::MakeShown(Heading(), Shown(Compact))]
                    + SScrollBox::Slot().Padding(0.0f, 0.0f, 0.0f, 12.0f)[PWUI::MakeShown(Subtitle(), Shown(Narrow))]
                    + SScrollBox::Slot()[Pages.ToSharedRef()]
                    ]
                ]
                + SVerticalBox::Slot().AutoHeight()
                [
                    // It takes no room while there is nothing to say.
                    SNew(SBox)
                    .Visibility_Lambda([this, Narrow, FooterMessage]() { return FooterMessage().IsEmpty() || IsConfirming() || !Narrow() ? EVisibility::Collapsed : EVisibility::HitTestInvisible; })
                    .Padding(FMargin(0.0f, 8.0f, 0.0f, 0.0f)).HAlign(HAlign_Center)
                    [MessageLine(18.0f)]
                ]
                + SVerticalBox::Slot().AutoHeight()
                [
                    PWUI::MakeShown(SNew(SBox).Padding(FMargin(0.0f, 6.0f, 0.0f, 0.0f)).HAlign(HAlign_Center)[TraitsPage->BuildBudget()],
                                    Shown([this, Compact]() { return CurrentStep == static_cast<int32>(PWUI::ECreationStep::Traits) && Compact(); }))
                ]
                + SVerticalBox::Slot().AutoHeight()
                .Padding(TAttribute<FMargin>::CreateLambda([Compact, Narrow]() { return FMargin(0, Compact() ? 6 : Narrow() ? 12 : 20, 0, 0); }))
                [
                    SAssignNew(FooterControls, SBox)
                    [
                        SNew(SHorizontalBox)
                        + SHorizontalBox::Slot().AutoWidth()[BackButton]
                        + SHorizontalBox::Slot().AutoWidth()[CancelButton]
                        + SHorizontalBox::Slot().AutoWidth()[Stay]
                        + SHorizontalBox::Slot().FillWidth(1.0f).HAlign(HAlign_Center).VAlign(VAlign_Center).Padding(24.0f, 0.0f)
                        [
                            SNew(SVerticalBox)
                            + SVerticalBox::Slot().AutoHeight()
                            [PWUI::MakeShown(MessageLine(17.0f), Shown([this, Narrow, FooterMessage]() { return !FooterMessage().IsEmpty() && !IsConfirming() && !Narrow(); }))]
                            + SVerticalBox::Slot().AutoHeight().HAlign(HAlign_Center)
                            [PWUI::MakeShown(TraitsPage->BuildBudget(), Shown([this, Compact]() { return CurrentStep == static_cast<int32>(PWUI::ECreationStep::Traits) && !Compact(); }))]
                            + SVerticalBox::Slot().AutoHeight()
                            [
                                PWUI::MakeShown(PWUI::MakePx(LOCTEXT("ConfirmPrompt", "Begin this life? Your choices are then fixed and the story starts."),
                                                             20.0f, PWUI::EFontWeight::SemiBold, Style.TextPrimary, true),
                                                Shown([this]() { return bConfirmingStart; }))
                            ]
                            + SVerticalBox::Slot().AutoHeight()
                            [
                                PWUI::MakeShown(PWUI::MakePx(LOCTEXT("LeavePrompt", "Leave this character? What you chose is not saved and will be lost."),
                                                             20.0f, PWUI::EFontWeight::SemiBold, Style.TextPrimary, true),
                                                Shown([this]() { return bConfirmingLeave; }))
                            ]
                        ]
                        + SHorizontalBox::Slot().AutoWidth()[NextButton]
                        + SHorizontalBox::Slot().AutoWidth()[StartButton]
                        + SHorizontalBox::Slot().AutoWidth()[ConfirmButton]
                        + SHorizontalBox::Slot().AutoWidth()[LeaveButton]
                    ]
                ]
            ]
        ]
        + SOverlay::Slot()
        [
            SNew(SBorder).BorderImage(&Style.BrushScrim)
            .Padding_Lambda([Narrow]() { return Narrow() ? FMargin(12.0f) : FMargin(32.0f); })
            .Visibility_Lambda([this]() { return bAllocationModal ? EVisibility::Visible : EVisibility::Collapsed; })
            .HAlign(HAlign_Right).VAlign(VAlign_Fill)
            [
                SAssignNew(AllocationModal, SBox)
                .WidthOverride_Lambda([this]()
                {
                    const float Width = GetCachedGeometry().GetLocalSize().X;
                    return FMath::Max(1.0f, NarrowLayout.Get(Width < 1320.0f) ? Width - 24.0f : FMath::Min(1240.0f, Width * .66f));
                })
            ]
        ]
    ];

    PageBody->SetIsFocusable(true);
    if (UPerfectWorldCharacterCreatorSubsystem* Creator = Model->GetSubsystem())
        if (!Creator->HasLifeStarted()) Creator->SetResumePoint(EPWResumePoint::Appearance); // GoToStep sets the real one below
    DraftAtOpening = ReadDraft();
    GoToStep(CurrentStep);
}

void SPWCreationFlow::Tick(const FGeometry& AllottedGeometry, double InCurrentTime, float InDeltaTime)
{
    SCompoundWidget::Tick(AllottedGeometry, InCurrentTime, InDeltaTime);
    if (PWUI::IsReducedMotion())
    {
        PageTransition.JumpToEnd();
        ModalTransition.JumpToEnd();
    }
    PageBody->SetRenderOpacity(PWUI::MotionLerp(PageReveal.GetLerp()));
    if (bAllocationModal) AllocationModal->SetRenderOpacity(PWUI::MotionLerp(ModalReveal.GetLerp()));
}

void SPWCreationFlow::GoToStep(int32 Step)
{
    if (bAllocationModal) return;
    PWUI::CancelPendingFocus(AsShared());
    // Focus leaves the old page at once: no key may reach a control that is no longer shown.
    if (Pages.IsValid() && Pages->HasFocusedDescendants()) FSlateApplication::Get().SetKeyboardFocus(PageBody, EFocusCause::SetDirectly);
    PageTransition.JumpToEnd();
    CurrentStep = FMath::Clamp(Step, 0, PWUI::CreationStepCount - 1);
    bConfirmingStart = bConfirmingLeave = false;
    Model->ClearMessage();

    // Remember where the player got to, so a save written now resumes on this page.
    if (UPerfectWorldCharacterCreatorSubsystem* Creator = Model->GetSubsystem())
    {
        if (!Creator->HasLifeStarted())
        {
            EPWResumePoint Point = EPWResumePoint::Appearance;
            switch (static_cast<PWUI::ECreationStep>(CurrentStep))
            {
            case PWUI::ECreationStep::Household: Point = EPWResumePoint::Appearance; break;
            case PWUI::ECreationStep::Traits: Point = EPWResumePoint::Allocation; break;
            case PWUI::ECreationStep::School: Point = EPWResumePoint::School; break;
            case PWUI::ECreationStep::Identity: Point = EPWResumePoint::Identity; break;
            case PWUI::ECreationStep::Stream: Point = EPWResumePoint::Stream; break;
            case PWUI::ECreationStep::Review: Point = EPWResumePoint::Review; break;
            }
            Creator->SetResumePoint(Point);
        }
    }
    Model->Refresh();
    if (TraitsPage.IsValid()) TraitsPage->DiscardProposal();
    if (SchoolPage.IsValid() && CurrentStep == static_cast<int32>(PWUI::ECreationStep::School)) SchoolPage->Open();
    if (PageBody.IsValid()) PageBody->ScrollToStart();
    PWUI::PlayMotion(PageTransition, AsShared());
    FocusActivePage();
}

void SPWCreationFlow::GoBack()
{
    if (CurrentStep <= 0)
    {
        if (ReadDraft() != DraftAtOpening)
        {
            BeginLeaveConfirmation();
            return;
        }
        OnBackToTitle.ExecuteIfBound();
        return;
    }
    GoToStep(CurrentStep - 1);
}

FString SPWCreationFlow::ReadDraft() const
{
    const UPerfectWorldCharacterCreatorSubsystem* Creator = Model->GetSubsystem();
    if (Creator == nullptr || Model->Traits.IsEmpty()) return FString();
    // Only read with the resume point on the first page, which is where Back to title stands.
    return Creator->PreviewTraitRank(Model->Traits[0].Id, Model->Traits[0].Rank).SourceDraftSnapshot;
}

void SPWCreationFlow::BeginLeaveConfirmation()
{
    Model->ClearMessage();
    PWUI::CancelPendingFocus(AsShared());
    bConfirmingLeave = true;
    PWUI::FocusWhenReady(AsShared(), StayButton);
}

void SPWCreationFlow::CancelLeaveConfirmation()
{
    bConfirmingLeave = false;
    FocusActivePage();
}

void SPWCreationFlow::RequestStartLife()
{
    if (!OnStartLife.IsBound())
    {
        return;
    }
    const FText Problem = OnStartLife.Execute();
    if (!Problem.IsEmpty())
    {
        // Refused: drop the confirmation and return focus to the page, so focus never rests on a collapsed button.
        Model->Message = Problem;
        bConfirmingStart = false;
        FocusActivePage();
    }
}

void SPWCreationFlow::BeginStartConfirmation()
{
    if (!Model->Summary.bReadyToStart)
    {
        return;
    }
    Model->ClearMessage();
    PWUI::CancelPendingFocus(AsShared());
    bConfirmingStart = true;
    // The Cancel button only becomes visible on the next layout pass, so focus it once it can take focus.
    if (CancelStartButton.IsValid())
    {
        PWUI::FocusWhenReady(AsShared(), CancelStartButton);
    }
}

void SPWCreationFlow::CancelStartConfirmation()
{
    bConfirmingStart = false;
    FocusActivePage();
}

void SPWCreationFlow::FocusActivePage()
{
    if (!Pages.IsValid()) return;
    // Not GetActiveWidget(): the switcher still names the page before until its next layout pass.
    TSharedPtr<SWidget> Target;
    if (CurrentStep == static_cast<int32>(PWUI::ECreationStep::Household)) Target = HouseholdPage->GetChosenDoor();
    else if (CurrentStep == static_cast<int32>(PWUI::ECreationStep::Stream)) Target = StreamPage->GetChosenCard();
    else if (CurrentStep == static_cast<int32>(PWUI::ECreationStep::School)) Target = SchoolPage->GetFirstFocus();
    if (!Target.IsValid()) Target = Pages->GetWidget(CurrentStep);
    if (Target.IsValid()) PWUI::FocusWhenReady(AsShared(), Target);
}

FReply SPWCreationFlow::OnKeyDown(const FGeometry& MyGeometry, const FKeyEvent& InKeyEvent)
{
    // A held key auto-repeats; menus react to the first press only.
    if (InKeyEvent.IsRepeat())
    {
        return FReply::Handled();
    }
    if (InKeyEvent.GetKey() == EKeys::Escape || InKeyEvent.GetKey() == EKeys::Gamepad_FaceButton_Right)
    {
        const auto Focus = FSlateApplication::Get().GetKeyboardFocusedWidget();
        if (Focus.IsValid() && Focus->GetTypeAsString().Contains(TEXT("EditableText")))
        {
            // The text editor handles IME/Escape first. If it bubbles, close editing before page Back.
            return FReply::Handled().SetUserFocus(PageBody.ToSharedRef(), EFocusCause::Navigation);
        }
        if (bConfirmingStart)
        {
            CancelStartConfirmation();
        }
        else if (bConfirmingLeave)
        {
            CancelLeaveConfirmation();
        }
        else
        {
            if (CurrentStep != static_cast<int32>(PWUI::ECreationStep::Traits) || !TraitsPage->CancelPendingProposal()) GoBack();
        }
        return FReply::Handled();
    }
    return SCompoundWidget::OnKeyDown(MyGeometry, InKeyEvent);
}

#undef LOCTEXT_NAMESPACE
