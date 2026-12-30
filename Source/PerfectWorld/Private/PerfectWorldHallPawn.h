#pragma once

#include "CoreMinimal.h"
#include "GameFramework/Pawn.h"
#include "PerfectWorldHallFigure.h"
#include "PerfectWorldHallPawn.generated.h"

class UCameraComponent;
class UEnhancedInputComponent;
class UInputAction;
class UInputMappingContext;
struct FInputActionValue;

/** What the player asked for since the yard last looked. A press shorter than a frame is still seen as down for that frame. */
struct FPWHallPresses
{
    FVector2D Move = FVector2D::ZeroVector; // right, forward, no longer than one
    bool bSlow = false;
    bool bAttack = false, bGuard = false, bDodge = false;                                // held, or pressed since the last look
    bool bAttackStarted = false, bTool = false, bLock = false, bCamera = false;          // pressed since the last look
};

/**
 * The student's eyes and hands in the practice hall. It reads the keys through Enhanced Input, turns the view, and holds the camera
 * with its kicks and shakes. Where the body stands, and everything about the fight, belongs to the yard and the core.
 */
UCLASS()
class APWHallPawn : public APawn
{
    GENERATED_BODY()

public:
    APWHallPawn();

    virtual void SetupPlayerInputComponent(UInputComponent* PlayerInputComponent) override;
    virtual void NotifyControllerChanged() override;
    virtual void EndPlay(const EEndPlayReason::Type Reason) override;

    /** Hands over the presses and forgets them. */
    FPWHallPresses TakePresses();
    /** A menu is up: keys are not play. */
    void SetPlayBlocked(bool bBlocked);

    float GetViewYaw() const { return ViewYaw; }
    float GetViewPitch() const { return ViewPitch; }
    void SetView(float Yaw, float Pitch);
    /** Eases the view toward a direction, as fast as Rate a second. */
    void PullView(float Yaw, float Pitch, float Rate, float DeltaSeconds);

    bool IsFirstPerson() const { return bFirstPerson; }
    void SetFirstPerson(bool bFirst) { bFirstPerson = bFirst; }

    /** A knock to the camera: degrees of pitch, yaw and roll, and centimetres. Nothing of it under reduced motion. */
    void Kick(const FRotator& Degrees, const FVector& Cm = FVector::ZeroVector);
    /** Adds to the shake, 0..1. */
    void Shake(float Amount);
    void Zoom(float Degrees);
    /** Puts the camera where the eye is. Called by the yard after everything has moved. */
    void PlaceCamera(const FVector& Eye, float Roll, float DeltaSeconds);
    FVector CameraLocation() const;

    /** Degrees for one count of the mouse before the player's own setting, and for one second of the stick at full. */
    /** The engine has already scaled the mouse (0.07 a count, and the field of view), so this is the same turn as in the lane. */
    static constexpr float MouseDegrees = 1.0f;
    /** Degrees turned for one raw count of the mouse, through the engine's own scaling and the player's setting. */
    float DegreesPerMouseCount() const;
    static constexpr float StickDegrees = 200.0f;
    /** The mouse sensitivity from the settings screen, 0.2 to 3. */
    float GetSensitivity() const { return Sensitivity; }
    /** Tests and the scenario read how much the camera moves by itself. */
    float ShakeNow() const { return Trauma; }

private:
    void BuildInput();
    void FillContext();
    void AddContext();
    void OnMove(const FInputActionValue& Value);
    void OnLook(const FInputActionValue& Value);
    void OnLookStick(const FInputActionValue& Value);

    UPROPERTY(VisibleAnywhere, Category = "Practice hall") TObjectPtr<USceneComponent> Root;
    UPROPERTY(VisibleAnywhere, Category = "Practice hall") TObjectPtr<UCameraComponent> Camera;
    UPROPERTY(Transient) TObjectPtr<UInputMappingContext> Context;
    UPROPERTY(Transient) TObjectPtr<UInputAction> MoveAction;
    UPROPERTY(Transient) TObjectPtr<UInputAction> LookAction;
    UPROPERTY(Transient) TObjectPtr<UInputAction> LookStickAction;
    UPROPERTY(Transient) TObjectPtr<UInputAction> SlowAction;
    UPROPERTY(Transient) TObjectPtr<UInputAction> CameraAction;
    UPROPERTY(Transient) TObjectPtr<UInputAction> AttackAction;
    UPROPERTY(Transient) TObjectPtr<UInputAction> GuardAction;
    UPROPERTY(Transient) TObjectPtr<UInputAction> DodgeAction;
    UPROPERTY(Transient) TObjectPtr<UInputAction> ToolAction;
    UPROPERTY(Transient) TObjectPtr<UInputAction> LockAction;

    FPWHallPresses Now;
    bool bAttackDown = false, bGuardDown = false, bDodgeDown = false;
    bool bBlocked = false, bFirstPerson = true;
    float Sensitivity = 1.0f;
    float ViewYaw = 0.0f, ViewPitch = 0.0f;
    float Trauma = 0.0f, ShakeClock = 0.0f, ZoomNow = 0.0f, Behind = 0.0f;
    FVector KickTurn = FVector::ZeroVector, KickTurnSpeed = FVector::ZeroVector, KickCm = FVector::ZeroVector, KickCmSpeed = FVector::ZeroVector;
};
