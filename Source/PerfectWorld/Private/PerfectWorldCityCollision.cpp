#include "PerfectWorldCityCollision.h"

#include "Chaos/Convex.h"
#include "Chaos/TriangleMeshImplicitObject.h"
#include "Engine/CollisionProfile.h"
#include "PhysicsEngine/BodySetup.h"

UPWCityCollisionComponent::UPWCityCollisionComponent()
{
    PrimaryComponentTick.bCanEverTick = false;
    // The same as the lane's ground and walls: block the player, the camera boom and traces; queries only, nothing simulates.
    SetCollisionProfileName(UCollisionProfile::BlockAll_ProfileName);
    SetCollisionEnabled(ECollisionEnabled::QueryOnly);
    SetGenerateOverlapEvents(false);
    SetCanEverAffectNavigation(false);
    SetMobility(EComponentMobility::Static);
    CastShadow = false;
}

UBodySetup& UPWCityCollisionComponent::MakeBody(const FBox& InBounds)
{
    LocalBounds = InBounds;
    Body = NewObject<UBodySetup>(this, NAME_None, RF_Transient);
    Body->bGenerateMirroredCollision = false;
    Body->bDoubleSidedGeometry = true; // a ray from below the ground must still find it
    // The shapes are ready. With this flag the engine neither cooks again nor looks for cooked data (UBodySetup::CreatePhysicsMeshes).
    Body->bCreatedPhysicsMeshes = true;
    return *Body;
}

void UPWCityCollisionComponent::SetGround(const Chaos::FTriangleMeshImplicitObjectPtr& Ground, const FBox& InBounds)
{
    UBodySetup& Setup = MakeBody(InBounds);
    Setup.CollisionTraceFlag = CTF_UseComplexAsSimple;
    Setup.TriMeshGeometries.Add(Ground);
}

void UPWCityCollisionComponent::SetSolids(const TArray<Chaos::FConvexPtr>& Solids, const FBox& InBounds)
{
    UBodySetup& Setup = MakeBody(InBounds);
    Setup.CollisionTraceFlag = CTF_UseSimpleAsComplex;
    Setup.AggGeom.ConvexElems.Reserve(Solids.Num());
    for (const Chaos::FConvexPtr& Solid : Solids)
    {
        FKConvexElem& Element = Setup.AggGeom.ConvexElems.AddDefaulted_GetRef();
        // No vertex list: it would only serve navigation meshes and debug drawing. The hull itself carries the geometry.
        Element.SetConvexMeshObject(Chaos::FConvexPtr(Solid), FKConvexElem::EConvexDataUpdateMethod::UpdateConvexDataOnlyIfMissing);
    }
}

FBoxSphereBounds UPWCityCollisionComponent::CalcBounds(const FTransform& LocalToWorld) const
{
    return LocalBounds.IsValid ? FBoxSphereBounds(LocalBounds).TransformBy(LocalToWorld) : FBoxSphereBounds(LocalToWorld.GetLocation(), FVector::ZeroVector, 0.0);
}
