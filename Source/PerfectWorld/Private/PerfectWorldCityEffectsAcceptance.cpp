#include "PerfectWorldCityEffectsAcceptance.h"

#include "Camera/CameraActor.h"
#include "Camera/CameraComponent.h"
#include "DynamicRHI.h"
#include "Engine/Engine.h"
#include "Engine/World.h"
#include "GameFramework/PlayerController.h"
#include "HAL/FileManager.h"
#include "HAL/IConsoleManager.h"
#include "HAL/PlatformMemory.h"
#include "Misc/App.h"
#include "Misc/CommandLine.h"
#include "Misc/FileHelper.h"
#include "Misc/Parse.h"
#include "PerfectWorldCityEffects.h"
#include "PerfectWorldCitySubsystem.h"
#include "PerfectWorldPlayerCharacter.h"
#include "RHIStats.h"
#include "UnrealClient.h"

namespace
{
using PWAcceptance::FStepDef;
using PWAcceptance::FStepOutcome;
using PWAcceptance::FStepRuntime;

/** A place to stand, from RENEWED_CITY.md section 13: game centimetres, Unreal's yaw. */
struct FFaView
{
    const TCHAR* Name;
    double X, Y;
    double Eye;
    float Yaw, Pitch, Fov;
};
const FFaView FaViews[] = {
    {TEXT("esplanade"), -190970.0, 520820.0, 165.0, -26.0f, 8.0f, 65.0f},
    {TEXT("market"), -178634.0, 567110.0, 165.0, -24.0f, 6.0f, 75.0f},
    {TEXT("tank"), -210705.0, 434885.0, 165.0, -72.0f, 1.0f, 65.0f},
    {TEXT("tramway"), -230473.0, 579838.0, 165.0, -58.0f, 0.0f, 65.0f},
    {TEXT("pond"), -195089.0, 556588.0, 165.0, 120.0f, 4.0f, 65.0f},
    {TEXT("mansion"), -25993.0, 156283.0, 165.0, -12.0f, 6.0f, 80.0f},
    {TEXT("college"), -63637.0, 394922.0, 165.0, -66.0f, 1.0f, 65.0f},
    {TEXT("college_low"), -63637.0, 394922.0, 45.0, -66.0f, -14.0f, 65.0f},
};

/** One picture. Console holds "name value" pairs parted by '|'; everything else of pw.Fx goes back to its default first. */
struct FFaShot
{
    const TCHAR* Name;
    const TCHAR* View;
    int32 Day;
    int32 Minute;
    int32 Weather;
    const TCHAR* Console;
};
constexpr int32 FaFeb = 33, FaJul = 200;
const FFaShot FaShots[] = {
    // The looks of the day in one street, and the four places.
    {TEXT("look_dawn"), TEXT("tramway"), FaFeb, 410, 0, TEXT("")},
    {TEXT("look_morning"), TEXT("college"), FaFeb, 540, 0, TEXT("")},
    {TEXT("look_noon"), TEXT("mansion"), FaFeb, 735, 0, TEXT("")},
    {TEXT("look_golden"), TEXT("esplanade"), FaFeb, 1005, 0, TEXT("")},
    {TEXT("look_golden_tank"), TEXT("tank"), FaFeb, 930, 0, TEXT("")},
    {TEXT("look_blue"), TEXT("college"), FaFeb, 1072, 1, TEXT("")},
    {TEXT("look_night"), TEXT("college"), FaFeb, 1155, 1, TEXT("")},
    {TEXT("look_night_tank"), TEXT("tank"), FaFeb, 1155, 0, TEXT("")},
    {TEXT("look_rain"), TEXT("market"), FaJul, 1125, 2, TEXT("")},
    {TEXT("look_rain_day"), TEXT("college"), FaJul, 840, 2, TEXT("")},
    {TEXT("look_pond"), TEXT("pond"), FaFeb, 1065, 0, TEXT("")},
    // Each effect off, then on, in the same place and light. The first word of the name is the effect.
    {TEXT("mirror_off"), TEXT("tank"), FaFeb, 930, 0, TEXT("pw.Fx.Mirror 0")},
    {TEXT("mirror_on"), TEXT("tank"), FaFeb, 930, 0, TEXT("pw.Fx.Mirror 2")},
    {TEXT("lamps_off"), TEXT("college"), FaFeb, 1155, 1, TEXT("pw.Fx.Lamps 0")},
    {TEXT("lamps_on"), TEXT("college"), FaFeb, 1155, 1, TEXT("pw.Fx.Lamps 2")},
    {TEXT("shafts_off"), TEXT("tramway"), FaFeb, 425, 0, TEXT("pw.Fx.LightShafts 0")},
    {TEXT("shafts_on"), TEXT("tramway"), FaFeb, 425, 0, TEXT("pw.Fx.LightShafts 2")},
    {TEXT("particles_off"), TEXT("market"), FaJul, 1125, 2, TEXT("pw.Fx.Particles 0")},
    {TEXT("particles_on"), TEXT("market"), FaJul, 1125, 2, TEXT("pw.Fx.Particles 2")},
    {TEXT("particles_mist_off"), TEXT("tank"), FaFeb, 405, 0, TEXT("pw.Fx.Particles 0")},
    {TEXT("particles_mist_on"), TEXT("tank"), FaFeb, 405, 0, TEXT("pw.Fx.Particles 2")},
    {TEXT("particles_motes_on"), TEXT("tramway"), FaFeb, 1072, 0, TEXT("gate 1")}, // the motes alone: no tower stands here
    {TEXT("displacement_off"), TEXT("college_low"), FaFeb, 600, 0, TEXT("pw.Fx.Displacement 0")},
    {TEXT("displacement_on"), TEXT("college_low"), FaFeb, 600, 0, TEXT("pw.Fx.Displacement 2")},
    {TEXT("grading_off"), TEXT("esplanade"), FaFeb, 1005, 0, TEXT("pw.Fx.Grading 0")},
    {TEXT("grading_on"), TEXT("esplanade"), FaFeb, 1005, 0, TEXT("pw.Fx.Grading 2")},
    {TEXT("hdri_live_noon"), TEXT("mansion"), FaFeb, 735, 0, TEXT("pw.Fx.HdriSky 0|pw.Fx.FixedExposure 1")},
    {TEXT("hdri_on_noon"), TEXT("mansion"), FaFeb, 735, 0, TEXT("pw.Fx.HdriSky 2|pw.Fx.FixedExposure 1")},
    {TEXT("hdri_live_low"), TEXT("esplanade"), FaFeb, 1005, 0, TEXT("pw.Fx.HdriSky 0|pw.Fx.FixedExposure 1")},
    {TEXT("hdri_on_low"), TEXT("esplanade"), FaFeb, 1005, 0, TEXT("pw.Fx.HdriSky 2|pw.Fx.FixedExposure 1")},
    {TEXT("hdri_live_blue"), TEXT("college"), FaFeb, 1065, 0, TEXT("pw.Fx.HdriSky 0|pw.Fx.FixedExposure 1")},
    {TEXT("hdri_on_blue"), TEXT("college"), FaFeb, 1065, 0, TEXT("pw.Fx.HdriSky 2|pw.Fx.FixedExposure 1")},
    {TEXT("dof_off"), TEXT("college"), FaFeb, 1072, 1, TEXT("pw.Fx.Photo 0")},
    {TEXT("dof_on"), TEXT("college"), FaFeb, 1072, 1, TEXT("pw.Fx.Photo 1|pw.Fx.PhotoFstop 1.4")},
};

struct FFaRun
{
    TWeakObjectPtr<ACameraActor> Camera;
    TArray<FString> Rows;
};
using FFaRunRef = TSharedRef<FFaRun>;

void FaSet(const FString& Name, const FString& Value)
{
    if (IConsoleVariable* const Variable = IConsoleManager::Get().FindConsoleVariable(*Name))
    {
        Variable->Set(*Value, ECVF_SetByConsole);
    }
}

void FaReset()
{
    for (const TCHAR* const Name : {TEXT("Displacement"), TEXT("ClearCoat"), TEXT("Mirror"), TEXT("Particles"), TEXT("LightShafts"), TEXT("DepthOfField"), TEXT("MotionBlur"), TEXT("Grading"),
                                    TEXT("Lamps"), TEXT("Weather")})
    {
        FaSet(FString(TEXT("pw.Fx.")) + Name, TEXT("-1"));
    }
    for (const TCHAR* const Name : {TEXT("HdriSky"), TEXT("Photo"), TEXT("FixedExposure")})
    {
        FaSet(FString(TEXT("pw.Fx.")) + Name, TEXT("0"));
    }
    FaSet(TEXT("pw.Fx.PhotoFstop"), TEXT("2.8"));
}

const FFaView* FaView(const FString& Name)
{
    for (const FFaView& View : FaViews)
    {
        if (Name == View.Name)
        {
            return &View;
        }
    }
    return nullptr;
}

FString FaHour(const int32 Minute)
{
    return FString::Printf(TEXT("%02d:%02d"), Minute / 60, Minute % 60);
}

bool FaPlace(UPWAcceptanceSubsystem& Sub, FFaRun& Run, UPWCitySubsystem& City, const FFaView& View, bool& bGround)
{
    APlayerController* const Controller = Sub.GetController();
    const PWCity::FSheetHit Land = City.GetStreamer()->GroundAt(View.X, View.Y);
    bGround = Land.bHit;
    const FVector At(View.X, View.Y, (Land.bHit ? Land.Z : 0.0) + View.Eye);
    const FRotator Look(View.Pitch, View.Yaw, 0.0);
    if (!Run.Camera.IsValid() && Controller != nullptr)
    {
        FActorSpawnParameters Spawn;
        Spawn.ObjectFlags |= RF_Transient;
        Run.Camera = Sub.GetPlayWorld()->SpawnActor<ACameraActor>(At, Look, Spawn);
    }
    if (!Run.Camera.IsValid() || Controller == nullptr)
    {
        return false;
    }
    Run.Camera->GetCameraComponent()->SetConstraintAspectRatio(false);
    Run.Camera->GetCameraComponent()->SetFieldOfView(View.Fov);
    Run.Camera->SetActorLocationAndRotation(At, Look);
    if (Controller->GetViewTarget() != Run.Camera.Get())
    {
        Controller->SetViewTarget(Run.Camera.Get());
    }
    return true;
}

/** Sets the switches, waits for the place, lets the picture settle, measures three seconds. */
FStepDef FaMeasure(const FFaRunRef& Run, const FFaShot& Shot)
{
    FStepDef Def;
    Def.Name = FString(Shot.Name) + TEXT("_measure");
    Def.TimeoutSeconds = 900.0; // the first place loads hundreds of tiles
    const TSharedRef<TArray<double>> Gpu = MakeShared<TArray<double>>();
    const TSharedRef<TArray<double>> Frame = MakeShared<TArray<double>>();
    Def.Run = [Run, Shot, Gpu, Frame](UPWAcceptanceSubsystem& Sub, FStepRuntime& Rt) -> FStepOutcome
    {
        UPWCitySubsystem* const City = UPWCitySubsystem::Get(Sub.GetPlayWorld());
        const UPWCityEffects* const Effects = UPWCityEffects::Get(Sub.GetPlayWorld());
        const FFaView* const View = FaView(Shot.View);
        if (City == nullptr || City->GetStreamer() == nullptr || Effects == nullptr || View == nullptr)
        {
            return FStepOutcome::Fail(TEXT("the city or its effects are not running: start with -PWCity and the map tiles"));
        }
        if (Rt.Phase == 0)
        {
            FaReset();
            GEngine->Exec(Sub.GetPlayWorld(), TEXT("pw.Fx.Gate"));
            FaSet(TEXT("pw.Fx.HoldDay"), FString::FromInt(Shot.Day));
            FaSet(TEXT("pw.Fx.HoldMinute"), FString::FromInt(Shot.Minute));
            FaSet(TEXT("pw.Fx.Weather"), FString::FromInt(Shot.Weather));
            TArray<FString> Pairs;
            FString(Shot.Console).ParseIntoArray(Pairs, TEXT("|"));
            for (const FString& Pair : Pairs)
            {
                FString Name, Value;
                if (Pair.Split(TEXT(" "), &Name, &Value) && Name == TEXT("gate"))
                {
                    const FVector2D Foot = FVector2D(View->X, View->Y) + FVector2D(FRotator(0.0, View->Yaw, 0.0).Vector()) * 6000.0;
                    GEngine->Exec(Sub.GetPlayWorld(), *FString::Printf(TEXT("pw.Fx.Gate %.0f %.0f 1000 4000 1"), Foot.X, Foot.Y));
                }
                else if (!Name.IsEmpty())
                {
                    FaSet(Name, Value);
                }
            }
            Rt.NextPhase();
        }
        bool bGround = false;
        if (!FaPlace(Sub, *Run, *City, *View, bGround))
        {
            return FStepOutcome::Fail(TEXT("no camera could be made"));
        }
        const bool bReady = City->GetStreamer()->IsSettled(City->GetViewer(), City->GetFeet());
        Rt.Note = FString::Printf(TEXT("ground %s, %d tiles live"), bGround ? TEXT("known") : TEXT("unknown"), City->GetStreamer()->GetStats().LiveTiles);
        if (Rt.Phase == 1)
        {
            if (Rt.InPhase() > 1.0 && bReady)
            {
                if (!bGround)
                {
                    return FStepOutcome::Fail(TEXT("no ground under the camera"));
                }
                Rt.NextPhase();
            }
            return FStepOutcome::Wait();
        }
        if (Rt.Phase == 2)
        {
            if (Rt.InPhase() > 5.0 && bReady)
            {
                Rt.NextPhase();
            }
            return FStepOutcome::Wait();
        }
        Gpu->Add(FPlatformTime::ToMilliseconds(RHIGetGPUFrameCycles()));
        Frame->Add((FApp::GetCurrentTime() - FApp::GetLastTime()) * 1000.0);
        if (Rt.InPhase() < 3.0)
        {
            return FStepOutcome::Wait();
        }
        Gpu->Sort();
        Frame->Sort();
        FTextureMemoryStats Textures;
        RHIGetTextureMemoryStats(Textures);
        const double Memory = static_cast<double>(Textures.StreamingMemorySize + Textures.NonStreamingMemorySize) / 1048576.0;
        const double GpuMs = (*Gpu)[Gpu->Num() / 2], FrameMs = (*Frame)[Frame->Num() / 2];
        Run->Rows.Add(FString::Printf(TEXT("%s,%s,%d,%s,%.2f,%.2f,%d,%d,%lld,%.0f,\"%s\""), Shot.Name, Shot.View, Shot.Day, *FaHour(Shot.Minute), GpuMs, FrameMs, Gpu->Num(), GNumDrawCallsRHI[0],
                                      static_cast<int64>(GNumPrimitivesDrawnRHI[0]), Memory, *Effects->Describe()));
        return FStepOutcome::Pass(FString::Printf(TEXT("GPU %.2f ms, frame %.2f ms (medians of %d); textures %.0f MB; %s"), GpuMs, FrameMs, Gpu->Num(), Memory, *Effects->Describe()));
    };
    return Def;
}

/** Without the player's panels: a picture of the city, not of the interface. The map credit belongs under it wherever it is shown. */
FStepDef FaPicture(const FFaShot& Shot)
{
    FStepDef Def;
    Def.Name = Shot.Name;
    Def.TimeoutSeconds = 40.0;
    const FString Name = Shot.Name;
    Def.Run = [Name](UPWAcceptanceSubsystem& Sub, FStepRuntime& Rt) -> FStepOutcome
    {
        if (Rt.Phase == 0)
        {
            Rt.ShotPath = Sub.GetArgs().OutDir / (Name + TEXT(".png"));
            Rt.LastSize = -1;
            IFileManager::Get().Delete(*Rt.ShotPath, false, true, true);
            FScreenshotRequest::RequestScreenshot(Rt.ShotPath, /*bInShowUI=*/false, /*bAddFilenameSuffix=*/false);
            Rt.NextPhase();
            return FStepOutcome::Wait();
        }
        return Sub.TickShot(Rt);
    };
    return Def;
}
} // namespace

namespace PWAcceptance
{
void AppendRenewEffectsSteps(TArray<FStepDef>& Out)
{
    const FFaRunRef Run = MakeShared<FFaRun>();
    Out.Add(MakeWorldReadyStep());
    Out.Add(MakeEnterWorldStep());
    FString Wanted;
    FParse::Value(FCommandLine::Get(), TEXT("PWFxShots="), Wanted, /*bShouldStopOnSeparator=*/false);
    TArray<FString> Parts;
    Wanted.ParseIntoArray(Parts, TEXT(","));
    for (const FFaShot& Shot : FaShots)
    {
        const bool bTake = Parts.IsEmpty() || Parts.ContainsByPredicate([&Shot](const FString& Part) { return FString(Shot.Name).Contains(Part); });
        if (bTake)
        {
            Out.Add(FaMeasure(Run, Shot));
            Out.Add(FaPicture(Shot));
        }
    }
    FStepDef Report;
    Report.Name = TEXT("effects_report");
    Report.TimeoutSeconds = 10.0;
    Report.Run = [Run](UPWAcceptanceSubsystem& Sub, FStepRuntime&) -> FStepOutcome
    {
        FaReset();
        FaSet(TEXT("pw.Fx.HoldDay"), TEXT("0"));
        if (APlayerController* const Controller = Sub.GetController())
        {
            Controller->SetViewTarget(Sub.GetPawn());
        }
        const FString Csv = TEXT("picture,view,day,hour,gpu_median_ms,frame_median_ms,frames,draw_calls,triangles,textures_mb,state\n") + FString::Join(Run->Rows, TEXT("\n")) + TEXT("\n");
        const FString File = Sub.GetArgs().OutDir / TEXT("renew_effects.csv");
        return FFileHelper::SaveStringToFile(Csv, *File, FFileHelper::EEncodingOptions::ForceUTF8WithoutBOM) ? FStepOutcome::Pass(TEXT("measurements in ") + File) : FStepOutcome::Fail(TEXT("cannot write ") + File);
    };
    Out.Add(Report);
}
} // namespace PWAcceptance
