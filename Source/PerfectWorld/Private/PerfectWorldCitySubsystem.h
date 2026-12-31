#pragma once

#include "CoreMinimal.h"
#include "PerfectWorldCityStreamer.h"
#include "Subsystems/WorldSubsystem.h"
#include "PerfectWorldCitySubsystem.generated.h"

class APawn;
class SWidget;

namespace PWCity
{
/**
 * True with -PWCity on the command line, until the frame budget is measured (plan section 10, Stage 0). Without it nothing of the city
 * exists: no file is read, no box of the lane changes and nothing ticks.
 */
bool Enabled();

/** The invented parcel, game centimetres. The city begins outside it. */
FBox2D ParcelBounds();
/** The opening at the south end of Main Road, one point on the parcel's edge and the free width there (road and both footpaths). */
FVector ExitPoint();
double ExitWidth();
/** The part of a box that stays when the city is on: the lane's old ground slab must not cover the canal and the streets. */
FBox ClipToParcel(const FBox& Box);
/** True when a rectangle of the decorative skyline stands outside the parcel, where the city's own houses are now. */
bool LeavesParcel(double X0, double Y0, double X1, double Y1);
} // namespace PWCity

/** Owns the streamer of a played world, keeps the player on solid and dry ground, and shows the map credit. */
UCLASS()
class UPWCitySubsystem : public UTickableWorldSubsystem
{
    GENERATED_BODY()

public:
    static UPWCitySubsystem* Get(const UObject* WorldContext);

    virtual bool ShouldCreateSubsystem(UObject* Outer) const override;
    virtual void Deinitialize() override;
    virtual bool IsTickable() const override { return Streamer.IsValid(); }
    virtual void Tick(float DeltaTime) override;
    virtual TStatId GetStatId() const override { RETURN_QUICK_DECLARE_CYCLE_STAT(UPWCitySubsystem, STATGROUP_Tickables); }

    /** Called once by BuildKolkataLane. Does nothing without the switch or without map tiles. */
    void StartCity();
    /** Used by StartCity and by tests, which bring their own folder. */
    void StartWith(const PWCity::FStreamerSettings& Settings);

    PWCity::FCityStreamer* GetStreamer() const { return Streamer.Get(); }
    FVector GetViewer() const { return Viewer; }
    FVector GetFeet() const { return Feet; }
    /** The credit is on the screen. */
    bool IsCreditShown() const { return Credit.IsValid(); }
    /** Times the player was brought back from the water or from the edge of the map, and from below the ground (should stay 0). */
    int32 GetRescues() const { return Rescues; }
    int32 GetFallThroughs() const { return FallThroughs; }

private:
    void GuardPlayer(APawn& Pawn, float DeltaTime);
    void BringBack(APawn& Pawn, const TCHAR* Why);
    void ShowCredit();
    void HideCredit();
    /** Renderer settings that only the open city needs; put back when the world ends. */
    void TuneRenderer();
    void RestoreRenderer();

    TUniquePtr<PWCity::FCityStreamer> Streamer;
    TSharedPtr<SWidget> Credit;
    FVector Viewer = FVector::ZeroVector;
    FVector Feet = FVector::ZeroVector;
    FVector LastDry = FVector::ZeroVector;
    bool bHasDry = false;
    float NextCheck = 0.0f;
    int32 Rescues = 0;
    int32 FallThroughs = 0;
    TArray<TPair<FString, FString>> Tuned; // name, value before
};
