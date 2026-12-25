#pragma once

#include "CoreMinimal.h"
#include "PerfectWorldLaneBlocks.h"

class UMaterialInterface;
class UStaticMesh;

/**
 * The only place that turns an art id into an asset (prefix PWArt; the kit as plain data is PerfectWorldArtCatalogue.h).
 *
 * Every function here is for the game thread and may return null: the art is optional, and a caller that gets null keeps the
 * blocks it already has. Assets are found by path, never by a hard reference, and are cached through weak pointers so nothing
 * outlives a world or is touched at shutdown. The command-line switch -PWNoArt turns all of it off.
 */
namespace PWArt
{
/** False with -PWNoArt on the command line. */
bool Enabled();

/** The mesh of a kit piece (/Game/PW/Kit/SM_<family>_<piece>), or null when it is not installed (logged once for each id). */
UStaticMesh* Piece(FName Id);

/** The material that replaces a block colour (/Game/PW/Surfaces/MI_<surface id>), or null. Null always for the invisible colours. */
UMaterialInterface* Surface(PWLane::ELaneColour Colour);
/** The surface id behind a colour, "" for the invisible ones. */
const TCHAR* SurfaceId(PWLane::ELaneColour Colour);
/** True when the surface is a neutral one that must be given the block colour through its Tint parameter. */
bool SurfaceTakesBlockColour(PWLane::ELaneColour Colour);

#if WITH_DEV_AUTOMATION_TESTS
/**
 * While alive, Piece returns StandIn for every piece in the catalogue (null: no piece is installed) and Surface returns null, so a
 * test does not depend on which art this machine has. Do not nest.
 */
class FScopedTestArt
{
public:
    explicit FScopedTestArt(UStaticMesh* StandIn);
    ~FScopedTestArt();
    FScopedTestArt(const FScopedTestArt&) = delete;
    FScopedTestArt& operator=(const FScopedTestArt&) = delete;
};
#endif
} // namespace PWArt
