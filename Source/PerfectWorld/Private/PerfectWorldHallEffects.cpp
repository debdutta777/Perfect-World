#include "PerfectWorldHallEffects.h"

#include "Components/AudioComponent.h"
#include "Components/PointLightComponent.h"
#include "Components/StaticMeshComponent.h"
#include "Engine/Texture2D.h"
#include "Engine/World.h"
#include "GameFramework/Actor.h"
#include "Materials/MaterialInstanceDynamic.h"
#include "Misc/App.h"
#include "PerfectWorldHallRigs.h"
#include "Sound/SoundAttenuation.h"
#include "UObject/ConstructorHelpers.h"

namespace
{
constexpr int32 HfSpecks = 190, HfChips = 60, HfMarks = 56, HfLights = 3;
enum EHfTexture : int32 { HfPuff, HfStreak, HfStar, HfRing, HfScuff };

float HfNoise(const int32 X, const int32 Y, const int32 Seed)
{
    uint32 H = static_cast<uint32>(X) * 374761393u + static_cast<uint32>(Y) * 668265263u + static_cast<uint32>(Seed) * 2246822519u;
    H = (H ^ (H >> 13)) * 1274126177u;
    return static_cast<float>((H ^ (H >> 16)) & 0xffffu) / 65535.0f;
}
float HfSmoothNoise(const float X, const float Y, const int32 Seed)
{
    const int32 X0 = FMath::FloorToInt32(X), Y0 = FMath::FloorToInt32(Y);
    const float U = FMath::SmoothStep(0.0f, 1.0f, X - X0), V = FMath::SmoothStep(0.0f, 1.0f, Y - Y0);
    return FMath::Lerp(FMath::Lerp(HfNoise(X0, Y0, Seed), HfNoise(X0 + 1, Y0, Seed), U), FMath::Lerp(HfNoise(X0, Y0 + 1, Seed), HfNoise(X0 + 1, Y0 + 1, Seed), U), V);
}
float HfCloud(const float X, const float Y, const int32 Seed)
{
    return 0.5f * HfSmoothNoise(X, Y, Seed) + 0.3f * HfSmoothNoise(X * 2.1f, Y * 2.1f, Seed + 7) + 0.2f * HfSmoothNoise(X * 4.7f, Y * 4.7f, Seed + 13);
}

/** White with a drawn alpha. U and V run from -1 to 1. */
UTexture2D* HfTexture(const int32 Width, const int32 Height, TFunctionRef<float(float, float)> Alpha)
{
    UTexture2D* Texture = UTexture2D::CreateTransient(Width, Height, PF_B8G8R8A8);
    if (Texture == nullptr || Texture->GetPlatformData() == nullptr || Texture->GetPlatformData()->Mips.IsEmpty())
    {
        return nullptr;
    }
    Texture->SRGB = true;
    Texture->AddressX = TA_Clamp;
    Texture->AddressY = TA_Clamp;
    FColor* Pixels = static_cast<FColor*>(Texture->GetPlatformData()->Mips[0].BulkData.Lock(LOCK_READ_WRITE));
    for (int32 Y = 0; Y < Height; ++Y)
    {
        for (int32 X = 0; X < Width; ++X)
        {
            const float U = (X + 0.5f) / Width * 2.0f - 1.0f, V = (Y + 0.5f) / Height * 2.0f - 1.0f;
            const float A = FMath::Clamp(Alpha(U, V), 0.0f, 1.0f);
            Pixels[Y * Width + X] = FColor(255, 255, 255, static_cast<uint8>(A * 255.0f + 0.5f));
        }
    }
    Texture->GetPlatformData()->Mips[0].BulkData.Unlock();
    Texture->UpdateResource();
    return Texture;
}
} // namespace

UPWHallEffects::UPWHallEffects()
{
    PrimaryComponentTick.bCanEverTick = false;
    // A hard reference, so that the packaged game brings the material along.
    static ConstructorHelpers::FObjectFinder<UMaterialInterface> See(TEXT("/Engine/EngineMaterials/Widget3DPassThrough_Translucent.Widget3DPassThrough_Translucent"));
    SeeThrough = See.Object;
}

void UPWHallEffects::Build()
{
    AActor* Owner = GetOwner();
    if (Owner == nullptr || !FApp::CanEverRender() || !SpeckMeshes.IsEmpty() || SeeThrough == nullptr)
    {
        return;
    }
    Textures.SetNum(5);
    Textures[HfPuff] = HfTexture(128, 128, [](const float U, const float V)
    {
        const float R = FMath::Sqrt(U * U + V * V), Edge = 0.62f + 0.42f * HfCloud(U * 2.6f + 9.0f, V * 2.6f + 4.0f, 3);
        return FMath::Square(FMath::Clamp(1.0f - R / Edge, 0.0f, 1.0f)) * (0.55f + 0.9f * HfCloud(U * 5.0f + 20.0f, V * 5.0f + 20.0f, 11));
    });
    Textures[HfStreak] = HfTexture(64, 16, [](const float U, const float V) { return FMath::Square(1.0f - FMath::Abs(U)) * FMath::Exp(-V * V * 7.0f) * 1.3f; });
    Textures[HfStar] = HfTexture(128, 128, [](const float U, const float V)
    {
        const float R = FMath::Sqrt(U * U + V * V), A = FMath::Atan2(V, U);
        const float Ray = FMath::Pow(FMath::Abs(FMath::Cos(A * 3.5f + 0.6f * HfNoise(static_cast<int32>(A * 2.0f + 8.0f), 3, 5))), 9.0f);
        return FMath::Clamp((1.0f - R / (0.30f + 0.68f * Ray)) * 1.8f, 0.0f, 1.0f) + 0.7f * FMath::Exp(-R * R * 22.0f);
    });
    Textures[HfRing] = HfTexture(256, 256, [](const float U, const float V)
    {
        const float R = FMath::Sqrt(U * U + V * V), Rough = 0.05f * (HfCloud(U * 9.0f + 30.0f, V * 9.0f + 30.0f, 17) - 0.5f);
        const float Band = FMath::Exp(-FMath::Square((R - 0.90f + Rough) / 0.035f)) + 0.35f * FMath::Exp(-FMath::Square((R - 0.80f + Rough) / 0.10f));
        return R > 0.99f ? 0.0f : Band * (0.35f + 0.9f * HfCloud(U * 24.0f + 50.0f, V * 24.0f + 50.0f, 23));
    });
    Textures[HfScuff] = HfTexture(256, 64, [](const float U, const float V)
    {
        const float Lines = HfSmoothNoise(3.0f + U * 1.5f, V * 11.0f + 40.0f, 29);
        const float Ends = FMath::Clamp((1.0f - FMath::Abs(U)) * 4.0f, 0.0f, 1.0f), Sides = FMath::Clamp((1.0f - FMath::Abs(V)) * 2.5f, 0.0f, 1.0f);
        return Ends * Sides * FMath::Clamp(Lines * 1.7f - 0.45f, 0.0f, 1.0f) * (0.5f + 0.8f * HfCloud(U * 30.0f + 70.0f, V * 9.0f + 70.0f, 31));
    });

    const auto Card = [this, Owner](const int32 Texture, TArray<TObjectPtr<UStaticMeshComponent>>& Meshes, TArray<TObjectPtr<UMaterialInstanceDynamic>>& Paints)
    {
        UMaterialInstanceDynamic* Paint = UMaterialInstanceDynamic::Create(SeeThrough, this);
        Paint->SetTextureParameterValue(TEXT("SlateUI"), Textures[Texture]);
        Paint->SetVectorParameterValue(TEXT("TintColorAndOpacity"), FLinearColor(1.0f, 1.0f, 1.0f, 0.0f));
        Paint->SetScalarParameterValue(TEXT("OpacityFromTexture"), 1.0f);
        UStaticMeshComponent* Mesh = PWHall::AddShape(*Owner, PWHall::EShape::Plane, FTransform::Identity, Paint, nullptr, false);
        Mesh->SetVisibility(false);
        Mesh->SetAffectDistanceFieldLighting(false);
        Mesh->SetAffectDynamicIndirectLighting(false);
        Mesh->SetReceivesDecals(false);
        Meshes.Add(Mesh);
        Paints.Add(Paint);
    };
    Specks.SetNum(HfSpecks);
    for (int32 I = 0; I < HfSpecks; ++I) Card(HfPuff, SpeckMeshes, SpeckPaints);
    Marks.SetNum(HfMarks);
    for (int32 I = 0; I < HfMarks; ++I) Card(HfScuff, MarkMeshes, MarkPaints);
    ChipStates.SetNum(HfChips);
    UMaterialInterface* Slate = PWHall::Painted(*Owner, FColor(66, 74, 82));
    UMaterialInterface* Chalk = PWHall::Painted(*Owner, FColor(226, 224, 214));
    for (int32 I = 0; I < HfChips; ++I)
    {
        UStaticMeshComponent* Mesh = PWHall::AddShape(*Owner, PWHall::EShape::Box, FTransform::Identity, I % 3 == 0 ? Chalk : Slate, nullptr, false);
        Mesh->SetVisibility(false);
        ChipMeshes.Add(Mesh);
    }
    for (int32 I = 0; I < HfLights; ++I)
    {
        UPointLightComponent* Light = NewObject<UPointLightComponent>(Owner);
        Light->SetMobility(EComponentMobility::Movable);
        Light->SetupAttachment(Owner->GetRootComponent());
        Light->SetIntensityUnits(ELightUnits::Candelas);
        Light->SetAttenuationRadius(420.0f);
        Light->SetCastShadows(false);
        Light->SetVisibility(false);
        Light->RegisterComponent();
        Lights.Add(Light);
        LightStates.Add(FVector2f(0.0f, 1.0f));
        LightPower.Add(0.0f);
    }
    Room = NewObject<USoundAttenuation>(this);
    Room->Attenuation.bAttenuate = true;
    Room->Attenuation.bSpatialize = true;
    Room->Attenuation.AttenuationShapeExtents = FVector(260.0);
    Room->Attenuation.FalloffDistance = 1800.0f;
}

UPWHallEffects::FSpeck& UPWHallEffects::NextSpeck()
{
    FSpeck& Speck = Specks[SpeckAt];
    SpeckAt = (SpeckAt + 1) % Specks.Num();
    Speck = FSpeck();
    return Speck;
}

UStaticMeshComponent* UPWHallEffects::NextMark(FMark*& Out)
{
    UStaticMeshComponent* Mesh = MarkMeshes[MarkAt];
    Out = &Marks[MarkAt];
    *Out = FMark();
    MarkAt = (MarkAt + 1) % Marks.Num();
    return Mesh;
}

void UPWHallEffects::Dust(const FVector& At, const FVector& Drift, const int32 Count, const float Spread, const float SizeCm, const float Seconds, const float Strength)
{
    for (int32 I = 0; I < Count && !Specks.IsEmpty(); ++I)
    {
        FSpeck& Speck = NextSpeck();
        Speck.At = At + FVector(FMath::FRandRange(-Spread, Spread), FMath::FRandRange(-Spread, Spread), FMath::FRandRange(-0.3f, 0.5f) * Spread);
        Speck.At.Z = FMath::Max(Speck.At.Z, 4.0);
        Speck.Speed = Drift * FMath::FRandRange(0.4f, 1.1f) + FMath::VRand() * Spread * 1.4f + FVector(0.0, 0.0, FMath::FRandRange(4.0f, 22.0f));
        Speck.Life = Seconds * FMath::FRandRange(0.65f, 1.2f);
        Speck.Size = SizeCm * FMath::FRandRange(0.55f, 1.0f);
        Speck.Grow = SizeCm * FMath::FRandRange(0.9f, 1.8f) / FMath::Max(Speck.Life, 0.1f);
        Speck.Drag = 2.6f;
        Speck.Fall = 14.0f;
        Speck.Roll = FMath::FRandRange(0.0f, 360.0f);
        Speck.Turn = FMath::FRandRange(-40.0f, 40.0f);
        Speck.Alpha = FMath::Clamp(0.42f * Strength, 0.0f, 1.0f);
        Speck.Nits = RoomNits;
        Speck.Colour = FLinearColor(1.0f, 0.985f, 0.94f);
    }
}

void UPWHallEffects::Sparks(const FVector& At, const FVector& Along, const int32 Count)
{
    for (int32 I = 0; I < Count && !Specks.IsEmpty(); ++I)
    {
        FSpeck& Speck = NextSpeck();
        Speck.Look = ELook::Streak;
        Speck.At = At;
        Speck.Speed = (Along.GetSafeNormal() + FMath::VRand() * 0.9f + FVector(0.0, 0.0, 0.35)).GetSafeNormal() * FMath::FRandRange(160.0f, 620.0f);
        Speck.Life = FMath::FRandRange(0.16f, 0.48f);
        Speck.Size = FMath::FRandRange(0.7f, 1.5f);
        Speck.Drag = 1.6f;
        Speck.Fall = 620.0f;
        Speck.Nits = RoomNits * 60.0f;
        Speck.Colour = FLinearColor(1.0f, FMath::FRandRange(0.42f, 0.66f), 0.16f);
    }
}

void UPWHallEffects::Chips(const FVector& At, const FVector& Along, const int32 Count, const bool bChalk)
{
    for (int32 I = 0, Tries = 0; I < Count && Tries < Count * 4 && !ChipStates.IsEmpty(); ++Tries)
    {
        const int32 Index = ChipAt;
        ChipAt = (ChipAt + 1) % ChipStates.Num();
        if (bChalk != (Index % 3 == 0) && (bChalk || I % 3 != 0))
        {
            continue;
        }
        ++I;
        FChip& Chip = ChipStates[Index];
        Chip.At = At;
        Chip.Speed = (Along.GetSafeNormal() * 0.8f + FMath::VRand() + FVector(0.0, 0.0, 0.7)) * FMath::FRandRange(90.0f, 260.0f);
        Chip.Axis = FMath::VRand();
        Chip.Spin = FMath::FRandRange(6.0f, 22.0f);
        Chip.Age = 0.0f;
        Chip.Life = FMath::FRandRange(1.2f, 2.6f);
        Chip.Size = FVector(FMath::FRandRange(1.2f, 4.2f), FMath::FRandRange(1.0f, 3.0f), FMath::FRandRange(0.4f, 1.2f)) / 100.0;
        ChipMeshes[Index]->SetVisibility(true);
    }
}

void UPWHallEffects::Impact(const FVector& At, const FVector& Along, const float Strength, const bool bMetal)
{
    if (Specks.IsEmpty())
    {
        return;
    }
    FSpeck& Star = NextSpeck();
    Star.Look = ELook::Star;
    Star.At = At;
    Star.Speed = FVector::ZeroVector;
    Star.Life = 0.13f + 0.05f * Strength;
    // Near the eye a star is drawn smaller: it marks the blow, it must not hide what comes next.
    const float Near = FMath::Clamp(static_cast<float>(FVector::Dist(At, LastEye)) / 260.0f, 0.22f, 1.0f);
    Star.Size = (34.0f + 42.0f * Strength) * Near;
    Star.Grow = 190.0f * Near;
    Star.Roll = FMath::FRandRange(0.0f, 360.0f);
    Star.Alpha = 0.95f;
    Star.Nits = RoomNits * 5.0f;
    Star.Colour = bMetal ? FLinearColor(1.0f, 0.72f, 0.36f) : FLinearColor(1.0f, 0.96f, 0.86f);
    Dust(At, Along.GetSafeNormal() * 130.0f, 5 + static_cast<int32>(8.0f * Strength), 12.0f, 26.0f + 16.0f * Strength, 0.9f, 1.2f);
    Chips(At, Along, 4 + static_cast<int32>(8.0f * Strength));
    if (bMetal)
    {
        Sparks(At, Along, 8 + static_cast<int32>(14.0f * Strength));
        Flash(At, 14.0f * Strength + 6.0f, FLinearColor(1.0f, 0.7f, 0.4f), 0.12f);
    }
}

void UPWHallEffects::Ring(const FVector& At, const float FromCm, const float RadiusCm, const float Seconds, const float Strength)
{
    if (Marks.IsEmpty())
    {
        return;
    }
    FMark* Mark = nullptr;
    const int32 Index = MarkAt;
    UStaticMeshComponent* Mesh = NextMark(Mark);
    Mark->bRing = true;
    Mark->Life = Seconds;
    Mark->From = FromCm;
    Mark->To = RadiusCm;
    Mark->Alpha = Strength;
    MarkPaints[Index]->SetTextureParameterValue(TEXT("SlateUI"), Textures[HfRing]);
    Mesh->SetWorldTransform(FTransform(FRotator(0.0, FMath::FRandRange(0.0f, 360.0f), 0.0), FVector(At.X, At.Y, 1.4), FVector(FromCm / 45.0f, FromCm / 45.0f, 1.0)));
    Mesh->SetVisibility(true);
}

void UPWHallEffects::Scuff(const FVector& At, const float Yaw, const float LengthCm, const float WidthCm, const float Seconds, const float Strength)
{
    if (Marks.IsEmpty())
    {
        return;
    }
    FMark* Mark = nullptr;
    const int32 Index = MarkAt;
    UStaticMeshComponent* Mesh = NextMark(Mark);
    Mark->Life = Seconds;
    Mark->Alpha = Strength;
    MarkPaints[Index]->SetTextureParameterValue(TEXT("SlateUI"), Textures[HfScuff]);
    Mesh->SetWorldTransform(FTransform(FRotator(0.0, Yaw, 0.0), FVector(At.X, At.Y, 0.5 + 0.012 * Index), FVector(LengthCm, WidthCm, 100.0) / 100.0));
    Mesh->SetVisibility(true);
}

void UPWHallEffects::Flash(const FVector& At, const float Candela, const FLinearColor& Colour, const float Seconds)
{
    if (Lights.IsEmpty())
    {
        return;
    }
    UPointLightComponent* Light = Lights[LightAt];
    LightStates[LightAt] = FVector2f(Seconds, Seconds);
    LightPower[LightAt] = Candela;
    LightAt = (LightAt + 1) % Lights.Num();
    Light->SetWorldLocation(At);
    Light->SetLightColor(Colour);
    Light->SetIntensity(Candela);
    Light->SetVisibility(true);
}

void UPWHallEffects::Advance(const float DeltaSeconds, const FVector& Eye)
{
    LastEye = Eye;
    for (int32 I = Playing.Num() - 1; I >= 0; --I)
    {
        Playing[I].Left -= DeltaSeconds;
        if (Playing[I].Left <= 0.0f)
        {
            if (UAudioComponent* Voice = Playing[I].Voice.Get())
            {
                Voice->Stop();
            }
            Playing.RemoveAtSwap(I);
        }
    }
    for (int32 I = 0; I < Specks.Num(); ++I)
    {
        FSpeck& Speck = Specks[I];
        UStaticMeshComponent* Mesh = SpeckMeshes[I];
        if (Speck.Life <= 0.0f)
        {
            continue;
        }
        const bool bNew = Speck.Age <= 0.0f;
        Speck.Age += DeltaSeconds;
        if (Speck.Age >= Speck.Life)
        {
            Speck.Life = 0.0f;
            Mesh->SetVisibility(false);
            continue;
        }
        Speck.Speed *= FMath::Exp(-Speck.Drag * DeltaSeconds);
        Speck.Speed.Z -= Speck.Fall * DeltaSeconds;
        Speck.At += Speck.Speed * DeltaSeconds;
        if (Speck.At.Z < 2.0)
        {
            Speck.At.Z = 2.0;
            Speck.Speed.Z = Speck.Look == ELook::Streak ? -Speck.Speed.Z * 0.4 : 0.0;
        }
        Speck.Size += Speck.Grow * DeltaSeconds;
        Speck.Roll += Speck.Turn * DeltaSeconds;
        const float Share = Speck.Age / Speck.Life;
        const FVector ToEye = (Eye - Speck.At).GetSafeNormal(UE_SMALL_NUMBER, FVector::UpVector);
        FMatrix Basis;
        FVector Scale(Speck.Size / 100.0f);
        if (Speck.Look == ELook::Streak)
        {
            const FVector Along = Speck.Speed.GetSafeNormal(UE_SMALL_NUMBER, FVector::ForwardVector);
            Basis = FRotationMatrix::MakeFromXZ(Along, ToEye);
            Scale = FVector(FMath::Max(2.0, Speck.Speed.Size() * 0.016), Speck.Size, 100.0) / 100.0;
        }
        else
        {
            Basis = FRotationMatrix::MakeFromZX(ToEye, FVector::UpVector);
        }
        const FQuat Facing = FQuat(ToEye, Speck.Look == ELook::Streak ? 0.0f : FMath::DegreesToRadians(Speck.Roll)) * Basis.ToQuat();
        Mesh->SetWorldTransform(FTransform(Facing, Speck.At, Scale));
        float Alpha = Speck.Alpha;
        if (Speck.Look == ELook::Puff)
        {
            Alpha *= FMath::Clamp(Speck.Age / 0.05f, 0.0f, 1.0f) * FMath::Square(1.0f - Share);
            Alpha *= static_cast<float>(FMath::Clamp((FVector::Dist(Eye, Speck.At) - 30.0) / 90.0, 0.0, 1.0)); // never a white wall before the eyes
        }
        else
        {
            Alpha *= 1.0f - Share * Share;
            if (Speck.Look == ELook::Streak) Alpha *= static_cast<float>(FMath::Clamp((FVector::Dist(Eye, Speck.At) - 25.0) / 60.0, 0.0, 1.0));
        }
        FLinearColor Tint = Speck.Colour * Speck.Nits;
        Tint.A = Alpha;
        SpeckPaints[I]->SetVectorParameterValue(TEXT("TintColorAndOpacity"), Tint);
        if (bNew)
        {
            const int32 Texture = Speck.Look == ELook::Puff ? HfPuff : Speck.Look == ELook::Streak ? HfStreak : HfStar;
            SpeckPaints[I]->SetTextureParameterValue(TEXT("SlateUI"), Textures[Texture]);
            Mesh->SetVisibility(true);
        }
    }
    for (int32 I = 0; I < ChipStates.Num(); ++I)
    {
        FChip& Chip = ChipStates[I];
        if (Chip.Life <= 0.0f)
        {
            continue;
        }
        Chip.Age += DeltaSeconds;
        if (Chip.Age >= Chip.Life)
        {
            Chip.Life = 0.0f;
            ChipMeshes[I]->SetVisibility(false);
            continue;
        }
        Chip.Speed.Z -= 980.0 * DeltaSeconds;
        Chip.At += Chip.Speed * DeltaSeconds;
        if (Chip.At.Z < 0.6)
        {
            Chip.At.Z = 0.6;
            Chip.Speed = FVector(Chip.Speed.X * 0.5, Chip.Speed.Y * 0.5, FMath::Abs(Chip.Speed.Z) < 50.0 ? 0.0 : -Chip.Speed.Z * 0.35);
            Chip.Spin *= 0.4f;
        }
        const FQuat Turn(Chip.Axis, Chip.Age * Chip.Spin);
        const float Shrink = FMath::Clamp((Chip.Life - Chip.Age) / 0.3f, 0.0f, 1.0f);
        ChipMeshes[I]->SetWorldTransform(FTransform(Turn, Chip.At, Chip.Size * Shrink));
    }
    for (int32 I = 0; I < Marks.Num(); ++I)
    {
        FMark& Mark = Marks[I];
        if (Mark.Life <= 0.0f)
        {
            continue;
        }
        const bool bNew = Mark.Age <= 0.0f;
        Mark.Age += DeltaSeconds;
        if (Mark.Age >= Mark.Life)
        {
            Mark.Life = 0.0f;
            MarkMeshes[I]->SetVisibility(false);
            continue;
        }
        const float Share = Mark.Age / Mark.Life;
        if (Mark.bRing)
        {
            const float Radius = FMath::Lerp(Mark.From, Mark.To, 1.0f - FMath::Square(1.0f - Share));
            MarkMeshes[I]->SetWorldScale3D(FVector(Radius / 45.0f, Radius / 45.0f, 1.0f)); // the band lies at nine tenths of the card
        }
        if (Mark.bRing || bNew || Share > 0.7f)
        {
            FLinearColor Tint = FLinearColor(1.0f, 0.985f, 0.94f) * RoomNits * (Mark.bRing ? 1.5f : 0.9f);
            Tint.A = Mark.Alpha * (Mark.bRing ? FMath::Min(1.0f, (1.0f - Share) * 3.0f) : FMath::Clamp((1.0f - Share) / 0.3f, 0.0f, 1.0f));
            MarkPaints[I]->SetVectorParameterValue(TEXT("TintColorAndOpacity"), Tint);
        }
    }
    for (int32 I = 0; I < Lights.Num(); ++I)
    {
        if (LightStates[I].X > 0.0f)
        {
            LightStates[I].X -= DeltaSeconds;
            Lights[I]->SetIntensity(LightPower[I] * FMath::Square(FMath::Max(0.0f, LightStates[I].X) / LightStates[I].Y));
            Lights[I]->SetVisibility(LightStates[I].X > 0.0f);
        }
    }
}

void UPWHallEffects::Clear()
{
    for (int32 I = 0; I < Specks.Num(); ++I) { Specks[I].Life = 0.0f; SpeckMeshes[I]->SetVisibility(false); }
    for (int32 I = 0; I < ChipStates.Num(); ++I) { ChipStates[I].Life = 0.0f; ChipMeshes[I]->SetVisibility(false); }
    for (int32 I = 0; I < Marks.Num(); ++I) { Marks[I].Life = 0.0f; MarkMeshes[I]->SetVisibility(false); }
}

int32 UPWHallEffects::LiveCount() const
{
    int32 Count = 0;
    for (const FSpeck& Speck : Specks) Count += Speck.Life > 0.0f;
    for (const FChip& Chip : ChipStates) Count += Chip.Life > 0.0f;
    return Count;
}
