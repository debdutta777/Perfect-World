#pragma once

#include "CoreMinimal.h"
#include "GameFramework/GameModeBase.h"
#include "GameFramework/HUD.h"
#include "PerfectWorldInteractable.h"
#include "PerfectWorldPlaceGameMode.generated.h"

class USceneComponent;

/**
 * Walks a finished place (a level built by Tools/Art/unreal, for example L_Mahakaran) as the game's own player: the same character, keys, cameras and
 * doors as in the game, without the title screen or a life. The level's PlayerStart says where the player stands.
 *
 * -PWPlaceWalk=<folder> -PWPlaceRoute=<file> plays a written route with real key presses instead and leaves a report (PerfectWorldPlaceWalk.h).
 */
UCLASS()
class PERFECTWORLD_API APWPlaceGameMode : public AGameModeBase
{
    GENERATED_BODY()

public:
    APWPlaceGameMode();
    virtual void StartPlay() override;
    /** True in a place of its own: the lane's map, clock and wallet say nothing true there and are not shown. */
    static bool IsPlace(const UWorld* World);
};

/** The keys, for the first seconds and whenever F1 is pressed; Escape asks once and then leaves. */
UCLASS()
class PERFECTWORLD_API APWPlaceHUD : public AHUD
{
    GENERATED_BODY()

public:
    virtual void DrawHUD() override;
    virtual void Tick(float DeltaSeconds) override;

private:
    float HelpSeconds = 14.0f;
    float LeaveSeconds = 0.0f; // while positive, Escape once more ends the game
};

/** A door that is shut for good: the prompt says so, and trying it says where the way in is. The door itself is part of the building's model. */
UCLASS()
class PERFECTWORLD_API APWLockedDoorActor : public AActor, public IPWInteractable
{
    GENERATED_BODY()

public:
    APWLockedDoorActor();

    virtual FText GetInteractionVerb(const APawn* By) const override;
    virtual FVector GetInteractionPoint() const override { return GetActorLocation(); }
    virtual int32 GetInteractionPriority() const override { return 8; }
    virtual void Interact(APawn* By) override;

private:
    UPROPERTY()
    TObjectPtr<USceneComponent> Root;
    /** Shown when the door is tried. */
    UPROPERTY(EditAnywhere, Category = "Door")
    FText Message;
};
