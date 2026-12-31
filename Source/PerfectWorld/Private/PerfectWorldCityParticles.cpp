#include "PerfectWorldCityParticles.h"

#include "Components/StaticMeshComponent.h"
#include "Engine/StaticMesh.h"
#include "GameFramework/Actor.h"
#include "Materials/MaterialInstanceDynamic.h"
#include "Misc/PackageName.h"
#include "PerfectWorldArt.h"
#include "StaticMeshResources.h"

namespace PWCityFx
{
namespace
{
const FEmitterRow CpRows[] = {
    {TEXT("Rain"), 4000, 1.0e9, true, false, FVector(900.0, 900.0, 600.0)},
    {TEXT("Splash"), 700, 1.0e9, true, false, FVector(700.0, 700.0, 60.0)},
    {TEXT("Leaf"), 260, 1.0e9, true, true, FVector(1100.0, 1100.0, 500.0)},
    {TEXT("Dust"), 500, 1.0e9, true, true, FVector(400.0, 400.0, 250.0)},
    {TEXT("Mist"), 48, 26000.0, false, false, FVector(9000.0, 9000.0, 500.0)},
    {TEXT("Steam"), 22, 4000.0, false, false, FVector(80.0, 80.0, 220.0)},
    {TEXT("Mote"), 400, 60000.0, false, true, FVector(1200.0, 1200.0, 7000.0)},
};
static_assert(UE_ARRAY_COUNT(CpRows) == EmitterKinds, "one row for each emitter");

/** Fixed numbers 0..1 for quad I. */
float CpSeed(const uint32 I, const uint32 Which)
{
    uint32 H = (I + 1u) * 0x9E3779B1u ^ (Which + 1u) * 0x85EBCA77u;
    H ^= H >> 15;
    H *= 0x7FEB352Du;
    H ^= H >> 13;
    H *= 0x846CA68Bu;
    H ^= H >> 16;
    return static_cast<float>(H >> 8) / 16777216.0f;
}

/** All corners lie in the middle; the material moves them. UV0 is the corner, UV1 to UV3 are the quad's own numbers and its rank 0..1. */
TUniquePtr<FStaticMeshRenderData> CpQuads(const int32 Quads, const FVector& HalfBox)
{
    TUniquePtr<FStaticMeshRenderData> Data = MakeUnique<FStaticMeshRenderData>();
    Data->AllocateLODResources(1);
    FStaticMeshLODResources& Lod = Data->LODResources[0];
    FStaticMeshVertexBuffer& Attributes = Lod.VertexBuffers.StaticMeshVertexBuffer;
    const uint32 Count = static_cast<uint32>(Quads) * 4;
    Lod.VertexBuffers.PositionVertexBuffer.Init(Count, false);
    Attributes.SetUseFullPrecisionUVs(true);
    Attributes.Init(Count, 4, false);
    TArray<uint32> Indices;
    Indices.Reserve(Quads * 6);
    for (uint32 Quad = 0; Quad < static_cast<uint32>(Quads); ++Quad)
    {
        for (uint32 Corner = 0; Corner < 4; ++Corner)
        {
            const uint32 At = Quad * 4 + Corner;
            Lod.VertexBuffers.PositionVertexBuffer.VertexPosition(At) = FVector3f::ZeroVector;
            Attributes.SetVertexTangents(At, FVector3f(1.0f, 0.0f, 0.0f), FVector3f(0.0f, 1.0f, 0.0f), FVector3f(0.0f, 0.0f, 1.0f));
            Attributes.SetVertexUV(At, 0, FVector2f((Corner == 1 || Corner == 2) ? 1.0f : 0.0f, Corner >= 2 ? 1.0f : 0.0f));
            Attributes.SetVertexUV(At, 1, FVector2f(CpSeed(Quad, 0), CpSeed(Quad, 1)));
            Attributes.SetVertexUV(At, 2, FVector2f(CpSeed(Quad, 2), CpSeed(Quad, 3)));
            Attributes.SetVertexUV(At, 3, FVector2f((static_cast<float>(Quad) + 0.5f) / static_cast<float>(Quads), CpSeed(Quad, 4)));
        }
        const uint32 First = Quad * 4;
        Indices.Append({First, First + 1, First + 2, First, First + 2, First + 3});
    }
    Lod.IndexBuffer.SetIndices(Indices, Count > MAX_uint16 ? EIndexBufferStride::Force32Bit : EIndexBufferStride::Force16Bit);
    FStaticMeshSection& Section = Lod.Sections.AddDefaulted_GetRef();
    Section.MaterialIndex = 0;
    Section.FirstIndex = 0;
    Section.NumTriangles = static_cast<uint32>(Quads) * 2;
    Section.MinVertexIndex = 0;
    Section.MaxVertexIndex = Count - 1;
    Section.bCastShadow = false;
    Data->Bounds = FBoxSphereBounds(FBox(-HalfBox, HalfBox));
    Data->ScreenSize[0].Default = 1.0f;
    return Data;
}
} // namespace

const FEmitterRow& RowOf(const EEmitter Kind)
{
    return CpRows[static_cast<int32>(Kind)];
}

FParticles::FParticles()
{
    for (int32 Kind = 0; Kind < EmitterKinds; ++Kind)
    {
        const FString Name = FString(TEXT("M_PW_Fx")) + CpRows[Kind].Name;
        const FString Package = TEXT("/Game/PW/Fx/") + Name;
        if (PWArt::Enabled() && FPackageName::DoesPackageExist(Package))
        {
            Paints[Kind] = TStrongObjectPtr<UMaterialInterface>(LoadObject<UMaterialInterface>(nullptr, *(Package + TEXT(".") + Name), nullptr, LOAD_NoWarn | LOAD_Quiet));
        }
    }
}

FParticles::~FParticles()
{
    Shutdown();
}

bool FParticles::IsInstalled(const EEmitter Kind) const
{
    return Paints[static_cast<int32>(Kind)].IsValid();
}

UStaticMesh* FParticles::MeshFor(const EEmitter Kind)
{
    TStrongObjectPtr<UStaticMesh>& Mesh = Meshes[static_cast<int32>(Kind)];
    if (!Mesh.IsValid())
    {
        UStaticMesh* const Made = NewObject<UStaticMesh>(GetTransientPackage(), NAME_None, RF_Transient);
        Made->NeverStream = true;
        Made->bSupportRayTracing = false;
        Made->bGenerateMeshDistanceField = false;
        TArray<FStaticMaterial> Materials;
        Materials.Emplace_GetRef(Paints[static_cast<int32>(Kind)].Get(), TEXT("Quads")).UVChannelData = FMeshUVChannelInfo(100.0f);
#if WITH_EDITOR
        FMeshSectionInfo Info(0);
        Info.bCastShadow = false;
        Info.bEnableCollision = false;
        Made->GetSectionInfoMap().Set(0, 0, Info);
#endif
        Made->SetStaticMaterials(Materials);
        Made->SetRenderData(CpQuads(RowOf(Kind).Quads, RowOf(Kind).HalfBox));
        Made->InitResources();
        Made->CalculateExtendedBounds();
        Mesh = TStrongObjectPtr<UStaticMesh>(Made);
    }
    return Mesh.Get();
}

FParticles::FLive* FParticles::Find(const EEmitter Kind, const int32 Index)
{
    TArray<FLive>& Row = Live[static_cast<int32>(Kind)];
    return Row.IsValidIndex(Index) && Row[Index].Paint.IsValid() ? &Row[Index] : nullptr;
}

void FParticles::Show(AActor& Root, const EEmitter Kind, const int32 Index, const FVector& At, const float Share, const double Ground)
{
    UMaterialInterface* const Base = Paints[static_cast<int32>(Kind)].Get();
    if (Base == nullptr || Share <= 0.001f || Index < 0 || Index >= 16)
    {
        return;
    }
    TArray<FLive>& Row = Live[static_cast<int32>(Kind)];
    while (Row.Num() <= Index)
    {
        Row.AddDefaulted();
    }
    FLive& One = Row[Index];
    UStaticMeshComponent* Component = One.Component.Get();
    if (Component == nullptr)
    {
        One = FLive();
        Component = NewObject<UStaticMeshComponent>(&Root, NAME_None, RF_Transient);
        Component->SetStaticMesh(MeshFor(Kind));
        UMaterialInstanceDynamic* const Paint = UMaterialInstanceDynamic::Create(Base, Component);
        const FVector& Half = RowOf(Kind).HalfBox;
        Paint->SetVectorParameterValue(TEXT("HalfBox"), FLinearColor(static_cast<float>(Half.X), static_cast<float>(Half.Y), static_cast<float>(Half.Z), 0.0f));
        Component->SetMaterial(0, Paint);
        Component->SetMobility(EComponentMobility::Movable);
        Component->SetCollisionEnabled(ECollisionEnabled::NoCollision);
        Component->SetCanEverAffectNavigation(false);
        Component->SetGenerateOverlapEvents(false);
        Component->SetCastShadow(false);
        Component->bAffectDistanceFieldLighting = false;
        Component->bAffectDynamicIndirectLighting = false;
        Component->SetUsingAbsoluteLocation(true);
        Component->SetUsingAbsoluteRotation(true);
        Component->SetupAttachment(Root.GetRootComponent());
        Component->SetWorldLocation(At);
        Component->RegisterComponent();
        One.Component = Component;
        One.Paint = Paint;
    }
    Component->SetWorldLocation(At);
    Component->SetVisibility(true);
    if (!FMath::IsNearlyEqual(One.Share, Share, 0.01f))
    {
        One.Share = Share;
        One.Paint->SetScalarParameterValue(TEXT("Share"), FMath::Min(Share, 1.0f));
    }
    if (!FMath::IsNearlyEqual(One.Ground, Ground, 1.0))
    {
        One.Ground = Ground;
        One.Paint->SetScalarParameterValue(TEXT("Ground"), static_cast<float>(Ground));
    }
    One.bAsked = true;
}

void FParticles::SetVector(const EEmitter Kind, const int32 Index, const FName Name, const FLinearColor& Value)
{
    if (FLive* const One = Find(Kind, Index))
    {
        One->Paint->SetVectorParameterValue(Name, Value);
    }
}

void FParticles::SetScalar(const EEmitter Kind, const int32 Index, const FName Name, const float Value)
{
    if (FLive* const One = Find(Kind, Index))
    {
        One->Paint->SetScalarParameterValue(Name, Value);
    }
}

void FParticles::End()
{
    Shown = 0;
    for (TArray<FLive>& Row : Live)
    {
        for (FLive& One : Row)
        {
            if (UStaticMeshComponent* const Component = One.Component.Get(); Component != nullptr && Component->IsVisible() != One.bAsked)
            {
                Component->SetVisibility(One.bAsked);
            }
            Shown += One.bAsked ? 1 : 0;
            One.bAsked = false;
        }
    }
}

void FParticles::Shutdown()
{
    for (TArray<FLive>& Row : Live)
    {
        for (FLive& One : Row)
        {
            if (UStaticMeshComponent* const Component = One.Component.Get())
            {
                Component->DestroyComponent();
            }
        }
        Row.Reset();
    }
    Shown = 0;
}
} // namespace PWCityFx
