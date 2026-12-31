#include "PerfectWorldAcceptanceSubsystem.h"

#include "Engine/Engine.h"
#include "Engine/World.h"
#include "GameFramework/PlayerController.h"
#include "HAL/IConsoleManager.h"
#include "PerfectWorldCharacterCreatorSubsystem.h"
#include "PerfectWorldFrontEndHUD.h"
#include "PerfectWorldLaneCareInterior.h"
#include "PerfectWorldLaneHomeDress.h"
#include "PerfectWorldLaneInteriors.h"
#include "PerfectWorldPlayerCharacter.h"
#include "RHI.h"
#include "RenderTimer.h"

// home_look: the first rooms of a life, walked and looked at. A family life wakes in its sleeping room, a children's home life in the
// dormitory; in each the pawn takes the waking view, walks to real standing points with the ordinary walk, looks about, measures
// the frame time and stands in the lamplight of the evening. Start it with a clean private save folder, -PWAcceptanceStart=new and
// -PWAcceptanceSlot=0. The evening is only the held hour of the sky (pw.Fx.HoldDay and pw.Fx.HoldMinute); the life's clock is not touched.
namespace PWAcceptance
{
FStepDef MakeSwitchOriginStep(); // PerfectWorldAcceptanceOrigins.cpp
}

namespace
{
using PWAcceptance::FStepDef;
using PWAcceptance::FStepOutcome;
using PWAcceptance::FStepRuntime;

/** One view: where to stand and what to look at, in the home's U, V and height above the floor. */
struct FHlView
{
    const TCHAR* Name;
    double U;
    double V;
    double LookU;
    double LookV;
    double LookH;
};

constexpr FHlView HlFamily[] = {
    {TEXT("family_2_bed_shelf"), 262.0, 560.0, 40.0, 740.0, 105.0},
    {TEXT("family_3_window_desk"), 200.0, 640.0, 300.0, 875.0, 125.0},
    {TEXT("family_4_window_close"), 212.0, 772.0, 290.0, 1010.0, 158.0},
    {TEXT("family_5_almirah_door"), 185.0, 800.0, 285.0, 480.0, 110.0},
    {TEXT("family_6_floor_low"), 262.0, 540.0, 120.0, 800.0, 20.0},
};
constexpr FHlView HlCare[] = {
    {TEXT("care_2_row_of_beds"), 180.0, 580.0, 640.0, 760.0, 110.0},
    {TEXT("care_3_own_bed_window"), 345.0, 640.0, 240.0, 875.0, 120.0},
    {TEXT("care_4_window_close"), 345.0, 790.0, 215.0, 960.0, 155.0},
    {TEXT("care_5_shelf_door"), 430.0, 612.0, 300.0, 513.0, 125.0},
    {TEXT("care_6_east_end"), 420.0, 585.0, 790.0, 800.0, 100.0},
};

PWLane::FLaneFrame HlFrame(const bool bCare)
{
    return bCare ? PWLane::CareHomeFrame() : PWLane::FamilyHomeFrame();
}

FStepDef HlStep(const FString& Name, const double Timeout, TFunction<FStepOutcome(UPWAcceptanceSubsystem&, FStepRuntime&)> Run)
{
    FStepDef Def;
    Def.Name = Name;
    Def.TimeoutSeconds = Timeout;
    Def.Run = MoveTemp(Run);
    return Def;
}

FStepDef HlOrigin(const FString& Name, const bool bCare)
{
    return HlStep(Name, 5.0, [bCare](UPWAcceptanceSubsystem& Sub, FStepRuntime&) -> FStepOutcome
    {
        const APerfectWorldFrontEndHUD* const Hud = Sub.GetHud();
        const APerfectWorldPlayerCharacter* const Pawn = Sub.GetPawn();
        if (Hud == nullptr || Hud->GetCreator() == nullptr || Pawn == nullptr) { return FStepOutcome::Fail(TEXT("no HUD, creator or pawn")); }
        if (Hud->GetCreator()->GetLaneOrigin().bGrewUpInCare != bCare) { return FStepOutcome::Fail(TEXT("the life has the other origin")); }
        const FVector At = Pawn->GetActorLocation() - HlFrame(bCare).Origin;
        const double U = At.X;
        const double V = -At.Y;
        const bool bInside = bCare ? U > 25.0 && U < 814.0 && V > 513.0 && V < 875.0 : U > 25.0 && U < 374.0 && V > 443.0 && V < 875.0;
        const FString Said = FString::Printf(TEXT("woke at U %.0f, V %.0f, first person %d"), U, V, Pawn->IsFirstPerson());
        return bInside && Pawn->IsFirstPerson() ? FStepOutcome::Pass(Said) : FStepOutcome::Fail(Said);
    });
}

FStepDef HlWait(const FString& Name, const double Seconds)
{
    return HlStep(Name, Seconds + 5.0, [Seconds](UPWAcceptanceSubsystem&, FStepRuntime& Rt)
    { return Rt.Elapsed < Seconds ? FStepOutcome::Wait() : FStepOutcome::Pass(TEXT("settled")); });
}

/** Walks to the view's standing point, turns the head to it and lets the eye settle. */
void HlLook(TArray<FStepDef>& Out, const FHlView& View, const bool bCare)
{
    const FHlView Copy = View;
    Out.Add(PWAcceptance::MakeWalkStep(FString(View.Name) + TEXT("_walk"), [Copy, bCare](UPWAcceptanceSubsystem&, FVector& Target, FString&)
    {
        Target = PWLane::HomeWorldPoint(HlFrame(bCare), Copy.U, Copy.V, 0.0);
        return true;
    }, 22.0, 25.0));
    Out.Add(HlStep(FString(View.Name) + TEXT("_turn"), 8.0, [Copy, bCare](UPWAcceptanceSubsystem& Sub, FStepRuntime& Rt) -> FStepOutcome
    {
        APerfectWorldPlayerCharacter* const Pawn = Sub.GetPawn();
        APlayerController* const Player = Pawn != nullptr ? Cast<APlayerController>(Pawn->GetController()) : nullptr;
        if (Player == nullptr) { return FStepOutcome::Fail(TEXT("no player")); }
        FVector Eye;
        FRotator Ignored;
        Player->GetPlayerViewPoint(Eye, Ignored);
        Player->SetControlRotation((PWLane::HomeWorldPoint(HlFrame(bCare), Copy.LookU, Copy.LookV, Copy.LookH) - Eye).Rotation());
        return Rt.Elapsed < 3.0 ? FStepOutcome::Wait() : FStepOutcome::Pass(TEXT("looking"));
    }));
    Out.Add(PWAcceptance::MakeShotStep(View.Name));
}

/** Turns the head slowly once round and measures every frame of it. */
FStepDef HlFrames(const FString& Name)
{
    TSharedRef<TArray<double>> Frames = MakeShared<TArray<double>>();
    TSharedRef<double> Last = MakeShared<double>(0.0);
    TSharedRef<TArray<double>> Gpu = MakeShared<TArray<double>>();
    TSharedRef<FString> Hitches = MakeShared<FString>();
    return HlStep(Name, 30.0, [Frames, Last, Hitches, Gpu](UPWAcceptanceSubsystem& Sub, FStepRuntime& Rt) -> FStepOutcome
    {
        APerfectWorldPlayerCharacter* const Pawn = Sub.GetPawn();
        APlayerController* const Player = Pawn != nullptr ? Cast<APlayerController>(Pawn->GetController()) : nullptr;
        if (Player == nullptr) { return FStepOutcome::Fail(TEXT("no player")); }
        const double Now = FPlatformTime::Seconds();
        const double Took = Now - *Last;
        *Last = Now;
        if (Rt.Elapsed < 1.0) { return FStepOutcome::Wait(); }
        Frames->Add(Took * 1000.0);
        Gpu->Add(FPlatformTime::ToMilliseconds(RHIGetGPUFrameCycles()));
        if (Took > 0.1 && Hitches->Len() < 400)
        {
            *Hitches += FString::Printf(TEXT(" [%.1f s, yaw %.0f: %.0f ms, game %.0f, render %.0f, rhi %.0f, gpu %.0f]"), Rt.Elapsed, Player->GetControlRotation().Yaw, Took * 1000.0,
                                        FPlatformTime::ToMilliseconds(GGameThreadTime), FPlatformTime::ToMilliseconds(GRenderThreadTime),
                                        FPlatformTime::ToMilliseconds(GRHIThreadTime), FPlatformTime::ToMilliseconds(RHIGetGPUFrameCycles()));
        }
        Player->SetControlRotation(FRotator(-6.0, Player->GetControlRotation().Yaw + 36.0 * Took, 0.0));
        if (Rt.Elapsed < 11.0) { return FStepOutcome::Wait(); }
        Frames->Sort();
        Gpu->Sort();
        double Sum = 0.0;
        for (const double Frame : *Frames) { Sum += Frame; }
        const double Mean = Sum / FMath::Max(1, Frames->Num());
        const double Slow = (*Frames)[FMath::Clamp(static_cast<int32>(0.99 * Frames->Num()), 0, Frames->Num() - 1)];
        return FStepOutcome::Pass(FString::Printf(TEXT("%d frames, mean %.1f fps (%.2f ms), middle %.1f fps, graphics card middle %.1f ms, slowest 1%% from %.1f fps (%.2f ms)%s"), Frames->Num(), 1000.0 / Mean, Mean, 1000.0 / (*Frames)[Frames->Num() / 2], (*Gpu)[Gpu->Num() / 2], 1000.0 / Slow, Slow, **Hitches));
    });
}

/** One frame of the graphics card's work in the log (LogRHI or LogRenderer). */
FStepDef HlProfile(const FString& Name)
{
    return HlStep(Name, 10.0, [](UPWAcceptanceSubsystem& Sub, FStepRuntime& Rt) -> FStepOutcome
    {
        if (Rt.Phase == 0)
        {
            if (GEngine != nullptr) { GEngine->Exec(Sub.GetPlayWorld(), TEXT("ProfileGPU")); }
            Rt.NextPhase();
        }
        return Rt.InPhase() < 2.0 ? FStepOutcome::Wait() : FStepOutcome::Pass(TEXT("see the log"));
    });
}

/** Holds the sky at an hour of the opening day, or lets it go again. */
FStepDef HlHold(const FString& Name, const int32 Day, const float Minute)
{
    return HlStep(Name, 5.0, [Day, Minute](UPWAcceptanceSubsystem&, FStepRuntime&) -> FStepOutcome
    {
        IConsoleVariable* const HoldDay = IConsoleManager::Get().FindConsoleVariable(TEXT("pw.Fx.HoldDay"));
        IConsoleVariable* const HoldMinute = IConsoleManager::Get().FindConsoleVariable(TEXT("pw.Fx.HoldMinute"));
        if (HoldDay == nullptr || HoldMinute == nullptr) { return FStepOutcome::Fail(TEXT("the sky cannot be held in this build")); }
        HoldMinute->Set(Minute);
        HoldDay->Set(Day);
        return FStepOutcome::Pass(FString::Printf(TEXT("day %d, minute %.0f"), Day, Minute));
    });
}

void HlHome(TArray<FStepDef>& Out, const bool bCare)
{
    const FString Tag = bCare ? TEXT("care") : TEXT("family");
    Out.Add(HlOrigin(Tag + TEXT("_wakes_in_its_bedroom"), bCare));
    Out.Add(HlWait(Tag + TEXT("_settle"), 22.0));
    Out.Add(PWAcceptance::MakeShotStep(Tag + TEXT("_1_waking")));
    if (bCare) { for (const FHlView& View : HlCare) { HlLook(Out, View, true); } }
    else { for (const FHlView& View : HlFamily) { HlLook(Out, View, false); } }
    Out.Add(HlFrames(Tag + TEXT("_frame_time_first_turn"))); // the uncooked editor still makes shaders here
    Out.Add(HlFrames(Tag + TEXT("_frame_time")));
    Out.Add(HlProfile(Tag + TEXT("_gpu")));
    if (FParse::Param(FCommandLine::Get(), TEXT("PWHomeCosts"))) // what each part of the picture costs, one after another
    {
        const TCHAR* const Settings[] = {TEXT("r.Shadow.Virtual.SMRT.RayCountLocal 4"), TEXT("r.Shadow.Virtual.SMRT.SamplesPerRayLocal 4"), TEXT("r.Lumen.Reflections.DownsampleFactor 2"),
                                         TEXT("r.LumenScene.Lighting.MaxLightsPerTile 4"), TEXT("r.SkyLight.RealTimeReflectionCapture 0"), TEXT("ShowFlag.RectLights 0"), TEXT("ShowFlag.SpotLights 0"), TEXT("r.Lumen.DiffuseIndirect.Allow 0")};
        for (const FString Setting : Settings)
        {
            Out.Add(HlStep(Tag + TEXT("_with_") + Setting, 5.0, [Setting](UPWAcceptanceSubsystem& Sub, FStepRuntime&) -> FStepOutcome
            {
                if (GEngine != nullptr) { GEngine->Exec(Sub.GetPlayWorld(), *Setting); }
                return FStepOutcome::Pass(TEXT("set, and left so"));
            }));
            Out.Add(HlFrames(Tag + TEXT("_frame_time_with_") + Setting));
        }
    }
    Out.Add(HlHold(Tag + TEXT("_evening"), 153, 1230.0f));
    Out.Add(HlWait(Tag + TEXT("_evening_settles"), 14.0));
    const FHlView Evening = bCare ? FHlView{TEXT("care_7_evening"), 345.0, 590.0, 285.0, 875.0, 120.0} : FHlView{TEXT("family_7_evening"), 232.0, 575.0, 215.0, 875.0, 115.0};
    HlLook(Out, Evening, bCare);
    Out.Add(HlHold(Tag + TEXT("_morning_again"), 0, 0.0f));
}
} // namespace

namespace PWAcceptance
{
void AppendHomeLookView(TArray<FStepDef>& Out, const TCHAR* Name, const double U, const double V, const double LookU, const double LookV, const double LookH, const bool bCare)
{
    HlLook(Out, FHlView{Name, U, V, LookU, LookV, LookH}, bCare);
}

FStepDef MakeHomeFramesStep(const FString& Name)
{
    return HlFrames(Name);
}

FStepDef MakeHomeHoldStep(const FString& Name, const int32 Day, const float Minute)
{
    return HlHold(Name, Day, Minute);
}

FStepDef MakeHomeWaitStep(const FString& Name, const double Seconds)
{
    return HlWait(Name, Seconds);
}

void AppendHomeLookSteps(TArray<FStepDef>& OutSteps)
{
    OutSteps.Add(MakeWorldReadyStep());
    OutSteps.Add(MakeEnterWorldStep(true));
    HlHome(OutSteps, false);
    OutSteps.Add(MakeSwitchOriginStep());
    HlHome(OutSteps, true);
}
} // namespace PWAcceptance
