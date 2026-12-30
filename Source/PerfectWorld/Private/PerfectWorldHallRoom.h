#pragma once

#include "CoreMinimal.h"

class AActor;
class UMaterialInstanceDynamic;
class UMaterialInterface;
class UPrimitiveComponent;
class URectLightComponent;
class UDirectionalLightComponent;
class UStaticMeshComponent;
class UTextRenderComponent;

namespace PWHall
{
/** The walls of the yard in cm: the rules keep a body's middle 7000 and 4500 mm from the centre, and a body is 340 mm wide. */
constexpr double RoomHalfX = 734.0, RoomHalfY = 484.0, RoomHeight = 470.0;

/** /Game/PW/Surfaces/MI_<Id>, or null when it is not installed or the art is switched off. */
UMaterialInterface* NamedSurface(const TCHAR* Id);
/** The same, or a plain colour. */
UMaterialInterface* SurfaceOr(AActor& Owner, const TCHAR* Id, const FColor& Colour);
/** A flat glow of so many nits, with no light of its own; null when the engine's material is missing. */
UMaterialInstanceDynamic* Glow(AActor& Owner, const FLinearColor& Nits, UObject* Texture = nullptr);

/** The practice hall: walls, floor, windows, the far door, the rack, the record board, lamps, daylight and the camera's exposure. */
class FHallRoom
{
public:
    void Build(AActor& Owner);
    /** 0 shut, 1 open. It eases there by itself. */
    void SetDoor(bool bOpen) { bDoorOpen = bOpen; }
    /** Which tool hangs in the rack: the one that is not in the hand. */
    void SetRack(bool bBambooInRack, bool bLampInRack);
    void SetScoreText(const FString& Lines);
    void Update(float DeltaSeconds, bool bReducedMotion);
    /** Turns the fill light, which falls on the mock-ups alone, with the view: dark slate keeps its shape from every side. */
    void AimFill(float ViewYaw);
    bool IsBuilt() const { return bBuilt; }
    int32 KitPieces() const { return Pieces; }

private:
    UStaticMeshComponent* Put(AActor& Owner, const TCHAR* Piece, const FTransform& Where);
    UStaticMeshComponent* Slab(AActor& Owner, const FVector& Min, const FVector& Max, UMaterialInterface* Material);
    UTextRenderComponent* Chalk(AActor& Owner, const FString& Text, const FVector& At, float Yaw, float Size, const FColor& Colour, bool bCentre);
    void Lights(AActor& Owner);

    TArray<TWeakObjectPtr<UStaticMeshComponent>> BambooInRack, LampInRack, Fans;
    TWeakObjectPtr<UStaticMeshComponent> Leaf;
    TWeakObjectPtr<UPrimitiveComponent> WayOutDark, WayOutLit;
    TWeakObjectPtr<URectLightComponent> DoorLight;
    TWeakObjectPtr<UDirectionalLightComponent> Fill;
    TWeakObjectPtr<UTextRenderComponent> Score;
    TArray<TWeakObjectPtr<UStaticMeshComponent>> Strips;
    FTransform LeafShut;
    float Door = 0.0f, Clock = 0.0f, StripMove = 0.0f;
    bool bDoorOpen = false, bBuilt = false;
    int32 Pieces = 0;
};
} // namespace PWHall
