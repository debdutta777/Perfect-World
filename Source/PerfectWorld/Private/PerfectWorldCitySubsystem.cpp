#include "PerfectWorldCitySubsystem.h"

#include "Camera/PlayerCameraManager.h"
#include "Engine/Engine.h"
#include "Engine/GameViewportClient.h"
#include "Engine/World.h"
#include "GameFramework/Character.h"
#include "GameFramework/CharacterMovementComponent.h"
#include "GameFramework/PlayerController.h"
#include "HAL/IConsoleManager.h"
#include "Misc/CommandLine.h"
#include "Misc/Parse.h"
#include "Styling/CoreStyle.h"
#include "Widgets/Layout/SBox.h"
#include "Widgets/Text/STextBlock.h"

DEFINE_LOG_CATEGORY_STATIC(LogPWCityWorld, Log, All);

namespace
{
constexpr int32 CyCreditZOrder = 130;      // above the front end (100), the world map (105) and conversations (110)
constexpr float CyCheckSeconds = 0.2f;     // how often the ground under the player is looked up
constexpr double CyWetCm = 10.0;           // feet this far above the water count as in it
constexpr double CyBelowGroundCm = 120.0;  // feet this far below the ground sheet: the collision failed
constexpr double CyOnDeckCm = 150.0;       // feet this far above a river bed: on a bridge
} // namespace

namespace PWCity
{
bool Enabled()
{
    static const bool bOn = FParse::Param(FCommandLine::Get(), TEXT("PWCity"));
    return bOn;
}

FBox2D ParcelBounds()
{
    const PerfectWorld::CityTileParcel Parcel = PerfectWorld::NabaparaParcel();
    return FBox2D(FVector2D(Parcel.X0, Parcel.Y0), FVector2D(Parcel.X1, Parcel.Y1));
}

FVector ExitPoint()
{
    const PerfectWorld::CityTileParcel Parcel = PerfectWorld::NabaparaParcel();
    return FVector(Parcel.Exit.X, Parcel.Exit.Y, 0.0);
}

double ExitWidth()
{
    const PerfectWorld::CityTileParcel Parcel = PerfectWorld::NabaparaParcel();
    return Parcel.ExitWidthCm + 2.0 * Parcel.ExitFootpathCm;
}

FBox ClipToParcel(const FBox& Box)
{
    const FBox2D Parcel = ParcelBounds();
    return FBox(FVector(FMath::Max(Box.Min.X, Parcel.Min.X), FMath::Max(Box.Min.Y, Parcel.Min.Y), Box.Min.Z),
                FVector(FMath::Min(Box.Max.X, Parcel.Max.X), FMath::Min(Box.Max.Y, Parcel.Max.Y), Box.Max.Z));
}

bool LeavesParcel(const double X0, const double Y0, const double X1, const double Y1)
{
    const FBox2D Parcel = ParcelBounds();
    return FMath::Min(X0, X1) < Parcel.Min.X || FMath::Max(X0, X1) > Parcel.Max.X || FMath::Min(Y0, Y1) < Parcel.Min.Y || FMath::Max(Y0, Y1) > Parcel.Max.Y;
}
} // namespace PWCity

UPWCitySubsystem* UPWCitySubsystem::Get(const UObject* WorldContext)
{
    const UWorld* const World = WorldContext != nullptr ? WorldContext->GetWorld() : nullptr;
    return World != nullptr ? World->GetSubsystem<UPWCitySubsystem>() : nullptr;
}

bool UPWCitySubsystem::ShouldCreateSubsystem(UObject* Outer) const
{
    const UWorld* const World = Cast<UWorld>(Outer);
    return Super::ShouldCreateSubsystem(Outer) && World != nullptr && World->IsGameWorld();
}

void UPWCitySubsystem::StartCity()
{
    if (PWCity::Enabled())
    {
        StartWith(PWCity::PlaySettings());
        if (Streamer.IsValid())
        {
            TuneRenderer();
        }
    }
}

void UPWCitySubsystem::StartWith(const PWCity::FStreamerSettings& Settings)
{
    UWorld* const World = GetWorld();
    if (World == nullptr || Streamer.IsValid())
    {
        return;
    }
    Streamer = MakeUnique<PWCity::FCityStreamer>(*World, Settings);
    if (!Streamer->HasTiles())
    {
        UE_LOG(LogPWCityWorld, Error, TEXT("City: -PWCity is on but %s holds no map tile; the lane stays alone."), *Settings.TileFolder);
        Streamer.Reset();
        return;
    }
    Viewer = Feet = PWCity::ExitPoint(); // until a player exists, prepare the way out
}

void UPWCitySubsystem::Deinitialize()
{
    HideCredit();
    RestoreRenderer();
    Streamer.Reset(); // waits for the worker
    Super::Deinitialize();
}

void UPWCitySubsystem::TuneRenderer()
{
    const auto Set = [this](const TCHAR* Name, const TCHAR* Value)
    {
        IConsoleVariable* const Variable = IConsoleManager::Get().FindConsoleVariable(Name);
        if (Variable == nullptr)
        {
            UE_LOG(LogPWCityWorld, Warning, TEXT("City: this engine has no %s."), Name);
            return;
        }
        Tuned.Emplace(Name, Variable->GetString());
        Variable->Set(Value, ECVF_SetByCode);
        if (Variable->GetString() != Value && FCString::Atof(*Variable->GetString()) != FCString::Atof(Value))
        {
            UE_LOG(LogPWCityWorld, Display, TEXT("City: %s stays %s, set elsewhere with a higher priority."), Name, *Variable->GetString());
        }
    };
    // Sun shadows reach 2.6 km instead of 42. Every block is drawn once more for each ring it touches, and the haze has closed by then:
    // the outer four rings only filled the queue of large shadow jobs.
    Set(TEXT("r.Shadow.Virtual.Clipmap.LastLevel"), TEXT("18"));
#if !UE_BUILD_SHIPPING
    // For the next measurement: show the engine's warnings that Config/Windows/WindowsEngine.ini keeps off the player's screen.
    if (FParse::Param(FCommandLine::Get(), TEXT("PWScreenWarnings")) && GEngine != nullptr)
    {
        GEngine->bSuppressMapWarnings = false;
        Set(TEXT("r.Shadow.Virtual.AllowScreenOverflowMessages"), TEXT("1"));
    }
#endif
}

void UPWCitySubsystem::RestoreRenderer()
{
    for (const TPair<FString, FString>& Old : Tuned)
    {
        if (IConsoleVariable* const Variable = IConsoleManager::Get().FindConsoleVariable(*Old.Key))
        {
            Variable->Set(*Old.Value, ECVF_SetByCode);
        }
    }
    Tuned.Reset();
}

void UPWCitySubsystem::Tick(const float DeltaTime)
{
    Super::Tick(DeltaTime);
    if (!Streamer.IsValid())
    {
        return;
    }
    ShowCredit();
    const APlayerController* const Controller = GetWorld()->GetFirstPlayerController();
    APawn* const Pawn = Controller != nullptr ? Controller->GetPawn() : nullptr;
    if (Pawn != nullptr)
    {
        Feet = Pawn->GetActorLocation() - FVector(0.0, 0.0, Pawn->GetSimpleCollisionHalfHeight());
        Viewer = Controller->PlayerCameraManager != nullptr ? Controller->PlayerCameraManager->GetCameraLocation() : Feet;
        GuardPlayer(*Pawn, DeltaTime);
    }
    Streamer->Tick(Viewer, Feet);
}

void UPWCitySubsystem::BringBack(APawn& Pawn, const TCHAR* Why)
{
    if (!bHasDry)
    {
        return;
    }
    UE_LOG(LogPWCityWorld, Display, TEXT("City: the player %s at (%.0f, %.0f, %.0f) and is brought back to (%.0f, %.0f, %.0f)."), Why, Feet.X, Feet.Y, Feet.Z,
           LastDry.X, LastDry.Y, LastDry.Z);
    ++Rescues;
    if (UPawnMovementComponent* const Movement = Pawn.GetMovementComponent())
    {
        Movement->StopMovementImmediately();
    }
    Pawn.TeleportTo(LastDry, Pawn.GetActorRotation());
}

void UPWCitySubsystem::GuardPlayer(APawn& Pawn, const float DeltaTime)
{
    const FVector At = Pawn.GetActorLocation();
    const ACharacter* const Body = Cast<ACharacter>(&Pawn);
    const bool bStanding = Body != nullptr && Body->GetCharacterMovement() != nullptr && Body->GetCharacterMovement()->IsMovingOnGround();
    if (PWCity::ParcelBounds().IsInside(FVector2D(At.X, At.Y)))
    {
        // The lane has its own ground, and the Awakening floor below it is nobody's river.
        if (bStanding)
        {
            LastDry = At;
            bHasDry = true;
        }
        return;
    }
    if (!Streamer->IsCellLive(At) && !Streamer->EnsureCollisionAt(At))
    {
        BringBack(Pawn, TEXT("left the mapped tiles"));
        return;
    }
    NextCheck -= DeltaTime;
    if (NextCheck > 0.0f)
    {
        return;
    }
    NextCheck = CyCheckSeconds;
    const PWCity::FSheetHit Ground = Streamer->GroundAt(At.X, At.Y);
    if (!Ground.bHit)
    {
        return;
    }
    if (Feet.Z < Ground.Z - CyBelowGroundCm)
    {
        ++FallThroughs;
        UE_LOG(LogPWCityWorld, Error, TEXT("City: the ground did not hold the player at (%.0f, %.0f): feet %.0f, ground %.0f."), At.X, At.Y, Feet.Z, Ground.Z);
        BringBack(Pawn, TEXT("fell through the ground"));
        return;
    }
    const bool bOverWater = Ground.Surface == PerfectWorld::CityTileSurface::WaterBank || Ground.Surface == PerfectWorld::CityTileSurface::WaterBed;
    if (bOverWater && Feet.Z < Ground.Z + CyOnDeckCm)
    {
        const PWCity::FSheetHit Water = Streamer->WaterAt(At.X, At.Y);
        if (Water.bHit && Feet.Z < Water.Z + CyWetCm)
        {
            BringBack(Pawn, TEXT("fell into the water"));
        }
        return; // the slope of a bank is no place to come back to
    }
    if (bStanding)
    {
        LastDry = At;
        bHasDry = true;
    }
}

void UPWCitySubsystem::ShowCredit()
{
    if (Credit.IsValid() || GEngine == nullptr || GEngine->GameViewport == nullptr || GetWorld()->GetGameViewport() != GEngine->GameViewport)
    {
        return;
    }
    const FString Words = UTF8_TO_TCHAR(std::string(PerfectWorld::CityMapCredit).c_str());
    SAssignNew(Credit, SBox)
        .HAlign(HAlign_Right)
        .VAlign(VAlign_Bottom)
        .Padding(FMargin(0.0f, 0.0f, 12.0f, 6.0f))
        .Visibility(EVisibility::HitTestInvisible)
        [
            SNew(STextBlock)
                .Text(FText::FromString(Words))
                .Font(FCoreStyle::GetDefaultFontStyle("Regular", 10))
                .ColorAndOpacity(FLinearColor(1.0f, 1.0f, 1.0f, 0.9f))
                .ShadowOffset(FVector2D(1.0, 1.0))
                .ShadowColorAndOpacity(FLinearColor(0.0f, 0.0f, 0.0f, 0.9f))
        ];
    GEngine->GameViewport->AddViewportWidgetContent(Credit.ToSharedRef(), CyCreditZOrder);
}

void UPWCitySubsystem::HideCredit()
{
    if (Credit.IsValid() && GEngine != nullptr && GEngine->GameViewport != nullptr)
    {
        GEngine->GameViewport->RemoveViewportWidgetContent(Credit.ToSharedRef());
    }
    Credit.Reset();
}
