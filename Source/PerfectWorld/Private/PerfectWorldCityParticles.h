#pragma once

#include "CoreMinimal.h"
#include "UObject/StrongObjectPtr.h"

class AActor;
class UMaterialInstanceDynamic;
class UStaticMesh;
class UStaticMeshComponent;

/**
 * Small moving things of the city's air: rain, splashes, mist, steam, leaves, dust in the light and the motes in a Gate's slit.
 *
 * Every emitter is one mesh of quads and one draw. The graphics card places each quad from its own fixed numbers and the time alone
 * (Tools/Art/unreal/renew_effects.py), so there is no simulation, no memory that grows and no cost on the game thread; the same moment always
 * gives the same picture. The materials are lit by the light volume, so rain shows in the cone of a lamp and dust in a beam of the sun.
 */
namespace PWCityFx
{
enum class EEmitter : uint8
{
    Rain,   // falls round the camera
    Splash, // on the ground round the camera
    Leaf,   // falls round the camera, where trees stand
    Dust,   // round the camera, in low sun
    Mist,   // lies over water or grass
    Steam,  // rises from a stall
    Mote,   // rises inside a Gate's slit; its colour is set by the owner of the Gate
    Count
};
constexpr int32 EmitterKinds = static_cast<int32>(EEmitter::Count);

struct FEmitterRow
{
    const TCHAR* Name;
    int32 Quads;          // at the highest level
    double ReachCm;       // not drawn beyond this distance from the viewer
    bool bFollowsCamera;
    bool bDecoration;     // off with reduced motion
    FVector HalfBox;      // how far from its middle a quad may be
};
const FEmitterRow& RowOf(EEmitter Kind);

class FParticles
{
public:
    /** Finds the materials. Without them (no art installed) nothing is ever shown. */
    FParticles();
    ~FParticles();
    FParticles(const FParticles&) = delete;
    FParticles& operator=(const FParticles&) = delete;

    bool IsInstalled(EEmitter Kind) const;
    /**
     * Shows emitter number Index of a kind this frame, with a share 0..1 of its quads. Emitters that nobody asked for since the last End are
     * hidden. Ground is the height of the land for kinds that need it.
     */
    void Show(AActor& Root, EEmitter Kind, int32 Index, const FVector& At, float Share, double Ground = 0.0);
    void SetVector(EEmitter Kind, int32 Index, FName Name, const FLinearColor& Value);
    void SetScalar(EEmitter Kind, int32 Index, FName Name, float Value);
    /** Hides whatever was not shown since the last call. */
    void End();
    int32 NumShown() const { return Shown; }
    void Shutdown();

private:
    struct FLive
    {
        TWeakObjectPtr<UStaticMeshComponent> Component;
        TWeakObjectPtr<UMaterialInstanceDynamic> Paint;
        float Share = -1.0f;
        double Ground = TNumericLimits<double>::Max();
        bool bAsked = false;
    };
    FLive* Find(EEmitter Kind, int32 Index);
    UStaticMesh* MeshFor(EEmitter Kind);

    TStrongObjectPtr<class UMaterialInterface> Paints[EmitterKinds];
    TStrongObjectPtr<UStaticMesh> Meshes[EmitterKinds];
    TArray<FLive> Live[EmitterKinds];
    int32 Shown = 0;
};
} // namespace PWCityFx
