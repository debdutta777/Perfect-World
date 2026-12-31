#include "PerfectWorldPlaceGameMode.h"

#include "Components/SceneComponent.h"
#include "Engine/Canvas.h"
#include "Engine/Engine.h"
#include "Engine/World.h"
#include "GameFramework/PlayerController.h"
#include "InputCoreTypes.h"
#include "Kismet/KismetSystemLibrary.h"
#include "PerfectWorldInteractionComponent.h"
#include "PerfectWorldPlaceMood.h"
#include "PerfectWorldPlaceWalk.h"
#include "PerfectWorldPlayerCharacter.h"
#include "PerfectWorldPlayerController.h"

#define LOCTEXT_NAMESPACE "PerfectWorldPlace"

APWPlaceGameMode::APWPlaceGameMode()
{
    DefaultPawnClass = APerfectWorldPlayerCharacter::StaticClass();
    PlayerControllerClass = APerfectWorldPlayerController::StaticClass();
    HUDClass = APWPlaceHUD::StaticClass();
}

bool APWPlaceGameMode::IsPlace(const UWorld* World)
{
    return World != nullptr && World->GetAuthGameMode<APWPlaceGameMode>() != nullptr;
}

void APWPlaceGameMode::StartPlay()
{
    Super::StartPlay();
    APWPlaceWalk::StartIfAsked(GetWorld());
}

void APWPlaceHUD::Tick(const float DeltaSeconds)
{
    Super::Tick(DeltaSeconds);
    HelpSeconds = FMath::Max(0.0f, HelpSeconds - DeltaSeconds);
    LeaveSeconds = FMath::Max(0.0f, LeaveSeconds - DeltaSeconds);
    APlayerController* Player = GetOwningPlayerController();
    if (Player == nullptr)
    {
        return;
    }
    if (Player->WasInputKeyJustPressed(EKeys::F1))
    {
        HelpSeconds = HelpSeconds > 0.0f ? 0.0f : 30.0f;
    }
    if (APWPlaceMood* const Light = APWPlaceMood::Get(GetWorld()))
    {
        if (Player->WasInputKeyJustPressed(EKeys::T))
        {
            Light->NextMood();
        }
        if (Player->WasInputKeyJustPressed(EKeys::G))
        {
            Light->ToggleAllEffects();
        }
        Light->SetLens(Player->IsInputKeyDown(EKeys::RightMouseButton));
    }
    if (Player->WasInputKeyJustPressed(EKeys::Escape))
    {
        if (LeaveSeconds > 0.0f)
        {
            UKismetSystemLibrary::QuitGame(this, Player, EQuitPreference::Quit, false);
        }
        LeaveSeconds = 4.0f;
    }
}

void APWPlaceHUD::DrawHUD()
{
    Super::DrawHUD();
    if (Canvas == nullptr || GEngine == nullptr || !bShowHUD)
    {
        return;
    }
    const float Scale = FMath::Max(1.0f, Canvas->ClipY / 720.0f);
    UFont* const Font = GEngine->GetMediumFont();
    const auto Line = [&](const FText& Text, const float X, const float Y, const FLinearColor& Colour)
    {
        FCanvasTextItem Item(FVector2D(X, Y), Text, Font, Colour);
        Item.Scale = FVector2D(Scale, Scale);
        Item.EnableShadow(FLinearColor(0.0f, 0.0f, 0.0f, 0.9f));
        Canvas->DrawItem(Item);
    };
    if (HelpSeconds > 0.0f)
    {
        const float Alpha = FMath::Min(1.0f, HelpSeconds);
        const FText Light = LOCTEXT("Light", "T  day, golden evening, rainy night      hold right mouse  look closely      G  effects off and on");
        const FText Lines[] = {Light, LOCTEXT("Move", "W A S D  walk      Shift  run      Space  jump"),
                               LOCTEXT("Use", "E  open or close a door      V  first or third person      mouse wheel  distance"),
                               LOCTEXT("Leave", "Esc twice  leave      F1  these keys")};
        float Y = Canvas->ClipY - 134.0f * Scale;
        for (const FText& Text : Lines)
        {
            Line(Text, 32.0f * Scale, Y, FLinearColor(1.0f, 0.97f, 0.9f, Alpha));
            Y += 24.0f * Scale;
        }
    }
    if (const APWPlaceMood* const Mood = APWPlaceMood::Get(GetWorld()); Mood != nullptr && !Mood->GetNotice().IsEmpty())
    {
        Line(Mood->GetNotice(), 32.0f * Scale, 32.0f * Scale, FLinearColor(1.0f, 0.93f, 0.75f));
    }
    if (LeaveSeconds > 0.0f)
    {
        Line(LOCTEXT("Sure", "Press Esc again to leave."), Canvas->ClipX * 0.5f - 90.0f * Scale, Canvas->ClipY * 0.42f, FLinearColor(1.0f, 0.85f, 0.45f));
    }
}

APWLockedDoorActor::APWLockedDoorActor()
{
    PrimaryActorTick.bCanEverTick = false;
    Root = CreateDefaultSubobject<USceneComponent>(TEXT("Root"));
    SetRootComponent(Root);
    Message = LOCTEXT("LockedDefault", "This door is locked. The main door is in the middle of the front, under the tall columns.");
}

FText APWLockedDoorActor::GetInteractionVerb(const APawn* By) const
{
    return LOCTEXT("LockedVerb", "Locked door");
}

void APWLockedDoorActor::Interact(APawn* By)
{
    if (UPWInteractionComponent* Interaction = By != nullptr ? By->FindComponentByClass<UPWInteractionComponent>() : nullptr)
    {
        Interaction->ShowNotice(Message);
    }
}

#undef LOCTEXT_NAMESPACE
