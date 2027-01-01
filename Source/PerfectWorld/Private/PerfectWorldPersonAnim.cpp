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
    if (Motion.Sit > 0.5f || Motion.Talk > 0.5f || Motion.Train > 0.5f)
    {
        SitAndTalk(Output);
    }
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

/** The standing pose folded onto a seat, and the forearms of one who speaks. Bones are turned, never stretched. */
void FPWPersonAnimProxy::SitAndTalk(FPoseContext& Output) const
{
    const FBoneContainer& Bones = Output.Pose.GetBoneContainer();
    const auto Find = [&](const FString& Name)
    {
        const int32 Index = Bones.GetPoseBoneIndexForBoneName(FName(*Name));
        return Index == INDEX_NONE ? FCompactPoseBoneIndex(INDEX_NONE) : Bones.MakeCompactPoseIndex(FMeshPoseBoneIndex(Index));
    };
    const auto Whole = [&](const FCompactPoseBoneIndex Bone)
    {
        FTransform Sum = Output.Pose[Bone];
        for (FCompactPoseBoneIndex Up = Output.Pose.GetParentBoneIndex(Bone); Up != INDEX_NONE; Up = Output.Pose.GetParentBoneIndex(Up))
        {
            Sum = Sum * Output.Pose[Up];
        }
        return Sum;
    };
    const auto Aim = [&](const FString& From, const FString& To, const FVector& Way, const float Share)
    {
        const FCompactPoseBoneIndex Bone = Find(From), Child = Find(To);
        if (Bone == INDEX_NONE || Child == INDEX_NONE)
        {
            return;
        }
        const FTransform Now = Whole(Bone);
        const FVector Is = (Whole(Child).GetLocation() - Now.GetLocation()).GetSafeNormal();
        const FQuat Turned = FQuat::FindBetweenNormals(Is, Way.GetSafeNormal()) * Now.GetRotation();
        const FCompactPoseBoneIndex Parent = Output.Pose.GetParentBoneIndex(Bone);
        const FQuat Local = Parent == INDEX_NONE ? Turned : Whole(Parent).GetRotation().Inverse() * Turned;
        Output.Pose[Bone].SetRotation(FQuat::Slerp(Output.Pose[Bone].GetRotation(), Local, Share).GetNormalized());
    };
    // The mesh looks along +Y; its right hand is at -X.
    if (Motion.Sit > 0.5f)
    {
        if (const FCompactPoseBoneIndex Pelvis = Find(TEXT("pelvis")); Pelvis != INDEX_NONE)
        {
            const FCompactPoseBoneIndex Parent = Output.Pose.GetParentBoneIndex(Pelvis);
            const FTransform Above = Parent == INDEX_NONE ? FTransform::Identity : Whole(Parent);
            FVector At = Above.TransformPosition(Output.Pose[Pelvis].GetTranslation());
            At.Z = 56.0;
            At.Y = -4.0;
            Output.Pose[Pelvis].SetTranslation(Above.InverseTransformPosition(At));
        }
        const float Lean = 0.06f * FMath::Sin(Clock * 0.23f);
        for (const float Side : {-1.0f, 1.0f})
        {
            const FString End = Side < 0.0f ? TEXT("_r") : TEXT("_l");
            Aim(TEXT("thigh") + End, TEXT("calf") + End, FVector(Side * 0.14, 1.0, -0.05), 1.0f);
            Aim(TEXT("calf") + End, TEXT("foot") + End, FVector(Side * 0.02, Side * 0.10 + 0.05, -1.0), 1.0f);
            Aim(TEXT("foot") + End, TEXT("ball") + End, FVector(Side * 0.15, 1.0, -0.42), 1.0f);
            Aim(TEXT("upperarm") + End, TEXT("lowerarm") + End, FVector(Side * 0.16, 0.34 + Lean, -0.92), 1.0f);
            Aim(TEXT("lowerarm") + End, TEXT("hand") + End, FVector(Side * -0.34, 0.92, -0.10), 1.0f);
        }
    }
    if (Motion.Train > 0.5f)
    {
        // On guard, one foot before the other; every few seconds two strikes, left and right, and back to guard.
        if (const FCompactPoseBoneIndex Pelvis = Find(TEXT("pelvis")); Pelvis != INDEX_NONE)
        {
            const FCompactPoseBoneIndex Parent = Output.Pose.GetParentBoneIndex(Pelvis);
            const FTransform Above = Parent == INDEX_NONE ? FTransform::Identity : Whole(Parent);
            FVector At = Above.TransformPosition(Output.Pose[Pelvis].GetTranslation());
            At.Z -= 7.0 + 1.2 * FMath::Sin(Clock * 2.9f);
            Output.Pose[Pelvis].SetTranslation(Above.InverseTransformPosition(At));
        }
        const float Round = FMath::Frac(Clock / 3.4f) * 3.4f;
        const auto Strike = [Round](const float Begin) { return FMath::SmoothStep(Begin, Begin + 0.14f, Round) * (1.0f - FMath::SmoothStep(Begin + 0.24f, Begin + 0.62f, Round)); };
        for (const float Side : {-1.0f, 1.0f})
        {
            const FString End = Side < 0.0f ? TEXT("_r") : TEXT("_l");
            const bool bFront = Side > 0.0f;
            Aim(TEXT("thigh") + End, TEXT("calf") + End, bFront ? FVector(Side * 0.25, 0.45, -0.89) : FVector(Side * 0.25, -0.25, -0.95), 1.0f);
            Aim(TEXT("calf") + End, TEXT("foot") + End, bFront ? FVector(Side * 0.05, -0.25, -0.97) : FVector(Side * 0.05, -0.45, -0.89), 1.0f);
            Aim(TEXT("foot") + End, TEXT("ball") + End, FVector(Side * 0.30, 1.0, -0.42), 1.0f);
            const double Out = Strike(bFront ? 0.4f : 0.95f);
            Aim(TEXT("upperarm") + End, TEXT("lowerarm") + End, FMath::Lerp(FVector(Side * 0.30, 0.42, -0.86), FVector(Side * -0.05, 0.98, -0.10), Out), 1.0f);
            Aim(TEXT("lowerarm") + End, TEXT("hand") + End, FMath::Lerp(FVector(Side * -0.30, 0.55, 0.78), FVector(Side * -0.16, 0.98, 0.04), Out), 1.0f);
        }
    }
    if (Motion.Talk > 0.5f)
    {
        // Speaks for some seconds, then listens; the hands follow the words.
        const float Turn = FMath::SmoothStep(0.15f, 0.55f, FMath::Sin(Clock * 0.52f));
        const float Beat = 0.5f + 0.5f * FMath::Sin(Clock * 2.7f) * FMath::Sin(Clock * 1.13f + 0.8f);
        for (const float Side : {-1.0f, 1.0f})
        {
            const FString End = Side < 0.0f ? TEXT("_r") : TEXT("_l");
            const float Share = Turn * (Side < 0.0f ? 1.0f : 0.25f + 0.5f * FMath::Max(0.0f, FMath::Sin(Clock * 0.31f)));
            Aim(TEXT("upperarm") + End, TEXT("lowerarm") + End, FVector(Side * 0.22, 0.24 + 0.12 * Beat, -0.95), Share);
            Aim(TEXT("lowerarm") + End, TEXT("hand") + End, FVector(Side * -0.18, 0.86, 0.02 + 0.55 * Beat), Share);
        }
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
