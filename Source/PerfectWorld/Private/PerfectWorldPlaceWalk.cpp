#include "PerfectWorldPlaceWalk.h"

#include "Components/CapsuleComponent.h"
#include "Engine/World.h"
#include "EngineUtils.h"
#include "GameFramework/CharacterMovementComponent.h"
#include "GameFramework/PlayerController.h"
#include "HAL/FileManager.h"
#include "HAL/PlatformMisc.h"
#include "InputCoreTypes.h"
#include "InputKeyEventArgs.h"
#include "Misc/CommandLine.h"
#include "Misc/FileHelper.h"
#include "Misc/Parse.h"
#include "Misc/Paths.h"
#include "PerfectWorldDoorActor.h"
#include "PerfectWorldInteractionComponent.h"
#include "PerfectWorldPlaceMood.h"
#include "PerfectWorldPlayerCharacter.h"
#include "RHIStats.h"
#include "RenderTimer.h"
#include "UnrealClient.h"

DEFINE_LOG_CATEGORY_STATIC(LogPWPlaceWalk, Log, All);

namespace
{
constexpr double ArriveCm = 35.0;
constexpr double StuckSeconds = 1.5;    // no headway for this long with the key held is a stuck spot
constexpr double StuckCm = 15.0;
constexpr double DeepFallCm = 250.0;    // no drop in a place is this deep: whoever falls further went through something

FString Quoted(const FString& Text)
{
    return TEXT("\"") + Text.Replace(TEXT("\\"), TEXT("/")).Replace(TEXT("\""), TEXT("'")).Replace(TEXT("\n"), TEXT(" ")) + TEXT("\"");
}
} // namespace

APWPlaceWalk::APWPlaceWalk()
{
    PrimaryActorTick.bCanEverTick = true;
    PrimaryActorTick.TickGroup = TG_PostUpdateWork;
}

void APWPlaceWalk::StartIfAsked(UWorld* World)
{
#if !UE_BUILD_SHIPPING
    FString Out;
    FString Route;
    if (World == nullptr || !FParse::Value(FCommandLine::Get(), TEXT("PWPlaceWalk="), Out) || !FParse::Value(FCommandLine::Get(), TEXT("PWPlaceRoute="), Route))
    {
        return;
    }
    TArray<FString> Lines;
    APWPlaceWalk* Walk = World->SpawnActor<APWPlaceWalk>();
    if (Walk == nullptr || !FFileHelper::LoadFileToStringArray(Lines, *Route))
    {
        UE_LOG(LogPWPlaceWalk, Error, TEXT("PLACEWALK no route %s"), *Route);
        FPlatformMisc::RequestExit(false);
        return;
    }
    Walk->OutDir = Out;
    for (const FString& Line : Lines)
    {
        FOrder Order;
        Line.TrimStartAndEnd().ParseIntoArrayWS(Order.Args);
        if (Order.Args.Num() < 2 || Order.Args[0].StartsWith(TEXT("#")))
        {
            continue;
        }
        Order.Verb = Order.Args[0];
        Order.Args.RemoveAt(0);
        Order.Name = Order.Args.Last();
        Walk->Orders.Add(Order);
    }
    IFileManager::Get().MakeDirectory(*Out, true);
    Walk->Rows.Add(TEXT("t,order,x,y,feet,speed,falling,yaw"));
    UE_LOG(LogPWPlaceWalk, Display, TEXT("PLACEWALK %d orders"), Walk->Orders.Num());
#endif
}

void APWPlaceWalk::Hold(const FKey& Key, const bool bDown)
{
    if (Player == nullptr || Down.Contains(Key) == bDown)
    {
        return;
    }
    if (bDown) { Down.Add(Key); } else { Down.Remove(Key); }
    Player->InputKey(FInputKeyEventArgs::CreateSimulated(Key, bDown ? IE_Pressed : IE_Released, bDown ? 1.0f : 0.0f));
}

void APWPlaceWalk::ReleaseAll()
{
    for (const FKey& Key : Down.Array())
    {
        Hold(Key, false);
    }
}

double APWPlaceWalk::FloorZ() const
{
    return Pawn->GetActorLocation().Z - Pawn->GetCapsuleComponent()->GetScaledCapsuleHalfHeight();
}

void APWPlaceWalk::Face(const FVector& Point) const
{
    const FVector Way = Point - Pawn->GetActorLocation();
    Player->SetControlRotation(FRotator(0.0, Way.Rotation().Yaw, 0.0));
}

APWDoorActor* APWPlaceWalk::FindDoor(const FName Id) const
{
    for (TActorIterator<APWDoorActor> It(GetWorld()); It; ++It)
    {
        if (It->GetDoorId() == Id)
        {
            return *It;
        }
    }
    return nullptr;
}

void APWPlaceWalk::Finish(const bool bOk, const FString& Note)
{
    ReleaseAll();
    const FOrder& Order = Orders[Index];
    FResult Result{Order.Name, Order.Verb, Note, bOk, Elapsed, Frames / FMath::Max(RealSeconds, 0.001)};
    if (FrameMs.Num() > 0)
    {
        FrameMs.Sort();
        double Sum = 0.0;
        for (const float Ms : FrameMs)
        {
            Sum += Ms;
        }
        Result.MeanMs = Sum / FrameMs.Num();
        Result.PartMs = PartMs / FrameMs.Num();
        Result.P99Ms = FrameMs[FMath::Min(FrameMs.Num() - 1, FMath::FloorToInt32(FrameMs.Num() * 0.99))];
        Result.WorstMs = FrameMs.Last();
        FrameMs.Reset();
    }
    Results.Add(Result);
    Frames = 0;
    PartMs = FVector::ZeroVector;
    RealSeconds = 0.0;
    UE_LOG(LogPWPlaceWalk, Display, TEXT("PLACEWALK %s %s %s: %s"), bOk ? TEXT("ok") : TEXT("FAIL"), *Order.Verb, *Order.Name, *Note);
    ++Index;
    Phase = 0;
    Elapsed = PhaseAt = 0.0;
    ProbeAt = 0.0;
    ProbeFrom = StartedAt = Pawn->GetActorLocation();
    WriteReport(false);
}

void APWPlaceWalk::Measure()
{
    const double Clock = FPlatformTime::Seconds();
    const double Ms = LastClock > 0.0 ? (Clock - LastClock) * 1000.0 : 0.0;
    LastClock = Clock;
    const bool bPicture = bPictureFrame;
    bPictureFrame = FScreenshotRequest::IsScreenshotRequested();
    if (Ms <= 0.0 || bPicture || bPictureFrame || !Orders.IsValidIndex(Index) || Orders[Index].Verb == TEXT("at") || (Orders[Index].Verb.EndsWith(TEXT("shot")) && Phase > 0))
    {
        return;
    }
    FrameMs.Add(static_cast<float>(Ms));
    PartMs += FVector(FPlatformTime::ToMilliseconds(GGameThreadTime), FPlatformTime::ToMilliseconds(GRenderThreadTime), FPlatformTime::ToMilliseconds(RHIGetGPUFrameCycles()));
    if (Ms > 33.4 && Slow.Num() < 400)
    {
        Slow.Add(FString::Printf(TEXT("%.2f s %s: %.1f ms, game %.1f, render %.1f, card %.1f"), Total, *Orders[Index].Name, Ms, FPlatformTime::ToMilliseconds(GGameThreadTime),
                                 FPlatformTime::ToMilliseconds(GRenderThreadTime), FPlatformTime::ToMilliseconds(RHIGetGPUFrameCycles())));
        UE_LOG(LogPWPlaceWalk, Display, TEXT("PLACEWALK SLOW %s"), *Slow.Last());
    }
}

void APWPlaceWalk::WriteReport(const bool bCompleted) const
{
    int32 Failed = 0;
    FString Json = TEXT("{\"orders\":[");
    for (int32 I = 0; I < Results.Num(); ++I)
    {
        const FResult& R = Results[I];
        Failed += R.bOk ? 0 : 1;
        Json += FString::Printf(TEXT("%s\n{\"name\":%s,\"verb\":%s,\"ok\":%s,\"seconds\":%.1f,\"fps\":%.0f,\"mean_ms\":%.2f,\"p99_ms\":%.1f,\"worst_ms\":%.1f,\"game_ms\":%.1f,\"render_ms\":%.1f,\"card_ms\":%.1f,\"note\":%s}"), I ? TEXT(",") : TEXT(""), *Quoted(R.Name), *Quoted(R.Verb),
                                R.bOk ? TEXT("true") : TEXT("false"), R.Seconds, R.Fps, R.MeanMs, R.P99Ms, R.WorstMs, R.PartMs.X, R.PartMs.Y, R.PartMs.Z, *Quoted(R.Note));
    }
    const auto List = [](const TArray<FString>& Items)
    {
        FString Text = TEXT("[");
        for (int32 I = 0; I < Items.Num(); ++I)
        {
            Text += (I ? TEXT(",\n") : TEXT("")) + Quoted(Items[I]);
        }
        return Text + TEXT("]");
    };
    Json += TEXT("],\n\"stuck\":") + List(Stuck) + TEXT(",\n\"falls\":") + List(Falls) + TEXT(",\n\"slow\":") + List(Slow);
    Json += FString::Printf(TEXT(",\n\"planned\":%d,\"done\":%d,\"failed\":%d,\"jumps\":%d,\"landed\":%d,\"highest_cm\":%.1f,\"lowest_cm\":%.1f,\"mean_air_s\":%.3f,\"seconds\":%.0f,\"longest_frame_s\":%.2f,\"completed\":%s}\n"),
                            Orders.Num(), Results.Num(), Failed, Jumps, JumpsLanded, BestHeight, LeastHeight > 1.0e8 ? 0.0 : LeastHeight, JumpsLanded ? SumAir / JumpsLanded : 0.0, Total, Longest,
                            bCompleted ? TEXT("true") : TEXT("false"));
    FFileHelper::SaveStringToFile(Json, *(OutDir / TEXT("walk.json")));
    FFileHelper::SaveStringToFile(FString::Join(Rows, TEXT("\n")), *(OutDir / TEXT("walk.csv")));
}

void APWPlaceWalk::Tick(const float DeltaSeconds)
{
    Super::Tick(DeltaSeconds);
    Total += DeltaSeconds;
    Player = GetWorld()->GetFirstPlayerController();
    Pawn = Player != nullptr ? Cast<APerfectWorldPlayerCharacter>(Player->GetPawn()) : nullptr;
    if (Pawn == nullptr && Total > 60.0 && Phase == 0)
    {
        Phase = 1;
        Falls.Add(TEXT("no player: the level gave no free place to stand at the start"));
        WriteReport(false);
        UE_LOG(LogPWPlaceWalk, Error, TEXT("PLACEWALK_DONE no player"));
        FPlatformMisc::RequestExit(false);
    }
    if (Pawn == nullptr || Total < 6.0) // shaders, textures and light settle first
    {
        return;
    }
    Measure();
    Elapsed += FMath::Min(DeltaSeconds, 0.1f);
    RealSeconds += DeltaSeconds;
    Longest = FMath::Max(Longest, static_cast<double>(DeltaSeconds));
    ++Frames;
    if (Index >= Orders.Num())
    {
        if (Phase == 0)
        {
            Phase = 1;
            WriteReport(true);
            UE_LOG(LogPWPlaceWalk, Display, TEXT("PLACEWALK_DONE %d orders, %d stuck, %d falls"), Results.Num(), Stuck.Num(), Falls.Num());
            FPlatformMisc::RequestExit(false);
        }
        return;
    }

    const FVector Here = Pawn->GetActorLocation();
    const UCharacterMovementComponent* Movement = Pawn->GetCharacterMovement();
    const bool bFalling = Movement->IsFalling();
    if (Total >= NextRow)
    {
        NextRow = Total + 0.1;
        Rows.Add(FString::Printf(TEXT("%.2f,%s,%.1f,%.1f,%.1f,%.0f,%d,%.0f"), Total, *Orders[Index].Name, Here.X, Here.Y, FloorZ(), Movement->Velocity.Size2D(), bFalling ? 1 : 0,
                                 Player->GetControlRotation().Yaw));
    }
    // Every deep drop is a fault, whatever is being done.
    AirTop = bFalling ? (bInAir ? FMath::Max(AirTop, FloorZ()) : FloorZ()) : AirTop;
    if (bFalling && AirTop - FloorZ() > DeepFallCm)
    {
        Falls.Add(FString::Printf(TEXT("%s: fell from %.0f to %.0f at (%.0f, %.0f)"), *Orders[Index].Name, AirTop, FloorZ(), Here.X, Here.Y));
        Pawn->TeleportTo(StartedAt + FVector(0.0, 0.0, 20.0), Pawn->GetActorRotation());
        Pawn->GetCharacterMovement()->StopMovementImmediately();
        bInAir = false;
        Finish(false, TEXT("fell"));
        return;
    }
    bInAir = bFalling;
    RunOrder(Orders[Index], DeltaSeconds);
}

void APWPlaceWalk::RunOrder(const FOrder& Order, float)
{
    const FString& Verb = Order.Verb;
    if (Verb == TEXT("walk")) { TickWalk(Order, false, false); }
    else if (Verb == TEXT("run")) { TickWalk(Order, true, false); }
    else if (Verb == TEXT("hop")) { TickWalk(Order, true, true); }
    else if (Verb == TEXT("door")) { TickDoor(Order); }
    else if (Verb == TEXT("try")) { TickTry(Order); }
    else if (Verb == TEXT("jumps")) { TickJumps(Order); }
    else if (Verb == TEXT("push")) { TickPush(Order); }
    else if (Verb == TEXT("shot")) { TickShot(Order, false); }
    else if (Verb == TEXT("turnshot")) { TickShot(Order, true); }
    else if (Verb == TEXT("act") && Order.Args.Num() >= 5) { TickAct(Order); }
    else if (Verb == TEXT("wait"))
    {
        if (Elapsed > FCString::Atod(*Order.Args[0]))
        {
            Finish(true, TEXT("waited"));
        }
    }
    else if (Verb == TEXT("key"))
    {
        const FKey Key(*Order.Args[0]);
        Hold(Key, Elapsed < 0.1);
        if (Elapsed > 1.5)
        {
            const APWPlaceMood* const Light = APWPlaceMood::Get(GetWorld());
            Finish(Key.IsValid(), Light != nullptr ? Light->GetNotice().ToString() : TEXT("no moods here"));
        }
    }
    else if (Verb == TEXT("view"))
    {
        const bool bThird = Order.Args[0] == TEXT("third");
        if ((Pawn->IsFirstPerson() ? false : true) != bThird)
        {
            Player->InputKey(FInputKeyEventArgs::CreateSimulated(EKeys::V, IE_Pressed, 1.0f));
            Player->InputKey(FInputKeyEventArgs::CreateSimulated(EKeys::V, IE_Released, 0.0f));
        }
        if (Elapsed > 0.3)
        {
            Finish(Pawn->IsFirstPerson() != bThird, bThird ? TEXT("third person") : TEXT("first person"));
        }
    }
    else if (Verb == TEXT("exec"))
    {
        // A console command, words joined by blanks; three seconds for it to work.
        if (Phase == 0)
        {
            Phase = 1;
            TArray<FString> Words = Order.Args;
            Words.Pop();
            Player->ConsoleCommand(FString::Join(Words, TEXT(" ")), true);
        }
        else if (Elapsed > 3.0)
        {
            Finish(true, TEXT("done"));
        }
    }
    else if (Verb == TEXT("leave"))
    {
        // Escape twice, as the player leaves; the report is complete before the game goes.
        Hold(EKeys::Escape, FMath::Fmod(Elapsed, 1.0) > 0.5 && FMath::Fmod(Elapsed, 1.0) < 0.6);
        if (Phase == 0 && Elapsed > 0.1)
        {
            Phase = 1;
            Results.Add({Order.Name, Verb, TEXT("Escape twice"), true, 0.0, 0.0});
            WriteReport(true);
            Results.Pop();
            UE_LOG(LogPWPlaceWalk, Display, TEXT("PLACEWALK_LEAVING %d orders, %d stuck, %d falls"), Results.Num() + 1, Stuck.Num(), Falls.Num());
        }
        else if (Elapsed > 5.0)
        {
            Finish(false, TEXT("Escape twice did not end the game"));
        }
    }
    else if (Verb == TEXT("at") && Order.Args.Num() >= 5)
    {
        if (Phase == 0)
        {
            Phase = 1;
            const FVector To(FCString::Atod(*Order.Args[0]), FCString::Atod(*Order.Args[1]), FCString::Atod(*Order.Args[2]) + PWPlayer::CapsuleHalfHeight + 3.0);
            Pawn->GetCharacterMovement()->StopMovementImmediately();
            if (!Pawn->TeleportTo(To, FRotator(0.0, FCString::Atod(*Order.Args[3]), 0.0)))
            {
                Finish(false, TEXT("no room to stand there"));
                return;
            }
            StartedAt = To; // a later fall brings the body back here, and the way down from where it was before is no fall
            bInAir = false;
            Player->SetControlRotation(FRotator(0.0, FCString::Atod(*Order.Args[3]), 0.0));
        }
        else if (Elapsed > 0.25)
        {
            const double Off = FloorZ() - FCString::Atod(*Order.Args[2]);
            Finish(FMath::Abs(Off) < 12.0, FString::Printf(TEXT("feet %.1f, %.1f from the floor given"), FloorZ(), Off));
        }
    }
    else
    {
        Finish(false, TEXT("unknown order"));
    }
}

void APWPlaceWalk::TickWalk(const FOrder& Order, const bool bRun, const bool bHop)
{
    const FVector To(FCString::Atod(*Order.Args[0]), FCString::Atod(*Order.Args[1]), Pawn->GetActorLocation().Z);
    if (Phase == 0)
    {
        Phase = 1;
        StartedAt = ProbeFrom = Pawn->GetActorLocation();
        ProbeAt = 0.0;
    }
    const double Left = FVector::Dist2D(To, Pawn->GetActorLocation());
    if (Left <= ArriveCm)
    {
        Finish(true, FString::Printf(TEXT("%.0f m, feet %.1f"), FVector::Dist2D(StartedAt, To) / 100.0, FloorZ()));
        return;
    }
    Face(To);
    Hold(EKeys::LeftShift, bRun);
    Hold(EKeys::W, true);
    if (bHop)
    {
        Hold(EKeys::SpaceBar, FMath::Fmod(Elapsed, 0.9) < 0.1);
    }
    if (Elapsed - ProbeAt >= StuckSeconds)
    {
        const double Moved = FVector::Dist2D(ProbeFrom, Pawn->GetActorLocation());
        if (Moved < StuckCm)
        {
            const FVector Here = Pawn->GetActorLocation();
            Stuck.Add(FString::Printf(TEXT("%s: stuck at (%.0f, %.0f) feet %.1f, %.1f m short"), *Order.Name, Here.X, Here.Y, FloorZ(), Left / 100.0));
            Finish(false, Stuck.Last());
            return;
        }
        ProbeAt = Elapsed;
        ProbeFrom = Pawn->GetActorLocation();
    }
    const double Limit = 8.0 + FVector::Dist2D(StartedAt, To) / (bRun ? 250.0 : 90.0);
    if (Elapsed > Limit)
    {
        Finish(false, FString::Printf(TEXT("too slow: %.1f m left after %.0f s"), Left / 100.0, Elapsed));
    }
}

void APWPlaceWalk::TickDoor(const FOrder& Order)
{
    APWDoorActor* Door = FindDoor(FName(*Order.Args[0]));
    const bool bWant = Order.Args.IsValidIndex(1) && Order.Args[1] == TEXT("open");
    if (Door == nullptr)
    {
        Finish(false, TEXT("no such door"));
        return;
    }
    if (Phase == 0)
    {
        Face(Door->GetInteractionPoint());
        const UPWInteractionComponent* Interaction = Pawn->FindComponentByClass<UPWInteractionComponent>();
        if (Door->IsOpen() == bWant && !Door->IsMoving())
        {
            Finish(true, TEXT("already so"));
        }
        else if (Interaction != nullptr && Interaction->GetTarget() == Door && Interaction->IsPromptVisible() && Elapsed > 0.3)
        {
            Phase = 1;
            PhaseAt = Elapsed;
            Hold(EKeys::E, true);
        }
        else if (Elapsed > 4.0)
        {
            Finish(false, FString::Printf(TEXT("no prompt; the target is %s"), Interaction != nullptr ? *GetNameSafe(Interaction->GetTarget()) : TEXT("none")));
        }
        return;
    }
    if (Elapsed - PhaseAt > 0.1)
    {
        Hold(EKeys::E, false);
    }
    if (Elapsed - PhaseAt > 0.3 && !Door->IsMoving())
    {
        const bool bOk = Door->IsOpen() == bWant && FMath::IsNearlyEqual(FMath::Abs(Door->GetCurrentAngleDegrees()), bWant ? Door->GetOpenAngle() : 0.0f, 1.0f);
        Finish(bOk, FString::Printf(TEXT("%.0f degrees after %.1f s"), Door->GetCurrentAngleDegrees(), Elapsed - PhaseAt));
    }
    else if (Elapsed - PhaseAt > 5.0)
    {
        Finish(false, TEXT("the door never settled"));
    }
}

void APWPlaceWalk::TickTry(const FOrder& Order)
{
    Face(FVector(FCString::Atod(*Order.Args[0]), FCString::Atod(*Order.Args[1]), 0.0));
    const UPWInteractionComponent* Interaction = Pawn->FindComponentByClass<UPWInteractionComponent>();
    if (Phase == 0 && Elapsed > 0.5 && Interaction->IsPromptVisible())
    {
        Phase = 1;
        PhaseAt = Elapsed;
        Hold(EKeys::E, true);
    }
    else if (Phase == 1 && Elapsed - PhaseAt > 0.2)
    {
        Finish(Interaction->IsNoticeVisible(), Interaction->GetPromptVerb().ToString() + TEXT(": ") + Interaction->GetNotice().ToString());
    }
    else if (Elapsed > 4.0)
    {
        Finish(false, TEXT("no prompt"));
    }
}

void APWPlaceWalk::TickJumps(const FOrder& Order)
{
    const int32 Wanted = FCString::Atoi(*Order.Args[0]);
    const UCharacterMovementComponent* Movement = Pawn->GetCharacterMovement();
    if (Phase == 0) // on the ground: jump
    {
        if (JumpsLanded > 0 && Elapsed - PhaseAt < 0.08)
        {
            return;
        }
        if (Movement->IsMovingOnGround())
        {
            Player->SetControlRotation(FRotator(0.0, FCString::Atod(*Order.Args[1]) + (Jumps % 4 < 2 ? 0.0 : 180.0), 0.0));
            Hold(EKeys::W, Jumps % 2 == 1);
            Hold(EKeys::SpaceBar, true);
            JumpFrom = JumpTop = FloorZ();
            JumpBegan = GetWorld()->GetTimeSeconds();
            Phase = 1;
            PhaseAt = Elapsed;
        }
        return;
    }
    JumpTop = FMath::Max(JumpTop, FloorZ());
    if (Phase == 1 && Movement->IsFalling())
    {
        Phase = 2;
        ++Jumps;
    }
    else if (Phase == 1 && Elapsed - PhaseAt > 1.0)
    {
        Finish(false, FString::Printf(TEXT("the jump key did nothing after %d jumps"), Jumps));
    }
    else if (Phase == 2)
    {
        Hold(EKeys::SpaceBar, false);
        if (Movement->IsMovingOnGround())
        {
            ++JumpsLanded;
            SumAir += GetWorld()->GetTimeSeconds() - JumpBegan;
            BestHeight = FMath::Max(BestHeight, JumpTop - JumpFrom);
            LeastHeight = FMath::Min(LeastHeight, JumpTop - JumpFrom);
            Phase = 0;
            PhaseAt = Elapsed;
            if (Jumps % Wanted == 0)
            {
                Finish(true, FString::Printf(TEXT("%d jumps, all landed, feet %.1f"), Wanted, FloorZ()));
            }
        }
        else if (Elapsed - PhaseAt > 3.0)
        {
            Finish(false, TEXT("a jump never came down"));
        }
    }
}

void APWPlaceWalk::TickPush(const FOrder& Order)
{
    if (Phase == 0)
    {
        Phase = 1;
        StartedAt = Pawn->GetActorLocation();
    }
    Player->SetControlRotation(FRotator(0.0, FCString::Atod(*Order.Args[0]), 0.0));
    Hold(EKeys::LeftShift, true);
    Hold(EKeys::W, true);
    Hold(EKeys::SpaceBar, FMath::Fmod(Elapsed, 1.0) > 0.6 && FMath::Fmod(Elapsed, 1.0) < 0.7);
    if (Elapsed >= FCString::Atod(*Order.Args[1]))
    {
        const FVector Here = Pawn->GetActorLocation();
        Finish(true, FString::Printf(TEXT("ended (%.0f, %.0f) feet %.1f, %.2f m on"), Here.X, Here.Y, FloorZ(), FVector::Dist2D(Here, StartedAt) / 100.0));
    }
}

void APWPlaceWalk::TickAct(const FOrder& Order)
{
    // act yaw pitch keys seconds name: the keys (joined by +) are held and the picture is taken in the middle of the movement. A jump starts 0.35 s before it.
    const FString Path = OutDir / (Order.Name + TEXT(".png"));
    const double At = FCString::Atod(*Order.Args[3]);
    TArray<FString> Keys;
    Order.Args[2].ParseIntoArray(Keys, TEXT("+"));
    Player->SetControlRotation(FRotator(FCString::Atod(*Order.Args[1]), FCString::Atod(*Order.Args[0]), 0.0));
    for (const FString& Name : Keys)
    {
        const FKey Key(*Name);
        Hold(Key, Phase < 2 && (Key != EKeys::SpaceBar || (Elapsed > At - 0.35 && Elapsed < At - 0.2)));
    }
    if (Phase == 0 && Elapsed > At)
    {
        Phase = 1;
        PhaseAt = Elapsed;
        IFileManager::Get().Delete(*Path, false, true, true);
        FScreenshotRequest::RequestScreenshot(Path, true, false);
    }
    else if (Phase == 1 && !FScreenshotRequest::IsScreenshotRequested())
    {
        Phase = 2;
        PhaseAt = Elapsed;
    }
    else if (Phase == 2 && Elapsed - PhaseAt > 0.8)
    {
        ++Pictures;
        Finish(IFileManager::Get().FileSize(*Path) > 1024, Path);
    }
    else if (Elapsed > At + 15.0)
    {
        Finish(false, TEXT("no picture"));
    }
}

void APWPlaceWalk::TickShot(const FOrder& Order, const bool bTurning)
{
    const FString Path = OutDir / (Order.Name + TEXT(".png"));
    // A turn starts two and a half seconds before the picture and goes on after it, so the frame that is taken is one of many moving ones.
    const double Speed = bTurning ? FCString::Atod(*Order.Args[2]) : 0.0;
    Player->SetControlRotation(FRotator(FCString::Atod(*Order.Args[1]), FCString::Atod(*Order.Args[0]) + Speed * (Phase == 0 ? Elapsed - 2.5 : Elapsed - PhaseAt), 0.0));
    if (Phase == 0 && Elapsed > 2.5)
    {
        Phase = 1;
        PhaseAt = Elapsed;
        IFileManager::Get().Delete(*Path, false, true, true);
        FScreenshotRequest::RequestScreenshot(Path, true, false);
    }
    else if (Phase == 1 && Elapsed - PhaseAt > 0.7 && !FScreenshotRequest::IsScreenshotRequested())
    {
        ++Pictures;
        Finish(IFileManager::Get().FileSize(*Path) > 1024, Path);
    }
    else if (Phase == 1 && Elapsed - PhaseAt > 15.0)
    {
        Finish(false, TEXT("no picture"));
    }
}
