#include "PerfectWorldCityEffects.h"

#include "Camera/PlayerCameraManager.h"
#include "Components/DirectionalLightComponent.h"
#include "Components/ExponentialHeightFogComponent.h"
#include "Components/InstancedStaticMeshComponent.h"
#include "Components/LightComponent.h"
#include "Components/SkyLightComponent.h"
#include "Components/SpotLightComponent.h"
#include "Engine/DirectionalLight.h"
#include "Engine/Engine.h"
#include "Engine/ExponentialHeightFog.h"
#include "Engine/GameViewportClient.h"
#include "Engine/PostProcessVolume.h"
#include "Engine/SkyLight.h"
#include "Engine/StaticMesh.h"
#include "Engine/TextureCube.h"
#include "Engine/World.h"
#include "GameFramework/PlayerController.h"
#include "HAL/IConsoleManager.h"
#include "Materials/MaterialParameterCollection.h"
#include "Materials/MaterialParameterCollectionInstance.h"
#include "Misc/PackageName.h"
#include "PerfectWorldArt.h"
#include "PerfectWorldCityStreamer.h"
#include "PerfectWorldCitySubsystem.h"
#include "PerfectWorldConversationPresenter.h"
#include "PerfectWorldPlayerCharacter.h"
#include "PerfectWorldPresentationSettings.h"
#include "UnrealClient.h"

DEFINE_LOG_CATEGORY_STATIC(LogPWCityFx, Log, All);

namespace PWCityFx
{
namespace
{
TAutoConsoleVariable<int32> CVarQuality(TEXT("pw.Fx.Quality"), 2, TEXT("Open city: level 0..3 of every effect that is left on -1. 2 is the normal game, 3 is for photo mode."));
TAutoConsoleVariable<int32> CVarHdri(TEXT("pw.Fx.HdriSky"), 0, TEXT("Light of the measured CC0 skies instead of the live capture: 0 off, 1..3 on. The sun and the sky one sees stay live."));
TAutoConsoleVariable<int32> CVarDisplacement(TEXT("pw.Fx.Displacement"), -1, TEXT("Relief of brick, setts and bark, and deep joints in the paving near the camera. -1 follows pw.Fx.Quality, 0 off."));
TAutoConsoleVariable<int32> CVarCoat(TEXT("pw.Fx.ClearCoat"), -1, TEXT("Lacquer on vehicles, oiled wood and tower metal. -1 follows pw.Fx.Quality, 0 off."));
TAutoConsoleVariable<int32> CVarMirror(TEXT("pw.Fx.Mirror"), -1, TEXT("The one planar reflection at a chosen tank, pond or ghat: 1 a third, 2 half, 3 full size. -1 follows pw.Fx.Quality, 0 off."));
TAutoConsoleVariable<int32> CVarParticles(TEXT("pw.Fx.Particles"), -1, TEXT("Rain, splashes, leaves, dust, mist, steam and Gate motes. -1 follows pw.Fx.Quality, 0 off."));
TAutoConsoleVariable<int32> CVarShafts(TEXT("pw.Fx.LightShafts"), -1, TEXT("Lit air: beams of the low sun, glow under lamps. -1 follows pw.Fx.Quality, 0 off."));
TAutoConsoleVariable<int32> CVarDof(TEXT("pw.Fx.DepthOfField"), -1, TEXT("Soft background in photo mode, talks and close looks, never while walking. -1 follows pw.Fx.Quality, 0 off."));
TAutoConsoleVariable<int32> CVarBlur(TEXT("pw.Fx.MotionBlur"), -1, TEXT("Light blur of moving things. Off with reduced motion. -1 follows pw.Fx.Quality, 0 off."));
TAutoConsoleVariable<int32> CVarGrading(TEXT("pw.Fx.Grading"), -1, TEXT("The looks of the day: exposure, haze and colour. -1 follows pw.Fx.Quality, 0 leaves the plain sky settings."));
TAutoConsoleVariable<int32> CVarLamps(TEXT("pw.Fx.Lamps"), -1, TEXT("Real lights at street lamps, shop fronts and stalls after dark. -1 follows pw.Fx.Quality, 0 off."));
TAutoConsoleVariable<int32> CVarPhoto(TEXT("pw.Fx.Photo"), 0, TEXT("1: photo mode's lens, focused on what is in the middle of the picture."));
TAutoConsoleVariable<float> CVarFstop(TEXT("pw.Fx.PhotoFstop"), 2.8f, TEXT("Aperture of the photo lens; a smaller number is a softer background."));
TAutoConsoleVariable<int32> CVarFixed(TEXT("pw.Fx.FixedExposure"), 0, TEXT("1: hold the exposure at the middle of the look, so that two pictures can be compared."));
TAutoConsoleVariable<int32> CVarWeather(TEXT("pw.Fx.Weather"), -1, TEXT("-1 by the date, 0 dry, 1 after rain, 2 rain."));
TAutoConsoleVariable<int32> CVarHoldDay(TEXT("pw.Fx.HoldDay"), 0, TEXT("Day of the year (1..366) the sky shows; 0 follows the life's clock. Pictures only."));
TAutoConsoleVariable<float> CVarHoldMinute(TEXT("pw.Fx.HoldMinute"), 720.0f, TEXT("With pw.Fx.HoldDay: the minute of the day the sky shows."));

struct FEffectRow
{
    const TCHAR* Name;
    TAutoConsoleVariable<int32>* Switch;
    double Reach[4]; // metres at each level; 0 no limit of its own
    bool bMotion;    // reduced motion turns it off
};
const FEffectRow CeRows[] = {
    {TEXT("HdriSky"), &CVarHdri, {0.0, 0.0, 0.0, 0.0}, false},
    {TEXT("Displacement"), &CVarDisplacement, {0.0, 6.0, 12.0, 25.0}, false},
    {TEXT("ClearCoat"), &CVarCoat, {0.0, 25.0, 60.0, 150.0}, false},
    {TEXT("Mirror"), &CVarMirror, {0.0, 500.0, 1000.0, 1500.0}, false},
    {TEXT("Particles"), &CVarParticles, {0.0, 25.0, 40.0, 60.0}, false},
    {TEXT("LightShafts"), &CVarShafts, {0.0, 80.0, 150.0, 200.0}, false},
    {TEXT("DepthOfField"), &CVarDof, {0.0, 0.0, 0.0, 0.0}, false},
    {TEXT("MotionBlur"), &CVarBlur, {0.0, 0.0, 0.0, 0.0}, true},
    {TEXT("Grading"), &CVarGrading, {0.0, 0.0, 0.0, 0.0}, false},
    {TEXT("Lamps"), &CVarLamps, {0.0, 60.0, 110.0, 160.0}, false},
};
static_assert(UE_ARRAY_COUNT(CeRows) == EffectCount, "one row for each effect");

float CeSmooth(const double Low, const double High, const double Value)
{
    return static_cast<float>(FMath::SmoothStep(Low, High, Value));
}

double CeRandom(const uint32 Seed, const uint32 Which)
{
    uint32 H = Seed * 0x9E3779B1u ^ Which * 0x85EBCA77u;
    H ^= H >> 15;
    H *= 0x7FEB352Du;
    H ^= H >> 13;
    H *= 0x846CA68Bu;
    H ^= H >> 16;
    return static_cast<double>(H) / 4294967296.0;
}

bool CeReduced()
{
    return UPerfectWorldPresentationSettings::Get().IsReducedMotion();
}

/** The measured skies (Tools/Art/textures/pack_hdri.py): the sun height each was taken at and where its sun stands in the picture. */
struct FMeasuredSky
{
    const TCHAR* Name;
    double SunHeight;
    double SunU;
};
constexpr FMeasuredSky CeSkies[] = {{TEXT("T_sky_night"), -12.0, 0.2827}, {TEXT("T_sky_dusk"), 0.0, 0.6001}, {TEXT("T_sky_low"), 7.9, 0.5991}, {TEXT("T_sky_noon"), 47.6, 0.6001}};

struct FMistPlace
{
    FVector2D At;
    bool bWater;
};
/** Low mist lies here at dawn and thinly in the evening. */
constexpr int32 CeMistPlaces = 5;
FMistPlace CeMistPlace(const int32 Index)
{
    if (Index < 4)
    {
        return {MirrorSites()[Index].At, true};
    }
    return {FVector2D(-219000.0, 561500.0), false}; // the tram track under the trees of the Maidan
}
} // namespace

const TCHAR* EffectName(const EEffect Which)
{
    return CeRows[static_cast<int32>(Which)].Name;
}

int32 LevelOf(const EEffect Which)
{
    const FEffectRow& Row = CeRows[static_cast<int32>(Which)];
    if (Row.bMotion && (CeReduced() || !UPerfectWorldPresentationSettings::Get().IsMotionBlurAllowed()))
    {
        return 0;
    }
    const int32 Own = Row.Switch->GetValueOnGameThread();
    return FMath::Clamp(Own < 0 ? CVarQuality.GetValueOnGameThread() : Own, 0, 3);
}

double ReachOf(const EEffect Which, const int32 Level)
{
    return CeRows[static_cast<int32>(Which)].Reach[FMath::Clamp(Level, 0, 3)];
}

FWeather WeatherAt(const int32 DayOfYear, const double Minute)
{
    FWeather Out;
    // Rain of yesterday evening may still lie on the street this morning, so both days are asked.
    for (int32 Back = 0; Back < 2; ++Back)
    {
        const int32 Day = DayOfYear - Back;
        const bool bMonsoon = Day >= 157 && Day <= 278;            // June to the first days of October
        const bool bStorms = Day >= 91 && Day < 157;               // the thunder showers of April and May
        const double Chance = bMonsoon ? 0.62 : bStorms ? 0.15 : 0.0;
        if (CeRandom(static_cast<uint32>(FMath::Max(Day, 0)), 1) >= Chance)
        {
            continue;
        }
        const double Start = (CeRandom(Day, 2) < 0.7 ? 930.0 : 330.0) + 240.0 * CeRandom(Day, 3);
        const double Length = bStorms ? 35.0 : 45.0 + 100.0 * CeRandom(Day, 4);
        const double Strength = 0.45 + 0.55 * CeRandom(Day, 5);
        const double Now = Minute + Back * 1440.0;
        Out.Rain = FMath::Max(Out.Rain, static_cast<float>(Strength) * CeSmooth(Start, Start + 8.0, Now) * (1.0f - CeSmooth(Start + Length - 12.0, Start + Length, Now)));
        Out.Wet = FMath::Max(Out.Wet, 0.85f * CeSmooth(Start, Start + 15.0, Now) * (1.0f - CeSmooth(Start + Length + 40.0, Start + Length + 260.0, Now)));
        Out.Overcast = FMath::Max(Out.Overcast, CeSmooth(Start - 70.0, Start - 5.0, Now) * (1.0f - CeSmooth(Start + Length, Start + Length + 90.0, Now)));
    }
    return Out;
}

double SkyLux(const double SunElevation)
{
    // Clear sky without the sun on level ground; the last two rows are the town's own glow, not the stars.
    static constexpr double Rows[][2] = {{-18.0, 0.25}, {-9.0, 0.30}, {-6.0, 3.0}, {-3.0, 45.0}, {0.0, 420.0}, {5.0, 2900.0}, {10.0, 5300.0}, {20.0, 8600.0}, {35.0, 11800.0}, {60.0, 15000.0}, {90.0, 16500.0}};
    if (SunElevation <= Rows[0][0])
    {
        return Rows[0][1];
    }
    for (int32 I = 1; I < static_cast<int32>(UE_ARRAY_COUNT(Rows)); ++I)
    {
        if (SunElevation < Rows[I][0])
        {
            const double Part = (SunElevation - Rows[I - 1][0]) / (Rows[I][0] - Rows[I - 1][0]);
            return Rows[I - 1][1] * FMath::Pow(Rows[I][1] / Rows[I - 1][1], Part);
        }
    }
    return Rows[UE_ARRAY_COUNT(Rows) - 1][1];
}

float MotionBlurFor(const double TurnSpeed, const bool bFirstPerson)
{
    constexpr float Things = 0.25f;
    if (bFirstPerson)
    {
        return Things * (1.0f - CeSmooth(4.0, 20.0, TurnSpeed)); // the world must stay sharp while one looks round
    }
    return FMath::Lerp(Things, 0.15f, CeSmooth(4.0, 40.0, TurnSpeed));
}

bool HeldMoment(int32& OutDayOfYear, double& OutMinute)
{
    const int32 Day = CVarHoldDay.GetValueOnGameThread();
    if (Day <= 0 || !PWCity::Enabled())
    {
        return false;
    }
    OutDayOfYear = FMath::Min(Day, 366);
    OutMinute = FMath::Clamp(static_cast<double>(CVarHoldMinute.GetValueOnGameThread()), 0.0, 1439.0);
    return true;
}

static FAutoConsoleCommandWithWorldAndArgs GPlaceGate(TEXT("pw.Fx.Gate"), TEXT("pw.Fx.Gate <x> <y> <width> <height> <tamed 0/1>: motes rise in a slit there (game centimetres, on the ground). No numbers: away with it."),
                                                      FConsoleCommandWithWorldAndArgsDelegate::CreateLambda([](const TArray<FString>& Args, UWorld* World)
                                                      {
                                                          const UPWCitySubsystem* const City = World != nullptr ? UPWCitySubsystem::Get(World) : nullptr;
                                                          UPWCityEffects* const Effects = UPWCityEffects::Get(World);
                                                          if (Effects == nullptr || City == nullptr || City->GetStreamer() == nullptr)
                                                          {
                                                              return;
                                                          }
                                                          if (Args.Num() < 5)
                                                          {
                                                              Effects->SetGate(0, FVector::ZeroVector, 0.0, 0.0, true);
                                                              return;
                                                          }
                                                          const FVector2D At(FCString::Atod(*Args[0]), FCString::Atod(*Args[1]));
                                                          const PWCity::FSheetHit Ground = City->GetStreamer()->GroundAt(At.X, At.Y);
                                                          Effects->SetGate(0, FVector(At, Ground.bHit ? Ground.Z : City->GetFeet().Z), FCString::Atod(*Args[2]), FCString::Atod(*Args[3]), FCString::Atoi(*Args[4]) != 0);
                                                      }));

static FAutoConsoleCommandWithWorld GListEffects(TEXT("pw.Fx.List"), TEXT("Writes every effect of the open city with its level and reach to the log."),
                                                 FConsoleCommandWithWorldDelegate::CreateLambda([](UWorld* World)
                                                 {
                                                     if (const UPWCityEffects* const Effects = UPWCityEffects::Get(World))
                                                     {
                                                         UE_LOG(LogPWCityFx, Display, TEXT("%s"), *Effects->Describe());
                                                     }
                                                 }));
} // namespace PWCityFx

using namespace PWCityFx;

UPWCityEffects* UPWCityEffects::Get(const UObject* WorldContext)
{
    const UWorld* const World = WorldContext != nullptr ? WorldContext->GetWorld() : nullptr;
    return World != nullptr ? World->GetSubsystem<UPWCityEffects>() : nullptr;
}

bool UPWCityEffects::ShouldCreateSubsystem(UObject* Outer) const
{
    const UWorld* const World = Cast<UWorld>(Outer);
    return PWCity::Enabled() && Super::ShouldCreateSubsystem(Outer) && World != nullptr && World->IsGameWorld();
}

void UPWCityEffects::Initialize(FSubsystemCollectionBase& Collection)
{
    Super::Initialize(Collection);
    for (int32& Level : Applied)
    {
        Level = -1;
    }
    const auto Load = [](const TCHAR* Path) -> UObject*
    {
        return PWArt::Enabled() && FPackageName::DoesPackageExist(FPackageName::ObjectPathToPackageName(FString(Path))) ? StaticLoadObject(UObject::StaticClass(), nullptr, Path, nullptr, LOAD_NoWarn | LOAD_Quiet) : nullptr;
    };
    Shared = Cast<UMaterialParameterCollection>(Load(TEXT("/Game/PW/Fx/MPC_PW_CityFx.MPC_PW_CityFx")));
    WeatherSet = Cast<UMaterialParameterCollection>(Load(TEXT("/Game/PW/Materials/MPC_PW_Weather.MPC_PW_Weather")));
    for (const FMeasuredSky& Sky : CeSkies)
    {
        Skies.Add(Cast<UTextureCube>(Load(*FString::Printf(TEXT("/Game/PW/Fx/%s.%s"), Sky.Name, Sky.Name))));
    }
    Particles = MakeUnique<FParticles>();
    Mirror = MakeUnique<FMirror>();
    PostActors = FWorldDelegates::OnWorldPostActorTick.AddUObject(this, &UPWCityEffects::AfterActors);
}

void UPWCityEffects::Deinitialize()
{
    FWorldDelegates::OnWorldPostActorTick.Remove(PostActors);
    Particles.Reset();
    Mirror.Reset();
    RestoreConsole();
    Super::Deinitialize();
}

AActor* UPWCityEffects::Root() const
{
    const UPWCitySubsystem* const City = UPWCitySubsystem::Get(this);
    return City != nullptr && City->GetStreamer() != nullptr ? City->GetStreamer()->GetActor() : nullptr;
}

void UPWCityEffects::SetConsole(const TCHAR* const Name, const FString& Value)
{
    IConsoleVariable* const Variable = IConsoleManager::Get().FindConsoleVariable(Name);
    if (Variable == nullptr)
    {
        UE_LOG(LogPWCityFx, Warning, TEXT("City effects: this engine has no %s."), Name);
        return;
    }
    if (!Before.Contains(Name))
    {
        Before.Add(Name, Variable->GetString());
    }
    if (Variable->GetString() != Value)
    {
        Variable->Set(*Value, ECVF_SetByCode);
    }
}

void UPWCityEffects::RestoreConsole()
{
    for (const TPair<FString, FString>& Old : Before)
    {
        if (IConsoleVariable* const Variable = IConsoleManager::Get().FindConsoleVariable(*Old.Key))
        {
            Variable->Set(*Old.Value, ECVF_SetByCode);
        }
    }
    Before.Reset();
}

void UPWCityEffects::ApplyConsole()
{
    bool bSwitched = false;
    for (int32 I = 0; I < EffectCount; ++I)
    {
        const EEffect Which = static_cast<EEffect>(I);
        const int32 Level = LevelOf(Which);
        if (Applied[I] == Level)
        {
            continue;
        }
        const bool bFirst = Applied[I] < 0;
        Applied[I] = Level;
        bSwitched = true;
        if (Which == EEffect::Displacement)
        {
            if (!bFirst || Level == 0) // turning it round rebuilds every component: only when it is asked for
            {
                SetConsole(TEXT("r.Nanite.Tessellation"), Level > 0 ? TEXT("1") : TEXT("0"));
            }
            SetConsole(TEXT("r.Nanite.DicingRate"), Level >= 3 ? TEXT("1") : Level == 2 ? TEXT("2") : TEXT("4"));
        }
        else if (Which == EEffect::LightShafts)
        {
            SetConsole(TEXT("r.VolumetricFog"), Level > 0 ? TEXT("1") : TEXT("0"));
            SetConsole(TEXT("r.VolumetricFog.GridPixelSize"), Level >= 3 ? TEXT("4") : Level == 2 ? TEXT("8") : TEXT("16"));
            SetConsole(TEXT("r.VolumetricFog.GridSizeZ"), Level >= 2 ? TEXT("128") : TEXT("64"));
        }
        else if (Which == EEffect::MotionBlur && Level > 0)
        {
            SetConsole(TEXT("r.MotionBlurQuality"), Level >= 3 ? TEXT("4") : TEXT("3"));
        }
        else if (Which == EEffect::DepthOfField && Level > 0)
        {
            SetConsole(TEXT("r.DepthOfFieldQuality"), Level >= 3 ? TEXT("4") : Level == 2 ? TEXT("2") : TEXT("1"));
        }
    }
    if (bSwitched)
    {
        ApplySky(); // the sky itself speaks only when the clock moves
    }
}

void UPWCityEffects::AfterSky(const int32 DayOfYear, const double Minute, const double Elevation, const double Azimuth, ADirectionalLight* const Sun, ASkyLight* const Sky,
                              AExponentialHeightFog* const Fog)
{
    SunActor = Sun;
    SkyActor = Sky;
    FogActor = Fog;
    SunElevation = Elevation;
    SunAzimuth = Azimuth;
    bMorning = Azimuth < 180.0;
    Month = FMath::Clamp(static_cast<int32>(DayOfYear / 30.5) + 1, 1, 12);
    switch (CVarWeather.GetValueOnGameThread())
    {
    case 0: Weather = FWeather(); break;
    case 1: Weather = {0.0f, 0.75f, 0.0f}; break;
    case 2: Weather = {0.8f, 0.85f, 1.0f}; break;
    default: Weather = WeatherAt(DayOfYear, Minute); break;
    }
    bHaveSky = true;
    ApplySky();
}

void UPWCityEffects::ApplySky()
{
    if (!bHaveSky)
    {
        return;
    }
    Look = PWCityLook::At({SunElevation, bMorning, Month, Weather.Overcast});
    UExponentialHeightFogComponent* const Mist = FogActor != nullptr ? FogActor->GetComponent() : nullptr;
    UDirectionalLightComponent* const Light = SunActor != nullptr ? Cast<UDirectionalLightComponent>(SunActor->GetLightComponent()) : nullptr;
    USkyLightComponent* const Dome = SkyActor != nullptr ? SkyActor->GetLightComponent() : nullptr;
    if (!Plain.bKnown && Mist != nullptr && Light != nullptr && Dome != nullptr)
    {
        Plain.Density = Mist->FogDensity;
        Plain.Falloff = Mist->FogHeightFalloff;
        Plain.Metres = Mist->VolumetricFogDistance;
        Plain.Albedo = Mist->VolumetricFogAlbedo;
        Plain.Haze = Mist->FogInscatteringLuminance;
        Plain.Sun = Light->Intensity;
        Plain.SunAngle = Light->LightSourceAngle;
        Plain.Sky = Dome->Intensity;
        Plain.bKnown = true;
    }
    if (LevelOf(EEffect::Grading) == 0 && bAirChanged && Plain.bKnown)
    {
        bAirChanged = false;
        Mist->SetFogDensity(Plain.Density);
        Mist->SetFogHeightFalloff(Plain.Falloff);
        Mist->SetVolumetricFogDistance(Plain.Metres);
        Mist->SetVolumetricFogAlbedo(Plain.Albedo);
        Mist->SetFogInscatteringColor(Plain.Haze);
        Light->SetVolumetricScatteringIntensity(1.0f);
        Light->SetIntensity(Plain.Sun);
        Light->SetLightSourceAngle(Plain.SunAngle);
        Dome->SetIntensity(Plain.Sky);
    }
    if (LevelOf(EEffect::Grading) > 0)
    {
        bAirChanged = true;
        if (Plain.bKnown)
        {
            // Under a rain cloud the sun is a soft bright place without edges, and most light comes from the whole sky.
            Light->SetIntensity(Plain.Sun * (1.0f - 0.80f * Weather.Overcast));
            Light->SetLightSourceAngle(FMath::Lerp(Plain.SunAngle, 8.0f, Weather.Overcast));
        }
        const int32 Shafts = LevelOf(EEffect::LightShafts);
        PWCityLook::Air(FogActor, SunActor, bHdriOn ? nullptr : SkyActor.Get(), Look, Shafts > 0 ? 1.0f : 0.0f);
        if (Dome != nullptr && !bHdriOn)
        {
            Dome->SetIntensity(Look.SkyGlow * (1.0f + 1.8f * Weather.Overcast));
        }
        if (UExponentialHeightFogComponent* const Haze = FogActor != nullptr && Shafts > 0 ? FogActor->GetComponent() : nullptr)
        {
            Haze->SetVolumetricFogDistance(static_cast<float>(FMath::Min(Look.VolumetricMetres * 100.0, ReachOf(EEffect::LightShafts, Shafts) * 100.0)));
        }
    }
    ApplyHdri();
}

void UPWCityEffects::ApplyHdri()
{
    USkyLightComponent* const Light = SkyActor != nullptr ? SkyActor->GetLightComponent() : nullptr; // only the light: the sky one sees stays live
    const bool bWanted = LevelOf(EEffect::HdriSky) > 0 && Light != nullptr && !Skies.Contains(nullptr);
    if (Light == nullptr || (!bWanted && !bHdriOn))
    {
        return;
    }
    if (!bWanted)
    {
        bHdriOn = false;
        Light->SourceType = SLS_CapturedScene;
        Light->SetSourceCubemapAngle(0.0f);
        Light->SetRealTimeCapture(true);
        Light->SetIntensity(LevelOf(EEffect::Grading) > 0 ? Look.SkyGlow : 1.0f);
        Light->RecaptureSky();
        return;
    }
    int32 High = 1;
    while (High < static_cast<int32>(UE_ARRAY_COUNT(CeSkies)) - 1 && SunElevation > CeSkies[High].SunHeight)
    {
        ++High;
    }
    const FMeasuredSky& Low = CeSkies[High - 1];
    const double Exact = FMath::Clamp((SunElevation - Low.SunHeight) / (CeSkies[High].SunHeight - Low.SunHeight), 0.0, 1.0);
    const float Part = static_cast<float>(FMath::RoundToDouble(Exact * 40.0) / 40.0); // every step filters the sky again
    if (!bHdriOn)
    {
        bHdriOn = true;
        Light->SetRealTimeCapture(false);
        Light->SourceType = SLS_SpecifiedCubemap;
    }
    Light->SetCubemapBlend(Skies[High - 1], Skies[High], Part);
    // Turns the picture's sun to where the game's sun stands. The game's yaw of a bearing is the bearing less 90 degrees.
    const double PictureYaw = (2.0 * CeSkies[High].SunU - 1.0) * 180.0 - 90.0;
    Light->SetSourceCubemapAngle(static_cast<float>(FRotator::NormalizeAxis(PictureYaw - (SunAzimuth - 90.0))));
    Light->SetIntensity(static_cast<float>(SkyLux(SunElevation) * (1.0 - 0.45 * Weather.Overcast)));
}

void UPWCityEffects::Tick(const float DeltaTime)
{
    Super::Tick(DeltaTime);
    ApplyConsole();
}

void UPWCityEffects::ApplyLens(const FMinimalViewInfo& View, const float DeltaTime)
{
    if (Volume == nullptr)
    {
        Volume = GetWorld()->SpawnActor<APostProcessVolume>();
        if (Volume == nullptr)
        {
            return;
        }
        Volume->bUnbound = true;
        Volume->Priority = 10.0f; // over the sky's own volume, under whatever a scene puts on top
    }
    FPostProcessSettings& Lens = Volume->Settings;
    Lens = FPostProcessSettings();
    if (bHaveSky && LevelOf(EEffect::Grading) > 0)
    {
        PWCityLook::Grade(Lens, Look, CVarFixed.GetValueOnGameThread() != 0);
    }

    const APlayerController* const Controller = GetWorld()->GetFirstPlayerController();
    const APerfectWorldPlayerCharacter* const Player = Controller != nullptr ? Cast<APerfectWorldPlayerCharacter>(Controller->GetPawn()) : nullptr;
    const double Turned = FMath::RadiansToDegrees(View.Rotation.Quaternion().AngularDistance(LastLook.Quaternion())) / FMath::Max(DeltaTime, 0.001f);
    LastLook = View.Rotation;
    const float Wanted = LevelOf(EEffect::MotionBlur) > 0 ? MotionBlurFor(Turned, Player != nullptr && Player->IsFirstPerson() && Controller->GetViewTarget() == Player) : 0.0f;
    Blur = Wanted < Blur ? Wanted : FMath::FInterpTo(Blur, Wanted, DeltaTime, 6.0f);
    Lens.bOverride_MotionBlurAmount = Lens.bOverride_MotionBlurMax = Lens.bOverride_MotionBlurPerObjectSize = Lens.bOverride_MotionBlurTargetFPS = true;
    Lens.MotionBlurAmount = LevelOf(EEffect::MotionBlur) > 0 ? Blur : 0.0f;
    Lens.MotionBlurMax = 2.5f;
    Lens.MotionBlurPerObjectSize = 0.2f;
    Lens.MotionBlurTargetFPS = 60;

    const UPWConversationPresenter* const Talk = UPWConversationPresenter::Get(this);
    const bool bPhoto = CVarPhoto.GetValueOnGameThread() != 0;
    if (LevelOf(EEffect::DepthOfField) > 0 && (bPhoto || CloseLook.IsSet() || (Talk != nullptr && Talk->IsOpen())))
    {
        double Distance = 3000.0;
        if (CloseLook.IsSet())
        {
            Distance = FVector::Dist(View.Location, CloseLook.GetValue());
        }
        else
        {
            FHitResult Hit;
            FCollisionQueryParams Query(FName(TEXT("PWCityLens")), true, Player);
            if (GetWorld()->LineTraceSingleByChannel(Hit, View.Location, View.Location + View.Rotation.Vector() * 60000.0, ECC_Visibility, Query))
            {
                Distance = Hit.Distance;
            }
        }
        Focus = FMath::FInterpTo(Focus, FMath::Clamp(Distance, 20.0, 60000.0), DeltaTime, CeReduced() ? 0.0f : 6.0f);
        Lens.bOverride_DepthOfFieldFstop = Lens.bOverride_DepthOfFieldFocalDistance = Lens.bOverride_DepthOfFieldSensorWidth = true;
        Lens.DepthOfFieldFstop = bPhoto ? FMath::Clamp(CVarFstop.GetValueOnGameThread(), 1.2f, 22.0f) : 2.8f;
        Lens.DepthOfFieldFocalDistance = static_cast<float>(Focus);
        Lens.DepthOfFieldSensorWidth = 36.0f; // the size of a film picture
    }
}

void UPWCityEffects::SetGate(const int32 Index, const FVector& Foot, const double WidthCm, const double HeightCm, const bool bTamed)
{
    if (Index < 0 || Index >= 8)
    {
        return;
    }
    Gates.SetNum(FMath::Max(Gates.Num(), Index + 1));
    Gates[Index] = {Foot, WidthCm, HeightCm, bTamed};
}

void UPWCityEffects::LookAround(const FVector& Viewer)
{
    const double Now = GetWorld()->GetRealTimeSeconds();
    if (FVector::DistSquared2D(Viewer, LookedAt) < FMath::Square(600.0) && Now < NextLook)
    {
        return;
    }
    LookedAt = Viewer;
    NextLook = Now + 1.5;
    Posts.Reset();
    Awnings.Reset();
    Stalls.Reset();
    bTreesNear = false;
    const UPWCitySubsystem* const City = UPWCitySubsystem::Get(this);
    AActor* const Actor = Root();
    if (City == nullptr || Actor == nullptr)
    {
        return;
    }
    const double LampReach = ReachOf(EEffect::Lamps, LevelOf(EEffect::Lamps)) * 100.0;
    TInlineComponentArray<UInstancedStaticMeshComponent*> Pieces(Actor);
    for (const UInstancedStaticMeshComponent* const Piece : Pieces)
    {
        const UStaticMesh* const Mesh = Piece->GetStaticMesh();
        if (Mesh == nullptr)
        {
            continue;
        }
        const FString Name = Mesh->GetName();
        const bool bPost = Name.Contains(TEXT("lamp_post")), bAwning = Name.Contains(TEXT("awning")) || Name.Contains(TEXT("shop_canopy"));
        const bool bStall = Name.Contains(TEXT("tea_stall")), bTree = Name.StartsWith(TEXT("SM_trees_")) || Name.StartsWith(TEXT("SM_renewtrees_"));
        if (!bPost && !bAwning && !bStall && !(bTree && !bTreesNear))
        {
            continue;
        }
        const double Reach = bPost ? LampReach : bAwning ? FMath::Min(LampReach, 5500.0) : bStall ? 4500.0 : 2500.0;
        for (int32 I = 0; I < Piece->GetInstanceCount(); ++I)
        {
            FTransform Place;
            if (!Piece->GetInstanceTransform(I, Place, true) || FVector::DistSquared2D(Place.GetLocation(), Viewer) > FMath::Square(Reach))
            {
                continue;
            }
            if (bPost)
            {
                Posts.Add(Place);
            }
            else if (bAwning)
            {
                Awnings.Add(Place);
            }
            else if (bStall)
            {
                Stalls.Add(Place.GetLocation());
            }
            else
            {
                bTreesNear = true;
                break;
            }
        }
    }
    const auto Nearer = [&Viewer](const FTransform& A, const FTransform& B) { return FVector::DistSquared2D(A.GetLocation(), Viewer) < FVector::DistSquared2D(B.GetLocation(), Viewer); };
    Posts.Sort(Nearer);
    Awnings.Sort(Nearer);
    Stalls.Sort([&Viewer](const FVector& A, const FVector& B) { return FVector::DistSquared2D(A, Viewer) < FVector::DistSquared2D(B, Viewer); });

    FHitResult Hit;
    bCovered = GetWorld()->LineTraceSingleByChannel(Hit, Viewer + FVector(0.0, 0.0, 30.0), Viewer + FVector(0.0, 0.0, 4000.0), ECC_Visibility);
    const PWCity::FSheetHit Ground = City->GetStreamer()->GroundAt(Viewer.X, Viewer.Y);
    bGroundKnown = Ground.bHit || PWCity::ParcelBounds().IsInside(FVector2D(Viewer));
    GroundZ = Ground.bHit ? Ground.Z : City->GetFeet().Z;
}

void UPWCityEffects::UpdateLamps(const FVector& Viewer)
{
    AActor* const Actor = Root();
    const int32 Level = LevelOf(EEffect::Lamps);
    static constexpr int32 MaxStreet[] = {0, 12, 24, 40}, MaxShops[] = {0, 4, 12, 18}, Shadowed[] = {0, 0, 4, 8};
    const float Night = Level > 0 ? 1.0f - CeSmooth(-3.0, 1.0, SunElevation) : 0.0f;
    if (Actor == nullptr)
    {
        return;
    }
    if (Level > 0)
    {
        // The dressing of w-city lights some posts itself; two lights at one lamp would be twice too bright.
        TInlineComponentArray<USpotLightComponent*> Others(Actor);
        for (USpotLightComponent* const Other : Others)
        {
            if (Other->IsVisible() && !Other->ComponentHasTag(TEXT("PWCityFx")))
            {
                Other->SetVisibility(false);
            }
        }
    }
    const auto Lamp = [Actor](TArray<FLamp>& Row, const int32 Index) -> USpotLightComponent*
    {
        while (Row.Num() <= Index)
        {
            Row.AddDefaulted();
        }
        USpotLightComponent* Light = Cast<USpotLightComponent>(Row[Index].Light.Get());
        if (Light == nullptr)
        {
            Light = NewObject<USpotLightComponent>(Actor, NAME_None, RF_Transient);
            Light->ComponentTags.Add(TEXT("PWCityFx"));
            Light->SetMobility(EComponentMobility::Movable);
            Light->SetUsingAbsoluteLocation(true);
            Light->SetUsingAbsoluteRotation(true);
            Light->SetupAttachment(Actor->GetRootComponent());
            Light->SetIntensityUnits(ELightUnits::Lumens);
            Light->SetCastShadows(false);
            Light->bUseTemperature = true;
            Light->RegisterComponent();
            Row[Index].Light = Light;
        }
        return Light;
    };
    const auto Rest = [](TArray<FLamp>& Row, const int32 From)
    {
        for (int32 I = From; I < Row.Num(); ++I)
        {
            if (ULocalLightComponent* const Light = Row[I].Light.Get(); Light != nullptr && Light->IsVisible())
            {
                Light->SetVisibility(false);
            }
        }
    };
    const double Reach = ReachOf(EEffect::Lamps, Level) * 100.0;
    const float Air = LevelOf(EEffect::LightShafts) > 0 ? 1.3f : 0.0f;
    const int32 Street = Night > 0.01f ? FMath::Min(Posts.Num(), MaxStreet[Level]) : 0;
    for (int32 I = 0; I < Street; ++I)
    {
        USpotLightComponent* const Light = Lamp(StreetLamps, I);
        // The lens of kit.street.lamp_post: 90 cm out over the street, 5.8 m up. 7,500 lumens put about 45 lux below it.
        const FVector At = Posts[I].GetLocation() + Posts[I].GetRotation().RotateVector(FVector(0.0, 90.0, 580.0));
        const float Fade = static_cast<float>(FMath::Clamp((Reach - FVector::Dist2D(At, Viewer)) / 2000.0, 0.0, 1.0));
        Light->SetWorldLocationAndRotation(At, FRotator(-90.0, 0.0, 0.0));
        Light->SetTemperature(2700.0f);
        Light->SetAttenuationRadius(2600.0f);
        Light->SetInnerConeAngle(40.0f);
        Light->SetOuterConeAngle(79.0f);
        Light->SetSourceRadius(10.0f);
        Light->SetVolumetricScatteringIntensity(Air);
        Light->SetIntensity(7500.0f * Night * Fade);
        Light->SetCastShadows(I < Shadowed[Level]);
        Light->SetVisibility(true);
    }
    Rest(StreetLamps, Street);

    // Under an awning is an open shop: its light falls out on the footpath. A stall has one lamp of its own.
    const int32 Tables = Night > 0.01f ? FMath::Min(Stalls.Num(), MaxShops[Level] / 3) : 0;
    const int32 Shops = Night > 0.01f ? FMath::Min(Awnings.Num(), MaxShops[Level] - Tables) : 0;
    for (int32 I = 0; I < Tables + Shops; ++I)
    {
        USpotLightComponent* const Light = Lamp(ShopLamps, I);
        const bool bTable = I < Tables;
        FVector At;
        FRotator Turn(-90.0, 0.0, 0.0);
        if (bTable)
        {
            At = Stalls[I] + FVector(0.0, 0.0, 200.0);
        }
        else
        {
            const FTransform& Awning = Awnings[I - Tables];
            const FVector Out = Awning.GetRotation().RotateVector(FVector(0.0, 1.0, 0.0));
            At = Awning.GetLocation() + Out * 25.0 - FVector(0.0, 0.0, 45.0);
            Turn = (Out * 0.75 - FVector(0.0, 0.0, 1.0)).Rotation();
        }
        const float Fade = static_cast<float>(FMath::Clamp((5500.0 - FVector::Dist2D(At, Viewer)) / 1500.0, 0.0, 1.0));
        Light->SetWorldLocationAndRotation(At, Turn);
        Light->SetTemperature(bTable ? 2700.0f : (FMath::FloorToInt32(FMath::Abs(At.X) / 100.0) % 5 == 0 ? 4200.0f : 3000.0f));
        Light->SetAttenuationRadius(bTable ? 600.0f : 900.0f);
        Light->SetInnerConeAngle(35.0f);
        Light->SetOuterConeAngle(75.0f);
        Light->SetSourceRadius(bTable ? 4.0f : 25.0f);
        Light->SetVolumetricScatteringIntensity(Air * 0.5f);
        Light->SetIntensity((bTable ? 380.0f : 950.0f) * Night * Fade);
        Light->SetVisibility(true);
    }
    Rest(ShopLamps, Tables + Shops);
}

void UPWCityEffects::UpdateParticles(const FVector& Viewer, const FRotator& Look3)
{
    AActor* const Actor = Root();
    const UPWCitySubsystem* const City = UPWCitySubsystem::Get(this);
    if (Actor == nullptr || City == nullptr || !Particles.IsValid())
    {
        return;
    }
    const int32 Level = LevelOf(EEffect::Particles);
    static constexpr float Shares[] = {0.0f, 0.35f, 0.65f, 1.0f};
    const float Share = Shares[Level];
    if (Level > 0)
    {
        const bool bStill = CeReduced(); // decoration rests; weather is information and stays, without the hopping drops
        const FVector Ahead = Viewer + FRotationMatrix(FRotator(0.0, Look3.Yaw, 0.0)).GetScaledAxis(EAxis::X) * 350.0;
        if (Weather.Rain > 0.01f)
        {
            Particles->Show(*Actor, EEmitter::Rain, 0, Viewer, Share * Weather.Rain, GroundZ);
            Particles->SetScalar(EEmitter::Rain, 0, TEXT("Clear"), bCovered ? 600.0f : 40.0f);
            if (!bStill && !bCovered && bGroundKnown)
            {
                Particles->Show(*Actor, EEmitter::Splash, 0, FVector(Ahead.X, Ahead.Y, GroundZ), Share * Weather.Rain, GroundZ);
            }
        }
        else if (!bStill && !bCovered)
        {
            if (bTreesNear)
            {
                Particles->Show(*Actor, EEmitter::Leaf, 0, Viewer, Share * 0.6f, GroundZ);
            }
            const float Low = CeSmooth(-1.0, 2.0, SunElevation) * (1.0f - CeSmooth(18.0, 32.0, SunElevation));
            Particles->Show(*Actor, EEmitter::Dust, 0, Viewer, Share * Low, GroundZ);
        }
        // Mist lies on water and grass before the sun is high, and a thin sheet of it after sunset.
        const float Mist = (bMorning ? CeSmooth(-8.0, -2.0, SunElevation) * (1.0f - CeSmooth(9.0, 20.0, SunElevation)) : 0.45f * (1.0f - CeSmooth(-4.0, 0.0, SunElevation))) * (1.0f - Weather.Rain);
        for (int32 I = 0; Mist > 0.02f && I < CeMistPlaces; ++I)
        {
            const FMistPlace Place = CeMistPlace(I);
            if (FVector2D::Distance(Place.At, FVector2D(Viewer)) > RowOf(EEmitter::Mist).ReachCm)
            {
                continue;
            }
            const PWCity::FSheetHit Sheet = Place.bWater ? City->GetStreamer()->WaterAt(Place.At.X, Place.At.Y) : City->GetStreamer()->GroundAt(Place.At.X, Place.At.Y);
            if (Sheet.bHit)
            {
                Particles->Show(*Actor, EEmitter::Mist, I, FVector(Place.At, Sheet.Z), Share * Mist, Sheet.Z);
            }
        }
        for (int32 I = 0; I < FMath::Min(Stalls.Num(), 2 * Level); ++I)
        {
            Particles->Show(*Actor, EEmitter::Steam, I, Stalls[I] + FVector(0.0, 0.0, 105.0), 1.0f, Stalls[I].Z);
        }
        for (int32 I = 0; I < Gates.Num(); ++I)
        {
            const FGate& Gate = Gates[I];
            if (Gate.Height <= 0.0 || bStill || FVector::Dist2D(Gate.Foot, Viewer) > RowOf(EEmitter::Mote).ReachCm)
            {
                continue;
            }
            Particles->Show(*Actor, EEmitter::Mote, I, Gate.Foot + FVector(0.0, 0.0, Gate.Height * 0.5), Share, Gate.Foot.Z);
            Particles->SetVector(EEmitter::Mote, I, TEXT("HalfBox"), FLinearColor(static_cast<float>(Gate.Width * 0.5), static_cast<float>(Gate.Width * 0.5), static_cast<float>(Gate.Height * 0.5), 0.0f));
            // As bright as the rift behind them (RENEWED_CITY.md 6): 3,000 by day, 300 in the blue hour, 45 candela a square metre at night.
            const float Dawn = CeSmooth(-9.0, -5.0, SunElevation), Day = CeSmooth(-5.0, 8.0, SunElevation);
            Particles->SetScalar(EEmitter::Mote, I, TEXT("Strength"), 45.0f * FMath::Pow(300.0f / 45.0f, Dawn) * FMath::Pow(10.0f, Day));
            Particles->SetVector(EEmitter::Mote, I, TEXT("Colour"), Gate.bTamed ? FLinearColor(0.028f, 0.638f, 0.552f) : FLinearColor(0.254f, 0.078f, 0.745f));
        }
    }
    Particles->End();
}

void UPWCityEffects::WriteCollection(const FVector& Viewer)
{
    UWorld* const World = GetWorld();
    if (UMaterialParameterCollectionInstance* const Values = Shared != nullptr ? World->GetParameterCollectionInstance(Shared) : nullptr)
    {
        const int32 Relief = LevelOf(EEffect::Displacement), Coat = LevelOf(EEffect::ClearCoat);
        // With real lamps in front of the shops the panes need not shine for them: rooms 3 to 12, shops 12 to 25 candela a square metre.
        Values->SetScalarParameterValue(TEXT("LampScale"), LevelOf(EEffect::Lamps) > 0 ? 0.45f : 1.0f);
        Values->SetScalarParameterValue(TEXT("Relief"), Relief > 0 ? 1.0f : 0.0f);
        Values->SetScalarParameterValue(TEXT("ReliefReach"), static_cast<float>(ReachOf(EEffect::Displacement, Relief) * 100.0));
        Values->SetScalarParameterValue(TEXT("Coat"), Coat > 0 ? 1.0f : 0.0f);
        Values->SetScalarParameterValue(TEXT("CoatReach"), static_cast<float>(ReachOf(EEffect::ClearCoat, Coat) * 100.0));
        const bool bOn = Mirror.IsValid() && Mirror->IsOn();
        FLinearColor Place(0.0f, 0.0f, 0.0f, 0.0f); // X, Y, height of the water, radius
        if (bOn)
        {
            const FMirrorSite& Site = MirrorSites()[Mirror->GetSite()];
            Place = FLinearColor(static_cast<float>(Site.At.X), static_cast<float>(Site.At.Y), static_cast<float>(Mirror->GetWaterZ()), static_cast<float>(Site.WaterRadius));
        }
        Values->SetVectorParameterValue(TEXT("MirrorPlace"), Place);
        Values->SetScalarParameterValue(TEXT("Mirror"), bOn ? 1.0f : 0.0f);
    }
    if (UMaterialParameterCollectionInstance* const Values = WeatherSet != nullptr ? World->GetParameterCollectionInstance(WeatherSet) : nullptr)
    {
        Values->SetScalarParameterValue(TEXT("Wetness"), Weather.Wet);
    }
}

void UPWCityEffects::AfterActors(UWorld* const World, ELevelTick, const float DeltaTime)
{
    if (World != GetWorld())
    {
        return;
    }
    // The camera has moved for this frame, so whatever follows it does not lag behind.
    const APlayerController* const Controller = World->GetFirstPlayerController();
    if (Controller == nullptr || Controller->PlayerCameraManager == nullptr)
    {
        return;
    }
    const FMinimalViewInfo View = Controller->PlayerCameraManager->GetCameraCacheView();
    ApplyLens(View, DeltaTime);
    const UPWCitySubsystem* const City = UPWCitySubsystem::Get(this);
    AActor* const Actor = Root();
    if (City == nullptr || Actor == nullptr)
    {
        return;
    }
    LookAround(View.Location);
    UpdateLamps(View.Location);
    UpdateParticles(View.Location, View.Rotation);
    const FIntPoint Screen = GEngine != nullptr && GEngine->GameViewport != nullptr && GEngine->GameViewport->Viewport != nullptr ? GEngine->GameViewport->Viewport->GetSizeXY() : FIntPoint::ZeroValue;
    Mirror->Update(*Actor, *City->GetStreamer(), View, Screen, LevelOf(EEffect::Mirror));
    WriteCollection(View.Location);
}

FString UPWCityEffects::Describe() const
{
    FString Out = FString::Printf(TEXT("look %s (sun %.1f, EV %.1f to %.1f), rain %.2f, wet %.2f, overcast %.2f; "), PWCityLook::KeyName(PWCityLook::Nearest({SunElevation, bMorning, Month, Weather.Overcast})),
                                  SunElevation, Look.EvMin, Look.EvMax, Weather.Rain, Weather.Wet, Weather.Overcast);
    for (int32 I = 0; I < EffectCount; ++I)
    {
        const EEffect Which = static_cast<EEffect>(I);
        const int32 Level = LevelOf(Which);
        Out += FString::Printf(TEXT("%s %d"), EffectName(Which), Level);
        if (ReachOf(Which, Level) > 0.0)
        {
            Out += FString::Printf(TEXT(" to %.0f m"), ReachOf(Which, Level));
        }
        Out += TEXT(", ");
    }
    const auto Lit = [](const TArray<FLamp>& Row)
    {
        int32 Count = 0;
        for (const FLamp& One : Row)
        {
            Count += One.Light.IsValid() && One.Light->IsVisible() ? 1 : 0;
        }
        return Count;
    };
    Out += FString::Printf(TEXT("%d street lights, %d shop lights, %d particle emitters, mirror %s at height %.0f, %s, ground %.0f, trees %d, %d stalls"), Lit(StreetLamps), Lit(ShopLamps),
                           Particles.IsValid() ? Particles->NumShown() : 0, Mirror.IsValid() && Mirror->IsOn() ? MirrorSites()[Mirror->GetSite()].Name : TEXT("off"),
                           Mirror.IsValid() ? Mirror->GetWaterZ() : 0.0, bCovered ? TEXT("covered") : TEXT("open sky"), GroundZ, bTreesNear ? 1 : 0, Stalls.Num());
    return Out;
}
