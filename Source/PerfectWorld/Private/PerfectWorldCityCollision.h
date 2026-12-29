#pragma once

#include "CoreMinimal.h"
#include "Chaos/ImplicitFwd.h"
#include "Components/PrimitiveComponent.h"
#include "PerfectWorldCityCollision.generated.h"

class UBodySetup;

/**
 * Collision of one 64 m part of the city, made from shapes that a worker thread has already cooked. It draws nothing.
 *
 * The ground (a triangle mesh) and the solids (convex columns) use one component each: a body answers a walking capsule either with its
 * triangle mesh or with its simple shapes, never with both.
 */
UCLASS(NotBlueprintable, Transient)
class UPWCityCollisionComponent : public UPrimitiveComponent
{
    GENERATED_BODY()

public:
    UPWCityCollisionComponent();

    /** Both are called once, before RegisterComponent. InBounds is local to the component. */
    void SetGround(const Chaos::FTriangleMeshImplicitObjectPtr& Ground, const FBox& InBounds);
    void SetSolids(const TArray<Chaos::FConvexPtr>& Solids, const FBox& InBounds);

    virtual UBodySetup* GetBodySetup() override { return Body; }
    virtual FBoxSphereBounds CalcBounds(const FTransform& LocalToWorld) const override;

private:
    UBodySetup& MakeBody(const FBox& InBounds);

    UPROPERTY(Transient)
    TObjectPtr<UBodySetup> Body;

    FBox LocalBounds = FBox(ForceInit);
};
