#include "UI/SPWTitleScreen.h"

#include "Framework/Application/SlateApplication.h"
#include "Input/Events.h"
#include "InputCoreTypes.h"
#include "PerfectWorldCharacterCreatorSubsystem.h"
#include "UI/PWPieces.h"
#include "UI/PWStyle.h"
#include "UI/PWWidgets.h"
#include "UI/SPWBackdrop.h"
#include "UI/TitleR5Cards.h"
#include "Widgets/Images/SImage.h"
#include "Widgets/Layout/SBorder.h"
#include "Widgets/Layout/SBox.h"
#include "Widgets/Layout/SScrollBox.h"
#include "Widgets/Layout/SWidgetSwitcher.h"
#include "Widgets/Layout/SWrapBox.h"
#include "Widgets/SBoxPanel.h"
#include "Widgets/SOverlay.h"
#include "Widgets/Text/STextBlock.h"

#define LOCTEXT_NAMESPACE "PerfectWorldTitleScreen"

namespace
{
// Title layout constants, in logical (post-scaling) units. Prefixed Ti: the module compiles as unity blobs.
constexpr float TiMenuPreferred = 560.0f;   // the large action, and the column's width where there is room
constexpr float TiMenuMinimum = 280.0f;     // the narrowest it may be compressed to
constexpr float TiScrollPad = 24.0f;        // room for the scroll bar
constexpr float TiWideWidth = 1100.0f;      // from here, and at least this tall, the choices fit in one row under the picture
constexpr float TiWideHeight = 640.0f;
constexpr float TiLogoHeight = 443.0f;      // at 1080 units: the height the design gives the logo, with its shadow
constexpr float TiLogoAspect = 1335.0f / 850.0f;
constexpr float TiLogoStar = 99.0f / 850.0f; // the light at the Tower's top, from the top of the logo picture
constexpr float TiLogoRise = 11.0f / 443.0f;  // the spare room above the logo that may leave the screen
constexpr float TiFallbackWidth = 1280.0f;  // used before the first layout pass has given the widget a size
constexpr float TiFallbackHeight = 720.0f;
constexpr float TiCompactHeight = 600.0f;   // below this logical height a save summary joins its lines in pairs
constexpr float TiPanelPreferred = 860.0f;

/** Text that stands straight on the picture: a soft dark shadow keeps it clear of the water behind it. */
TSharedRef<STextBlock> TiText(const TAttribute<FText>& Text, const float Pixels, const PWUI::EFontWeight Weight, const FSlateColor& Colour,
                             const bool bWrap = true)
{
    return SNew(STextBlock).Text(Text).Font(PWUI::FontPx(Pixels, Weight)).ColorAndOpacity(Colour).Justification(ETextJustify::Center)
        .TextShapingMethod(ETextShapingMethod::FullShaping).AutoWrapText(bWrap)
        .ShadowOffset(FVector2D(0.0, 2.0)).ShadowColorAndOpacity(FLinearColor(0.0f, 0.02f, 0.03f, 0.75f));
}

FText TiJoin(const FText& A, const FText& B)
{
    if (A.IsEmpty() || B.IsEmpty()) return A.IsEmpty() ? B : A;
    return FText::Format(LOCTEXT("JoinFmt", "{0}  ·  {1}"), A, B);
}
} // namespace

SPWTitleScreen::FLayout SPWTitleScreen::ComputeLayout(const float Width, const float Height)
{
    FLayout Layout;
    Layout.bWide = Width >= TiWideWidth && Height >= TiWideHeight;
    Layout.LeftPad = Width < 760.0f ? 32.0f : 64.0f;
    Layout.MenuWidth = FMath::Clamp(Width - Layout.LeftPad - 2.0f * TiScrollPad, TiMenuMinimum, TiMenuPreferred);
    Layout.PanelWidth = FMath::Clamp(Width - 2.0f * TiScrollPad, TiMenuMinimum, TiPanelPreferred);
    const float Share = Height / 1080.0f;
    Layout.LogoHeight = Layout.bWide ? TiLogoHeight * FMath::Clamp(Share, 0.6f, 1.6f)
        : FMath::Min(FMath::Clamp(Height * 0.46f, 150.0f, 300.0f), Layout.MenuWidth / TiLogoAspect);
    Layout.bCorners = Layout.bWide;
    Layout.CornerSize = 110.0f * FMath::Clamp(Share, 0.7f, 1.6f);
    Layout.bCompactSummary = Height < TiCompactHeight;
    return Layout;
}

void SPWTitleScreen::SetSpaceForTest(const float Width, const float Height)
{
    SpaceForTest = (Width > 0.0f && Height > 0.0f) ? FVector2D(Width, Height) : FVector2D::ZeroVector;
}

SPWTitleScreen::FLayout SPWTitleScreen::CurrentLayout() const
{
    if (SpaceForTest.X > 0.0 && SpaceForTest.Y > 0.0)
    {
        return ComputeLayout(static_cast<float>(SpaceForTest.X), static_cast<float>(SpaceForTest.Y));
    }
    const FVector2D Size = GetCachedGeometry().GetLocalSize();
    if (Size.X < 1.0 || Size.Y < 1.0)
    {
        return ComputeLayout(TiFallbackWidth, TiFallbackHeight);
    }
    return ComputeLayout(static_cast<float>(Size.X), static_cast<float>(Size.Y));
}

/** One choice of the row: a serif word, a real button. */
TSharedRef<SWidget> SPWTitleScreen::MakeWord(const FText& Label, FOnClicked Click, const bool bEnabled)
{
    return PWUI::MakeContentButton(
        SNew(SBox).HAlign(HAlign_Center).VAlign(VAlign_Center)[TiText(Label, 28.0f, PWUI::EFontWeight::Heading, FSlateColor::UseForeground(), false)],
        PWUI::EButtonKind::Word, Click, false, bEnabled, FMargin(18.0f, 2.0f));
}

/** The one large action: Continue with the life it opens, or New Life when nothing is saved. */
TSharedRef<SWidget> SPWTitleScreen::MakePrimary(FOnClicked Click)
{
    const PWTitleR5::EContinueState State = Saves.GetContinueState();
    const PWTitleR5::FSlotSummary* Target = Saves.ContinueTarget();
    const bool bContinue = State != PWTitleR5::EContinueState::None && Target != nullptr;
    const TSharedRef<SVerticalBox> Words = SNew(SVerticalBox);
    // Never wider than the button less its mark and padding, so a long name wraps inside it.
    const auto Room = [this]() { return FMath::Max(120.0f, CurrentLayout().MenuWidth - 124.0f); };
    const auto AddLine = [&Words, Room](const FText& Text, const float Pixels, const PWUI::EFontWeight Weight, const float Opacity)
    {
        if (Text.IsEmpty()) return;
        const TSharedRef<STextBlock> Line = SNew(STextBlock).Text(Text).Font(PWUI::FontPx(Pixels, Weight)).ColorAndOpacity(FSlateColor::UseForeground())
            .TextShapingMethod(ETextShapingMethod::FullShaping).WrapTextAt_Lambda(Room);
        Line->SetRenderOpacity(Opacity);
        Words->AddSlot().AutoHeight()[Line];
    };
    AddLine(bContinue ? LOCTEXT("Continue", "Continue") : LOCTEXT("NewLifePrimary", "New Life"), 28.0f, PWUI::EFontWeight::SemiBold, 1.0f);
    if (bContinue)
    {
        AddLine(TiJoin(Target->Name, Target->Age), 18.0f, PWUI::EFontWeight::SemiBold, 0.95f);
        AddLine(TiJoin(Target->GameTime, Target->Place), 16.0f, PWUI::EFontWeight::Medium, 0.85f);
    }
    else
    {
        AddLine(LOCTEXT("LifeLine", "A whole life begins here."), 17.0f, PWUI::EFontWeight::Medium, 0.85f);
    }
    const TSharedRef<SWidget> Content = SNew(SHorizontalBox)
        + SHorizontalBox::Slot().FillWidth(1.0f)
        + SHorizontalBox::Slot().AutoWidth().VAlign(VAlign_Center).Padding(0.0f, 0.0f, 20.0f, 0.0f)
        [SNew(SPWPicture).Path(FName(TEXT("Brand/mark_ink"))).Size(FVector2D(60.0, 60.0)).Tint(FSlateColor::UseForeground())]
        + SHorizontalBox::Slot().AutoWidth().VAlign(VAlign_Center)
        [SNew(SBox).Tag(bContinue ? FName(TEXT("TitleR5ContinueCard")) : NAME_None).MaxDesiredWidth_Lambda(Room)[Words]]
        + SHorizontalBox::Slot().FillWidth(1.0f);
    return SNew(SBox).WidthOverride_Lambda([this]() { return CurrentLayout().MenuWidth; })
    [SNew(SOverlay)
        + SOverlay::Slot().Padding(-34.0f, -26.0f, -34.0f, -42.0f)
        [SNew(SBorder).BorderImage(&PWUI::FStyle::Get().BrushShadow).Visibility(EVisibility::HitTestInvisible)]
        + SOverlay::Slot()
        [SNew(SBox).MinDesiredHeight(98.0f)
            [PWUI::MakeContentButton(Content, PWUI::EButtonKind::Primary, Click, false, State != PWTitleR5::EContinueState::Blocked, FMargin(20.0f, 10.0f))]]];
}

/** What must be read beside the actions: why Continue is blocked, a recovered or unfinished save, and what Load offers. */
TSharedRef<SWidget> SPWTitleScreen::MakeNotes()
{
    const PWUI::FStyle& Style = PWUI::FStyle::Get();
    const TSharedRef<SVerticalBox> Notes = SNew(SVerticalBox).Tag(TEXT("TitleR5LoadNote"));
    const auto Add = [&Notes](const FText& Text, const float Pixels, const FLinearColor& Colour)
    {
        if (!Text.IsEmpty()) Notes->AddSlot().AutoHeight().Padding(0.0f, 2.0f)[TiText(Text, Pixels, PWUI::EFontWeight::Medium, FSlateColor(Colour))];
    };
    if (const PWTitleR5::FSlotSummary* Target = Saves.ContinueTarget())
    {
        if (Saves.GetContinueState() == PWTitleR5::EContinueState::Blocked)
        {
            // A failure carries its own mark, so it never relies on colour alone.
            Add(FText::Format(LOCTEXT("ErrorMark", "! {0}"), Target->Note), 18.0f, Style.Danger);
            Add(Saves.LoadableCount() > 0 ? LOCTEXT("BlockedOther", "Another save can still be loaded. Choose Load.")
                                          : LOCTEXT("BlockedNone", "No save here can be loaded. You can still begin a new life."), 18.0f, Style.TextPrimary);
        }
        else
        {
            Add(Target->Note, 17.0f, Target->State == PWTitleR5::ESlotState::Recovered ? Style.AccentBright : Style.TextPrimary);
        }
        const FText Count = Saves.Slots.Num() > 1
            ? FText::Format(LOCTEXT("SaveCount", "{0} saved lives on this device."), FText::AsNumber(Saves.Slots.Num())) : FText::GetEmpty();
        Add(TiJoin(TiJoin(Target->SavedAt, Target->SlotLabel), Count), 16.0f, Style.TextSecondary);
    }
    else if (!Saves.HasAny())
    {
        Add(LOCTEXT("NoSaves", "No saved lives yet. Continue and Load appear once you have saved a life."), 16.0f, Style.TextSecondary);
    }
    Notes->AddSlot().AutoHeight()
    [SNew(SBox).Visibility_Lambda([this]() { return Status.IsEmpty() ? EVisibility::Collapsed : EVisibility::HitTestInvisible; }).Padding(0.0f, 4.0f)
        [TiText(TAttribute<FText>::CreateLambda([this]() { return Status; }), 18.0f, PWUI::EFontWeight::SemiBold, FSlateColor(Style.Danger))]];
    return Notes;
}

TSharedRef<SWidget> SPWTitleScreen::MakeBack()
{
    return PWUI::MakeContentButton(
        SNew(SHorizontalBox)
            + SHorizontalBox::Slot().AutoWidth().VAlign(VAlign_Center).Padding(0.0f, 0.0f, 14.0f, 0.0f)
            [SNew(SPWKeyHint).Key(LOCTEXT("KeyEscape", "Esc")).Pad(LOCTEXT("PadBack", "B"))]
            + SHorizontalBox::Slot().AutoWidth().VAlign(VAlign_Center)
            [SNew(STextBlock).Text(LOCTEXT("Back", "Back")).Font(PWUI::FontPx(21.0f, PWUI::EFontWeight::SemiBold)).ColorAndOpacity(FSlateColor::UseForeground())],
        PWUI::EButtonKind::Secondary, FOnClicked::CreateSP(this, &SPWTitleScreen::ShowMain), false, true, FMargin(34.0f, 12.0f));
}

TSharedRef<SWidget> SPWTitleScreen::MakeSheet(const FText& Heading, const FText& Introduction, TSharedRef<SWidget> Body, TSharedRef<SWidget> Back)
{
    const PWUI::FStyle& Style = PWUI::FStyle::Get();
    return SNew(SBox).HAlign(HAlign_Center).VAlign(VAlign_Center).Padding(0.0f, 24.0f)
    [SNew(SBox).WidthOverride_Lambda([this]() { return CurrentLayout().PanelWidth; })
        [PWUI::MakeDialog(SNew(SVerticalBox)
            + SVerticalBox::Slot().AutoHeight()
            [SNew(STextBlock).Text(Heading).Font(PWUI::FontPx(46.0f, PWUI::EFontWeight::Heading)).ColorAndOpacity(FSlateColor(Style.TextPrimary))]
            + SVerticalBox::Slot().AutoHeight().Padding(0.0f, 4.0f, 0.0f, 16.0f)
            [SNew(STextBlock).Text(Introduction).Font(PWUI::FontPx(19.0f)).ColorAndOpacity(FSlateColor(Style.TextSecondary)).AutoWrapText(true)]
            + SVerticalBox::Slot().AutoHeight().Padding(0.0f, 0.0f, 0.0f, 20.0f)[PWUI::MakeRule()]
            // Only the body scrolls: the heading and Back stay in view at every size.
            + SVerticalBox::Slot().FillHeight(1.0f)
            [SNew(SScrollBox).ScrollBarStyle(&Style.ScrollBar).ScrollWhenFocusChanges(EScrollWhenFocusChanges::InstantScroll)
                .NavigationDestination(EDescendantScrollDestination::IntoView)
                + SScrollBox::Slot().Padding(0.0f, 0.0f, 12.0f, 0.0f)[Body]]
            + SVerticalBox::Slot().AutoHeight().HAlign(HAlign_Left).Padding(0.0f, 20.0f, 0.0f, 0.0f)[Back],
            FMargin(36.0f, 28.0f))]];
}

void SPWTitleScreen::Construct(const FArguments& InArgs, UPerfectWorldCharacterCreatorSubsystem* InCreator)
{
    (void)InCreator; // The slot summaries come from PWTitleR5, which reads the same slot projection the creator describes.
    PageReveal = PageTransition.AddCurve(0.0f, 0.16f, ECurveEaseFunction::CubicOut);
    PageTransition.JumpToEnd();
    OnContinue = InArgs._OnContinue;
    OnNewGame = InArgs._OnNewGame;
    OnLoad = InArgs._OnLoad;
    OnLoadSlot = InArgs._OnLoadSlot;
    OnSettings = InArgs._OnSettings;
    OnQuit = InArgs._OnQuit;
    Saves = InArgs._Saves != nullptr ? *InArgs._Saves : PWTitleR5::ReadTitleSaves();

    const TSharedRef<SWidget> MainView = BuildMainView();
    const TSharedRef<SWidget> CreditsView = BuildCreditsView();
    const TSharedRef<SWidget> SavesView = BuildSavesView();

    ChildSlot[SNew(SOverlay)
        + SOverlay::Slot()[SNew(SPWBackdrop)]
        // The views behind the menu dim the picture, so the panel is the only bright thing.
        + SOverlay::Slot()
        [SNew(SImage).Image(&PWUI::FStyle::Get().BrushScrim)
            .ColorAndOpacity(FLinearColor(1.0f, 1.0f, 1.0f, 0.75f))
            .Visibility_Lambda([this]() { return ActiveView != ViewMain || !CurrentLayout().bWide ? EVisibility::HitTestInvisible : EVisibility::Collapsed; })]
        + SOverlay::Slot()
        [SNew(SBox).Visibility_Lambda([this]() { return CurrentLayout().bCorners ? EVisibility::HitTestInvisible : EVisibility::Collapsed; })
            [PWUI::MakeCornerWork(TAttribute<float>::CreateLambda([this]() { return CurrentLayout().CornerSize; }))]]
        + SOverlay::Slot()
        [SAssignNew(ViewSwitcher, SWidgetSwitcher)
            + SWidgetSwitcher::Slot()[MainView] + SWidgetSwitcher::Slot()[CreditsView] + SWidgetSwitcher::Slot()[SavesView]]];
    FocusMenu();
}

void SPWTitleScreen::FocusMenu() { PWUI::FocusWhenReady(AsShared(), MainFocusTarget); }

TSharedRef<SWidget> SPWTitleScreen::BuildMainView()
{
    const PWUI::FStyle& Style = PWUI::FStyle::Get();
    const FSimpleDelegate NewLife = OnNewGame;
    const FSimpleDelegate Load = OnLoad;
    const FSimpleDelegate Settings = OnSettings;
    const FSimpleDelegate Quit = OnQuit;
    const PWTitleR5::EContinueState Continue = Saves.GetContinueState();
    const bool bHasContinue = Continue != PWTitleR5::EContinueState::None && Saves.ContinueTarget() != nullptr;
    const auto Run = [](const FSimpleDelegate& Target) { return FOnClicked::CreateLambda([Target]() { Target.ExecuteIfBound(); return FReply::Handled(); }); };

    // The large action: Continue when the most recent save can load, a disabled Continue when it cannot, New Life when
    // nothing is saved. A disabled button takes no focus, so focus falls to the first thing that can be done.
    const TSharedRef<SWidget> Primary = MakePrimary(
        bHasContinue ? FOnClicked::CreateLambda([this]() { if (OnContinue.IsBound()) Status = OnContinue.Execute(); return FReply::Handled(); })
                     : Run(NewLife));

    // The other choices: one row over the picture, or one to a line in a small window. The same buttons serve both.
    const TSharedRef<SWrapBox> Choices = SNew(SWrapBox)
        .PreferredSize_Lambda([this]() { return CurrentLayout().bWide ? 4000.0f : 1.0f; });
    bool bFirst = true;
    const auto AddChoice = [this, &Choices, &bFirst](const TSharedRef<SWidget>& Word)
    {
        if (!bFirst)
        {
            const TSharedRef<SWidget> Mark = SNew(SBox).Padding(6.0f, 0.0f)[PWUI::MakeMark()];
            Mark->SetVisibility(TAttribute<EVisibility>::CreateLambda([this]() { return CurrentLayout().bWide ? EVisibility::HitTestInvisible : EVisibility::Collapsed; }));
            Choices->AddSlot().VAlign(VAlign_Center)[Mark];
        }
        bFirst = false;
        Choices->AddSlot().VAlign(VAlign_Center)
        [SNew(SBox).WidthOverride_Lambda([this]() { const FLayout L = CurrentLayout(); return L.bWide ? FOptionalSize() : FOptionalSize(L.MenuWidth); })[Word]];
    };
    TSharedPtr<SWidget> NewLifeWord = Primary;
    if (bHasContinue)
    {
        NewLifeWord = MakeWord(LOCTEXT("NewLifeSecondary", "New Life"), Run(NewLife));
        AddChoice(NewLifeWord.ToSharedRef());
    }
    const TSharedRef<SWidget> LoadWord = MakeWord(LOCTEXT("Load", "Load"),
        FOnClicked::CreateLambda([this, Load]() -> FReply
        {
            if (OnLoadSlot.IsBound() && Saves.HasAny()) return ShowSaves();
            Load.ExecuteIfBound();
            return FReply::Handled();
        }), Saves.HasAny());
    AddChoice(LoadWord);
    AddChoice(MakeWord(LOCTEXT("Settings", "Settings"), Run(Settings)));
    AddChoice(MakeWord(LOCTEXT("Credits", "Credits"), FOnClicked::CreateSP(this, &SPWTitleScreen::ShowCredits)));
    AddChoice(MakeWord(LOCTEXT("Quit", "Quit"), Run(Quit)));

    // Where focus starts: Continue when it works, otherwise Load when another save can load, otherwise New Life.
    MainFocusTarget = Continue != PWTitleR5::EContinueState::Blocked ? Primary : Saves.LoadableCount() > 0 ? LoadWord : NewLifeWord.ToSharedRef();

    const TSharedRef<SWidget> Logo = SNew(SOverlay)
        + SOverlay::Slot()
        [SNew(SPWPicture).Path(FName(TEXT("Brand/logo_stack")))
            .Size_Lambda([this]() { const double H = CurrentLayout().LogoHeight; return FVector2D(H * TiLogoAspect, H); })]
        // The light at the top of the Tower breathes slowly.
        + SOverlay::Slot().HAlign(HAlign_Center).VAlign(VAlign_Top)
        .Padding(TAttribute<FMargin>::CreateLambda([this]() { const float H = CurrentLayout().LogoHeight; return FMargin(0.0f, H * (TiLogoStar - 0.14f), 0.0f, 0.0f); }))
        [SNew(SPWPicture).Path(FName(TEXT("Look/light")))
            .Size_Lambda([this]() { const double S = CurrentLayout().LogoHeight * 0.28; return FVector2D(S, S); })
            .Tint_Lambda([]()
            {
                const float Wave = PWUI::IsReducedMotion() ? 0.5f : 0.5f + 0.5f * static_cast<float>(FMath::Sin(FSlateApplication::Get().GetCurrentTime() * 0.9));
                return FSlateColor(FLinearColor(1.0f, 0.86f, 0.55f, 0.12f + 0.34f * Wave));
            })];

    const FText Place = LOCTEXT("TitlePlace", "Kolkata · 2 June 2042");
    const TSharedRef<SWidget> Foot = SNew(SVerticalBox)
        + SVerticalBox::Slot().AutoHeight()
        [TiText(bHasContinue ? FText::Format(LOCTEXT("FootFmt", "{0}   {1}"), LOCTEXT("LifeLine", "A whole life begins here."), Place) : Place,
                18.0f, PWUI::EFontWeight::Regular, FSlateColor(Style.TextSecondary))]
        + SVerticalBox::Slot().AutoHeight().Padding(0.0f, 2.0f, 0.0f, 0.0f)
        [TiText(LOCTEXT("BuildVersion", "0.1.0 · Development build"), 14.0f, PWUI::EFontWeight::Regular, FSlateColor(Style.TextMuted))];

    // A note about the save pushes the choices up from the water onto the pale stone; a soft shade keeps them readable there.
    const bool bLongNote = bHasContinue && !Saves.ContinueTarget()->Note.IsEmpty();

    // One scrolling page. When everything fits (always, in the wide form) the middle gap opens and pushes the actions to the
    // foot of the screen; when it does not, the page scrolls and nothing is cut off.
    return SNew(SScrollBox).ScrollBarStyle(&Style.ScrollBar).ScrollWhenFocusChanges(EScrollWhenFocusChanges::InstantScroll)
        + SScrollBox::Slot()
        [SNew(SBox)
            .MinDesiredHeight_Lambda([this]() { return FMath::Max(0.0f, static_cast<float>(GetCachedGeometry().GetLocalSize().Y) - 2.0f); })
            [SNew(SVerticalBox)
                + SVerticalBox::Slot().AutoHeight().HAlign(HAlign_Center)
                .Padding(TAttribute<FMargin>::CreateLambda([this]() { const FLayout L = CurrentLayout(); return FMargin(0.0f, L.bWide ? -TiLogoRise * L.LogoHeight : 0.0f, 0.0f, 0.0f); }))[Logo]
                + SVerticalBox::Slot().FillHeight(1.0f)
                + SVerticalBox::Slot().AutoHeight().HAlign(HAlign_Center)[Primary]
                + SVerticalBox::Slot().AutoHeight().HAlign(HAlign_Center)
                [SNew(SOverlay)
                    + SOverlay::Slot().Padding(-70.0f, -20.0f)
                    [SNew(SBorder).BorderImage(&Style.BrushShadow).BorderBackgroundColor(FLinearColor(1.0f, 1.0f, 1.0f, 0.72f))
                        .Visibility(bLongNote ? EVisibility::HitTestInvisible : EVisibility::Collapsed)]
                    + SOverlay::Slot()
                    [SNew(SVerticalBox)
                        + SVerticalBox::Slot().AutoHeight().HAlign(HAlign_Center).Padding(8.0f, 14.0f, 8.0f, 6.0f)[Choices]
                        + SVerticalBox::Slot().AutoHeight().HAlign(HAlign_Center)
                        [SNew(SBox).WidthOverride_Lambda([this]() { const FLayout L = CurrentLayout(); return L.bWide ? 900.0f : L.MenuWidth; })[MakeNotes()]]]]
                + SVerticalBox::Slot().AutoHeight()
                .Padding(TAttribute<FMargin>::CreateLambda([this]() { return FMargin(8.0f, 6.0f, 8.0f, CurrentLayout().bWide ? 26.0f : 20.0f); }))[Foot]]];
}

TSharedRef<SWidget> SPWTitleScreen::BuildCreditsView()
{
    const PWUI::FStyle& Style = PWUI::FStyle::Get();
    const TSharedRef<SVerticalBox> List = SNew(SVerticalBox);
    const auto Add = [&List, &Style](const FText& What, const FText& Who, const FText& Terms)
    {
        List->AddSlot().AutoHeight()[SNew(STextBlock).Text(What).Font(PWUI::FontPx(16.0f, PWUI::EFontWeight::SemiBold)).ColorAndOpacity(FSlateColor(Style.Accent)).AutoWrapText(true)];
        List->AddSlot().AutoHeight()[SNew(STextBlock).Text(Who).Font(PWUI::FontPx(21.0f, PWUI::EFontWeight::Medium)).ColorAndOpacity(FSlateColor(Style.TextPrimary)).AutoWrapText(true)];
        List->AddSlot().AutoHeight().Padding(0.0f, 0.0f, 0.0f, 18.0f)
        [SNew(STextBlock).Text(Terms).Font(PWUI::FontPx(17.0f)).ColorAndOpacity(FSlateColor(Style.TextSecondary)).AutoWrapText(true)];
    };
    const FText Ofl = LOCTEXT("CreditsLicense", "SIL Open Font License 1.1");
    Add(LOCTEXT("CreditsMade", "Made with"), LOCTEXT("CreditsMadeWith", "Unreal Engine"), LOCTEXT("CreditsEpic", "Epic Games"));
    Add(LOCTEXT("CreditsHeadings", "Lettering of headings"), LOCTEXT("CreditsTiro", "Tiro Bangla by Tiro Typeworks"),
        FText::Format(LOCTEXT("CreditsTiroTerms", "Copyright 2020 The Indigo Project Authors. {0}"), Ofl));
    Add(LOCTEXT("CreditsText", "Lettering of text"), LOCTEXT("CreditsFont", "Hind Siliguri by Indian Type Foundry"),
        FText::Format(LOCTEXT("CreditsHindTerms", "Copyright 2015 Indian Type Foundry. {0}"), Ofl));
    const TSharedRef<SWidget> Back = MakeBack();
    CreditsFocusTarget = Back;
    return MakeSheet(LOCTEXT("CreditsHeading", "Credits"), LOCTEXT("CreditsProject", "Perfect World: Awakening"), List, Back);
}

TSharedRef<SWidget> SPWTitleScreen::BuildSaveCard(const PWTitleR5::FSlotSummary& Summary)
{
    const int32 Slot = Summary.Slot;
    const TAttribute<bool> Compact = TAttribute<bool>::CreateLambda([this]() { return CurrentLayout().bCompactSummary; });
    // A save that cannot be read is nothing to press: a plain plate, so its reason stays in full contrast.
    if (!Summary.CanLoad())
    {
        return SNew(SBox).Tag(TEXT("TitleR5SaveCard"))
            [SNew(SPWPlate).BorderImage(&PWUI::FStyle::Get().BrushInset).Padding(FMargin(24.0f, 16.0f))[PWTitleR5::MakeSummaryBody(Summary, Compact)]];
    }
    return SNew(SBox).Tag(TEXT("TitleR5SaveCard"))
        [PWUI::MakeContentButton(
            PWTitleR5::MakeSummaryBody(Summary, Compact), PWUI::EButtonKind::Card,
            FOnClicked::CreateLambda([this, Slot]()
            {
                if (OnLoadSlot.IsBound()) LoadStatus = OnLoadSlot.Execute(Slot);
                return FReply::Handled();
            }),
            false, true, FMargin(24.0f, 16.0f))];
}

// Load, on the title: every saved life as the same summary, newest first. A slot that cannot be read is listed with its
// reason and cannot be chosen, so a damaged file never hides the others and never crashes the list.
TSharedRef<SWidget> SPWTitleScreen::BuildSavesView()
{
    const PWUI::FStyle& Style = PWUI::FStyle::Get();
    const TSharedRef<SVerticalBox> List = SNew(SVerticalBox);
    TSharedPtr<SWidget> FirstLoadable;
    for (const PWTitleR5::FSlotSummary& Summary : Saves.Slots)
    {
        const TSharedRef<SWidget> Card = BuildSaveCard(Summary);
        if (!FirstLoadable.IsValid() && Summary.CanLoad())
        {
            FirstLoadable = Card;
        }
        List->AddSlot().AutoHeight().Padding(0, 0, 0, 12)[Card];
    }
    List->AddSlot().AutoHeight()
    [SNew(SBox).Visibility_Lambda([this]() { return LoadStatus.IsEmpty() ? EVisibility::Collapsed : EVisibility::HitTestInvisible; })
        [PWUI::MakeText(TAttribute<FText>::CreateLambda([this]() { return LoadStatus; }), 16, Style.Danger, false, true)]];
    const TSharedRef<SWidget> Back = MakeBack();
    SavesFocusTarget = FirstLoadable.IsValid() ? FirstLoadable : TSharedPtr<SWidget>(Back);
    return MakeSheet(LOCTEXT("SavesHeading", "Saved lives"), LOCTEXT("SavesSub", "Choose a life to continue. The most recent is first."), List, Back);
}

void SPWTitleScreen::Tick(const FGeometry& AllottedGeometry, double InCurrentTime, float InDeltaTime)
{
    SCompoundWidget::Tick(AllottedGeometry, InCurrentTime, InDeltaTime);
    if (PWUI::IsReducedMotion()) PageTransition.JumpToEnd();
    ViewSwitcher->SetRenderOpacity(PWUI::MotionLerp(PageReveal.GetLerp()));
}

FReply SPWTitleScreen::SwitchView(const int32 View, const TWeakPtr<SWidget>& Focus)
{
    ActiveView = View;
    ViewSwitcher->SetActiveWidgetIndex(View);
    PageTransition.JumpToEnd();
    PWUI::PlayMotion(PageTransition, AsShared());
    PWUI::CancelPendingFocus(AsShared());
    PWUI::FocusWhenReady(AsShared(), Focus);
    return FReply::Handled();
}

FReply SPWTitleScreen::ShowCredits()
{
    return SwitchView(ViewCredits, CreditsFocusTarget);
}

FReply SPWTitleScreen::ShowSaves()
{
    LoadStatus = FText::GetEmpty();
    return SwitchView(ViewSaves, SavesFocusTarget);
}

FReply SPWTitleScreen::ShowMain()
{
    return SwitchView(ViewMain, MainFocusTarget);
}

FReply SPWTitleScreen::OnKeyDown(const FGeometry& Geometry, const FKeyEvent& Event)
{
    // A held key auto-repeats; menus react to the first press only.
    if (Event.IsRepeat())
    {
        return FReply::Handled();
    }
    if (ActiveView != ViewMain && (Event.GetKey() == EKeys::Escape || Event.GetKey() == EKeys::Gamepad_FaceButton_Right)) return ShowMain();
    return SCompoundWidget::OnKeyDown(Geometry, Event);
}

#undef LOCTEXT_NAMESPACE
