#include "PerfectWorldAcceptanceSubsystem.h"

#include "Engine/Engine.h"
#include "Engine/GameViewportClient.h"
#include "Framework/Application/SlateApplication.h"
#include "Misc/FileHelper.h"
#include "Misc/Paths.h"
#include "PerfectWorldCharacterCreatorSubsystem.h"
#include "PerfectWorldFrontEndHUD.h"
#include "UI/PWPieces.h"
#include "UI/PWStyle.h"
#include "UI/PWWidgets.h"
#include "UI/SPWBackdrop.h"
#include "Widgets/Input/SButton.h"
#include "Widgets/Layout/SBox.h"
#include "Widgets/SBoxPanel.h"
#include "Widgets/SOverlay.h"
#include "Widgets/SWindow.h"
#include "Widgets/Text/STextBlock.h"

// ui_look: a walk through the front end for looking at it (Docs/UI/RENEWED_SCREENS.md). It presses the real buttons by their
// words, so a button that does nothing fails the walk, and takes a picture of every screen: the title without a save, credits,
// settings, creation, the pause menu, the title with a save, the saved lives, a title whose newest save is damaged, and a sheet
// of the shared pieces. Start it with -PWAcceptanceStart=new, a clean private save folder (-saveddirsuffix=...ui_look...) and
// -PWAcceptanceSlot=0. It damages a save on purpose, so it refuses to do that in any folder not named for it.
namespace
{
using PWAcceptance::FStepDef;
using PWAcceptance::FStepOutcome;
using PWAcceptance::FStepRuntime;

FStepDef UlStep(const FString& Name, TFunction<FStepOutcome(UPWAcceptanceSubsystem&, FStepRuntime&)> Run)
{
    FStepDef Def;
    Def.Name = Name;
    Def.TimeoutSeconds = 15.0;
    Def.Run = MoveTemp(Run);
    return Def;
}

FString UlFirstText(const TSharedRef<SWidget>& Widget)
{
    if (Widget->GetTypeAsString() == TEXT("STextBlock")) return StaticCastSharedRef<STextBlock>(Widget)->GetText().ToString();
    FChildren* Children = Widget->GetChildren();
    for (int32 Index = 0; Children != nullptr && Index < Children->Num(); ++Index)
    {
        const FString Text = UlFirstText(Children->GetChildAt(Index));
        if (!Text.IsEmpty()) return Text;
    }
    return FString();
}

/** The shown button whose first words are Label. A disabled one is found too, so the walk can say that it is disabled. */
TSharedPtr<SButton> UlFindButton(const TSharedRef<SWidget>& Widget, const FString& Label)
{
    if (!Widget->GetVisibility().IsVisible()) return nullptr;
    if (Widget->GetTypeAsString() == TEXT("SButton") && UlFirstText(Widget) == Label) return StaticCastSharedRef<SButton>(Widget);
    FChildren* Children = Widget->GetChildren();
    for (int32 Index = 0; Children != nullptr && Index < Children->Num(); ++Index)
        if (const TSharedPtr<SButton> Found = UlFindButton(Children->GetChildAt(Index), Label)) return Found;
    return nullptr;
}

FStepDef UlPress(const FString& Name, const FString& Label)
{
    return UlStep(Name, [Label](UPWAcceptanceSubsystem&, FStepRuntime& Rt) -> FStepOutcome
    {
        for (const TSharedRef<SWindow>& Window : FSlateApplication::Get().GetTopLevelWindows())
        {
            const TSharedPtr<SButton> Button = UlFindButton(Window, Label);
            if (!Button.IsValid()) continue;
            if (!Button->IsEnabled()) return FStepOutcome::Fail(FString::Printf(TEXT("'%s' is disabled"), *Label));
            Button->SimulateClick();
            return FStepOutcome::Pass(FString::Printf(TEXT("pressed '%s'"), *Label));
        }
        Rt.Note = FString::Printf(TEXT("no shown button says '%s'"), *Label);
        return FStepOutcome::Wait();
    });
}

/** A picture after the page's own fade has ended. */
FStepDef UlShot(const FString& Name)
{
    FStepDef Def = PWAcceptance::MakeShotStep(Name);
    auto Shoot = MoveTemp(Def.Run);
    Def.Run = [Shoot = MoveTemp(Shoot)](UPWAcceptanceSubsystem& Sub, FStepRuntime& Rt) { return Rt.Elapsed < 1.2 ? FStepOutcome::Wait() : Shoot(Sub, Rt); };
    return Def;
}

/** Every shared piece in every state it can be shown in, for comparing with the design. */
TSharedRef<SWidget> UlSheet()
{
    const auto Text = [](const TCHAR* Words) { return FText::FromString(Words); };
    const FOnClicked Nothing = FOnClicked::CreateLambda([]() { return FReply::Handled(); });
    const PWUI::FStyle& Style = PWUI::FStyle::Get();
    const TSharedRef<SVerticalBox> Rows = SNew(SVerticalBox);
    const auto Add = [&Rows](const TSharedRef<SWidget>& Row) { Rows->AddSlot().AutoHeight().HAlign(HAlign_Left).Padding(0.0f, 0.0f, 0.0f, 18.0f)[Row]; };

    Add(PWUI::MakeText(Text(TEXT("The shared pieces")), 32, Style.TextPrimary, true));
    Add(PWUI::MakeStepPath({Text(TEXT("Identity")), Text(TEXT("Background")), Text(TEXT("Capabilities")), Text(TEXT("Traits")), Text(TEXT("Review"))}, 2, [](int32) {}));
    const TSharedRef<SHorizontalBox> Diamonds = SNew(SHorizontalBox);
    const PWUI::EDiamond States[] = {PWUI::EDiamond::Off, PWUI::EDiamond::OffHere, PWUI::EDiamond::Owned, PWUI::EDiamond::Proposed,
                                     PWUI::EDiamond::StepAhead, PWUI::EDiamond::StepHere, PWUI::EDiamond::StepDone};
    int32 Rank = 0;
    for (const PWUI::EDiamond State : States)
        Diamonds->AddSlot().AutoWidth().Padding(0.0f, 0.0f, 6.0f, 0.0f)[PWUI::MakeDiamondButton(State, FText::AsNumber(Rank++), Nothing)];
    for (const bool bOn : {true, true, false}) Diamonds->AddSlot().AutoWidth().VAlign(VAlign_Center)[PWUI::MakePip(bOn)];
    Add(Diamonds);
    const TSharedRef<SHorizontalBox> Icons = SNew(SHorizontalBox);
    for (const TCHAR* Name : {TEXT("appearance"), TEXT("family"), TEXT("physical"), TEXT("cognition"), TEXT("talents"), TEXT("social"), TEXT("prior"),
                              TEXT("analytical"), TEXT("learning"), TEXT("perception"), TEXT("tick"), TEXT("coin")})
        Icons->AddSlot().AutoWidth().Padding(0.0f, 0.0f, 16.0f, 0.0f)[PWUI::MakeIcon(FName(Name), 44.0f, FSlateColor(Style.Accent))];
    Add(Icons);
    const TSharedRef<SHorizontalBox> Buttons = SNew(SHorizontalBox);
    Buttons->AddSlot().AutoWidth().Padding(0.0f, 0.0f, 16.0f, 0.0f)[PWUI::MakeButton(Text(TEXT("Main")), PWUI::EButtonKind::Primary, Nothing)];
    Buttons->AddSlot().AutoWidth().Padding(0.0f, 0.0f, 16.0f, 0.0f)[PWUI::MakeButton(Text(TEXT("Soft")), PWUI::EButtonKind::Secondary, Nothing)];
    Buttons->AddSlot().AutoWidth().Padding(0.0f, 0.0f, 16.0f, 0.0f)[PWUI::MakeButton(Text(TEXT("Off")), PWUI::EButtonKind::Secondary, Nothing, false)];
    Buttons->AddSlot().AutoWidth().Padding(0.0f, 0.0f, 16.0f, 0.0f)[PWUI::MakeButton(Text(TEXT("Chosen")), PWUI::EButtonKind::Chip, Nothing, true, true)];
    Buttons->AddSlot().AutoWidth().Padding(0.0f, 0.0f, 16.0f, 0.0f)[PWUI::MakeButton(Text(TEXT("Word")), PWUI::EButtonKind::Word, Nothing)];
    Buttons->AddSlot().AutoWidth().VAlign(VAlign_Center)[SNew(SPWKeyHint).Key(Text(TEXT("Esc"))).Pad(Text(TEXT("B")))];
    Add(Buttons);
    return SNew(SOverlay)
        + SOverlay::Slot()[SNew(SPWBackdrop).Soft(true)]
        + SOverlay::Slot().HAlign(HAlign_Center).VAlign(VAlign_Center)[PWUI::MakePanel(Rows, FMargin(36.0f, 30.0f))];
}
} // namespace

namespace PWAcceptance
{
void AppendUiLookSteps(TArray<FStepDef>& OutSteps)
{
    OutSteps.Add(MakeWorldReadyStep());
    OutSteps.Add(UlShot(TEXT("title_no_save")));
    OutSteps.Add(UlPress(TEXT("open_credits"), TEXT("Credits")));
    OutSteps.Add(UlShot(TEXT("credits")));
    OutSteps.Add(UlPress(TEXT("close_credits"), TEXT("Back")));
    OutSteps.Add(UlPress(TEXT("open_settings"), TEXT("Settings")));
    OutSteps.Add(UlShot(TEXT("settings")));
    OutSteps.Add(UlPress(TEXT("close_settings"), TEXT("Back")));
    OutSteps.Add(UlPress(TEXT("open_creation"), TEXT("New Life")));
    OutSteps.Add(UlShot(TEXT("creation")));
    OutSteps.Add(MakeEnterWorldStep());
    OutSteps.Add(UlStep(TEXT("open_pause"), [](UPWAcceptanceSubsystem& Sub, FStepRuntime& Rt) -> FStepOutcome
    {
        if (Rt.Elapsed < 2.0) return FStepOutcome::Wait();
        APerfectWorldFrontEndHUD* Hud = Sub.GetHud();
        if (Hud == nullptr) return FStepOutcome::Fail(TEXT("no HUD"));
        if (!Hud->IsPaused()) Hud->ToggleInWorldMenu();
        return Hud->IsPaused() ? FStepOutcome::Pass(TEXT("paused")) : FStepOutcome::Fail(TEXT("the pause menu did not open"));
    }));
    OutSteps.Add(UlShot(TEXT("pause")));
    OutSteps.Add(UlPress(TEXT("pause_settings"), TEXT("Settings")));
    OutSteps.Add(UlShot(TEXT("pause_settings_open")));
    const auto ToTitle = [](UPWAcceptanceSubsystem& Sub, FStepRuntime&) -> FStepOutcome
    {
        APerfectWorldFrontEndHUD* Hud = Sub.GetHud();
        if (Hud == nullptr) return FStepOutcome::Fail(TEXT("no HUD"));
        Hud->ReturnToTitle();
        return FStepOutcome::Pass(TEXT("back on the title"));
    };
    OutSteps.Add(UlStep(TEXT("return_to_title"), ToTitle));
    OutSteps.Add(UlShot(TEXT("title_saved")));
    OutSteps.Add(UlPress(TEXT("open_saves"), TEXT("Load")));
    OutSteps.Add(UlShot(TEXT("saves")));
    OutSteps.Add(UlPress(TEXT("close_saves"), TEXT("Back")));
    OutSteps.Add(UlStep(TEXT("damage_newest_save"), [ToTitle](UPWAcceptanceSubsystem& Sub, FStepRuntime& Rt) -> FStepOutcome
    {
        const FString Path = FPaths::ConvertRelativePathToFull(UPerfectWorldCharacterCreatorSubsystem::GetSaveSlotPath(1));
        if (!Path.Contains(TEXT("ui_look"))) return FStepOutcome::Fail(TEXT("the save folder is not this scenario's own; nothing was written"));
        if (!FFileHelper::SaveStringToFile(TEXT("not a save"), *Path)) return FStepOutcome::Fail(TEXT("could not write the damaged save"));
        return ToTitle(Sub, Rt);
    }));
    OutSteps.Add(UlShot(TEXT("title_damaged")));
    OutSteps.Add(UlPress(TEXT("open_saves_damaged"), TEXT("Load")));
    OutSteps.Add(UlShot(TEXT("saves_damaged")));
    OutSteps.Add(UlStep(TEXT("show_pieces"), [](UPWAcceptanceSubsystem&, FStepRuntime&) -> FStepOutcome
    {
        if (GEngine == nullptr || GEngine->GameViewport == nullptr) return FStepOutcome::Fail(TEXT("no viewport"));
        GEngine->GameViewport->AddViewportWidgetContent(UlSheet(), 1000);
        return FStepOutcome::Pass(TEXT("the sheet is up"));
    }));
    OutSteps.Add(UlShot(TEXT("pieces")));
}
} // namespace PWAcceptance
