#include "PerfectWorldHallFigure.h"

#include "Components/SpotLightComponent.h"
#include "Components/StaticMeshComponent.h"
#include "Engine/StaticMesh.h"
#include "GameFramework/Actor.h"
#include "Materials/MaterialInterface.h"
#include "PerfectWorldArt.h"
#include "PerfectWorldHallRigs.h"
#include "PerfectWorldHallRoom.h"

namespace PWHall
{
namespace
{
struct FHgKey { float At; FVector Centre; FVector Tip; };

const FHgKey HgLightA[] = {{0.0f, {44, 9, -29}, {0.62, 0.10, 0.70}}, {0.65f, {34, 21, -19}, {0.05, 0.88, 0.46}}, {1.0f, {44, 17, -20}, {0.56, 0.81, 0.10}}, {1.5f, {62, 1, -24}, {0.96, 0.02, -0.26}},
                           {2.0f, {55, -14, -28}, {0.52, -0.82, -0.24}}, {2.35f, {42, -19, -33}, {0.08, -0.96, -0.22}}, {3.0f, {39, 15, -33}, {0.84, 0.03, 0.54}}};
const FHgKey HgLightB[] = {{0.0f, {43, -10, -30}, {0.35, -0.80, 0.30}}, {0.6f, {36, -20, -22}, {0.02, -0.92, 0.38}}, {1.0f, {46, -15, -22}, {0.58, -0.80, 0.06}}, {1.5f, {62, 2, -25}, {0.96, 0.0, -0.27}},
                           {2.0f, {55, 17, -28}, {0.52, 0.82, -0.22}}, {2.35f, {42, 22, -32}, {0.10, 0.96, -0.18}}, {3.0f, {39, 15, -33}, {0.84, 0.03, 0.54}}};
const FHgKey HgLightC[] = {{0.0f, {42, 10, -22}, {0.40, 0.40, 0.80}}, {0.7f, {36, 8, 2}, {-0.42, 0.16, 0.89}}, {1.0f, {44, 5, -2}, {0.34, 0.04, 0.94}}, {1.5f, {64, 0, -20}, {0.95, 0.0, -0.10}},
                           {2.0f, {60, -2, -38}, {0.84, -0.06, -0.54}}, {2.4f, {54, -2, -44}, {0.78, -0.08, -0.62}}, {3.0f, {39, 15, -33}, {0.84, 0.03, 0.54}}};
const FHgKey HgHeavy[] = {{0.0f, {40, 14, -26}, {0.40, 0.50, 0.76}}, {0.45f, {29, 27, -14}, {-0.42, 0.78, 0.46}}, {0.82f, {25, 30, -9}, {-0.64, 0.64, 0.43}}, {1.0f, {42, 22, -15}, {0.42, 0.88, 0.16}},
                          {1.5f, {70, 0, -27}, {0.96, 0.02, -0.27}}, {2.0f, {60, -20, -31}, {0.36, -0.90, -0.24}}, {2.45f, {40, -27, -36}, {-0.22, -0.94, -0.24}}, {3.0f, {39, 15, -33}, {0.84, 0.03, 0.54}}};

template <int32 N>
FStaffPose HgAlong(const FHgKey (&Keys)[N], const float Phase)
{
    int32 I = 0;
    while (I < N - 2 && Phase > Keys[I + 1].At) ++I;
    float T = FMath::Clamp((Phase - Keys[I].At) / (Keys[I + 1].At - Keys[I].At), 0.0f, 1.0f);
    if (Phase < 1.0f || Phase > 2.0f) T = T * T * (3.0f - 2.0f * T); // the strike itself never slows down
    FStaffPose Pose;
    Pose.Centre = FMath::Lerp(Keys[I].Centre, Keys[I + 1].Centre, static_cast<double>(T));
    Pose.Tip = FMath::Lerp(Keys[I].Tip, Keys[I + 1].Tip, static_cast<double>(T)).GetSafeNormal();
    return Pose;
}
constexpr double HgGrip = 28.0; // from the middle of the bamboo to each hand
} // namespace

FStaffPose SwingPose(const int32 Move, const float Phase)
{
    switch (Move)
    {
    case 0: return HgAlong(HgLightA, Phase);
    case 1: return HgAlong(HgLightB, Phase);
    case 2: return HgAlong(HgLightC, Phase);
    default: return HgAlong(HgHeavy, Phase);
    }
}

FStaffPose StancePose(const EStance Stance)
{
    FStaffPose Pose;
    switch (Stance)
    {
    case EStance::Guard: Pose.Centre = FVector(42.0, 2.0, -17.0); Pose.Tip = FVector(0.16, -0.90, 0.40); break;
    case EStance::Dodge: Pose.Centre = FVector(36.0, 10.0, -38.0); Pose.Tip = FVector(0.55, -0.18, 0.81); break;
    case EStance::Stagger: Pose.Centre = FVector(38.0, 20.0, -46.0); Pose.Tip = FVector(0.50, 0.55, 0.67); break;
    case EStance::Down: Pose.Centre = FVector(46.0, 24.0, -40.0); Pose.Tip = FVector(0.72, 0.68, 0.10); break;
    default: break;
    }
    Pose.Tip.Normalize();
    return Pose;
}

void FHallFigure::Build(AActor& Owner)
{
    UMaterialInterface* Skin = Painted(Owner, FColor(146, 98, 70));
    UMaterialInterface* Shirt = SurfaceOr(Owner, TEXT("cloth"), FColor(222, 220, 210));
    UMaterialInterface* Trousers = SurfaceOr(Owner, TEXT("street_cloth_black"), FColor(38, 46, 66));
    UMaterialInterface* Canvas = SurfaceOr(Owner, TEXT("practice_canvas"), FColor(186, 176, 146));
    UMaterialInterface* Red = SurfaceOr(Owner, TEXT("practice_canvas_red"), FColor(150, 42, 38));
    UMaterialInterface* Black = Painted(Owner, FColor(28, 28, 30));
    const auto Ball = [&Owner](UMaterialInterface* Paint) { return AddShape(Owner, EShape::Ball, FTransform::Identity, Paint); };
    Head = Ball(Skin); Neck = Ball(Skin); Helmet = Ball(Canvas); HelmetBand = AddShape(Owner, EShape::Tube, FTransform::Identity, Red);
    Chest = Ball(Shirt); Belly = Ball(Shirt); Hips = Ball(Trousers);
    // A straight padded vest over the shirt, with two red bands: the hall's own kit.
    Pad = AddShape(Owner, EShape::Tube, FTransform::Identity, Canvas);
    for (auto& Band : VestBand) Band = AddShape(Owner, EShape::Tube, FTransform::Identity, Red);
    Collar = Ball(Shirt);
    for (int32 S = 0; S < 2; ++S)
    {
        UpperArm[S] = Ball(Shirt); ForeArm[S] = Ball(Skin); Sleeve[S] = Ball(Shirt);
        Deltoid[S] = Ball(Shirt); Fold[S] = AddShape(Owner, EShape::Tube, FTransform::Identity, Shirt);
        Glove[S] = Ball(Canvas); Thumb[S] = Ball(Canvas); Cuff[S] = AddShape(Owner, EShape::Tube, FTransform::Identity, Red);
        Thigh[S] = Ball(Trousers); Shin[S] = Ball(Trousers); Shoe[S] = Ball(Black);
    }

    const auto Tool = [&Owner, this](const TCHAR* Piece, TArray<TWeakObjectPtr<UStaticMeshComponent>>& Out, TArray<FTransform>& Shapes, TFunctionRef<void()> Plain)
    {
        if (UStaticMesh* Mesh = PWArt::Piece(FName(Piece)))
        {
            UStaticMeshComponent* Part = AddShape(Owner, EShape::Box, FTransform::Identity, nullptr);
            Part->SetStaticMesh(Mesh);
            Out.Add(Part);
            Shapes.Add(FTransform::Identity);
            bKitTools = true;
        }
        else
        {
            Plain();
        }
    };
    const auto Add = [&Owner](TArray<TWeakObjectPtr<UStaticMeshComponent>>& Out, TArray<FTransform>& Shapes, const EShape Shape, const FTransform& Where, UMaterialInterface* Paint)
    {
        Out.Add(AddShape(Owner, Shape, FTransform::Identity, Paint));
        Shapes.Add(Where);
    };
    UMaterialInterface* Bamboo = Painted(Owner, FColor(190, 152, 90));
    UMaterialInterface* Iron = Painted(Owner, FColor(52, 50, 50));
    UMaterialInterface* Brass = Painted(Owner, FColor(190, 146, 70));
    Tool(TEXT("kit.practice.padded_bamboo"), Staff, StaffShape, [&]()
    {
        Add(Staff, StaffShape, EShape::Tube, FTransform(FQuat::Identity, FVector::ZeroVector, FVector(0.036, 0.036, 1.7)), Bamboo);
        for (const double End : {-81.0, 81.0}) Add(Staff, StaffShape, EShape::Ball, FTransform(FQuat::Identity, FVector(0.0, 0.0, End), FVector(0.11, 0.11, 0.2)), Canvas);
    });
    // The kit's tools look along +Y in Unreal; they are turned to look ahead along +X.
    const FTransform Ahead(FRotator(0.0, -90.0, 0.0));
    Tool(TEXT("kit.practice.lens_lamp"), Lamp, LampShape, [&]()
    {
        Add(Lamp, LampShape, EShape::Tube, FTransform(FRotator(0.0, 0.0, 90.0), FVector(0.0, 0.0, 16.0), FVector(0.22, 0.22, 0.24)), Iron);
        Add(Lamp, LampShape, EShape::Tube, FTransform(FRotator(0.0, 0.0, 90.0), FVector(0.0, 13.0, 16.0), FVector(0.24, 0.24, 0.04)), Brass);
    });
    Tool(TEXT("kit.practice.wedge"), Wedge, WedgeShape, [&]() { Add(Wedge, WedgeShape, EShape::Box, FTransform(FRotator(0.0, 0.0, 14.0), FVector(0.0, 0.0, 8.0), FVector(0.34, 0.46, 0.12)), Bamboo); });
    for (FTransform& Shape : LampShape) Shape = Shape * Ahead;
    for (FTransform& Shape : WedgeShape) Shape = Shape * Ahead;
    if (UStaticMesh* Mesh = PWArt::Piece(FName(TEXT("kit.practice.lens_lamp_shutter"))))
    {
        UStaticMeshComponent* Part = AddShape(Owner, EShape::Box, FTransform::Identity, nullptr);
        Part->SetStaticMesh(Mesh);
        Shutter = Part;
    }
    USpotLightComponent* Light = NewObject<USpotLightComponent>(&Owner);
    Light->SetMobility(EComponentMobility::Movable);
    Light->SetupAttachment(Owner.GetRootComponent());
    Light->SetIntensityUnits(ELightUnits::Candelas);
    Light->SetIntensity(0.0f);
    Light->SetAttenuationRadius(1100.0f);
    Light->SetInnerConeAngle(7.0f);
    Light->SetOuterConeAngle(15.0f); // the beam of the rules is thirty degrees wide
    Light->SetLightColor(FLinearColor(1.0f, 0.90f, 0.72f));
    Light->SetVolumetricScatteringIntensity(3.0f);
    Light->SetCastShadows(false);
    Light->RegisterComponent();
    Beam = Light;
}

void FHallFigure::SetVisible(const bool bVisible)
{
    bAllVisible = bVisible;
    bShownOnce = false;
}

void FHallFigure::Push(const FVector& Cm, const float RollDegrees)
{
    OffsetSpeed += Cm * 22.0;
    RollSpeed += RollDegrees * 22.0f;
}

void FHallFigure::Limb(UStaticMeshComponent* Part, const FVector& A, const FVector& B, const float ThickA, const float Bulge) const
{
    if (Part != nullptr)
    {
        const FVector Along = B - A;
        Part->SetWorldTransform(FTransform(FRotationMatrix::MakeFromX(Along).ToQuat(), (A + B) * 0.5, FVector(Along.Size() * Bulge, ThickA, ThickA) / 100.0));
    }
}

void FHallFigure::Bend(const FVector& From, const FVector& To, const float LengthA, const float LengthB, const FVector& Hint, FVector& OutJoint) const
{
    const FVector Along = To - From;
    const double Span = FMath::Clamp(Along.Size(), FMath::Abs(LengthA - LengthB) + 0.5, static_cast<double>(LengthA + LengthB) - 0.2);
    const FVector Axis = Along.GetSafeNormal(UE_SMALL_NUMBER, FVector::ForwardVector);
    const double Near = (Span * Span + LengthA * LengthA - LengthB * LengthB) / (2.0 * Span);
    const double Out = FMath::Sqrt(FMath::Max(0.0, LengthA * LengthA - Near * Near));
    const FVector Side = (Hint - Axis * FVector::DotProduct(Hint, Axis)).GetSafeNormal(UE_SMALL_NUMBER, FVector::DownVector);
    OutJoint = From + Axis * Near + Side * Out;
}

void FHallFigure::Update(const FFigureView& View, const float DeltaSeconds)
{
    if (!Chest.IsValid())
    {
        return;
    }
    // ---- what is drawn
    if (!bShownOnce || View.bFirst != bFirstShown || View.bLamp != bLampShown)
    {
        bShownOnce = true;
        bFirstShown = View.bFirst;
        bLampShown = View.bLamp;
        const auto Draw = [this](const TWeakObjectPtr<UStaticMeshComponent>& Part, const bool bInFirst)
        {
            if (Part.IsValid())
            {
                Part->SetVisibility(bAllVisible);
                Part->SetHiddenInGame(bFirstShown && !bInFirst);
                Part->SetCastHiddenShadow(true);
            }
        };
        for (const auto& Part : {Head, Helmet, HelmetBand, Chest, Belly, Hips, Pad, Neck, Collar, VestBand[0], VestBand[1], Deltoid[0], Deltoid[1]}) Draw(Part, false);
        for (int32 S = 0; S < 2; ++S)
        {
            for (const auto& Part : {Thigh[S], Shin[S], Shoe[S]}) Draw(Part, false);
            for (const auto& Part : {UpperArm[S], ForeArm[S], Sleeve[S], Fold[S], Glove[S], Thumb[S], Cuff[S]}) Draw(Part, true);
        }
        for (const auto& Part : Staff) if (Part.IsValid()) Part->SetVisibility(bAllVisible && !View.bLamp);
        for (const auto& Part : Lamp) if (Part.IsValid()) Part->SetVisibility(bAllVisible && View.bLamp);
        if (Shutter.IsValid()) Shutter->SetVisibility(bAllVisible && View.bLamp);
    }
    for (const auto& Part : Wedge) if (Part.IsValid()) Part->SetVisibility(bAllVisible && View.bLamp && (View.bWedgeInHand || (View.bWedgeOnBelt && !View.bFirst)));

    // ---- where the bamboo is
    FStaffPose Want = StancePose(View.Stance);
    float Follow = 16.0f;
    if (View.Stance == EStance::Swing)
    {
        Want = SwingPose(View.Move, View.SwingPhase);
        Follow = View.SwingPhase < 0.5f ? 30.0f : 90.0f;
    }
    else if (View.Stance == EStance::Guard)
    {
        Follow = 34.0f;
    }
    else if (View.WindUp > 0.0f)
    {
        const FStaffPose Back = SwingPose(3, 0.42f * View.WindUp);
        Want.Centre = FMath::Lerp(Want.Centre, Back.Centre, static_cast<double>(View.WindUp));
        Want.Tip = FMath::Lerp(Want.Tip, Back.Tip, static_cast<double>(View.WindUp)).GetSafeNormal();
        Follow = 24.0f;
    }
    const double Share = 1.0 - FMath::Exp(-Follow * DeltaSeconds);
    Shown.Centre = FMath::Lerp(Shown.Centre, Want.Centre, Share);
    Shown.Tip = FMath::Lerp(Shown.Tip, Want.Tip, Share).GetSafeNormal(UE_SMALL_NUMBER, FVector::UpVector);

    // Springs: blows push the hands, turning the head drags them behind.
    for (float Left = FMath::Min(DeltaSeconds, 0.1f); Left > 0.0f; Left -= 0.008f)
    {
        const float Step = FMath::Min(Left, 0.008f);
        OffsetSpeed += (Offset * -260.0 - OffsetSpeed * 21.0) * Step;
        Offset += OffsetSpeed * Step;
        RollSpeed += (Roll * -240.0f - RollSpeed * 19.0f) * Step;
        Roll += RollSpeed * Step;
    }
    const FRotator Turned = (View.Look - LastLook).GetNormalized();
    LastLook = View.Look;
    if (DeltaSeconds > 0.0f)
    {
        const FVector2D Drag(FMath::Clamp(-Turned.Yaw / DeltaSeconds * 0.022, -5.0, 5.0), FMath::Clamp(-Turned.Pitch / DeltaSeconds * 0.022, -4.0, 4.0));
        Sway = FMath::Lerp(Sway, Drag, 1.0 - FMath::Exp(-11.0 * DeltaSeconds));
    }
    const float Pace = FMath::Clamp(static_cast<float>(View.Velocity.Size2D()) / 400.0f, 0.0f, 1.0f);
    const float Beat = View.Stride / 62.0f * UE_PI;
    const FVector Walk(0.0, 1.5 * Pace * FMath::Sin(Beat * 0.5f), 1.2 * Pace * FMath::Sin(Beat));

    // In third person the hands stay near the chest when the camera looks down or up.
    const FRotator Aim(View.bFirst ? View.Look.Pitch : FMath::Clamp(View.Look.Pitch * 0.3, -14.0, 14.0), View.Look.Yaw, 0.0);
    const FTransform Eye(Aim, View.Eye);
    const FQuat Tilt(FVector::XAxisVector, FMath::DegreesToRadians(Roll));
    const FVector Shift = Offset + Walk + FVector(0.0, Sway.X, Sway.Y);
    FVector Hands[2]; // left, right
    FVector Grip = FVector::UpVector;
    const FVector OldTip = Tip;
    if (!View.bLamp)
    {
        const FVector Middle = Eye.TransformPosition(Shown.Centre + Shift);
        Grip = Eye.TransformVectorNoScale(Tilt.RotateVector(Shown.Tip)).GetSafeNormal();
        const FTransform Rod(FRotationMatrix::MakeFromZX(Grip, Eye.GetUnitAxis(EAxis::X)).ToQuat(), Middle);
        for (int32 I = 0; I < Staff.Num(); ++I) if (Staff[I].IsValid()) Staff[I]->SetWorldTransform(StaffShape[I] * Rod);
        Hands[0] = Middle + Grip * HgGrip;
        Hands[1] = Middle - Grip * HgGrip;
        Tip = Middle + Grip * 88.0;
        Lens = Tip;
    }
    else
    {
        const float Up = View.Stance == EStance::Guard ? 1.0f : 0.0f;
        const FVector Hold = FVector(40.0, 19.0, -44.0 + 8.0 * Up + 9.0 * View.LampOpen) + Shift + FVector(-6.0 * View.LampOpen, -8.0 * View.LampOpen, 0.0);
        const FTransform Body(Eye.GetRotation() * Tilt * FQuat(FRotator(4.0 * View.LampOpen, 0.0, 0.0)), Eye.TransformPosition(Hold));
        for (int32 I = 0; I < Lamp.Num(); ++I) if (Lamp[I].IsValid()) Lamp[I]->SetWorldTransform(LampShape[I] * Body);
        if (Shutter.IsValid())
        {
            // The kit's hinge is at (0, -15.8, 28.2) in Blender's axes; a hundred degrees opens it.
            const FTransform Hinge(FQuat(FVector::XAxisVector, FMath::DegreesToRadians(100.0f * View.LampOpen)), FVector(0.0, 15.8, 28.2));
            Shutter->SetWorldTransform(Hinge * FTransform(FRotator(0.0, -90.0, 0.0)) * Body);
        }
        Hands[1] = Body.TransformPosition(FVector(0.0, 0.0, 33.5));
        Lens = Body.TransformPosition(FVector(18.0, 0.0, 16.0));
        Grip = Body.GetUnitAxis(EAxis::X);
        const FVector Low = FMath::Lerp(FVector(30.0, -17.0, -46.0), FVector(44.0, -6.0, -62.0), static_cast<double>(FMath::Clamp(View.Lay * 1.4f, 0.0f, 1.0f)));
        Hands[0] = Eye.TransformPosition(Low + Shift * 0.6);
        Tip = Lens;
        if (View.bWedgeInHand)
        {
            const FTransform Held(FRotator(Aim.Pitch * 0.3, Aim.Yaw, 0.0), Hands[0] + FVector(0.0, 0.0, -17.0));
            for (int32 I = 0; I < Wedge.Num(); ++I) if (Wedge[I].IsValid()) Wedge[I]->SetWorldTransform(WedgeShape[I] * Held);
        }
        else if (View.bWedgeOnBelt)
        {
            const FTransform Belt(FRotator(80.0, View.Look.Yaw + 90.0, 0.0), FVector(View.Eye.X, View.Eye.Y, View.Eye.Z - 70.0) - FRotator(0.0, View.Look.Yaw, 0.0).Vector() * 16.0);
            for (int32 I = 0; I < Wedge.Num(); ++I) if (Wedge[I].IsValid()) Wedge[I]->SetWorldTransform(WedgeShape[I] * Belt);
        }
    }
    TipVelocity = DeltaSeconds > 0.0001f ? (Tip - OldTip) / DeltaSeconds : FVector::ZeroVector;
    if (Beam.IsValid())
    {
        Beam->SetWorldLocationAndRotation(Lens, Eye.GetRotation());
        Beam->SetIntensity(View.bLamp && bAllVisible ? 60.0f + 5200.0f * View.LampOpen : 0.0f);
    }

    // ---- arms
    const FRotator Flat(0.0, View.Look.Yaw, 0.0);
    const FVector Front = Flat.Vector(), Right = FRotationMatrix(Flat).GetUnitAxis(EAxis::Y);
    const FVector Shoulders = View.bFirst ? Eye.TransformPosition(FVector(-7.0, 0.0, -25.0)) : View.Eye + FVector(0.0, 0.0, -25.0) - Front * 3.0;
    const FVector Across = View.bFirst ? Eye.GetUnitAxis(EAxis::Y) : Right;
    for (int32 S = 0; S < 2; ++S)
    {
        const double Side = S == 0 ? -1.0 : 1.0;
        const FVector Shoulder = Shoulders + Across * (18.5 * Side);
        FVector Elbow;
        const FVector Reach = Hands[S] - Shoulder;
        // Short arms stretch a little rather than let go.
        const float Stretch = FMath::Max(1.0f, static_cast<float>(Reach.Size()) / 58.0f);
        Bend(Shoulder, Hands[S], 30.0f * Stretch, 28.5f * Stretch, FVector(0.0, 0.0, -1.0) + Across * (0.55 * Side), Elbow);
        const FVector Fore = (Hands[S] - Elbow).GetSafeNormal();
        const FVector Wrist = Hands[S] - Fore * 7.0;
        Limb(UpperArm[S].Get(), Shoulder, Elbow, 11.5f, 1.2f);
        Limb(ForeArm[S].Get(), Elbow, Wrist, 8.6f, 1.14f);
        // A white school sleeve, rolled up below the elbow.
        const double Rolled = 11.0;
        Limb(Sleeve[S].Get(), Elbow - Fore * 9.0, Elbow + Fore * (Rolled + 4.0), 11.4f, 1.1f);
        if (Fold[S].IsValid()) Fold[S]->SetWorldTransform(FTransform(FRotationMatrix::MakeFromZ(Fore).ToQuat(), Elbow + Fore * Rolled, FVector(0.104, 0.104, 0.045)));
        if (Deltoid[S].IsValid()) Deltoid[S]->SetWorldTransform(FTransform(Shoulder + (Elbow - Shoulder) * 0.12));
        if (Deltoid[S].IsValid()) Deltoid[S]->SetWorldScale3D(FVector(0.155));
        const FVector Knuckle = View.bLamp ? Across : Grip;
        const FQuat Palm = FRotationMatrix::MakeFromXZ(Fore, Knuckle).ToQuat();
        if (Glove[S].IsValid()) Glove[S]->SetWorldTransform(FTransform(Palm, Hands[S] - Fore * 1.5, FVector(0.115, 0.092, 0.112)));
        if (Thumb[S].IsValid()) Thumb[S]->SetWorldTransform(FTransform(Palm, Hands[S] + Fore * 2.2 + Knuckle * (3.6 * (S == 0 ? 1.0 : -1.0)), FVector(0.072, 0.050, 0.044)));
        if (Cuff[S].IsValid()) Cuff[S]->SetWorldTransform(FTransform(FRotationMatrix::MakeFromZ(Fore).ToQuat(), Wrist - Fore * 0.5, FVector(0.086, 0.086, 0.036)));
    }

    // ---- the rest of the body: drawn in third person, a shadow in first
    const FVector Ground(View.Eye.X, View.Eye.Y, 0.0);
    const float Sink = FMath::Max(0.0f, 158.0f - static_cast<float>(View.Eye.Z)); // kneeling, ducking
    const FVector Go = View.Velocity.GetSafeNormal2D();
    const FVector Lean = Go * (5.0 * Pace);
    const FVector Hip = Ground + FVector(0.0, 0.0, FMath::Max(48.0f, 92.0f - Sink)) - Front * (4.0 + Sink * 0.1);
    const FVector Breast = FVector(View.Eye.X, View.Eye.Y, View.Eye.Z - 38.0) - Front * 4.0 + Lean * 0.4;
    const FQuat Upright(Flat);
    const auto Place = [&Upright](const TWeakObjectPtr<UStaticMeshComponent>& Part, const FVector& At, const FVector& Size) { if (Part.IsValid()) Part->SetWorldTransform(FTransform(Upright, At, Size / 100.0)); };
    const FVector Skull = View.Eye - Front * 5.0 + FVector(0.0, 0.0, 1.0);
    Place(Head, Skull, FVector(19.0, 15.5, 22.0));
    Place(Helmet, Skull + FVector(0.0, 0.0, 4.5) - Front * 1.2, FVector(23.5, 20.5, 21.0));
    Place(HelmetBand, Skull + FVector(0.0, 0.0, 6.5) - Front * 1.2, FVector(23.6, 20.8, 2.6));
    Place(Neck, Skull - FVector(0.0, 0.0, 14.0) - Front * 1.0, FVector(11.0, 10.5, 15.0));
    // The trunk bends from the hips to the chest; the vest lies along it.
    const FQuat Trunk = FRotationMatrix::MakeFromZX((Breast + FVector(0.0, 0.0, 20.0) - Hip).GetSafeNormal(UE_SMALL_NUMBER, FVector::UpVector), Front).ToQuat();
    const auto Along = [&Trunk](const TWeakObjectPtr<UStaticMeshComponent>& Part, const FVector& At, const FVector& Size) { if (Part.IsValid()) Part->SetWorldTransform(FTransform(Trunk, At, Size / 100.0)); };
    const FVector Up = Trunk.GetUpVector();
    Along(Chest, Breast + Up * 7.0, FVector(22.0, 39.0, 30.0));
    Along(Pad, Breast - Up * 5.0, FVector(25.0, 34.5, 34.0));
    Along(VestBand[0], Breast + Up * 5.5, FVector(25.6, 35.1, 2.6));
    Along(VestBand[1], Breast - Up * 15.5, FVector(25.6, 35.1, 2.6));
    Along(Collar, Breast + Up * 19.0, FVector(17.0, 20.0, 10.0));
    Along(Belly, Hip + Up * 10.0, FVector(22.0, 31.5, 34.0));
    Place(Hips, Hip - FVector(0.0, 0.0, 1.0), FVector(23.5, 32.5, 27.0));
    for (int32 S = 0; S < 2; ++S)
    {
        const double Side = S == 0 ? -1.0 : 1.0;
        const float Phase = Beat * 0.5f + (S == 0 ? 0.0f : UE_PI);
        const FVector Rest = Front * (S == 0 ? 15.0 : -14.0) * (1.0 - Pace) + Right * (Side * (12.0 + 4.0 * (1.0 - Pace)));
        const FVector Step = Go * (34.0 * Pace * FMath::Sin(Phase));
        const FVector Foot = Ground + Rest + Step + FVector(0.0, 0.0, 6.0 + 13.0 * Pace * FMath::Max(0.0f, FMath::Cos(Phase)));
        const FVector Socket = Hip + Right * (Side * 9.0) - FVector(0.0, 0.0, 3.0);
        FVector Knee;
        Bend(Socket, Foot, 44.0f, 42.0f, Front + Right * (0.25 * Side), Knee);
        Limb(Thigh[S].Get(), Socket, Knee, 16.0f, 1.16f);
        Limb(Shin[S].Get(), Knee, Foot, 11.5f, 1.14f);
        const FVector Toe = Pace > 0.2f ? Front * 0.4 + Go * 0.6 : Front;
        if (Shoe[S].IsValid()) Shoe[S]->SetWorldTransform(FTransform(FRotationMatrix::MakeFromXZ(Toe.GetSafeNormal(UE_SMALL_NUMBER, Front), FVector::UpVector).ToQuat(), Foot + Front * 5.0 - FVector(0.0, 0.0, 1.5), FVector(0.27, 0.105, 0.09)));
    }
}
} // namespace PWHall
