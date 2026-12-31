#include "PerfectWorldCityMirror.h"

#include "Camera/CameraTypes.h"
#include "Components/SceneCaptureComponent2D.h"
#include "Engine/TextureRenderTarget2D.h"
#include "GameFramework/Actor.h"
#include "Misc/PackageName.h"
#include "PerfectWorldArt.h"
#include "PerfectWorldCityStreamer.h"

namespace PWCityFx
{
TConstArrayView<FMirrorSite> MirrorSites()
{
    static const FMirrorSite Sites[] = {
        {TEXT("lal_dighi"), FVector2D(-208352.0, 428656.0), 26000.0, 15000.0},
        {TEXT("maidan_pond"), FVector2D(-199564.0, 562338.0), 18000.0, 9000.0},
        {TEXT("bagbazar_ghat"), FVector2D(-57500.0, 67500.0), 12000.0, 16000.0},
        {TEXT("batala_ghat"), FVector2D(-61000.0, 73400.0), 12000.0, 16000.0},
    };
    return Sites;
}

int32 PickMirror(const FVector2D& Viewer, const int32 Now)
{
    const TConstArrayView<FMirrorSite> Sites = MirrorSites();
    int32 Best = INDEX_NONE;
    double Nearest = TNumericLimits<double>::Max();
    for (int32 I = 0; I < Sites.Num(); ++I)
    {
        double Distance = FVector2D::Distance(Viewer, Sites[I].At);
        if (Distance > Sites[I].ReachCm * (I == Now ? 1.1 : 1.0))
        {
            continue;
        }
        Distance *= I == Now ? 0.8 : 1.0;
        if (Distance < Nearest)
        {
            Nearest = Distance;
            Best = I;
        }
    }
    return Best;
}

void MirrorView(const FVector& Eye, const FRotator& Look, const double WaterZ, FVector& OutEye, FRotator& OutLook)
{
    OutEye = FVector(Eye.X, Eye.Y, 2.0 * WaterZ - Eye.Z);
    OutLook = FRotator(-Look.Pitch, Look.Yaw, -Look.Roll);
}

FMirror::FMirror()
{
    const TCHAR* const Package = TEXT("/Game/PW/Fx/RT_PW_Mirror");
    if (PWArt::Enabled() && FPackageName::DoesPackageExist(Package))
    {
        Picture = TStrongObjectPtr<UTextureRenderTarget2D>(LoadObject<UTextureRenderTarget2D>(nullptr, TEXT("/Game/PW/Fx/RT_PW_Mirror.RT_PW_Mirror"), nullptr, LOAD_NoWarn | LOAD_Quiet));
    }
}

FMirror::~FMirror()
{
    Shutdown();
}

bool FMirror::Update(AActor& Root, const PWCity::FCityStreamer& Streamer, const FMinimalViewInfo& View, const FIntPoint& Screen, const int32 Level)
{
    const int32 Before = Site;
    Site = Level > 0 && Picture.IsValid() ? PickMirror(FVector2D(View.Location), Site) : INDEX_NONE;
    if (Site != Before)
    {
        bWaterKnown = false;
    }
    if (Site != INDEX_NONE && !bWaterKnown)
    {
        // The point of the table may lie on a step or a boat: the first water on a spiral round it is the surface.
        const FVector2D Middle = MirrorSites()[Site].At;
        for (int32 Ring = 0; Ring < 90 && !bWaterKnown; ++Ring)
        {
            const FVector2D At = Middle + FVector2D(FMath::Cos(Ring * 2.4), FMath::Sin(Ring * 2.4)) * Ring * 90.0;
            const PWCity::FSheetHit Water = Streamer.WaterAt(At.X, At.Y);
            if (Water.bHit)
            {
                WaterZ = Water.Z;
                bWaterKnown = true;
            }
        }
    }
    return Draw(Root, View, Screen, Level, Site != INDEX_NONE && bWaterKnown);
}

bool FMirror::UpdateAt(AActor& Root, const FMinimalViewInfo& View, const FIntPoint& Screen, const int32 Level, const double AtWaterZ)
{
    WaterZ = AtWaterZ;
    return Draw(Root, View, Screen, Level, Level > 0 && Picture.IsValid());
}

bool FMirror::Draw(AActor& Root, const FMinimalViewInfo& View, const FIntPoint& Screen, const int32 Level, const bool bWater)
{
    USceneCaptureComponent2D* Capture = Eye.Get();
    bOn = bWater && View.Location.Z > WaterZ + 20.0 && Screen.X > 0 && Screen.Y > 0;
    if (!bOn)
    {
        if (Capture != nullptr)
        {
            Capture->bCaptureEveryFrame = false;
        }
        return false;
    }
    if (Capture == nullptr)
    {
        Capture = NewObject<USceneCaptureComponent2D>(&Root, NAME_None, RF_Transient);
        Capture->TextureTarget = Picture.Get();
        Capture->CaptureSource = ESceneCaptureSource::SCS_SceneColorHDRNoAlpha; // luminance; no exposure of its own
        Capture->bCaptureOnMovement = false;
        Capture->bAlwaysPersistRenderingState = false;
        Capture->SetUsingAbsoluteLocation(true);
        Capture->SetUsingAbsoluteRotation(true);
        // Buildings, trees, lamps and sky; everything that a ripple hides anyway is left out.
        FEngineShowFlags& Show = Capture->ShowFlags;
        Show.SetVolumetricFog(false);
        Show.SetMotionBlur(false);
        Show.SetBloom(false);
        Show.SetEyeAdaptation(false);
        Show.SetScreenSpaceReflections(false);
        Show.SetAmbientOcclusion(false);
        Show.SetDistanceFieldAO(false);
        Show.SetLumenGlobalIllumination(false);
        Show.SetLumenReflections(false);
        Show.SetContactShadows(false);
        Show.SetTranslucency(false);
        Show.SetAntiAliasing(false);
        Show.SetTemporalAA(false);
        Show.SetCloud(false); // the sky dome has its own; volumetric ones cost 0.7 ms here
        Show.SetDecals(false);
        Show.SetDynamicShadows(false);
        Show.SetInstancedGrass(false);
        Capture->LODDistanceFactor = 1.5f;
        Capture->SetupAttachment(Root.GetRootComponent());
        Capture->RegisterComponent();
        Eye = Capture;
    }
    const int32 Part = Level >= 3 ? 1 : Level == 2 ? 2 : 3;
    const FIntPoint Size(FMath::Max(Screen.X / Part, 64), FMath::Max(Screen.Y / Part, 64));
    if (Picture->SizeX != Size.X || Picture->SizeY != Size.Y)
    {
        Picture->ResizeTarget(static_cast<uint32>(Size.X), static_cast<uint32>(Size.Y));
    }
    FVector From;
    FRotator Look;
    MirrorView(View.Location, View.Rotation, WaterZ, From, Look);
    Capture->SetWorldLocationAndRotation(From, Look);
    Capture->FOVAngle = View.FOV;
    Capture->HiddenActors = LeftOut;
    Capture->MaxViewDistanceOverride = Level >= 3 ? -1.0f : 150000.0f;
    Capture->bCaptureEveryFrame = true;
    return true;
}

void FMirror::Shutdown()
{
    if (USceneCaptureComponent2D* const Capture = Eye.Get())
    {
        Capture->DestroyComponent();
    }
    Eye.Reset();
    Site = INDEX_NONE;
    bOn = bWaterKnown = false;
}
} // namespace PWCityFx
