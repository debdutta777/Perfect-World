#include "PerfectWorldHallRigs.h"

#include "Components/StaticMeshComponent.h"
#include "Engine/StaticMesh.h"
#include "GameFramework/Actor.h"
#include "Materials/MaterialInstanceDynamic.h"
#include "PerfectWorldArt.h"
#include "UObject/UObjectGlobals.h"

namespace PWHall
{
namespace
{
using EDoing = FBeingState::EDoing;
constexpr float HrTick = 0.02f; // seconds in one tick of the rules
constexpr float HrBlend = 0.09f;
constexpr float HrDrumRadius = 70.0f;
// How far one turn of each loop carries, in cm (speed of the clip times its length).
constexpr float HrRunCycle = 235.3f, HrChargeCycle = 286.7f, HrWalkCycle = 90.3f;

/** Bounds of every part in its own joint, from the kit's list, in Blender's axes and cm: the plain shape when the mesh is missing. */
struct FHrBox { const TCHAR* Part; EShape Shape; float Min[3]; float Max[3]; uint8 Tint; }; // tint 0 slate, 1 iron, 2 chalk, 3 bamboo
const FHrBox HrBoxes[] = {
    {TEXT("runner_body"), EShape::Ball, {-28, -51, -19}, {28, 44, 23}, 0}, {TEXT("runner_prow"), EShape::Box, {-10, -56, -14}, {10, 5, 12}, 0},
    {TEXT("runner_crest_l"), EShape::Box, {-2, -17, -4}, {6, 42, 20}, 2}, {TEXT("runner_crest_r"), EShape::Box, {-6, -17, -4}, {2, 42, 20}, 2},
    {TEXT("runner_tail_a"), EShape::Box, {-4, -3, -4}, {4, 46, 4}, 3}, {TEXT("runner_tail_b"), EShape::Box, {-3, -4, -4}, {3, 58, 6}, 3},
    {TEXT("runner_thigh"), EShape::Box, {-5, -4, -36}, {5, 4, 3}, 0}, {TEXT("runner_shin"), EShape::Box, {-4, -3, -38}, {4, 3, 2}, 3},
    {TEXT("runner_foot"), EShape::Box, {-3, -2, -24}, {3, 2, 2}, 1}, {TEXT("runner_talons"), EShape::Box, {-8, -20, -5}, {8, 9, 2}, 1},
    {TEXT("runner_arm"), EShape::Box, {-4, -3, -25}, {4, 3, 1}, 0}, {TEXT("runner_blade"), EShape::Box, {-1.5, -12, -46}, {1.5, 3, 3}, 1},
    {TEXT("ram_pelvis"), EShape::Box, {-24, -19, -26}, {24, 38, 5}, 1}, {TEXT("ram_torso"), EShape::Ball, {-54, -76, -8}, {54, 32, 66}, 0},
    {TEXT("ram_head"), EShape::Box, {-24, -24, -34}, {24, 24, 26}, 0}, {TEXT("ram_upper_arm_l"), EShape::Box, {-11, -15, -55}, {14, 15, 9}, 0},
    {TEXT("ram_upper_arm_r"), EShape::Box, {-14, -15, -55}, {11, 15, 9}, 0}, {TEXT("ram_forearm_l"), EShape::Box, {-13, -17, -62}, {13, 15, 8}, 0},
    {TEXT("ram_forearm_r"), EShape::Box, {-13, -17, -62}, {13, 15, 8}, 0}, {TEXT("ram_fist_l"), EShape::Box, {-19, -34, -21}, {20, 9, 6}, 1},
    {TEXT("ram_fist_r"), EShape::Box, {-20, -34, -21}, {19, 9, 6}, 1}, {TEXT("ram_thigh_l"), EShape::Box, {-9, -12, -37}, {12, 12, 7}, 0},
    {TEXT("ram_thigh_r"), EShape::Box, {-12, -12, -37}, {9, 12, 7}, 0}, {TEXT("ram_shin_l"), EShape::Box, {-8, -12, -31}, {9, 8, 6}, 1},
    {TEXT("ram_shin_r"), EShape::Box, {-9, -12, -31}, {8, 8, 6}, 1}, {TEXT("ram_foot_l"), EShape::Box, {-13, -24, -13}, {16, 17, -1}, 1},
    {TEXT("ram_foot_r"), EShape::Box, {-16, -24, -13}, {13, 17, -1}, 1}, {TEXT("roller_frame"), EShape::Box, {-108, 76, -8}, {108, 104, 30}, 1},
    {TEXT("roller_drum"), EShape::Tube, {-91, -70, -70}, {91, 70, 70}, 0}, {TEXT("roller_scraper"), EShape::Box, {-104, -20, -42}, {104, -8, 6}, 1},
    {TEXT("roller_drawbar_a"), EShape::Box, {-7, -4, -6}, {7, 10, 98}, 1}, {TEXT("roller_drawbar_b"), EShape::Box, {-9, -80, 30}, {9, -20, 48}, 1},
    {TEXT("roller_claw"), EShape::Box, {-9, -9, -86}, {9, 9, 7}, 1}};

FString HrShortName(const TCHAR* Part)
{
    FString Name(Part);
    Name.RemoveFromStart(TEXT("kit.practice."));
    return Name;
}

FQuat HrTurn(const FVector& Degrees)
{
    // Blender's XYZ order (X first), seen in a mirror across Y: X and Z change sign, Y does not.
    const FVector R(FMath::DegreesToRadians(Degrees.X), FMath::DegreesToRadians(Degrees.Y), FMath::DegreesToRadians(Degrees.Z));
    return FQuat(FVector::ZAxisVector, -R.Z) * FQuat(FVector::YAxisVector, R.Y) * FQuat(FVector::XAxisVector, -R.X);
}

FTransform HrShapeIn(const float (&Min)[3], const float (&Max)[3], const EShape Shape)
{
    const FVector Size(Max[0] - Min[0], Max[1] - Min[1], Max[2] - Min[2]);
    const FVector Centre((Max[0] + Min[0]) * 0.5, -(Max[1] + Min[1]) * 0.5, (Max[2] + Min[2]) * 0.5);
    if (Shape == EShape::Tube) // the engine's cylinder stands on Z; the drum lies along X
    {
        return FTransform(FRotator(90.0, 0.0, 0.0), Centre, FVector(Size.Z, Size.Y, Size.X) / 100.0);
    }
    return FTransform(FQuat::Identity, Centre, Size / 100.0);
}

int32 HrJoint(const EBeing Being, const TCHAR* Name)
{
    const FMotionRig& Rig = MotionRig(Being);
    for (int32 I = 0; I < Rig.Joints; ++I)
    {
        if (FCString::Strcmp(MotionTables().Joints[Rig.FirstJoint + I].Name, Name) == 0)
        {
            return I;
        }
    }
    return INDEX_NONE;
}
float HrSmooth(const float A)
{
    const float T = FMath::Clamp(A, 0.0f, 1.0f);
    return T * T * (3.0f - 2.0f * T);
}
} // namespace

UStaticMesh* ShapeMesh(const EShape Shape)
{
    static const TCHAR* const Paths[] = {TEXT("/Engine/BasicShapes/Cube.Cube"), TEXT("/Engine/BasicShapes/Sphere.Sphere"), TEXT("/Engine/BasicShapes/Cylinder.Cylinder"),
                                         TEXT("/Engine/BasicShapes/Plane.Plane"), TEXT("/Engine/BasicShapes/Cone.Cone")};
    static TWeakObjectPtr<UStaticMesh> Cache[UE_ARRAY_COUNT(Paths)];
    TWeakObjectPtr<UStaticMesh>& Slot = Cache[static_cast<int32>(Shape)];
    if (!Slot.IsValid())
    {
        Slot = LoadObject<UStaticMesh>(nullptr, Paths[static_cast<int32>(Shape)]); // the engine's basic shapes are always cooked
    }
    return Slot.Get();
}

UMaterialInterface* Painted(UObject& Outer, const FColor& Colour)
{
    static TWeakObjectPtr<UMaterialInterface> Base;
    if (!Base.IsValid())
    {
        Base = LoadObject<UMaterialInterface>(nullptr, TEXT("/Engine/BasicShapes/BasicShapeMaterial.BasicShapeMaterial"));
    }
    if (!Base.IsValid())
    {
        return nullptr;
    }
    UMaterialInstanceDynamic* Paint = UMaterialInstanceDynamic::Create(Base.Get(), &Outer);
    const FLinearColor Linear = FLinearColor::FromSRGBColor(Colour);
    Paint->SetVectorParameterValue(TEXT("Color"), Linear);
    return Paint;
}

UStaticMeshComponent* AddShape(AActor& Owner, const EShape Shape, const FTransform& Where, UMaterialInterface* Material, USceneComponent* Parent, const bool bShadow)
{
    UStaticMeshComponent* Part = NewObject<UStaticMeshComponent>(&Owner);
    Part->SetMobility(EComponentMobility::Movable);
    Part->SetStaticMesh(ShapeMesh(Shape));
    Part->SetCollisionEnabled(ECollisionEnabled::NoCollision);
    Part->SetCanEverAffectNavigation(false);
    Part->SetCastShadow(bShadow);
    if (Material != nullptr)
    {
        Part->SetMaterial(0, Material);
    }
    if (Parent == nullptr)
    {
        Parent = Owner.GetRootComponent();
    }
    Part->SetupAttachment(Parent);
    Part->SetRelativeTransform(Where);
    Part->RegisterComponent();
    Owner.AddInstanceComponent(Part);
    return Part;
}

const FMotionRig& MotionRig(const EBeing Being)
{
    return MotionTables().Rigs[FMath::Clamp(static_cast<int32>(Being), 0, MotionTables().RigCount - 1)];
}

const FMotionClip* FindMotionClip(const EBeing Being, const TCHAR* Clip)
{
    const FMotionRig& Rig = MotionRig(Being);
    for (int32 I = 0; I < Rig.Clips; ++I)
    {
        const FMotionClip& One = MotionTables().Clips[Rig.FirstClip + I];
        if (FCString::Strcmp(One.Name, Clip) == 0)
        {
            return &One;
        }
    }
    return nullptr;
}

bool SamplePose(const EBeing Being, const TCHAR* Clip, float Seconds, FPose& Out)
{
    const FMotionTables& Tables = MotionTables();
    const FMotionRig& Rig = MotionRig(Being);
    Out.SetNum(Rig.Joints);
    for (int32 I = 0; I < Rig.Joints; ++I)
    {
        const FMotionJoint& Joint = Tables.Joints[Rig.FirstJoint + I];
        Out[I].Rot = FVector(Joint.Rest[0], Joint.Rest[1], Joint.Rest[2]);
        Out[I].Place = FVector(Joint.Place[0], Joint.Place[1], Joint.Place[2]);
    }
    const FMotionClip* Found = FindMotionClip(Being, Clip);
    if (Found == nullptr || Found->Frames < 2)
    {
        return false;
    }
    Seconds = Found->bLoop ? FMath::Fmod(FMath::Max(Seconds, 0.0f), Found->Seconds) : FMath::Clamp(Seconds, 0.0f, Found->Seconds);
    const float At = Seconds / Found->Seconds * (Found->Frames - 1);
    const int32 Frame = FMath::Clamp(static_cast<int32>(At), 0, Found->Frames - 2);
    const float Share = At - Frame;
    for (int32 T = 0; T < Found->Tracks; ++T)
    {
        const FMotionTrack& Track = Tables.Tracks[Found->FirstTrack + T];
        const int16* Key = Tables.Keys + Track.First + Frame * 3;
        const FVector Value = FMath::Lerp(FVector(Key[0], Key[1], Key[2]), FVector(Key[3], Key[4], Key[5]), static_cast<double>(Share));
        if (Track.Kind == 0)
        {
            Out[Track.Joint].Rot = Value * 0.1;
        }
        else
        {
            Out[Track.Joint].Place = Value * 0.01;
        }
    }
    return true;
}

void ComposePose(const EBeing Being, const FPose& Pose, TArray<FTransform, TInlineAllocator<20>>& Out)
{
    const FMotionRig& Rig = MotionRig(Being);
    Out.SetNum(Rig.Joints);
    for (int32 I = 0; I < Rig.Joints && I < Pose.Num(); ++I)
    {
        const int32 Parent = MotionTables().Joints[Rig.FirstJoint + I].Parent;
        const FTransform Local(HrTurn(Pose[I].Rot), FVector(Pose[I].Place.X, -Pose[I].Place.Y, Pose[I].Place.Z));
        // The kit looks along +Y in Unreal; the rules' facing is +X.
        Out[I] = Local * (Parent >= 0 ? Out[Parent] : FTransform(FQuat(FVector::ZAxisVector, -UE_HALF_PI)));
    }
}

void FHallRig::Build(AActor& Owner, const EBeing InBeing)
{
    Being = InBeing;
    const FMotionRig& Rig = MotionRig(Being);
    UMaterialInterface* Tints[] = {Painted(Owner, FColor(58, 66, 74)), Painted(Owner, FColor(70, 58, 50)), Painted(Owner, FColor(214, 212, 202)), Painted(Owner, FColor(176, 140, 82))};
    Parts.SetNum(Rig.Joints);
    Shape.Init(FTransform::Identity, Rig.Joints);
    Joints.Init(FTransform::Identity, Rig.Joints);
    Dents.Init(FTransform::Identity, Rig.Joints);
    KitCount = 0;
    for (int32 I = 0; I < Rig.Joints; ++I)
    {
        const TCHAR* Part = MotionTables().Joints[Rig.FirstJoint + I].Part;
        if (*Part == 0)
        {
            continue;
        }
        if (UStaticMesh* Mesh = PWArt::Piece(FName(Part)))
        {
            UStaticMeshComponent* Component = AddShape(Owner, EShape::Box, FTransform::Identity, nullptr);
            Component->SetStaticMesh(Mesh);
            Parts[I] = Component;
            ++KitCount;
            continue;
        }
        const FString Name = HrShortName(Part);
        for (const FHrBox& Box : HrBoxes)
        {
            if (Name == Box.Part)
            {
                Shape[I] = HrShapeIn(Box.Min, Box.Max, Box.Shape);
                Parts[I] = AddShape(Owner, Box.Shape, Shape[I], Tints[Box.Tint]);
                break;
            }
        }
    }
    if (Being == EBeing::Roller)
    {
        UMaterialInterface* Brass = Painted(Owner, FColor(206, 158, 74));
        const int32 Frame = HrJoint(Being, TEXT("frame"));
        for (int32 I = 0; I < 4 && Parts[Frame].IsValid(); ++I)
        {
            Pins.Add(AddShape(Owner, EShape::Tube, FTransform::Identity, Brass));
            PinGone.Add(false);
        }
    }
    for (const auto& List : {Parts, Pins}) for (const auto& Part : List) if (Part.IsValid()) Part->SetLightingChannels(true, true, false);
    SetVisible(false);
}

void FHallRig::SetVisible(const bool bVisible)
{
    for (const TWeakObjectPtr<UStaticMeshComponent>& Part : Parts)
    {
        if (Part.IsValid())
        {
            Part->SetVisibility(bVisible);
        }
    }
    for (int32 I = 0; I < Pins.Num(); ++I)
    {
        if (Pins[I].IsValid())
        {
            Pins[I]->SetVisibility(bVisible && !PinGone[I]);
        }
    }
}

void FHallRig::Reset()
{
    ShatterSeconds = -1.0f;
    bHaveLast = false;
    BlendLeft = Lean = Jolt = PinsOut = 0.0f;
    Drum = DrumClip = DrumDistance = 0.0f;
    Pieces.Reset();
    for (FTransform& Dent : Dents)
    {
        Dent = FTransform::Identity;
    }
    for (bool& bGone : PinGone)
    {
        bGone = false;
    }
}

void FHallRig::PoseFor(const FBeingState& State, FPose& Out, float& OutYaw)
{
    const float Share = FMath::Clamp(State.Ticks / FMath::Max(State.Length, 1.0f), 0.0f, 1.0f);
    const float Seconds = State.Ticks * HrTick;
    OutYaw = State.Yaw;
    if (Being == EBeing::Runner)
    {
        switch (State.Doing)
        {
        case EDoing::Move: SamplePose(Being, TEXT("run"), 0.46f * State.DistanceCm / HrRunCycle, Out); break;
        case EDoing::Tell: SamplePose(Being, TEXT("tell"), 1.10f * Share, Out); break;
        case EDoing::Strike: SamplePose(Being, TEXT("charge"), 0.36f * State.DistanceCm / HrChargeCycle, Out); break;
        case EDoing::Rest: SamplePose(Being, TEXT("skid"), 0.90f * Share, Out); break;
        case EDoing::Stagger:
        case EDoing::Blinded:
        case EDoing::Wedged: SamplePose(Being, TEXT("stagger"), 0.70f * Share, Out); break;
        case EDoing::Broken: SamplePose(Being, TEXT("break"), Seconds, Out); break;
        default: SamplePose(Being, TEXT("idle"), State.Seconds, Out); break;
        }
        return;
    }
    if (Being == EBeing::Ram)
    {
        // The tell of the rules ends where the swing can first land: 1.20 s of winding up and the first 0.10 s of the swing.
        const auto Swing = [this, &Out](const float T)
        {
            if (T < 1.20f) SamplePose(Being, TEXT("tell_swing"), T, Out);
            else if (T < 1.66f) SamplePose(Being, TEXT("swing"), T - 1.20f, Out);
            else SamplePose(Being, TEXT("recover"), T - 1.66f, Out);
        };
        switch (State.Doing)
        {
        case EDoing::Move: SamplePose(Being, TEXT("walk"), 1.05f * State.DistanceCm / HrWalkCycle, Out); break;
        case EDoing::Tell: Swing(1.30f * Share); break;
        case EDoing::Strike: Swing(1.30f + 0.20f * Share); break;
        case EDoing::Rest: Swing(1.50f + 1.26f * Share); break;
        case EDoing::Stagger:
        case EDoing::Blinded:
        case EDoing::Wedged: SamplePose(Being, TEXT("stagger"), 0.80f * FMath::Min(1.0f, Share * 1.1f), Out); break;
        case EDoing::Broken: SamplePose(Being, TEXT("break"), Seconds, Out); break;
        default: SamplePose(Being, TEXT("idle"), State.Seconds, Out); break;
        }
        return;
    }

    const int32 TailA = HrJoint(Being, TEXT("tail_a")), TailB = HrJoint(Being, TEXT("tail_b")), Frame = HrJoint(Being, TEXT("frame"));
    const int32 ClawL = HrJoint(Being, TEXT("claw_l")), ClawR = HrJoint(Being, TEXT("claw_r"));
    // The tail lash has no clip: the bar rises, is laid out flat behind, and the whole engine winds up before it spins.
    const auto Lash = [&](const float Flat, const float Dig)
    {
        SamplePose(Being, TEXT("idle"), 0.0f, Out);
        Out[TailA].Rot = FMath::Lerp(Out[TailA].Rot, FVector(-64.0, 0.0, 0.0), static_cast<double>(Flat));
        Out[TailB].Rot = FMath::Lerp(Out[TailB].Rot, FVector(-66.0, 0.0, 0.0), static_cast<double>(Flat));
        Out[ClawL].Rot.X = Out[ClawR].Rot.X = 34.0 - 34.0 * Dig;
        Out[Frame].Rot.X += 3.0 * Dig;
    };
    switch (State.Doing)
    {
    case EDoing::Tell: SamplePose(Being, TEXT("tell"), 1.40f * Share, Out); break;
    case EDoing::Lash:
    {
        const float Up = HrSmooth(Share / 0.30f), Down = HrSmooth((Share - 0.42f) / 0.33f);
        Lash(Down, Up);
        Out[TailA].Rot.X += 26.0 * Up * (1.0 - Down);              // first it rears over the back, where everybody sees it
        Out[Frame].Rot.Y += 0.8 * FMath::Sin(Seconds * 70.0f) * Up; // and it shakes
        OutYaw += -62.0f * HrSmooth((Share - 0.35f) / 0.6f);
        break;
    }
    case EDoing::LashStrike: Lash(1.0f, 1.0f); OutYaw += -62.0f + 300.0f * Share; break;
    case EDoing::LashRest:
    {
        const float Slow = 1.0f - FMath::Square(1.0f - FMath::Clamp(State.Ticks / 16.0f, 0.0f, 1.0f));
        const float Fold = HrSmooth((Share - 0.45f) / 0.55f);
        Lash(1.0f - Fold, 1.0f - Fold);
        OutYaw += 238.0f + 122.0f * Slow;
        break;
    }
    case EDoing::Strike:
        // Full speed is 800 cm/s; below it the claws are down and the brake clip follows the speed that is left.
        if (State.SpeedCm > 780.0f) SamplePose(Being, TEXT("charge"), 0.55f * State.DistanceCm / 440.0f, Out);
        else SamplePose(Being, TEXT("brake"), 1.10f * (1.0f - FMath::Clamp(State.SpeedCm / 800.0f, 0.0f, 1.0f)), Out);
        break;
    case EDoing::Rest: SamplePose(Being, TEXT("brake"), 1.10f + 0.30f * HrSmooth(State.Ticks / 24.0f), Out); break;
    case EDoing::Stagger: SamplePose(Being, TEXT("wedged"), 1.60f * Share, Out); break;
    case EDoing::Blinded: SamplePose(Being, TEXT("blinded"), Seconds, Out); break;
    case EDoing::Wedged: SamplePose(Being, TEXT("wedged"), Seconds, Out); break;
    case EDoing::Broken: SamplePose(Being, TEXT("break"), Seconds, Out); break;
    default: SamplePose(Being, TEXT("idle"), State.Seconds, Out); break;
    }
}

void FHallRig::Show(const FBeingState& State, const float DeltaSeconds)
{
    if (IsShattered())
    {
        return;
    }
    FPose Pose;
    float Yaw = 0.0f;
    PoseFor(State, Pose, Yaw);

    if (Being == EBeing::Runner)
    {
        // It circles while it looks at the player: the body goes with the feet, the prow stays on the player.
        float Want = 0.0f;
        if (State.Doing == EDoing::Move && State.SpeedCm > 80.0f)
        {
            Want = FMath::FindDeltaAngleDegrees(State.Yaw, State.MoveYaw);
            if (FMath::Abs(Want) > 100.0f) Want = FMath::FindDeltaAngleDegrees(0.0f, Want + 180.0f); // it can trot backwards
        }
        Lean = FMath::FInterpTo(Lean, FMath::Clamp(Want, -80.0f, 80.0f), DeltaSeconds, State.Doing == EDoing::Move ? 7.0f : 16.0f);
        Yaw += Lean;
        const int32 Prow = HrJoint(Being, TEXT("prow"));
        Pose[Prow].Rot.Z += FMath::Clamp(Lean, -48.0f, 48.0f); // Blender's Z turns the other way: this looks back at the player
    }
    if (Being == EBeing::Roller)
    {
        const int32 DrumJoint = HrJoint(Being, TEXT("drum"));
        const float Clip = static_cast<float>(Pose[DrumJoint].Rot.X);
        if (State.Doing == EDoing::Strike)
        {
            Drum += FMath::RadiansToDegrees(FMath::Max(0.0f, State.DistanceCm - DrumDistance) / HrDrumRadius);
        }
        else if (bHaveLast && State.Doing == LastDoing)
        {
            Drum += Clip - DrumClip;
        }
        DrumClip = Clip;
        DrumDistance = State.DistanceCm;
        Drum = FMath::Fmod(Drum, 360.0f);
        Pose[DrumJoint].Rot.X = Drum;
    }
    // Ease from what was shown into the next clip, number by number: the clips were made to meet within a few degrees.
    if (bHaveLast && State.Doing != LastDoing && State.Doing != EDoing::LashStrike && State.Doing != EDoing::LashRest)
    {
        BlendLeft = HrBlend;
    }
    if (bHaveLast && BlendLeft > 0.0f)
    {
        const float Step = FMath::Clamp(DeltaSeconds / BlendLeft, 0.0f, 1.0f);
        const int32 DrumJoint = Being == EBeing::Roller ? HrJoint(Being, TEXT("drum")) : INDEX_NONE;
        for (int32 I = 0; I < Pose.Num() && I < Last.Num(); ++I)
        {
            if (I != DrumJoint)
            {
                Pose[I].Rot = FMath::Lerp(Last[I].Rot, Pose[I].Rot, static_cast<double>(Step));
                Pose[I].Place = FMath::Lerp(Last[I].Place, Pose[I].Place, static_cast<double>(Step));
            }
        }
        BlendLeft -= DeltaSeconds;
    }
    Last = Pose;
    LastYaw = Yaw;
    LastDoing = State.Doing;
    bHaveLast = true;

    Jolt = FMath::Max(0.0f, Jolt - DeltaSeconds * 5.0f);
    const float Give = Jolt * Jolt * FMath::Cos((1.0f - Jolt) * 9.0f);
    const FVector Foot = State.Location + JoltAlong * (7.0f * Give);
    const FQuat Tip(FVector::CrossProduct(FVector::UpVector, JoltAlong).GetSafeNormal(UE_SMALL_NUMBER, FVector::YAxisVector), FMath::DegreesToRadians(5.0f * Give));
    const FTransform Root(Tip * FQuat(FRotator(0.0, Yaw, 0.0)), Foot);

    TArray<FTransform, TInlineAllocator<20>> Composed;
    ComposePose(Being, Pose, Composed);
    for (int32 I = 0; I < Composed.Num() && I < Parts.Num(); ++I)
    {
        Joints[I] = Composed[I] * Root;
        if (Parts[I].IsValid())
        {
            Parts[I]->SetWorldTransform(Shape[I] * Dents[I] * Joints[I]);
        }
    }
    for (int32 I = 0; I < Pins.Num(); ++I)
    {
        if (Pins[I].IsValid())
        {
            const float Side = I < 2 ? 1.0f : -1.0f, Along = I % 2 == 0 ? 13.0f : -13.0f;
            const FTransform Pin(FRotator(90.0, 0.0, 0.0), FVector(Side * (107.0f + 13.0f * PinsOut), Along, 0.0), FVector(0.075, 0.075, 0.20));
            Pins[I]->SetWorldTransform(Pin * Joints[HrJoint(Being, TEXT("frame"))]);
        }
    }
}

void FHallRig::Knock(const FVector& At, const FVector& Along, const float Strength)
{
    JoltAlong = Along.GetSafeNormal2D();
    Jolt = FMath::Clamp(FMath::Max(Jolt, Strength), 0.0f, 1.0f);
    int32 Best = INDEX_NONE;
    double Near = TNumericLimits<double>::Max();
    for (int32 I = 0; I < Parts.Num(); ++I)
    {
        if (Parts[I].IsValid())
        {
            const double Distance = FVector::DistSquared(Parts[I]->Bounds.Origin, At) - FMath::Square(Parts[I]->Bounds.SphereRadius * 0.6);
            if (Distance < Near)
            {
                Near = Distance;
                Best = I;
            }
        }
    }
    if (Best == INDEX_NONE)
    {
        return;
    }
    // A plate shifts for good: a few degrees and a finger's breadth, never so far that the part leaves its joint.
    FTransform& Dent = Dents[Best];
    const bool bDrum = Being == EBeing::Roller && Best == HrJoint(Being, TEXT("drum"));
    const FVector Push = Joints[Best].InverseTransformVectorNoScale(JoltAlong) * (bDrum ? 0.0 : 1.6 * Strength);
    Dent.SetLocation((Dent.GetLocation() + Push).GetClampedToMaxSize(4.0));
    if (!bDrum && FMath::Abs(Dent.GetRotation().GetAngle()) < FMath::DegreesToRadians(8.0f))
    {
        const FVector Axis = FVector::CrossProduct(FVector::UpVector, Push).GetSafeNormal(UE_SMALL_NUMBER, FVector::ForwardVector);
        Dent.SetRotation(FQuat(Axis, FMath::DegreesToRadians(3.5f * Strength)) * Dent.GetRotation());
    }
}

void FHallRig::DropPin(const int32 Index)
{
    if (PinGone.IsValidIndex(Index) && !PinGone[Index])
    {
        PinGone[Index] = true;
        if (Pins[Index].IsValid())
        {
            Pins[Index]->SetVisibility(false);
        }
    }
}

void FHallRig::Shatter(const FVector& Along)
{
    if (IsShattered())
    {
        return;
    }
    ShatterSeconds = 0.0f;
    Pieces.SetNum(Parts.Num());
    FVector Middle = FVector::ZeroVector;
    int32 Count = 0;
    for (const TWeakObjectPtr<UStaticMeshComponent>& Part : Parts)
    {
        if (Part.IsValid())
        {
            Middle += Part->Bounds.Origin;
            ++Count;
        }
    }
    Middle /= FMath::Max(Count, 1);
    const float Heavy = Being == EBeing::Roller ? 0.55f : 1.0f;
    for (int32 I = 0; I < Parts.Num(); ++I)
    {
        if (Parts[I].IsValid())
        {
            const FVector Out = (Parts[I]->Bounds.Origin - Middle).GetSafeNormal(UE_SMALL_NUMBER, FVector::UpVector);
            Pieces[I].Speed = (Out * FMath::FRandRange(90.0f, 230.0f) + Along.GetSafeNormal2D() * 120.0f + FVector(0.0, 0.0, FMath::FRandRange(120.0f, 300.0f))) * Heavy;
            Pieces[I].SpinAxis = FMath::VRand();
            Pieces[I].Spin = FMath::FRandRange(-6.0f, 6.0f) * Heavy;
        }
    }
    for (const TWeakObjectPtr<UStaticMeshComponent>& Pin : Pins)
    {
        if (Pin.IsValid())
        {
            Pin->SetVisibility(false);
        }
    }
}

void FHallRig::UpdatePieces(const float DeltaSeconds)
{
    if (!IsShattered())
    {
        return;
    }
    ShatterSeconds += DeltaSeconds;
    const float Crumble = FMath::Clamp((ShatterSeconds - 1.1f) / 1.0f, 0.0f, 1.0f);
    for (int32 I = 0; I < Parts.Num(); ++I)
    {
        UStaticMeshComponent* Part = Parts[I].Get();
        if (Part == nullptr || !Part->IsVisible())
        {
            continue;
        }
        if (Crumble >= 1.0f)
        {
            Part->SetVisibility(false);
            continue;
        }
        FPiece& Piece = Pieces[I];
        Piece.Speed.Z -= 980.0f * DeltaSeconds;
        const FBoxSphereBounds Box = Part->Bounds;
        const FVector Pivot = Box.Origin;
        const FQuat Turn(Piece.SpinAxis, Piece.Spin * DeltaSeconds);
        FTransform Now = Part->GetComponentTransform();
        Now.SetLocation(Pivot + Turn.RotateVector(Now.GetLocation() - Pivot) + Piece.Speed * DeltaSeconds);
        Now.SetRotation(Turn * Now.GetRotation());
        const double Under = Box.Origin.Z + Piece.Speed.Z * DeltaSeconds - Box.BoxExtent.Z;
        if (Under < 0.0 && Crumble <= 0.0f)
        {
            Now.AddToTranslation(FVector(0.0, 0.0, FMath::Min(-Under, 6.0)));
            Piece.Speed = FVector(Piece.Speed.X * 0.55, Piece.Speed.Y * 0.55, FMath::Abs(Piece.Speed.Z) < 60.0 ? 0.0 : -Piece.Speed.Z * 0.28);
            Piece.Spin *= 0.5f;
        }
        if (Crumble > 0.0f) // it falls to dust from the top down
        {
            Now.SetScale3D(Now.GetScale3D() * FMath::Max(0.0f, 1.0f - DeltaSeconds * 1.6f));
            Now.AddToTranslation(FVector(0.0, 0.0, -28.0 * DeltaSeconds));
        }
        Part->SetWorldTransform(Now);
    }
}

FVector FHallRig::JointLocation(const TCHAR* Joint) const
{
    const int32 I = HrJoint(Being, Joint);
    return Joints.IsValidIndex(I) ? Joints[I].GetLocation() : FVector::ZeroVector;
}
} // namespace PWHall
