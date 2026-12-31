#pragma once

#include "CoreMinimal.h"
#include "GameFramework/Actor.h"
#include "PerfectWorldHomeDressing.generated.h"

class UPointLightComponent;
class UPostProcessComponent;
class URectLightComponent;
class USpotLightComponent;
class UStaticMeshComponent;

/**
 * What the two opening homes show beyond their layout (PerfectWorldLaneHomeDress.h): the pieces with no box of their own, the turning
 * fan blades, the morning light that comes back from the houses across the court, and how strong the ceiling lamps are by day and by
 * night. A picture only: no collision, no tick of any rule, nothing saved.
 */
UCLASS(NotPlaceable, Transient)
class APWHomeDressing : public AActor
{
    GENERATED_BODY()

public:
    APWHomeDressing();

    /** Once, after the lane and its room lights are spawned. */
    void Build();
    virtual void Tick(float DeltaSeconds) override;

    /** 0 at night, 1 in full day: how far the daylight has taken over from the lamps. */
    static double DayShare(double SunElevation);

    int32 NumFans() const { return Blades.Num(); }
    int32 NumLamps() const { return Lamps.Num(); }

private:
    void Light(double SunElevation);
    /** 1 inside either home, falling to 0 within half a metre of its walls. */
    static float IndoorShare(const FVector& Eye);

    UPROPERTY(Transient)
    TArray<TObjectPtr<UStaticMeshComponent>> Blades;
    UPROPERTY(Transient)
    TArray<TObjectPtr<UPointLightComponent>> Lamps;
    UPROPERTY(Transient)
    TArray<TObjectPtr<USpotLightComponent>> WindowSun;
    UPROPERTY(Transient)
    TArray<TObjectPtr<UPointLightComponent>> WallLamps;
    /** The sky that a window lets in: a broad soft light standing in each opening. */
    UPROPERTY(Transient)
    TArray<TObjectPtr<URectLightComponent>> WindowSky;
    /** The eye indoors: steadier exposure and the sky's light gathered from the walls. Fades in at the homes' walls. */
    UPROPERTY(Transient)
    TObjectPtr<UPostProcessComponent> Indoors;
    TArray<float> LampLumens;
    TArray<float> LampByDay; // the share of its light that each lamp keeps in full day
    double ShownElevation = -1000.0;
};
