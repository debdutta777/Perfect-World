#pragma once

#include "CoreMinimal.h"
#include "PerfectWorldCityLook.h"
#include "PerfectWorldCityMirror.h"
#include "PerfectWorldCityParticles.h"
#include "Subsystems/WorldSubsystem.h"
#include "PerfectWorldCityEffects.generated.h"

class ADirectionalLight;
class AExponentialHeightFog;
class APostProcessVolume;
class ASkyLight;
class ULocalLightComponent;
class UMaterialParameterCollection;
class UTextureCube;

/**
 * The owner's list of graphics effects in the open city (-PWCity), one switch, one level and one distance limit for each:
 *
 *   pw.Fx.Quality          0..3   the level of every effect that is left on -1. 2 is the normal game, 3 is for photo mode
 *   pw.Fx.<Effect>        -1..3   that effect alone: 0 is off
 *   pw.Fx.List                    writes every effect with its level and its reach to the log
 *
 * Everything here is picture only. It reads the clock, the camera and the comfort settings, and writes none of them.
 */
namespace PWCityFx
{
enum class EEffect : uint8
{
    HdriSky,      // light of a measured CC0 sky instead of the live capture
    Displacement, // real relief on kit pieces (Nanite) and deep joints in the paving near the camera
    ClearCoat,    // lacquer on vehicles, oiled wood and tower metal
    Mirror,       // one planar reflection
    Particles,    // rain, splashes, leaves, dust, mist, steam, motes
    LightShafts,  // sun and lamps in the lit air
    DepthOfField, // photo mode, conversations and close looks only
    MotionBlur,   // light, on moving things
    Grading,      // the looks of PWCityLook
    Lamps,        // real lights at street lamps and shop fronts
    Count
};
constexpr int32 EffectCount = static_cast<int32>(EEffect::Count);

const TCHAR* EffectName(EEffect Which);
/** 0..3 after the switches; what the player's comfort settings forbid is 0. */
int32 LevelOf(EEffect Which);
/** Metres; how far the effect reaches at a level. 0: no limit of its own. */
double ReachOf(EEffect Which, int32 Level);

/** What the sky does over the city. Decided by the date alone, so the same evening always has the same rain. */
struct FWeather
{
    float Rain = 0.0f;     // 0 none .. 1 a downpour
    float Wet = 0.0f;      // how wet the ground is; it dries for hours after the rain
    float Overcast = 0.0f;
};
FWeather WeatherAt(int32 DayOfYear, double Minute);

/** Light of the clear sky without the sun on level ground, in lux: what the measured skies are scaled to. */
double SkyLux(double SunElevation);

/** Blur by the camera's own turning speed, in degrees a second: none while one looks round slowly in first person. */
float MotionBlurFor(double TurnSpeed, bool bFirstPerson);

/** Pictures may hold another day and hour (pw.Fx.HoldDay, pw.Fx.HoldMinute); the life's clock is not touched. */
bool HeldMoment(int32& OutDayOfYear, double& OutMinute);
} // namespace PWCityFx

UCLASS()
class UPWCityEffects : public UTickableWorldSubsystem
{
    GENERATED_BODY()

public:
    static UPWCityEffects* Get(const UObject* WorldContext);

    virtual bool ShouldCreateSubsystem(UObject* Outer) const override;
    virtual void Initialize(FSubsystemCollectionBase& Collection) override;
    virtual void Deinitialize() override;
    virtual void Tick(float DeltaTime) override;
    virtual TStatId GetStatId() const override { RETURN_QUICK_DECLARE_CYCLE_STAT(UPWCityEffects, STATGROUP_Tickables); }

    /** The one call of the sky (PerfectWorldSky.cpp), after it has set its own values. */
    void AfterSky(int32 DayOfYear, double Minute, double SunElevation, double SunAzimuth, ADirectionalLight* Sun, ASkyLight* Sky, AExponentialHeightFog* Fog);

    /** A close look at something (an object in the hand, a talk): the rest goes soft. Null point ends it. */
    void SetCloseLook(TOptional<FVector> Point) { CloseLook = Point; }
    /** A Gate's slit: motes rise there. Violet is an untamed rift, teal a tamed one (RENEWED_CITY.md 2.1). */
    void SetGate(int32 Index, const FVector& Foot, double WidthCm, double HeightCm, bool bTamed);

    const PWCityLook::FLook& GetLook() const { return Look; }
    const PWCityFx::FWeather& GetWeather() const { return Weather; }
    FString Describe() const;

private:
    void AfterActors(UWorld* World, ELevelTick Type, float DeltaTime);
    void ApplySky();
    void ApplyHdri();
    void ApplyLens(const struct FMinimalViewInfo& View, float DeltaTime);
    void ApplyConsole();
    void RestoreConsole();
    void LookAround(const FVector& Viewer);
    void UpdateLamps(const FVector& Viewer);
    void UpdateParticles(const FVector& Viewer, const FRotator& Look);
    void WriteCollection(const FVector& Viewer);
    void SetConsole(const TCHAR* Name, const FString& Value);
    AActor* Root() const;

    struct FGate
    {
        FVector Foot = FVector::ZeroVector;
        double Width = 0.0, Height = 0.0;
        bool bTamed = false;
    };
    struct FLamp
    {
        TWeakObjectPtr<ULocalLightComponent> Light;
    };

    UPROPERTY(Transient)
    TObjectPtr<APostProcessVolume> Volume;
    UPROPERTY(Transient)
    TObjectPtr<ADirectionalLight> SunActor;
    UPROPERTY(Transient)
    TObjectPtr<ASkyLight> SkyActor;
    UPROPERTY(Transient)
    TObjectPtr<AExponentialHeightFog> FogActor;
    UPROPERTY(Transient)
    TObjectPtr<UMaterialParameterCollection> Shared;
    UPROPERTY(Transient)
    TObjectPtr<UMaterialParameterCollection> WeatherSet;
    UPROPERTY(Transient)
    TArray<TObjectPtr<UTextureCube>> Skies; // noon, low, dusk, night

    TUniquePtr<PWCityFx::FParticles> Particles;
    TUniquePtr<PWCityFx::FMirror> Mirror;
    PWCityLook::FLook Look;
    PWCityFx::FWeather Weather;
    TOptional<FVector> CloseLook;
    TArray<FGate> Gates;

    double SunElevation = 30.0;
    double SunAzimuth = 180.0;
    int32 Month = 6;
    bool bMorning = false;
    bool bHaveSky = false;
    bool bHdriOn = false;

    /** The air and the sun as the sky left them, for switching the looks off again. */
    struct FPlainAir
    {
        float Density = 0.0f, Falloff = 0.0f, Metres = 0.0f, Sun = 0.0f, Sky = 1.0f, SunAngle = 0.0f;
        FColor Albedo = FColor::White;
        FLinearColor Haze = FLinearColor::Black;
        bool bKnown = false;
    } Plain;
    bool bAirChanged = false;

    // What stands near the viewer, looked up again after a few steps.
    FVector LookedAt = FVector(1.0e12, 0.0, 0.0);
    double NextLook = 0.0;
    TArray<FTransform> Posts;
    TArray<FTransform> Awnings;
    TArray<FVector> Stalls;
    bool bTreesNear = false;
    bool bCovered = false;
    double GroundZ = 0.0;
    bool bGroundKnown = false;
    TArray<FLamp> StreetLamps;
    TArray<FLamp> ShopLamps;

    FRotator LastLook = FRotator::ZeroRotator;
    float Blur = 0.0f;
    double Focus = 1000.0;
    int32 Applied[PWCityFx::EffectCount];
    TMap<FString, FString> Before; // console variables as they were
    FDelegateHandle PostActors;
    FDelegateHandle MotionChanged;
};
