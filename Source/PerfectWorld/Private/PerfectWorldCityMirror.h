#pragma once

#include "CoreMinimal.h"
#include "UObject/StrongObjectPtr.h"

class AActor;
class USceneCaptureComponent2D;
class UTextureRenderTarget2D;
struct FMinimalViewInfo;

namespace PWCity
{
class FCityStreamer;
}

/**
 * One true mirror on still water: the scene is drawn a second time from under the surface, and the water shows that picture.
 *
 * Unreal's own planar reflection needs r.AllowGlobalClipPlane, which slows every pixel of the whole project. It is not needed here: ground,
 * river beds and water are single sheets that face up, so a camera below them looks straight through, and only what stands above the water is
 * drawn. Only chosen places have a mirror (Sites), never more than one at a time; all other water keeps Lumen's reflections.
 */
namespace PWCityFx
{
struct FMirrorSite
{
    const TCHAR* Name;
    FVector2D At;       // game centimetres; the water next to this point is the mirror
    double ReachCm;     // the viewer must be this near to the point
    double WaterRadius; // where the mirror picture has faded out again
};
TConstArrayView<FMirrorSite> MirrorSites();
/** The nearest site in reach, INDEX_NONE without one. The site in use keeps its place until another is clearly nearer. */
int32 PickMirror(const FVector2D& Viewer, int32 Now);

/** The camera under the water that sees what the eye sees in it. Its picture is upside down. */
void MirrorView(const FVector& Eye, const FRotator& Look, double WaterZ, FVector& OutEye, FRotator& OutLook);

class FMirror
{
public:
    FMirror();
    ~FMirror();
    FMirror(const FMirror&) = delete;
    FMirror& operator=(const FMirror&) = delete;

    /** After the camera has moved. Level 0 is off, 1 a third, 2 half and 3 the whole of the screen's size. True while a mirror is drawn. */
    bool Update(AActor& Root, const PWCity::FCityStreamer& Streamer, const FMinimalViewInfo& View, const FIntPoint& Screen, int32 Level);
    /** The same over water whose height is known: a place of its own, without the city's streamer and its list of sites. */
    bool UpdateAt(AActor& Root, const FMinimalViewInfo& View, const FIntPoint& Screen, int32 Level, double AtWaterZ);
    void Shutdown();

    /** Small things that no ripple would show: drawn once, not twice. */
    void LeaveOut(const TArray<TObjectPtr<AActor>>& Actors) { LeftOut = Actors; }
    bool IsOn() const { return bOn; }
    double GetWaterZ() const { return WaterZ; }
    int32 GetSite() const { return Site; }

private:
    bool Draw(AActor& Root, const FMinimalViewInfo& View, const FIntPoint& Screen, int32 Level, bool bWater);

    TStrongObjectPtr<UTextureRenderTarget2D> Picture;
    TWeakObjectPtr<USceneCaptureComponent2D> Eye;
    TArray<TObjectPtr<AActor>> LeftOut; // owned by the level, which outlives the mirror
    int32 Site = INDEX_NONE;
    double WaterZ = 0.0;
    bool bWaterKnown = false;
    bool bOn = false;
};
} // namespace PWCityFx
