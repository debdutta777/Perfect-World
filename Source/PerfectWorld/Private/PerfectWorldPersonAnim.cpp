#include "PerfectWorldPersonAnim.h"

#include "Animation/AnimNodeBase.h"
#include "Animation/AnimSequence.h"
#include "Animation/AnimationPoseData.h"
#include "AnimationRuntime.h"
#include "Components/SkeletalMeshComponent.h"
#include "Engine/SkeletalMesh.h"

namespace PWPerson
{
float StrideCm(const float Speed, const float Size)
{
    // A grown person takes a double step of about 1.45 m at 1.4 m/s and 2.7 m at a jog of 4 m/s.
    return FMath::Max(40.0f, (78.0f + 0.48f * Speed) * Size);
}

void Gaits(const float Speed, float& OutMove, float& OutJog)
{
    OutMove = FMath::SmoothStep(4.0f, 55.0f, Speed);
    OutJog = FMath::SmoothStep(210.0f, 320.0f, Speed);
}

void NearestWays(const FVector2f& Flow, int32& OutA, int32& OutB, float& OutShareB)
{
    const float Turn = FMath::Fmod(FMath::Atan2(Flow.Y, Flow.X) / UE_TWO_PI + 1.0f, 1.0f) * Ways;
    OutA = FMath::FloorToInt32(Turn) % Ways;
    OutB = (OutA + 1) % Ways;
    OutShareB = Turn - FMath::FloorToFloat(Turn);
}
} // namespace PWPerson

using namespace PWPerson;

void FPWPersonAnimProxy::PreUpdate(UAnimInstance* const InAnimInstance, const float DeltaSeconds)
{
    FAnimInstanceProxy::PreUpdate(InAnimInstance, DeltaSeconds);
    if (const UPWPersonAnim* const Person = Cast<UPWPersonAnim>(InAnimInstance))
    {
        if (Moves == nullptr)
        {
            Clock = Person->Offset;
            Phase = FMath::Frac(Person->Offset * 0.37f);
        }
        Motion = Person->Motion;
        Moves = Person->Moves;
    }
}

void FPWPersonAnimProxy::Update(const float DeltaSeconds)
{
    if (Moves == nullptr)
    {
        return;
    }
    Clock += DeltaSeconds;
    Flow = FVector2f(FMath::Vector2DInterpTo(FVector2D(Flow), FVector2D(Motion.Flow), DeltaSeconds, 11.0f));
    const float Speed = Flow.Size();
    Gaits(Speed, Move, JogShare);
    Umbrella = FMath::FInterpTo(Umbrella, Motion.Umbrella, DeltaSeconds, 4.0f);
    Phase = FMath::Frac(Phase + DeltaSeconds * Speed / StrideCm(Speed, Motion.Size));
    if (Motion.bAir)
    {
        JumpClock = Air < 0.02f ? 0.0f : JumpClock + DeltaSeconds;
        Air = FMath::FInterpConstantTo(Air, 1.0f, DeltaSeconds, 9.0f);
    }
    else
    {
        JumpClock += DeltaSeconds;
        Air = FMath::FInterpConstantTo(Air, 0.0f, DeltaSeconds, 5.5f);
    }
}

bool FPWPersonAnimProxy::Evaluate(FPoseContext& Output)
{
    if (Moves == nullptr || Moves->Stand == nullptr || Moves->Walk.Num() != Ways || Moves->Jog.Num() != Ways || Moves->WalkFacts.Num() != Ways || Moves->JogFacts.Num() != Ways)
    {
        return false;
    }
    float Sum = 0.0f;
    const auto Add = [&](const UAnimSequence* const Clip, const double Seconds, const float Share)
    {
        if (Clip == nullptr || Share < 0.004f)
        {
            return;
        }
        const double Length = FMath::Max(0.05, static_cast<double>(Clip->GetPlayLength()));
        const FAnimExtractContext At(FMath::Fmod(Seconds, Length), true); // the way over the ground is the game's: the clip stays on the spot
        if (Sum <= 0.0f)
        {
            FAnimationPoseData First(Output);
            Clip->GetAnimationPose(First, At);
            Sum = Share;
            return;
        }
        FPoseContext Next(Output);
        FAnimationPoseData NextData(Next);
        Clip->GetAnimationPose(NextData, At);
        FPoseContext Joined(Output);
        FAnimationPoseData JoinedData(Joined);
        const FAnimationPoseData Before(Output);
        FAnimationRuntime::BlendTwoPosesTogether(Before, NextData, Sum / (Sum + Share), JoinedData);
        Output = Joined;
        Sum += Share;
    };
    const float Speed = Flow.Size();
    const float Ground = 1.0f - Air;
    // The clips step farther than a stroll does: joined with the standing pose their steps shorten, and the feet stay where they are put.
    int32 A = 0, B = 0;
    float ShareB = 0.0f;
    NearestWays(Flow, A, B, ShareB);
    const float Wanted = StrideCm(Speed, Motion.Size) / FMath::Max(0.5f, Motion.Size);
    float Stand = Ground * (1.0f - Move);
    for (int32 Gait = 0; Gait < 2; ++Gait)
    {
        const float Of = Ground * Move * (Gait == 0 ? 1.0f - JogShare : JogShare);
        for (int32 I = 0; I < 2; ++I)
        {
            const int32 Way = I == 0 ? A : B;
            const FVector& Facts = (Gait == 0 ? Moves->WalkFacts : Moves->JogFacts)[Way];
            const float Reach = FMath::Clamp(Wanted / static_cast<float>(FMath::Max(1.0, Facts.Z)), 0.25f, 1.0f);
            const float Share = Of * (I == 0 ? 1.0f - ShareB : ShareB);
            const UAnimSequence* const Clip = (Gait == 0 ? Moves->Walk : Moves->Jog)[Way];
            if (Clip != nullptr)
            {
                Add(Clip, FMath::Frac((Phase + Facts.Y) / FMath::Max(1.0, Facts.X)) * Clip->GetPlayLength(), Share * Reach);
            }
            Stand += Share * (1.0f - Reach);
        }
    }
    Add(Moves->Stand, Clock, Stand);
    if (Air > 0.0f)
    {
        const float Falling = FMath::SmoothStep(0.45f, 0.75f, JumpClock);
        Add(Moves->Jump, FMath::Min(JumpClock * 1.1f + 0.06f, 0.6f), Air * (1.0f - Falling));
        Add(Moves->Fall, JumpClock, Air * Falling);
    }
    if (Sum <= 0.0f)
    {
        return false;
    }
    Output.Pose.NormalizeRotations();
    if (Umbrella > 0.01f)
    {
        Hold(Output);
    }
    return true;
}

/** The right hand before the shoulder, the fist upright, as one carries an umbrella. The arm is turned, never stretched. */
void FPWPersonAnimProxy::Hold(FPoseContext& Output) const
{
    const FBoneContainer& Bones = Output.Pose.GetBoneContainer();
    const auto Find = [&](const TCHAR* const Name)
    {
        const int32 Index = Bones.GetPoseBoneIndexForBoneName(FName(Name));
        return Index == INDEX_NONE ? FCompactPoseBoneIndex(INDEX_NONE) : Bones.MakeCompactPoseIndex(FMeshPoseBoneIndex(Index));
    };
    const FCompactPoseBoneIndex Upper = Find(TEXT("upperarm_r")), Lower = Find(TEXT("lowerarm_r")), Hand = Find(TEXT("hand_r")), Knuckle = Find(TEXT("middle_01_r"));
    if (Upper == INDEX_NONE || Lower == INDEX_NONE || Hand == INDEX_NONE)
    {
        return;
    }
    const auto Whole = [&](FCompactPoseBoneIndex Bone)
    {
        FTransform Sum = Output.Pose[Bone];
        for (FCompactPoseBoneIndex Up = Output.Pose.GetParentBoneIndex(Bone); Up != INDEX_NONE; Up = Output.Pose.GetParentBoneIndex(Up))
        {
            Sum = Sum * Output.Pose[Up];
        }
        return Sum;
    };
    // The mesh looks along +Y, its right hand is at -X, up is Z.
    const auto Aim = [&](const FCompactPoseBoneIndex Bone, const FCompactPoseBoneIndex Child, const FVector& Way)
    {
        const FTransform Now = Whole(Bone);
        const FVector From = (Whole(Child).GetLocation() - Now.GetLocation()).GetSafeNormal();
        const FQuat Turned = FQuat::FindBetweenNormals(From, Way.GetSafeNormal()) * Now.GetRotation();
        const FCompactPoseBoneIndex Parent = Output.Pose.GetParentBoneIndex(Bone);
        const FQuat Local = Parent == INDEX_NONE ? Turned : Whole(Parent).GetRotation().Inverse() * Turned;
        Output.Pose[Bone].SetRotation(FQuat::Slerp(Output.Pose[Bone].GetRotation(), Local, Umbrella).GetNormalized());
    };
    Aim(Upper, Lower, FVector(-0.28, 0.30, -0.91));
    Aim(Lower, Hand, FVector(0.22, 0.62, 0.75));
    if (Knuckle != INDEX_NONE)
    {
        Aim(Hand, Knuckle, FVector(0.35, 0.80, 0.48));
    }
}

UPWPersonAnim* UPWPersonAnim::Dress(USkeletalMeshComponent& Component, USkeletalMesh* const Body, UPWPersonMoves* const Moves, const float Offset)
{
    Component.SetSkeletalMeshAsset(Body);
    Component.SetAnimationMode(EAnimationMode::AnimationBlueprint);
    Component.SetAnimInstanceClass(UPWPersonAnim::StaticClass());
    UPWPersonAnim* const Person = Cast<UPWPersonAnim>(Component.GetAnimInstance());
    if (Person != nullptr)
    {
        Person->Moves = Moves;
        Person->Offset = Offset;
    }
    return Person;
}
