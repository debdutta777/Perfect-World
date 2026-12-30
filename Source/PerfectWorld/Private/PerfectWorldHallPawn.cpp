#include "PerfectWorldHallPawn.h"

#include "Camera/CameraComponent.h"
#include "Engine/LocalPlayer.h"
#include "Engine/World.h"
#include "EnhancedInputComponent.h"
#include "EnhancedInputSubsystems.h"
#include "GameFramework/PlayerController.h"
#include "GameFramework/PlayerInput.h"
#include "GameFramework/InputSettings.h"
#include "InputAction.h"
#include "InputActionValue.h"
#include "InputMappingContext.h"
#include "InputModifiers.h"
#include "Misc/ConfigCacheIni.h"
#include "PerfectWorldHallRoom.h"
#include "PerfectWorldKeyBindings.h"
#include "PerfectWorldPresentationSettings.h"

APWHallPawn::APWHallPawn()
{
    PrimaryActorTick.bCanEverTick = false;
    Root = CreateDefaultSubobject<USceneComponent>(TEXT("Root"));
    SetRootComponent(Root);
    Camera = CreateDefaultSubobject<UCameraComponent>(TEXT("Camera"));
    Camera->SetupAttachment(Root);
    Camera->bUsePawnControlRotation = false;
    Camera->SetFieldOfView(88.0f);
    bUseControllerRotationYaw = false;
    OverrideInputComponentClass = UEnhancedInputComponent::StaticClass();
}

void APWHallPawn::BuildInput()
{
    if (Context != nullptr)
    {
        return;
    }
    const auto Make = [this](const TCHAR* Name, const EInputActionValueType Type)
    {
        UInputAction* Action = NewObject<UInputAction>(this, FName(Name));
        Action->ValueType = Type;
        return Action;
    };
    MoveAction = Make(TEXT("IA_HallMove"), EInputActionValueType::Axis2D);
    LookAction = Make(TEXT("IA_HallLook"), EInputActionValueType::Axis2D);
    LookStickAction = Make(TEXT("IA_HallLookStick"), EInputActionValueType::Axis2D);
    SlowAction = Make(TEXT("IA_HallSlow"), EInputActionValueType::Boolean);
    CameraAction = Make(TEXT("IA_HallCamera"), EInputActionValueType::Boolean);
    AttackAction = Make(TEXT("IA_HallAttack"), EInputActionValueType::Boolean);
    GuardAction = Make(TEXT("IA_HallGuard"), EInputActionValueType::Boolean);
    DodgeAction = Make(TEXT("IA_HallDodge"), EInputActionValueType::Boolean);
    ToolAction = Make(TEXT("IA_HallTool"), EInputActionValueType::Boolean);
    LockAction = Make(TEXT("IA_HallLock"), EInputActionValueType::Boolean);
    Context = NewObject<UInputMappingContext>(this, TEXT("IMC_Hall"));
    FillContext();
    // A key changed in the settings works at once, as it does when walking.
    FKbBindingStore::Get().OnChanged.AddWeakLambda(this, [this]()
    {
        FillContext();
        const APlayerController* Player = Cast<APlayerController>(GetController());
        if (UEnhancedInputLocalPlayerSubsystem* System = ULocalPlayer::GetSubsystem<UEnhancedInputLocalPlayerSubsystem>(Player != nullptr ? Player->GetLocalPlayer() : nullptr))
        {
            FModifyContextOptions Options;
            Options.bForceImmediately = true;
            System->RequestRebuildControlMappings(Options);
        }
    });
}

void APWHallPawn::FillContext()
{
    if (Context == nullptr)
    {
        return;
    }
    Context->UnmapAll();
    const FKbBindingSet& Keys = FKbBindingStore::Get().Current();
    const auto Map = [this](const UInputAction* Action, const FKey& Key, const bool bSwizzle = false, const bool bNegate = false, const bool bStick = false)
    {
        if (!Key.IsValid())
        {
            return;
        }
        FEnhancedActionKeyMapping& Mapping = Context->MapKey(Action, Key);
        if (bSwizzle) Mapping.Modifiers.Add(NewObject<UInputModifierSwizzleAxis>(this));
        if (bNegate) Mapping.Modifiers.Add(NewObject<UInputModifierNegate>(this));
        if (bStick)
        {
            UInputModifierDeadZone* Zone = NewObject<UInputModifierDeadZone>(this);
            Zone->LowerThreshold = 0.2f;
            Zone->UpperThreshold = 1.0f;
            Zone->Type = EDeadZoneType::Radial;
            Mapping.Modifiers.Add(Zone);
        }
    };
    Map(MoveAction, Keys.Get(EKbAction::MoveForward, EKbDevice::Keyboard), true);
    Map(MoveAction, Keys.Get(EKbAction::MoveBack, EKbDevice::Keyboard), true, true);
    Map(MoveAction, Keys.Get(EKbAction::MoveLeft, EKbDevice::Keyboard), false, true);
    Map(MoveAction, Keys.Get(EKbAction::MoveRight, EKbDevice::Keyboard));
    Map(MoveAction, EKeys::Gamepad_Left2D, false, false, true);
    Map(LookAction, EKeys::Mouse2D);
    Map(LookStickAction, EKeys::Gamepad_Right2D, false, false, true);
    for (const EKbDevice Device : {EKbDevice::Keyboard, EKbDevice::Gamepad})
    {
        Map(SlowAction, Keys.Get(EKbAction::Run, Device));
        Map(CameraAction, Keys.Get(EKbAction::ToggleCamera, Device));
        Map(AttackAction, Keys.Get(EKbAction::FightAttack, Device));
        Map(GuardAction, Keys.Get(EKbAction::FightGuard, Device));
        Map(DodgeAction, Keys.Get(EKbAction::FightDodge, Device));
        Map(ToolAction, Keys.Get(EKbAction::FightTool, Device));
        Map(LockAction, Keys.Get(EKbAction::FightLock, Device));
    }
}

void APWHallPawn::AddContext()
{
    const APlayerController* Player = Cast<APlayerController>(GetController());
    if (Player == nullptr)
    {
        return;
    }
    BuildInput();
    if (UEnhancedInputLocalPlayerSubsystem* System = ULocalPlayer::GetSubsystem<UEnhancedInputLocalPlayerSubsystem>(Player->GetLocalPlayer()))
    {
        System->AddMappingContext(Context, 0);
    }
}

void APWHallPawn::NotifyControllerChanged()
{
    Super::NotifyControllerChanged();
    // What the settings screen keeps (SPWSettingsPanel).
    if (GConfig != nullptr)
    {
        GConfig->GetFloat(TEXT("PerfectWorld.Input"), TEXT("MouseSensitivity"), Sensitivity, GGameUserSettingsIni);
        Sensitivity = FMath::Clamp(Sensitivity, 0.2f, 3.0f);
    }
    AddContext();
}

void APWHallPawn::EndPlay(const EEndPlayReason::Type Reason)
{
    const APlayerController* Player = Cast<APlayerController>(GetController());
    if (UEnhancedInputLocalPlayerSubsystem* System = ULocalPlayer::GetSubsystem<UEnhancedInputLocalPlayerSubsystem>(Player != nullptr ? Player->GetLocalPlayer() : nullptr); System != nullptr && Context != nullptr)
    {
        System->RemoveMappingContext(Context);
    }
    Super::EndPlay(Reason);
}

void APWHallPawn::SetupPlayerInputComponent(UInputComponent* PlayerInputComponent)
{
    Super::SetupPlayerInputComponent(PlayerInputComponent);
    UEnhancedInputComponent* Input = Cast<UEnhancedInputComponent>(PlayerInputComponent);
    if (Input == nullptr)
    {
        UE_LOG(LogTemp, Warning, TEXT("Practice hall: Enhanced Input is not active, so the hall has no keys."));
        return;
    }
    BuildInput();
    Input->BindAction(MoveAction, ETriggerEvent::Triggered, this, &APWHallPawn::OnMove);
    Input->BindAction(LookAction, ETriggerEvent::Triggered, this, &APWHallPawn::OnLook);
    Input->BindAction(LookStickAction, ETriggerEvent::Triggered, this, &APWHallPawn::OnLookStick);
    Input->BindActionInstanceLambda(SlowAction.Get(), ETriggerEvent::Triggered, [this](const FInputActionInstance&) { Now.bSlow = true; });
    const auto Press = [this, Input](const UInputAction* Action, TFunction<void()> Down) { Input->BindActionInstanceLambda(Action, ETriggerEvent::Started, [Down](const FInputActionInstance&) { Down(); }); };
    const auto Release = [this, Input](const UInputAction* Action, bool& bDown)
    {
        bool* const Held = &bDown; // a member of this pawn, which owns the bindings
        Input->BindActionInstanceLambda(Action, ETriggerEvent::Completed, [Held](const FInputActionInstance&) { *Held = false; });
        Input->BindActionInstanceLambda(Action, ETriggerEvent::Canceled, [Held](const FInputActionInstance&) { *Held = false; });
    };
    Press(AttackAction, [this]() { bAttackDown = Now.bAttack = Now.bAttackStarted = true; });
    Press(GuardAction, [this]() { bGuardDown = Now.bGuard = true; });
    Press(DodgeAction, [this]() { bDodgeDown = Now.bDodge = true; });
    Press(ToolAction, [this]() { Now.bTool = true; });
    Press(LockAction, [this]() { Now.bLock = true; });
    Press(CameraAction, [this]() { Now.bCamera = true; });
    Release(AttackAction, bAttackDown);
    Release(GuardAction, bGuardDown);
    Release(DodgeAction, bDodgeDown);
    AddContext();
}

void APWHallPawn::OnMove(const FInputActionValue& Value)
{
    Now.Move = Value.Get<FVector2D>();
}

void APWHallPawn::OnLook(const FInputActionValue& Value)
{
    if (!bBlocked)
    {
        const FVector2D Counts = Value.Get<FVector2D>();
        SetView(ViewYaw + static_cast<float>(Counts.X) * MouseDegrees * Sensitivity, ViewPitch + static_cast<float>(Counts.Y) * MouseDegrees * Sensitivity);
    }
}

float APWHallPawn::DegreesPerMouseCount() const
{
    const APlayerController* Player = Cast<APlayerController>(GetController());
    if (Player == nullptr || Player->PlayerInput == nullptr)
    {
        return MouseDegrees * Sensitivity;
    }
    const UInputSettings* Settings = GetDefault<UInputSettings>();
    const float View = Settings->bEnableFOVScaling && Player->PlayerCameraManager ? Settings->FOVScale * Player->PlayerCameraManager->GetFOVAngle() : 1.0f;
    return FMath::Max(MouseDegrees * Sensitivity * Player->PlayerInput->GetMouseSensitivityX() * View, 0.001f);
}

void APWHallPawn::OnLookStick(const FInputActionValue& Value)
{
    if (!bBlocked)
    {
        const FVector2D Stick = Value.Get<FVector2D>();
        const float Step = StickDegrees * (GetWorld() != nullptr ? FMath::Min(GetWorld()->GetDeltaSeconds(), 0.1f) : 0.0f);
        SetView(ViewYaw + static_cast<float>(Stick.X) * Step, ViewPitch + static_cast<float>(Stick.Y) * Step * 0.6f);
    }
}

FPWHallPresses APWHallPawn::TakePresses()
{
    FPWHallPresses Out = Now;
    Now = FPWHallPresses();
    if (bBlocked)
    {
        return FPWHallPresses();
    }
    Out.Move = Out.Move.GetClampedToMaxSize(1.0);
    Out.bAttack |= bAttackDown;
    Out.bGuard |= bGuardDown;
    Out.bDodge |= bDodgeDown;
    return Out;
}

void APWHallPawn::SetPlayBlocked(const bool bInBlocked)
{
    bBlocked = bInBlocked;
    Now = FPWHallPresses();
    bAttackDown = bGuardDown = bDodgeDown = false; // what was held when the menu came up must be pressed again
}

void APWHallPawn::SetView(const float Yaw, const float Pitch)
{
    ViewYaw = FRotator3f::NormalizeAxis(Yaw);
    ViewPitch = FMath::Clamp(Pitch, -75.0f, 70.0f);
}

void APWHallPawn::PullView(const float Yaw, const float Pitch, const float Rate, const float DeltaSeconds)
{
    const float Share = 1.0f - FMath::Exp(-Rate * DeltaSeconds);
    SetView(ViewYaw + FMath::FindDeltaAngleDegrees(ViewYaw, Yaw) * Share, FMath::Lerp(ViewPitch, Pitch, Share));
}

void APWHallPawn::Kick(const FRotator& Degrees, const FVector& Cm)
{
    if (!UPerfectWorldPresentationSettings::Get().IsReducedMotion())
    {
        KickTurnSpeed += FVector(Degrees.Pitch, Degrees.Yaw, Degrees.Roll) * 24.0;
        KickCmSpeed += Cm * 24.0;
    }
}

void APWHallPawn::Shake(const float Amount)
{
    if (!UPerfectWorldPresentationSettings::Get().IsReducedMotion())
    {
        Trauma = FMath::Clamp(Trauma + Amount, 0.0f, 1.0f);
    }
}

void APWHallPawn::Zoom(const float Degrees)
{
    if (!UPerfectWorldPresentationSettings::Get().IsReducedMotion())
    {
        ZoomNow = Degrees;
    }
}

FVector APWHallPawn::CameraLocation() const
{
    return Camera != nullptr ? Camera->GetComponentLocation() : GetActorLocation();
}

void APWHallPawn::PlaceCamera(const FVector& Eye, const float Roll, const float DeltaSeconds)
{
    const bool bStill = UPerfectWorldPresentationSettings::Get().IsReducedMotion();
    if (bStill)
    {
        Trauma = ZoomNow = 0.0f;
        KickTurn = KickTurnSpeed = KickCm = KickCmSpeed = FVector::ZeroVector;
    }
    for (float Left = FMath::Min(DeltaSeconds, 0.1f); Left > 0.0f; Left -= 0.008f)
    {
        const float Step = FMath::Min(Left, 0.008f);
        KickTurnSpeed += (KickTurn * -330.0 - KickTurnSpeed * 25.0) * Step;
        KickTurn += KickTurnSpeed * Step;
        KickCmSpeed += (KickCm * -330.0 - KickCmSpeed * 25.0) * Step;
        KickCm += KickCmSpeed * Step;
    }
    Trauma = FMath::Max(0.0f, Trauma - 1.9f * DeltaSeconds);
    ZoomNow *= FMath::Exp(-8.0f * DeltaSeconds);
    ShakeClock += DeltaSeconds * 21.0f;
    const float Strength = Trauma * Trauma;
    const FVector Noise(FMath::PerlinNoise1D(ShakeClock), FMath::PerlinNoise1D(ShakeClock + 37.3f), FMath::PerlinNoise1D(ShakeClock + 91.7f));
    const FRotator Look(ViewPitch + KickTurn.X + Noise.X * 2.6 * Strength, ViewYaw + KickTurn.Y + Noise.Y * 2.0 * Strength, (bStill ? 0.0 : Roll + KickTurn.Z) + Noise.Z * 2.2 * Strength);
    FVector At = Eye + FRotator(0.0, ViewYaw, 0.0).RotateVector(KickCm + Noise * 3.0 * Strength);

    Behind = FMath::FInterpTo(Behind, bFirstPerson ? 0.0f : 1.0f, DeltaSeconds, bStill ? 100.0f : 11.0f);
    if (Behind > 0.01f)
    {
        const FRotator Aim(ViewPitch, ViewYaw, 0.0);
        const FVector Pivot = At + FVector(0.0, 0.0, 14.0);
        FVector Want = At + (FVector(0.0, 0.0, 26.0) + Aim.RotateVector(FVector(-275.0, 48.0, 0.0))) * Behind;
        // It stays in the room: shortened toward the head until it is clear of walls, floor and ceiling.
        double Share = 1.0;
        const FVector Way = Want - Pivot;
        const auto Fit = [&Share](const double From, const double Along, const double Low, const double High)
        {
            if (Along > UE_SMALL_NUMBER) Share = FMath::Min(Share, FMath::Max(0.0, (High - From) / Along));
            if (Along < -UE_SMALL_NUMBER) Share = FMath::Min(Share, FMath::Max(0.0, (Low - From) / Along));
        };
        Fit(Pivot.X, Way.X, -PWHall::RoomHalfX + 16.0, PWHall::RoomHalfX - 16.0);
        Fit(Pivot.Y, Way.Y, -PWHall::RoomHalfY + 16.0, PWHall::RoomHalfY - 16.0);
        Fit(Pivot.Z, Way.Z, 14.0, PWHall::RoomHeight - 50.0);
        At = Pivot + Way * Share;
    }
    SetActorLocation(FVector(Eye.X, Eye.Y, 0.0));
    Camera->SetWorldLocationAndRotation(At, Look);
    Camera->SetFieldOfView(FMath::Lerp(88.0f, 78.0f, Behind) + ZoomNow);
    if (AController* Mind = GetController())
    {
        Mind->SetControlRotation(FRotator(ViewPitch, ViewYaw, 0.0));
    }
}
