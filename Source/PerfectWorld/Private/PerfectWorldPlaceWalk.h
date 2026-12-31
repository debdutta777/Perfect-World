#pragma once

#include "CoreMinimal.h"
#include "GameFramework/Actor.h"
#include "PerfectWorldPlaceWalk.generated.h"

class APerfectWorldPlayerCharacter;
class APlayerController;
class APWDoorActor;

/**
 * Plays a written route in a place with the player's own keys (W, Shift, Space, E pressed through the player controller) and reports every fall, stuck
 * spot and refused door. Development builds only. -PWPlaceRoute= names a text file, one order a line, centimetres and degrees:
 *
 *   at X Y Z YAW NAME          stand there (the only order that does not walk; Z is the floor)
 *   walk X Y NAME              walk to within 35 cm; "run" the same with Shift, "hop" running and jumping all the way
 *   door ID open|close NAME    face the door, wait for the prompt, press E, wait until the leaves have settled
 *   try X Y NAME               face the point, wait for the prompt, press E and note the message (a locked door)
 *   jumps N YAW NAME           N jumps on the spot, every second one while pushing towards YAW
 *   push YAW SECONDS NAME      hold W and Shift towards YAW, jumping once a second; ends wherever it ends
 *   view first|third           camera
 *   shot YAW PITCH NAME        a picture <NAME>.png
 *   turnshot YAW PITCH SPEED NAME   the same while the view turns at SPEED degrees a second and passes YAW: what moves is blurred, or not
 *   key KEY NAME               press one key (T, G, ...) and wait a second and a half
 *   wait SECONDS NAME          stand still, for measurements
 *   exec COMMAND... NAME       a console command, for measurements
 *   leave KEYS NAME            Escape twice, which must end the game
 *
 * Every order also gets its frames by the wall clock: mean, the slowest in a hundred and the slowest, and each frame over 33 ms is listed with what the
 * game, the render thread and the graphics card took. Frames in which a picture is taken do not count.
 *
 * Writes walk.csv (ten rows a second: time, order, x, y, floor z, speed, falling, key) and walk.json in the -PWPlaceWalk= folder, then leaves the game.
 */
UCLASS(NotPlaceable)
class APWPlaceWalk : public AActor
{
    GENERATED_BODY()

public:
    APWPlaceWalk();
    static void StartIfAsked(UWorld* World);
    virtual void Tick(float DeltaSeconds) override;

private:
    struct FOrder
    {
        FString Verb;
        TArray<FString> Args;
        FString Name;
    };
    struct FResult
    {
        FString Name;
        FString Verb;
        FString Note;
        bool bOk = false;
        double Seconds = 0.0;
        double Fps = 0.0;
        double MeanMs = 0.0;
        double P99Ms = 0.0;
        double WorstMs = 0.0;
        FVector PartMs = FVector::ZeroVector; // mean of the game thread, the render thread and the card
    };

    void Hold(const FKey& Key, bool bDown);
    void ReleaseAll();
    void Finish(bool bOk, const FString& Note);
    void WriteReport(bool bCompleted) const;
    void RunOrder(const FOrder& Order, float DeltaSeconds);
    void TickWalk(const FOrder& Order, bool bRun, bool bHop);
    void TickDoor(const FOrder& Order);
    void TickTry(const FOrder& Order);
    void TickJumps(const FOrder& Order);
    void TickPush(const FOrder& Order);
    void TickShot(const FOrder& Order, bool bTurning);
    void TickAct(const FOrder& Order);
    void Measure();
    APWDoorActor* FindDoor(FName Id) const;
    double FloorZ() const;
    void Face(const FVector& Point) const;

    TArray<FOrder> Orders;
    TArray<FResult> Results;
    TArray<FString> Rows;
    TArray<FString> Stuck;
    TArray<FString> Falls;
    TSet<FKey> Down;
    FString OutDir;
    int32 Index = 0;
    int32 Phase = 0;
    double Elapsed = 0.0;
    double PhaseAt = 0.0;
    double Total = 0.0;
    double RealSeconds = 0.0; // of this order, not clamped
    double Longest = 0.0;
    int32 Frames = 0;
    FVector PartMs = FVector::ZeroVector;
    TArray<float> FrameMs; // of this order, by the wall clock
    TArray<FString> Slow;
    double LastClock = 0.0;
    bool bPictureFrame = false;
    double NextRow = 0.0;
    double ProbeAt = 0.0;
    FVector ProbeFrom = FVector::ZeroVector;
    FVector StartedAt = FVector::ZeroVector;
    // jumps
    int32 Jumps = 0;
    int32 JumpsLanded = 0;
    double JumpFrom = 0.0;
    double JumpTop = 0.0;
    double JumpBegan = 0.0;
    double BestHeight = 0.0;
    double LeastHeight = 1.0e9;
    double SumAir = 0.0;
    int32 Pictures = 0;
    bool bInAir = false;
    double AirTop = 0.0;

    UPROPERTY()
    TObjectPtr<APerfectWorldPlayerCharacter> Pawn;
    UPROPERTY()
    TObjectPtr<APlayerController> Player;
};
