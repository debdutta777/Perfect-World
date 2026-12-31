#include "UI/SPWPauseMenu.h"

#include "Input/Events.h"
#include "InputCoreTypes.h"
#include "PerfectWorldCharacterCreatorSubsystem.h"
#include "PerfectWorldFrontEndHUD.h"
#include "PerfectWorldLaneLifeSubsystem.h"
#include "PerfectWorldExaminationBridge.h"
#include "PerfectWorldCommerceText.h" // R88
#include "UI/PWStyle.h"
#include "UI/PWWidgets.h"
#include "UI/PWPieces.h"
#include "UI/SPWAwakeningSigil.h"
#include "UI/SPWJournalPanel.h"
#include "UI/PWQuestText.h"
#include "UI/SPWQuestPanel.h"
#include "UI/SPWSettingsPanel.h"
#include "Widgets/Images/SImage.h"
#include "Widgets/Layout/SBorder.h"
#include "Widgets/Layout/SBox.h"
#include "Widgets/Layout/SScrollBox.h"
#include "Widgets/Layout/SWrapBox.h"
#include "Types/NavigationMetaData.h"
#include "Widgets/SBoxPanel.h"
#include "Widgets/SOverlay.h"
#include "Widgets/Text/STextBlock.h"

#define LOCTEXT_NAMESPACE "PerfectWorldPauseMenu"

// Layout and feedback rules the pause menu follows, linked by name so the PerfectWorld.CreationPause automation can
// exercise them without a header (UP-06). The widget calls these same functions.
namespace PWCreationPause
{
int32 PauseDensity(const float Width, const float Height)
{
    return (Height < 760.0f || Width < 760.0f) ? 1 : 0;
}

/** Short or narrow windows put the context beside the buttons instead of above them: the card's height is then the taller column's. */
bool PauseTwoColumn(const float Width, const float Height)
{
    return PauseDensity(Width, Height) > 0 && Width - 32.0f - 48.0f - 24.0f >= 560.0f;
}

/** One column's width. Two columns share the window less its 16 margins, 24 padding each side and a 24 gap. */
float PauseControlWidth(const float Width, const float Height)
{
    if (PauseTwoColumn(Width, Height)) return FMath::Clamp((Width - 32.0f - 48.0f - 24.0f) * 0.5f, 280.0f, 360.0f);
    const float Pad = PauseDensity(Width, Height) > 0 ? 24.0f : 48.0f;
    return FMath::Clamp(Width - 32.0f - Pad * 2.0f, 200.0f, 360.0f);
}

/** The width at which the wrap panel starts a new line: both columns when they fit side by side, else one. */
float PauseRowWidth(const float Width, const float Height)
{
    const float Column = PauseControlWidth(Width, Height);
    return PauseTwoColumn(Width, Height) ? Column * 2.0f + 24.0f : Column;
}

float PauseMaxHeight(const float, const float Height)
{
    return FMath::Max(120.0f, Height - 32.0f);
}

FText PauseSaveFeedbackText(const bool bSucceeded, const FText& CoreMessage, const int32 SuccessCount)
{
    if (bSucceeded)
    {
        const FText Base = CoreMessage.IsEmpty() ? LOCTEXT("SavedPlain", "Saved.") : CoreMessage;
        return SuccessCount >= 2 ? FText::Format(LOCTEXT("SavedAgainFmt", "{0} Saved {1} times."), Base, FText::AsNumber(SuccessCount))
                                 : Base;
    }
    return FText::Format(LOCTEXT("NotSavedFmt", "Not saved. {0}"),
                         CoreMessage.IsEmpty() ? LOCTEXT("NotSavedNoReason", "The save did not complete.") : CoreMessage);
}
} // namespace PWCreationPause

namespace
{
FVector2D CpPauseSpaceOverride = FVector2D::ZeroVector;
TFunction<FText(bool&)> CpPauseSaveHook;

/** The logical space the pause card may use: its parent, a centring box, is allotted the whole screen. */
FVector2D CpPauseSpace(const TWeakPtr<SWidget>& Self)
{
    if (CpPauseSpaceOverride.X > 0.0 && CpPauseSpaceOverride.Y > 0.0)
    {
        return CpPauseSpaceOverride;
    }
    const TSharedPtr<SWidget> Pinned = Self.Pin();
    const TSharedPtr<SWidget> Parent = Pinned.IsValid() ? Pinned->GetParentWidget() : nullptr;
    if (Parent.IsValid())
    {
        const FVector2D Size(Parent->GetCachedGeometry().GetLocalSize());
        if (Size.X > 1.0 && Size.Y > 1.0)
        {
            return Size;
        }
    }
    return FVector2D(1920.0, 1080.0);
}

bool CpPauseCompact(const TWeakPtr<SWidget>& Self)
{
    const FVector2D Space = CpPauseSpace(Self);
    return PWCreationPause::PauseDensity(static_cast<float>(Space.X), static_cast<float>(Space.Y)) > 0;
}

/** A 20 point button with a tighter vertical pad than MakeButton's (44 units tall at least). */
TSharedRef<SWidget> CpPauseButton(const FText& Label, const PWUI::EButtonKind Kind, FOnClicked OnClicked)
{
    return PWUI::MakeContentButton(
        SNew(SBox).HAlign(HAlign_Center).VAlign(VAlign_Center)
        [
            SNew(SPWLabelRoom)
            [
                SNew(STextBlock).Text(Label).Font(PWUI::Font(20, PWUI::EFontWeight::Medium))
                .ColorAndOpacity(FSlateColor::UseForeground()).Justification(ETextJustify::Center).AutoWrapText(true)
            ]
        ],
        Kind, OnClicked, false, true, FMargin(22.0f, 6.0f));
}

struct FCpPauseContext
{
    FText Name;
    FText Home;
    FText Place;
};

/** The living character, taken from the creator's own summary: nothing here is invented. */
FCpPauseContext CpGatherPauseContext(const APerfectWorldFrontEndHUD* Owner)
{
    FCpPauseContext Context;
    Context.Name = LOCTEXT("UnnamedLife", "Your life");
    FText City;
    const UPerfectWorldCharacterCreatorSubsystem* Creator = Owner != nullptr ? Owner->GetCreator() : nullptr;
    if (Creator != nullptr)
    {
        const FPWCreationSummary Summary = Creator->GetCreationSummary();
        Context.Name = Summary.FullName.IsEmpty() ? Context.Name : Summary.FullName;
        City = Summary.HomeCityText;
        const bool bBoth = !Summary.HouseholdName.IsEmpty() && !Summary.StreamName.IsEmpty();
        Context.Home = bBoth ? FText::Format(LOCTEXT("HomeStreamFmt", "{0}  \u00B7  {1}"), Summary.HouseholdName, Summary.StreamName)
                             : (Summary.HouseholdName.IsEmpty() ? Summary.StreamName : Summary.HouseholdName);
    }
    // Only one zone is built so far (the lane and its interiors, the zone every save names), so that is the place.
    const FText Zone = LOCTEXT("ZoneNabaparaLane", "Nabapara Lane");
    Context.Place = City.IsEmpty() ? Zone : FText::Format(LOCTEXT("PlaceFmt", "{0}, {1}"), Zone, City);
    return Context;
}
} // namespace

namespace PWCreationPause
{
void SetPauseSpaceForTest(const float Width, const float Height)
{
    CpPauseSpaceOverride = FVector2D(Width, Height);
}

void SetPauseSaveHookForTest(TFunction<FText(bool&)> Hook)
{
    CpPauseSaveHook = MoveTemp(Hook);
}
} // namespace PWCreationPause

void SPWPauseMenu::Construct(const FArguments& InArgs)
{
    Hud = InArgs._Hud;
    MenuContent = BuildMenuContent();

    const TWeakPtr<SWidget> Self = AsShared();
    ChildSlot
    [
        SAssignNew(ContentHolder, SBox)
        .MaxDesiredHeight_Lambda([Self]() { const FVector2D S = CpPauseSpace(Self); return FOptionalSize(PWCreationPause::PauseMaxHeight(static_cast<float>(S.X), static_cast<float>(S.Y))); })
        [
            MenuContent.ToSharedRef()
        ]
    ];

    PWUI::FocusWhenReady(AsShared(), ContentHolder);
    if (PWQuest::ConsumeOpenOnNextPause())
    {
        OpenQuests(true);
    }
    if (Hud.IsValid() && Hud->R88TakeInventoryRequest()) OpenInventory(true); // R88
}

FVector2D SPWPauseMenu::PauseSpaceOf(const TWeakPtr<SWidget>& Self)
{
    return CpPauseSpace(Self);
}

TSharedRef<SWidget> SPWPauseMenu::BuildMenuContent()
{
    const PWUI::FStyle& Style = PWUI::FStyle::Get();
    const TWeakPtr<SWidget> Self = AsShared();
    const TWeakObjectPtr<APerfectWorldFrontEndHUD> WeakHud = Hud;
    const FCpPauseContext Context = CpGatherPauseContext(Hud.Get());
    const TSharedRef<int32> SaveCount = MakeShared<int32>(0);

    ReturnToTitleButton = CpPauseButton(
        LOCTEXT("ReturnToTitle", "Return to Title"), PWUI::EButtonKind::Secondary,
        FOnClicked::CreateSPLambda(this, [this]()
        {
            BeginExitConfirmation(EPendingExit::ReturnToTitle, ReturnToTitleButton.ToSharedRef());
            return FReply::Handled();
        }));
    QuitButton = CpPauseButton(
        LOCTEXT("Quit", "Quit"), PWUI::EButtonKind::Secondary,
        FOnClicked::CreateSPLambda(this, [this]()
        {
            BeginExitConfirmation(EPendingExit::QuitGame, QuitButton.ToSharedRef());
            return FReply::Handled();
        }));

    const TSharedRef<SWidget> ResumeButton = CpPauseButton(
        LOCTEXT("Resume", "Resume"), PWUI::EButtonKind::Primary,
        FOnClicked::CreateSPLambda(this, [this]()
        {
            if (APerfectWorldFrontEndHUD* Owner = Hud.Get()) Owner->ResumeGame();
            return FReply::Handled();
        }));

    TodayButton = CpPauseButton(
        LOCTEXT("Today", "Today"), PWUI::EButtonKind::Secondary,
        FOnClicked::CreateSPLambda(this, [this]()
        {
            OpenToday();
            return FReply::Handled();
        }));

    QuestsButton = CpPauseButton(
        LOCTEXT("Quests", "Quests"), PWUI::EButtonKind::Secondary,
        FOnClicked::CreateSPLambda(this, [this]()
        {
            OpenQuests(false);
            return FReply::Handled();
        }));

    R88InventoryButton = CpPauseButton(LOCTEXT("Inventory", "Inventory"), PWUI::EButtonKind::Secondary,
        FOnClicked::CreateSPLambda(this, [this]() { OpenInventory(); return FReply::Handled(); })); // R88
    R88InventoryButton->SetTag(TEXT("R88PauseInventory"));
    // S03: the week planner entry, placed after Inventory.
    S03PlannerButton = CpPauseButton(LOCTEXT("S03Planner", "Week planner"), PWUI::EButtonKind::Secondary,
        FOnClicked::CreateSPLambda(this, [this]() { OpenPlanner(); return FReply::Handled(); }));
    S03PlannerButton->SetTag(TEXT("S03PauseWeekPlanner"));
    P312CountdownButton = CpPauseButton(LOCTEXT("P312Countdown", "Countdown"), PWUI::EButtonKind::Secondary,
        FOnClicked::CreateSPLambda(this, [this]() { P312OpenCountdown(); return FReply::Handled(); }));
    P312CountdownButton->SetTag(TEXT("P312PauseCountdown"));
    P406ExaminationButton = CpPauseButton(LOCTEXT("P406Examination", "Examination"), PWUI::EButtonKind::Secondary,
        FOnClicked::CreateSPLambda(this, [this]() { P406OpenExamination(); return FReply::Handled(); }));
    P406ExaminationButton->SetTag(TEXT("P406PauseExamination"));

    SettingsButton = CpPauseButton(
        LOCTEXT("Settings", "Settings"), PWUI::EButtonKind::Secondary,
        FOnClicked::CreateSPLambda(this, [this]()
        {
            OpenSettings();
            return FReply::Handled();
        }));

    const TSharedRef<SWidget> SaveButton = CpPauseButton(
        LOCTEXT("Save", "Save"), PWUI::EButtonKind::Secondary,
        FOnClicked::CreateSPLambda(this, [this, SaveCount]()
        {
            bool bSucceeded = false;
            APerfectWorldFrontEndHUD* Owner = Hud.Get();
            const FText Message = CpPauseSaveHook ? CpPauseSaveHook(bSucceeded)
                : Owner != nullptr ? Owner->SaveActiveGame(bSucceeded) : LOCTEXT("NoGameToSave", "There is no life to save.");
            const bool bChooser = !bSucceeded && Message.IsEmpty(); // the slot chooser took over and reports its own outcome
            *SaveCount = bSucceeded ? *SaveCount + 1 : 0;
            Status = bChooser ? FText::GetEmpty() : PWCreationPause::PauseSaveFeedbackText(bSucceeded, Message, *SaveCount);
            bStatusIsError = !bSucceeded && !bChooser;
            return FReply::Handled();
        }));

    const auto CompactVisibility = [Self](const bool bShowWhenCompact) -> EVisibility { return CpPauseCompact(Self) == bShowWhenCompact ? EVisibility::HitTestInvisible : EVisibility::Collapsed; };

    const auto ContextRow = [&Style, CompactVisibility](const FText& Label, const TAttribute<FText>& Value) -> TSharedRef<SWidget>
    {
        return SNew(SHorizontalBox)
            + SHorizontalBox::Slot().AutoWidth().VAlign(VAlign_Top)
            [
                SNew(SBox).MinDesiredWidth(84.0f)
                .Visibility_Lambda([CompactVisibility]() { return CompactVisibility(false); })
                [
                    PWUI::MakeText(Label, PWUI::ETextRole::Meta, Style.Accent)
                ]
            ]
            + SHorizontalBox::Slot().FillWidth(1.0f).VAlign(VAlign_Top)
            [
                PWUI::MakeText(Value, 15, Style.TextPrimary, false, true)
            ];
    };

    const TAttribute<FText> TimeText = TAttribute<FText>::CreateLambda([WeakHud]()
    {
        const UPWLaneLifeSubsystem* Life = UPWLaneLifeSubsystem::Get(WeakHud.Get());
        return Life != nullptr ? Life->GetClockText() : LOCTEXT("TimeUnavailable", "Time unavailable");
    });

    const TSharedRef<SWidget> ContextCard =
        SNew(SBorder)
        .BorderImage(&Style.BrushInset)
        .Padding_Lambda([Self]() { return CpPauseCompact(Self) ? FMargin(14.0f, 4.0f) : FMargin(18.0f, 14.0f); })
        [
            SNew(SVerticalBox)
            + SVerticalBox::Slot().AutoHeight()
            [
                SNew(STextBlock)
                .Text(Context.Name)
                .Font_Lambda([Self]() { return PWUI::Font(CpPauseCompact(Self) ? 20 : 26, true); })
                .ColorAndOpacity(FSlateColor(Style.TextPrimary))
                .AutoWrapText(true)
            ]
            + SVerticalBox::Slot().AutoHeight().Padding(0.0f, 4.0f, 0.0f, 0.0f)
            [
                SNew(SBox)
                .Visibility_Lambda([CompactVisibility, bHasHome = !Context.Home.IsEmpty()]()
                {
                    return bHasHome ? CompactVisibility(false) : EVisibility::Collapsed;
                })
                [
                    PWUI::MakeText(Context.Home, 15, Style.TextSecondary, false, true)
                ]
            ]
            + SVerticalBox::Slot().AutoHeight().Padding(0.0f, 8.0f, 0.0f, 0.0f)
            [
                ContextRow(LOCTEXT("PlaceLabel", "PLACE"), Context.Place)
            ]
            + SVerticalBox::Slot().AutoHeight().Padding(0.0f, 2.0f, 0.0f, 0.0f)
            [
                ContextRow(LOCTEXT("TimeLabel", "TIME"), TimeText)
            ]
            + SVerticalBox::Slot().AutoHeight().Padding(0.0f, 2.0f, 0.0f, 0.0f) // R88
            [ContextRow(LOCTEXT("WalletLabel", "WALLET"), TAttribute<FText>::CreateLambda([WeakHud]()
                { return PWCommerce::CmPauseWalletValue(WeakHud.IsValid() ? WeakHud->GetWorld() : nullptr); }))]
            + SVerticalBox::Slot().AutoHeight().Padding(0.0f, 6.0f, 0.0f, 0.0f)
            [
                SNew(SBox).Visibility_Lambda([CompactVisibility]() { return CompactVisibility(false); })
                [PWUI::MakeText(LOCTEXT("ClockHeld", "Time is held while the game is paused."), 14, Style.TextSecondary, false, true)]
            ]
        ];

    const TSharedRef<SWidget> SaveFeedback =
        SNew(SBorder)
        .Tag(TEXT("CpPauseSaveFeedback"))
        .BorderImage(&Style.BrushInset)
        .Padding(FMargin(0.0f))
        .Visibility_Lambda([this]() { return Status.IsEmpty() ? EVisibility::Collapsed : EVisibility::Visible; })
        [
            SNew(SHorizontalBox)
            + SHorizontalBox::Slot().AutoWidth()
            [
                SNew(SBox).WidthOverride(4.0f)
                [
                    SNew(SImage)
                    .Image_Lambda([this]() { return bStatusIsError ? &PWUI::FStyle::Get().BrushFillDanger : &PWUI::FStyle::Get().BrushFillGood; })
                ]
            ]
            + SHorizontalBox::Slot().AutoWidth().VAlign(VAlign_Top).Padding(12.0f, 8.0f, 0.0f, 8.0f)
            [
                SNew(STextBlock)
                .Text_Lambda([this]() { return bStatusIsError ? LOCTEXT("FailMark", "!") : LOCTEXT("OkMark", "\u2713"); })
                .Font(PWUI::Font(18, true))
                .ColorAndOpacity_Lambda([this]() { return FSlateColor(bStatusIsError ? PWUI::FStyle::Get().Danger : PWUI::FStyle::Get().Good); })
            ]
            + SHorizontalBox::Slot().FillWidth(1.0f).VAlign(VAlign_Center).Padding(10.0f, 8.0f, 12.0f, 8.0f)
            [
                SNew(STextBlock)
                .Text_Lambda([this]() { return Status; })
                .Font(PWUI::Font(16, true))
                .ColorAndOpacity_Lambda([this]() { return FSlateColor(bStatusIsError ? PWUI::FStyle::Get().Danger : PWUI::FStyle::Get().Good); })
                .AutoWrapText(true)
            ]
        ];

    const auto ColumnWidth = [Self]() { const FVector2D S = CpPauseSpace(Self); return PWCreationPause::PauseControlWidth(static_cast<float>(S.X), static_cast<float>(S.Y)); };
    const TSharedRef<SWidget> LeftColumn =
        SNew(SBox)
        .WidthOverride_Lambda(ColumnWidth)
        [
            SNew(SVerticalBox)
            + SVerticalBox::Slot().AutoHeight().HAlign(HAlign_Center).Padding(0.0f, 0.0f, 0.0f, 12.0f)
            [
                SNew(SBox).Visibility_Lambda([CompactVisibility]() { return CompactVisibility(false); })
                [SNew(SPWPicture).Path(FName(TEXT("Brand/mark_ink"))).Size(FVector2D(56.0, 56.0)).Tint(FSlateColor(Style.Accent))]
            ]
            + SVerticalBox::Slot().AutoHeight().HAlign(HAlign_Center)
            [
                SNew(STextBlock).Text(LOCTEXT("Title", "Paused")).Font_Lambda([Self]() { return PWUI::Font(CpPauseCompact(Self) ? 22 : 32, true); })
                .ColorAndOpacity(FSlateColor(Style.TextPrimary))
            ]
            + SVerticalBox::Slot().AutoHeight().Padding(0.0f, 8.0f, 0.0f, 8.0f)[ContextCard]
        ];

    // Two short labels share a row. One button a row stopped fitting a 480 unit high window when Inventory and the week planner
    // joined, and left a 1080 unit one no room for the seasonal Examination and Countdown entries.
    const auto Pair = [](const TSharedRef<SWidget>& First, const TSharedRef<SWidget>& Second) -> TSharedRef<SWidget>
    {
        return SNew(SHorizontalBox)
            + SHorizontalBox::Slot().FillWidth(1.0f).Padding(0.0f, 0.0f, 3.0f, 0.0f)[First]
            + SHorizontalBox::Slot().FillWidth(1.0f).Padding(3.0f, 0.0f, 0.0f, 0.0f)[Second];
    };
    // Today and Quests are equally near Resume, so Down says which one it means: the first.
    const TSharedRef<FNavigationMetaData> ResumeNavigation = MakeShared<FNavigationMetaData>();
    ResumeNavigation->SetNavigationExplicit(EUINavigation::Down, TodayButton);
    ResumeButton->AddMetadata(ResumeNavigation);
    const TSharedRef<SWidget> RightColumn =
        SNew(SBox)
        .WidthOverride_Lambda(ColumnWidth)
        [
            SNew(SVerticalBox)
            + SVerticalBox::Slot().AutoHeight().Padding(0.0f, 0.0f, 0.0f, 6.0f)[ResumeButton]
            + SVerticalBox::Slot().AutoHeight().Padding(0.0f, 0.0f, 0.0f, 6.0f)[Pair(TodayButton.ToSharedRef(), QuestsButton.ToSharedRef())]
            + SVerticalBox::Slot().AutoHeight().Padding(0.0f, 0.0f, 0.0f, 6.0f)[R88InventoryButton.ToSharedRef()] // R88
            + SVerticalBox::Slot().AutoHeight().Padding(0.0f, 0.0f, 0.0f, 6.0f)[S03PlannerButton.ToSharedRef()] // S03
            + SVerticalBox::Slot().AutoHeight()
            [SNew(SBox).Padding(0.0f, 0.0f, 0.0f, 6.0f).Visibility_Lambda([WeakHud]()
                { return P406Exam::P406PauseEntryVisible(WeakHud.IsValid() ? WeakHud->GetWorld() : nullptr)
                    ? EVisibility::Visible : EVisibility::Collapsed; })[P406ExaminationButton.ToSharedRef()]]
            + SVerticalBox::Slot().AutoHeight()
            [SNew(SBox).Padding(0.0f, 0.0f, 0.0f, 6.0f).Visibility_Lambda([WeakHud]()
                {
                    const auto* Life = UPWLaneLifeSubsystem::Get(WeakHud.Get());
                    return Life != nullptr && Life->GetSim().Countdown().has_value() ? EVisibility::Visible : EVisibility::Collapsed;
                })[P312CountdownButton.ToSharedRef()]]
            + SVerticalBox::Slot().AutoHeight().Padding(0.0f, 0.0f, 0.0f, 6.0f)[Pair(SettingsButton.ToSharedRef(), SaveButton)]
            + SVerticalBox::Slot().AutoHeight().Padding(0.0f, 0.0f, 0.0f, 6.0f)[SaveFeedback]
            + SVerticalBox::Slot().AutoHeight().Padding(0.0f, 0.0f, 0.0f, 6.0f)[ReturnToTitleButton.ToSharedRef()]
            + SVerticalBox::Slot().AutoHeight()[QuitButton.ToSharedRef()]
        ];

    const TSharedRef<SWidget> Column =
        SNew(SWrapBox)
        .PreferredSize_Lambda([Self]() { const FVector2D S = CpPauseSpace(Self); return PWCreationPause::PauseRowWidth(static_cast<float>(S.X), static_cast<float>(S.Y)); })
        .InnerSlotPadding(FVector2D(24.0, 8.0))
        + SWrapBox::Slot()[LeftColumn]
        + SWrapBox::Slot()[RightColumn];

    const TSharedRef<SWidget> Card =
        SNew(SBorder)
        .Tag(TEXT("CpPauseCard"))
        .BorderImage(&Style.BrushPanel)
        .Padding(0.0f)
        [
            SNew(SOverlay)
            + SOverlay::Slot()
            [
                SNew(SPWCornerBrackets)
            ]
            + SOverlay::Slot()
            [
                SNew(SBox)
                .Padding_Lambda([Self]() { return CpPauseCompact(Self) ? FMargin(24.0f, 8.0f) : FMargin(48.0f, 36.0f); })
                [
                    Column
                ]
            ]
        ];

    return SNew(SScrollBox)
        .ScrollBarStyle(&Style.ScrollBar)
        .AllowOverscroll(EAllowOverscroll::No)
        .NavigationDestination(EDescendantScrollDestination::IntoView)
        .ScrollWhenFocusChanges(EScrollWhenFocusChanges::InstantScroll)
        + SScrollBox::Slot()
        [
            Card
        ];
}

FReply SPWPauseMenu::OnKeyDown(const FGeometry& MyGeometry, const FKeyEvent& InKeyEvent)
{
    // A held key auto-repeats; menus react to the first press only.
    if (InKeyEvent.IsRepeat())
    {
        return FReply::Handled();
    }
    const FKey Key = InKeyEvent.GetKey();
    if (P406ExaminationPanel.IsValid() && (Key == EKeys::Escape || Key == EKeys::Gamepad_FaceButton_Right || Key == EKeys::Gamepad_Special_Right))
    {
        P406CloseExamination();
        return FReply::Handled();
    }
    if (P312CountdownPanel.IsValid() && (Key == EKeys::Escape || Key == EKeys::Gamepad_FaceButton_Right || Key == EKeys::Gamepad_Special_Right))
    {
        P312CloseCountdown();
        return FReply::Handled();
    }
    if (PendingExit != EPendingExit::None
        && (Key == EKeys::Escape || Key == EKeys::Gamepad_FaceButton_Right || Key == EKeys::Gamepad_Special_Right))
    {
        CancelExitConfirmation();
        return FReply::Handled();
    }
    if (bTodayOpen && (Key == EKeys::Escape || Key == EKeys::Gamepad_FaceButton_Right || Key == EKeys::Gamepad_Special_Right))
    {
        CloseToday();
        return FReply::Handled();
    }
    if (bS03PlannerOpen && (Key == EKeys::Escape || Key == EKeys::Gamepad_FaceButton_Right || Key == EKeys::Gamepad_Special_Right)) // S03
    {
        ClosePlanner();
        return FReply::Handled();
    }
    if (bQuestsOpen && (Key == EKeys::Escape || Key == EKeys::J || Key == EKeys::Gamepad_FaceButton_Right || Key == EKeys::Gamepad_Special_Right))
    {
        CloseQuests();
        return FReply::Handled();
    }
    // The settings panel handles its own keys (a key capture swallows Esc); an unhandled Esc or B closes it.
    if (bSettingsOpen && (Key == EKeys::Escape || Key == EKeys::Gamepad_FaceButton_Right || Key == EKeys::Gamepad_Special_Right))
    {
        CloseSettings();
        return FReply::Handled();
    }
    if (Key == EKeys::Escape || Key == EKeys::Gamepad_Special_Right)
    {
        if (APerfectWorldFrontEndHUD* Owner = Hud.Get())
        {
            Owner->ResumeGame();
        }
        return FReply::Handled();
    }
    return SCompoundWidget::OnKeyDown(MyGeometry, InKeyEvent);
}

#undef LOCTEXT_NAMESPACE
