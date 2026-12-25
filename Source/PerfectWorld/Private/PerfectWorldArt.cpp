#include "PerfectWorldArt.h"

#include "Engine/StaticMesh.h"
#include "Materials/MaterialInterface.h"
#include "Misc/CommandLine.h"
#include "Misc/PackageName.h"
#include "Misc/Parse.h"
#include "PerfectWorldArtCatalogue.h"
#include "UObject/UObjectGlobals.h"
#include "UObject/WeakObjectPtrTemplates.h"

namespace PWArt
{
namespace
{
/** Which surface a block colour becomes. bOwnColour: the surface is neutral and takes the block's own colour as its tint. */
struct FArtSurfaceRow
{
    PWLane::ELaneColour Colour;
    const TCHAR* SurfaceId;
    bool bOwnColour;
};

using EArtColour = PWLane::ELaneColour;

// BEGIN GENERATED colour_surfaces (regenerate from Tools/Art/colour_surfaces.json; ids are rows of Tools/Art/surfaces.json)
constexpr FArtSurfaceRow ArtSurfaces[] = {
    {EArtColour::WallOchre, TEXT("wall_ochre"), false},
    {EArtColour::WallTerracotta, TEXT("wall_terracotta"), false},
    {EArtColour::WallTeal, TEXT("wall_teal"), false},
    {EArtColour::WallCream, TEXT("wall_cream"), false},
    {EArtColour::WallPink, TEXT("wall_pink"), false},
    {EArtColour::WallButter, TEXT("wall_butter"), false},
    {EArtColour::WallSage, TEXT("wall_sage"), false},
    {EArtColour::WallDustyBlue, TEXT("wall_dusty_blue"), false},
    {EArtColour::TrimLight, TEXT("trim_light"), false},
    {EArtColour::TrimDark, TEXT("trim_dark"), false},
    {EArtColour::Plinth, TEXT("plinth"), false},
    {EArtColour::Stain, TEXT("concrete"), true},
    {EArtColour::ShutterGreen, TEXT("paint_shutter"), false},
    {EArtColour::ShutterSteel, TEXT("steel_grey"), false},
    {EArtColour::ShutterBlue, TEXT("steel_grey"), true},
    {EArtColour::ShutterStripe, TEXT("steel_grey"), true},
    {EArtColour::ShopInterior, TEXT("wood_dark"), true},
    {EArtColour::WoodLight, TEXT("wood_pale"), false},
    {EArtColour::DoorWood, TEXT("teak"), false},
    {EArtColour::GlassDusk, TEXT("glass_window"), false},
    {EArtColour::GlassLit, TEXT("glass_lit"), false},
    {EArtColour::Concrete, TEXT("concrete"), false},
    {EArtColour::Asphalt, TEXT("asphalt"), false},
    {EArtColour::Footpath, TEXT("footpath"), false},
    {EArtColour::Ground, TEXT("concrete"), true},
    {EArtColour::Drain, TEXT("concrete"), true},
    {EArtColour::RoadPatch, TEXT("asphalt"), false},
    {EArtColour::Rail, TEXT("steel_green"), false},
    {EArtColour::TankBlack, TEXT("plastic_black"), false},
    {EArtColour::TankLid, TEXT("plastic_black"), true},
    {EArtColour::PotTerracotta, TEXT("terracotta"), false},
    {EArtColour::LeafDark, TEXT("cloth"), true},
    {EArtColour::LeafLight, TEXT("cloth"), true},
    {EArtColour::Trunk, TEXT("wood_dark"), true},
    {EArtColour::WireBlack, TEXT("rubber"), false},
    {EArtColour::AwningRed, TEXT("cloth_red"), false},
    {EArtColour::AwningBlue, TEXT("cloth_blue"), false},
    {EArtColour::AwningGreen, TEXT("cloth_green"), false},
    {EArtColour::GoodsYellow, TEXT("cloth"), true},
    {EArtColour::GoodsOrange, TEXT("cloth"), true},
    {EArtColour::GoodsRed, TEXT("cloth"), true},
    {EArtColour::GoodsGreen, TEXT("cloth"), true},
    {EArtColour::SignBlue, TEXT("steel_grey"), true},
    {EArtColour::SignRed, TEXT("steel_grey"), true},
    {EArtColour::SignGreen, TEXT("steel_grey"), true},
    {EArtColour::ClothMagenta, TEXT("cloth"), true},
    {EArtColour::ClothMustard, TEXT("cloth_mustard"), false},
    {EArtColour::ClothTeal, TEXT("cloth"), true},
    {EArtColour::TaxiYellow, TEXT("steel_yellow"), false},
    {EArtColour::TaxiGlass, TEXT("glass_window"), false},
    {EArtColour::Chrome, TEXT("steel_bare"), false},
    {EArtColour::AcUnit, TEXT("steel_cream"), false},
    {EArtColour::PlasterWarm, TEXT("plaster_warm"), false},
    {EArtColour::PlasterPale, TEXT("plaster_pale"), false},
    {EArtColour::TileKitchen, TEXT("ceramic"), true},
    {EArtColour::TileWash, TEXT("ceramic"), true},
    {EArtColour::FloorOxide, TEXT("floor_oxide"), false},
    {EArtColour::FloorTile, TEXT("floor_mosaic"), false},
    {EArtColour::CeilingWhite, TEXT("ceiling_white"), false},
    {EArtColour::PropBlock, TEXT(""), false},
    {EArtColour::Barrier, TEXT(""), false},
};
// END GENERATED colour_surfaces

static_assert(UE_ARRAY_COUNT(ArtSurfaces) == PWLane::ColourCount, "ArtSurfaces must have one row per ELaneColour");

constexpr bool ArtRowsInOrder()
{
    for (int32 I = 0; I < PWLane::ColourCount; ++I)
    {
        if (static_cast<int32>(ArtSurfaces[I].Colour) != I)
        {
            return false;
        }
    }
    return true;
}
static_assert(ArtRowsInOrder(), "ArtSurfaces must be in ELaneColour order");

struct FArtSlot
{
    TWeakObjectPtr<UObject> Asset; // weak: a collected asset is simply loaded again for the next world
    bool bMissing = false;
};

struct FArtState
{
    TMap<FName, FArtSlot> Slots; // by package path
#if WITH_DEV_AUTOMATION_TESTS
    TWeakObjectPtr<UStaticMesh> StandIn;
    bool bTest = false;
#endif
};

/** Never destroyed on purpose, so no destructor runs after the engine has shut down. */
FArtState& ArtState()
{
    static FArtState* const State = new FArtState();
    return *State;
}

template <typename TAsset>
TAsset* ArtLoad(const FString& PackagePath, const TCHAR* What, const FString& Id)
{
    check(IsInGameThread());
    FArtSlot& Slot = ArtState().Slots.FindOrAdd(FName(*PackagePath));
    if (Slot.bMissing)
    {
        return nullptr;
    }
    if (TAsset* Cached = Cast<TAsset>(Slot.Asset.Get()))
    {
        return Cached;
    }
    TAsset* Asset = nullptr;
    if (FPackageName::DoesPackageExist(PackagePath))
    {
        const FString ObjectPath = PackagePath + TEXT(".") + FPackageName::GetShortName(PackagePath);
        Asset = LoadObject<TAsset>(nullptr, *ObjectPath, nullptr, LOAD_NoWarn | LOAD_Quiet);
    }
    // Loading may have added other slots, so the reference is looked up again.
    FArtSlot& Result = ArtState().Slots.FindOrAdd(FName(*PackagePath));
    Result.Asset = Asset;
    Result.bMissing = Asset == nullptr;
    if (Result.bMissing)
    {
        UE_LOG(LogTemp, Display, TEXT("PWArt: %s %s is not installed (%s); its blocks stay."), What, *Id, *PackagePath);
    }
    return Asset;
}

const FArtSurfaceRow* ArtRow(PWLane::ELaneColour Colour)
{
    const int32 Index = static_cast<int32>(Colour);
    return Index >= 0 && Index < PWLane::ColourCount ? &ArtSurfaces[Index] : nullptr;
}
} // namespace

bool Enabled()
{
    static const bool bEnabled = !FParse::Param(FCommandLine::Get(), TEXT("PWNoArt"));
    return bEnabled;
}

UStaticMesh* Piece(FName Id)
{
    if (Id.IsNone())
    {
        return nullptr;
    }
    const FString Name = Id.ToString();
#if WITH_DEV_AUTOMATION_TESTS
    if (ArtState().bTest)
    {
        return FindPieceSpec(*Name) != nullptr ? ArtState().StandIn.Get() : nullptr;
    }
#endif
    return Enabled() ? ArtLoad<UStaticMesh>(PieceAssetPath(Name), TEXT("piece"), Name) : nullptr;
}

UMaterialInterface* Surface(PWLane::ELaneColour Colour)
{
#if WITH_DEV_AUTOMATION_TESTS
    if (ArtState().bTest)
    {
        return nullptr;
    }
#endif
    const FString Id = SurfaceId(Colour);
    if (Id.IsEmpty() || !Enabled())
    {
        return nullptr;
    }
    return ArtLoad<UMaterialInterface>(FString(TEXT("/Game/PW/Surfaces/MI_")) + Id, TEXT("surface"), Id);
}

const TCHAR* SurfaceId(PWLane::ELaneColour Colour)
{
    const FArtSurfaceRow* Row = ArtRow(Colour);
    return Row != nullptr ? Row->SurfaceId : TEXT("");
}

bool SurfaceTakesBlockColour(PWLane::ELaneColour Colour)
{
    const FArtSurfaceRow* Row = ArtRow(Colour);
    return Row != nullptr && Row->bOwnColour;
}

#if WITH_DEV_AUTOMATION_TESTS
FScopedTestArt::FScopedTestArt(UStaticMesh* StandIn)
{
    ArtState().bTest = true;
    ArtState().StandIn = StandIn;
}

FScopedTestArt::~FScopedTestArt()
{
    ArtState().bTest = false;
    ArtState().StandIn.Reset();
}
#endif
} // namespace PWArt
