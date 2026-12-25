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
/** Which surface a block colour becomes; the surface carries the colour. */
struct FArtSurfaceRow
{
    PWLane::ELaneColour Colour;
    const TCHAR* SurfaceId;
};

using EArtColour = PWLane::ELaneColour;

// BEGIN GENERATED colour_surfaces (regenerate from Tools/Art/colour_surfaces.json; ids are rows of Tools/Art/surfaces.json)
constexpr FArtSurfaceRow ArtSurfaces[] = {
    {EArtColour::WallOchre, TEXT("wall_ochre")},
    {EArtColour::WallTerracotta, TEXT("wall_terracotta")},
    {EArtColour::WallTeal, TEXT("wall_teal")},
    {EArtColour::WallCream, TEXT("wall_cream")},
    {EArtColour::WallPink, TEXT("wall_pink")},
    {EArtColour::WallButter, TEXT("wall_butter")},
    {EArtColour::WallSage, TEXT("wall_sage")},
    {EArtColour::WallDustyBlue, TEXT("wall_dusty_blue")},
    {EArtColour::TrimLight, TEXT("trim_light")},
    {EArtColour::TrimDark, TEXT("trim_dark")},
    {EArtColour::Plinth, TEXT("plinth")},
    {EArtColour::Stain, TEXT("wall_stain")},
    {EArtColour::ShutterGreen, TEXT("box_paint_green")},
    {EArtColour::ShutterSteel, TEXT("box_steel_grey")},
    {EArtColour::ShutterBlue, TEXT("box_steel_blue")},
    {EArtColour::ShutterStripe, TEXT("box_steel_dark")},
    {EArtColour::ShopInterior, TEXT("shop_interior")},
    {EArtColour::WoodLight, TEXT("box_wood_light")},
    {EArtColour::DoorWood, TEXT("box_wood_dark")},
    {EArtColour::GlassDusk, TEXT("glass_window")},
    {EArtColour::GlassLit, TEXT("glass_lit")},
    {EArtColour::Concrete, TEXT("concrete")},
    {EArtColour::Asphalt, TEXT("asphalt")},
    {EArtColour::Footpath, TEXT("footpath")},
    {EArtColour::Ground, TEXT("packed_earth")},
    {EArtColour::Drain, TEXT("drain")},
    {EArtColour::RoadPatch, TEXT("road_patch")},
    {EArtColour::Rail, TEXT("box_steel_green")},
    {EArtColour::TankBlack, TEXT("tank_black")},
    {EArtColour::TankLid, TEXT("tank_lid")},
    {EArtColour::PotTerracotta, TEXT("terracotta")},
    {EArtColour::LeafDark, TEXT("leaf_dark")},
    {EArtColour::LeafLight, TEXT("leaf_light")},
    {EArtColour::Trunk, TEXT("box_bark")},
    {EArtColour::WireBlack, TEXT("wire_black")},
    {EArtColour::AwningRed, TEXT("awning_red")},
    {EArtColour::AwningBlue, TEXT("awning_blue")},
    {EArtColour::AwningGreen, TEXT("awning_green")},
    {EArtColour::GoodsYellow, TEXT("goods_yellow")},
    {EArtColour::GoodsOrange, TEXT("goods_orange")},
    {EArtColour::GoodsRed, TEXT("goods_red")},
    {EArtColour::GoodsGreen, TEXT("goods_green")},
    {EArtColour::SignBlue, TEXT("sign_blue")},
    {EArtColour::SignRed, TEXT("sign_red")},
    {EArtColour::SignGreen, TEXT("sign_green")},
    {EArtColour::ClothMagenta, TEXT("box_cloth_magenta")},
    {EArtColour::ClothMustard, TEXT("box_cloth_mustard")},
    {EArtColour::ClothTeal, TEXT("box_cloth_teal")},
    {EArtColour::TaxiYellow, TEXT("box_steel_yellow")},
    {EArtColour::TaxiGlass, TEXT("glass_dark")},
    {EArtColour::Chrome, TEXT("steel_bare")},
    {EArtColour::AcUnit, TEXT("box_steel_cream")},
    {EArtColour::PlasterWarm, TEXT("plaster_warm")},
    {EArtColour::PlasterPale, TEXT("plaster_pale")},
    {EArtColour::TileKitchen, TEXT("tile_kitchen")},
    {EArtColour::TileWash, TEXT("tile_wash")},
    {EArtColour::FloorOxide, TEXT("floor_oxide")},
    {EArtColour::FloorTile, TEXT("floor_mosaic")},
    {EArtColour::CeilingWhite, TEXT("ceiling_white")},
    {EArtColour::PropBlock, TEXT("")},
    {EArtColour::Barrier, TEXT("")},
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
