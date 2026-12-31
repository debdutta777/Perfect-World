#pragma once

#include "CoreMinimal.h"

class ADirectionalLight;
class AExponentialHeightFog;
class ASkyLight;
struct FPostProcessSettings;

/**
 * The looks of the renewed city: exposure, haze and colour grading for each time of day (Docs/Kolkata/RENEWED_CITY.md, 11.2).
 *
 * Pure numbers: At() gives the same look for the same sun and weather, and one look runs into the next along the sun's height, so nothing
 * switches while one watches. UPWCityEffects puts the result on the picture. Nothing here knows the clock, the save or the player.
 */
namespace PWCityLook
{
enum class EKey : uint8
{
    Dawn,
    Morning,
    Noon,
    Golden,      // sun 23 degrees and falling
    GoldenLow,   // sun at 2 to 3 degrees
    Blue,        // sun 5 degrees below the horizon
    RiverSunset, // the low sun of the hazy months
    Night,
    MonsoonDay,
    MonsoonEvening,
    MonsoonNight,
    Count
};

struct FLook
{
    // The camera, in EV100. Bias in stops, positive is brighter. A higher WhiteTemp makes the picture warmer.
    float EvMin = 0.0f, EvMax = 0.0f, Bias = 0.0f;
    float WhiteTemp = 6500.0f, Saturation = 1.0f, Contrast = 1.0f;
    // The air. Haze is light scattered towards the eye, in candela a square metre.
    float FogDensity = 0.01f, FogFalloff = 0.2f, VolumetricMetres = 150.0f, FogAlbedo = 0.9f;
    FLinearColor Haze = FLinearColor::Black;
    // Multipliers on the dark and on the bright part of the picture.
    FLinearColor Shadows = FLinearColor::White, Highlights = FLinearColor::White;
    float Bloom = 0.3f, Vignette = 0.15f;
    /** Factor on the sun's part in the lit air: beams are for the low sun. */
    float Shafts = 1.0f;
    /** Factor on the captured sky's light: after dark the glow of the town, thrown back by the haze above it. */
    float SkyGlow = 1.0f;
};

const FLook& Key(EKey Which);
const TCHAR* KeyName(EKey Which);

struct FMoment
{
    double SunElevation = 0.0; // degrees
    bool bMorning = false;     // the sun is rising
    int32 Month = 2;           // 1..12
    float Overcast = 0.0f;     // 0 the season's clear sky, 1 a monsoon ceiling
};
FLook At(const FMoment& Moment);
/** The key that has the most weight at this moment, for logs and pictures. */
EKey Nearest(const FMoment& Moment);

/** The middle of the look's exposure range with its bias worked in: what acceptance pictures are held at. */
float FixedEv(const FLook& Look);

/** Exposure, white balance, grading, bloom and vignette. Fixed exposure for pictures that are compared. */
void Grade(FPostProcessSettings& Out, const FLook& Look, bool bFixedExposure);
void Air(AExponentialHeightFog* Fog, ADirectionalLight* Sun, ASkyLight* Sky, const FLook& Look, float ShaftAmount);
} // namespace PWCityLook
