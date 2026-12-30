#include "PerfectWorldFrontEndHUD.h"

#include "Engine/Engine.h"
#include "Engine/GameInstance.h"
#include "Engine/GameViewportClient.h"
#include "Components/InputComponent.h"
#include "Engine/World.h"
#include "GameFramework/PlayerController.h"
#include "InputCoreTypes.h"
#include "Kismet/GameplayStatics.h"
#include "Kismet/KismetSystemLibrary.h"
#include "Misc/CommandLine.h"
#include "PerfectWorldBlockTestGameMode.h"
#include "PerfectWorldCharacterCreatorSubsystem.h"
#include "PerfectWorldLaneLifeSubsystem.h"
#include "PerfectWorldMapSubsystem.h"
#include "PerfectWorldLaneLifePersistence.h"
#include "PerfectWorldPresentationSettings.h"
#include "PerfectWorldTitleView.h"
#include "PerfectWorldBuyPresenter.h" // R88
#include "PerfectWorldSchoolPresenter.h" // S03
#include "UI/PWDelegates.h"
#include "UI/PWStartAcknowledgement.h"
#include "UI/PWQuestText.h"
#include "UI/PWStatusModel.h"
#include "UI/SPWFrontEndRoot.h"
#include "UI/SPWQuestTracker.h"
#include "Widgets/SWeakWidget.h"

#define LOCTEXT_NAMESPACE "PerfectWorldFrontEndHUD"

namespace
{
/** Slate draws viewport content in Z order; the front end sits above everything the game adds. */
constexpr int32 EnFrontEndZOrder = 100;
/** The core usually explains a refusal; this stands in only if a message ever comes back empty. */
FText EnHudMessageOrFallback(const FText& Message)
{
    return Message.IsEmpty() ? LOCTEXT("Unexplained", "That did not work, and no reason was given.") : Message;
}
} // namespace

APerfectWorldFrontEndHUD::APerfectWorldFrontEndHUD()
{
    PrimaryActorTick.bCanEverTick = true;
}

void APerfectWorldFrontEndHUD::BeginPlay()
{
    Super::BeginPlay();

    if (IsRunningDedicatedServer() || GEngine == nullptr || GEngine->GameViewport == nullptr || PlayerOwner == nullptr)
    {
        return;
    }

    Root = SNew(SPWFrontEndRoot).Hud(this);
    ViewportHolder = SNew(SWeakWidget).PossiblyNullContent(Root);
    GEngine->GameViewport->AddViewportWidgetContent(ViewportHolder.ToSharedRef(), EnFrontEndZOrder);

    // F3: the quests key reaches the quest window through this HUD; the tracked objective's line sits under the clock.
    const TWeakObjectPtr<APerfectWorldFrontEndHUD> Weak(this);
    PWQuest::SetToggleHandler([Weak]() { if (APerfectWorldFrontEndHUD* Self = Weak.Get()) { Self->OpenQuestWindow(); } });
    QuestTracker = SNew(SPWQuestTracker)
        .WorldContext(TWeakObjectPtr<const UObject>(this))
        .ShowTracker(TAttribute<bool>::CreateLambda([Weak]() { const APerfectWorldFrontEndHUD* Self = Weak.Get(); return Self != nullptr && !Self->IsMenuOpen(); }))
        .TopOffset(76.0f);
    QuestTrackerHolder = SNew(SWeakWidget).PossiblyNullContent(QuestTracker);
    QuestTrackerHolder->SetVisibility(EVisibility::HitTestInvisible);
    GEngine->GameViewport->AddViewportWidgetContent(QuestTrackerHolder.ToSharedRef(), EnFrontEndZOrder - 1);

    // In the world (game-only input) Escape or the controller's menu button opens the pause menu. While a menu is up
    // the keyboard belongs to Slate, and SPWFrontEndRoot routes Escape back here to resume.
    EnableInput(PlayerOwner);
    if (InputComponent != nullptr)
    {
        InputComponent->BindKey(EKeys::Escape, IE_Pressed, this, &APerfectWorldFrontEndHUD::ToggleInWorldMenu)
            .bExecuteWhenPaused = true;
        InputComponent->BindKey(EKeys::Gamepad_Special_Right, IE_Pressed, this, &APerfectWorldFrontEndHUD::ToggleInWorldMenu)
            .bExecuteWhenPaused = true;
    }

    // Play opens on the title screen, with the pawn held still behind it.
    Mode = EFrontEndMode::Title;
    Root->ShowTitle();
    ApplyMenuInput();
    FaceTitleView();
#if !UE_BUILD_SHIPPING
    if (PWStatus::IsDemoOnCommandLine(FCommandLine::Get()))
    {
        Root->ShowStatusDemo(); // a test view over the title; closing it leaves the title as it was
    }
#endif
}

void APerfectWorldFrontEndHUD::EndPlay(const EEndPlayReason::Type EndPlayReason)
{
    if (GEngine != nullptr && GEngine->GameViewport != nullptr && ViewportHolder.IsValid())
    {
        GEngine->GameViewport->RemoveViewportWidgetContent(ViewportHolder.ToSharedRef());
    }
    if (GEngine != nullptr && GEngine->GameViewport != nullptr && QuestTrackerHolder.IsValid())
    {
        GEngine->GameViewport->RemoveViewportWidgetContent(QuestTrackerHolder.ToSharedRef());
    }
    PWQuest::SetToggleHandler(nullptr);
    QuestTrackerHolder.Reset();
    QuestTracker.Reset();
    ViewportHolder.Reset();
    Root.Reset();
    Super::EndPlay(EndPlayReason);
}

void APerfectWorldFrontEndHUD::Tick(float DeltaSeconds)
{
    Super::Tick(DeltaSeconds);
    if (Mode == EFrontEndMode::Title && PlayerOwner != nullptr)
    {
        // The title camera animates itself (and not at all under reduced motion). The HUD only keeps the controller looking
        // through it: a possession or a restart can hand the view back to the pawn while the title is still up.
        const APWTitleView* View = APWTitleView::Find(GetWorld());
        if (View == nullptr || !View->IsViewedBy(*PlayerOwner))
        {
            FaceTitleView();
        }
    }
}

UPerfectWorldCharacterCreatorSubsystem* APerfectWorldFrontEndHUD::GetCreator() const
{
    const UWorld* World = GetWorld();
    UGameInstance* Instance = World != nullptr ? World->GetGameInstance() : nullptr;
    return Instance != nullptr ? Instance->GetSubsystem<UPerfectWorldCharacterCreatorSubsystem>() : nullptr;
}

void APerfectWorldFrontEndHUD::OpenQuestWindow()
{
    if (Mode != EFrontEndMode::Playing)
    {
        return;
    }
    PWQuest::SetOpenOnNextPause(true);
    ToggleInWorldMenu(); // pauses exactly as Escape does; the pause menu opens straight onto Quests
}

void APerfectWorldFrontEndHUD::ToggleInWorldMenu()
{
    if (UPWBuyPresenter::IsOpenIn(this)) // R88: Back closes the service before any pause menu
    {
        UPWBuyPresenter::Get(this)->Close();
        return;
    }
    if (UPWSchoolPresenter::IsOpenIn(this)) // S03: Back leaves the school panel before any pause menu
    {
        auto* P406BPresenter = UPWSchoolPresenter::Get(this);
        if (P406BPresenter->GetKind() == EPWSchoolPanel::P406Examination) P406BPresenter->P406BCloseExamination();
        else P406BPresenter->Close();
        return;
    }
    if (!Root.IsValid())
    {
        return;
    }
    if (UPWMapSubsystem* Map = UPWMapSubsystem::Get(this))
    {
        Map->CloseWorldMap(); // F2: a menu never opens over the full map
    }
    if (Mode == EFrontEndMode::Playing)
    {
        Mode = EFrontEndMode::Paused;
        UGameplayStatics::SetGamePaused(this, true);
        if (UPWLaneLifeSubsystem* Life = UPWLaneLifeSubsystem::Get(this))
        {
            Life->RefreshClockHold(); // it does not tick again until the game resumes
        }
        Root->ShowPause();
        ApplyMenuInput();
    }
    else if (Mode == EFrontEndMode::Paused)
    {
        ResumeGame();
    }
}

void APerfectWorldFrontEndHUD::OpenInventoryWindow()
{
    // R88: the menu must construct its Inventory panel inside the normal pause/input lifecycle.
    if (Mode != EFrontEndMode::Playing || UPWBuyPresenter::IsOpenIn(this) || !Root.IsValid()) return;
    bR88InventoryRequested = true;
    ToggleInWorldMenu();
}

void APerfectWorldFrontEndHUD::BeginNewCreation()
{
    UPerfectWorldCharacterCreatorSubsystem* Creator = GetCreator();
    if (Creator == nullptr || !Root.IsValid())
    {
        return;
    }
    if (!Creator->CanReplaceWorld())
    {
        Root->ShowToast(Creator->GetLastErrorMessage());
        return;
    }
    Creator->ClearLoadedPlacement();
    Creator->BeginNewCreation();
    ActiveSlot = -1;
    Root->ShowCreation(static_cast<int32>(PWUI::ECreationStep::Household));
}

FText APerfectWorldFrontEndHUD::ContinueLatest()
{
    const int32 Slot = UPerfectWorldCharacterCreatorSubsystem::FindMostRecentSaveSlot();
    if (Slot < 0)
    {
        return LOCTEXT("NothingToContinue", "There is no saved game to continue.");
    }
    return LoadSlot(Slot);
}

FText APerfectWorldFrontEndHUD::LoadSlot(int32 SlotIndex)
{
    UPerfectWorldCharacterCreatorSubsystem* Creator = GetCreator();
    if (Creator == nullptr || !Root.IsValid())
    {
        return LOCTEXT("NoCreator", "The game is not ready to load yet.");
    }
    if (!Creator->LoadFromSlot(SlotIndex))
    {
        return EnHudMessageOrFallback(Creator->GetLastErrorMessage());
    }
    ActiveSlot = SlotIndex;

    // Backup recovery and P314U compatibility notices travel through the same post-entry toast.
    const FText Notice = Creator->GetLastErrorMessage();
    if (Creator->HasLifeStarted())
    {
        return EnterWorld(Notice);
    }

    // A draft: send the player back to the page they had reached.
    int32 Step = static_cast<int32>(PWUI::ECreationStep::Household);
    switch (Creator->GetResumePoint())
    {
    case EPWResumePoint::Appearance: Step = static_cast<int32>(PWUI::ECreationStep::Household); break;
    case EPWResumePoint::Allocation: Step = static_cast<int32>(PWUI::ECreationStep::Traits); break;
    case EPWResumePoint::Identity: Step = static_cast<int32>(PWUI::ECreationStep::Identity); break;
    case EPWResumePoint::Stream: Step = static_cast<int32>(PWUI::ECreationStep::Stream); break;
    case EPWResumePoint::Review:
    case EPWResumePoint::InWorld: Step = static_cast<int32>(PWUI::ECreationStep::Review); break;
    }
    Root->ShowCreation(Step);
    if (!Notice.IsEmpty())
    {
        Root->ShowToast(Notice);
    }
    return FText::GetEmpty();
}

FText APerfectWorldFrontEndHUD::StartNewLife(int32 SlotIndex)
{
    UPerfectWorldCharacterCreatorSubsystem* Creator = GetCreator();
    if (Creator == nullptr || !Root.IsValid())
    {
        return LOCTEXT("NoCreatorToStart", "The game is not ready to begin a life yet.");
    }
    if (!Creator->StartLifeAndSaveToSlot(SlotIndex))
    {
        return EnHudMessageOrFallback(Creator->GetLastErrorMessage());
    }
    ActiveSlot = SlotIndex;
    const FText Notice = FText::Format(LOCTEXT("StartedAndSaved", "Your life has begun. Saved to slot {0}."),
                                     FText::AsNumber(SlotIndex + 1));
    // The save above succeeded (a failure returned its message already), so a placement that also succeeds earns the cue.
    // Family and care starts both come through here and are treated alike.
    return EnterWorld(Notice, /*bFreshLifeSaved=*/true);
}

void APerfectWorldFrontEndHUD::ResumeGame()
{
    if (Mode != EFrontEndMode::Paused || !Root.IsValid())
    {
        return;
    }
    Mode = EFrontEndMode::Playing;
    UGameplayStatics::SetGamePaused(this, false);
    Root->Hide();
    ApplyGameInput();
}

FText APerfectWorldFrontEndHUD::SaveActiveGame(bool& bOutSucceeded)
{
    bOutSucceeded = false;
    UPerfectWorldCharacterCreatorSubsystem* Creator = GetCreator();
    if (Creator == nullptr)
    {
        return LOCTEXT("NothingToSave", "There is no life to save.");
    }
    const int32 Slot = ActiveSlot >= 0 ? ActiveSlot : UPerfectWorldCharacterCreatorSubsystem::FindFirstEmptySaveSlot();
    if (Slot < 0)
    {
        if (Root.IsValid()) Root->OpenSaveChooser();
        return FText::GetEmpty();
    }
    return SaveGameToSlot(Slot, bOutSucceeded);
}

FText APerfectWorldFrontEndHUD::SaveGameToSlot(int32 SlotIndex, bool& bOutSucceeded)
{
    bOutSucceeded = false;
    UPerfectWorldCharacterCreatorSubsystem* Creator = GetCreator();
    if (Creator == nullptr) return LOCTEXT("NothingToSaveInSlot", "There is no life to save.");
    bOutSucceeded = Creator->SaveToSlot(SlotIndex);
    if (bOutSucceeded)
    {
        ActiveSlot = SlotIndex;
    }
    return EnHudMessageOrFallback(Creator->GetLastErrorMessage());
}

void APerfectWorldFrontEndHUD::ReturnToTitle()
{
    if (!Root.IsValid())
    {
        return;
    }
    UGameplayStatics::SetGamePaused(this, false);
    Mode = EFrontEndMode::Title;
    ActiveSlot = -1;
    Root->ShowTitle();
    ApplyMenuInput();
    FaceTitleView();
}

void APerfectWorldFrontEndHUD::QuitGame()
{
    UKismetSystemLibrary::QuitGame(this, PlayerOwner, EQuitPreference::Quit, false);
}

FText APerfectWorldFrontEndHUD::EnterWorld(const FText& Notice, const bool bFreshLifeSaved)
{
    if (!Root.IsValid())
    {
        return LOCTEXT("NoWorldEntryUI", "The game is not ready to enter the world yet.");
    }
    UWorld* EnWorld = GetWorld();
    APerfectWorldBlockTestGameMode* EnGameMode = EnWorld != nullptr
        ? Cast<APerfectWorldBlockTestGameMode>(EnWorld->GetAuthGameMode()) : nullptr;
    auto* Creator = GetCreator();
    const auto* Saved = Creator != nullptr && Creator->GetLoadedPlacement() ? &*Creator->GetLoadedPlacement() : nullptr;
    bool Pb2UsedOrigin = false;
    const bool bEnPlaced = PlayerOwner != nullptr && EnGameMode != nullptr &&
        (Saved != nullptr ? PWLaneLifePersistence::PlacePlayerAtSavedPlacement(*PlayerOwner, *Saved, Pb2UsedOrigin)
                          : EnGameMode->PlacePlayerAtOpeningHome(*PlayerOwner));
    if (!bEnPlaced)
    {
        return LOCTEXT("HomeEntryFailed", "There is no safe place to resume. Please load the slot to try again.");
    }
    if (Creator != nullptr) Creator->ClearLoadedPlacement();
    // Placement succeeded: only now does the view go back to the pawn, which has not been moved or turned by the title.
    Mode = EFrontEndMode::Playing;
    UGameplayStatics::SetGamePaused(this, false);
    APWTitleView::Dismiss(*PlayerOwner);
    Root->Hide();
    ApplyGameInput();
    FText P314UEntryNotice = Notice;
    if (Pb2UsedOrigin && !bFreshLifeSaved)
    {
        const FText P314UOrigin = LOCTEXT("ResumeUsedOrigin", "Resumed safely at your opening home.");
        P314UEntryNotice = Notice.IsEmpty() ? P314UOrigin
            : FText::Format(LOCTEXT("P314UEntryNotices", "{0}\n\n{1}"), Notice, P314UOrigin);
    }
    if (!P314UEntryNotice.IsEmpty()) Root->ShowToast(P314UEntryNotice);
    // Last, and only now: input already belongs to the game, so the cue (an overlay that fades by itself) delays nothing.
    // A load or Continue is not a start and never plays it.
    if (PWUI::FStartAcknowledgement::ShouldPlay(bFreshLifeSaved, bEnPlaced))
    {
        Root->PlayStartAcknowledgement();
    }
    return FText::GetEmpty();
}

void APerfectWorldFrontEndHUD::ApplyMenuInput()
{
    if (PlayerOwner == nullptr)
    {
        return;
    }
    PlayerOwner->SetShowMouseCursor(true);
    FInputModeUIOnly InputMode;
    InputMode.SetLockMouseToViewportBehavior(EMouseLockMode::DoNotLock);
    PlayerOwner->SetInputMode(InputMode);
    PlayerOwner->FlushPressedKeys();
}

void APerfectWorldFrontEndHUD::ApplyGameInput()
{
    if (PlayerOwner == nullptr)
    {
        return;
    }
    PlayerOwner->SetShowMouseCursor(false);
    PlayerOwner->SetInputMode(FInputModeGameOnly());
    PlayerOwner->FlushPressedKeys();
}

void APerfectWorldFrontEndHUD::FaceTitleView()
{
    // The title has its own viewpoint over the morning lane (PerfectWorldTitleView.h). Presenting it changes only what the
    // controller looks through and hides the pawn; the pawn's position, rotation, control rotation, the lane clock (held by
    // Title mode in UPWLaneLifeSubsystem::UpdateClockHold) and every save are untouched.
    if (PlayerOwner != nullptr)
    {
        APWTitleView::Present(*PlayerOwner);
    }
}

#undef LOCTEXT_NAMESPACE
