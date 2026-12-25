#pragma once

#include "CoreMinimal.h"
#include "Subsystems/WorldSubsystem.h"
#include "PerfectWorldSky.generated.h"

class ADirectionalLight;
class AExponentialHeightFog;
class APostProcessVolume;
class ASkyLight;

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

/** The way sunlight travels in the game's world, where north is +Y and east is +X (see NeighbourhoodPlan). */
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
    virtual TStatId GetStatId() const override
    {
        RETURN_QUICK_DECLARE_CYCLE_STAT(UPWSkySubsystem, STATGROUP_Tickables);
    }

private:
    void Apply(int32 DayOfYear, double Minute);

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

    double ShownMinute = -1.0; // continuous minutes since the campaign epoch, eased toward the clock
};
