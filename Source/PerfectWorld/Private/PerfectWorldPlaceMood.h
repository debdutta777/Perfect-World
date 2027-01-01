#pragma once

#include "CoreMinimal.h"
#include "GameFramework/Actor.h"
#include "PerfectWorldCityMirror.h"
#include "PerfectWorldCityParticles.h"
#include "PerfectWorldPlaceMood.generated.h"

class ADirectionalLight;
class AExponentialHeightFog;
class APostProcessVolume;
class ASkyLight;
class ULightComponent;
class UMaterialInstanceDynamic;
class UMaterialParameterCollection;
class UPrimitiveComponent;
class UStaticMeshComponent;
class UTextureCube;

/**
 * The light, the weather and the graphics effects of a place of its own (Tools/Art/unreal/mahakaran_level.py puts one in the level).
 *
 *   T  or  pw.Place.Mood 0..2      day, golden evening, rainy night
 *   G  or  pw.Place.Fx.All 0|1     every effect below off or on, to compare
 *   right mouse button, pw.Place.Lens 1   a close look: narrower view, sharp where one looks and soft elsewhere
 *   pw.Place.Fx.<Effect> 0|1       one effect alone: Displacement, ClearCoat, AmbientOcclusion, HdriSky, Roughness, PlanarReflection, Particles, LightShafts,
 *                                  DepthOfField, Grading, Scatter, Pbr, Emissive, MotionBlur
 *
 * Picture only: it reads the camera and the comfort settings and changes no rule, no door and no body.
 */
namespace PWPlaceMood
{
enum class EFx : uint8
{
    Displacement,
    ClearCoat,
    AmbientOcclusion,
    HdriSky,
    Roughness,
    PlanarReflection,
    Particles,
    LightShafts,
    DepthOfField,
    Grading,
    Scatter,
    Pbr,
    Emissive,
    MotionBlur,
    Count
};
constexpr int32 FxCount = static_cast<int32>(EFx::Count);
constexpr int32 MoodCount = 3;
bool IsOn(EFx Which);
int32 Mood();
FText MoodName(int32 Which);
/** The nearest rooms: true when the point has a roof over it. Rooms are centre and half size, turned by the same angle. */
bool IsUnderRoof(const TArray<FVector4>& Rooms, double TurnDegrees, double TopZ, const FVector& Point);
/** The Count rooms whose walls are nearest to a point, nearest first. */
TArray<FVector4> NearestRooms(const TArray<FVector4>& Rooms, double TurnDegrees, const FVector& Point, int32 Count);
} // namespace PWPlaceMood

UCLASS()
class APWPlaceMood : public AActor
{
    GENERATED_BODY()

public:
    APWPlaceMood();
    virtual void BeginPlay() override;
    virtual void EndPlay(const EEndPlayReason::Type Reason) override;
    virtual void Tick(float DeltaSeconds) override;

    static APWPlaceMood* Get(const UWorld* World);
    /** No drop falls at this point: a roof or a rain veil is over it. */
    bool IsDry(const FVector& Point) const { return PWPlaceMood::IsUnderRoof(Rooms, RoomTurn, RoomTop, Point) || PWPlaceMood::IsUnderRoof(Veils, RoomTurn, RoomTop, Point); }
    /** One key: day, golden evening, rainy night, day. */
    void NextMood();
    void SetAllEffects(bool bOn);
    void ToggleAllEffects();
    void SetLens(bool bHeld) { bLensHeld = bHeld; }
    /** What was changed last, for the player's screen; empty after a few seconds. */
    FText GetNotice() const { return NoticeSeconds > 0.0f ? Notice : FText::GetEmpty(); }

    /** Rooms the rain does not reach: centre X, Y and half size X, Y in centimetres, all turned by RoomTurn. The ground knows the four nearest to the eye. */
    UPROPERTY(EditAnywhere, Category = "Place")
    TArray<FVector4> Rooms;
    /** Open places under a rain veil: the ground may be wet, but no drop falls there. As Rooms. */
    UPROPERTY(EditAnywhere, Category = "Place")
    TArray<FVector4> Veils;
    UPROPERTY(EditAnywhere, Category = "Place")
    double RoomTurn = 0.0;
    UPROPERTY(EditAnywhere, Category = "Place")
    double RoomTop = 0.0;
    /** The still water that shows the planar reflection: a point on its surface, and how far it reaches from there. */
    UPROPERTY(EditAnywhere, Category = "Place")
    FVector Water = FVector::ZeroVector;
    UPROPERTY(EditAnywhere, Category = "Place")
    double WaterRadius = 0.0;
    /** Skies for the three moods: what one sees and what lights the place. */
    UPROPERTY(EditAnywhere, Category = "Place")
    TArray<TObjectPtr<UTextureCube>> Skies;
    UPROPERTY(EditAnywhere, Category = "Place")
    TObjectPtr<UMaterialParameterCollection> Effects;
    UPROPERTY(EditAnywhere, Category = "Place")
    TObjectPtr<UMaterialParameterCollection> Weather;

private:
    void Apply();
    void WriteRooms(const FVector& Eye);
    void ApplyLight();
    void ApplyLens(float DeltaSeconds, const struct FMinimalViewInfo& View);
    void UpdateParticles(const FVector& Eye, const FRotator& Look);
    void UpdateLamps(const FVector& Eye);
    void Write(const TCHAR* Name, float Value) const;
    void SetConsole(const TCHAR* Name, const FString& Value);
    void Say(const FText& Text);

    struct FLamp
    {
        TWeakObjectPtr<ULightComponent> Light;
        float Full = 0.0f;
        bool bStreet = false;
        bool bDay = false; // burns by day too: a lamp indoors
        bool bCasts = false; // strong enough for a shadow while it is one of the nearest
    };
    struct FRoomLook
    {
        TWeakObjectPtr<APostProcessVolume> Volume;
        float Min = 0.0f, Max = 0.0f, Bias = 0.0f;
    };

    UPROPERTY(Transient)
    TObjectPtr<ADirectionalLight> Sun;
    UPROPERTY(Transient)
    TObjectPtr<ASkyLight> Sky;
    UPROPERTY(Transient)
    TObjectPtr<AExponentialHeightFog> Fog;
    UPROPERTY(Transient)
    TObjectPtr<AActor> Clouds;
    UPROPERTY(Transient)
    TObjectPtr<APostProcessVolume> Volume;
    UPROPERTY(Transient)
    TObjectPtr<UStaticMeshComponent> Dome;
    UPROPERTY(Transient)
    TObjectPtr<UStaticMeshComponent> Surface; // of the mirror water
    UPROPERTY(Transient)
    TObjectPtr<UMaterialInstanceDynamic> DomePaint;

    /** Is any of the mirror water in the view with nothing in front of it? */
    bool SeesWater(const struct FMinimalViewInfo& View) const;

    TArray<FRoomLook> RoomLooks;
    TArray<FLamp> Lamps;
    TArray<TWeakObjectPtr<UPrimitiveComponent>> Scattered;
    TArray<FVector> Trees;
    TUniquePtr<PWCityFx::FParticles> Particles;
    TUniquePtr<PWCityFx::FMirror> Mirror;
    TMap<FString, FString> Before; // console variables as they were
    uint32 Applied = MAX_uint32;
    int32 AppliedMood = -1;
    FText Notice;
    float NoticeSeconds = 0.0f;
    float LensIn = 0.0f;
    float NaturalFov = 90.0f;
    double Focus = 600.0;
    double NextLamps = 0.0;
    double NextLook = 0.0;
    double NextRooms = 0.0;
    double LastSeen = -10.0;
    bool bMirrored = false;
    bool bLensHeld = false;
    bool bLensFov = false;
};
