#include "UI/SPWHallHud.h"

#include "Engine/LocalPlayer.h"
#include "Fonts/FontMeasure.h"
#include "Framework/Application/SlateApplication.h"
#include "GameFramework/PlayerController.h"
#include "PerfectWorldHallMode.h"
#include "PerfectWorldKeyBindings.h"
#include "PerfectWorldPresentationSettings.h"
#include "Rendering/DrawElements.h"
#include "Styling/CoreStyle.h"
#include "UI/PWStyle.h"
#include "UI/PWWidgets.h"
#include "Widgets/Layout/SBorder.h"
#include "Widgets/Layout/SBox.h"
#include "Widgets/SBoxPanel.h"
#include "Widgets/Text/STextBlock.h"

#define LOCTEXT_NAMESPACE "PWHallHud"

namespace
{
FText HhKey(const EKbAction Action, const bool bPad)
{
    return KbKeyLabel(FKbBindingStore::Get().Current().Get(Action, bPad ? EKbDevice::Gamepad : EKbDevice::Keyboard));
}
FText HhMoveKeys(const bool bPad)
{
    if (bPad) return LOCTEXT("Stick", "Left Stick");
    const FKbBindingSet& Keys = FKbBindingStore::Get().Current();
    FString All;
    for (const EKbAction Action : {EKbAction::MoveForward, EKbAction::MoveLeft, EKbAction::MoveBack, EKbAction::MoveRight})
    {
        All += (All.IsEmpty() ? TEXT("") : TEXT(" ")) + KbKeyLabel(Keys.Get(Action, EKbDevice::Keyboard)).ToString();
    }
    return FText::FromString(All);
}
FText HhTime(const int32 Seconds)
{
    return FText::FromString(FString::Printf(TEXT("%d:%02d"), Seconds / 60, Seconds % 60));
}

/** Boxes, lines and words on the screen in one short hand. */
struct FHhPen
{
    const FGeometry& Geometry;
    FSlateWindowElementList& Out;
    int32 Layer;
    float Scale; // of the words

    const FSlateBrush* White() const { return FCoreStyle::Get().GetBrush("WhiteBrush"); }
    void Box(const float X, const float Y, const float W, const float H, const FLinearColor& Colour, const int32 Up = 0)
    {
        if (W > 0.0f && H > 0.0f)
        {
            FSlateDrawElement::MakeBox(Out, Layer + Up, Geometry.ToPaintGeometry(FVector2f(W, H), FSlateLayoutTransform(FVector2f(X, Y))), White(), ESlateDrawEffect::None, Colour);
        }
    }
    void Line(const TArray<FVector2f>& Points, const FLinearColor& Colour, const float Thick, const int32 Up = 1)
    {
        FSlateDrawElement::MakeLines(Out, Layer + Up, Geometry.ToPaintGeometry(), Points, ESlateDrawEffect::None, Colour, true, Thick);
    }
    FVector2f Measure(const FText& Text, const int32 Size, const bool bBold) const
    {
        const FVector2D Wide = FSlateApplication::Get().GetRenderer()->GetFontMeasureService()->Measure(Text, PWUI::Font(FMath::RoundToInt32(Size * Scale), bBold));
        return FVector2f(static_cast<float>(Wide.X), static_cast<float>(Wide.Y));
    }
    /** Align: 0 left, 0.5 middle, 1 right. A dark copy behind keeps it readable on chalk. */
    FVector2f Text(const FText& What, const float X, const float Y, const int32 Size, const FLinearColor& Colour, const float Align = 0.0f, const bool bBold = false, const int32 Up = 2)
    {
        const FSlateFontInfo Face = PWUI::Font(FMath::RoundToInt32(Size * Scale), bBold);
        const FVector2f Wide = Measure(What, Size, bBold);
        const FVector2f At(X - Wide.X * Align, Y);
        FSlateDrawElement::MakeText(Out, Layer + Up, Geometry.ToPaintGeometry(Wide, FSlateLayoutTransform(At + FVector2f(1.5f, 1.5f))), What, Face, ESlateDrawEffect::None, FLinearColor(0.0f, 0.0f, 0.0f, 0.75f * Colour.A));
        FSlateDrawElement::MakeText(Out, Layer + Up + 1, Geometry.ToPaintGeometry(Wide, FSlateLayoutTransform(At)), What, Face, ESlateDrawEffect::None, Colour);
        return Wide;
    }
    /** A meter with a frame. Marks are thin lines at shares of its length. */
    void Meter(const float X, const float Y, const float W, const float H, const float Share, const float Trail, const FLinearColor& Fill, const float Mark = -1.0f)
    {
        Box(X - 2.0f, Y - 2.0f, W + 4.0f, H + 4.0f, FLinearColor(0.01f, 0.012f, 0.016f, 0.82f));
        Box(X, Y, W, H, FLinearColor(0.09f, 0.10f, 0.12f, 0.9f), 1);
        Box(X, Y, W * FMath::Clamp(Trail, 0.0f, 1.0f), H, FLinearColor(0.95f, 0.93f, 0.86f, 0.55f), 2);
        Box(X, Y, W * FMath::Clamp(Share, 0.0f, 1.0f), H, Fill, 3);
        if (Mark > 0.0f && Mark < 1.0f) Box(X + W * Mark - 1.0f, Y - 2.0f, 2.0f, H + 4.0f, FLinearColor(1.0f, 1.0f, 1.0f, 0.75f), 4);
    }
};
} // namespace

TSharedRef<SWidget> SPWHallHud::Words(TAttribute<FText> Text, const int32 Size, const FLinearColor& Colour, const bool bBold, const bool bWrap) const
{
    return PWUI::MakeText(Text, FMath::RoundToInt32(Size * APWHallYard::TextScale), Colour, bBold, bWrap);
}

TSharedRef<SWidget> SPWHallHud::KeyLine(TAttribute<FText> Keys, const FText& Does) const
{
    const PWUI::FStyle& Style = PWUI::FStyle::Get();
    return SNew(SHorizontalBox)
        + SHorizontalBox::Slot().AutoWidth().VAlign(VAlign_Center)
        [SNew(SBox).WidthOverride(210.0f * APWHallYard::TextScale)[Words(Keys, 16, Style.Accent, true)]]
        + SHorizontalBox::Slot().FillWidth(1.0f).VAlign(VAlign_Center)[Words(Does, 16, Style.TextPrimary, false, true)];
}

void SPWHallHud::Construct(const FArguments& InArgs)
{
    Hud = InArgs._Hud;
    SetVisibility(EVisibility::SelfHitTestInvisible);
    ChildSlot.HAlign(HAlign_Center).VAlign(VAlign_Center)[SAssignNew(CardHolder, SBox)];
}

TSharedRef<SWidget> SPWHallHud::BuildReadyCard()
{
    const PWUI::FStyle& Style = PWUI::FStyle::Get();
    const bool bPad = bGamepad, bLamp = View.bLamp;
    const TSharedRef<SVerticalBox> Rows = SNew(SVerticalBox);
    const auto Row = [&Rows](const TSharedRef<SWidget>& What, const float Above) { Rows->AddSlot().AutoHeight().Padding(0.0f, Above, 0.0f, 0.0f)[What]; };
    Row(Words(LOCTEXT("Where", "PRACTICE HALL  ·  TEST MODE"), 14, Style.TextSecondary, true), 0.0f);
    Row(Words(LOCTEXT("Floor", "Floor 1: the Chalk Yard"), 30, Style.TextPrimary, true), 2.0f);
    Row(Words(LOCTEXT("What", "Four fights with chalk and slate mock-ups. Nothing here is saved, and a fall only costs points."), 16, Style.TextSecondary, false, true), 4.0f);
    Row(PWUI::MakeRule(), 14.0f);
    Row(Words(bLamp ? LOCTEXT("HoldLamp", "In your hands: the lens lamp and a wedge. No strike is made this way.")
                    : LOCTEXT("HoldBamboo", "In your hands: the padded bamboo."), 18, Style.TextPrimary, true, true), 14.0f);
    if (bLamp)
    {
        Row(KeyLine(HhKey(EKbAction::FightAttack, bPad), LOCTEXT("KLamp", "Open the lamp: a charger that looks into it stands")), 12.0f);
        Row(KeyLine(HhKey(EKbAction::FightTool, bPad), LOCTEXT("KWedge", "Kneel and lay the wedge")), 5.0f);
    }
    else
    {
        Row(KeyLine(HhKey(EKbAction::FightAttack, bPad), LOCTEXT("KStrike", "Strike. Hold it for a heavy one")), 12.0f);
        Row(KeyLine(HhKey(EKbAction::FightGuard, bPad), LOCTEXT("KGuard", "Guard. Raised just before the blow, it parries")), 5.0f);
    }
    Row(KeyLine(HhKey(EKbAction::FightDodge, bPad), LOCTEXT("KDodge", "Dodge the way you are going, or straight back")), 5.0f);
    Row(KeyLine(HhMoveKeys(bPad), FText::Format(LOCTEXT("KMove", "Move. {0} slows you to a walk"), HhKey(EKbAction::Run, bPad))), 5.0f);
    Row(KeyLine(HhKey(EKbAction::ToggleCamera, bPad), LOCTEXT("KCam", "First or third person")), 5.0f);
    Row(KeyLine(HhKey(EKbAction::FightLock, bPad), LOCTEXT("KLock", "Keep the eyes on it")), 5.0f);
    if (!bLamp) Row(KeyLine(HhKey(EKbAction::FightTool, bPad), LOCTEXT("KSwap", "Take the lamp and the wedge from the rack instead")), 5.0f);
    else Row(Words(FText::Format(LOCTEXT("KBack", "{0} here and between fights: change back to the bamboo."), HhKey(EKbAction::FightTool, bPad)), 15, Style.TextSecondary, false, true), 6.0f);
    Row(PWUI::MakeRule(), 14.0f);
    Row(SNew(SHorizontalBox)
        + SHorizontalBox::Slot().FillWidth(1.0f)[Words(FText::Format(LOCTEXT("Begin", "{0}: begin"), HhKey(EKbAction::FightAttack, bPad)), 20, Style.Accent, true)]
        + SHorizontalBox::Slot().AutoWidth().VAlign(VAlign_Center)[Words(FText::Format(LOCTEXT("Menu", "{0}: menu and comfort"), HhKey(EKbAction::Pause, bPad)), 15, Style.TextSecondary)], 12.0f);
    return SNew(SBox).WidthOverride(640.0f * FMath::Lerp(1.0f, APWHallYard::TextScale, 0.8f))[PWUI::MakePanel(Rows, FMargin(30.0f, 24.0f))];
}

TSharedRef<SWidget> SPWHallHud::BuildEndCard()
{
    using namespace PerfectWorld;
    const PWUI::FStyle& Style = PWUI::FStyle::Get();
    const TSharedRef<SVerticalBox> Rows = SNew(SVerticalBox);
    const auto Row = [&Rows](const TSharedRef<SWidget>& What, const float Above) { Rows->AddSlot().AutoHeight().Padding(0.0f, Above, 0.0f, 0.0f)[What]; };
    const FText Head = View.Outcome == HallOutcome::Cleared ? LOCTEXT("ECleared", "The floor is done") : View.Outcome == HallOutcome::BellRang ? LOCTEXT("EBell", "The bell. Time is up") : LOCTEXT("EFell", "Four falls. That is enough for today");
    const FText Note = View.Outcome == HallOutcome::Cleared
        ? (View.bLamp ? LOCTEXT("NLamp", "Not one strike. The coach writes it down.") : LOCTEXT("NBamboo", "The dust settles. Somebody at the door claps."))
        : LOCTEXT("NAgain", "Everybody falls on floor 1. The mock-ups are standing again already.");
    Row(Words(Head, 28, Style.TextPrimary, true, true), 0.0f);
    Row(Words(Note, 16, Style.TextSecondary, false, true), 4.0f);
    Row(PWUI::MakeRule(), 14.0f);
    const auto Points = [&](const FText& Name, const int32 Got, const int32 Of)
    {
        Row(SNew(SHorizontalBox)
            + SHorizontalBox::Slot().FillWidth(1.0f)[Words(Name, 17, Style.TextPrimary)]
            + SHorizontalBox::Slot().AutoWidth()[Words(FText::Format(LOCTEXT("Of", "{0} of {1}"), FText::AsNumber(Got), FText::AsNumber(Of)), 17, Style.TextPrimary, true)], 7.0f);
    };
    int32 Whole = 0;
    for (const std::int32_t P : HallObjectivePoints) Whole += P;
    Points(LOCTEXT("PFights", "Fights finished"), View.Score.Objective, Whole);
    Points(LOCTEXT("PTeam", "Nobody left behind"), View.Score.Team, HallSoloTeamPoints);
    Points(FText::Format(LOCTEXT("PControl", "Control ({0} falls, {1} hits taken)"), FText::AsNumber(View.Falls), FText::AsNumber(View.HitsTaken)), View.Score.Control, HallControlPoints);
    Points(FText::Format(LOCTEXT("PTime", "Time ({0})"), HhTime(View.Seconds)), View.Score.Time, HallTimePoints);
    Row(PWUI::MakeRule(), 12.0f);
    Row(SNew(SHorizontalBox)
        + SHorizontalBox::Slot().FillWidth(1.0f).VAlign(VAlign_Bottom)[Words(LOCTEXT("Total", "Together"), 20, Style.TextPrimary, true)]
        + SHorizontalBox::Slot().AutoWidth()[Words(FText::Format(LOCTEXT("OfAll", "{0} of 1,000"), FText::AsNumber(View.Score.Total)), 30, Style.Accent, true)], 8.0f);
    Row(Words(FText::Format(LOCTEXT("Again", "{0}: once more      {1}: menu, or leave the hall"), HhKey(EKbAction::FightAttack, bGamepad), HhKey(EKbAction::Pause, bGamepad)), 16, Style.TextSecondary, false, true), 16.0f);
    return SNew(SBox).WidthOverride(520.0f * FMath::Lerp(1.0f, APWHallYard::TextScale, 0.8f))[PWUI::MakePanel(Rows, FMargin(30.0f, 24.0f))];
}

TSharedRef<SWidget> SPWHallHud::BuildMenu()
{
    const PWUI::FStyle& Style = PWUI::FStyle::Get();
    const TSharedRef<SVerticalBox> Rows = SNew(SVerticalBox);
    const auto Row = [&Rows](const TSharedRef<SWidget>& What, const float Above) { Rows->AddSlot().AutoHeight().Padding(0.0f, Above, 0.0f, 0.0f)[What]; };
    const int32 Size = FMath::RoundToInt32(18.0f * APWHallYard::TextScale);
    const TWeakObjectPtr<APWHallHUD> Owner = Hud;
    const auto Button = [&](TAttribute<FText> Label, const PWUI::EButtonKind Kind, TFunction<void()> Does)
    {
        Row(PWUI::MakeButton(Label, Kind, FOnClicked::CreateLambda([Does]() { Does(); return FReply::Handled(); }), true, Size), 6.0f);
    };
    Row(Words(LOCTEXT("MHead", "Practice hall"), 26, Style.TextPrimary, true), 0.0f);
    Row(Words(LOCTEXT("MNote", "The yard stands still while this is open."), 15, Style.TextSecondary, false, true), 2.0f);
    Button(LOCTEXT("MBack", "Back to the yard"), PWUI::EButtonKind::Primary, [Owner]() { if (Owner.IsValid()) Owner->ToggleMenu(); });
    Button(LOCTEXT("MAgain", "Begin the turn again"), PWUI::EButtonKind::Secondary, [Owner]()
    {
        if (!Owner.IsValid()) return;
        if (APWHallYard* Yard = PWHall::FindYard(Owner->GetWorld())) Yard->Restart();
        Owner->ToggleMenu();
    });
    Button(TAttribute<FText>::CreateLambda([]() { return UPerfectWorldPresentationSettings::Get().IsReducedMotion() ? LOCTEXT("MStill", "Camera shake and sway: off") : LOCTEXT("MMoves", "Camera shake and sway: on"); }), PWUI::EButtonKind::Secondary,
        []() { UPerfectWorldPresentationSettings& S = UPerfectWorldPresentationSettings::Get(); S.SetReducedMotion(!S.IsReducedMotion()); });
    Button(TAttribute<FText>::CreateLambda([]() { return FText::Format(LOCTEXT("MText", "Size of the words: {0}%"), FText::AsNumber(FMath::RoundToInt32(APWHallYard::TextScale * 100.0f))); }), PWUI::EButtonKind::Secondary,
        []() { APWHallYard::TextScale = APWHallYard::TextScale > 1.5f ? 1.0f : APWHallYard::TextScale + 0.2f; });
    Button(TAttribute<FText>::CreateLambda([]()
    {
        const int32 P = APWHallYard::WarningPermille;
        return P >= 1500 ? LOCTEXT("MW3", "Warnings: half as long again (from the next turn)") : P >= 1250 ? LOCTEXT("MW2", "Warnings: a quarter longer (from the next turn)") : LOCTEXT("MW1", "Warnings: as the hall sets them");
    }), PWUI::EButtonKind::Secondary, []() { APWHallYard::WarningPermille = APWHallYard::WarningPermille >= 1500 ? 1000 : APWHallYard::WarningPermille + 250; });
    Button(LOCTEXT("MLeave", "Leave the hall, back to the title"), PWUI::EButtonKind::Secondary, [Owner]() { if (Owner.IsValid()) PWHall::Leave(*Owner.Get()); });
    Row(Words(LOCTEXT("MKeys", "The keys can be changed on the title: Settings, Controls, Practice hall."), 14, Style.TextSecondary, false, true), 10.0f);
    return SNew(SBox).WidthOverride(560.0f * FMath::Lerp(1.0f, APWHallYard::TextScale, 0.8f))[PWUI::MakeDialog(Rows, FMargin(30.0f, 24.0f))];
}

void SPWHallHud::ShowMenu(const bool bOpen)
{
    bMenuShown = bOpen;
    CardScale = 0.0f; // build anew
    PWUI::CancelPendingFocus();
    RefreshCards();
    if (bOpen) PWUI::FocusWhenReady(AsShared(), CardHolder);
}

void SPWHallHud::RefreshCards()
{
    const bool bSame = CardState == View.State && bCardLamp == View.bLamp && bCardPad == bGamepad && FMath::IsNearlyEqual(CardScale, APWHallYard::TextScale);
    if (bSame || !CardHolder.IsValid())
    {
        return;
    }
    const bool bResized = bMenuShown && CardScale > 0.0f;
    if (bMenuShown && CardScale > 0.0f && FMath::IsNearlyEqual(CardScale, APWHallYard::TextScale))
    {
        return; // the menu does not depend on the rest
    }
    CardState = View.State;
    bCardLamp = View.bLamp;
    bCardPad = bGamepad;
    CardScale = APWHallYard::TextScale;
    if (bMenuShown) CardHolder->SetContent(BuildMenu());
    else if (View.State == FPWHallView::EState::Ready) CardHolder->SetContent(BuildReadyCard());
    else if (View.State == FPWHallView::EState::Ended) CardHolder->SetContent(BuildEndCard());
    else CardHolder->SetContent(SNullWidget::NullWidget);
    if (bResized) PWUI::FocusWhenReady(AsShared(), CardHolder);
}

FReply SPWHallHud::OnKeyDown(const FGeometry& MyGeometry, const FKeyEvent& InKeyEvent)
{
    const FKey Key = InKeyEvent.GetKey();
    if (bMenuShown && Hud.IsValid() && (Key == EKeys::Escape || Key == EKeys::Gamepad_Special_Right || Key == EKeys::Gamepad_FaceButton_Right))
    {
        Hud->ToggleMenu();
        return FReply::Handled();
    }
    return SCompoundWidget::OnKeyDown(MyGeometry, InKeyEvent);
}

void SPWHallHud::Tick(const FGeometry& AllottedGeometry, const double InCurrentTime, const float InDeltaTime)
{
    SCompoundWidget::Tick(AllottedGeometry, InCurrentTime, InDeltaTime);
    const APWHallHUD* Owner = Hud.Get();
    const APWHallYard* Yard = Owner != nullptr ? PWHall::FindYard(Owner->GetWorld()) : nullptr;
    if (Yard == nullptr)
    {
        return;
    }
    Yard->FillView(View);
    Clock += InDeltaTime;
    if (const APlayerController* Player = Owner->GetOwningPlayerController())
    {
        // Whatever was touched last names the keys.
        bool bPadNow = false, bKeysNow = false;
        for (const FKey& Key : {EKeys::Gamepad_LeftX, EKeys::Gamepad_LeftY, EKeys::Gamepad_RightX, EKeys::Gamepad_RightY}) bPadNow |= FMath::Abs(Player->GetInputAnalogKeyState(Key)) > 0.35f;
        for (const FKey& Key : {EKeys::Gamepad_FaceButton_Bottom, EKeys::Gamepad_FaceButton_Left, EKeys::Gamepad_FaceButton_Right, EKeys::Gamepad_FaceButton_Top, EKeys::Gamepad_RightTrigger, EKeys::Gamepad_LeftTrigger, EKeys::Gamepad_Special_Right}) bPadNow |= Player->IsInputKeyDown(Key);
        for (const EKbAction Action : {EKbAction::MoveForward, EKbAction::MoveBack, EKbAction::MoveLeft, EKbAction::MoveRight, EKbAction::FightAttack, EKbAction::FightDodge, EKbAction::FightGuard, EKbAction::FightTool}) bKeysNow |= Player->IsInputKeyDown(FKbBindingStore::Get().Current().Get(Action, EKbDevice::Keyboard));
        if (bPadNow) bGamepad = true; else if (bKeysNow) bGamepad = false;
    }
    const auto Trail = [InDeltaTime](float& Now, const float Real) { Now = Real >= Now ? Real : FMath::Max(Real, Now - InDeltaTime * 0.35f); };
    Trail(ResolveTrail, View.Resolve);
    for (int32 I = 0; I < 2; ++I) Trail(FoeTrail[I], View.Foes.IsValidIndex(I) ? View.Foes[I].Resolve : 1.0f);
    if (View.State == FPWHallView::EState::Ready) HintsLeft = 45.0f;
    else if (View.State == FPWHallView::EState::Fight) HintsLeft = FMath::Max(0.0f, HintsLeft - InDeltaTime);
    RefreshCards();
}

bool SPWHallHud::Project(const FGeometry& Geometry, const FVector& At, FVector2D& Out, float& OutAngle) const
{
    const APlayerController* Player = Hud.IsValid() ? Hud->GetOwningPlayerController() : nullptr;
    if (Player == nullptr || Player->PlayerCameraManager == nullptr)
    {
        return false;
    }
    const FVector Local = Player->PlayerCameraManager->GetCameraRotation().UnrotateVector(At - Player->PlayerCameraManager->GetCameraLocation());
    OutAngle = static_cast<float>(FMath::Atan2(Local.Y, Local.X)); // round the student, right is positive
    FVector2D Pixel;
    if (Local.X < 10.0 || !Player->ProjectWorldLocationToScreen(At, Pixel, true))
    {
        return false;
    }
    Out = Pixel / FMath::Max(0.01f, Geometry.Scale);
    const FVector2D Size = Geometry.GetLocalSize();
    return Out.X > 40.0 && Out.Y > 40.0 && Out.X < Size.X - 40.0 && Out.Y < Size.Y - 40.0;
}

int32 SPWHallHud::OnPaint(const FPaintArgs& Args, const FGeometry& AllottedGeometry, const FSlateRect& MyCullingRect, FSlateWindowElementList& OutDrawElements,
                          int32 LayerId, const FWidgetStyle& InWidgetStyle, const bool bParentEnabled) const
{
    const PWUI::FStyle& Style = PWUI::FStyle::Get();
    const FVector2D Size = AllottedGeometry.GetLocalSize();
    const float W = static_cast<float>(Size.X), H = static_cast<float>(Size.Y), Mid = W * 0.5f, Text = APWHallYard::TextScale;
    FHhPen Pen{AllottedGeometry, OutDrawElements, LayerId, Text};
    const FLinearColor White = Style.TextPrimary, Soft = Style.TextSecondary, Amber = Style.Accent;
    const FLinearColor Resolve = PWUI::Srgb(214, 92, 74), Breath = PWUI::Srgb(92, 178, 196), Slate = PWUI::Srgb(196, 192, 178), Open = PWUI::Srgb(255, 206, 92);
    const bool bPlay = View.State == FPWHallView::EState::Fight || View.State == FPWHallView::EState::Break;
    const bool bStill = PWUI::IsReducedMotion();

    if (View.HurtShare > 0.0f && bPlay)
    {
        // A blow: the edges of the sight go pale with chalk, never red.
        const float A = 0.34f * View.HurtShare * (bStill ? 0.6f : 1.0f), Thick = 0.10f;
        for (int32 I = 0; I < 5; ++I)
        {
            const float In = Thick * (1.0f - I / 5.0f);
            const FLinearColor Pale(0.92f, 0.90f, 0.82f, A / 5.0f);
            Pen.Box(0, 0, W * In, H, Pale); Pen.Box(W - W * In, 0, W * In, H, Pale);
            Pen.Box(0, 0, W, H * In, Pale); Pen.Box(0, H - H * In, W, H * In, Pale);
        }
    }

    if (bPlay && !bMenuShown)
    {
        // ---- the student: bottom left
        const float X = 40.0f, Bar = 300.0f, Low = H - 40.0f;
        const float LineUp = 24.0f * Text;
        const float YBreath = Low - 14.0f, YResolve = YBreath - LineUp - 24.0f;
        Pen.Text(LOCTEXT("Resolve", "RESOLVE"), X, YResolve - LineUp, 14, White, 0.0f, true);
        Pen.Text(FText::AsNumber(FMath::RoundToInt32(View.Resolve * 100.0f)), X + Bar, YResolve - LineUp, 14, White, 1.0f, true);
        Pen.Meter(X, YResolve, Bar, 14.0f, View.Resolve, ResolveTrail, Resolve);
        const bool bPuffed = View.bBreathless && (bStill || FMath::Fmod(Clock, 0.5f) < 0.34f);
        Pen.Text(View.bBreathless ? LOCTEXT("OutOfBreath", "BREATH  -  too little for a dodge") : LOCTEXT("Breath", "BREATH"), X, YBreath - LineUp + 1.0f, 14, bPuffed ? Open : White, 0.0f, true);
        Pen.Meter(X, YBreath, Bar, 9.0f, View.Breath, 0.0f, View.bBreathless ? Slate : Breath, View.DodgeCost);
        if (View.bLamp)
        {
            const float Y = YResolve - LineUp * 2.0f - 6.0f;
            const FText Lamp = View.LampReady >= 1.0f ? LOCTEXT("LampR", "LAMP ready") : FText::Format(LOCTEXT("LampW", "LAMP {0}%"), FText::AsNumber(FMath::FloorToInt32(View.LampReady * 100.0f)));
            const FText Wedge = View.WedgeReady >= 1.0f ? LOCTEXT("WedgeR", "WEDGE ready") : FText::Format(LOCTEXT("WedgeW", "WEDGE {0}%"), FText::AsNumber(FMath::FloorToInt32(View.WedgeReady * 100.0f)));
            Pen.Text(Lamp, X, Y, 14, View.LampReady >= 1.0f ? White : Soft, 0.0f, true);
            Pen.Text(Wedge, X + Bar, Y, 14, View.WedgeReady >= 1.0f ? White : Soft, 1.0f, true);
        }

        // ---- the floor: top left
        static const FText Names[] = {LOCTEXT("F1", "1 of 4   Chalk Runner"), LOCTEXT("F2", "2 of 4   Slate Ram"), LOCTEXT("F3", "3 of 4   Runner and Ram"), LOCTEXT("F4", "4 of 4   Old Roller")};
        Pen.Text(Names[FMath::Clamp(View.Fight, 0, 3)], X, 30.0f, 16, White, 0.0f, true);
        Pen.Text(FText::Format(LOCTEXT("TimeFalls", "{0} of {1}      falls {2} of {3}"), HhTime(View.Seconds), HhTime(View.LimitSeconds), FText::AsNumber(View.Falls), FText::AsNumber(View.FallLimit)), X, 30.0f + 25.0f * Text, 14, Soft);

        // ---- what stands opposite: top middle
        const int32 Many = View.Foes.Num();
        for (int32 I = 0; I < Many; ++I)
        {
            const FPWHallFoeView& Foe = View.Foes[I];
            const float Wide = Foe.bBoss ? 560.0f : Many == 2 ? 250.0f : 340.0f;
            const float Left = Many == 2 ? Mid + (I == 0 ? -Wide - 14.0f : 14.0f) : Mid - Wide * 0.5f;
            const float Y = 33.0f + (Foe.bBoss ? 28.0f : 25.0f) * Text;
            Pen.Text(Foe.bGone ? FText::Format(LOCTEXT("Gone", "{0}: broken"), Foe.Name) : Foe.bLate ? FText::Format(LOCTEXT("Late", "{0}: faster now, and twice"), Foe.Name) : Foe.Name, Left, 29.0f, Foe.bBoss ? 18 : 16, Foe.bGone ? Soft : White, 0.0f, true);
            Pen.Meter(Left, Y, Wide, Foe.bBoss ? 13.0f : 9.0f, Foe.Resolve, FoeTrail[FMath::Min(I, 1)], Slate);
            // Pins: a filled square is in, an empty frame is out.
            const float Pin = Foe.bBoss ? 15.0f : 10.0f, Py = Y + (Foe.bBoss ? 22.0f : 17.0f);
            for (int32 L = 0; L < Foe.LatchesMax; ++L)
            {
                const float Px = Left + L * (Pin + 8.0f);
                const bool bOut = Foe.bGone || L < Foe.Latches;
                Pen.Box(Px - 2.0f, Py - 2.0f, Pin + 4.0f, Pin + 4.0f, FLinearColor(0.01f, 0.012f, 0.016f, 0.8f), 1);
                if (!bOut) Pen.Box(Px, Py, Pin, Pin, Amber, 2);
                else Pen.Line({FVector2f(Px, Py), FVector2f(Px + Pin, Py), FVector2f(Px + Pin, Py + Pin), FVector2f(Px, Py + Pin), FVector2f(Px, Py)}, Soft, 1.5f, 2);
            }
            if (Foe.bBoss && !Foe.bGone)
            {
                Pen.Text(FText::Format(LOCTEXT("Pins", "{0} of {1} pins still hold it"), FText::AsNumber(Foe.LatchesMax - Foe.Latches), FText::AsNumber(Foe.LatchesMax)), Left + Foe.LatchesMax * (Pin + 8.0f) + 8.0f, Py - 4.0f, 14, Soft);
            }
        }

        // ---- the warning: under the middle of the sight, always in the same place
        if (View.bTell)
        {
            const float Bw = 330.0f, By = H * 0.80f, Bx = Mid - Bw * 0.5f;
            const FVector2f Name = Pen.Measure(View.TellName, 21, true), Say = Pen.Measure(View.TellAdvice, 16, false);
            const float Pw = FMath::Max3(Name.X, Say.X, Bw) + 44.0f;
            Pen.Box(Mid - Pw * 0.5f, By - Name.Y - 14.0f, Pw, Name.Y + Say.Y + 44.0f, FLinearColor(0.012f, 0.014f, 0.018f, 0.66f));
            Pen.Text(View.TellName, Mid, By - Name.Y - 6.0f, 21, White, 0.5f, true);
            Pen.Box(Bx - 2.0f, By - 2.0f, Bw + 4.0f, 14.0f, FLinearColor(0.0f, 0.0f, 0.0f, 0.8f), 1);
            // It closes from both ends: when it is shut the blow comes.
            const float Left = Bw * (1.0f - View.TellShare);
            Pen.Box(Mid - Left * 0.5f, By, Left, 10.0f, View.bTellLocked ? White : Amber, 2);
            Pen.Box(Mid - 1.5f, By - 5.0f, 3.0f, 20.0f, White, 3);
            Pen.Text(View.TellAdvice, Mid, By + 17.0f, 16, White, 0.5f);
            FVector2D At; float Angle = 0.0f;
            if (!Project(AllottedGeometry, View.TellAt, At, Angle))
            {
                // Out of sight: an arrow on a ring round the middle shows where it is.
                const FVector2f Way(FMath::Sin(Angle), -FMath::Cos(Angle)), Side(-Way.Y, Way.X), C(Mid + Way.X * H * 0.27f, H * 0.5f + Way.Y * H * 0.27f);
                Pen.Line({C + Way * 26.0f, C - Way * 10.0f + Side * 20.0f, C - Way * 2.0f, C - Way * 10.0f - Side * 20.0f, C + Way * 26.0f}, White, 4.0f);
            }
        }
        else if (View.MessageShare > 0.0f)
        {
            FLinearColor C = White;
            C.A = View.MessageShare;
            const FVector2f Wide = Pen.Measure(View.Message, 19, true);
            Pen.Box(Mid - Wide.X * 0.5f - 20.0f, H * 0.80f - Wide.Y - 12.0f, Wide.X + 40.0f, Wide.Y + 14.0f, FLinearColor(0.012f, 0.014f, 0.018f, 0.55f * View.MessageShare));
            Pen.Text(View.Message, Mid, H * 0.80f - Wide.Y - 5.0f, 19, C, 0.5f, true);
        }

        // ---- what lies open: brackets round the place, closing with the time
        if (View.bOpen && !View.bLamp)
        {
            FVector2D At; float Angle = 0.0f;
            const bool bSeen = Project(AllottedGeometry, View.OpenAt, At, Angle);
            if (bSeen)
            {
                const FVector2f C(static_cast<float>(At.X), static_cast<float>(At.Y));
                const float R = 30.0f + 34.0f * View.OpenShare, L = 15.0f, Thick = View.bOpenReached ? 5.0f : 2.5f;
                for (const FVector2f& Corner : {FVector2f(-1, -1), FVector2f(1, -1), FVector2f(1, 1), FVector2f(-1, 1)})
                {
                    const FVector2f K = C + Corner * R;
                    Pen.Line({K - FVector2f(Corner.X * L, 0), K, K - FVector2f(0, Corner.Y * L)}, FLinearColor(0.0f, 0.0f, 0.0f, 0.7f), Thick + 3.0f, 1);
                    Pen.Line({K - FVector2f(Corner.X * L, 0), K, K - FVector2f(0, Corner.Y * L)}, Open, Thick, 2);
                }
                Pen.Text(View.bOpenReached ? LOCTEXT("Strike", "OPEN: strike") : LOCTEXT("Round", "OPEN: go round"), C.X, C.Y + R + 8.0f, 16, Open, 0.5f, true);
            }
            else
            {
                Pen.Text(Angle >= 0.0f ? LOCTEXT("OpenRight", "OPEN, to your right  >>") : LOCTEXT("OpenLeft", "<<  OPEN, to your left"), Mid, H * 0.40f, 19, Open, 0.5f, true);
            }
        }
        if (View.bExit)
        {
            const FText Door = LOCTEXT("Door", "THE FAR DOOR GIVES");
            Pen.Text(Door, Mid, H * 0.235f, 19, White, 0.5f, true);
            const float Bw = 240.0f * View.ExitShare;
            Pen.Box(Mid - Bw * 0.5f, H * 0.235f + 29.0f * Text, Bw, 6.0f, White, 2);
        }

        // ---- the middle of the sight: a small mark, and how far the heavy blow is wound up
        Pen.Box(Mid - 2.0f, H * 0.5f - 2.0f, 4.0f, 4.0f, FLinearColor(1.0f, 1.0f, 1.0f, 0.8f), 1);
        if (View.WindUp > 0.15f)
        {
            TArray<FVector2f> Arc;
            for (int32 I = 0; I <= 24; ++I) { const float A = -UE_HALF_PI + UE_TWO_PI * View.WindUp * I / 24.0f; Arc.Add(FVector2f(Mid + 19.0f * FMath::Cos(A), H * 0.5f + 19.0f * FMath::Sin(A))); }
            Pen.Line(Arc, View.WindUp >= 1.0f ? Open : White, 3.0f);
        }
        if (View.Lay > 0.0f)
        {
            Pen.Box(Mid - 60.0f, H * 0.56f, 120.0f, 8.0f, FLinearColor(0.0f, 0.0f, 0.0f, 0.75f), 1);
            Pen.Box(Mid - 60.0f, H * 0.56f, 120.0f * View.Lay, 8.0f, Amber, 2);
        }

        // ---- the keys: bottom right, for as long as they are new
        if (HintsLeft > 0.0f)
        {
            TArray<TPair<FText, FText>, TInlineAllocator<5>> Hints;
            if (View.bLamp)
            {
                Hints.Add({HhKey(EKbAction::FightAttack, bGamepad), LOCTEXT("HLamp", "lamp")});
                Hints.Add({HhKey(EKbAction::FightTool, bGamepad), LOCTEXT("HWedge", "lay the wedge")});
            }
            else
            {
                Hints.Add({HhKey(EKbAction::FightAttack, bGamepad), LOCTEXT("HStrike", "strike, hold for heavy")});
                Hints.Add({HhKey(EKbAction::FightGuard, bGamepad), LOCTEXT("HGuard", "guard, late to parry")});
            }
            Hints.Add({HhKey(EKbAction::FightDodge, bGamepad), LOCTEXT("HDodge", "dodge")});
            Hints.Add({HhKey(EKbAction::FightLock, bGamepad), LOCTEXT("HLock", "keep the eyes on it")});
            const float Fade = FMath::Clamp(HintsLeft / 2.0f, 0.0f, 1.0f);
            float Y = H - 40.0f - Hints.Num() * 24.0f * Text;
            for (const TPair<FText, FText>& Hint : Hints)
            {
                FLinearColor A = White, B = Amber;
                A.A = B.A = Fade;
                const FVector2f Does = Pen.Text(Hint.Value, W - 40.0f, Y, 15, A, 1.0f);
                Pen.Text(Hint.Key, W - 40.0f - Does.X - 14.0f, Y, 15, B, 1.0f, true);
                Y += 24.0f * Text;
            }
        }
    }
    return SCompoundWidget::OnPaint(Args, AllottedGeometry, MyCullingRect, OutDrawElements, LayerId + 8, InWidgetStyle, bParentEnabled);
}

#undef LOCTEXT_NAMESPACE
