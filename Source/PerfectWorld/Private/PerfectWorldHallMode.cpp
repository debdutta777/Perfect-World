#include "PerfectWorldHallMode.h"

#include "Components/InputComponent.h"
#include "Engine/Engine.h"
#include "Engine/GameViewportClient.h"
#include "Engine/World.h"
#include "EngineUtils.h"
#include "GameFramework/PlayerController.h"
#include "Kismet/GameplayStatics.h"
#include "Misc/CommandLine.h"
#include "Misc/Parse.h"
#include "PerfectWorldHallPawn.h"
#include "PerfectWorldHallYard.h"
#include "PerfectWorldPlayerController.h"
#include "UI/SPWHallHud.h"
#include "Widgets/SWeakWidget.h"

namespace PWHall
{
namespace
{
bool& HmWanted()
{
    static bool bWanted = !IsRunningCommandlet() && FParse::Param(FCommandLine::Get(), TEXT("PWPracticeHall"));
    return bWanted;
}
} // namespace

bool IsHallWanted()
{
    return HmWanted();
}

bool IsHallWorld(const UWorld* World)
{
    return HmWanted() && World != nullptr && World->IsGameWorld();
}

void SetWantedForTest(const bool bWanted)
{
    HmWanted() = bWanted;
}

bool Enter(const UObject& WorldContext)
{
    if (WorldContext.GetWorld() == nullptr)
    {
        return false;
    }
    HmWanted() = true;
    UGameplayStatics::OpenLevel(&WorldContext, FName(TEXT("/Engine/Maps/Entry")), true, TEXT("game=/Script/PerfectWorld.PWHallGameMode"));
    return true;
}

void Leave(const UObject& WorldContext)
{
    HmWanted() = false;
    UGameplayStatics::OpenLevel(&WorldContext, FName(TEXT("/Engine/Maps/Entry")), true);
}

APWHallYard* FindYard(const UWorld* World)
{
    if (World != nullptr)
    {
        for (TActorIterator<APWHallYard> It(World); It; ++It)
        {
            return *It;
        }
    }
    return nullptr;
}
} // namespace PWHall

APWHallGameMode::APWHallGameMode()
{
    DefaultPawnClass = APWHallPawn::StaticClass();
    PlayerControllerClass = APerfectWorldPlayerController::StaticClass();
    HUDClass = APWHallHUD::StaticClass();
}

void APWHallGameMode::StartPlay()
{
    GetWorld()->SpawnActor<APWHallYard>();
    Super::StartPlay();
}

void APWHallHUD::BeginPlay()
{
    Super::BeginPlay();
    if (GEngine == nullptr || GEngine->GameViewport == nullptr || PlayerOwner == nullptr)
    {
        return;
    }
    Widget = SNew(SPWHallHud).Hud(TWeakObjectPtr<APWHallHUD>(this));
    Holder = SNew(SWeakWidget).PossiblyNullContent(Widget.ToSharedRef());
    GEngine->GameViewport->AddViewportWidgetContent(Holder.ToSharedRef(), 40);
    PlayerOwner->SetInputMode(FInputModeGameOnly());
    PlayerOwner->SetShowMouseCursor(false);
    EnableInput(PlayerOwner);
    if (InputComponent != nullptr)
    {
        InputComponent->BindKey(EKeys::Escape, IE_Pressed, this, &APWHallHUD::ToggleMenu).bExecuteWhenPaused = true;
        InputComponent->BindKey(EKeys::Gamepad_Special_Right, IE_Pressed, this, &APWHallHUD::ToggleMenu).bExecuteWhenPaused = true;
    }
}

void APWHallHUD::EndPlay(const EEndPlayReason::Type Reason)
{
    if (GEngine != nullptr && GEngine->GameViewport != nullptr && Holder.IsValid())
    {
        GEngine->GameViewport->RemoveViewportWidgetContent(Holder.ToSharedRef());
    }
    Holder.Reset();
    Widget.Reset();
    Super::EndPlay(Reason);
}

void APWHallHUD::ToggleMenu()
{
    APWHallYard* Yard = PWHall::FindYard(GetWorld());
    if (Yard == nullptr || !Widget.IsValid() || PlayerOwner == nullptr)
    {
        return;
    }
    const bool bOpen = !Yard->IsMenuOpen();
    Yard->SetMenuOpen(bOpen);
    Widget->ShowMenu(bOpen);
    if (bOpen)
    {
        PlayerOwner->SetInputMode(FInputModeUIOnly().SetWidgetToFocus(Widget));
    }
    else
    {
        PlayerOwner->SetInputMode(FInputModeGameOnly());
    }
    PlayerOwner->SetShowMouseCursor(bOpen);
}
