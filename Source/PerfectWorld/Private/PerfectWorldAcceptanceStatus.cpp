#include "PerfectWorldAcceptanceStatus.h"

#include "Engine/Engine.h"
#include "Engine/GameViewportClient.h"
#include "Framework/Application/SlateApplication.h"
#include "Input/Events.h"
#include "InputCoreTypes.h"
#include "PerfectWorldPresentationSettings.h"
#include "UI/SPWStatusWindow.h"
#include "UnrealClient.h"

// status_windows (order SP-7a, the windows only). Start it with -PWStatusDemo; without the switch the first step fails, because the
// scenario never opens the window by a back door.
//
// Every act is a key event given to Slate, the route a keyboard or a gamepad takes after Windows has read it: arrows and Enter in the keyboard
// steps, D-pad, stick and face buttons in the gamepad steps. After the keys each step waits until the motions have ended and the stop the
// window means to be on really has the keyboard focus, then checks the window's state, then takes its picture.
//
// NOT CLAIMED: a physical gamepad or mouse (no hardware is driven here), and nothing about a life (the view has none).
namespace
{
using PWAcceptance::FStepDef;
using PWAcceptance::FStepOutcome;
using PWAcceptance::FStepRuntime;
using FStWindow = SPWStatusWindow;
using FStCheck = TFunction<bool(FStWindow&, FString&)>;

struct FStAcState
{
    bool bMotionBefore = false;
    int64 Before = 0;
    int32 LevelBefore = 0;
    FName StopBefore;
};

void StAcKey(const FKey& Key)
{
    FSlateApplication& Slate = FSlateApplication::Get();
    Slate.ProcessKeyDownEvent(FKeyEvent(Key, FModifierKeysState(), 0, false, 0, 0));
    Slate.ProcessKeyUpEvent(FKeyEvent(Key, FModifierKeysState(), 0, false, 0, 0));
}

FString StAcStops(const FStWindow& Window)
{
    return FString::Printf(TEXT("stop %s, page %d, overlay %d"), *Window.GetStop().ToString(), static_cast<int32>(Window.GetPage()), static_cast<int32>(Window.GetOverlay()));
}

/** Presses the keys one at a time, waits for the window to settle, checks, and takes a picture when asked. */
FStepDef StAcKeys(const FString& Name, const TArray<FKey>& Keys, FStCheck Check, const bool bShot)
{
    FStepDef Def;
    Def.Name = Name;
    Def.TimeoutSeconds = 40.0;
    Def.Run = [Name, Keys, Check = MoveTemp(Check), bShot](UPWAcceptanceSubsystem& Sub, FStepRuntime& Rt) -> FStepOutcome
    {
        const TSharedPtr<FStWindow> Window = FStWindow::GetLive();
        if (!Window.IsValid())
        {
            return FStepOutcome::Fail(TEXT("the status window is not open"));
        }
        const int32 Sent = Rt.Phase;
        if (Sent < Keys.Num())
        {
            Rt.Note = FString::Printf(TEXT("key %d of %d; %s"), Sent + 1, Keys.Num(), *StAcStops(*Window));
            if (Rt.InPhase() > 0.05 && Window->IsStopFocused())
            {
                StAcKey(Keys[Sent]);
                Rt.NextPhase();
            }
            return FStepOutcome::Wait();
        }
        if (Sent == Keys.Num())
        {
            Rt.Note = FString::Printf(TEXT("settling; %s, still %d, focused %d"), *StAcStops(*Window), Window->IsStill(), Window->IsStopFocused());
            if (Rt.InPhase() < 0.30 || !Window->IsStill() || !Window->IsStopFocused())
            {
                return FStepOutcome::Wait();
            }
            FString Said;
            if (!Check(*Window, Said))
            {
                return FStepOutcome::Fail(FString::Printf(TEXT("%s (%s)"), *Said, *StAcStops(*Window)));
            }
            Rt.Memo = FString::Printf(TEXT("%s; %s"), *Said, *StAcStops(*Window));
            if (!bShot)
            {
                return FStepOutcome::Pass(Rt.Memo);
            }
            Sub.RequestShot(Name, Rt);
            Rt.NextPhase();
            return FStepOutcome::Wait();
        }
        FStepOutcome Shot = Sub.TickShot(Rt);
        if (Shot.State == PWAcceptance::EStepState::Passed)
        {
            Shot.Detail = Rt.Memo + TEXT("; ") + Shot.Detail;
        }
        return Shot;
    };
    return Def;
}

FStepDef StAcOpen()
{
    FStepDef Def;
    Def.Name = TEXT("opened_by_switch");
    Def.TimeoutSeconds = 240.0;
    Def.Run = [](UPWAcceptanceSubsystem&, FStepRuntime& Rt) -> FStepOutcome
    {
        const TSharedPtr<FStWindow> Window = FStWindow::GetLive();
        Rt.Note = TEXT("waiting for the window that -PWStatusDemo opens");
        if (!Window.IsValid() || !Window->IsStill() || !Window->IsStopFocused())
        {
            return FStepOutcome::Wait();
        }
        return Window->GetModel().IsReady() && Window->IsOfferShown() ? FStepOutcome::Pass(TEXT("the switch opens the first morning, on the class offer"))
                                                                    : FStepOutcome::Fail(TEXT("the window is open but not on the offer: ") + Window->GetModel().GetError().ToString());
    };
    return Def;
}

FStepDef StAcResize(const int32 Width, const int32 Height, const TCHAR* Again = TEXT(""))
{
    FStepDef Def;
    Def.Name = FString::Printf(TEXT("size_%dx%d%s"), Width, Height, Again);
    Def.TimeoutSeconds = 40.0;
    Def.Run = [Width, Height](UPWAcceptanceSubsystem& Sub, FStepRuntime& Rt) -> FStepOutcome
    {
        if (Rt.Phase == 0)
        {
            if (GEngine == nullptr)
            {
                return FStepOutcome::Fail(TEXT("no engine"));
            }
            GEngine->Exec(Sub.GetPlayWorld(), *FString::Printf(TEXT("r.SetRes %dx%dw"), Width, Height));
            Rt.NextPhase();
            return FStepOutcome::Wait();
        }
        const TSharedPtr<FStWindow> Window = FStWindow::GetLive();
        FIntPoint View(0, 0);
        if (GEngine->GameViewport != nullptr && GEngine->GameViewport->Viewport != nullptr)
        {
            View = GEngine->GameViewport->Viewport->GetSizeXY();
        }
        const FVector2D Logical = Window.IsValid() ? Window->GetLogicalSize() * static_cast<double>(Window->GetTextScale()) : FVector2D::ZeroVector;
        Rt.Note = FString::Printf(TEXT("viewport %dx%d, the page lays out for %.0fx%.0f"), View.X, View.Y, Logical.X, Logical.Y);
        if (Rt.InPhase() < 1.0 || View != FIntPoint(Width, Height) || FMath::Abs(Logical.X - Width) > 2.0 || FMath::Abs(Logical.Y - Height) > 2.0)
        {
            return FStepOutcome::Wait();
        }
        return FStepOutcome::Pass(Rt.Note);
    };
    return Def;
}

/** Whole frame, game, draw and GPU time over some seconds, with the window up. Offscreen numbers of an editor build: a check, not a promise. */
FStepDef StAcFrames(const FString& Name)
{
    struct FSamples
    {
        TArray<double> Frame;
        double Game = 0.0, Draw = 0.0, Gpu = 0.0;
    };
    const TSharedRef<FSamples> Samples = MakeShared<FSamples>();
    FStepDef Def;
    Def.Name = Name;
    Def.TimeoutSeconds = 40.0;
    Def.Run = [Samples](UPWAcceptanceSubsystem& Sub, FStepRuntime& Rt) -> FStepOutcome
    {
        UGameViewportClient* View = GEngine != nullptr ? GEngine->GameViewport : nullptr;
        if (View == nullptr)
        {
            return FStepOutcome::Fail(TEXT("no viewport"));
        }
        if (Rt.Phase == 0)
        {
            GEngine->Exec(Sub.GetPlayWorld(), TEXT("t.MaxFPS 0"));
            GEngine->Exec(Sub.GetPlayWorld(), TEXT("r.VSync 0"));
            GEngine->Exec(Sub.GetPlayWorld(), TEXT("stat unit"));
            Rt.NextPhase();
        }
        if (Rt.InPhase() < 1.5)
        {
            return FStepOutcome::Wait();
        }
        if (Rt.InPhase() < 6.5)
        {
            Samples->Frame.Add(Rt.Dt * 1000.0);
            if (const FStatUnitData* Unit = View->GetStatUnitData())
            {
                Samples->Game += Unit->RawGameThreadTime;
                Samples->Draw += Unit->RawRenderThreadTime;
                Samples->Gpu += Unit->RawGPUFrameTime[0];
            }
            return FStepOutcome::Wait();
        }
        GEngine->Exec(Sub.GetPlayWorld(), TEXT("stat unit"));
        const int32 Count = Samples->Frame.Num();
        if (Count < 10)
        {
            return FStepOutcome::Fail(TEXT("fewer than ten frames in five seconds"));
        }
        double Sum = 0.0;
        for (const double Each : Samples->Frame)
        {
            Sum += Each;
        }
        Samples->Frame.Sort();
        return FStepOutcome::Pass(FString::Printf(TEXT("%d frames: mean %.2f ms, middle %.2f ms, worst in a hundred %.2f ms; game thread %.2f ms, draw thread %.2f ms, GPU %.2f ms"), Count, Sum / Count,
                                                  Samples->Frame[Count / 2], Samples->Frame[FMath::Min(Count - 1, Count * 99 / 100)], Samples->Game / Count, Samples->Draw / Count, Samples->Gpu / Count));
    };
    return Def;
}

TArray<FKey> StAcTimes(const FKey& Key, const int32 Count)
{
    TArray<FKey> Keys;
    Keys.Init(Key, Count);
    return Keys;
}

TArray<FKey> StAcJoin(TArray<FKey> A, const TArray<FKey>& B)
{
    A.Append(B);
    return A;
}

FStCheck StAcOn(const FStWindow::EPage Page)
{
    return [Page](FStWindow& Window, FString& Said)
    {
        Said = TEXT("the page asked for is open");
        return Window.GetPage() == Page && Window.GetOverlay() == FStWindow::EOverlay::None && !Window.IsOfferShown();
    };
}

/** F2, then down the list of the test's own menu. */
TArray<FKey> StAcOption(const int32 Down) { return StAcJoin(StAcJoin({EKeys::F2}, StAcTimes(EKeys::Down, Down)), {EKeys::Enter}); }

void StAcRound(TArray<FStepDef>& Out, const FString& Size, const int32 Cards)
{
    using EPage = FStWindow::EPage;
    using EOverlay = FStWindow::EOverlay;
    const TSharedRef<FStAcState> State = MakeShared<FStAcState>();
    const auto Name = [&Size](const TCHAR* What) { return Size + TEXT("_") + What; };
    const auto Over = [](const EOverlay Wanted, const TCHAR* Words) -> FStCheck
    {
        return [Wanted, Words](FStWindow& Window, FString& Said) { Said = Words; return Window.GetOverlay() == Wanted; };
    };

    // The offer, by keyboard.
    Out.Add(StAcKeys(Name(TEXT("offer")), StAcOption(0), [Cards](FStWindow& Window, FString& Said)
    {
        const TArray<PWStatus::FOfferCard>& All = Window.GetModel().Cards();
        int32 Reasons = 0;
        for (const PWStatus::FOfferCard& Card : All)
        {
            Reasons += Card.Reasons.Num();
            if (Card.Why.IsEmpty())
            {
                Said = TEXT("a card says nothing");
                return false;
            }
        }
        Said = FString::Printf(TEXT("%d cards, %d reasons"), All.Num(), Reasons);
        return Window.IsOfferShown() && All.Num() >= Cards && Reasons > 0;
    }, true));
    Out.Add(StAcKeys(Name(TEXT("offer_second_card")), {EKeys::Right, EKeys::Down}, [](FStWindow& Window, FString& Said)
    {
        Said = TEXT("the arrows leave the first card");
        return Window.GetStop() != FName(TEXT("card:0"));
    }, false));
    Out.Add(StAcKeys(Name(TEXT("all_classes")), {}, [](FStWindow& Window, FString& Said) { Said = TEXT("before the list"); return Window.IsOfferShown(); }, false));
    Out.Last().Run = [](UPWAcceptanceSubsystem&, FStepRuntime& Rt) -> FStepOutcome
    {
        // Walk by arrows, whatever the arrangement, until the stop is "all"; then Enter.
        const TSharedPtr<FStWindow> Window = FStWindow::GetLive();
        if (!Window.IsValid()) { return FStepOutcome::Fail(TEXT("the status window is not open")); }
        if (Window->GetOverlay() == EOverlay::AllClasses) { return FStepOutcome::Pass(TEXT("arrows reach 'See all 24 classes' and Enter opens it")); }
        if (Rt.InPhase() < 0.12 || !Window->IsStopFocused()) { return FStepOutcome::Wait(); }
        if (Rt.Phase > 14) { return FStepOutcome::Fail(TEXT("the arrows did not reach 'See all 24 classes'; ") + StAcStops(*Window)); }
        StAcKey(Window->GetStop() == FName(TEXT("all")) ? EKeys::Enter : Window->GetStop() == FName(TEXT("later")) ? EKeys::Left : EKeys::Down);
        Rt.NextPhase();
        return FStepOutcome::Wait();
    };
    Out.Add(StAcKeys(Name(TEXT("all_classes_walk")), {EKeys::Down, EKeys::Down, EKeys::Right}, Over(EOverlay::AllClasses, TEXT("the arrows walk the list of 24")), true));
    Out.Add(StAcKeys(Name(TEXT("confirm")), {EKeys::Enter}, Over(EOverlay::Confirm, TEXT("Enter opens what comes with a class")), true));
    Out.Add(StAcKeys(Name(TEXT("back_out")), {EKeys::Escape, EKeys::Escape}, [](FStWindow& Window, FString& Said)
    {
        Said = TEXT("Escape goes back to the list and then to the cards");
        return Window.IsOfferShown() && Window.GetOverlay() == EOverlay::None;
    }, false));

    // The morning on which nothing is known of the person, by gamepad.
    Out.Add(StAcKeys(Name(TEXT("offer_no_reasons")), {EKeys::Gamepad_Special_Left, EKeys::Gamepad_DPad_Down, EKeys::Gamepad_FaceButton_Bottom}, [](FStWindow& Window, FString& Said)
    {
        for (const PWStatus::FOfferCard& Card : Window.GetModel().Cards())
        {
            if (!Card.Reasons.IsEmpty() || Card.Why.IsEmpty())
            {
                Said = TEXT("this morning should have no reasons and still something kind to read");
                return false;
            }
        }
        Said = TEXT("no card has a reason, and every card has its kind words");
        return Window.IsOfferShown() && Window.IsGamepadLast();
    }, true));
    Out.Add(StAcKeys(Name(TEXT("pad_take_class")), {EKeys::Gamepad_FaceButton_Bottom, EKeys::Gamepad_FaceButton_Bottom}, [](FStWindow& Window, FString& Said)
    {
        Said = TEXT("A, and A again, takes the first card's class");
        return Window.GetModel().HasClass() && !Window.IsOfferShown() && Window.GetPage() == EPage::Status;
    }, true));

    // The autumn, by keyboard.
    Out.Add(StAcKeys(Name(TEXT("status")), StAcOption(2), [](FStWindow& Window, FString& Said)
    {
        Said = FString::Printf(TEXT("level %d, %lld points to place"), Window.GetModel().Level(), Window.GetModel().PointsToPlace());
        return Window.GetPage() == EPage::Status && Window.GetModel().Level() >= 24 && Window.GetModel().PointsToPlace() > 0;
    }, true));
    Out.Add(StAcKeys(Name(TEXT("place_point")), {EKeys::Down, EKeys::Down, EKeys::Enter}, [State](FStWindow& Window, FString& Said)
    {
        State->Before = Window.GetModel().PointsToPlace();
        Said = FString::Printf(TEXT("%lld points left after one was placed"), State->Before);
        return Window.GetModel().CanUndo() && Window.GetStop() == FName(TEXT("dim:2"));
    }, true));
    Out.Add(StAcKeys(Name(TEXT("undo_point")), {EKeys::Z}, [State](FStWindow& Window, FString& Said)
    {
        Said = FString::Printf(TEXT("%lld points again after Z"), Window.GetModel().PointsToPlace());
        return Window.GetModel().PointsToPlace() == State->Before + 1 && !Window.GetModel().CanUndo();
    }, false));
    Out.Add(StAcKeys(Name(TEXT("class")), {EKeys::E}, StAcOn(EPage::Class), true));
    Out.Add(StAcKeys(Name(TEXT("class_road")), {EKeys::Down, EKeys::Down}, StAcOn(EPage::Class), true));
    Out.Add(StAcKeys(Name(TEXT("skills")), {EKeys::E}, StAcOn(EPage::Skills), true));
    Out.Add(StAcKeys(Name(TEXT("skill_raise_undo")), {EKeys::Down, EKeys::Right, EKeys::Enter}, [State](FStWindow& Window, FString& Said)
    {
        Said = TEXT("Right reaches the button; Enter raises the rank");
        return Window.GetPage() == EPage::Skills && Window.GetModel().CanUndo() && Window.GetStop() == FName(TEXT("raise"));
    }, true));
    Out.Add(StAcKeys(Name(TEXT("equipment")), {EKeys::Z, EKeys::E, EKeys::Down}, StAcOn(EPage::Equipment), true));

    // Round the pages again by gamepad: shoulders, D-pad, left stick.
    Out.Add(StAcKeys(Name(TEXT("pad_skills")), {EKeys::Gamepad_LeftShoulder, EKeys::Gamepad_DPad_Left, EKeys::Gamepad_DPad_Down, EKeys::Gamepad_LeftStick_Down}, StAcOn(EPage::Skills), true));
    Out.Add(StAcKeys(Name(TEXT("pad_class")), {EKeys::Gamepad_LeftShoulder, EKeys::Gamepad_DPad_Down}, StAcOn(EPage::Class), false));
    Out.Add(StAcKeys(Name(TEXT("pad_status")), {EKeys::Gamepad_LeftShoulder, EKeys::Gamepad_LeftStick_Down, EKeys::Gamepad_FaceButton_Bottom, EKeys::Gamepad_FaceButton_Left}, [](FStWindow& Window, FString& Said)
    {
        Said = TEXT("the stick moves, A places a point and X puts it back");
        return Window.GetPage() == EPage::Status && !Window.GetModel().CanUndo() && Window.IsGamepadLast();
    }, true));
    Out.Add(StAcKeys(Name(TEXT("pad_equipment")), {EKeys::Gamepad_LeftShoulder}, StAcOn(EPage::Equipment), false));

    // A new level, from the test's menu.
    Out.Add(StAcKeys(Name(TEXT("before_level")), {}, [State](FStWindow& Window, FString& Said)
    {
        State->LevelBefore = Window.GetModel().Level();
        Said = FString::Printf(TEXT("level %d before the next floor"), State->LevelBefore);
        return State->LevelBefore > 0;
    }, false));
    Out.Add(StAcKeys(Name(TEXT("level_up")), StAcOption(6), [State](FStWindow& Window, FString& Said)
    {
        Said = FString::Printf(TEXT("level %d after it"), Window.GetModel().Level());
        return Window.GetOverlay() == EOverlay::LevelUp && Window.GetModel().Level() > State->LevelBefore;
    }, true));
    Out.Add(StAcKeys(Name(TEXT("level_up_place")), {EKeys::Gamepad_FaceButton_Bottom}, [](FStWindow& Window, FString& Said)
    {
        Said = TEXT("the notice leads to the six dimensions");
        return Window.GetPage() == EPage::Status && Window.GetOverlay() == EOverlay::None && Window.GetStop() == FName(TEXT("dim:0"));
    }, false));

    // The day after a fall.
    Out.Add(StAcKeys(Name(TEXT("fall_status")), StAcOption(3), [](FStWindow& Window, FString& Said)
    {
        Said = FString::Printf(TEXT("the Tower rests; level %d, %d at the best"), Window.GetModel().Level(), Window.GetModel().HighestLevel());
        return !Window.GetModel().IsTowerOpen() && Window.GetModel().Level() < Window.GetModel().HighestLevel();
    }, true));
    Out.Add(StAcKeys(Name(TEXT("fall_equipment")), {EKeys::Q}, StAcOn(EPage::Equipment), true));
    Out.Add(StAcKeys(Name(TEXT("options")), {EKeys::F2}, Over(EOverlay::Options, TEXT("F2 opens the test's own menu")), true));
    Out.Add(StAcKeys(Name(TEXT("options_closed")), {EKeys::Escape}, StAcOn(EPage::Equipment), false));
}
} // namespace

namespace PWAcceptance
{
void AppendStatusWindowSteps(TArray<FStepDef>& OutSteps)
{
    using EPage = FStWindow::EPage;
    OutSteps.Add(StAcOpen());
    OutSteps.Add(StAcResize(1920, 1080));
    StAcRound(OutSteps, TEXT("1920x1080"), 3);
    OutSteps.Add(StAcKeys(TEXT("1920x1080_status_for_frames"), StAcOption(2), StAcOn(EPage::Status), false));
    OutSteps.Add(StAcFrames(TEXT("1920x1080_frame_times")));

    OutSteps.Add(StAcResize(853, 480));
    StAcRound(OutSteps, TEXT("853x480"), 3);
    OutSteps.Add(StAcKeys(TEXT("853x480_status_for_frames"), StAcOption(2), StAcOn(EPage::Status), false));
    OutSteps.Add(StAcFrames(TEXT("853x480_frame_times")));
    // The rest of the narrow page, reached by going down past the last stop.
    OutSteps.Add(StAcKeys(TEXT("853x480_status_end"), StAcTimes(EKeys::Down, 12), StAcOn(EPage::Status), true));

    // Large text: 150% on 1280x720 is the narrow page, as section 6 of the design says; 150% on 853x480 is the smallest page there is.
    OutSteps.Add(StAcResize(1280, 720));
    OutSteps.Add(StAcKeys(TEXT("1280x720_status"), {}, StAcOn(EPage::Status), true));
    OutSteps.Add(StAcKeys(TEXT("1280x720_text150_status"), StAcJoin(StAcJoin({EKeys::F2}, StAcTimes(EKeys::Down, 4)), {EKeys::Right, EKeys::Right, EKeys::Enter, EKeys::Escape}),
        [](FStWindow& Window, FString& Said)
        {
            Said = FString::Printf(TEXT("text at %.0f%%, laid out for %.0fx%.0f"), Window.GetTextScale() * 100.0f, Window.GetLogicalSize().X, Window.GetLogicalSize().Y);
            return FMath::IsNearlyEqual(Window.GetTextScale(), 1.5f) && Window.IsCompact();
        }, true));
    OutSteps.Add(StAcResize(853, 480, TEXT("_large_text")));
    OutSteps.Add(StAcKeys(TEXT("853x480_text150_status"), {EKeys::Down}, StAcOn(EPage::Status), true));
    OutSteps.Add(StAcKeys(TEXT("853x480_text150_skills"), {EKeys::E, EKeys::E}, StAcOn(EPage::Skills), true));
    OutSteps.Add(StAcKeys(TEXT("853x480_text150_offer"), StAcOption(0), [](FStWindow& Window, FString& Said) { Said = TEXT("the offer at the largest text"); return Window.IsOfferShown(); }, true));

    // Reduced motion: the game's own setting, turned on by the same menu and put back afterwards.
    const TSharedRef<FStAcState> State = MakeShared<FStAcState>();
    FStepDef Reduced;
    Reduced.Name = TEXT("reduced_motion");
    Reduced.TimeoutSeconds = 20.0;
    Reduced.Run = [State](UPWAcceptanceSubsystem&, FStepRuntime& Rt) -> FStepOutcome
    {
        const TSharedPtr<FStWindow> Window = FStWindow::GetLive();
        if (!Window.IsValid())
        {
            return FStepOutcome::Fail(TEXT("the status window is not open"));
        }
        if (Rt.Phase == 0)
        {
            State->bMotionBefore = UPerfectWorldPresentationSettings::Get().IsReducedMotion();
            UPerfectWorldPresentationSettings::Get().SetReducedMotion(true);
            Window->SetMoment(PWStatus::EMoment::Autumn);
            Window->OpenPage(EPage::Class);
            const bool bStill = Window->IsStill();
            UPerfectWorldPresentationSettings::Get().SetReducedMotion(State->bMotionBefore);
            return bStill ? FStepOutcome::Pass(TEXT("with reduced motion a page is simply there; the setting was put back"))
                          : FStepOutcome::Fail(TEXT("something still moves with reduced motion on"));
        }
        return FStepOutcome::Wait();
    };
    OutSteps.Add(Reduced);

    // Closing gives the title back, and its marked row opens the window again.
    FStepDef Title;
    Title.Name = TEXT("title_row_opens_it_again");
    Title.TimeoutSeconds = 40.0;
    Title.Run = [](UPWAcceptanceSubsystem&, FStepRuntime& Rt) -> FStepOutcome
    {
        const TSharedPtr<FStWindow> Window = FStWindow::GetLive();
        if (Rt.Phase == 0)
        {
            if (Window.IsValid() && Window->IsStopFocused())
            {
                StAcKey(EKeys::Escape);
                Rt.NextPhase();
            }
            return FStepOutcome::Wait();
        }
        if (Rt.InPhase() < 1.0)
        {
            return FStepOutcome::Wait();
        }
        if (Rt.Phase == 1)
        {
            if (Window.IsValid())
            {
                return FStepOutcome::Fail(TEXT("Escape did not close the window"));
            }
            Rt.NextPhase();
            return FStepOutcome::Wait();
        }
        if (Rt.Phase == 2)
        {
            // Up from the first row stops at the top; Down eight times is past the last row, whatever is saved.
            for (int32 Index = 0; Index < 8; ++Index)
            {
                StAcKey(EKeys::Down);
            }
            Rt.NextPhase();
            return FStepOutcome::Wait();
        }
        if (Rt.Phase == 3)
        {
            StAcKey(EKeys::Enter);
            Rt.NextPhase();
            return FStepOutcome::Wait();
        }
        return Window.IsValid() && Window->IsOfferShown() ? FStepOutcome::Pass(TEXT("Escape gave the title back; its last row, 'Test: status windows', opened the window again"))
                                                          : FStepOutcome::Fail(TEXT("the title's test row did not open the window"));
    };
    OutSteps.Add(Title);
}
} // namespace PWAcceptance
