#include "PerfectWorldAwakeningBlocks.h"

#include "Components/InstancedStaticMeshComponent.h"
#include "Components/SceneComponent.h"
#include "Engine/CollisionProfile.h"
#include "Engine/StaticMesh.h"
#include "Engine/World.h"
#include "GameFramework/Actor.h"
#include "Materials/MaterialInstanceDynamic.h"
#include "Materials/MaterialInterface.h"
#include "PerfectWorldArt.h"

namespace PWAwakening
{
const FName AwBlocksActorTag(TEXT("awakening.floor.blocks"));

UMaterialInstanceDynamic* AwMakePaint(UMaterialInterface* Base, UObject* Outer, const EAwColour Colour)
{
    if (Base == nullptr)
    {
        return nullptr;
    }
    // BasicShapeMaterial exposes its base colour as the vector parameter "Color"; "BaseColor" is set too (unknown names are ignored).
    UMaterialInstanceDynamic* Paint = UMaterialInstanceDynamic::Create(Base, Outer);
    const FLinearColor Linear = FLinearColor::FromSRGBColor(AwColourSrgb(Colour));
    Paint->SetVectorParameterValue(TEXT("Color"), Linear);
    Paint->SetVectorParameterValue(TEXT("BaseColor"), Linear);
    return Paint;
}

FAwCommitResult AwCommitParts(UWorld& World, const TArray<FAwPart>& Parts, UStaticMesh& Cube, UMaterialInterface* BaseMaterial)
{
    FAwCommitResult Result;
    // The groups of parts whose every mesh is installed are drawn by the meshes; a solid part keeps its cube, hidden, as collision.
    const TArray<FAwArtGroup> Groups = AwDressParts(Parts);
    TArray<const PWArt::FPiece*> Pieces;
    TArray<bool> Swapped;
    Swapped.Init(false, Parts.Num());
    for (const FAwArtGroup& Group : Groups)
    {
        bool bAll = true;
        for (const PWArt::FPiece& Piece : Group.Pieces)
        {
            bAll = PWArt::Piece(Piece.Id) != nullptr && bAll;
        }
        if (!bAll)
        {
            continue;
        }
        for (const PWArt::FPiece& Piece : Group.Pieces)
        {
            Pieces.Add(&Piece);
        }
        for (const int32 I : Group.Parts)
        {
            Swapped[I] = true;
        }
    }
    TArray<FTransform> Lists[2][AwRoleCount][AwColourCount]; // [1]: collision only
    for (int32 I = 0; I < Parts.Num(); ++I)
    {
        const FAwPart& Part = Parts[I];
        ++Result.Instances;
        if (Swapped[I] && Part.Role == EAwRole::Visual)
        {
            continue;
        }
        const FVector Size = Part.Box.GetSize();
        // The engine cube is 100 cm on a side, centred on its pivot.
        Lists[Swapped[I] ? 1 : 0][static_cast<int32>(Part.Role)][static_cast<int32>(Part.Colour)].Add(
            FTransform(FQuat::Identity, Part.Box.GetCenter(), Size / 100.0));
    }
    AActor* Blocks = World.SpawnActor<AActor>();
    if (Blocks == nullptr)
    {
        Result.Instances = 0;
        return Result;
    }
    Blocks->Tags.AddUnique(AwBlocksActorTag);
    USceneComponent* Root = NewObject<USceneComponent>(Blocks, TEXT("AwRoot"));
    Root->SetMobility(EComponentMobility::Static);
    Blocks->SetRootComponent(Root);
    Root->RegisterComponent();

    for (int32 Hidden = 0; Hidden < 2; ++Hidden)
    {
        for (int32 Role = 0; Role < AwRoleCount; ++Role)
        {
            for (int32 Colour = 0; Colour < AwColourCount; ++Colour)
            {
                const TArray<FTransform>& List = Lists[Hidden][Role][Colour];
                if (List.IsEmpty())
                {
                    continue;
                }
                UInstancedStaticMeshComponent* Component =
                    NewObject<UInstancedStaticMeshComponent>(Blocks, FName(*FString::Printf(TEXT("AwBlocks_%d_%d%s"), Role, Colour, Hidden != 0 ? TEXT("_Kept") : TEXT(""))));
                Component->SetStaticMesh(&Cube);
                Component->SetMobility(EComponentMobility::Static);
                Component->SetupAttachment(Root);
                Component->SetCanEverAffectNavigation(false);
                const EAwRole BlockRole = static_cast<EAwRole>(Role);
                Component->SetCastShadow(Hidden == 0 && BlockRole != EAwRole::Prop && Colour != static_cast<int32>(EAwColour::GridLine));
                switch (BlockRole)
                {
                case EAwRole::Visual:
                    Component->SetCollisionEnabled(ECollisionEnabled::NoCollision);
                    break;
                case EAwRole::Solid:
                    Component->SetCollisionProfileName(UCollisionProfile::BlockAll_ProfileName);
                    Component->SetCollisionEnabled(ECollisionEnabled::QueryOnly);
                    break;
                case EAwRole::Prop:
                    Component->SetCollisionEnabled(ECollisionEnabled::QueryOnly);
                    Component->SetCollisionObjectType(ECC_WorldStatic);
                    Component->SetCollisionResponseToAllChannels(ECR_Ignore);
                    Component->SetCollisionResponseToChannel(ECC_Pawn, ECR_Block);
                    Component->SetCollisionResponseToChannel(ECC_Camera, ECR_Block);
                    Component->SetCollisionResponseToChannel(ECC_Visibility, ECR_Block);
                    break;
                }
                if (Hidden != 0 || BlockRole == EAwRole::Prop)
                {
                    Component->SetVisibility(false);
                    Component->SetHiddenInGame(true);
                }
                else if (UMaterialInstanceDynamic* Paint = AwMakePaint(BaseMaterial, Blocks, static_cast<EAwColour>(Colour)))
                {
                    Component->SetMaterial(0, Paint);
                }
                Component->AddInstances(List, false, false, false);
                Component->RegisterComponent();
                ++Result.Components;
            }
        }
    }
    Result.Components += PWLane::AddPieceMeshes(*Blocks, Pieces);
    Result.Actor = Blocks;
    return Result;
}
} // namespace PWAwakening
