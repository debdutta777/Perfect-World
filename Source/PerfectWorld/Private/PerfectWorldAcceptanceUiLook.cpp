#include "PerfectWorldAcceptanceSubsystem.h"

#include "Engine/Engine.h"
#include "Engine/GameViewportClient.h"
#include "Framework/Application/SlateApplication.h"
#include "Input/Events.h"
#include "InputCoreTypes.h"
#include "Misc/FileHelper.h"
#include "Misc/Paths.h"
#include "PerfectWorldCharacterCreatorSubsystem.h"
#include "PerfectWorldFrontEndHUD.h"
#include "PerfectWorldSchoolSamples.h"
#include "UI/PWPieces.h"
#include "UI/PWStyle.h"
#include "UI/PWWidgets.h"
#include "UI/SPWBackdrop.h"
#include "UI/SPWTraitWindow.h"
#include "Widgets/Input/SButton.h"
#include "Widgets/Layout/SBox.h"
#include "Widgets/Layout/SScrollBox.h"
#include "Widgets/SBoxPanel.h"
#include "Widgets/SOverlay.h"
#include "Widgets/SWindow.h"
#include "Widgets/Text/STextBlock.h"

// ui_new_life, at the end: New Life from the title to the first moment of play, every page and every trait group.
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
#if UE_BUILD_SHIPPING // the engine leaves SimulateClick out of it
            return FStepOutcome::Fail(TEXT("a Shipping build cannot press buttons by itself"));
#else
            Button->SimulateClick();
            return FStepOutcome::Pass(FString::Printf(TEXT("pressed '%s'"), *Label));
#endif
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

TSharedPtr<SWidget> UlFindType(const TSharedRef<SWidget>& Widget, const TCHAR* Type)
{
    if (!Widget->GetVisibility().IsVisible()) return nullptr;
    if (Widget->GetTypeAsString() == Type) return Widget;
    FChildren* Children = Widget->GetChildren();
    for (int32 Index = 0; Children != nullptr && Index < Children->Num(); ++Index)
        if (const TSharedPtr<SWidget> Found = UlFindType(Children->GetChildAt(Index), Type)) return Found;
    return nullptr;
}

/** A key as the keyboard sends it, down and up, to whatever has focus. */
void UlKey(const FKey& Key, const bool bControl = false)
{
    const FModifierKeysState Held(false, false, bControl, bControl, false, false, false, false, false);
    FSlateApplication::Get().ProcessKeyDownEvent(FKeyEvent(Key, Held, 0, false, 0, 0));
    FSlateApplication::Get().ProcessKeyUpEvent(FKeyEvent(Key, Held, 0, false, 0, 0));
}

FStepDef UlSendKey(const FString& Name, const FKey Key, const bool bControl = false)
{
    return UlStep(Name, [Key, bControl](UPWAcceptanceSubsystem&, FStepRuntime& Rt) -> FStepOutcome
    {
        if (Rt.Elapsed < 0.6) return FStepOutcome::Wait(); // the page has taken focus by then
        const TSharedPtr<SWidget> Focus = FSlateApplication::Get().GetKeyboardFocusedWidget();
        UlKey(Key, bControl);
        return FStepOutcome::Pass(FString::Printf(TEXT("%s to %s"), *Key.ToString(), Focus.IsValid() ? *Focus->GetTypeAsString() : TEXT("nothing")));
    });
}

/** One press of the direction pad that leads to the next school: right in the wide list, down in the narrow one. */
FStepDef UlPadToNextCard(const FString& Name)
{
    return UlStep(Name, [](UPWAcceptanceSubsystem&, FStepRuntime& Rt) -> FStepOutcome
    {
        if (Rt.Elapsed < 0.6) return FStepOutcome::Wait();
        for (const TSharedRef<SWindow>& Window : FSlateApplication::Get().GetTopLevelWindows())
            if (const TSharedPtr<SWidget> Flow = UlFindType(Window, TEXT("SPWCreationFlow")))
            {
                const FKey Key = Flow->GetTickSpaceGeometry().GetLocalSize().X >= 1440.0 ? EKeys::Gamepad_DPad_Right : EKeys::Gamepad_DPad_Down;
                UlKey(Key, false);
                const TSharedPtr<SWidget> Focus = FSlateApplication::Get().GetKeyboardFocusedWidget();
                return FStepOutcome::Pass(FString::Printf(TEXT("%s to '%s'"), *Key.ToString(), Focus.IsValid() ? *UlFirstText(Focus.ToSharedRef()) : TEXT("nothing")));
            }
        return FStepOutcome::Wait();
    });
}

/** Waits until keyboard focus is inside the page (or widget) of this type. */
FStepDef UlFocusIn(const FString& Name, const TCHAR* Type)
{
    return UlStep(Name, [Type = FString(Type)](UPWAcceptanceSubsystem&, FStepRuntime& Rt) -> FStepOutcome
    {
        const TSharedPtr<SWidget> Focus = FSlateApplication::Get().GetKeyboardFocusedWidget();
        for (TSharedPtr<SWidget> Up = Focus; Up.IsValid(); Up = Up->GetParentWidget())
            if (Up->GetTypeAsString() == Type) return FStepOutcome::Pass(FString::Printf(TEXT("%s '%s' in %s"), *Focus->GetTypeAsString(), *UlFirstText(Focus.ToSharedRef()), *Type));
        Rt.Note = FString::Printf(TEXT("focus is on %s, not in %s"), Focus.IsValid() ? *Focus->GetTypeAsString() : TEXT("nothing"), *Type);
        return FStepOutcome::Wait();
    });
}

/** Opens a trait group by its pane of the window. */
FStepDef UlPane(const FString& Name, const int32 Pane)
{
    return UlStep(Name, [Pane](UPWAcceptanceSubsystem&, FStepRuntime&) -> FStepOutcome
    {
        for (const TSharedRef<SWindow>& Window : FSlateApplication::Get().GetTopLevelWindows())
            if (const TSharedPtr<SWidget> Found = UlFindType(Window, TEXT("SPWTraitWindow")))
            {
                // A press and a release of the pointer in the middle of the pane, in the window's own geometry.
                const TSharedRef<SPWTraitWindow> Panes = StaticCastSharedRef<SPWTraitWindow>(Found.ToSharedRef());
                const FGeometry& Where = Panes->GetCachedGeometry();
                const FVector2f Angles = PWRadar::PaneAngles(Pane, Panes->GetSnapshot().Axes.Num());
                const FVector2f At = PWRadar::WindowPoint(150.0f, (Angles.X + Angles.Y) * 0.5f) * (static_cast<float>(Where.GetLocalSize().X) / PWRadar::WindowBox.X);
                const FVector2D Screen(Where.LocalToAbsolute(At));
                const FPointerEvent Down(0, 0, Screen, Screen, TSet<FKey>({EKeys::LeftMouseButton}), EKeys::LeftMouseButton, 0.0f, FModifierKeysState());
                Panes->OnMouseButtonDown(Where, Down);
                Panes->OnMouseButtonUp(Where, Down);
                return FStepOutcome::Pass(Panes->GetSnapshot().Axes[Pane].FullName.ToString());
            }
        return FStepOutcome::Wait();
    });
}

/** Takes the trait whose ranks have focus to Rank with the arrow keys and Enter, and asks the core whether it happened. */
FStepDef UlRank(const FString& Name, const TCHAR* TraitId, const int32 Rank, const bool bExpect)
{
    return UlStep(Name, [Id = FName(TraitId), Rank, bExpect](UPWAcceptanceSubsystem& Sub, FStepRuntime& Rt) -> FStepOutcome
    {
        if (Rt.Elapsed < 0.6) return FStepOutcome::Wait();
        const auto* Creator = Sub.GetHud() ? Sub.GetHud()->GetCreator() : nullptr;
        if (Creator == nullptr) return FStepOutcome::Fail(TEXT("no creator"));
        const auto Now = [Creator, Id]() { for (const FPWTraitView& Trait : Creator->GetTraits()) if (Trait.Id == Id) return Trait.Rank; return -1; };
        const int32 Before = Now();
        for (int32 Step = 0; Step < FMath::Abs(Rank - Before); ++Step) UlKey(Rank > Before ? EKeys::Right : EKeys::Left);
        UlKey(EKeys::Enter);
        const bool bDone = Now() == Rank;
        const FString Said = FString::Printf(TEXT("rank %d, asked for %d, now %d"), Before, Rank, Now());
        return bDone == bExpect ? FStepOutcome::Pass(Said) : FStepOutcome::Fail(Said);
    });
}

/** Checks the core's own answer. */
FStepDef UlCheck(const FString& Name, TFunction<bool(const UPerfectWorldCharacterCreatorSubsystem&)> Holds)
{
    return UlStep(Name, [Holds = MoveTemp(Holds)](UPWAcceptanceSubsystem& Sub, FStepRuntime&) -> FStepOutcome
    {
        const auto* Creator = Sub.GetHud() ? Sub.GetHud()->GetCreator() : nullptr;
        return Creator != nullptr && Holds(*Creator) ? FStepOutcome::Pass(TEXT("the core agrees")) : FStepOutcome::Wait();
    });
}

/** Makes the unfinished character someone else, through the core; the next page change reads it. */
FStepDef UlBecome(const FString& Name, const PWSchoolSamples::FCharacter& Who)
{
    return UlStep(Name, [Who](UPWAcceptanceSubsystem& Sub, FStepRuntime&) -> FStepOutcome
    {
        auto* Creator = Sub.GetHud() ? Sub.GetHud()->GetCreator() : nullptr;
        return Creator != nullptr && PWSchoolSamples::Become(*Creator, Who) ? FStepOutcome::Pass(Who.Name) : FStepOutcome::Fail(TEXT("the core refused this character"));
    });
}

/** The chosen school, and whether it is open to the character now. */
FStepDef UlSchool(const FString& Name, const TCHAR* Id, const EPWSchoolState State)
{
    return UlCheck(Name, [Id = FName(Id), State](const UPerfectWorldCharacterCreatorSubsystem& Creator)
    { FPWSchoolView School; return Creator.GetChosenSchool(School) && School.Id == Id && School.State == State; });
}

/** Scrolls the page of the creation flow: 0 is its top, 1 its end. */
FStepDef UlScroll(const FString& Name, const float Share)
{
    return UlStep(Name, [Share](UPWAcceptanceSubsystem&, FStepRuntime& Rt) -> FStepOutcome
    {
        if (Rt.Elapsed < 0.3) return FStepOutcome::Wait();
        for (const TSharedRef<SWindow>& Window : FSlateApplication::Get().GetTopLevelWindows())
            if (const TSharedPtr<SWidget> Flow = UlFindType(Window, TEXT("SPWCreationFlow")))
                if (const TSharedPtr<SWidget> Found = UlFindType(Flow.ToSharedRef(), TEXT("SScrollBox")))
                {
                    const TSharedRef<SScrollBox> Page = StaticCastSharedRef<SScrollBox>(Found.ToSharedRef());
                    if (Share >= 1.0f) Page->ScrollToEnd();
                    else Page->SetScrollOffset(Page->GetScrollOffsetOfEnd() * Share);
                    return FStepOutcome::Pass(FString::Printf(TEXT("%.0f of %.0f"), Page->GetScrollOffsetOfEnd() * Share, Page->GetScrollOffsetOfEnd()));
                }
        return FStepOutcome::Wait();
    });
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
                              TEXT("analytical_reasoning"), TEXT("learning_discipline"), TEXT("perception"), TEXT("tick"), TEXT("coin")})
        Icons->AddSlot().AutoWidth().Padding(0.0f, 0.0f, 16.0f, 0.0f)[PWUI::MakeIcon(FName(Name), 44.0f, FSlateColor(Style.Accent))];
    Add(Icons);
    const TSharedRef<SHorizontalBox> Buttons = SNew(SHorizontalBox);
    Buttons->AddSlot().AutoWidth().Padding(0.0f, 0.0f, 16.0f, 0.0f)[PWUI::MakeButton(Text(TEXT("Main")), PWUI::EButtonKind::Primary, Nothing)];
    Buttons->AddSlot().AutoWidth().Padding(0.0f, 0.0f, 16.0f, 0.0f)[PWUI::MakeButton(Text(TEXT("Soft")), PWUI::EButtonKind::Secondary, Nothing)];
    Buttons->AddSlot().AutoWidth().Padding(0.0f, 0.0f, 16.0f, 0.0f)[PWUI::MakeButton(Text(TEXT("Off")), PWUI::EButtonKind::Secondary, Nothing, false)];
    Buttons->AddSlot().AutoWidth().Padding(0.0f, 0.0f, 16.0f, 0.0f)[PWUI::MakeButton(Text(TEXT("Chosen")), PWUI::EButtonKind::Chip, Nothing, true, 20, 0.0f, true)];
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

void AppendUiNewLifeSteps(TArray<FStepDef>& OutSteps)
{
    const auto Uses = [](const TCHAR* Preset, const bool bExpect)
    {
        return [Preset = FString(Preset), bExpect](const UPerfectWorldCharacterCreatorSubsystem& Creator)
        {
            for (const FPWPresetView& Entry : Creator.GetPresets()) if (Entry.DisplayName.ToString() == Preset) return Entry.bMatchesCurrent == bExpect;
            return false;
        };
    };
    OutSteps.Add(MakeWorldReadyStep());
    OutSteps.Add(UlShot(TEXT("01_title")));
    OutSteps.Add(UlPress(TEXT("open_new_life"), TEXT("New Life")));
    OutSteps.Add(UlFocusIn(TEXT("focus_in_household"), TEXT("SPWHouseholdPage")));
    OutSteps.Add(UlShot(TEXT("02_household")));
    OutSteps.Add(UlPress(TEXT("choose_extended_family"), TEXT("Extended family")));
    OutSteps.Add(UlShot(TEXT("03_household_extended")));
    OutSteps.Add(UlSendKey(TEXT("escape_asks_before_leaving"), EKeys::Escape));
    OutSteps.Add(UlShot(TEXT("03b_leave_question")));
    OutSteps.Add(UlPress(TEXT("stay"), TEXT("Stay")));
    OutSteps.Add(UlFocusIn(TEXT("focus_back_in_household"), TEXT("SPWHouseholdPage")));
    OutSteps.Add(UlPress(TEXT("edit_resources"), TEXT("Edit Household Resources")));
    OutSteps.Add(UlShot(TEXT("04_traits_resources")));
    OutSteps.Add(UlRank(TEXT("resources_to_zero"), TEXT("household_resources"), 0, true));
    OutSteps.Add(UlSendKey(TEXT("escape_to_household"), EKeys::Escape));
    OutSteps.Add(UlFocusIn(TEXT("focus_follows_escape"), TEXT("SPWHouseholdPage")));
    OutSteps.Add(UlShot(TEXT("05_household_childrens_home")));
    OutSteps.Add(UlSendKey(TEXT("ctrl_enter_to_traits"), EKeys::Enter, true));
    OutSteps.Add(UlFocusIn(TEXT("focus_follows_ctrl_enter"), TEXT("SPWTraitsPage")));
    OutSteps.Add(UlPane(TEXT("open_cognition"), 3));
    OutSteps.Add(UlRank(TEXT("reasoning_to_one"), TEXT("analytical_reasoning"), 1, true));
    OutSteps.Add(UlSendKey(TEXT("propose_two"), EKeys::Right));
    OutSteps.Add(UlShot(TEXT("06_traits_proposed")));
    OutSteps.Add(UlSendKey(TEXT("escape_cancels_the_proposal"), EKeys::Escape));
    OutSteps.Add(UlPress(TEXT("open_backgrounds"), TEXT("Choose a starting background")));
    OutSteps.Add(UlShot(TEXT("07_backgrounds")));
    OutSteps.Add(UlPress(TEXT("look_at_clear"), TEXT("Clear allocation")));
    OutSteps.Add(UlShot(TEXT("08_backgrounds_clear")));
    OutSteps.Add(UlPress(TEXT("pick_organizer"), TEXT("Athletic Organizer")));
    OutSteps.Add(UlPress(TEXT("apply_background"), TEXT("Apply background")));
    OutSteps.Add(UlCheck(TEXT("background_applied"), Uses(TEXT("Athletic Organizer"), true)));
    OutSteps.Add(UlShot(TEXT("09_traits_background_applied")));
    OutSteps.Add(UlPress(TEXT("undo"), TEXT("Undo")));
    OutSteps.Add(UlCheck(TEXT("undone"), Uses(TEXT("Athletic Organizer"), false)));
    OutSteps.Add(UlShot(TEXT("10_traits_undone")));
    OutSteps.Add(UlPress(TEXT("redo"), TEXT("Redo")));
    OutSteps.Add(UlCheck(TEXT("redone"), Uses(TEXT("Athletic Organizer"), true)));
    const TCHAR* Groups[] = {TEXT("appearance"), TEXT("family"), TEXT("physical"), TEXT("cognition"), TEXT("talents"), TEXT("social"), TEXT("prior")};
    // The first trait of three of the groups has rank 0 in this background, so there the look is upwards.
    for (int32 Pane = 0; Pane < UE_ARRAY_COUNT(Groups); ++Pane)
    {
        OutSteps.Add(UlPane(FString(TEXT("open_")) + Groups[Pane], Pane));
        OutSteps.Add(UlSendKey(FString(TEXT("look_")) + Groups[Pane], Pane == 1 || Pane == 3 || Pane == 4 ? EKeys::Right : EKeys::Left));
        OutSteps.Add(UlShot(FString::Printf(TEXT("11_group_%d_%s"), Pane + 1, Groups[Pane])));
        OutSteps.Add(UlSendKey(FString(TEXT("drop_")) + Groups[Pane], EKeys::Escape));
    }
    OutSteps.Add(UlRank(TEXT("no_points_for_more"), TEXT("academic_foundation"), 4, false));
    OutSteps.Add(UlShot(TEXT("12_traits_refused")));
    OutSteps.Add(UlSendKey(TEXT("drop_refused"), EKeys::Escape));
    OutSteps.Add(UlPress(TEXT("show_all_ranks"), TEXT("Show all ranks")));
    OutSteps.Add(UlShot(TEXT("12b_all_ranks")));
    OutSteps.Add(UlPress(TEXT("hide_all_ranks"), TEXT("Hide all ranks")));

    // Four very different characters look for a school (Docs/SCHOOLS.md), and one of them loses theirs.
    const auto School = [&OutSteps](const TCHAR* Who, const PWSchoolSamples::FCharacter& Character)
    {
        OutSteps.Add(UlBecome(FString(TEXT("become_")) + Who, Character));
        OutSteps.Add(UlPress(FString(TEXT("next_school_")) + Who, TEXT("Next: School")));
        OutSteps.Add(UlFocusIn(FString(TEXT("focus_in_school_")) + Who, TEXT("SPWSchoolPage")));
    };
    const auto Back = [&OutSteps](const TCHAR* Who)
    {
        OutSteps.Add(UlPress(FString(TEXT("back_to_traits_")) + Who, TEXT("Back")));
        OutSteps.Add(UlFocusIn(FString(TEXT("focus_in_traits_")) + Who, TEXT("SPWTraitsPage")));
    };
    School(TEXT("care_home"), PWSchoolSamples::CareHome());
    OutSteps.Add(UlShot(TEXT("20_school_care_home")));
    // A controller alone: two cards on from the first is Sonajhuri, along the row of the wide list or down the single column.
    OutSteps.Add(UlPadToNextCard(TEXT("pad_to_the_second_card")));
    OutSteps.Add(UlPadToNextCard(TEXT("pad_to_the_third_card")));
    OutSteps.Add(UlSendKey(TEXT("pad_chooses"), EKeys::Gamepad_FaceButton_Bottom));
    OutSteps.Add(UlSchool(TEXT("care_home_at_sonajhuri_by_controller"), TEXT("institution.sonajhuri_government"), EPWSchoolState::Scholarship));
    OutSteps.Add(UlPress(TEXT("back_to_the_first_school"), TEXT("Nabapara Vidyalaya")));
    OutSteps.Add(UlPress(TEXT("look_at_a_closed_school"), TEXT("Lalkuthi Government School")));
    OutSteps.Add(UlSchool(TEXT("looking_chooses_nothing"), TEXT("institution.nabapara_vidyalaya"), EPWSchoolState::Scholarship));
    OutSteps.Add(UlShot(TEXT("21_school_closed_and_why")));
    OutSteps.Add(UlPress(TEXT("care_home_chooses"), TEXT("Jonaki Vidyapith")));
    OutSteps.Add(UlSchool(TEXT("care_home_at_jonaki"), TEXT("institution.jonaki_vidyapith"), EPWSchoolState::Scholarship));
    OutSteps.Add(UlSendKey(TEXT("arrow_to_the_next_school"), EKeys::Left));
    OutSteps.Add(UlShot(TEXT("22_school_care_home_chosen")));
    Back(TEXT("care_home"));

    School(TEXT("rich"), PWSchoolSamples::Wealthy());
    OutSteps.Add(UlPress(TEXT("rich_chooses"), TEXT("Rajhansa House School")));
    OutSteps.Add(UlSchool(TEXT("rich_at_rajhansa"), TEXT("institution.rajhansa_house"), EPWSchoolState::Open));
    OutSteps.Add(UlShot(TEXT("23_school_rich")));
    OutSteps.Add(UlScroll(TEXT("scroll_a_little"), 0.33f));
    OutSteps.Add(UlShot(TEXT("23b_school_rich_campus")));
    OutSteps.Add(UlScroll(TEXT("scroll_to_the_end"), 1.0f));
    OutSteps.Add(UlShot(TEXT("24_school_rich_details")));
    Back(TEXT("rich"));

    School(TEXT("lost"), PWSchoolSamples::CareHome());
    OutSteps.Add(UlSchool(TEXT("the_choice_is_kept_but_closed"), TEXT("institution.rajhansa_house"), EPWSchoolState::Closed));
    OutSteps.Add(UlShot(TEXT("25_school_no_longer_open")));
    OutSteps.Add(UlPress(TEXT("show_open_schools"), TEXT("Show schools open to you")));
    OutSteps.Add(UlShot(TEXT("26_school_open_ones")));
    Back(TEXT("lost"));

    School(TEXT("scholar"), PWSchoolSamples::Scholar());
    OutSteps.Add(UlPress(TEXT("scholar_chooses"), TEXT("Lalkuthi Government School")));
    OutSteps.Add(UlSchool(TEXT("scholar_at_lalkuthi"), TEXT("institution.lalkuthi_government"), EPWSchoolState::Scholarship));
    OutSteps.Add(UlShot(TEXT("27_school_scholar")));
    Back(TEXT("scholar"));

    School(TEXT("athlete"), PWSchoolSamples::Athlete());
    OutSteps.Add(UlPress(TEXT("athlete_chooses"), TEXT("Purbasha Sports School")));
    OutSteps.Add(UlSchool(TEXT("athlete_at_purbasha"), TEXT("institution.purbasha_sports"), EPWSchoolState::Open));
    OutSteps.Add(UlShot(TEXT("28_school_athlete")));

    OutSteps.Add(UlPress(TEXT("next_identity"), TEXT("Next: Identity")));
    OutSteps.Add(UlFocusIn(TEXT("focus_follows_next"), TEXT("SPWIdentityPage")));
    OutSteps.Add(UlPress(TEXT("pronouns"), TEXT("they/them")));
    OutSteps.Add(UlShot(TEXT("13_identity")));
    OutSteps.Add(UlPress(TEXT("next_stream"), TEXT("Next: Stream")));
    OutSteps.Add(UlFocusIn(TEXT("focus_in_stream"), TEXT("SPWStreamPage")));
    OutSteps.Add(UlPress(TEXT("back_to_identity"), TEXT("Back")));
    OutSteps.Add(UlFocusIn(TEXT("focus_follows_back"), TEXT("SPWIdentityPage")));
    OutSteps.Add(UlSendKey(TEXT("ctrl_enter_to_stream"), EKeys::Enter, true));
    OutSteps.Add(UlFocusIn(TEXT("focus_in_stream_again"), TEXT("SPWStreamPage")));
    OutSteps.Add(UlPress(TEXT("choose_humanities"), TEXT("Humanities")));
    OutSteps.Add(UlShot(TEXT("14_stream")));
    OutSteps.Add(UlPress(TEXT("next_review"), TEXT("Next: Review")));
    OutSteps.Add(UlFocusIn(TEXT("focus_in_review"), TEXT("SPWReviewPage")));
    OutSteps.Add(UlShot(TEXT("15_review")));
    OutSteps.Add(UlScroll(TEXT("scroll_to_the_school"), 1.0f));
    OutSteps.Add(UlShot(TEXT("15b_review_school")));
    OutSteps.Add(UlPress(TEXT("step_to_stream"), TEXT("Stream")));
    OutSteps.Add(UlFocusIn(TEXT("focus_follows_a_step"), TEXT("SPWStreamPage")));
    OutSteps.Add(UlPress(TEXT("review_again"), TEXT("Next: Review")));
    OutSteps.Add(UlPress(TEXT("start_life"), TEXT("Start Life")));
    OutSteps.Add(UlShot(TEXT("16_confirm")));
    OutSteps.Add(UlPress(TEXT("begin_this_life"), TEXT("Begin this life")));
    OutSteps.Add(UlCheck(TEXT("life_started"), [](const UPerfectWorldCharacterCreatorSubsystem& Creator) { return Creator.HasLifeStarted(); }));
    OutSteps.Add(UlStep(TEXT("let_the_morning_settle"), [](UPWAcceptanceSubsystem&, FStepRuntime& Rt) { return Rt.Elapsed < 6.0 ? FStepOutcome::Wait() : FStepOutcome::Pass(TEXT("six seconds of play")); }));
    OutSteps.Add(UlSchool(TEXT("the_life_belongs_to_purbasha"), TEXT("institution.purbasha_sports"), EPWSchoolState::Open));
    OutSteps.Add(UlShot(TEXT("17_first_moment")));
    OutSteps.Add(UlStep(TEXT("pause"), [](UPWAcceptanceSubsystem& Sub, FStepRuntime&) -> FStepOutcome
    {
        APerfectWorldFrontEndHUD* Hud = Sub.GetHud();
        if (Hud == nullptr) return FStepOutcome::Fail(TEXT("no HUD"));
        if (!Hud->IsPaused()) Hud->ToggleInWorldMenu();
        return Hud->IsPaused() ? FStepOutcome::Pass(TEXT("paused")) : FStepOutcome::Wait();
    }));
    OutSteps.Add(UlPress(TEXT("open_quests"), TEXT("Quests")));
    OutSteps.Add(UlShot(TEXT("18_first_day_names_the_school")));
}
} // namespace PWAcceptance
