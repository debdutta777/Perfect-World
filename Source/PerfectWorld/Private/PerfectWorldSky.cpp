#include "PerfectWorldSky.h"

#include "Camera/PlayerCameraManager.h"
#include "CityFrame.h"
#include "Components/DirectionalLightComponent.h"
#include "Components/ExponentialHeightFogComponent.h"
#include "Components/SkyAtmosphereComponent.h"
#include "Components/SkyLightComponent.h"
#include "Components/VolumetricCloudComponent.h"
#include "Curves/CurveFloat.h"
#include "Engine/DirectionalLight.h"
#include "Engine/ExponentialHeightFog.h"
#include "Engine/PostProcessVolume.h"
#include "Engine/SkyLight.h"
#include "Engine/World.h"
#include "GameFramework/PlayerController.h"
#include "GameClock.h"
#include "HAL/IConsoleManager.h"
#include "Materials/MaterialParameterCollection.h"
#include "Materials/MaterialParameterCollectionInstance.h"
#include "Misc/PackageName.h"
#include "PerfectWorldArt.h"
#include "PerfectWorldCitySubsystem.h"
#include "PerfectWorldLaneBlocks.h"
#include "PerfectWorldLaneLifeSubsystem.h"

namespace PWSky
{
namespace
{
constexpr double SkLatitude = 22.57;            // Kolkata, degrees north
constexpr double SkMinutesAheadOfZone = 23.4;   // it lies 5.85 degrees east of the meridian that Indian time is set by
constexpr float SkSunLux = 105000.0f;           // above the air; the atmosphere takes its share on the way down
constexpr float SkMoonLux = 0.6f;               // brighter than a real full moon, so a night walk stays readable
constexpr double SkSnapMinutes = 10.0;          // sleeping and time skips jump; anything smaller glides

/** Every turn of the sun makes all cached shadow pages of the city stale. In small steps most frames keep them. */
TAutoConsoleVariable<float> CVarSunStep(TEXT("pw.City.SunStepDegrees"), 0.25f, TEXT("With -PWCity: the sun turns when it is this far off, in degrees. 0 turns it every frame."));

float Smooth(double Low, double High, double Value)
{
    return static_cast<float>(FMath::SmoothStep(Low, High, Value));
}
} // namespace

FSunPosition SunOverKolkata(int32 DayOfYear, double MinuteOfDay)
{
    const double Year = UE_DOUBLE_TWO_PI * (DayOfYear - 81) / 365.0;
    const double EquationOfTime = 9.87 * FMath::Sin(2.0 * Year) - 7.53 * FMath::Cos(Year) - 1.5 * FMath::Sin(Year);
    const double SolarMinutes = MinuteOfDay + SkMinutesAheadOfZone + EquationOfTime;
    const double Hour = FMath::DegreesToRadians((SolarMinutes - 720.0) / 4.0);
    const double Declination = FMath::DegreesToRadians(23.45 * FMath::Sin(Year));
    const double Latitude = FMath::DegreesToRadians(SkLatitude);

    // Toward the sun, in east, north and up.
    const double East = -FMath::Cos(Declination) * FMath::Sin(Hour);
    const double North = FMath::Sin(Declination) * FMath::Cos(Latitude) - FMath::Cos(Declination) * FMath::Sin(Latitude) * FMath::Cos(Hour);
    const double Up = FMath::Sin(Declination) * FMath::Sin(Latitude) + FMath::Cos(Declination) * FMath::Cos(Latitude) * FMath::Cos(Hour);

    FSunPosition Sun;
    Sun.Elevation = FMath::RadiansToDegrees(FMath::Asin(FMath::Clamp(Up, -1.0, 1.0)));
    Sun.Azimuth = FMath::Fmod(FMath::RadiansToDegrees(FMath::Atan2(East, North)) + 360.0, 360.0);
    return Sun;
}

FVector LightDirection(const FSunPosition& Sun)
{
    const double Elevation = FMath::DegreesToRadians(Sun.Elevation);
    const PerfectWorld::CityFrame::CityDirection Level = PerfectWorld::CityFrame::DirectionOfBearing(Sun.Azimuth);
    const FVector Toward(Level.X * FMath::Cos(Elevation), Level.Y * FMath::Cos(Elevation), FMath::Sin(Elevation));
    return -Toward;
}

FExposureRange ExposureFor(double SunElevation)
{
    const float Day = Smooth(-8.0, 12.0, SunElevation);
    FExposureRange Range;
    Range.Min = FMath::Lerp(1.5f, 7.0f, Day);
    Range.Max = FMath::Lerp(6.0f, 14.5f, Day);
    return Range;
}
} // namespace PWSky

bool UPWSkySubsystem::DoesSupportWorldType(const EWorldType::Type WorldType) const
{
    return WorldType == EWorldType::Game || WorldType == EWorldType::PIE;
}

void UPWSkySubsystem::Build()
{
    UWorld* World = GetWorld();
    if (World == nullptr || Sun != nullptr)
    {
        return;
    }

    Air = World->SpawnActor<ASkyAtmosphere>();
    World->SpawnActor<AVolumetricCloud>();

    Sun = World->SpawnActor<ADirectionalLight>();
    if (UDirectionalLightComponent* Light = Sun ? Cast<UDirectionalLightComponent>(Sun->GetLightComponent()) : nullptr)
    {
        Light->SetMobility(EComponentMobility::Movable);
        Light->SetAtmosphereSunLight(true);
        Light->SetAtmosphereSunLightIndex(0);
        Light->SetIntensity(PWSky::SkSunLux);
        Light->SetLightSourceAngle(0.75f); // a little wider than the real sun: humid air softens shadow edges
        Light->SetVolumetricScatteringIntensity(1.0f);
    }

    Moon = World->SpawnActor<ADirectionalLight>();
    if (UDirectionalLightComponent* Light = Moon ? Cast<UDirectionalLightComponent>(Moon->GetLightComponent()) : nullptr)
    {
        Light->SetMobility(EComponentMobility::Movable);
        Light->SetAtmosphereSunLight(true);
        Light->SetAtmosphereSunLightIndex(1);
        Light->SetLightColor(FLinearColor(0.62f, 0.74f, 1.0f));
        Light->SetIntensity(0.0f);
        Moon->SetActorRotation(FRotator(-48.0, 205.0, 0.0));
    }

    Sky = World->SpawnActor<ASkyLight>();
    if (USkyLightComponent* Light = Sky ? Sky->GetLightComponent() : nullptr)
    {
        Light->SetMobility(EComponentMobility::Movable);
        Light->bRealTimeCapture = true;
        Light->MarkRenderStateDirty();
        Light->RecaptureSky();
    }

    // Kolkata's air is humid: the far end of the lane should lose some contrast, and lamps should have a little glow round them.
    Fog = World->SpawnActor<AExponentialHeightFog>(FVector(0.0, 0.0, PWLane::GroundZ), FRotator::ZeroRotator);
    if (UExponentialHeightFogComponent* Haze = Fog ? Fog->GetComponent() : nullptr)
    {
        Haze->SetFogDensity(0.010f);
        Haze->SetFogHeightFalloff(0.12f);
        Haze->SetStartDistance(300.0f);
        Haze->SetFogMaxOpacity(0.9f);
        Haze->SetVolumetricFog(true);
        Haze->SetVolumetricFogDistance(9000.0f);
        Haze->SetVolumetricFogScatteringDistribution(0.45f);
    }

    Grade = World->SpawnActor<APostProcessVolume>();
    if (Grade != nullptr)
    {
        Grade->bUnbound = true;
        FPostProcessSettings& Look = Grade->Settings;
        Look.bOverride_AutoExposureMethod = true;
        Look.AutoExposureMethod = AEM_Histogram;
        Look.bOverride_AutoExposureSpeedUp = true;
        Look.AutoExposureSpeedUp = 3.0f;
        Look.bOverride_AutoExposureSpeedDown = true;
        Look.AutoExposureSpeedDown = 1.6f;
        Look.bOverride_AutoExposureMinBrightness = true;
        Look.bOverride_AutoExposureMaxBrightness = true;
        // Keeps a bright doorway and a shaded room readable in the same picture, as the eye does.
        Look.bOverride_LocalExposureHighlightContrastScale = true;
        Look.LocalExposureHighlightContrastScale = 0.75f;
        Look.bOverride_LocalExposureShadowContrastScale = true;
        Look.LocalExposureShadowContrastScale = 0.80f;
        Look.bOverride_BloomIntensity = true;
        Look.BloomIntensity = 0.30f;
        Look.bOverride_VignetteIntensity = true;
        Look.VignetteIntensity = 0.18f;
        Look.bOverride_MotionBlurAmount = true;
        Look.MotionBlurAmount = 0.0f; // comfort first; a setting can add it later
    }

    if (PWCity::Enabled())
    {
        DressForCity();
    }
    Tick(0.0f);
}

void UPWSkySubsystem::DressForCity()
{
    if (USkyAtmosphereComponent* const Sheet = Air ? Air->GetComponent() : nullptr)
    {
        // Dust and moisture: two and a half times the clean default, so the horizon is pale grey and not blue.
        Sheet->SetMieScatteringScale(0.010f);
        Sheet->SetMieScattering(FLinearColor(1.0f, 0.97f, 0.92f));
        Sheet->SetMieAbsorptionScale(0.0014f);
        Sheet->SetOtherAbsorptionScale(0.0007f); // ozone paints the evening violet; over a dusty plain it is ochre and grey
    }
    if (UExponentialHeightFogComponent* const Haze = Fog ? Fog->GetComponent() : nullptr)
    {
        Haze->SetFogMaxOpacity(1.0f); // the edge of the map must be able to vanish
        Haze->SetVolumetricFogDistance(15000.0f);
        Haze->SetSkyAtmosphereAmbientContributionColorScale(FLinearColor(1.0f, 0.97f, 0.92f));
    }
    if (Grade != nullptr)
    {
        // Pale walls and dust fill the picture, and the meter would call them grey: hold sunlit scenes darker. Lamps mislead it the other way at night.
        ExposureBias = NewObject<UCurveFloat>(this, NAME_None, RF_Transient);
        for (const FVector2f& Key : {FVector2f(2.0f, 0.5f), FVector2f(5.0f, 0.35f), FVector2f(8.0f, 0.0f), FVector2f(11.0f, -0.35f), FVector2f(13.0f, -0.65f), FVector2f(15.0f, -0.65f)})
        {
            ExposureBias->FloatCurve.AddKey(Key.X, Key.Y);
        }
        FPostProcessSettings& Look = Grade->Settings;
        Look.bOverride_AutoExposureBiasCurve = true;
        Look.AutoExposureBiasCurve = ExposureBias;
        Look.bOverride_WhiteTemp = true;
        Look.WhiteTemp = 6750.0f;
        Look.bOverride_ColorSaturation = true;
        Look.ColorSaturation = FVector4(0.94, 0.94, 0.94, 1.0);
        Look.bOverride_ColorContrast = true;
        Look.ColorContrast = FVector4(1.04, 1.04, 1.04, 1.0);
    }
    const TCHAR* const Package = TEXT("/Game/PW/Materials/MPC_PW_Weather");
    if (PWArt::Enabled() && FPackageName::DoesPackageExist(Package))
    {
        Weather = LoadObject<UMaterialParameterCollection>(nullptr, TEXT("/Game/PW/Materials/MPC_PW_Weather.MPC_PW_Weather"), nullptr, LOAD_NoWarn | LOAD_Quiet);
    }
}

void UPWSkySubsystem::Tick(float DeltaTime)
{
    Super::Tick(DeltaTime);
    if (Sun == nullptr)
    {
        return;
    }
    const UPWLaneLifeSubsystem* Life = UPWLaneLifeSubsystem::Get(this);
    if (Life == nullptr)
    {
        return;
    }
    const PerfectWorld::GameInstant Now = Life->GetNow();
    const PerfectWorld::CalendarTime Date = PerfectWorld::GameClock::ToCalendar(Now);
    const double Target = static_cast<double>(Now);

    // The clock moves in whole minutes. Glide between them, but follow a time skip at once and let the eye readapt instantly.
    const bool bJump = ShownMinute < 0.0 || FMath::Abs(Target - ShownMinute) > PWSky::SkSnapMinutes;
    const double Before = ShownMinute;
    ShownMinute = bJump ? Target : FMath::FInterpTo(ShownMinute, Target, DeltaTime, 1.5f);
    if (!bJump && FMath::IsNearlyEqual(Before, ShownMinute, 1.0e-4))
    {
        return;
    }
    if (bJump)
    {
        if (const APlayerController* Player = GetWorld()->GetFirstPlayerController(); Player != nullptr && Player->PlayerCameraManager != nullptr)
        {
            Player->PlayerCameraManager->SetGameCameraCutThisFrame();
        }
    }

    static constexpr int32 DaysBefore[] = {0, 31, 59, 90, 120, 151, 181, 212, 243, 273, 304, 334};
    const int32 DayOfYear = DaysBefore[FMath::Clamp(Date.Month - 1, 0, 11)] + Date.Day;
    Apply(DayOfYear, Date.Hour * 60.0 + Date.Minute + (ShownMinute - Target), bJump);
}

void UPWSkySubsystem::Apply(int32 DayOfYear, double Minute, const bool bJump)
{
    const PWSky::FSunPosition Position = PWSky::SunOverKolkata(DayOfYear, Minute);
    const float Night = 1.0f - PWSky::Smooth(-9.0, 0.0, Position.Elevation);
    LampLight = 1.0f - PWSky::Smooth(-3.0, 1.0, Position.Elevation);

    const FVector Travel = PWSky::LightDirection(Position);
    const double Step = PWCity::Enabled() && !bJump ? static_cast<double>(PWSky::CVarSunStep.GetValueOnGameThread()) : 0.0;
    if (Step <= 0.0 || FVector::DotProduct(Travel, SunShown) < FMath::Cos(FMath::DegreesToRadians(Step)))
    {
        SunShown = Travel;
        Sun->SetActorRotation(Travel.Rotation());
    }
    if (Weather != nullptr)
    {
        // The facade material lights its rooms and shuts its shops by the clock: 0 is midnight, 0.5 noon.
        if (UMaterialParameterCollectionInstance* const Values = GetWorld()->GetParameterCollectionInstance(Weather))
        {
            Values->SetScalarParameterValue(TEXT("TimeOfDay"), static_cast<float>(FMath::Frac(Minute / 1440.0 + 1.0)));
        }
    }
    if (ULightComponent* Light = Sun->GetLightComponent())
    {
        const bool bUp = Position.Elevation > -7.0;
        Light->SetVisibility(bUp);
        Light->SetCastShadows(Position.Elevation > -1.0);
    }
    if (ULightComponent* Light = Moon ? Moon->GetLightComponent() : nullptr)
    {
        Light->SetVisibility(Night > 0.02f);
        Light->SetIntensity(PWSky::SkMoonLux * Night);
    }
    if (USkyLightComponent* const Light = Sky && PWCity::Enabled() ? Sky->GetLightComponent() : nullptr)
    {
        Light->SetIntensity(FMath::Lerp(1.0f, 6.0f, Night)); // the lamps of a great town, thrown back by the haze above it
    }
    if (UExponentialHeightFogComponent* Haze = Fog ? Fog->GetComponent() : nullptr)
    {
        if (PWCity::Enabled())
        {
            // Light that dust and moisture scatter towards the eye, in candela a square metre. Without it the far end of the city and the
            // horizon sink into dark blue instead of pale haze; at night it is the glow of the town.
            struct FHazeKey
            {
                double Elevation;
                FLinearColor Light;
            };
            static const FHazeKey Keys[] = {{-9.0, FLinearColor(0.10f, 0.085f, 0.075f)}, {-4.0, FLinearColor(3.0f, 2.8f, 3.4f)},     {0.0, FLinearColor(95.0f, 68.0f, 58.0f)},
                                            {6.0, FLinearColor(900.0f, 720.0f, 580.0f)}, {20.0, FLinearColor(2500.0f, 2480.0f, 2420.0f)}, {50.0, FLinearColor(3900.0f, 4100.0f, 4300.0f)}};
            FLinearColor Glow = Keys[0].Light;
            for (int32 I = 1; I < static_cast<int32>(UE_ARRAY_COUNT(Keys)); ++I)
            {
                const float Part = static_cast<float>(FMath::Clamp((Position.Elevation - Keys[I - 1].Elevation) / (Keys[I].Elevation - Keys[I - 1].Elevation), 0.0, 1.0));
                const auto Mix = [Part](const float A, const float B) { return A * FMath::Pow(B / A, Part); }; // light grows by factors, not by steps
                Glow = Part > 0.0f ? FLinearColor(Mix(Keys[I - 1].Light.R, Keys[I].Light.R), Mix(Keys[I - 1].Light.G, Keys[I].Light.G), Mix(Keys[I - 1].Light.B, Keys[I].Light.B)) : Glow;
            }
            Haze->SetFogInscatteringColor(Glow);
        }
        // Thicker in the cool of morning and evening, thinner at midday.
        Haze->SetFogDensity(FMath::Lerp(0.016f, 0.008f, PWSky::Smooth(4.0, 45.0, Position.Elevation)));
    }
    if (Grade != nullptr)
    {
        const PWSky::FExposureRange Range = PWSky::ExposureFor(Position.Elevation);
        Grade->Settings.AutoExposureMinBrightness = Range.Min;
        Grade->Settings.AutoExposureMaxBrightness = Range.Max;
        if (PWCity::Enabled())
        {
            // The low sun over a dusty town is muted: the colours of the model atmosphere are too sweet round sunset.
            const double Low = PWSky::Smooth(-10.0, -4.0, Position.Elevation) * (1.0 - PWSky::Smooth(2.0, 12.0, Position.Elevation));
            const double Kept = FMath::Lerp(0.94, 0.70, Low);
            Grade->Settings.ColorSaturation = FVector4(Kept, Kept, Kept, 1.0);
        }
    }
}
