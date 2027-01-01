#include "PerfectWorldPlaceMood.h"

#include "Camera/PlayerCameraManager.h"
#include "Components/DirectionalLightComponent.h"
#include "Components/ExponentialHeightFogComponent.h"
#include "Components/InstancedStaticMeshComponent.h"
#include "Components/LightComponent.h"
#include "Components/LocalLightComponent.h"
#include "Components/SkyLightComponent.h"
#include "Components/StaticMeshComponent.h"
#include "Components/VolumetricCloudComponent.h"
#include "Engine/DirectionalLight.h"
#include "Engine/Engine.h"
#include "Engine/ExponentialHeightFog.h"
#include "Engine/GameViewportClient.h"
#include "Engine/PostProcessVolume.h"
#include "Engine/SkyLight.h"
#include "Engine/StaticMesh.h"
#include "Engine/TextureCube.h"
#include "Engine/World.h"
#include "EngineUtils.h"
#include "GameFramework/PlayerController.h"
#include "HAL/IConsoleManager.h"
#include "Materials/MaterialInstanceDynamic.h"
#include "Materials/MaterialParameterCollection.h"
#include "Materials/MaterialParameterCollectionInstance.h"
#include "PerfectWorldPresentationSettings.h"
#include "UnrealClient.h"

#define LOCTEXT_NAMESPACE "PerfectWorldPlace"

DEFINE_LOG_CATEGORY_STATIC(LogPWPlaceMood, Log, All);

namespace PWPlaceMood
{
namespace
{
TAutoConsoleVariable<int32> CVarMood(TEXT("pw.Place.Mood"), 0, TEXT("Light and weather of a place of its own: 0 day, 1 golden evening, 2 rainy night. Key T."));
TAutoConsoleVariable<int32> CVarAll(TEXT("pw.Place.Fx.All"), 1, TEXT("0 switches every graphics effect of the place off. Key G."));
TAutoConsoleVariable<int32> CVarLens(TEXT("pw.Place.Lens"), 0, TEXT("1 holds the close look of the right mouse button, for pictures."));
#define PM_SWITCH(Name, Help) TAutoConsoleVariable<int32> CVar##Name(TEXT("pw.Place.Fx." #Name), 1, TEXT(Help))
PM_SWITCH(Displacement, "Real relief of brick joints, setts and paving near the eye.");
PM_SWITCH(ClearCoat, "Lacquer over paint: taxis, buses, railings, doors.");
PM_SWITCH(AmbientOcclusion, "Soft dark where things meet: short range occlusion on the screen and in the maps.");
PM_SWITCH(HdriSky, "The measured sky, seen and as light. 0 is the engine's computed sky.");
PM_SWITCH(Roughness, "Worn and dull patches from the roughness maps, and puddles. 0 is one even roughness.");
PM_SWITCH(PlanarReflection, "The true mirror on the tank. 0 leaves the engine's own reflections.");
PM_SWITCH(Particles, "Rain, splashes, falling leaves, dust in the light, mist on the water.");
PM_SWITCH(LightShafts, "Lit air: beams of the sun, halos of the lamps.");
PM_SWITCH(DepthOfField, "The soft background of the close look.");
PM_SWITCH(Grading, "Colour of shadows and lights, contrast, warmth.");
PM_SWITCH(Scatter, "Grass, fallen leaves and plants that are strewn by rule.");
PM_SWITCH(Pbr, "All maps of the surfaces. 0 is every surface in its one mean colour.");
PM_SWITCH(Emissive, "Burning lamp globes and lit rooms after dark.");
PM_SWITCH(MotionBlur, "Light blur of what moves on the screen.");
#undef PM_SWITCH
TAutoConsoleVariable<int32>* const PmSwitches[] = {&CVarDisplacement, &CVarClearCoat, &CVarAmbientOcclusion, &CVarHdriSky, &CVarRoughness, &CVarPlanarReflection, &CVarParticles,
                                                   &CVarLightShafts, &CVarDepthOfField, &CVarGrading, &CVarScatter, &CVarPbr, &CVarEmissive, &CVarMotionBlur};
static_assert(UE_ARRAY_COUNT(PmSwitches) == FxCount, "one switch for each effect");

/** One mood in numbers. Light in lux, exposure in EV100. */
struct FMoodRow
{
    double Pitch, Yaw;                  // where the sun's light goes
    float SunLux, SunAngle, SkyLux;
    double PictureSunU;                 // where the sun stands in the sky's picture, 0..1 from its left edge (Tools/Art/textures/pack_sky_dome.py)
    FLinearColor SkyTint;               // on what one sees and what lights
    float Clouded;                      // 0 the picture alone .. 1 a moving ceiling of cloud
    float DiscLuminance, Halo;          // the sun one sees; its glow round it
    float EvMin, EvMax, Bias;
    float RoomShift;                    // stops darker than by day, indoors
    float Density, Falloff, Extinction, SunInAir, SkyInAir;
    FColor AirColour;
    float Warmth, Saturation, Contrast, Bloom, Vignette;
    FLinearColor Shadows, Mids, Highs;
    float Wet, Rain, Night;
};
const FMoodRow PmMoods[MoodCount] = {
    // Day: a dry month's afternoon, clear with a little haze.
    {-41.0, -36.0, 95000.0f, 0.8f, 13500.0f, 0.5991, {1.10f, 1.00f, 0.90f}, 0.0f, 9.0e5f, 1.0f, 12.5f, 14.2f, 0.45f, 0.0f, 0.006f, 0.12f, 1.0f, 2.2f, 1.0f, {236, 238, 240},
     6350.0f, 1.03f, 1.07f, 0.35f, 0.22f, {0.93f, 0.985f, 1.06f}, {1.0f, 1.0f, 0.99f}, {1.045f, 1.01f, 0.95f}, 0.0f, 0.0f, 0.0f},
    // Golden evening: the sun ten degrees up in the west-south-west.
    {-10.5, -21.0, 105000.0f, 0.9f, 4600.0f, 0.6001, {1.06f, 0.98f, 0.92f}, 0.0f, 4.0e5f, 1.6f, 10.2f, 12.2f, 0.20f, 1.0f, 0.016f, 0.14f, 1.6f, 4.5f, 1.0f, {255, 238, 214},
     6900.0f, 1.07f, 1.09f, 0.55f, 0.30f, {0.92f, 0.96f, 1.09f}, {1.03f, 1.0f, 0.95f}, {1.09f, 1.0f, 0.87f}, 0.0f, 0.0f, 0.0f},
    // Rainy night: the last blue of the dusk over a town full of lamps.
    {-35.0, 20.0, 0.0f, 5.0f, 2.2f, 0.2827, {0.36f, 0.62f, 1.45f}, 1.0f, 0.0f, 0.0f, 2.5f, 4.6f, 0.0f, 2.4f, 0.020f, 0.10f, 1.8f, 1.0f, 0.8f, {225, 234, 250},
     6300.0f, 0.98f, 1.08f, 0.75f, 0.34f, {0.86f, 0.96f, 1.16f}, {1.0f, 1.0f, 1.0f}, {1.05f, 1.0f, 0.93f}, 1.0f, 0.85f, 1.0f},
};
} // namespace

bool IsOn(const EFx Which)
{
    return CVarAll.GetValueOnGameThread() != 0 && PmSwitches[static_cast<int32>(Which)]->GetValueOnGameThread() != 0;
}

int32 Mood()
{
    return FMath::Clamp(CVarMood.GetValueOnGameThread(), 0, MoodCount - 1);
}

FText MoodName(const int32 Which)
{
    return Which == 0 ? LOCTEXT("Day", "Day") : Which == 1 ? LOCTEXT("Golden", "Golden evening") : LOCTEXT("RainNight", "Rainy night");
}

bool IsUnderRoof(const TArray<FVector4>& Rooms, const double TurnDegrees, const double TopZ, const FVector& Point)
{
    const double C = FMath::Cos(FMath::DegreesToRadians(TurnDegrees)), S = FMath::Sin(FMath::DegreesToRadians(TurnDegrees));
    for (const FVector4& Room : Rooms)
    {
        const double X = Point.X - Room.X, Y = Point.Y - Room.Y;
        if (Point.Z < TopZ && FMath::Abs(X * C + Y * S) < Room.Z && FMath::Abs(Y * C - X * S) < Room.W)
        {
            return true;
        }
    }
    return false;
}

TArray<FVector4> NearestRooms(const TArray<FVector4>& Rooms, const double TurnDegrees, const FVector& Point, const int32 Count)
{
    const double C = FMath::Cos(FMath::DegreesToRadians(TurnDegrees)), S = FMath::Sin(FMath::DegreesToRadians(TurnDegrees));
    const auto Far = [&](const FVector4& Room)
    {
        const double X = Point.X - Room.X, Y = Point.Y - Room.Y;
        return FVector2D(FMath::Max(0.0, FMath::Abs(X * C + Y * S) - Room.Z), FMath::Max(0.0, FMath::Abs(Y * C - X * S) - Room.W)).SizeSquared();
    };
    TArray<FVector4> Sorted = Rooms;
    Sorted.StableSort([&](const FVector4& A, const FVector4& B) { return Far(A) < Far(B); });
    Sorted.SetNum(FMath::Min(Sorted.Num(), Count));
    return Sorted;
}
} // namespace PWPlaceMood

using namespace PWPlaceMood;

APWPlaceMood::APWPlaceMood()
{
    PrimaryActorTick.bCanEverTick = true;
    PrimaryActorTick.TickGroup = TG_PostUpdateWork; // the camera has moved for this frame
    SetRootComponent(CreateDefaultSubobject<USceneComponent>(TEXT("Root")));
}

APWPlaceMood* APWPlaceMood::Get(const UWorld* const World)
{
    for (TActorIterator<APWPlaceMood> It(World); It; ++It)
    {
        return *It;
    }
    return nullptr;
}

void APWPlaceMood::SetConsole(const TCHAR* const Name, const FString& Value)
{
    IConsoleVariable* const Variable = IConsoleManager::Get().FindConsoleVariable(Name);
    if (Variable == nullptr)
    {
        UE_LOG(LogPWPlaceMood, Warning, TEXT("This engine has no %s."), Name);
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

void APWPlaceMood::BeginPlay()
{
    Super::BeginPlay();
    for (TActorIterator<AActor> It(GetWorld()); It; ++It)
    {
        AActor* const Actor = *It;
        if (ADirectionalLight* const Light = Cast<ADirectionalLight>(Actor)) { Sun = Light; }
        else if (ASkyLight* const Light2 = Cast<ASkyLight>(Actor)) { Sky = Light2; }
        else if (AExponentialHeightFog* const Air = Cast<AExponentialHeightFog>(Actor)) { Fog = Air; }
        else if (Actor->FindComponentByClass<UVolumetricCloudComponent>() != nullptr) { Clouds = Actor; }
        else if (APostProcessVolume* const Look = Cast<APostProcessVolume>(Actor); Look != nullptr && !Look->bUnbound)
        {
            RoomLooks.Add({Look, Look->Settings.AutoExposureMinBrightness, Look->Settings.AutoExposureMaxBrightness, Look->Settings.AutoExposureBias});
        }
        else if (Actor->ActorHasTag(TEXT("PWDome"))) { Dome = Actor->FindComponentByClass<UStaticMeshComponent>(); }
        else if (ULocalLightComponent* const Lamp = Actor->FindComponentByClass<ULocalLightComponent>())
        {
            Lamps.Add({Lamp, Lamp->Intensity, Actor->ActorHasTag(TEXT("PWStreet")), Actor->ActorHasTag(TEXT("PWDay")), Lamp->CastShadows != 0 || Actor->ActorHasTag(TEXT("PWStreet"))});
            Lamp->SetCastShadows(false);
        }
        if (Actor->ActorHasTag(TEXT("PWWater")))
        {
            Surface = Actor->FindComponentByClass<UStaticMeshComponent>();
        }
        if (Actor->ActorHasTag(TEXT("PWScatter")))
        {
            Scattered.Add(Actor->FindComponentByClass<UPrimitiveComponent>());
        }
        // Petals fall only from what flowers.
        const UStaticMeshComponent* const Piece = Actor->FindComponentByClass<UStaticMeshComponent>();
        const FString PieceName = Piece != nullptr && Piece->GetStaticMesh() != nullptr ? Piece->GetStaticMesh()->GetName() : FString();
        if (PieceName.Contains(TEXT("mahakaran_tree_radha")) || PieceName.Contains(TEXT("mahakaran_tree_krishna")) || PieceName.Contains(TEXT("mahakaran_tree_front_d")))
        {
            if (const UInstancedStaticMeshComponent* const Many = Cast<UInstancedStaticMeshComponent>(Piece))
            {
                for (int32 I = 0; I < Many->GetInstanceCount(); ++I)
                {
                    FTransform Place;
                    Many->GetInstanceTransform(I, Place, true);
                    Trees.Add(Place.GetLocation());
                }
            }
            else
            {
                Trees.Add(Actor->GetActorLocation());
            }
        }
    }
    if (Dome != nullptr)
    {
        DomePaint = Dome->CreateAndSetMaterialInstanceDynamic(0);
    }
    Volume = GetWorld()->SpawnActor<APostProcessVolume>();
    if (Volume != nullptr)
    {
        Volume->bUnbound = true;
        Volume->Priority = 1.0f; // over the level's own look, under the rooms'
    }
    Particles = MakeUnique<PWCityFx::FParticles>();
    Mirror = MakeUnique<PWCityFx::FMirror>();
    TArray<TObjectPtr<AActor>> Small;
    for (const TWeakObjectPtr<UPrimitiveComponent>& Set : Scattered)
    {
        if (Set.IsValid())
        {
            Small.Add(Set->GetOwner());
        }
    }
    Mirror->LeaveOut(Small);
    // Costs that nobody sees at this size of place: fewer shadow rays for small lamps, a smaller air grid.
    SetConsole(TEXT("r.Shadow.Virtual.SMRT.RayCountLocal"), TEXT("2"));
    SetConsole(TEXT("r.Shadow.Virtual.SMRT.SamplesPerRayLocal"), TEXT("4"));
    SetConsole(TEXT("r.Shadow.Virtual.SMRT.RayCountDirectional"), TEXT("4"));
    SetConsole(TEXT("r.VolumetricFog.GridPixelSize"), TEXT("12"));
    SetConsole(TEXT("r.VolumetricFog.GridSizeZ"), TEXT("80"));
    // Bounced light at the engine's own 60-frames setting ("High"); measured on an RTX 4060 in the hall and the garden, no visible loss.
    static const TCHAR* const Lighter[][2] = {{TEXT("r.TSR.History.ScreenPercentage"), TEXT("100")},
                                              {TEXT("r.TSR.History.UpdateQuality"), TEXT("2")},
                                              {TEXT("r.TSR.RejectionAntiAliasingQuality"), TEXT("1")},
                                              {TEXT("r.Lumen.TraceMeshSDFs.Allow"), TEXT("0")},
                                              {TEXT("r.LumenScene.DirectLighting.MaxLightsPerTile"), TEXT("4")},
                                              {TEXT("r.LumenScene.DirectLighting.UpdateFactor"), TEXT("64")},
                                              {TEXT("r.LumenScene.Radiosity.UpdateFactor"), TEXT("128")},
                                              {TEXT("r.LumenScene.Radiosity.ProbeSpacing"), TEXT("8")},
                                              {TEXT("r.Lumen.ScreenProbeGather.DownsampleFactor"), TEXT("32")},
                                              {TEXT("r.Lumen.ScreenProbeGather.NumAdaptiveProbes"), TEXT("16")},
                                              {TEXT("r.Lumen.ScreenProbeGather.RadianceCache.ProbeResolution"), TEXT("16")},
                                              {TEXT("r.Lumen.ScreenProbeGather.RadianceCache.NumProbesToTraceBudget"), TEXT("100")},
                                              {TEXT("r.Lumen.ScreenProbeGather.StochasticInterpolation"), TEXT("1")},
                                              {TEXT("r.Lumen.Reflections.DownsampleFactor"), TEXT("2")},
                                              {TEXT("r.Lumen.Reflections.ScreenSpaceReconstruction.NumSamples"), TEXT("3")},
                                              {TEXT("r.DistanceFieldShadowing"), TEXT("0")}, // the virtual shadow map reaches as far as one can see here
                                              {TEXT("r.NumBufferedOcclusionQueries"), TEXT("2")}};
    // Two thirds of the pixels each way, joined to the full picture by TSR; frames in step with a 60 Hz screen. A number given at the start stays.
    const auto Unset = [](const TCHAR* const Name)
    {
        const IConsoleVariable* const Var = IConsoleManager::Get().FindConsoleVariable(Name);
        return Var != nullptr && Var->GetFloat() <= 0.0f;
    };
    if (Unset(TEXT("r.ScreenPercentage")))
    {
        SetConsole(TEXT("r.ScreenPercentage"), TEXT("67"));
    }
    if (Unset(TEXT("t.MaxFPS")))
    {
        SetConsole(TEXT("t.MaxFPS"), TEXT("60"));
    }
    for (const auto& Pair : Lighter)
    {
        SetConsole(Pair[0], Pair[1]);
    }
    SetConsole(TEXT("r.Lumen.ScreenProbeGather.ShortRangeAO.MaxMultibounceAlbedo"), TEXT("0.2")); // corners of pale rooms stay dark
    SetConsole(TEXT("r.MotionBlurQuality"), TEXT("3"));
    SetConsole(TEXT("r.DepthOfFieldQuality"), TEXT("2"));
    UE_LOG(LogPWPlaceMood, Display, TEXT("PLACEMOOD ready: %d lamps, %d strewn sets, %d trees, dome %d, skies %d, rooms %d"), Lamps.Num(), Scattered.Num(), Trees.Num(), Dome != nullptr ? 1 : 0,
           Skies.Num(), Rooms.Num());
}

void APWPlaceMood::EndPlay(const EEndPlayReason::Type Reason)
{
    Particles.Reset();
    Mirror.Reset();
    for (const TPair<FString, FString>& Old : Before)
    {
        if (IConsoleVariable* const Variable = IConsoleManager::Get().FindConsoleVariable(*Old.Key))
        {
            Variable->Set(*Old.Value, ECVF_SetByCode);
        }
    }
    Before.Reset();
    Super::EndPlay(Reason);
}

void APWPlaceMood::Say(const FText& Text)
{
    Notice = Text;
    NoticeSeconds = 3.5f;
}

void APWPlaceMood::NextMood()
{
    const int32 Next = (Mood() + 1) % MoodCount;
    CVarMood->Set(Next, ECVF_SetByConsole);
    Say(MoodName(Next));
    const APlayerController* const Player = GetWorld()->GetFirstPlayerController();
    if (Player != nullptr && Player->PlayerCameraManager != nullptr)
    {
        Player->PlayerCameraManager->StartCameraFade(1.0f, 0.0f, 0.9f, FLinearColor::Black); // the light of Lumen needs a moment to follow
    }
}

void APWPlaceMood::SetAllEffects(const bool bOn)
{
    CVarAll->Set(bOn ? 1 : 0, ECVF_SetByConsole);
    Say(bOn ? LOCTEXT("FxOn", "All graphics effects ON") : LOCTEXT("FxOff", "All graphics effects OFF"));
}

void APWPlaceMood::ToggleAllEffects()
{
    SetAllEffects(CVarAll.GetValueOnGameThread() == 0);
}

void APWPlaceMood::Write(const TCHAR* const Name, const float Value) const
{
    if (UMaterialParameterCollectionInstance* const Values = Effects != nullptr ? GetWorld()->GetParameterCollectionInstance(Effects) : nullptr)
    {
        Values->SetScalarParameterValue(Name, Value);
    }
}

void APWPlaceMood::Apply()
{
    const FMoodRow& Row = PmMoods[Mood()];
    Write(TEXT("Relief"), IsOn(EFx::Displacement) ? 1.0f : 0.0f);
    Write(TEXT("Coat"), IsOn(EFx::ClearCoat) ? 1.0f : 0.0f);
    Write(TEXT("Occlusion"), IsOn(EFx::AmbientOcclusion) ? 1.0f : 0.0f);
    Write(TEXT("RoughDetail"), IsOn(EFx::Roughness) ? 1.0f : 0.0f);
    Write(TEXT("Pbr"), IsOn(EFx::Pbr) ? 1.0f : 0.0f);
    Write(TEXT("Night"), IsOn(EFx::Emissive) ? Row.Night : 0.0f);
    Write(TEXT("Rain"), IsOn(EFx::Particles) ? Row.Rain : 0.0f);
    if (UMaterialParameterCollectionInstance* const Values = Effects != nullptr ? GetWorld()->GetParameterCollectionInstance(Effects) : nullptr)
    {
        const double Turn = FMath::DegreesToRadians(RoomTurn);
        Values->SetVectorParameterValue(TEXT("DryTurn"), FLinearColor(FMath::Cos(Turn), FMath::Sin(Turn), RoomTop, 0.0));
    }
    if (UMaterialParameterCollectionInstance* const Values = Weather != nullptr ? GetWorld()->GetParameterCollectionInstance(Weather) : nullptr)
    {
        Values->SetScalarParameterValue(TEXT("Wetness"), Row.Wet);
    }
    for (const TWeakObjectPtr<UPrimitiveComponent>& Piece : Scattered)
    {
        if (Piece.IsValid())
        {
            Piece->SetVisibility(IsOn(EFx::Scatter));
        }
    }
    SetConsole(TEXT("r.Lumen.ScreenProbeGather.ShortRangeAO"), IsOn(EFx::AmbientOcclusion) ? TEXT("1") : TEXT("0"));
    ApplyLight();
}

void APWPlaceMood::WriteRooms(const FVector& Eye)
{
    UMaterialParameterCollectionInstance* const Values = Effects != nullptr ? GetWorld()->GetParameterCollectionInstance(Effects) : nullptr;
    if (Values == nullptr)
    {
        return;
    }
    static const TCHAR* const Names[] = {TEXT("DryA"), TEXT("DryB"), TEXT("DryC"), TEXT("DryD")};
    const TArray<FVector4> Near = Rooms.Num() > 4 ? NearestRooms(Rooms, RoomTurn, Eye, 4) : Rooms;
    for (int32 I = 0; I < 4; ++I)
    {
        const FVector4 Room = Near.IsValidIndex(I) ? Near[I] : FVector4(0.0, 0.0, -1.0, -1.0);
        Values->SetVectorParameterValue(Names[I], FLinearColor(Room.X, Room.Y, Room.Z, Room.W));
    }
}

void APWPlaceMood::ApplyLight()
{
    const int32 Now = Mood();
    const FMoodRow& Row = PmMoods[Now];
    const bool bPicture = IsOn(EFx::HdriSky) && Dome != nullptr && Skies.IsValidIndex(Now) && Skies[Now] != nullptr;
    const bool bAir = IsOn(EFx::LightShafts);
    // The picture's sun is turned to where the light comes from. A bearing in the picture is (2 u - 1) half turns from its middle, which looks along -Y.
    const double PictureYaw = (2.0 * Row.PictureSunU - 1.0) * 180.0 - 90.0;
    const float Turn = static_cast<float>(FRotator::NormalizeAxis(PictureYaw - (Row.Yaw + 180.0)));
    if (UDirectionalLightComponent* const Light = Sun != nullptr ? Cast<UDirectionalLightComponent>(Sun->GetLightComponent()) : nullptr)
    {
        Sun->SetActorRotation(FRotator(Row.Pitch, Row.Yaw, 0.0));
        Light->SetIntensity(Row.SunLux);
        Light->SetVisibility(Row.SunLux > 0.0f);
        Light->SetLightSourceAngle(Row.SunAngle);
        Light->SetVolumetricScatteringIntensity(Row.SunInAir);
        Light->SetEnableLightShaftBloom(bAir && Row.SunLux > 0.0f);
        Light->SetBloomScale(0.10f);
        Light->SetBloomThreshold(0.0f);
        Light->SetBloomMaxBrightness(60.0f);
        Light->SetBloomTint(Now == 1 ? FColor(255, 190, 120) : FColor(255, 240, 215));
        Light->SetOcclusionDepthRange(100000.0f);
    }
    if (USkyLightComponent* const Light = Sky != nullptr ? Sky->GetLightComponent() : nullptr)
    {
        if (bPicture)
        {
            Light->SetRealTimeCapture(false);
            Light->SourceType = SLS_SpecifiedCubemap;
            Light->SetSourceCubemapAngle(Turn);
            Light->SetCubemap(Skies[Now]);
            Light->SetLightColor(Row.SkyTint);
            Light->SetIntensity(Row.SkyLux);
            Light->SetCaptureIsDirty();
        }
        else
        {
            Light->SourceType = SLS_CapturedScene;
            Light->SetSourceCubemapAngle(0.0f);
            Light->SetLightColor(FLinearColor::White);
            Light->SetRealTimeCapture(true);
            Light->SetIntensity(Now == 2 ? 0.0f : 1.35f); // the computed sky has no light of its own at night
            Light->RecaptureSky();
        }
        Light->SetVolumetricScatteringIntensity(Row.SkyInAir);
    }
    if (Dome != nullptr && DomePaint != nullptr)
    {
        Dome->SetVisibility(bPicture);
        if (bPicture)
        {
            const FVector ToSun = -FRotator(Row.Pitch, Row.Yaw, 0.0).Vector();
            DomePaint->SetTextureParameterValue(TEXT("Sky"), Skies[Now]);
            DomePaint->SetScalarParameterValue(TEXT("Lux"), Row.SkyLux);
            DomePaint->SetScalarParameterValue(TEXT("Turn"), FMath::DegreesToRadians(Turn));
            DomePaint->SetVectorParameterValue(TEXT("SkyTint"), Row.SkyTint);
            DomePaint->SetVectorParameterValue(TEXT("ToSun"), FLinearColor(ToSun.X, ToSun.Y, ToSun.Z, 0.0f));
            DomePaint->SetScalarParameterValue(TEXT("Disc"), Row.DiscLuminance);
            DomePaint->SetScalarParameterValue(TEXT("Halo"), Row.Halo);
            DomePaint->SetScalarParameterValue(TEXT("Clouded"), Row.Clouded);
        }
    }
    if (Clouds != nullptr)
    {
        Clouds->SetActorHiddenInGame(Row.Night > 0.5f || bPicture); // the dome has clouds of its own
    }
    if (UExponentialHeightFogComponent* const Air = Fog != nullptr ? Fog->GetComponent() : nullptr)
    {
        Air->SetFogDensity(Row.Density);
        Air->SetFogHeightFalloff(Row.Falloff);
        Air->SetVolumetricFog(bAir);
        Air->SetVolumetricFogDistance(16000.0f);
        Air->SetVolumetricFogExtinctionScale(Row.Extinction);
        Air->SetVolumetricFogScatteringDistribution(Now == 1 ? 0.55f : 0.40f);
        Air->SetVolumetricFogAlbedo(Row.AirColour);
    }
    for (const FLamp& Lamp : Lamps)
    {
        if (ULightComponent* const Light = Lamp.Light.Get())
        {
            const bool bBurns = Lamp.bDay || Row.Night > 0.5f;
            Light->SetVisibility(bBurns);
            Light->SetVolumetricScatteringIntensity(!bAir ? 0.0f : Lamp.bStreet ? 1.6f : 0.25f);
        }
    }
    for (const FRoomLook& Room : RoomLooks)
    {
        if (APostProcessVolume* const Look = Room.Volume.Get())
        {
            Look->Settings.AutoExposureMinBrightness = Room.Min - Row.RoomShift;
            Look->Settings.AutoExposureMaxBrightness = Room.Max - Row.RoomShift;
        }
    }
}

void APWPlaceMood::ApplyLens(const float DeltaSeconds, const FMinimalViewInfo& View)
{
    if (Volume == nullptr)
    {
        return;
    }
    const FMoodRow& Row = PmMoods[Mood()];
    FPostProcessSettings& Lens = Volume->Settings;
    Lens = FPostProcessSettings();
    const auto Set = [](auto& Field, const auto& Value) { Field = Value; };
#define PM_SET(Name, Value) Lens.bOverride_##Name = true; Set(Lens.Name, Value)
    PM_SET(AutoExposureMinBrightness, Row.EvMin);
    PM_SET(AutoExposureMaxBrightness, Row.EvMax);
    PM_SET(AutoExposureBias, Row.Bias);
    const bool bGrade = IsOn(EFx::Grading);
    PM_SET(WhiteTemp, bGrade ? Row.Warmth : 6500.0f);
    PM_SET(ColorSaturation, bGrade ? FVector4(1.0, 1.0, 1.0, Row.Saturation) : FVector4(1.0, 1.0, 1.0, 1.0));
    PM_SET(ColorContrast, bGrade ? FVector4(1.0, 1.0, 1.0, Row.Contrast) : FVector4(1.0, 1.0, 1.0, 1.0));
    PM_SET(ColorGainShadows, bGrade ? FVector4(Row.Shadows.R, Row.Shadows.G, Row.Shadows.B, 1.0) : FVector4(1.0, 1.0, 1.0, 1.0));
    PM_SET(ColorGainMidtones, bGrade ? FVector4(Row.Mids.R, Row.Mids.G, Row.Mids.B, 1.0) : FVector4(1.0, 1.0, 1.0, 1.0));
    PM_SET(ColorGainHighlights, bGrade ? FVector4(Row.Highs.R, Row.Highs.G, Row.Highs.B, 1.0) : FVector4(1.0, 1.0, 1.0, 1.0));
    PM_SET(VignetteIntensity, bGrade ? Row.Vignette : 0.0f);
    PM_SET(BloomIntensity, Row.Bloom);
    const bool bOcclusion = IsOn(EFx::AmbientOcclusion);
    PM_SET(LumenAmbientOcclusionIntensity, bOcclusion ? 1.0f : 0.0f);
    PM_SET(AmbientOcclusionIntensity, bOcclusion ? 0.8f : 0.0f);
    PM_SET(AmbientOcclusionRadius, 120.0f);

    const bool bBlur = IsOn(EFx::MotionBlur) && !UPerfectWorldPresentationSettings::Get().IsReducedMotion() && UPerfectWorldPresentationSettings::Get().IsMotionBlurAllowed();
    PM_SET(MotionBlurAmount, bBlur ? 0.35f : 0.0f);
    PM_SET(MotionBlurMax, 3.0f);
    PM_SET(MotionBlurTargetFPS, 60);

    // The close look. The view narrows like an eye that attends to one thing; only then is the rest soft.
    APlayerController* const Player = GetWorld()->GetFirstPlayerController();
    const bool bClose = bLensHeld || CVarLens.GetValueOnGameThread() != 0;
    LensIn = FMath::FInterpTo(LensIn, bClose ? 1.0f : 0.0f, DeltaSeconds, 9.0f);
    if (LensIn > 0.01f)
    {
        double Distance = 60000.0;
        FHitResult Hit;
        FCollisionQueryParams Query(FName(TEXT("PWPlaceLens")), true, Player != nullptr ? Player->GetPawn() : nullptr);
        if (GetWorld()->LineTraceSingleByChannel(Hit, View.Location, View.Location + View.Rotation.Vector() * 60000.0, ECC_Visibility, Query))
        {
            Distance = Hit.Distance;
        }
        Focus = FMath::FInterpTo(Focus, FMath::Clamp(Distance, 30.0, 60000.0), DeltaSeconds, 7.0f);
        if (IsOn(EFx::DepthOfField))
        {
            PM_SET(DepthOfFieldFstop, FMath::Lerp(16.0f, 1.8f, LensIn));
            PM_SET(DepthOfFieldFocalDistance, static_cast<float>(Focus));
            PM_SET(DepthOfFieldSensorWidth, 36.0f);
        }
    }
#undef PM_SET
    if (Player != nullptr && Player->PlayerCameraManager != nullptr)
    {
        if (LensIn > 0.01f)
        {
            Player->PlayerCameraManager->UnlockFOV();
            NaturalFov = bLensFov ? NaturalFov : View.FOV;
            Player->PlayerCameraManager->SetFOV(FMath::Lerp(NaturalFov, NaturalFov * 0.5f, LensIn));
            bLensFov = true;
        }
        else if (bLensFov)
        {
            Player->PlayerCameraManager->UnlockFOV();
            bLensFov = false;
        }
    }
}

void APWPlaceMood::UpdateLamps(const FVector& Eye)
{
    // The three nearest strong lamps throw shadows; the rest only light. Looked up again twice a second.
    const double Now = GetWorld()->GetRealTimeSeconds();
    if (Now < NextLamps)
    {
        return;
    }
    NextLamps = Now + 0.5;
    TArray<TPair<double, ULightComponent*>> Near;
    for (const FLamp& Lamp : Lamps)
    {
        if (ULightComponent* const Light = Lamp.Light.Get(); Light != nullptr && Lamp.bCasts && Light->IsVisible())
        {
            Near.Emplace(FVector::DistSquared(Light->GetComponentLocation(), Eye) * (Light->CastShadows ? 0.8 : 1.0), Light);
        }
    }
    Near.Sort([](const TPair<double, ULightComponent*>& A, const TPair<double, ULightComponent*>& B) { return A.Key < B.Key; });
    for (int32 I = 0; I < Near.Num(); ++I)
    {
        const bool bShadow = I < 3 && Near[I].Key < FMath::Square(3000.0);
        if (Near[I].Value->CastShadows != bShadow)
        {
            Near[I].Value->SetCastShadows(bShadow);
        }
    }
}

void APWPlaceMood::UpdateParticles(const FVector& Eye, const FRotator& Look)
{
    using namespace PWCityFx;
    if (IsOn(EFx::Particles))
    {
        const FMoodRow& Row = PmMoods[Mood()];
        const bool bInside = IsUnderRoof(Rooms, RoomTurn, RoomTop, Eye) || (Row.Rain > 0.01f && IsUnderRoof(Veils, RoomTurn, RoomTop, Eye));
        const bool bStill = UPerfectWorldPresentationSettings::Get().IsReducedMotion();
        const FVector Ahead = Eye + FRotationMatrix(FRotator(0.0, Look.Yaw, 0.0)).GetScaledAxis(EAxis::X) * 350.0;
        const double Ground = 0.0;
        if (Row.Rain > 0.01f)
        {
            Particles->Show(*this, EEmitter::Rain, 0, Eye, Row.Rain, Ground);
            Particles->SetScalar(EEmitter::Rain, 0, TEXT("Clear"), bInside ? 900.0f : 45.0f);
            Particles->SetVector(EEmitter::Rain, 0, TEXT("Shine"), FLinearColor(1.5f, 1.6f, 1.9f));
            if (!bInside && !bStill)
            {
                Particles->Show(*this, EEmitter::Splash, 0, FVector(Ahead.X, Ahead.Y, Ground + 1.0), Row.Rain, Ground);
                Particles->SetVector(EEmitter::Splash, 0, TEXT("Shine"), FLinearColor(1.0f, 1.1f, 1.3f));
            }
        }
        else if (!bStill)
        {
            // Petals come down under the crown of the nearest flowering tree in front, a few at a time, not in the open.
            const FVector Front = Eye + (Ahead - Eye) * 2.5;
            TArray<TPair<double, FVector>, TInlineAllocator<4>> Nearest;
            for (const FVector& Tree : Trees)
            {
                const double Far = FVector::DistSquared2D(Tree, Front);
                if (Far < FMath::Square(2500.0) && (Nearest.Num() < 1 || Far < Nearest.Last().Key))
                {
                    if (Nearest.Num() == 1)
                    {
                        Nearest.Pop();
                    }
                    Nearest.Emplace(Far, Tree);
                    Nearest.Sort([](const TPair<double, FVector>& A, const TPair<double, FVector>& B) { return A.Key < B.Key; });
                }
            }
            for (int32 I = 0; !bInside && I < Nearest.Num(); ++I)
            {
                // The wind carries them from the crown towards the open path.
                FVector Drift = Front - Nearest[I].Value;
                Drift.Z = 0.0;
                Particles->Show(*this, EEmitter::Leaf, I, Nearest[I].Value + (Drift * 0.2).GetClampedToMaxSize(150.0) + FVector(0.0, 0.0, 300.0), 0.35f, Nearest[I].Value.Z);
                Particles->SetVector(EEmitter::Leaf, I, TEXT("HalfBox"), FLinearColor(330.0f, 330.0f, 300.0f, 0.0f));
            }
            Particles->Show(*this, EEmitter::Dust, 0, Ahead, Mood() == 1 ? 1.0f : bInside ? 0.8f : 0.3f, Ground);
        }
        const float Mist = Mood() == 1 ? 0.7f : Mood() == 2 ? 0.45f : 0.0f;
        if (Mist > 0.0f && WaterRadius > 0.0 && FVector::Dist2D(Eye, Water) < RowOf(EEmitter::Mist).ReachCm)
        {
            Particles->Show(*this, EEmitter::Mist, 0, Water, Mist, Water.Z);
        }
    }
    Particles->End();
}

void APWPlaceMood::Tick(const float DeltaSeconds)
{
    Super::Tick(DeltaSeconds);
    NoticeSeconds = FMath::Max(0.0f, NoticeSeconds - DeltaSeconds);
    uint32 Wanted = 0;
    for (int32 I = 0; I < FxCount; ++I)
    {
        Wanted |= IsOn(static_cast<EFx>(I)) ? 1u << I : 0u;
    }
    if (Wanted != Applied || Mood() != AppliedMood)
    {
        if (Mood() != AppliedMood && AppliedMood >= 0)
        {
            // Lumen renews far surfaces only now and then: for ten seconds and more they kept the light of the mood before.
            if (IConsoleVariable* const Reset = IConsoleManager::Get().FindConsoleVariable(TEXT("r.LumenScene.SurfaceCache.Reset")))
            {
                Reset->Set(1, ECVF_SetByConsole);
            }
        }
        Applied = Wanted;
        AppliedMood = Mood();
        Apply();
        UE_LOG(LogPWPlaceMood, Display, TEXT("PLACEMOOD %d effects %04x"), AppliedMood, Applied);
    }
    const APlayerController* const Player = GetWorld()->GetFirstPlayerController();
    if (Player == nullptr || Player->PlayerCameraManager == nullptr)
    {
        return;
    }
    const FMinimalViewInfo View = Player->PlayerCameraManager->GetCameraCacheView();
    ApplyLens(DeltaSeconds, View);
    UpdateLamps(View.Location);
    if (GetWorld()->GetRealTimeSeconds() >= NextRooms)
    {
        NextRooms = GetWorld()->GetRealTimeSeconds() + 0.5;
        WriteRooms(View.Location);
    }
    UpdateParticles(View.Location, View.Rotation);

    // The mirror draws the place once more, so only while its water is on the screen.
    const double Clock = GetWorld()->GetTimeSeconds();
    if (Clock >= NextLook)
    {
        NextLook = Clock + 0.1;
        LastSeen = SeesWater(View) ? Clock : LastSeen;
    }
    const bool bSees = Surface != nullptr && Clock - LastSeen < 0.5 && FVector::Dist2D(Water, View.Location) < WaterRadius * 1.6;
    const FIntPoint Screen = GEngine != nullptr && GEngine->GameViewport != nullptr && GEngine->GameViewport->Viewport != nullptr ? GEngine->GameViewport->Viewport->GetSizeXY() : FIntPoint::ZeroValue;
    const bool bMirror = Mirror->UpdateAt(*this, View, Screen, IsOn(EFx::PlanarReflection) && bSees ? 1 : 0, Water.Z);
    if (bMirror != bMirrored)
    {
        bMirrored = bMirror;
        UE_LOG(LogPWPlaceMood, Display, TEXT("PLACEMOOD mirror %s at %.0f %.0f"), bMirror ? TEXT("on") : TEXT("off"), View.Location.X, View.Location.Y);
    }
    Write(TEXT("Mirror"), bMirror ? 1.0f : 0.0f);
    if (UMaterialParameterCollectionInstance* const Values = bMirror && Effects != nullptr ? GetWorld()->GetParameterCollectionInstance(Effects) : nullptr)
    {
        Values->SetVectorParameterValue(TEXT("MirrorPlace"), FLinearColor(Water.X, Water.Y, Water.Z, WaterRadius));
    }
}

// "Rendered recently" is no answer: Nanite says so for everything in the view, walls in between or not, and the mirror's own picture counts too.
bool APWPlaceMood::SeesWater(const FMinimalViewInfo& View) const
{
    const FVector Ahead = View.Rotation.Vector();
    const double Edge = FMath::Cos(FMath::DegreesToRadians(FMath::Min(View.FOV * 0.5 + 8.0, 85.0)));
    FCollisionQueryParams Query(SCENE_QUERY_STAT(PWMirror), false, GetWorld()->GetFirstPlayerController() != nullptr ? GetWorld()->GetFirstPlayerController()->GetPawn() : nullptr);
    for (int32 I = 0; I < 40; ++I)
    {
        const double Turn = I * 2.399963;
        const FVector Spot = Water + FVector(FMath::Cos(Turn), FMath::Sin(Turn), 0.0) * WaterRadius * 0.7 * FMath::Sqrt((I + 0.5) / 40.0) + FVector(0.0, 0.0, 15.0);
        const FVector Way = Spot - View.Location;
        FHitResult Hit;
        // Farther off the water is a sliver, and Lumen's own reflection does.
        if (Way.Size2D() < 4500.0 && (Way.GetSafeNormal2D() | Ahead.GetSafeNormal2D()) > Edge &&
            (!GetWorld()->LineTraceSingleByChannel(Hit, View.Location, Spot, ECC_Visibility, Query) || Hit.Distance > Way.Size() * 0.8))
        {
            return true;
        }
    }
    return false;
}

#undef LOCTEXT_NAMESPACE
