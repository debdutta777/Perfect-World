#include "PerfectWorldLaneBlocks.h"

#include "Components/InstancedStaticMeshComponent.h"
#include "Components/SceneComponent.h"
#include "Engine/CollisionProfile.h"
#include "Engine/StaticMesh.h"
#include "Engine/World.h"
#include "GameFramework/Actor.h"
#include "Materials/MaterialInstanceDynamic.h"
#include "Materials/MaterialInterface.h"
#include "Math/RotationMatrix.h"
#include "PerfectWorldArt.h"

namespace PWLane
{
namespace
{
struct FLaneColourSpec
{
    const TCHAR* Name;
    FColor Colour;     // sRGB
    ELaneCollision Collision; // who it blocks: walls, road and ground (World), invisible prop and boundary boxes; the rest is decoration
    bool bCastShadow;  // off for thin or tiny detail where a shadow is only noise
};

// Weathered pastels for the walls, darker trims, and a few saturated accents (shutters, awnings, cloth, bunting).
// The order matches ELaneColour.
const FLaneColourSpec ColourTable[] = {
    {TEXT("WallOchre"), FColor(204, 160, 92), ELaneCollision::World, true},
    {TEXT("WallTerracotta"), FColor(176, 98, 72), ELaneCollision::World, true},
    {TEXT("WallTeal"), FColor(96, 148, 146), ELaneCollision::World, true},
    {TEXT("WallCream"), FColor(226, 212, 176), ELaneCollision::World, true},
    {TEXT("WallPink"), FColor(212, 148, 152), ELaneCollision::World, true},
    {TEXT("WallButter"), FColor(224, 196, 112), ELaneCollision::World, true},
    {TEXT("WallSage"), FColor(150, 168, 130), ELaneCollision::World, true},
    {TEXT("WallDustyBlue"), FColor(128, 150, 178), ELaneCollision::World, true},
    {TEXT("TrimLight"), FColor(234, 226, 206), ELaneCollision::None, true},
    {TEXT("TrimDark"), FColor(74, 62, 56), ELaneCollision::None, true},
    {TEXT("Plinth"), FColor(98, 86, 74), ELaneCollision::None, false},
    {TEXT("Stain"), FColor(128, 112, 94), ELaneCollision::None, false},
    {TEXT("ShutterGreen"), FColor(52, 104, 76), ELaneCollision::None, true},
    {TEXT("ShutterSteel"), FColor(122, 136, 144), ELaneCollision::None, true},
    {TEXT("ShutterBlue"), FColor(72, 112, 152), ELaneCollision::None, true},
    {TEXT("ShutterStripe"), FColor(68, 78, 86), ELaneCollision::None, false},
    {TEXT("ShopInterior"), FColor(48, 34, 28), ELaneCollision::None, false},
    {TEXT("WoodLight"), FColor(172, 130, 86), ELaneCollision::None, true},
    {TEXT("DoorWood"), FColor(92, 56, 38), ELaneCollision::None, true},
    {TEXT("GlassDusk"), FColor(84, 104, 128), ELaneCollision::None, false},
    {TEXT("GlassLit"), FColor(255, 200, 108), ELaneCollision::None, false},
    {TEXT("Concrete"), FColor(152, 150, 144), ELaneCollision::None, true},
    {TEXT("Asphalt"), FColor(68, 68, 72), ELaneCollision::World, true},
    {TEXT("Footpath"), FColor(150, 142, 130), ELaneCollision::World, true},
    {TEXT("Ground"), FColor(152, 134, 106), ELaneCollision::World, true},
    {TEXT("Drain"), FColor(38, 36, 36), ELaneCollision::None, false},
    {TEXT("RoadPatch"), FColor(96, 94, 92), ELaneCollision::None, false},
    {TEXT("Rail"), FColor(56, 78, 66), ELaneCollision::None, true},
    {TEXT("TankBlack"), FColor(24, 26, 28), ELaneCollision::None, true},
    {TEXT("TankLid"), FColor(54, 58, 62), ELaneCollision::None, true},
    {TEXT("PotTerracotta"), FColor(178, 98, 66), ELaneCollision::None, true},
    {TEXT("LeafDark"), FColor(46, 94, 52), ELaneCollision::None, true},
    {TEXT("LeafLight"), FColor(100, 146, 64), ELaneCollision::None, true},
    {TEXT("Trunk"), FColor(94, 72, 52), ELaneCollision::None, true},
    {TEXT("WireBlack"), FColor(20, 20, 22), ELaneCollision::None, false},
    {TEXT("AwningRed"), FColor(180, 54, 46), ELaneCollision::None, true},
    {TEXT("AwningBlue"), FColor(54, 94, 152), ELaneCollision::None, true},
    {TEXT("AwningGreen"), FColor(60, 130, 94), ELaneCollision::None, true},
    {TEXT("GoodsYellow"), FColor(238, 198, 54), ELaneCollision::None, false},
    {TEXT("GoodsOrange"), FColor(222, 122, 42), ELaneCollision::None, false},
    {TEXT("GoodsRed"), FColor(192, 52, 42), ELaneCollision::None, false},
    {TEXT("GoodsGreen"), FColor(92, 152, 62), ELaneCollision::None, false},
    {TEXT("SignBlue"), FColor(46, 86, 150), ELaneCollision::None, false},
    {TEXT("SignRed"), FColor(176, 48, 44), ELaneCollision::None, false},
    {TEXT("SignGreen"), FColor(40, 110, 80), ELaneCollision::None, false},
    {TEXT("ClothMagenta"), FColor(192, 52, 112), ELaneCollision::None, false},
    {TEXT("ClothMustard"), FColor(224, 172, 52), ELaneCollision::None, false},
    {TEXT("ClothTeal"), FColor(42, 142, 152), ELaneCollision::None, false},
    {TEXT("TaxiYellow"), FColor(234, 180, 26), ELaneCollision::None, true},
    {TEXT("TaxiGlass"), FColor(30, 40, 48), ELaneCollision::None, false},
    {TEXT("Chrome"), FColor(172, 174, 178), ELaneCollision::None, true},
    {TEXT("AcUnit"), FColor(208, 210, 208), ELaneCollision::None, true},
    {TEXT("PlasterWarm"), FColor(232, 205, 160), ELaneCollision::None, false},
    {TEXT("PlasterPale"), FColor(186, 206, 190), ELaneCollision::None, false},
    {TEXT("TileKitchen"), FColor(230, 222, 186), ELaneCollision::None, false},
    {TEXT("TileWash"), FColor(150, 196, 200), ELaneCollision::None, false},
    {TEXT("FloorOxide"), FColor(160, 70, 56), ELaneCollision::None, false},
    {TEXT("FloorTile"), FColor(200, 196, 186), ELaneCollision::None, false},
    {TEXT("CeilingWhite"), FColor(240, 236, 226), ELaneCollision::None, false},
    {TEXT("PropBlock"), FColor(255, 0, 255), ELaneCollision::Prop, false},
    {TEXT("Barrier"), FColor(255, 0, 255), ELaneCollision::Boundary, false},
};

static_assert(UE_ARRAY_COUNT(ColourTable) == ColourCount, "ColourTable must have one row per ELaneColour");

/** The material of one colour's visible boxes: its real surface when that is installed, otherwise the tinted BasicShapeMaterial. */
UMaterialInterface* LbPaint(ELaneColour Colour, UMaterialInterface* BaseMaterial, AActor& Owner)
{
    const FLinearColor Linear = LaneTint(Colour);
    if (UMaterialInterface* Surface = PWArt::Surface(Colour))
    {
        if (!PWArt::SurfaceTakesBlockColour(Colour))
        {
            return Surface;
        }
        UMaterialInstanceDynamic* Tinted = UMaterialInstanceDynamic::Create(Surface, &Owner);
        Tinted->SetVectorParameterValue(TEXT("Tint"), Linear);
        return Tinted;
    }
    if (BaseMaterial == nullptr)
    {
        return nullptr;
    }
    // BasicShapeMaterial exposes its base colour as the vector parameter "Color". "BaseColor" is set too
    // so a differently named parameter would still pick the colour up; unknown names are ignored.
    UMaterialInstanceDynamic* Paint = UMaterialInstanceDynamic::Create(BaseMaterial, &Owner);
    Paint->SetVectorParameterValue(TEXT("Color"), Linear);
    Paint->SetVectorParameterValue(TEXT("BaseColor"), Linear);
    return Paint;
}

void LbSetCollision(UInstancedStaticMeshComponent& Blocks, ELaneCollision Collision)
{
    switch (Collision)
    {
    case ELaneCollision::None:
        Blocks.SetCollisionEnabled(ECollisionEnabled::NoCollision);
        break;
    case ELaneCollision::Boundary:
        // Invisible fence: blocks the walking player only. Cameras, traces and everything else pass through.
        Blocks.SetCollisionEnabled(ECollisionEnabled::QueryOnly);
        Blocks.SetCollisionObjectType(ECC_WorldStatic);
        Blocks.SetCollisionResponseToAllChannels(ECR_Ignore);
        Blocks.SetCollisionResponseToChannel(ECC_Pawn, ECR_Block);
        break;
    case ELaneCollision::Prop:
        // Invisible collision hugging a visible solid prop: blocks the player, the camera boom and traces.
        Blocks.SetCollisionEnabled(ECollisionEnabled::QueryOnly);
        Blocks.SetCollisionObjectType(ECC_WorldStatic);
        Blocks.SetCollisionResponseToAllChannels(ECR_Ignore);
        Blocks.SetCollisionResponseToChannel(ECC_Pawn, ECR_Block);
        Blocks.SetCollisionResponseToChannel(ECC_Camera, ECR_Block);
        Blocks.SetCollisionResponseToChannel(ECC_Visibility, ECR_Block);
        break;
    case ELaneCollision::World:
        // Walls, ground, road and footpath: block the player, the camera boom and traces. Queries only, nothing simulates.
        Blocks.SetCollisionProfileName(UCollisionProfile::BlockAll_ProfileName);
        Blocks.SetCollisionEnabled(ECollisionEnabled::QueryOnly);
        break;
    }
}

/** One instanced component, set up but not yet registered: the instances go in first, in bulk. */
UInstancedStaticMeshComponent* LbMakeComponent(AActor& Lane, const FString& Name, UStaticMesh& Mesh)
{
    UInstancedStaticMeshComponent* Blocks = NewObject<UInstancedStaticMeshComponent>(&Lane, FName(*Name));
    Blocks->SetStaticMesh(&Mesh);
    Blocks->SetMobility(EComponentMobility::Static);
    Blocks->SetupAttachment(Lane.GetRootComponent());
    Blocks->SetCanEverAffectNavigation(false);
    return Blocks;
}

/** A group replaces its boxes as a whole or not at all. */
bool LbIsUsable(const TArray<PWArt::FPiece>& Group)
{
    return !Group.IsEmpty() && !Group.ContainsByPredicate([](const PWArt::FPiece& Piece) { return !Piece.IsSet(); });
}

/** The cubes of one colour. bHidden: a mesh is drawn instead, and only the collision is wanted. */
void LbAddCubes(AActor& Lane, ELaneColour Colour, UStaticMesh& Cube, UMaterialInterface* BaseMaterial, const TArray<FTransform>& List, bool bHidden)
{
    const FLaneColourSpec& Spec = ColourTable[static_cast<int32>(Colour)];
    const FString Name = FString(TEXT("Lane_")) + Spec.Name + (bHidden ? TEXT("_Kept") : TEXT(""));
    UInstancedStaticMeshComponent* Blocks = LbMakeComponent(Lane, Name, Cube);
    Blocks->SetCastShadow(Spec.bCastShadow && !bHidden);
    LbSetCollision(*Blocks, Spec.Collision);
    if (bHidden || Spec.Collision == ELaneCollision::Prop || Spec.Collision == ELaneCollision::Boundary)
    {
        Blocks->SetVisibility(false);
        Blocks->SetHiddenInGame(true);
    }
    else if (UMaterialInterface* Paint = LbPaint(Colour, BaseMaterial, Lane))
    {
        Blocks->SetMaterial(0, Paint);
    }
    Blocks->AddInstances(List, false, false, false);
    Blocks->RegisterComponent();
}

/** Every use of one mesh piece: decoration only, with the tint of each instance in custom data 0..2 (all zero: the mesh's own colours). */
void LbAddMeshes(AActor& Lane, FName Id, UStaticMesh& Mesh, const TArray<const PWArt::FPiece*>& Pieces)
{
    UInstancedStaticMeshComponent* Meshes =
        LbMakeComponent(Lane, TEXT("Mesh_") + Id.ToString().Replace(TEXT("."), TEXT("_")), Mesh);
    Meshes->SetCollisionEnabled(ECollisionEnabled::NoCollision);
    Meshes->SetNumCustomDataFloats(3);
    TArray<FTransform> List;
    List.Reserve(Pieces.Num());
    for (const PWArt::FPiece* Piece : Pieces)
    {
        List.Add(Piece->At);
    }
    Meshes->AddInstances(List, false, false, false);
    for (int32 I = 0; I < Pieces.Num(); ++I)
    {
        const FLinearColor& Tint = Pieces[I]->Tint;
        if (Tint.R + Tint.G + Tint.B > 0.0f)
        {
            Meshes->SetCustomDataValue(I, 0, Tint.R, false);
            Meshes->SetCustomDataValue(I, 1, Tint.G, false);
            Meshes->SetCustomDataValue(I, 2, Tint.B, false);
        }
    }
    Meshes->RegisterComponent();
}
} // namespace

const TCHAR* LaneColourName(ELaneColour Colour)
{
    return ColourTable[static_cast<int32>(Colour)].Name;
}

FColor LaneColourSrgb(ELaneColour Colour)
{
    return ColourTable[static_cast<int32>(Colour)].Colour;
}

FLinearColor LaneTint(ELaneColour Colour)
{
    return FLinearColor::FromSRGBColor(LaneColourSrgb(Colour));
}

double FLaneScene::FrontAbsY(int32 Side, double X) const
{
    for (const FLaneFront& Front : Fronts[Side > 0 ? 1 : 0])
    {
        if (X >= Front.X0 && X <= Front.X1)
        {
            return Front.AbsY;
        }
    }
    return FootpathOuter;
}

void FLaneBlocks::Push(ELaneColour Colour, const FTransform& Transform)
{
    const int32 Index = static_cast<int32>(Colour);
    const ELaneCollision Collision = ColourTable[Index].Collision;
    const bool bInvisible = Collision == ELaneCollision::Prop || Collision == ELaneCollision::Boundary;
    Instances[Index].Add(Transform);
    Tags[Index].Add(bInvisible ? INDEX_NONE : OpenGroup); // collision that hugs a prop never goes away with the prop's blocks
}

void FLaneBlocks::ReplaceBoxes(TConstArrayView<TPair<ELaneColour, int32>> Boxes, TArray<PWArt::FPiece> Group)
{
    if (Boxes.IsEmpty() || !LbIsUsable(Group))
    {
        return;
    }
    const int32 Index = Groups.Add(MoveTemp(Group));
    for (const TPair<ELaneColour, int32>& Box : Boxes)
    {
        TArray<int32>& Tag = Tags[static_cast<int32>(Box.Key)];
        if (Tag.IsValidIndex(Box.Value))
        {
            Tag[Box.Value] = Index;
        }
    }
}

FLanePieceScope::FLanePieceScope(FLaneBlocks& InBlocks, const PWArt::FPiece& Piece) : Blocks(InBlocks), Outer(InBlocks.OpenGroup)
{
    TArray<PWArt::FPiece> Group;
    Group.Add(Piece);
    Open(MoveTemp(Group), false);
}

FLanePieceScope::FLanePieceScope(FLaneBlocks& InBlocks, TArray<PWArt::FPiece> Group, bool bAgain)
    : Blocks(InBlocks), Outer(InBlocks.OpenGroup)
{
    Open(MoveTemp(Group), bAgain);
}

FLanePieceScope::~FLanePieceScope()
{
    Blocks.OpenGroup = Outer;
}

void FLanePieceScope::Open(TArray<PWArt::FPiece>&& Group, bool bAgain)
{
    if (!LbIsUsable(Group))
    {
        return;
    }
    if (bAgain)
    {
        const int32 Earlier = Blocks.Groups.IndexOfByPredicate([&Group](const TArray<PWArt::FPiece>& Other)
                                                               { return Other[0].Id == Group[0].Id && Other[0].At.Equals(Group[0].At, 0.01); });
        if (Earlier != INDEX_NONE)
        {
            Blocks.OpenGroup = Earlier;
            return;
        }
    }
    Blocks.OpenGroup = Blocks.Groups.Add(MoveTemp(Group));
}

void FLaneBlocks::Box(ELaneColour Colour, const FVector& CornerA, const FVector& CornerB)
{
    const FVector Min(FMath::Min(CornerA.X, CornerB.X), FMath::Min(CornerA.Y, CornerB.Y), FMath::Min(CornerA.Z, CornerB.Z));
    const FVector Max(FMath::Max(CornerA.X, CornerB.X), FMath::Max(CornerA.Y, CornerB.Y), FMath::Max(CornerA.Z, CornerB.Z));
    const FVector Size = Max - Min;
    if (Size.X < 0.5 || Size.Y < 0.5 || Size.Z < 0.5)
    {
        return;
    }
    // The engine cube is 100 cm on a side, centred on its pivot.
    Push(Colour, FTransform(FQuat::Identity, (Min + Max) * 0.5, Size / 100.0));
#if !UE_BUILD_SHIPPING
    if (Colour == ELaneColour::PropBlock || Colour == ELaneColour::Barrier)
    {
        BlockingBoxList.Add(FBox(Min, Max));
    }
#endif
}

void FLaneBlocks::Tilted(ELaneColour Colour, const FVector& Centre, const FVector& Size, const FRotator& Rotation)
{
    Push(Colour, FTransform(Rotation, Centre, Size / 100.0));
}

void FLaneBlocks::Wire(ELaneColour Colour, const FVector& From, const FVector& To, double Thickness)
{
    const FVector Delta = To - From;
    const double Length = Delta.Size();
    if (Length < 1.0)
    {
        return;
    }
    const FRotator Rotation = FRotationMatrix::MakeFromX(Delta).Rotator();
    Push(Colour, FTransform(Rotation, (From + To) * 0.5, FVector(Length / 100.0, Thickness / 100.0, Thickness / 100.0)));
}

void FLaneBlocks::SaggingWire(ELaneColour Colour, const FVector& From, const FVector& To, double Sag, double Thickness, int32 Segments)
{
    FVector Previous = From;
    for (int32 I = 1; I <= Segments; ++I)
    {
        const double T = static_cast<double>(I) / static_cast<double>(Segments);
        FVector Point = From + (To - From) * T;
        Point.Z -= 4.0 * Sag * T * (1.0 - T);
        Wire(Colour, Previous, Point, Thickness);
        Previous = Point;
    }
}

int32 FLaneBlocks::Commit(UWorld& World, UStaticMesh& Cube, UMaterialInterface* BaseMaterial, int32& OutInstances,
                          AActor** OutActor)
{
    OutInstances = 0;
    ArtStats = FLaneArtStats();
    AActor* Lane = World.SpawnActor<AActor>();
    if (OutActor) *OutActor = Lane;
    if (Lane == nullptr)
    {
        return 0;
    }
    USceneComponent* Root = NewObject<USceneComponent>(Lane, TEXT("LaneRoot"));
    Root->SetMobility(EComponentMobility::Static);
    Lane->SetRootComponent(Root);
    Root->RegisterComponent();
    int32 Components = 0;

    // The groups whose every mesh is installed. Half a group would leave a hole, so it is all or nothing.
    TArray<bool> Resolved;
    Resolved.Init(false, Groups.Num());
    for (int32 G = 0; G < Groups.Num(); ++G)
    {
        bool bAll = true;
        for (const PWArt::FPiece& Piece : Groups[G])
        {
            bAll = PWArt::Piece(Piece.Id) != nullptr && bAll; // no short cut: every missing piece is logged once
        }
        Resolved[G] = bAll;
    }
    TArray<int32> Uses; // boxes tagged with each group: a scope that drew nothing (a box thinner than 0.5 cm) places no mesh
    Uses.Init(0, Groups.Num());

    for (int32 Index = 0; Index < ColourCount; ++Index)
    {
        const TArray<FTransform>& List = Instances[Index];
        const TArray<int32>& Tag = Tags[Index];
        OutInstances += List.Num();
        TArray<FTransform> Drawn;
        TArray<FTransform> Kept;
        for (int32 I = 0; I < List.Num(); ++I)
        {
            if (Tag[I] == INDEX_NONE || !Resolved[Tag[I]])
            {
                Drawn.Add(List[I]);
                continue;
            }
            ++Uses[Tag[I]];
            if (ColourTable[Index].Collision == ELaneCollision::World)
            {
                Kept.Add(List[I]);
            }
        }
        const int32 Swapped = List.Num() - Drawn.Num();
        ArtStats.Hidden += Kept.Num();
        ArtStats.Replaced += Swapped - Kept.Num();
        if (!Drawn.IsEmpty())
        {
            LbAddCubes(*Lane, static_cast<ELaneColour>(Index), Cube, BaseMaterial, Drawn, false);
            ++Components;
        }
        if (!Kept.IsEmpty())
        {
            LbAddCubes(*Lane, static_cast<ELaneColour>(Index), Cube, BaseMaterial, Kept, true);
            ++Components;
        }
    }

    TArray<const PWArt::FPiece*> Pieces;
    for (int32 G = 0; G < Groups.Num(); ++G)
    {
        for (const PWArt::FPiece& Piece : Groups[G])
        {
            if (Uses[G] > 0)
            {
                Pieces.Add(&Piece);
            }
        }
    }
    ArtStats.Meshes = Pieces.Num();
    return Components + AddPieceMeshes(*Lane, Pieces);
}

int32 AddPieceMeshes(AActor& Owner, TConstArrayView<const PWArt::FPiece*> Pieces)
{
    TMap<FName, TArray<const PWArt::FPiece*>> ByMesh;
    for (const PWArt::FPiece* Piece : Pieces)
    {
        ByMesh.FindOrAdd(Piece->Id).Add(Piece);
    }
    int32 Components = 0;
    for (const TPair<FName, TArray<const PWArt::FPiece*>>& Row : ByMesh)
    {
        if (UStaticMesh* Mesh = PWArt::Piece(Row.Key))
        {
            LbAddMeshes(Owner, Row.Key, *Mesh, Row.Value);
            ++Components;
        }
    }
    return Components;
}
} // namespace PWLane
