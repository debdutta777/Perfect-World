#pragma once

#include "CoreMinimal.h"
#include "Subsystems/WorldSubsystem.h"
#include "PerfectWorldSky.generated.h"

class ADirectionalLight;
class AExponentialHeightFog;
class APostProcessVolume;
class ASkyAtmosphere;
class ASkyLight;
class UCurveFloat;
class UMaterialParameterCollection;

namespace PWSky
{
/** Where the sun stands. Azimuth is measured clockwise from north, as on a map; both values are in degrees. */
struct FSunPosition
{
    double Elevation = 0.0;
    double Azimuth = 0.0;
};

/** The sun over Kolkata (22.57 N, Indian Standard Time) on a day of the year (1..366) at a minute of the day (0..1439). */
FSunPosition SunOverKolkata(int32 DayOfYear, double MinuteOfDay);

/** The way sunlight travels in the game's world, where east is +X and south is +Y (see CityFrame.h). */
FVector LightDirection(const FSunPosition& Sun);

/** How the camera's exposure is held, in EV100: a night street stays dark and a room at noon stays readable. */
struct FExposureRange
{
    float Min = 0.0f;
    float Max = 0.0f;
};
FExposureRange ExposureFor(double SunElevation);
} // namespace PWSky

/**
 * Everything that lights the outdoors: sun, moonlight, sky, cloud, haze and the camera's exposure. It reads the life's clock and never
 * writes it, so nothing here can change a save. Before a life has started (the title view) it holds the opening morning.
 */
UCLASS()
class UPWSkySubsystem : public UTickableWorldSubsystem
{
    GENERATED_BODY()

public:
    /** Spawns the lights once. Safe to call again. */
    void Build();

    virtual bool DoesSupportWorldType(const EWorldType::Type WorldType) const override;
    virtual void Tick(float DeltaTime) override;
    /** The elevation the lights were last set for, in degrees: what a lamp that follows the day asks. */
    double GetSunElevation() const { return ElevationShown; }
    virtual TStatId GetStatId() const override
    {
        RETURN_QUICK_DECLARE_CYCLE_STAT(UPWSkySubsystem, STATGROUP_Tickables);
    }

private:
    void Apply(int32 DayOfYear, double Minute, bool bJump);
    /** What the open city (-PWCity) needs beyond the lane: milky humid air to the horizon, less burnt noon, a slightly warm picture. */
    void DressForCity();

    UPROPERTY(Transient)
    TObjectPtr<ADirectionalLight> Sun;
    UPROPERTY(Transient)
    TObjectPtr<ADirectionalLight> Moon;
    UPROPERTY(Transient)
    TObjectPtr<ASkyLight> Sky;
    UPROPERTY(Transient)
    TObjectPtr<AExponentialHeightFog> Fog;
    UPROPERTY(Transient)
    TObjectPtr<APostProcessVolume> Grade;

    // Only with the city.
    UPROPERTY(Transient)
    TObjectPtr<ASkyAtmosphere> Air;
    UPROPERTY(Transient)
    TObjectPtr<UCurveFloat> ExposureBias;
    UPROPERTY(Transient)
    TObjectPtr<UMaterialParameterCollection> Weather;
    FVector SunShown = FVector::ZeroVector;

    double ElevationShown = 35.0; // the opening morning, until the first Apply
    double ShownMinute = -1.0; // continuous minutes since the campaign epoch, eased toward the clock
};
