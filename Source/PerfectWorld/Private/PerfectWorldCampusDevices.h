#pragma once

#include "CoreMinimal.h"
#include "GameFramework/Actor.h"
#include "PerfectWorldInteractable.h"
#include "PerfectWorldCampusDevices.generated.h"

class APlayerController;
class UBoxComponent;
class UMaterialInterface;
class UStaticMesh;
class UStaticMeshComponent;

/** How the magitech of a campus moves. Plain numbers, so that tests need no world. */
namespace PWCampus
{
enum class EMove : uint8
{
    Spin,   // turns where it stands, Speed degrees a second
    Circle, // goes round its place, Radius away, Speed centimetres a second, nose ahead
    Line,   // to and fro along its own front, Radius to both sides; begins again at the back
    Bob     // rises and sinks by Lift, once in two times Speed seconds
};
struct FMove
{
    EMove Kind = EMove::Spin;
    double Radius = 0.0;
    double Speed = 0.0;
    double Lift = 0.0;
    double Phase = 0.0;
    FVector2D Tilt = FVector2D::ZeroVector; // degrees, pitch and roll
};
EMove KindOf(const FString& Name);
/** Where a mover is, Seconds after the start. */
FTransform PlaceAt(const FTransform& Home, const FMove& Move, double Seconds);

/** One step of a lift towards Goal: eases in and out, never passes it. Velocity is kept by the caller. */
double Ride(double Now, double Goal, double& Velocity, double DeltaSeconds);
/** The stop whose height is nearest. */
int32 NearestStop(const TArray<double>& Stops, double Z);
} // namespace PWCampus

/** A piece of a campus that moves by itself: a ring of a spire, a reading deck, a tile of the arena, a pod on its line. */
UCLASS()
class APWCampusMover : public AActor
{
    GENERATED_BODY()

public:
    APWCampusMover();
    virtual void BeginPlay() override;
    virtual void Tick(float DeltaSeconds) override;

    /** Opaque and see-through parts of the one thing. */
    UPROPERTY(EditAnywhere, Category = "Campus")
    TArray<TObjectPtr<UStaticMesh>> Art;
    /** spin, circle, line or bob. */
    UPROPERTY(EditAnywhere, Category = "Campus")
    FString Kind = TEXT("spin");
    UPROPERTY(EditAnywhere, Category = "Campus")
    double Radius = 0.0;
    UPROPERTY(EditAnywhere, Category = "Campus")
    double Speed = 0.0;
    UPROPERTY(EditAnywhere, Category = "Campus")
    double Lift = 0.0;
    UPROPERTY(EditAnywhere, Category = "Campus")
    double Phase = 0.0;
    UPROPERTY(EditAnywhere, Category = "Campus")
    FVector2D Tilt = FVector2D::ZeroVector;
    /** A body can stand on it. */
    UPROPERTY(EditAnywhere, Category = "Campus")
    bool bSolid = false;
    /** Farther than this nobody sees it: it is not drawn. 0 is always. */
    UPROPERTY(EditAnywhere, Category = "Campus")
    double SeenCm = 0.0;

private:
    UPROPERTY(Transient)
    TObjectPtr<UBoxComponent> Body;
    FTransform Home;
    PWCampus::FMove Move;
};

/**
 * A lift disc: called with E at any floor, ridden with E (up), E while looking down (down) or the number keys 0 to 9. A field closes every floor where the
 * disc is not, and the disc's own rim while it moves, so nobody can step into the shaft.
 */
UCLASS()
class APWCampusLift : public AActor, public IPWInteractable
{
    GENERATED_BODY()

public:
    APWCampusLift();
    virtual void BeginPlay() override;
    virtual void Tick(float DeltaSeconds) override;

    virtual FText GetInteractionVerb(const APawn* By) const override;
    virtual FVector GetInteractionPoint() const override;
    virtual int32 GetInteractionPriority() const override { return 9; }
    virtual void Interact(APawn* By) override;

    /** Sends the disc to a floor; out of range does nothing. */
    void SendTo(int32 Stop);
    int32 GetStop() const;
    bool IsMoving() const { return FMath::Abs(Velocity) > 0.01; }

    UPROPERTY(EditAnywhere, Category = "Campus")
    TArray<TObjectPtr<UStaticMesh>> Art;
    /** Heights of the floors, lowest first, in the world. */
    UPROPERTY(EditAnywhere, Category = "Campus")
    TArray<double> Stops;
    UPROPERTY(EditAnywhere, Category = "Campus")
    double Radius = 170.0;
    /** The middle of the gates, and their width. */
    UPROPERTY(EditAnywhere, Category = "Campus")
    FVector2D Gate = FVector2D::ZeroVector;
    UPROPERTY(EditAnywhere, Category = "Campus")
    double GateWide = 170.0;
    UPROPERTY(EditAnywhere, Category = "Campus")
    int32 Start = 0;
    /** What the highest floor is called; empty: it is a floor like the others. */
    UPROPERTY(EditAnywhere, Category = "Campus")
    FString TopName = TEXT("the roof garden");
    /** The light of a closed gate. */
    UPROPERTY(EditAnywhere, Category = "Campus")
    TObjectPtr<UMaterialInterface> Field;

private:
    const APawn* Rider() const;
    bool IsAboard(const APawn& Pawn) const;
    void ShutGates();

    UPROPERTY(Transient)
    TObjectPtr<USceneComponent> Disc;
    UPROPERTY(Transient)
    TArray<TObjectPtr<UBoxComponent>> Gates;
    UPROPERTY(Transient)
    TArray<TObjectPtr<UStaticMeshComponent>> Curtains;
    /** The rim towards the gate: shut only on the way. */
    UPROPERTY(Transient)
    TArray<TObjectPtr<UBoxComponent>> Mouth;
    double Velocity = 0.0;
    int32 Goal = 0;
    int32 OpenAt = INDEX_NONE;
};
