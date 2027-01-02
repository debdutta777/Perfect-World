#pragma once

#include "CoreMinimal.h"
#include "Animation/AnimInstance.h"
#include "Animation/AnimInstanceProxy.h"
#include "Engine/DataAsset.h"
#include "PerfectWorldPersonAnim.generated.h"

class UAnimSequence;
class USkeletalMesh;
class USkeletalMeshComponent;

/**
 * How a person moves: the engine mannequin's standing, walking, running, jumping and falling, and the facts one needs to join them without sliding feet.
 * Made by Tools/Art/unreal/bake_people.py. The eight ways of Walk and Jog go round clockwise seen from above, beginning with forward.
 */
UCLASS(BlueprintType)
class UPWPersonMoves : public UDataAsset
{
    GENERATED_BODY()

public:
    UPROPERTY(EditAnywhere, Category = "Person")
    TObjectPtr<UAnimSequence> Stand;
    UPROPERTY(EditAnywhere, Category = "Person")
    TArray<TObjectPtr<UAnimSequence>> Walk;
    UPROPERTY(EditAnywhere, Category = "Person")
    TArray<TObjectPtr<UAnimSequence>> Jog;
    UPROPERTY(EditAnywhere, Category = "Person")
    TObjectPtr<UAnimSequence> Jump;
    UPROPERTY(EditAnywhere, Category = "Person")
    TObjectPtr<UAnimSequence> Fall;
    /** For each way: X double steps in the clip, Y where in the first double step the left foot is highest (0..1), Z length of a double step in centimetres. */
    UPROPERTY(EditAnywhere, Category = "Person")
    TArray<FVector> WalkFacts;
    UPROPERTY(EditAnywhere, Category = "Person")
    TArray<FVector> JogFacts;
};

namespace PWPerson
{
constexpr int32 Ways = 8;
/** What a body does now; plain numbers, handed from the game to the animation once a frame. */
struct FMotion
{
    FVector2f Flow = FVector2f::ZeroVector; // centimetres a second in the body's own frame: X forward, Y to the right
    bool bAir = false;
    float AirSeconds = 0.0f;
    float Umbrella = 0.0f; // 1 holds the right hand up before the chest
    float Sit = 0.0f;      // 1 sits on a seat 45 cm high
    float Talk = 0.0f;     // 1 uses the hands now and then, as one who speaks does
    float Train = 0.0f;    // 1 stands on guard with bent knees and strikes now and then, as in a practice hall
    float Size = 1.0f;     // of the person against the mannequin (180 cm): shorter legs, shorter steps
};
/** Length of one double step in centimetres for a speed in centimetres a second. */
float StrideCm(float Speed, float Size);
/** Shares of walking and jogging in the moving pose, and of moving against standing. */
void Gaits(float Speed, float& OutMove, float& OutJog);
/** The two ways nearest to a direction and the share of the second. */
void NearestWays(const FVector2f& Flow, int32& OutA, int32& OutB, float& OutShareB);
} // namespace PWPerson

/** Joins the clips on the worker thread. */
struct FPWPersonAnimProxy : public FAnimInstanceProxy
{
    FPWPersonAnimProxy() = default;
    explicit FPWPersonAnimProxy(UAnimInstance* const Instance) : FAnimInstanceProxy(Instance) {}

    virtual void PreUpdate(UAnimInstance* InAnimInstance, float DeltaSeconds) override;
    virtual void Update(float DeltaSeconds) override;
    virtual bool Evaluate(FPoseContext& Output) override;

private:
    void Hold(FPoseContext& Output) const;
    void SitAndTalk(FPoseContext& Output) const;

    PWPerson::FMotion Motion;
    const UPWPersonMoves* Moves = nullptr; // kept alive by the instance
    FVector2f Flow = FVector2f::ZeroVector; // eased
    float Move = 0.0f;
    float JogShare = 0.0f;
    float Air = 0.0f;
    float Umbrella = 0.0f;
    float Phase = 0.0f; // double steps, 0..1, left foot highest at 0
    float Clock = 0.0f;
    float JumpClock = 0.0f;
};

UCLASS(Transient, NotBlueprintable)
class UPWPersonAnim : public UAnimInstance
{
    GENERATED_BODY()

public:
    UPROPERTY(Transient)
    TObjectPtr<UPWPersonMoves> Moves;
    PWPerson::FMotion Motion;
    float Offset = 0.0f; // seconds, so that no two people breathe together

    /** Puts a body and its movement on a component. */
    static UPWPersonAnim* Dress(USkeletalMeshComponent& Component, USkeletalMesh* Body, UPWPersonMoves* Moves, float Offset);

protected:
    virtual FAnimInstanceProxy* CreateAnimInstanceProxy() override { return new FPWPersonAnimProxy(this); }
};
