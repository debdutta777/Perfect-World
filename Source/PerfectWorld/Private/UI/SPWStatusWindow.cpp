#include "UI/SPWStatusWindow.h"

#include "Brushes/SlateRoundedBoxBrush.h"
#include "Framework/Application/SlateApplication.h"
#include "Input/Events.h"
#include "InputCoreTypes.h"
#include "UI/PWStatusPaint.h"
#include "UI/PWStatusParts.h"
#include "Widgets/Input/SButton.h"
#include "Widgets/Layout/SBorder.h"
#include "Widgets/Layout/SDPIScaler.h"
#include "Widgets/Layout/SScrollBox.h"
#include "Widgets/SNullWidget.h"
#include "Widgets/SOverlay.h"

#define LOCTEXT_NAMESPACE "PWStatusWindow"

namespace
{
using namespace PWStatusParts;

TWeakPtr<SPWStatusWindow>& StLive()
{
    static TWeakPtr<SPWStatusWindow> Live;
    return Live;
}

struct FStBrushes
{
    FSlateBrush Rest, RowHover, RowDown, Outline, OutlineHover, Primary, PrimaryHover, Chosen, Ring, Cap, Scrim, Note;
    FStBrushes()
    {
        const PWUI::FStyle& Style = Look();
        const FLinearColor Line = Style.TextPrimary.CopyWithNewOpacity(0.30f);
        Rest = FSlateRoundedBoxBrush(FLinearColor::Transparent, 6.0f);
        RowHover = FSlateRoundedBoxBrush(Style.TextPrimary.CopyWithNewOpacity(0.05f), 6.0f);
        RowDown = FSlateRoundedBoxBrush(Style.TextPrimary.CopyWithNewOpacity(0.10f), 6.0f);
        Outline = FSlateRoundedBoxBrush(Style.Background.CopyWithNewOpacity(0.35f), 6.0f, Line, 1.0f);
        OutlineHover = FSlateRoundedBoxBrush(Style.TextPrimary.CopyWithNewOpacity(0.07f), 6.0f, Style.Accent, 1.0f);
        Primary = FSlateRoundedBoxBrush(Style.Accent, 6.0f);
        PrimaryHover = FSlateRoundedBoxBrush(PWUI::Srgb(0xF2, 0xC7, 0x87), 6.0f);
        Chosen = FSlateRoundedBoxBrush(Style.Accent.CopyWithNewOpacity(0.10f), 6.0f, Style.Accent.CopyWithNewOpacity(0.85f), 1.0f);
        Ring = FSlateRoundedBoxBrush(FLinearColor::Transparent, 8.0f, Style.Focus, 2.0f);
        Cap = FSlateRoundedBoxBrush(FLinearColor::Transparent, 4.0f, Style.TextPrimary.CopyWithNewOpacity(0.42f), 1.0f);
        Scrim = FSlateRoundedBoxBrush(Style.Background.CopyWithNewOpacity(0.66f), 14.0f);
        Note = FSlateRoundedBoxBrush(Style.Background.CopyWithNewOpacity(0.78f), 6.0f, Style.TextPrimary.CopyWithNewOpacity(0.16f), 1.0f);
    }
    static const FStBrushes& Get()
    {
        static const FStBrushes Brushes;
        return Brushes;
    }
};

} // namespace

SPWStatusWindow::~SPWStatusWindow() = default;

TSharedPtr<SPWStatusWindow> SPWStatusWindow::GetLive() { return StLive().Pin(); }

SPWStatusWindow::EMode SPWStatusWindow::ModeFor(const FVector2D& LogicalSize)
{
    if (LogicalSize.X >= 1200.0 && LogicalSize.Y >= 660.0)
    {
        return EMode::Wide;
    }
    return LogicalSize.X >= 760.0 ? EMode::Narrow : EMode::Small;
}

FVector2D SPWStatusWindow::LogicalFor(const FVector2D& Pixels, const float InLayoutScale, const float InTextScale)
{
    return Pixels / static_cast<double>(FMath::Max(1.0f, InLayoutScale) * FMath::Clamp(InTextScale, 1.0f, 1.5f));
}

void SPWStatusWindow::Construct(const FArguments& InArgs)
{
    OnClose = InArgs._OnClose;
    TextScale = FMath::Clamp(InArgs._TextScale, 1.0f, 1.5f);
    SpaceForTest = InArgs._SpaceForTest;
    if (SpaceForTest.X > 0.0)
    {
        Logical = LogicalFor(SpaceForTest, 1.0f, TextScale);
    }
    Mode = ModeFor(Logical);
    // The page unrolls in 200 ms, then the thread runs round it. With reduced motion both are simply there.
    OpeningPage = Opening.AddCurve(0.0f, 0.20f, ECurveEaseFunction::CubicOut);
    OpeningThread = Opening.AddCurve(0.10f, 0.75f, ECurveEaseFunction::CubicOut);
    TurningPage = Turning.AddCurve(0.0f, 0.16f, ECurveEaseFunction::CubicOut);
    TyingThread = Tying.AddCurve(0.0f, 0.80f, ECurveEaseFunction::CubicInOut);
    Turning.JumpToEnd();
    Tying.JumpToEnd();
    Model.Load(InArgs._Content);

    ChildSlot
    [
        SNew(SOverlay)
        + SOverlay::Slot()[SNew(SImage).Image(&Look().BrushScrim)]
        + SOverlay::Slot()
        [
            SNew(SDPIScaler)
            .DPIScale_Lambda([this]() { return FMath::Max(1.0f, LayoutScale) * TextScale / FMath::Max(0.01f, LayoutScale); })
            [
                SNew(SOverlay)
                + SOverlay::Slot().HAlign(HAlign_Center).VAlign(VAlign_Center)
                [
                    SAssignNew(PageHolder, SBox)
                    .WidthOverride_Lambda([this]() { return Mode == EMode::Wide ? static_cast<float>(FMath::Min(1728.0, Logical.X * 0.94)) : static_cast<float>(Logical.X) - 14.0f; })
                    .HeightOverride_Lambda([this]() { return Mode == EMode::Wide ? static_cast<float>(FMath::Min(972.0, Logical.Y - 76.0)) : static_cast<float>(Logical.Y) - 16.0f; })
                ]
                + SOverlay::Slot().HAlign(HAlign_Center).VAlign(VAlign_Bottom).Padding(0.0f, 0.0f, 0.0f, 3.0f)
                [
                    SNew(SBox).Visibility_Lambda([this]() { return Mode == EMode::Wide ? EVisibility::HitTestInvisible : EVisibility::Collapsed; })
                    [Words(LOCTEXT("TestLine", "Test view. An invented person; nothing here is saved."), 15, Look().TextSecondary, PWUI::EFontWeight::Regular, false)]
                ]
            ]
        ]
    ];
    PageHolder->SetRenderTransformPivot(FVector2D(0.5, 0.0));
    Rebuild();
    PWUI::PlayMotion(Opening, AsShared());
    StLive() = SharedThis(this);
}

float SPWStatusWindow::Reveal() const { return PWUI::MotionLerp(OpeningPage.GetLerp() * TurningPage.GetLerp()); }
float SPWStatusWindow::Sewing() const { return PWUI::MotionLerp(OpeningThread.GetLerp()); }
bool SPWStatusWindow::IsStill() const { return PWUI::IsReducedMotion() || (Opening.IsAtEnd() && Turning.IsAtEnd() && Tying.IsAtEnd()); }

void SPWStatusWindow::Tick(const FGeometry& AllottedGeometry, const double InCurrentTime, const float InDeltaTime)
{
    SCompoundWidget::Tick(AllottedGeometry, InCurrentTime, InDeltaTime);
    LayoutScale = FMath::Max(0.01f, AllottedGeometry.GetAccumulatedLayoutTransform().GetScale());
    const FVector2D Pixels = SpaceForTest.X > 0.0 ? SpaceForTest : FVector2D(AllottedGeometry.GetLocalSize()) * static_cast<double>(LayoutScale);
    if (Pixels.X > 1.0 && Pixels.Y > 1.0)
    {
        const FVector2D Before = Logical;
        Logical = LogicalFor(Pixels, SpaceForTest.X > 0.0 ? 1.0f : LayoutScale, TextScale);
        const EMode Wanted = ModeFor(Logical);
        if (Wanted != Mode || !Logical.Equals(Before, 0.5))
        {
            // The page, the overlay and the stop stay; only the arrangement changes.
            Mode = Wanted;
            Rebuild(CurrentStop);
        }
    }
    if (PWUI::IsReducedMotion())
    {
        Opening.JumpToEnd();
        Turning.JumpToEnd();
        Tying.JumpToEnd();
    }
    const float Open = PWUI::MotionLerp(OpeningPage.GetLerp());
    PageHolder->SetRenderOpacity(Open);
    PageHolder->SetRenderTransform(FSlateRenderTransform(FScale2D(1.0f, 0.94f + 0.06f * Open)));
    if (BodyHolder.IsValid())
    {
        const float Turn = PWUI::MotionLerp(TurningPage.GetLerp());
        BodyHolder->SetRenderOpacity(Turn);
        BodyHolder->SetRenderTransform(FSlateRenderTransform(FVector2f(0.0f, (1.0f - Turn) * 10.0f)));
    }
    if (HasKeyboardFocus() && !CurrentStop.IsNone())
    {
        WantedFocus = CurrentStop; // the front end gives focus to a whole screen; it belongs to the present stop
    }
    if (!WantedFocus.IsNone() && FSlateApplication::IsInitialized())
    {
        const FStop* Stop = FindStop(WantedFocus);
        const TSharedPtr<SWidget> Button = Stop != nullptr ? Stop->Button.Pin() : nullptr;
        if (!Button.IsValid() || Button->HasKeyboardFocus())
        {
            WantedFocus = NAME_None;
        }
        else
        {
            FSlateApplication::Get().SetKeyboardFocus(Button, EFocusCause::SetDirectly);
        }
    }
}

// ---- Building ----

TSharedRef<SWidget> SPWStatusWindow::KeyCap(const TAttribute<FText>& Key) const
{
    return SNew(SBorder).BorderImage(&FStBrushes::Get().Cap).Padding(FMargin(7.0f, 1.0f, 7.0f, 0.0f))
        [Words(Key, 15, Look().TextPrimary, PWUI::EFontWeight::Medium, false)];
}

TSharedRef<SWidget> SPWStatusWindow::Hint(const TCHAR* Keyboard, const TCHAR* Gamepad, const FText& Text, TFunction<void()> Do)
{
    const FText KeyWords = FText::FromString(Keyboard);
    const FText PadWords = FText::FromString(Gamepad);
    return SNew(SButton).ButtonStyle(&Look().NoButton).ContentPadding(FMargin(0.0f)).IsFocusable(false)
        .OnClicked_Lambda([Do = MoveTemp(Do)]() { Do(); return FReply::Handled(); })
        [
            SNew(SHorizontalBox)
            + SHorizontalBox::Slot().AutoWidth().VAlign(VAlign_Center)
            [KeyCap(TAttribute<FText>::CreateLambda([this, KeyWords, PadWords]() { return bGamepad ? PadWords : KeyWords; }))]
            + SHorizontalBox::Slot().AutoWidth().VAlign(VAlign_Center).Padding(7.0f, 2.0f, 0.0f, 0.0f)
            [Words(Text, 15, Look().TextSecondary, PWUI::EFontWeight::Regular, false)]
        ];
}

TSharedRef<SWidget> SPWStatusWindow::Scrolling(const TSharedRef<SWidget>& Content)
{
    TSharedPtr<SScrollBox> Box;
    SAssignNew(Box, SScrollBox).ScrollBarStyle(&Look().ScrollBar).ScrollBarThickness(FVector2D(5.0, 5.0)).ConsumeMouseWheel(EConsumeMouseWheel::WhenScrollingPossible)
        .ScrollWhenFocusChanges(EScrollWhenFocusChanges::NoScroll)
        + SScrollBox::Slot().Padding(FMargin(4.0f, 4.0f, 8.0f, 4.0f))[Content];
    (bBuildingOverlay ? OverlayScrolls : Scrolls).Add(Box);
    return Box.ToSharedRef();
}

TSharedRef<SWidget> SPWStatusWindow::MakeStop(const FName StopTag, const int32 Column, const int32 Row, const TSharedRef<SWidget>& Content, TFunction<void()> Do,
                                              const ELook StopLook, const FText& Help, const FMargin& Padding, TAttribute<bool> Chosen)
{
    const TSharedRef<TWeakPtr<SButton>> Handle = MakeShared<TWeakPtr<SButton>>();
    const auto Brush = [Handle, StopLook, Chosen]() -> const FSlateBrush*
    {
        const FStBrushes& Brushes = FStBrushes::Get();
        const TSharedPtr<SButton> Button = Handle->Pin();
        const bool bHot = Button.IsValid() && Button->IsHovered();
        const bool bDown = Button.IsValid() && Button->IsPressed();
        switch (StopLook)
        {
        case ELook::Primary: return bHot || bDown ? &Brushes.PrimaryHover : &Brushes.Primary;
        case ELook::Outline: return Chosen.Get(false) ? &Brushes.Chosen : bDown ? &Brushes.RowDown : bHot ? &Brushes.OutlineHover : &Brushes.Outline;
        case ELook::Row: return Chosen.Get(false) ? &Brushes.Chosen : bDown ? &Brushes.RowDown : bHot ? &Brushes.RowHover : &Brushes.Rest;
        default: return &Brushes.Rest;
        }
    };
    TSharedPtr<SButton> Button;
    SAssignNew(Button, SButton).Tag(StopTag).ButtonStyle(&Look().NoButton).ContentPadding(FMargin(0.0f)).HAlign(HAlign_Fill).VAlign(VAlign_Fill)
        .OnClicked_Lambda([this, StopTag]()
        {
            Landed(StopTag);
            Press();
            return FReply::Handled();
        })
        [
            SNew(SBox).MinDesiredHeight(StopLook == ELook::Bare ? 0.0f : 40.0f)
            [
                SNew(SOverlay)
                + SOverlay::Slot()
                [
                    SNew(SBorder).Padding(Padding).BorderImage_Lambda(Brush).VAlign(StopLook == ELook::Bare ? VAlign_Fill : VAlign_Center)
                    .ForegroundColor(FSlateColor(StopLook == ELook::Primary ? Look().OnAccent : Look().TextPrimary))
                    [Content]
                ]
                + SOverlay::Slot()
                [
                    SNew(SImage).Image(&FStBrushes::Get().Ring)
                    .Visibility_Lambda([Handle]()
                    {
                        const TSharedPtr<SButton> Pinned = Handle->Pin();
                        return Pinned.IsValid() && Pinned->HasKeyboardFocus() ? EVisibility::HitTestInvisible : EVisibility::Hidden;
                    })
                ]
            ]
        ];
    *Handle = Button;
#if WITH_ACCESSIBILITY
    const TWeakPtr<SWidget> WeakContent = Content; // weak for the reason PWWidgets.cpp gives
    Button->SetAccessibleBehavior(EAccessibleBehavior::Custom, TAttribute<FText>::CreateLambda([WeakContent, Help]()
    {
        const TSharedPtr<SWidget> Pinned = WeakContent.Pin();
        const FText Said = Pinned.IsValid() ? Pinned->GetAccessibleText(EAccessibleType::Summary) : FText::GetEmpty();
        return Help.IsEmpty() ? Said : FText::Format(LOCTEXT("SpokenStop", "{0}. {1}"), Said, Help);
    }));
#endif
    FStop Stop;
    Stop.Tag = StopTag;
    Stop.Column = Column;
    Stop.Row = Row;
    Stop.Help = Help;
    Stop.Button = Button;
    Stop.Do = MoveTemp(Do);
    (bBuildingOverlay ? OverlayStops : PageStops).Add(MoveTemp(Stop));
    return Button.ToSharedRef();
}

TSharedRef<SWidget> SPWStatusWindow::MakeWordStop(const FName StopTag, const int32 Column, const int32 Row, const FText& Text, TFunction<void()> Do, const ELook StopLook,
                                                  const FText& Help)
{
    const TSharedRef<SWidget> Content = SNew(SBox).HAlign(HAlign_Center).VAlign(VAlign_Center)
        [Words(Text, 18, StopLook == ELook::Primary ? Look().OnAccent : Look().TextPrimary, PWUI::EFontWeight::Medium)];
    return MakeStop(StopTag, Column, Row, Content, MoveTemp(Do), StopLook, Help, FMargin(20.0f, 8.0f, 20.0f, 6.0f));
}

void SPWStatusWindow::Rebuild(FName FocusOn)
{
    PageStops.Reset();
    OverlayStops.Reset();
    Scrolls.Reset();
    OverlayScrolls.Reset();
    DetailHolder.Reset();
    bBuildingOverlay = false;
    if (FSlateApplication::IsInitialized() && HasFocusedDescendants())
    {
        FSlateApplication::Get().SetKeyboardFocus(AsShared(), EFocusCause::SetDirectly); // keys keep arriving while the new buttons are laid out
    }
    PageHolder->SetContent(BuildPage());
    const TArray<FStop>& Stops = Overlay != EOverlay::None ? OverlayStops : PageStops;
    if (FocusOn.IsNone() || FindStop(FocusOn) == nullptr)
    {
        FocusOn = Stops.IsEmpty() ? NAME_None : Stops[0].Tag;
    }
    CurrentStop = NAME_None;
    Focus(FocusOn);
}

TSharedRef<SWidget> SPWStatusWindow::BuildPage()
{
    const float Side = Mode == EMode::Wide ? 40.0f : 24.0f;
    const TSharedRef<SWidget> Under = SNew(SVerticalBox)
        + SVerticalBox::Slot().AutoHeight()[BuildHeader()]
        + SVerticalBox::Slot().AutoHeight().Padding(0.0f, Mode == EMode::Wide ? 10.0f : 2.0f, 0.0f, Mode == EMode::Wide ? 14.0f : 4.0f)[Rule()]
        + SVerticalBox::Slot().FillHeight(1.0f)[SAssignNew(BodyHolder, SBox).Clipping(EWidgetClipping::ClipToBounds)[BuildBody()]]
        + SVerticalBox::Slot().AutoHeight().Padding(0.0f, Mode == EMode::Wide ? 10.0f : 3.0f, 0.0f, Mode == EMode::Wide ? 8.0f : 3.0f)[Rule()]
        + SVerticalBox::Slot().AutoHeight()[BuildFoot()];
    TSharedRef<SWidget> Above = SNullWidget::NullWidget;
    if (Overlay != EOverlay::None)
    {
        bBuildingOverlay = true;
        Above = SNew(SOverlay)
            + SOverlay::Slot()[SNew(SBorder).BorderImage(&FStBrushes::Get().Scrim)]
            + SOverlay::Slot().HAlign(HAlign_Center).VAlign(VAlign_Center).Padding(Mode == EMode::Wide ? 30.0f : 6.0f)[BuildOverlay()];
        bBuildingOverlay = false;
    }
    return SNew(SOverlay)
        + SOverlay::Slot()
        [
            SNew(SPWStatusPage)
            .Family_Lambda([this]() { return Model.Def() != nullptr ? Model.Def()->Family : PerfectWorld::ClassFamily::Karigar; })
            .Progress_Lambda([this]() { return Model.IsReady() && Model.HasClass() ? Model.XpFraction() * Sewing() : 0.0f; })
        ]
        + SOverlay::Slot().Padding(FMargin(Side, Mode == EMode::Wide ? 32.0f : 23.0f, Side, Mode == EMode::Wide ? 28.0f : 21.0f))
        [
            SNew(SBox).Visibility(Overlay == EOverlay::None ? EVisibility::SelfHitTestInvisible : EVisibility::HitTestInvisible)[Under]
        ]
        + SOverlay::Slot()[Above];
}

TSharedRef<SWidget> SPWStatusWindow::BuildHeader()
{
    const TSharedRef<SHorizontalBox> Line = SNew(SHorizontalBox);
    if (!Model.IsReady() || Model.IsOfferOpen())
    {
        Line->AddSlot().FillWidth(1.0f).VAlign(VAlign_Center)
        [Words(Model.IsReady() ? LOCTEXT("OfferHead", "Your window opens") : LOCTEXT("NotReady", "Status windows"), Mode == EMode::Wide ? 30 : 22,
               Look().TextPrimary, PWUI::EFontWeight::SemiBold, false)];
        Line->AddSlot().AutoWidth().VAlign(VAlign_Center)
        [Words(Mode == EMode::Small ? Model.PersonName() : FText::Format(LOCTEXT("OfferWho", "{0}, 18. {1}, ten o'clock."), Model.PersonName(), PWStatus::DateText(739 * PerfectWorld::MinutesPerDay)),
               Mode == EMode::Wide ? 18 : 15, Look().TextSecondary, PWUI::EFontWeight::Regular, false)];
        return SNew(SBox).MinDesiredHeight(Mode == EMode::Wide ? 40.0f : 30.0f)[Line];
    }
    const FText Names[] = {LOCTEXT("TabStatus", "Status"), LOCTEXT("TabClass", "Class"), LOCTEXT("TabSkills", "Skills"), LOCTEXT("TabEquipment", "Equipment")};
    const int32 Size = Mode == EMode::Wide ? 22 : 18;
    const float Gap = Mode == EMode::Wide ? 34.0f : Mode == EMode::Narrow ? 20.0f : 13.0f;
    if (Mode != EMode::Small)
    {
        Line->AddSlot().AutoWidth().VAlign(VAlign_Center).Padding(0.0f, 0.0f, Gap * 0.7f, 0.0f)
        [KeyCap(TAttribute<FText>::CreateLambda([this]() { return FText::FromString(bGamepad ? TEXT("LB") : TEXT("Q")); }))];
    }
    for (int32 Index = 0; Index < static_cast<int32>(EPage::Count); ++Index)
    {
        const EPage Target = static_cast<EPage>(Index);
        const bool bHere = Target == Page;
        Line->AddSlot().AutoWidth().VAlign(VAlign_Center).Padding(0.0f, 0.0f, Gap, 0.0f)
        [
            SNew(SButton).Tag(FName(*FString::Printf(TEXT("tab_%d"), Index))).ButtonStyle(&Look().NoButton).ContentPadding(FMargin(0.0f)).IsFocusable(false)
            .OnClicked_Lambda([this, Target]() { bGamepad = false; OpenPage(Target); return FReply::Handled(); })
            [
                SNew(SVerticalBox)
                + SVerticalBox::Slot().AutoHeight()
                [Words(Names[Index], Size, bHere ? Look().TextPrimary : Look().TextSecondary, bHere ? PWUI::EFontWeight::SemiBold : PWUI::EFontWeight::Regular, false)]
                // The open page is underlined: a second sign beside the weight of the letters.
                + SVerticalBox::Slot().AutoHeight()
                [SNew(SBox).HeightOverride(2.0f)[SNew(SImage).Image(&Look().BrushAccentRule).Visibility(bHere ? EVisibility::HitTestInvisible : EVisibility::Hidden)]]
            ]
        ];
    }
    if (Mode != EMode::Small)
    {
        Line->AddSlot().AutoWidth().VAlign(VAlign_Center)
        [KeyCap(TAttribute<FText>::CreateLambda([this]() { return FText::FromString(bGamepad ? TEXT("RB") : TEXT("E")); }))];
    }
    Line->AddSlot().FillWidth(1.0f)[SNullWidget::NullWidget];
    const FText Who = Model.HasClass() ? FText::Format(LOCTEXT("WhoLine", "{0}, level {1}"), Model.ClassName(), FText::AsNumber(Model.Level())) : Model.ClassName();
    Line->AddSlot().AutoWidth().VAlign(VAlign_Center)
    [Words(Mode == EMode::Small ? FText::Format(LOCTEXT("WhoShort", "Level {0}"), FText::AsNumber(Model.Level())) : Who, Mode == EMode::Wide ? 18 : 15, Look().TextSecondary,
           PWUI::EFontWeight::Medium, false)];
    return SNew(SBox).MinDesiredHeight(Mode == EMode::Wide ? 40.0f : 30.0f)[Line];
}

FText SPWStatusWindow::FootLine() const
{
    if (!Notice.IsEmpty())
    {
        return Notice;
    }
    const FStop* Stop = FindStop(CurrentStop);
    if (Stop != nullptr && !Stop->Help.IsEmpty())
    {
        return Stop->Help;
    }
    return Mode == EMode::Wide ? FText::GetEmpty() : LOCTEXT("TestShort", "Test view. Nothing here is saved.");
}

TSharedRef<SWidget> SPWStatusWindow::BuildFoot()
{
    const TSharedRef<SHorizontalBox> Keys = SNew(SHorizontalBox);
    const float Gap = Mode == EMode::Wide ? 22.0f : 14.0f;
    const auto Add = [this, &Keys, Gap](const TCHAR* Keyboard, const TCHAR* Gamepad, const FText& Text, TFunction<void()> Do)
    {
        Keys->AddSlot().AutoWidth().Padding(0.0f, 0.0f, Gap, 0.0f)[Hint(Keyboard, Gamepad, Text, MoveTemp(Do))];
    };
    Add(TEXT("Enter"), TEXT("A"), LOCTEXT("HintChoose", "Choose"), [this]() { Press(); });
    if (Model.IsReady() && !Model.IsOfferOpen() && Overlay == EOverlay::None && (Page != EPage::Equipment))
    {
        Add(TEXT("Z"), TEXT("X"), LOCTEXT("HintUndo", "Undo"), [this]()
        {
            const FName Here = CurrentStop;
            const bool bDone = Model.Undo();
            Rebuild(Here);
            Say(bDone ? LOCTEXT("Undone", "Put back as it was.") : LOCTEXT("NothingToUndo", "There is nothing to put back."));
        });
    }
    Add(TEXT("F2"), TEXT("View"), LOCTEXT("HintTest", "Test options"), [this]() { OpenOverlay(EOverlay::Options); });
    Add(TEXT("Esc"), TEXT("B"), Overlay != EOverlay::None ? LOCTEXT("HintBack", "Back") : LOCTEXT("HintClose", "Close"), [this]() { Back(); });
    const TSharedRef<STextBlock> Said = SNew(STextBlock).Tag(TEXT("StatusFootLine")).Text_Lambda([this]() { return FootLine(); }).Font(PWUI::Font(15, PWUI::EFontWeight::Regular))
        .ColorAndOpacity(FSlateColor(Look().TextPrimary)).TextShapingMethod(ETextShapingMethod::FullShaping).AutoWrapText(true);
    if (Mode == EMode::Wide)
    {
        return SNew(SBox).MinDesiredHeight(42.0f)
            [SNew(SHorizontalBox)
                + SHorizontalBox::Slot().FillWidth(1.0f).VAlign(VAlign_Center).Padding(0.0f, 0.0f, 24.0f, 0.0f)[Said]
                + SHorizontalBox::Slot().AutoWidth().VAlign(VAlign_Center)[Keys]];
    }
    return SNew(SVerticalBox)
        + SVerticalBox::Slot().AutoHeight()[SNew(SBox).MinDesiredHeight(22.0f).VAlign(VAlign_Center)[Said]]
        + SVerticalBox::Slot().AutoHeight().Padding(0.0f, 2.0f, 0.0f, 0.0f)[Keys];
}

TSharedRef<SWidget> SPWStatusWindow::BuildBody()
{
    if (!Model.IsReady())
    {
        return SNew(SBox).VAlign(VAlign_Center).HAlign(HAlign_Center)[Body(Model.GetError())];
    }
    if (Model.IsOfferOpen())
    {
        return BuildOffer();
    }
    switch (Page)
    {
    case EPage::Class: return BuildClass();
    case EPage::Skills: return BuildSkills();
    case EPage::Equipment: return BuildEquipment();
    default: return BuildStatus();
    }
}

TSharedRef<SWidget> SPWStatusWindow::BuildOverlay()
{
    switch (Overlay)
    {
    case EOverlay::Confirm: return BuildConfirm();
    case EOverlay::AllClasses: return BuildAllClasses();
    case EOverlay::LevelUp: return BuildLevelUp();
    case EOverlay::Options: return BuildOptions();
    default: return SNullWidget::NullWidget;
    }
}

// ---- What the outside asks for ----

void SPWStatusWindow::SetMoment(const PWStatus::EMoment Moment)
{
    Model.SetMoment(Moment);
    Overlay = EOverlay::None;
    Page = EPage::Status;
    LastStop.Reset();
    ChosenSkill.Reset();
    ChosenGear = NAME_None;
    Notice = FText::GetEmpty();
    Rebuild();
    Opening.JumpToStart();
    PWUI::PlayMotion(Opening, AsShared());
}

void SPWStatusWindow::SetTextScale(const float Scale)
{
    TextScale = FMath::Clamp(Scale, 1.0f, 1.5f);
    const FVector2D Pixels = SpaceForTest.X > 0.0 ? SpaceForTest : FVector2D(GetCachedGeometry().GetLocalSize()) * static_cast<double>(LayoutScale);
    if (Pixels.X > 1.0)
    {
        Logical = LogicalFor(Pixels, SpaceForTest.X > 0.0 ? 1.0f : LayoutScale, TextScale);
        Mode = ModeFor(Logical);
    }
    Rebuild(CurrentStop);
}

void SPWStatusWindow::OpenPage(const EPage NewPage)
{
    if (NewPage >= EPage::Count || Model.IsOfferOpen() || !Model.IsReady())
    {
        return;
    }
    Overlay = EOverlay::None;
    LastStop.Add(static_cast<uint8>(Page), CurrentStop);
    Page = NewPage;
    Notice = FText::GetEmpty();
    const FName* Known = LastStop.Find(static_cast<uint8>(Page));
    Rebuild(Known != nullptr ? *Known : NAME_None);
    Turning.JumpToStart();
    PWUI::PlayMotion(Turning, AsShared());
}

void SPWStatusWindow::OpenOverlay(const EOverlay NewOverlay)
{
    if (Overlay == EOverlay::None)
    {
        StopUnderOverlay = CurrentStop;
    }
    Overlay = NewOverlay;
    Notice = FText::GetEmpty();
    Rebuild();
}

void SPWStatusWindow::CloseOverlay()
{
    Overlay = EOverlay::None;
    Notice = FText::GetEmpty();
    Rebuild(StopUnderOverlay);
}

void SPWStatusWindow::ShowLevelUp()
{
    if (!Model.HasClass())
    {
        Say(LOCTEXT("NeedClass", "Choose a class first; then a floor can bring a level."));
        return;
    }
    LevelUp = Model.ClearNextFloor();
    if (!LevelUp.bShown)
    {
        CloseOverlay();
        Say(FText::Format(LOCTEXT("NoLevel", "Floor {0} cleared: {1} experience, no new level this time."), FText::AsNumber(LevelUp.Floor), FText::AsNumber(LevelUp.Xp)));
        return;
    }
    if (Overlay == EOverlay::None)
    {
        StopUnderOverlay = CurrentStop;
    }
    Overlay = EOverlay::LevelUp;
    Rebuild();
    Tying.JumpToStart();
    PWUI::PlayMotion(Tying, AsShared());
}

TArray<FName> SPWStatusWindow::GetStops() const
{
    TArray<FName> Tags;
    for (const FStop& Stop : Overlay != EOverlay::None ? OverlayStops : PageStops)
    {
        Tags.Add(Stop.Tag);
    }
    return Tags;
}

bool SPWStatusWindow::IsStopFocused() const
{
    const FStop* Stop = FindStop(CurrentStop);
    const TSharedPtr<SWidget> Button = Stop != nullptr ? Stop->Button.Pin() : nullptr;
    return Button.IsValid() && Button->HasKeyboardFocus();
}

// ---- Moving ----

const SPWStatusWindow::FStop* SPWStatusWindow::FindStop(const FName StopTag) const
{
    return (Overlay != EOverlay::None ? OverlayStops : PageStops).FindByPredicate([StopTag](const FStop& Stop) { return Stop.Tag == StopTag; });
}

void SPWStatusWindow::Landed(const FName StopTag)
{
    if (CurrentStop == StopTag)
    {
        return;
    }
    CurrentStop = StopTag;
    Notice = FText::GetEmpty();
    if (Overlay != EOverlay::None || Model.IsOfferOpen())
    {
        return;
    }
    const FString Name = StopTag.ToString();
    if (Page == EPage::Skills && Name.StartsWith(TEXT("skill:")))
    {
        ChosenSkill = Name.RightChop(6);
        BuildSkillDetail();
    }
    else if (Page == EPage::Equipment && Name.StartsWith(TEXT("gear:")))
    {
        ChosenGear = FName(*Name.RightChop(5));
        BuildGearDetail();
    }
}

void SPWStatusWindow::Focus(const FName StopTag)
{
    const FStop* Stop = FindStop(StopTag);
    if (Stop == nullptr)
    {
        WantedFocus = NAME_None;
        return;
    }
    const TSharedPtr<SWidget> Button = Stop->Button.Pin();
    Landed(StopTag);
    WantedFocus = StopTag;
    for (const TWeakPtr<SScrollBox>& Weak : Overlay != EOverlay::None ? OverlayScrolls : Scrolls)
    {
        const TSharedPtr<SScrollBox> Box = Weak.Pin();
        if (Box.IsValid() && Button.IsValid())
        {
            Box->ScrollDescendantIntoView(Button, false, EDescendantScrollDestination::IntoView, 26.0f);
        }
    }
    if (Button.IsValid() && FSlateApplication::IsInitialized())
    {
        FSlateApplication::Get().SetKeyboardFocus(Button, EFocusCause::Navigation);
    }
}

void SPWStatusWindow::OnFocusChanging(const FWeakWidgetPath& PreviousFocusPath, const FWidgetPath& NewWidgetPath, const FFocusEvent& InFocusEvent)
{
    SCompoundWidget::OnFocusChanging(PreviousFocusPath, NewWidgetPath, InFocusEvent);
    if (InFocusEvent.GetCause() == EFocusCause::Mouse && NewWidgetPath.IsValid())
    {
        const FName StopTag = NewWidgetPath.GetLastWidget()->GetTag();
        if (FindStop(StopTag) != nullptr)
        {
            WantedFocus = NAME_None;
            Landed(StopTag);
        }
    }
}

bool SPWStatusWindow::Move(const EMoved Way)
{
    const TArray<FStop>& Stops = Overlay != EOverlay::None ? OverlayStops : PageStops;
    const FStop* Here = FindStop(CurrentStop);
    if (Here == nullptr)
    {
        if (!Stops.IsEmpty())
        {
            Focus(Stops[0].Tag);
        }
        return !Stops.IsEmpty();
    }
    const FStop* Best = nullptr;
    int32 BestCost = MAX_int32;
    for (const FStop& Stop : Stops)
    {
        const int32 Columns = Stop.Column - Here->Column;
        const int32 Rows = Stop.Row - Here->Row;
        const bool bUpDown = Way == EMoved::Up || Way == EMoved::Down;
        const int32 Ahead = Way == EMoved::Up ? -Rows : Way == EMoved::Down ? Rows : Way == EMoved::Left ? -Columns : Columns;
        if (Ahead <= 0)
        {
            continue;
        }
        // Up and down keep to the column when they can; left and right take the nearest column, then the nearest row.
        const int32 Cost = bUpDown ? FMath::Abs(Columns) * 1000 + Ahead : Ahead * 1000 + FMath::Abs(Rows);
        if (Cost < BestCost)
        {
            BestCost = Cost;
            Best = &Stop;
        }
    }
    if (Best == nullptr)
    {
        // At the edge of the grid the page itself moves, so words below the last stop can be read.
        if (Way == EMoved::Down || Way == EMoved::Up)
        {
            ScrollBy(Way == EMoved::Down ? 90.0f : -90.0f);
        }
        return false;
    }
    Focus(Best->Tag);
    return true;
}

bool SPWStatusWindow::Press()
{
    const FStop* Stop = FindStop(CurrentStop);
    if (Stop == nullptr || !Stop->Do)
    {
        return false;
    }
    const TFunction<void()> Do = Stop->Do; // a copy: doing it may rebuild every stop
    Do();
    return true;
}

void SPWStatusWindow::ScrollBy(const float Units)
{
    for (const TWeakPtr<SScrollBox>& Weak : Overlay != EOverlay::None ? OverlayScrolls : Scrolls)
    {
        if (const TSharedPtr<SScrollBox> Box = Weak.Pin())
        {
            Box->SetScrollOffset(FMath::Clamp(Box->GetScrollOffset() + Units, 0.0f, Box->GetScrollOffsetOfEnd()));
        }
    }
}

void SPWStatusWindow::TurnPage(const int32 Steps)
{
    const int32 Count = static_cast<int32>(EPage::Count);
    OpenPage(static_cast<EPage>((static_cast<int32>(Page) + Steps + Count) % Count));
}

void SPWStatusWindow::Back()
{
    if (Overlay == EOverlay::Confirm && bFromAllClasses)
    {
        bFromAllClasses = false;
        const FName Came(*(FString(TEXT("all:")) + Considered));
        Overlay = EOverlay::AllClasses;
        Rebuild(Came);
        return;
    }
    if (Overlay != EOverlay::None)
    {
        CloseOverlay();
        return;
    }
    const FSimpleDelegate Close = OnClose;
    Close.ExecuteIfBound();
}

FReply SPWStatusWindow::OnPreviewKeyDown(const FGeometry& MyGeometry, const FKeyEvent& Event)
{
    bGamepad = Event.GetKey().IsGamepadKey(); // the keys named at the foot follow the hand that is used
    return SCompoundWidget::OnPreviewKeyDown(MyGeometry, Event);
}

FReply SPWStatusWindow::OnKeyDown(const FGeometry& MyGeometry, const FKeyEvent& Event)
{
    const FKey Key = Event.GetKey();
    const auto Is = [&Key](std::initializer_list<FKey> Keys)
    {
        for (const FKey& Each : Keys)
        {
            if (Key == Each)
            {
                return true;
            }
        }
        return false;
    };
    if (Is({EKeys::Up, EKeys::W, EKeys::Gamepad_DPad_Up, EKeys::Gamepad_LeftStick_Up})) { Move(EMoved::Up); return FReply::Handled(); }
    if (Is({EKeys::Down, EKeys::S, EKeys::Gamepad_DPad_Down, EKeys::Gamepad_LeftStick_Down})) { Move(EMoved::Down); return FReply::Handled(); }
    if (Is({EKeys::Left, EKeys::A, EKeys::Gamepad_DPad_Left, EKeys::Gamepad_LeftStick_Left})) { Move(EMoved::Left); return FReply::Handled(); }
    if (Is({EKeys::Right, EKeys::D, EKeys::Gamepad_DPad_Right, EKeys::Gamepad_LeftStick_Right})) { Move(EMoved::Right); return FReply::Handled(); }
    if (Is({EKeys::PageDown, EKeys::Gamepad_RightStick_Down})) { ScrollBy(140.0f); return FReply::Handled(); }
    if (Is({EKeys::PageUp, EKeys::Gamepad_RightStick_Up})) { ScrollBy(-140.0f); return FReply::Handled(); }
    if (Event.IsRepeat())
    {
        return FReply::Handled();
    }
    if (Is({EKeys::Escape, EKeys::Gamepad_FaceButton_Right})) { Back(); return FReply::Handled(); }
    if (Is({EKeys::Enter, EKeys::SpaceBar, EKeys::Gamepad_FaceButton_Bottom})) { Press(); return FReply::Handled(); }
    if (Is({EKeys::F2, EKeys::Gamepad_Special_Left}))
    {
        if (Overlay == EOverlay::Options) { CloseOverlay(); } else { OpenOverlay(EOverlay::Options); }
        return FReply::Handled();
    }
    if (Overlay == EOverlay::None && !Model.IsOfferOpen())
    {
        if (Is({EKeys::E, EKeys::Gamepad_RightShoulder})) { TurnPage(1); return FReply::Handled(); }
        if (Is({EKeys::Q, EKeys::Gamepad_LeftShoulder})) { TurnPage(-1); return FReply::Handled(); }
        if (Is({EKeys::Z, EKeys::Gamepad_FaceButton_Left}))
        {
            const FName Here = CurrentStop;
            const bool bDone = Model.Undo();
            Rebuild(Here);
            Say(bDone ? LOCTEXT("Undone", "Put back as it was.") : LOCTEXT("NothingToUndo", "There is nothing to put back."));
            return FReply::Handled();
        }
        if (Is({EKeys::Equals, EKeys::Add})) { Press(); return FReply::Handled(); }
    }
    return SCompoundWidget::OnKeyDown(MyGeometry, Event);
}

FReply SPWStatusWindow::OnAnalogValueChanged(const FGeometry& MyGeometry, const FAnalogInputEvent& Event)
{
    if (Event.GetKey() == EKeys::Gamepad_RightY && FMath::Abs(Event.GetAnalogValue()) > 0.35f)
    {
        ScrollBy(-Event.GetAnalogValue() * 18.0f);
        return FReply::Handled();
    }
    return SCompoundWidget::OnAnalogValueChanged(MyGeometry, Event);
}

#undef LOCTEXT_NAMESPACE
