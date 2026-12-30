#pragma once

#include "CoreMinimal.h"
#include "Components/ActorComponent.h"
#include "PerfectWorldHallEffects.generated.h"

class UMaterialInstanceDynamic;
class UMaterialInterface;
class UAudioComponent;
class UPointLightComponent;
class USoundAttenuation;
class UStaticMeshComponent;
class UTexture2D;

/** The sounds of the practice hall. All are made in code from noise and sines: no recording, no asset. */
enum class EPWHallSound : uint8
{
    Swish, SwishHeavy, Thud, Clack, Crack, Knock, Parry, GuardBreak, Dodge, Step, HeavyStep, Scrape, Rattle, Rumble, Skid, Crash, Crumble,
    Bell, BellLow, Shutter, Wood, PinDrop, Hurt, Door, Count
};

namespace PWHall
{
/** Mono, 16 bit, 24000 a second. The same samples every time. */
const TArray<int16>& SoundSamples(EPWHallSound Sound);
constexpr int32 SoundRate = 24000;
}

/**
 * Chalk dust, sparks, chips, floor marks and sounds of the practice hall test mode. Nothing here decides anything: the yard asks for an
 * effect when the core has reported an event. Everything is pooled and made in code, so it is there without any installed art.
 */
UCLASS()
class UPWHallEffects : public UActorComponent
{
    GENERATED_BODY()

public:
    UPWHallEffects();

    /** Makes the pools. Without a renderer (tests) it makes nothing and every call below is harmless. */
    void Build();
    /** Moves everything. Called by the yard, so that it also runs through a hit pause. */
    void Advance(float DeltaSeconds, const FVector& Eye);
    void Clear();

    /** Soft chalk: Count puffs round At, drifting along Drift. */
    void Dust(const FVector& At, const FVector& Drift, int32 Count, float Spread, float SizeCm, float Seconds, float Strength = 1.0f);
    void Sparks(const FVector& At, const FVector& Along, int32 Count);
    void Chips(const FVector& At, const FVector& Along, int32 Count, bool bChalk = false);
    /** A blow that landed: a star of chalk, chips and dust. */
    void Impact(const FVector& At, const FVector& Along, float Strength, bool bMetal);
    /** A chalk ring on the floor that grows to RadiusCm. */
    void Ring(const FVector& At, float FromCm, float RadiusCm, float Seconds, float Strength = 1.0f);
    /** A scrape on the floor that stays for a while. */
    void Scuff(const FVector& At, float Yaw, float LengthCm, float WidthCm, float Seconds = 40.0f, float Strength = 0.8f);
    void Flash(const FVector& At, float Candela, const FLinearColor& Colour, float Seconds);

    void Play(EPWHallSound Sound, const FVector& At, float Volume = 1.0f, float Pitch = 1.0f);

    /** How bright an unlit speck must be to look lit by the room, in nits. */
    float RoomNits = 26.0f;
    int32 LiveCount() const;

private:
    enum class ELook : uint8 { Puff, Streak, Star };
    struct FSpeck
    {
        FVector At, Speed;
        float Age = 0.0f, Life = 0.0f, Size = 0.0f, Grow = 0.0f, Drag = 0.0f, Fall = 0.0f, Roll = 0.0f, Turn = 0.0f, Alpha = 1.0f, Nits = 1.0f;
        FLinearColor Colour = FLinearColor::White;
        ELook Look = ELook::Puff;
    };
    struct FChip { FVector At, Speed, Axis; float Age = 0.0f, Life = 0.0f, Spin = 0.0f; FVector Size; };
    struct FMark { float Age = 0.0f, Life = 0.0f, From = 0.0f, To = 0.0f, Alpha = 1.0f; bool bRing = false; };

    FSpeck& NextSpeck();
    UStaticMeshComponent* NextMark(FMark*& Out);

    UPROPERTY() TObjectPtr<UMaterialInterface> SeeThrough;
    UPROPERTY(Transient) TArray<TObjectPtr<UTexture2D>> Textures;
    UPROPERTY(Transient) TArray<TObjectPtr<UStaticMeshComponent>> SpeckMeshes;
    UPROPERTY(Transient) TArray<TObjectPtr<UMaterialInstanceDynamic>> SpeckPaints;
    UPROPERTY(Transient) TArray<TObjectPtr<UStaticMeshComponent>> ChipMeshes;
    UPROPERTY(Transient) TArray<TObjectPtr<UStaticMeshComponent>> MarkMeshes;
    UPROPERTY(Transient) TArray<TObjectPtr<UMaterialInstanceDynamic>> MarkPaints;
    UPROPERTY(Transient) TArray<TObjectPtr<UPointLightComponent>> Lights;
    UPROPERTY(Transient) TObjectPtr<USoundAttenuation> Room;
    struct FPlaying { TWeakObjectPtr<UAudioComponent> Voice; float Left; };
    TArray<FPlaying> Playing;
    TArray<FSpeck> Specks;
    TArray<FChip> ChipStates;
    TArray<FMark> Marks;
    TArray<FVector2f> LightStates; // seconds left, seconds in all
    TArray<float> LightPower;
    FVector LastEye = FVector::ZeroVector;
    int32 SpeckAt = 0, ChipAt = 0, MarkAt = 0, LightAt = 0;
};
