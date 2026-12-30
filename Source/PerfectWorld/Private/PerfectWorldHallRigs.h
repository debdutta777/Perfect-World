#pragma once

#include "CoreMinimal.h"

class AActor;
class UMaterialInterface;
class UStaticMesh;
class UStaticMeshComponent;

/**
 * The practice mock-ups as trees of moving parts (prefix PWHall, for the practice hall test mode). A rig only shows: where a being
 * stands, what it is doing and how far along it is comes from the core's fight. Clips are tables written by
 * Scripts/hall_motion_to_cpp.py; the parts are the kit family "practice", and plain shapes with the same pivots when it is missing.
 */
namespace PWHall
{
struct FMotionJoint { const TCHAR* Name; const TCHAR* Part; int32 Parent; float Place[3]; float Rest[3]; };
struct FMotionTrack { int16 Joint; int16 Kind; int32 First; }; // Kind 0: angles in tenths of a degree, 1: places in hundredths of a cm
struct FMotionClip { const TCHAR* Name; float Seconds; bool bLoop; int32 Frames; int32 FirstTrack; int32 Tracks; };
struct FMotionRig { const TCHAR* Name; int32 FirstJoint; int32 Joints; int32 FirstClip; int32 Clips; };
struct FMotionTables
{
    const FMotionRig* Rigs;
    const FMotionJoint* Joints;
    const FMotionClip* Clips;
    const FMotionTrack* Tracks;
    const int16* Keys;
    int32 RigCount;
    int32 KeyCount;
};
/** PerfectWorldHallMotionData.cpp. */
const FMotionTables& MotionTables();

enum class EBeing : uint8 { Runner, Ram, Roller };

/** Angles and place of one joint, in the tables' own (Blender) axes, so that poses can be blended number by number. */
struct FJointPose { FVector Rot = FVector::ZeroVector; FVector Place = FVector::ZeroVector; };
using FPose = TArray<FJointPose, TInlineAllocator<20>>;

const FMotionRig& MotionRig(EBeing Being);
const FMotionClip* FindMotionClip(EBeing Being, const TCHAR* Clip);
/** The rest pose, then the keys of the clip at that time (looped or held at its ends). False for an unknown clip. */
bool SamplePose(EBeing Being, const TCHAR* Clip, float Seconds, FPose& Out);
/** Every joint relative to the being's root, in Unreal's axes: the being looks along +X and stands on Z 0. */
void ComposePose(EBeing Being, const FPose& Pose, TArray<FTransform, TInlineAllocator<20>>& Out);

/** What the yard knows about a being this frame. Ticks are the rules' 20 ms, with the fraction for display. */
struct FBeingState
{
    enum class EDoing : uint8 { Stand, Move, Tell, Lash, LashStrike, LashRest, Strike, Rest, Stagger, Blinded, Wedged, Broken };
    EDoing Doing = EDoing::Stand;
    float Ticks = 0.0f;      // into what it is doing
    float Length = 1.0f;     // of it, in ticks
    float DistanceCm = 0.0f; // travelled since it rose; drives feet and drum
    float SpeedCm = 0.0f;    // a second
    FVector Location = FVector::ZeroVector; // on the floor
    float Yaw = 0.0f;        // the rules' facing
    float MoveYaw = 0.0f;    // where it is going, when it moves
    float Seconds = 0.0f;    // for the idle loops
};

class FHallRig
{
public:
    void Build(AActor& Owner, EBeing InBeing);
    void SetVisible(bool bVisible);
    /** Poses the parts. DeltaSeconds only eases one clip into the next. */
    void Show(const FBeingState& State, float DeltaSeconds);
    /** Something struck the being at this place: the nearest part is knocked loose a little and keeps the dent. */
    void Knock(const FVector& At, const FVector& Along, float Strength);
    /** The parts fly apart from here on; UpdatePieces moves them until they have crumbled. */
    void Shatter(const FVector& Along);
    bool IsShattered() const { return ShatterSeconds >= 0.0f; }
    void UpdatePieces(float DeltaSeconds);
    /** Whole again, for the next fight. */
    void Reset();
    /** A pin at the hubs is gone for good (Old Roller). */
    void DropPin(int32 Index);
    void SetPinsOut(float Out) { PinsOut = Out; }

    FVector JointLocation(const TCHAR* Joint) const;
    EBeing GetBeing() const { return Being; }
    bool IsBuilt() const { return !Parts.IsEmpty(); }
    /** Parts that wear the kit's own mesh. */
    int32 KitParts() const { return KitCount; }
    const TArray<TWeakObjectPtr<UStaticMeshComponent>>& GetParts() const { return Parts; }

private:
    void PoseFor(const FBeingState& State, FPose& Out, float& OutYaw);

    struct FPiece { FVector Speed; FVector SpinAxis; float Spin; };
    EBeing Being = EBeing::Runner;
    TArray<TWeakObjectPtr<UStaticMeshComponent>> Parts; // one for each joint; the root has none
    TArray<FTransform> Shape;                           // the mesh in its joint: identity for kit parts
    TArray<FTransform> Joints;                          // as last shown, in the world
    TArray<FTransform> Dents;                           // knocked loose
    TArray<FPiece> Pieces;
    TArray<TWeakObjectPtr<UStaticMeshComponent>> Pins;
    TArray<bool> PinGone;
    FPose Last;
    float LastYaw = 0.0f;
    float Drum = 0.0f, DrumClip = 0.0f, DrumDistance = 0.0f;
    float Lean = 0.0f; // turned away from the facing toward where it goes
    float BlendLeft = 0.0f;
    float ShatterSeconds = -1.0f;
    float PinsOut = 0.0f;
    float Jolt = 0.0f;
    FVector JoltAlong = FVector::ZeroVector;
    int32 KitCount = 0;
    FBeingState::EDoing LastDoing = FBeingState::EDoing::Stand;
    bool bHaveLast = false;
};

/** A plain engine shape with a colour, for whatever has no kit piece. Cached for as long as the world keeps them. */
enum class EShape : uint8 { Box, Ball, Tube, Plane, Cone };
UStaticMesh* ShapeMesh(EShape Shape);
/** BasicShapeMaterial in a colour; null when the engine content is missing. */
UMaterialInterface* Painted(UObject& Outer, const FColor& Colour);
UStaticMeshComponent* AddShape(AActor& Owner, EShape Shape, const FTransform& Where, UMaterialInterface* Material, USceneComponent* Parent = nullptr, bool bShadow = true);
} // namespace PWHall
