#pragma once

#include "CoreMinimal.h"
#include "GameFramework/GameModeBase.h"
#include "GameFramework/HUD.h"
#include "PerfectWorldHallMode.generated.h"

class APWHallPawn;
class APWHallYard;
class SPWHallHud;
class SWidget;

/**
 * The practice hall as a test mode: floor 1 of the school's hall, played for real on the core's PracticeHall and CombatRules. It is started
 * with -PWPracticeHall or from the marked row of the title menu, keeps nothing, and touches no life: it has its own game mode, pawn and
 * interface, and the lane's world services are not even made while it runs.
 */
namespace PWHall
{
/** The hall was asked for, on the command line or from the menu, and has not been left yet. */
bool IsHallWanted();
/** The same for a world that is being played: the lane's services ask this before they are made. */
bool IsHallWorld(const UWorld* World);
/** Loads the hall. False when there is no world to load from. */
bool Enter(const UObject& WorldContext);
/** Back to the title. */
void Leave(const UObject& WorldContext);
/** Tests only. */
void SetWantedForTest(bool bWanted);
APWHallYard* FindYard(const UWorld* World);
}

UCLASS()
class APWHallGameMode : public AGameModeBase
{
    GENERATED_BODY()

public:
    APWHallGameMode();
    virtual void StartPlay() override;
};

/** Puts the hall's interface on the screen and opens its menu with Escape or the controller's menu button. */
UCLASS()
class APWHallHUD : public AHUD
{
    GENERATED_BODY()

public:
    virtual void BeginPlay() override;
    virtual void EndPlay(const EEndPlayReason::Type Reason) override;
    void ToggleMenu();
    TSharedPtr<SPWHallHud> GetWidget() const { return Widget; }

private:
    TSharedPtr<SPWHallHud> Widget;
    TSharedPtr<SWidget> Holder;
};
