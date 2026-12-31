#pragma once

#include "CoreMinimal.h"
#include "GameFramework/Actor.h"
#include "PerfectWorldPlaceLife.generated.h"

class UBoxComponent;
class UCapsuleComponent;
class UPWPersonAnim;
class UPWPersonMoves;
class USkeletalMesh;
class USkeletalMeshComponent;
class USpotLightComponent;
class UStaticMesh;
class UStaticMeshComponent;

namespace PWPlaceLife
{
/** A line on the ground with its length measured. */
struct FLine
{
    FString Name;
    TArray<FVector2D> At;
    TArray<bool> bRoad;    // feet: this point lies on a road
    TArray<double> Run;    // centimetres from the start
    double Length() const { return Run.Num() > 0 ? Run.Last() : 0.0; }
    FVector2D Point(double S, FVector2D* OutWay = nullptr) const;
    bool OnRoad(double S) const;
};
struct FPlan
{
    TArray<FLine> Walks;
    TArray<FLine> Lanes;
    FLine Tram;
    TArray<FVector> Stand; // X, Y, yaw
};
/** Lines of "walk NAME x y road ...", "lane NAME x y ...", "tram NAME x y ..." and "stand x y yaw", centimetres and degrees. */
bool Read(const FString& Text, FPlan& Out);
/** The speed a driver may have now so as to stop Gap centimetres ahead with comfortable brakes. */
double SpeedToStop(double Gap, double Brake);
} // namespace PWPlaceLife

/**
 * The people and the traffic of a place (Tools/Art/unreal/mahakaran_level.py puts one in the level; Tools/Art/landmarks/mahakaran_life.py draws the ways).
 * People walk their ways to and fro, give way to the player and to each other, look before they cross and carry umbrellas in the rain. Taxis, buses and one
 * tram keep to the left, keep their distance and stop for whoever is in front of them. Picture and collision only: no rule of the game knows them.
 *   pw.Place.People 0..60, pw.Place.Traffic 0|1
 */
UCLASS()
class APWPlaceLife : public AActor
{
    GENERATED_BODY()

public:
    APWPlaceLife();
    virtual void BeginPlay() override;
    virtual void Tick(float DeltaSeconds) override;

    UPROPERTY(EditAnywhere, Category = "Place")
    FString Plan;
    UPROPERTY(EditAnywhere, Category = "Place")
    TObjectPtr<UPWPersonMoves> Moves;
    /** The first body is the player's. */
    UPROPERTY(EditAnywhere, Category = "Place")
    TArray<TObjectPtr<USkeletalMesh>> Bodies;
    UPROPERTY(EditAnywhere, Category = "Place")
    TObjectPtr<UStaticMesh> Umbrella;
    /** Taxi, minibus, van, bus; the tram apart. */
    UPROPERTY(EditAnywhere, Category = "Place")
    TArray<TObjectPtr<UStaticMesh>> Cars;
    UPROPERTY(EditAnywhere, Category = "Place")
    TObjectPtr<UStaticMesh> Tram;
    UPROPERTY(EditAnywhere, Category = "Place")
    double RoadZ = -15.0;

private:
    struct FPerson
    {
        TObjectPtr<UCapsuleComponent> Body;
        TObjectPtr<USkeletalMeshComponent> Mesh;
        TObjectPtr<UStaticMeshComponent> Shade;
        TWeakObjectPtr<UPWPersonAnim> Anim;
        int32 Line = INDEX_NONE; // none: stands
        double S = 0.0;
        double Pace = 120.0;
        double Speed = 0.0;
        double Aside = 0.0;      // to the right of the way of the line
        double Lane = 0.0;       // where it likes to walk
        double Yaw = 0.0;
        double Z = 0.0;
        double WantZ = 0.0;
        double Waited = 0.0;
        double NextGround = 0.0;
        int32 Sense = 1;
        float Size = 1.0f;
        bool bUmbrella = false;
    };
    struct FCar
    {
        TObjectPtr<UBoxComponent> Body;
        TObjectPtr<UStaticMeshComponent> Mesh;
        TObjectPtr<USpotLightComponent> Lamp;
        const PWPlaceLife::FLine* Line = nullptr;
        double S = 0.0;
        double Speed = 0.0;
        double Cruise = 600.0;
        double Half = 220.0;  // length
        double Wide = 90.0;   // half
        double Base = 130.0;  // half of the wheelbase
        double Waited = 0.0;
        FVector2D At = FVector2D::ZeroVector;
        FVector2D Way = FVector2D(1.0, 0.0);
        bool bTram = false;
    };

    void MakePeople();
    void MakeTraffic();
    void Dress(FPerson& Person, int32 Body, int32 Number);
    void MovePeople(float DeltaSeconds, const FVector& Player, bool bPlayer);
    void MoveTraffic(float DeltaSeconds, const FVector& Player, bool bPlayer);
    /** Is a vehicle coming to this place on the road within the time a crossing takes? */
    bool IsRoadClear(const FVector2D& At, const FVector2D& Way) const;
    double Ground(const FVector2D& At, double From) const;
    void DressPlayer();

    PWPlaceLife::FPlan Ways;
    TArray<FPerson> People;
    TArray<FCar> Fleet;
    UPROPERTY(Transient)
    TArray<TObjectPtr<UObject>> Kept;
    double Clock = 0.0;
    bool bPlayerDressed = false;
    bool bRain = false;
    bool bNight = false;
};
