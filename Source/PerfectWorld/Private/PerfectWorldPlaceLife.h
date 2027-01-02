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
    double Z = 100.0;      // the ground is looked for from here
    FString Kind;          // of who walks here: pupil, runner; empty is anybody
    double Length() const { return Run.Num() > 0 ? Run.Last() : 0.0; }
    FVector2D Point(double S, FVector2D* OutWay = nullptr) const;
    bool OnRoad(double S) const;
};
/** Somebody who stays at a place. */
struct FStay
{
    FString Kind; // pupil, teacher, guard, cook, librarian; empty is anybody
    FString Pose; // stand, talk, sit, train
    FVector At = FVector::ZeroVector;
    double Yaw = 0.0;
};
struct FPlan
{
    TArray<FLine> Walks;
    TArray<FLine> Lanes;
    FLine Tram;
    TArray<FStay> Stays;
};
/** Lines of "walk NAME x y road ...", "lane NAME x y ...", "tram NAME x y ..." and "stand x y yaw", centimetres and degrees.
    "way NAME z kind" after a walk says from what height its ground is looked for and who walks there; "stay KIND POSE x y z yaw" is a person of one kind. */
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
    /** A school: its pupils and the player wear these colours (linear), and not the colours of the street. */
    UPROPERTY(EditAnywhere, Category = "Place")
    bool bUniform = false;
    UPROPERTY(EditAnywhere, Category = "Place")
    FLinearColor UniformTop = FLinearColor(0.74f, 0.75f, 0.76f);
    UPROPERTY(EditAnywhere, Category = "Place")
    FLinearColor UniformLow = FLinearColor(0.030f, 0.045f, 0.11f);
    UPROPERTY(EditAnywhere, Category = "Place")
    FLinearColor UniformAccent = FLinearColor(0.03f, 0.08f, 0.20f);
    /** People besides those who stay; below 0 pw.Place.People counts all. */
    UPROPERTY(EditAnywhere, Category = "Place")
    int32 Walkers = -1;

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
        bool bSits = false;
        bool bTalks = false;
        bool bTrains = false;
        bool bFar = false;       // moved every fourth frame
        bool bRests = false;     // too far to be seen: its body does not tick
        bool bShaded = false;    // holds the umbrella up
        float Owed = 0.0f;       // seconds since it was last moved
        bool bPlaced = false;    // somebody who stays is put down once
        bool bDry = false;       // stands where no rain falls
        double NextRoof = 0.0;
        double Held = 0.0;       // seconds breast to breast with the player
        bool bLetsPass = false;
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
    void Dress(FPerson& Person, int32 Body, int32 Number, const FString& Kind = FString());
    /** The body for a kind of person: an index in Bodies. */
    int32 BodyFor(const FString& Kind, int32 Number) const;
    void MovePeople(float DeltaSeconds, const FVector& Player, bool bPlayer);
    void MoveTraffic(float DeltaSeconds, const FVector& Player, bool bPlayer);
    /** Is a vehicle coming to this place on the road within the time a crossing takes? */
    bool IsRoadClear(const FVector2D& At, const FVector2D& Way) const;
    double Ground(const FVector2D& At, double From) const;
    void DressPlayer();

    PWPlaceLife::FPlan Ways;
    TArray<FPerson> People;
    TArray<FVector2D> Places; // where everybody is in this frame
    int32 Beat = 0;
    TArray<FCar> Fleet;
    UPROPERTY(Transient)
    TArray<TObjectPtr<UObject>> Kept;
    TWeakObjectPtr<class APWPlaceMood> Mood;
    double Clock = 0.0;
    bool bPlayerDressed = false;
    bool bRain = false;
    bool bNight = false;
};
