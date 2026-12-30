#pragma once

#include "CoreMinimal.h"

class AActor;
class USpotLightComponent;
class UStaticMeshComponent;

/**
 * The student in the practice hall: a padded figure of plain rounded shapes with the padded bamboo or the lens lamp in its hands.
 * One figure serves both cameras: in first person only the arms and what they hold are drawn, and the rest still throws its shadow.
 * It shows the core's phase of the move; it decides nothing.
 */
namespace PWHall
{
/** The bamboo before the eyes: X ahead, Y to the right, Z up, in cm from the eye. Tip is the way its upper end points. */
struct FStaffPose
{
    FVector Centre = FVector(39.0, 15.0, -33.0); // the padded end stands beside the sight, never in it
    FVector Tip = FVector(0.84, 0.03, 0.54);
};

enum class EStance : uint8 { Ready, Swing, Guard, Dodge, Stagger, Lay, Down };

/** Which way the bamboo goes for one of the four strikes. Phase runs 0..1 in the wind-up, 1..2 while it can land, 2..3 after. */
FStaffPose SwingPose(int32 Move, float Phase);
FStaffPose StancePose(EStance Stance);

struct FFigureView
{
    FVector Eye = FVector::ZeroVector;   // without shake
    FRotator Look = FRotator::ZeroRotator;
    FVector Velocity = FVector::ZeroVector;
    float Stride = 0.0f;                 // cm walked, for the feet
    bool bFirst = true, bLamp = false, bWedgeInHand = false, bWedgeOnBelt = false;
    EStance Stance = EStance::Ready;
    int32 Move = 0;
    float SwingPhase = 0.0f;
    float WindUp = 0.0f;                 // attack held, not yet a strike: 0..1
    float LampOpen = 0.0f;
    float Lay = 0.0f;                    // 0..1 while a wedge goes down
};

class FHallFigure
{
public:
    void Build(AActor& Owner);
    void Update(const FFigureView& View, float DeltaSeconds);
    /** A push on what the hands hold, in the view's axes and cm: a guarded blow, a landed one. */
    void Push(const FVector& Cm, float RollDegrees = 0.0f);
    void SetVisible(bool bVisible);

    FVector TipLocation() const { return Tip; }
    FVector TipSpeed() const { return TipVelocity; }
    FVector LensLocation() const { return Lens; }
    bool HasKitTools() const { return bKitTools; }

private:
    void Limb(UStaticMeshComponent* Part, const FVector& A, const FVector& B, float ThickA, float Bulge = 1.12f) const;
    void Bend(const FVector& From, const FVector& To, float LengthA, float LengthB, const FVector& Hint, FVector& OutJoint) const;

    TWeakObjectPtr<UStaticMeshComponent> Head, Helmet, HelmetBand, Chest, Belly, Hips, Pad, Neck, Collar, VestBand[2];
    TWeakObjectPtr<UStaticMeshComponent> UpperArm[2], ForeArm[2], Deltoid[2], Sleeve[2], Fold[2], Glove[2], Thumb[2], Cuff[2], Thigh[2], Shin[2], Shoe[2];
    TArray<TWeakObjectPtr<UStaticMeshComponent>> Staff, Lamp, Wedge; // the kit's mesh, or a few shapes
    TArray<FTransform> StaffShape, LampShape, WedgeShape;
    TWeakObjectPtr<UStaticMeshComponent> Shutter;
    TWeakObjectPtr<USpotLightComponent> Beam;
    FStaffPose Shown;
    FVector Offset = FVector::ZeroVector, OffsetSpeed = FVector::ZeroVector;
    float Roll = 0.0f, RollSpeed = 0.0f;
    FRotator LastLook = FRotator::ZeroRotator;
    FVector2D Sway = FVector2D::ZeroVector;
    FVector Tip = FVector::ZeroVector, TipVelocity = FVector::ZeroVector, Lens = FVector::ZeroVector;
    bool bFirstShown = false, bLampShown = false, bShownOnce = false, bKitTools = false, bAllVisible = true;
};
} // namespace PWHall
