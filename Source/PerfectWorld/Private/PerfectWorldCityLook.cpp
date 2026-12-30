#include "PerfectWorldCityLook.h"

#include "Components/DirectionalLightComponent.h"
#include "Components/ExponentialHeightFogComponent.h"
#include "Components/SkyLightComponent.h"
#include "Engine/DirectionalLight.h"
#include "Engine/ExponentialHeightFog.h"
#include "Engine/Scene.h"
#include "Engine/SkyLight.h"

namespace PWCityLook
{
namespace
{
struct FRow
{
    const TCHAR* Name;
    FLook Look;
};

const FLinearColor ClWarmHigh(1.03f, 1.00f, 0.95f);
const FLinearColor ClCoolLow(0.97f, 0.99f, 1.04f);

FRow Row(const TCHAR* Name, const float EvMin, const float EvMax, const float Bias, const float White, const float Saturation, const float Contrast, const float Density,
         const float Falloff, const float Metres, const float Albedo, const FLinearColor& Haze, const FLinearColor& Shadows, const FLinearColor& Highlights, const float Bloom,
         const float Vignette, const float Shafts, const float SkyGlow)
{
    FRow Out;
    Out.Name = Name;
    FLook& L = Out.Look;
    L.EvMin = EvMin;
    L.EvMax = EvMax;
    L.Bias = Bias;
    L.WhiteTemp = White;
    L.Saturation = Saturation;
    L.Contrast = Contrast;
    L.FogDensity = Density;
    L.FogFalloff = Falloff;
    L.VolumetricMetres = Metres;
    L.FogAlbedo = Albedo;
    L.Haze = Haze;
    L.Shadows = Shadows;
    L.Highlights = Highlights;
    L.Bloom = Bloom;
    L.Vignette = Vignette;
    L.Shafts = Shafts;
    L.SkyGlow = SkyGlow;
    return Out;
}

const FRow* Rows()
{
    const FLinearColor White = FLinearColor::White;
    static const FRow Table[] = {
        Row(TEXT("dawn"), 9.5f, 11.5f, 0.2f, 6300.0f, 0.98f, 1.00f, 0.020f, 0.35f, 120.0f, 0.95f, {900.0f, 760.0f, 640.0f}, ClCoolLow, ClWarmHigh, 0.35f, 0.15f, 2.6f, 1.0f),
        Row(TEXT("morning"), 12.0f, 13.5f, -0.2f, 6500.0f, 1.02f, 1.04f, 0.010f, 0.15f, 150.0f, 0.92f, {2300.0f, 2350.0f, 2350.0f}, {1.0f, 1.0f, 1.01f}, {1.01f, 1.0f, 0.98f}, 0.20f,
            0.10f, 1.4f, 1.0f),
        Row(TEXT("noon"), 13.3f, 14.3f, -0.5f, 6500.0f, 1.02f, 1.06f, 0.007f, 0.12f, 150.0f, 0.90f, {3500.0f, 3750.0f, 3950.0f}, {1.0f, 1.0f, 1.01f}, {1.01f, 1.0f, 0.98f}, 0.20f, 0.10f,
            1.0f, 1.0f),
        Row(TEXT("golden"), 11.0f, 12.5f, -0.1f, 6800.0f, 1.00f, 1.04f, 0.012f, 0.20f, 150.0f, 0.93f, {1300.0f, 1000.0f, 760.0f}, ClCoolLow, ClWarmHigh, 0.35f, 0.15f, 2.0f, 1.0f),
        Row(TEXT("golden_low"), 9.5f, 11.0f, -0.1f, 6800.0f, 1.00f, 1.04f, 0.013f, 0.20f, 150.0f, 0.93f, {330.0f, 230.0f, 165.0f}, ClCoolLow, ClWarmHigh, 0.35f, 0.15f, 2.6f, 1.0f),
        Row(TEXT("blue_hour"), 5.0f, 6.5f, 0.0f, 6500.0f, 1.00f, 1.02f, 0.014f, 0.20f, 150.0f, 0.93f, {1.6f, 1.9f, 3.0f}, {0.95f, 0.99f, 1.06f}, {1.04f, 1.0f, 0.93f}, 0.45f, 0.20f,
            1.0f, 1.2f),
        Row(TEXT("river_sunset"), 9.0f, 10.5f, 0.0f, 6900.0f, 1.00f, 1.02f, 0.014f, 0.25f, 150.0f, 0.94f, {260.0f, 190.0f, 140.0f}, ClCoolLow, ClWarmHigh, 0.35f, 0.15f, 2.4f, 1.0f),
        Row(TEXT("night"), 3.3f, 4.8f, -0.2f, 6300.0f, 0.98f, 1.03f, 0.010f, 0.20f, 120.0f, 0.90f, {0.16f, 0.13f, 0.10f}, {0.95f, 0.99f, 1.06f}, {1.04f, 1.0f, 0.93f}, 0.45f, 0.20f, 1.0f,
            6.0f),
        Row(TEXT("monsoon_day"), 10.5f, 12.0f, 0.0f, 6700.0f, 0.96f, 0.98f, 0.022f, 0.10f, 100.0f, 0.97f, {900.0f, 960.0f, 960.0f}, {0.97f, 1.0f, 1.02f}, White, 0.35f, 0.15f, 1.0f, 1.0f),
        Row(TEXT("monsoon_evening"), 4.3f, 5.8f, 0.0f, 6500.0f, 1.02f, 1.00f, 0.024f, 0.10f, 90.0f, 0.97f, {1.2f, 1.3f, 1.6f}, {0.95f, 0.99f, 1.05f}, {1.03f, 1.0f, 0.95f}, 0.45f, 0.18f,
            1.0f, 1.2f),
        Row(TEXT("monsoon_night"), 3.3f, 4.8f, -0.1f, 6300.0f, 1.00f, 1.02f, 0.020f, 0.12f, 90.0f, 0.97f, {0.22f, 0.18f, 0.15f}, {0.95f, 0.99f, 1.06f}, {1.04f, 1.0f, 0.93f}, 0.45f, 0.20f,
            1.0f, 6.0f),
    };
    static_assert(UE_ARRAY_COUNT(Table) == static_cast<int32>(EKey::Count));
    return Table;
}

/** Light and thinning haze change by factors, not by steps. */
float Grow(const float A, const float B, const float T)
{
    return A > 0.0f && B > 0.0f ? A * FMath::Pow(B / A, T) : FMath::Lerp(A, B, T);
}

FLook Mix(const FLook& A, const FLook& B, const float T)
{
    if (T <= 0.0f)
    {
        return A;
    }
    if (T >= 1.0f)
    {
        return B;
    }
    FLook Out;
    Out.EvMin = FMath::Lerp(A.EvMin, B.EvMin, T);
    Out.EvMax = FMath::Lerp(A.EvMax, B.EvMax, T);
    Out.Bias = FMath::Lerp(A.Bias, B.Bias, T);
    Out.WhiteTemp = FMath::Lerp(A.WhiteTemp, B.WhiteTemp, T);
    Out.Saturation = FMath::Lerp(A.Saturation, B.Saturation, T);
    Out.Contrast = FMath::Lerp(A.Contrast, B.Contrast, T);
    Out.FogDensity = Grow(A.FogDensity, B.FogDensity, T);
    Out.FogFalloff = Grow(A.FogFalloff, B.FogFalloff, T);
    Out.VolumetricMetres = FMath::Lerp(A.VolumetricMetres, B.VolumetricMetres, T);
    Out.FogAlbedo = FMath::Lerp(A.FogAlbedo, B.FogAlbedo, T);
    Out.Haze = FLinearColor(Grow(A.Haze.R, B.Haze.R, T), Grow(A.Haze.G, B.Haze.G, T), Grow(A.Haze.B, B.Haze.B, T));
    Out.Shadows = FMath::Lerp(A.Shadows, B.Shadows, T);
    Out.Highlights = FMath::Lerp(A.Highlights, B.Highlights, T);
    Out.Bloom = FMath::Lerp(A.Bloom, B.Bloom, T);
    Out.Vignette = FMath::Lerp(A.Vignette, B.Vignette, T);
    Out.Shafts = FMath::Lerp(A.Shafts, B.Shafts, T);
    Out.SkyGlow = Grow(A.SkyGlow, B.SkyGlow, T);
    return Out;
}

/** Where the sun stands when a key holds alone. Ten degrees of sun are about forty minutes here. */
struct FStop
{
    double Elevation;
    EKey Look;
};
constexpr FStop ClMorning[] = {{-12.0, EKey::Night}, {-5.3, EKey::Blue}, {6.5, EKey::Dawn}, {24.0, EKey::Morning}, {40.0, EKey::Morning}, {50.0, EKey::Noon}};
constexpr FStop ClEvening[] = {{-12.0, EKey::Night}, {-5.3, EKey::Blue}, {2.4, EKey::GoldenLow}, {20.0, EKey::Golden}, {28.0, EKey::Golden}, {48.0, EKey::Noon}};
constexpr FStop ClHazy[] = {{-12.0, EKey::Night}, {-5.3, EKey::Blue}, {2.4, EKey::RiverSunset}, {20.0, EKey::Golden}, {28.0, EKey::Golden}, {48.0, EKey::Noon}};
constexpr FStop ClRain[] = {{-12.0, EKey::MonsoonNight}, {-5.3, EKey::MonsoonEvening}, {14.0, EKey::MonsoonDay}};

struct FPair
{
    EKey Low = EKey::Night, High = EKey::Night;
    float Part = 0.0f;
};

FPair Between(const TConstArrayView<FStop> Stops, const double Elevation)
{
    for (int32 I = 1; I < Stops.Num(); ++I)
    {
        if (Elevation < Stops[I].Elevation)
        {
            const double Part = (Elevation - Stops[I - 1].Elevation) / (Stops[I].Elevation - Stops[I - 1].Elevation);
            return {Stops[I - 1].Look, Stops[I].Look, static_cast<float>(FMath::Clamp(Part, 0.0, 1.0))};
        }
    }
    return {Stops.Last().Look, Stops.Last().Look, 0.0f};
}

FPair Clear(const FMoment& Moment)
{
    const bool bHazy = Moment.Month >= 4 && Moment.Month <= 9;
    return Between(Moment.bMorning ? MakeArrayView(ClMorning) : bHazy ? MakeArrayView(ClHazy) : MakeArrayView(ClEvening), Moment.SunElevation);
}
} // namespace

const FLook& Key(const EKey Which)
{
    return Rows()[static_cast<int32>(Which)].Look;
}

const TCHAR* KeyName(const EKey Which)
{
    return Rows()[static_cast<int32>(Which)].Name;
}

FLook At(const FMoment& Moment)
{
    const FPair Fair = Clear(Moment);
    const FLook Dry = Mix(Key(Fair.Low), Key(Fair.High), Fair.Part);
    if (Moment.Overcast <= 0.0f)
    {
        return Dry;
    }
    const FPair Wet = Between(MakeArrayView(ClRain), Moment.SunElevation);
    return Mix(Dry, Mix(Key(Wet.Low), Key(Wet.High), Wet.Part), FMath::Min(Moment.Overcast, 1.0f));
}

EKey Nearest(const FMoment& Moment)
{
    const FPair Pair = Moment.Overcast > 0.5f ? Between(MakeArrayView(ClRain), Moment.SunElevation) : Clear(Moment);
    return Pair.Part < 0.5f ? Pair.Low : Pair.High;
}

float FixedEv(const FLook& Look)
{
    return 0.5f * (Look.EvMin + Look.EvMax) - Look.Bias;
}

void Grade(FPostProcessSettings& Out, const FLook& Look, const bool bFixedExposure)
{
    Out.bOverride_AutoExposureMinBrightness = Out.bOverride_AutoExposureMaxBrightness = true;
    Out.AutoExposureMinBrightness = bFixedExposure ? FixedEv(Look) : Look.EvMin;
    Out.AutoExposureMaxBrightness = bFixedExposure ? FixedEv(Look) : Look.EvMax;
    Out.bOverride_AutoExposureBias = true;
    Out.AutoExposureBias = bFixedExposure ? 0.0f : Look.Bias;
    Out.bOverride_AutoExposureBiasCurve = true; // the bias is in the look; the curve of the sky's own volume must not come on top
    Out.AutoExposureBiasCurve = nullptr;
    Out.bOverride_WhiteTemp = true;
    Out.WhiteTemp = Look.WhiteTemp;
    Out.bOverride_ColorSaturation = Out.bOverride_ColorContrast = true;
    Out.ColorSaturation = FVector4(Look.Saturation, Look.Saturation, Look.Saturation, 1.0);
    Out.ColorContrast = FVector4(Look.Contrast, Look.Contrast, Look.Contrast, 1.0);
    Out.bOverride_ColorGainShadows = Out.bOverride_ColorGainHighlights = true;
    Out.ColorGainShadows = FVector4(Look.Shadows.R, Look.Shadows.G, Look.Shadows.B, 1.0);
    Out.ColorGainHighlights = FVector4(Look.Highlights.R, Look.Highlights.G, Look.Highlights.B, 1.0);
    Out.bOverride_BloomIntensity = Out.bOverride_VignetteIntensity = true;
    Out.BloomIntensity = Look.Bloom;
    Out.VignetteIntensity = Look.Vignette;
    Out.bOverride_FilmGrainIntensity = Out.bOverride_SceneFringeIntensity = true;
    Out.FilmGrainIntensity = 0.0f;
    Out.SceneFringeIntensity = 0.0f;
}

void Air(AExponentialHeightFog* const Fog, ADirectionalLight* const Sun, ASkyLight* const Sky, const FLook& Look, const float ShaftAmount)
{
    if (UExponentialHeightFogComponent* const Haze = Fog != nullptr ? Fog->GetComponent() : nullptr)
    {
        Haze->SetFogDensity(Look.FogDensity);
        Haze->SetFogHeightFalloff(Look.FogFalloff);
        Haze->SetVolumetricFogDistance(Look.VolumetricMetres * 100.0f);
        const uint8 Albedo = static_cast<uint8>(FMath::Clamp(FMath::RoundToInt32(Look.FogAlbedo * 255.0f), 0, 255));
        Haze->SetVolumetricFogAlbedo(FColor(Albedo, Albedo, Albedo));
        Haze->SetFogInscatteringColor(Look.Haze);
    }
    if (ULightComponent* const Light = Sun != nullptr ? Sun->GetLightComponent() : nullptr)
    {
        Light->SetVolumetricScatteringIntensity(FMath::Lerp(1.0f, Look.Shafts, ShaftAmount));
    }
    if (USkyLightComponent* const Light = Sky != nullptr ? Sky->GetLightComponent() : nullptr)
    {
        Light->SetIntensity(Look.SkyGlow);
    }
}
} // namespace PWCityLook
