#include "PerfectWorldHallRoom.h"

#include "Components/DirectionalLightComponent.h"
#include "Components/ExponentialHeightFogComponent.h"
#include "Components/PostProcessComponent.h"
#include "Components/RectLightComponent.h"
#include "Components/StaticMeshComponent.h"
#include "Components/TextRenderComponent.h"
#include "Engine/StaticMesh.h"
#include "Engine/Texture2D.h"
#include "GameFramework/Actor.h"
#include "Materials/MaterialInstanceDynamic.h"
#include "Misc/PackageName.h"
#include "PerfectWorldArt.h"
#include "PerfectWorldHallRigs.h"
#include "UObject/UObjectGlobals.h"

namespace PWHall
{
namespace
{
constexpr double HmWall = 330.0;   // the height of the kit's wall pieces
constexpr double HmAlongX = RoomHalfX * 2.0 / 7.0, HmAlongY = RoomHalfY * 2.0 / 5.0; // seven and five pieces
constexpr float HmEv = 6.9f;       // the hall is lit at one brightness: nothing hides in a change of exposure

} // namespace

UMaterialInterface* NamedSurface(const TCHAR* Id)
{
    static TMap<FString, TWeakObjectPtr<UMaterialInterface>> Cache;
    if (!PWArt::Enabled())
    {
        return nullptr;
    }
    if (const TWeakObjectPtr<UMaterialInterface>* Found = Cache.Find(Id); Found != nullptr && Found->IsValid())
    {
        return Found->Get();
    }
    const FString Path = FString(TEXT("/Game/PW/Surfaces/MI_")) + Id;
    if (!FPackageName::DoesPackageExist(Path))
    {
        return nullptr;
    }
    UMaterialInterface* Loaded = LoadObject<UMaterialInterface>(nullptr, *(Path + TEXT(".MI_") + Id));
    Cache.Add(Id, Loaded);
    return Loaded;
}

UMaterialInterface* SurfaceOr(AActor& Owner, const TCHAR* Id, const FColor& Colour)
{
    UMaterialInterface* Surface = NamedSurface(Id);
    return Surface != nullptr ? Surface : Painted(Owner, Colour);
}

UMaterialInstanceDynamic* Glow(AActor& Owner, const FLinearColor& Nits, UObject* Texture)
{
    UMaterialInterface* Base = LoadObject<UMaterialInterface>(nullptr, TEXT("/Engine/EngineMaterials/Widget3DPassThrough_Translucent.Widget3DPassThrough_Translucent"));
    if (Base == nullptr)
    {
        return nullptr;
    }
    UMaterialInstanceDynamic* Paint = UMaterialInstanceDynamic::Create(Base, &Owner);
    UTexture* Picture = Cast<UTexture>(Texture);
    if (Picture == nullptr)
    {
        Picture = LoadObject<UTexture2D>(nullptr, TEXT("/Engine/EngineResources/WhiteSquareTexture.WhiteSquareTexture"));
    }
    if (Picture != nullptr)
    {
        Paint->SetTextureParameterValue(TEXT("SlateUI"), Picture);
    }
    Paint->SetVectorParameterValue(TEXT("TintColorAndOpacity"), Nits);
    Paint->SetScalarParameterValue(TEXT("OpacityFromTexture"), 1.0f);
    return Paint;
}

UStaticMeshComponent* FHallRoom::Put(AActor& Owner, const TCHAR* Piece, const FTransform& Where)
{
    UStaticMesh* Mesh = PWArt::Piece(FName(FString(TEXT("kit.")) + Piece));
    if (Mesh == nullptr)
    {
        return nullptr;
    }
    UStaticMeshComponent* Part = AddShape(Owner, EShape::Box, Where, nullptr);
    Part->SetStaticMesh(Mesh);
    ++Pieces;
    return Part;
}

UStaticMeshComponent* FHallRoom::Slab(AActor& Owner, const FVector& Min, const FVector& Max, UMaterialInterface* Material)
{
    return AddShape(Owner, EShape::Box, FTransform(FQuat::Identity, (Min + Max) * 0.5, (Max - Min) / 100.0), Material);
}

UTextRenderComponent* FHallRoom::Chalk(AActor& Owner, const FString& Text, const FVector& At, const float Yaw, const float Size, const FColor& Colour, const bool bCentre)
{
    UTextRenderComponent* Words = NewObject<UTextRenderComponent>(&Owner);
    Words->SetMobility(EComponentMobility::Movable);
    Words->SetupAttachment(Owner.GetRootComponent());
    Words->SetText(FText::FromString(Text));
    Words->SetWorldSize(Size);
    Words->SetTextRenderColor(Colour);
    Words->SetHorizontalAlignment(bCentre ? EHTA_Center : EHTA_Left);
    Words->SetVerticalAlignment(EVRTA_TextTop);
    Words->SetCastShadow(false);
    Words->SetRelativeLocationAndRotation(At, FRotator(0.0, Yaw, 0.0));
    Words->RegisterComponent();
    Owner.AddInstanceComponent(Words);
    return Words;
}

void FHallRoom::Build(AActor& Owner)
{
    if (bBuilt)
    {
        return;
    }
    bBuilt = true;
    UMaterialInterface* Upper = SurfaceOr(Owner, TEXT("plaster_pale"), FColor(206, 200, 182));
    UMaterialInterface* Lower = Painted(Owner, FColor(96, 128, 104));
    UMaterialInterface* Floor = SurfaceOr(Owner, TEXT("floor_cement"), FColor(142, 140, 132));
    UMaterialInterface* Ceiling = SurfaceOr(Owner, TEXT("ceiling_white"), FColor(222, 220, 212));
    UMaterialInterface* Steel = SurfaceOr(Owner, TEXT("steel_green"), FColor(54, 84, 72));
    UMaterialInterface* Wood = SurfaceOr(Owner, TEXT("teak"), FColor(108, 70, 42));
    UMaterialInterface* Line = SurfaceOr(Owner, TEXT("practice_chalk"), FColor(224, 222, 212));
    UMaterialInterface* Black = SurfaceOr(Owner, TEXT("schoolroom_board"), FColor(34, 48, 42));
    UMaterialInterface* Brass = SurfaceOr(Owner, TEXT("practice_brass"), FColor(176, 136, 66));

    // ---- floor and ceiling
    for (int32 X = 0; X < 7; ++X)
    {
        for (int32 Y = 0; Y < 5; ++Y)
        {
            const FTransform Tile(FRotator(0.0, (X * 3 + Y) % 2 == 0 ? 0.0 : 180.0, 0.0), FVector(-RoomHalfX + HmAlongX * (X + 0.5), -RoomHalfY + HmAlongY * (Y + 0.5), 0.0), FVector(HmAlongX / 200.0, HmAlongY / 200.0, 1.0));
            if (Put(Owner, Y == 2 && X > 0 && X < 6 ? TEXT("schoolroom.floor_200_aisle") : (X + Y) % 2 == 0 ? TEXT("schoolroom.floor_200_a") : TEXT("schoolroom.floor_200_b"), Tile) == nullptr)
            {
                Slab(Owner, Tile.GetLocation() - FVector(HmAlongX * 0.5, HmAlongY * 0.5, 15.0), Tile.GetLocation() + FVector(HmAlongX * 0.5, HmAlongY * 0.5, 0.0), Floor);
            }
        }
    }
    Slab(Owner, FVector(-RoomHalfX - 30.0, -RoomHalfY - 30.0, RoomHeight), FVector(RoomHalfX + 30.0, RoomHalfY + 30.0, RoomHeight + 20.0), Ceiling);
    for (const double X : {-420.0, 0.0, 420.0})
    {
        Slab(Owner, FVector(X - 14.0, -RoomHalfY, RoomHeight - 34.0), FVector(X + 14.0, RoomHalfY, RoomHeight), Upper);
    }

    // ---- walls. A kit wall looks along +Y in Unreal, away from its thickness.
    const auto Wall = [&](const TCHAR* Piece, const FVector& Foot, const double Yaw, const double Width, const bool bOpen)
    {
        const FTransform Where(FRotator(0.0, Yaw, 0.0), Foot, FVector(Width / 200.0, 1.0, 1.0));
        if (Put(Owner, Piece, Where) != nullptr)
        {
            return;
        }
        // Plain: a green foot and a pale wall, with a hole where the window or the door is.
        const auto Part = [&](const double From, const double To, const double Low, const double High, UMaterialInterface* Material)
        {
            const FTransform Box(FQuat::Identity, FVector((From + To) * 0.5, -15.0, (Low + High) * 0.5), FVector(To - From, 30.0, High - Low) / 100.0);
            AddShape(Owner, EShape::Box, Box * FTransform(FRotator(0.0, Yaw, 0.0), Foot), Material);
        };
        const double H = Width * 0.5;
        if (!bOpen)
        {
            Part(-H, H, 0.0, 120.0, Lower);
            Part(-H, H, 120.0, HmWall, Upper);
            return;
        }
        const bool bDoorHole = FCString::Strstr(Piece, TEXT("door")) != nullptr;
        const double Sill = bDoorHole ? 0.0 : 100.0, Top = bDoorHole ? 235.0 : 232.0, Half = bDoorHole ? 70.0 : 98.0;
        Part(-H, -Half, 0.0, HmWall, Upper);
        Part(Half, H, 0.0, HmWall, Upper);
        Part(-H, H, Top, HmWall, Upper);
        if (Sill > 0.0) Part(-H, H, 0.0, Sill, Lower);
    };
    const TCHAR* const Plain[] = {TEXT("schoolroom.wall_200_a"), TEXT("schoolroom.wall_200_b")};
    for (int32 I = 0; I < 7; ++I)
    {
        const double X = -RoomHalfX + HmAlongX * (I + 0.5);
        const bool bWindow = I % 2 == 1;
        Wall(bWindow ? TEXT("schoolroom.wall_window_200") : Plain[(I / 2) % 2], FVector(X, -RoomHalfY, 0.0), 0.0, HmAlongX, bWindow);
        Wall(Plain[I % 2], FVector(X, RoomHalfY, 0.0), 180.0, HmAlongX, false);
        if (bWindow)
        {
            const FTransform Hung(FRotator::ZeroRotator, FVector(X, -RoomHalfY, 100.0), FVector(HmAlongX / 200.0, 1.0, 1.0));
            Put(Owner, TEXT("schoolroom.window_200"), Hung);
            for (const double Side : {-1.0, 1.0})
            {
                // Shutters folded out against the outer wall.
                Put(Owner, Side < 0.0 ? TEXT("schoolroom.shutter_95_l") : TEXT("schoolroom.shutter_95_r"),
                    FTransform(FRotator(0.0, Side * 118.0, 0.0), FVector(X + Side * 100.0, -RoomHalfY - 30.0, 100.0)));
            }
        }
    }
    for (int32 I = 0; I < 5; ++I)
    {
        const double Y = -RoomHalfY + HmAlongY * (I + 0.5);
        Wall(I == 2 ? TEXT("schoolroom.wall_door_200") : Plain[I % 2], FVector(RoomHalfX, Y, 0.0), 90.0, HmAlongY, I == 2);
        Wall(Plain[(I + 1) % 2], FVector(-RoomHalfX, Y, 0.0), -90.0, HmAlongY, false);
    }
    // Above the kit's walls: a plain band with a rail, up to the ceiling.
    Slab(Owner, FVector(-RoomHalfX - 30.0, RoomHalfY, HmWall), FVector(RoomHalfX + 30.0, RoomHalfY + 30.0, RoomHeight), Upper);
    Slab(Owner, FVector(-RoomHalfX - 30.0, -RoomHalfY - 30.0, HmWall), FVector(RoomHalfX + 30.0, -RoomHalfY, RoomHeight), Upper);
    Slab(Owner, FVector(RoomHalfX, -RoomHalfY, HmWall), FVector(RoomHalfX + 30.0, RoomHalfY, RoomHeight), Upper);
    Slab(Owner, FVector(-RoomHalfX - 30.0, -RoomHalfY, HmWall), FVector(-RoomHalfX, RoomHalfY, RoomHeight), Upper);
    for (const double Side : {-1.0, 1.0})
    {
        Slab(Owner, FVector(-RoomHalfX, Side > 0 ? RoomHalfY - 3.0 : -RoomHalfY, HmWall - 3.0), FVector(RoomHalfX, Side > 0 ? RoomHalfY : -RoomHalfY + 3.0, HmWall + 5.0), Wood);
        Slab(Owner, FVector(Side > 0 ? RoomHalfX - 3.0 : -RoomHalfX, -RoomHalfY, HmWall - 3.0), FVector(Side > 0 ? RoomHalfX : -RoomHalfX + 3.0, RoomHalfY, HmWall + 5.0), Wood);
    }

    // ---- the far door, and daylight in the passage behind it
    const FVector DoorFoot(RoomHalfX, 0.0, 0.0);
    Put(Owner, TEXT("schoolroom.door_frame"), FTransform(FRotator(0.0, 90.0, 0.0), DoorFoot, FVector(HmAlongY / 200.0, 1.0, 1.0)));
    LeafShut = FTransform(FRotator(0.0, 90.0, 0.0), DoorFoot + FVector(14.0, -63.5, 0.0));
    if (UStaticMeshComponent* Kit = Put(Owner, TEXT("schoolroom.door_leaf"), LeafShut))
    {
        Leaf = Kit;
    }
    else
    {
        UStaticMeshComponent* Board = AddShape(Owner, EShape::Box, FTransform::Identity, Steel);
        Leaf = Board;
        LeafShut = FTransform(FQuat::Identity, DoorFoot + FVector(14.0, 0.0, 117.0), FVector(0.05, 1.38, 2.32));
        Board->SetRelativeTransform(LeafShut);
    }
    Slab(Owner, FVector(RoomHalfX + 30.0, -110.0, -15.0), FVector(RoomHalfX + 330.0, 110.0, 0.0), Floor);
    Slab(Owner, FVector(RoomHalfX + 30.0, -125.0, 0.0), FVector(RoomHalfX + 330.0, -110.0, 280.0), Upper);
    Slab(Owner, FVector(RoomHalfX + 30.0, 110.0, 0.0), FVector(RoomHalfX + 330.0, 125.0, 280.0), Upper);
    Slab(Owner, FVector(RoomHalfX + 30.0, -125.0, 280.0), FVector(RoomHalfX + 330.0, 125.0, 295.0), Upper);
    if (UMaterialInterface* Day = Glow(Owner, FLinearColor(330.0f, 350.0f, 330.0f, 1.0f)))
    {
        AddShape(Owner, EShape::Plane, FTransform(FRotator(90.0, 0.0, 0.0), FVector(RoomHalfX + 325.0, 0.0, 140.0), FVector(2.8, 2.2, 1.0)), Day, nullptr, false);
    }
    // Over the door: a board that says so in words, and an arrow that is lit while the door gives.
    Slab(Owner, FVector(RoomHalfX - 6.0, -62.0, 250.0), FVector(RoomHalfX, 62.0, 284.0), Steel);
    WayOutDark = Chalk(Owner, TEXT("WAY OUT  -  SHUT"), FVector(RoomHalfX - 7.0, 0.0, 276.0), 180.0f, 13.0f, FColor(150, 160, 150), true);
    WayOutLit = Chalk(Owner, TEXT(">>  WAY OUT  <<"), FVector(RoomHalfX - 7.0, 0.0, 278.0), 180.0f, 17.0f, FColor(255, 252, 220), true);

    // ---- the chalk yard on the floor
    const double Ex = 640.0, Ey = 400.0, T = 2.5;
    Slab(Owner, FVector(-Ex, -Ey - T, 0.0), FVector(Ex, -Ey + T, 0.25), Line);
    Slab(Owner, FVector(-Ex, Ey - T, 0.0), FVector(Ex, Ey + T, 0.25), Line);
    Slab(Owner, FVector(-Ex - T, -Ey, 0.0), FVector(-Ex + T, Ey, 0.25), Line);
    Slab(Owner, FVector(Ex - T, -Ey, 0.0), FVector(Ex + T, -80.0, 0.25), Line);
    Slab(Owner, FVector(Ex - T, 80.0, 0.0), FVector(Ex + T, Ey, 0.25), Line);
    for (int32 I = 0; I < 40; ++I)
    {
        const double A = UE_TWO_PI * I / 40.0, R = 130.0;
        AddShape(Owner, EShape::Box, FTransform(FRotator(0.0, FMath::RadiansToDegrees(A) + 90.0, 0.0), FVector(R * FMath::Cos(A), R * FMath::Sin(A), 0.12), FVector(0.17, 0.045, 0.0025)), Line);
    }

    // ---- the record board on the long wall opposite the windows
    const FVector Board(60.0, RoomHalfY, 0.0);
    if (Put(Owner, TEXT("schoolroom.blackboard"), FTransform(FRotator(0.0, 180.0, 0.0), Board + FVector(0.0, 0.0, 112.0), FVector(0.86, 1.0, 1.0))) == nullptr)
    {
        Slab(Owner, Board + FVector(-306.0, -6.0, 118.0), Board + FVector(306.0, 0.0, 280.0), Wood);
        Slab(Owner, Board + FVector(-298.0, -7.0, 126.0), Board + FVector(298.0, -5.0, 272.0), Black);
    }
    const double Face = RoomHalfY - 12.6;
    const FColor White(226, 226, 214), Faint(168, 176, 162);
    Chalk(Owner, TEXT("HIGHEST FLOOR OF EACH NATION"), FVector(300.0, Face, 262.0), -90.0f, 15.0f, White, false);
    Chalk(Owner, TEXT("USA\nIndia\nChina\nFrance\nRussia"), FVector(300.0, Face, 236.0), -90.0f, 17.0f, White, false);
    Chalk(Owner, TEXT("21\n20\n20\n20\n20"), FVector(196.0, Face, 236.0), -90.0f, 17.0f, White, false);
    Chalk(Owner, TEXT("FLOOR 1   THE CHALK YARD"), FVector(20.0, Face, 262.0), -90.0f, 15.0f, White, false);
    Score = Chalk(Owner, TEXT("alone, four fights\nno fall is a shame"), FVector(20.0, Face, 236.0), -90.0f, 14.0f, Faint, false);
    for (int32 I = 0; I < 14; ++I)
    {
        // Above the nations: fourteen brass strips. The lowest is ours.
        const double Z = 292.0 + (I / 7) * 11.0, X = 285.0 - (I % 7) * 86.0;
        UStaticMeshComponent* Strip = Slab(Owner, FVector(X - 38.0, RoomHalfY - 2.0, Z), FVector(X + 38.0, RoomHalfY, Z + 5.0), Brass);
        Strips.Add(Strip);
    }

    // ---- the rack, beside where the student begins
    const FVector Rack(-RoomHalfX, 150.0, 0.0);
    Slab(Owner, Rack + FVector(0.0, -110.0, 150.0), Rack + FVector(3.0, 110.0, 158.0), Wood);
    Slab(Owner, Rack + FVector(0.0, -110.0, 84.0), Rack + FVector(3.0, 110.0, 92.0), Wood);
    for (const double Y : {-60.0, 60.0}) Slab(Owner, Rack + FVector(0.0, Y - 2.0, 118.0), Rack + FVector(13.0, Y + 2.0, 124.0), Wood);
    Slab(Owner, Rack + FVector(0.0, -46.0, 80.0), Rack + FVector(30.0, 46.0, 84.0), Wood);
    Chalk(Owner, TEXT("BAMBOO   or   LAMP AND WEDGE"), Rack + FVector(3.5, 0.0, 176.0), 0.0f, 9.0f, FColor(60, 52, 44), true);
    if (UStaticMeshComponent* Stick = Put(Owner, TEXT("practice.padded_bamboo"), FTransform(FRotator(0.0, 0.0, 90.0), Rack + FVector(9.0, 0.0, 129.0)))) BambooInRack.Add(Stick);
    else BambooInRack.Add(AddShape(Owner, EShape::Tube, FTransform(FRotator(0.0, 0.0, 90.0), Rack + FVector(9.0, 0.0, 127.0), FVector(0.045, 0.045, 1.8)), Wood));
    if (UStaticMeshComponent* Lens = Put(Owner, TEXT("practice.lens_lamp"), FTransform(FRotator(0.0, -90.0, 0.0), Rack + FVector(15.0, -22.0, 84.0)))) LampInRack.Add(Lens);
    else LampInRack.Add(AddShape(Owner, EShape::Tube, FTransform(FRotator(90.0, 0.0, 0.0), Rack + FVector(15.0, -22.0, 98.0), FVector(0.24, 0.24, 0.26)), Steel));
    if (UStaticMeshComponent* Block = Put(Owner, TEXT("practice.wedge"), FTransform(FRotator(0.0, 0.0, 0.0), Rack + FVector(15.0, 22.0, 84.0)))) LampInRack.Add(Block);

    // ---- small things of a school wall
    Put(Owner, TEXT("schoolroom.clock_30"), FTransform(FRotator(0.0, 90.0, 0.0), FVector(RoomHalfX, 180.0, 290.0)));
    Put(Owner, TEXT("schoolroom.notice_board_120"), FTransform(FRotator(0.0, 90.0, 0.0), FVector(RoomHalfX, -300.0, 130.0)));
    Put(Owner, TEXT("schoolroom.chart_100"), FTransform(FRotator(0.0, 180.0, 0.0), FVector(-430.0, RoomHalfY, 135.0)));
    Put(Owner, TEXT("schoolroom.chart_100_b"), FTransform(FRotator(0.0, 180.0, 0.0), FVector(-560.0, RoomHalfY, 135.0)));
    Put(Owner, TEXT("schoolroom.switch_board"), FTransform(FRotator(0.0, 90.0, 0.0), FVector(RoomHalfX, 118.0, 125.0)));
    for (const double X : {-210.0, 210.0})
    {
        Put(Owner, TEXT("schoolroom.fan_body"), FTransform(FQuat::Identity, FVector(X, 0.0, RoomHeight)));
        if (UStaticMeshComponent* Blades = Put(Owner, TEXT("schoolroom.fan_blades"), FTransform(FQuat::Identity, FVector(X, 0.0, RoomHeight)))) Fans.Add(Blades);
    }
    Lights(Owner);
    SetRack(false, true);
}

void FHallRoom::Lights(AActor& Owner)
{
    const auto Start = [&Owner](USceneComponent* Part, const FVector& At, const FRotator& Way)
    {
        Part->SetMobility(EComponentMobility::Movable);
        Part->SetupAttachment(Owner.GetRootComponent());
        Part->SetRelativeLocationAndRotation(At, Way);
    };
    // Morning sun through the three windows, from outside and above.
    UDirectionalLightComponent* Sun = NewObject<UDirectionalLightComponent>(&Owner);
    Start(Sun, FVector::ZeroVector, FRotator(-34.0, 62.0, 0.0));
    Sun->SetIntensity(5200.0f);
    Sun->SetLightColor(FLinearColor(1.0f, 0.88f, 0.70f));
    Sun->SetVolumetricScatteringIntensity(1.6f);
    Sun->ForwardShadingPriority = 1;
    Sun->RegisterComponent();
    // Slate is nearly black. A soft light from over the student's shoulder falls on lighting channel 1, which only the mock-ups are on.
    UDirectionalLightComponent* Soft = NewObject<UDirectionalLightComponent>(&Owner);
    Start(Soft, FVector::ZeroVector, FRotator(-30.0, 30.0, 0.0));
    Soft->SetIntensity(420.0f);
    Soft->SetLightColor(FLinearColor(1.0f, 0.94f, 0.84f));
    Soft->SetLightingChannels(false, true, false);
    Soft->SetCastShadows(false);
    Soft->SetVolumetricScatteringIntensity(0.0f);
    Soft->SetIndirectLightingIntensity(0.0f);
    Soft->ForwardShadingPriority = 0;
    Soft->RegisterComponent();
    Fill = Soft;
    for (int32 I = 1; I < 7; I += 2)
    {
        const FVector Window(-RoomHalfX + HmAlongX * (I + 0.5), -RoomHalfY + 4.0, 166.0);
        URectLightComponent* Sky = NewObject<URectLightComponent>(&Owner);
        Start(Sky, Window, FRotator(-6.0, 90.0, 0.0));
        Sky->SetIntensityUnits(ELightUnits::Candelas);
        Sky->SetIntensity(230.0f);
        Sky->SetSourceWidth(180.0f);
        Sky->SetSourceHeight(124.0f);
        Sky->SetBarnDoorAngle(88.0f);
        Sky->SetAttenuationRadius(1500.0f);
        Sky->SetLightColor(FLinearColor(0.80f, 0.90f, 1.0f));
        Sky->SetCastShadows(false);
        Sky->SetVolumetricScatteringIntensity(0.4f);
        Sky->RegisterComponent();
        if (UMaterialInterface* Day = Glow(Owner, FLinearColor(420.0f, 470.0f, 520.0f, 1.0f)))
        {
            AddShape(Owner, EShape::Plane, FTransform(FRotator(0.0, 0.0, 90.0), Window + FVector(0.0, -120.0, 40.0), FVector(4.6, 3.4, 1.0)), Day, nullptr, false);
        }
    }
    // Two rows of lamps under the ceiling.
    int32 Number = 0;
    for (const double X : {-480.0, 0.0, 480.0})
    {
        for (const double Y : {-210.0, 210.0})
        {
            const FVector At(X + 60.0, Y, RoomHeight - 50.0);
            Put(Owner, TEXT("schoolroom.tube_light_120"), FTransform(FQuat::Identity, At));
            for (const double End : {-45.0, 45.0}) AddShape(Owner, EShape::Box, FTransform(FQuat::Identity, At + FVector(End, 0.0, 25.0), FVector(0.012, 0.012, 0.5)), Painted(Owner, FColor(60, 60, 60)), nullptr, false);
            if (UMaterialInterface* Tube = Glow(Owner, FLinearColor(1500.0f, 1560.0f, 1450.0f, 1.0f)))
            {
                AddShape(Owner, EShape::Box, FTransform(FQuat::Identity, At - FVector(0.0, 0.0, 9.2), FVector(1.12, 0.028, 0.018)), Tube, nullptr, false);
            }
            URectLightComponent* Lamp = NewObject<URectLightComponent>(&Owner);
            Start(Lamp, At - FVector(0.0, 0.0, 12.0), FRotator(-90.0, 0.0, 0.0));
            Lamp->SetIntensityUnits(ELightUnits::Candelas);
            Lamp->SetIntensity(400.0f);
            Lamp->SetSourceWidth(8.0f);
            Lamp->SetSourceHeight(118.0f);
            Lamp->SetAttenuationRadius(1300.0f);
            Lamp->SetLightColor(FLinearColor(1.0f, 0.95f, 0.86f));
            Lamp->SetCastShadows(Number == 2 || Number == 3); // the middle pair gives everybody a shadow to stand on
            Lamp->SetVolumetricScatteringIntensity(0.3f);
            Lamp->RegisterComponent();
            ++Number;
        }
    }
    URectLightComponent* Way = NewObject<URectLightComponent>(&Owner);
    Start(Way, FVector(RoomHalfX + 60.0, 0.0, 130.0), FRotator(0.0, 180.0, 0.0));
    Way->SetIntensityUnits(ELightUnits::Candelas);
    Way->SetIntensity(0.0f);
    Way->SetSourceWidth(130.0f);
    Way->SetSourceHeight(210.0f);
    Way->SetAttenuationRadius(900.0f);
    Way->SetLightColor(FLinearColor(0.94f, 1.0f, 0.88f));
    Way->SetCastShadows(false);
    Way->RegisterComponent();
    DoorLight = Way;

    UExponentialHeightFogComponent* Air = NewObject<UExponentialHeightFogComponent>(&Owner);
    Start(Air, FVector::ZeroVector, FRotator::ZeroRotator);
    Air->SetFogDensity(0.012f);
    Air->SetFogHeightFalloff(0.02f);
    Air->SetVolumetricFog(true);
    Air->SetVolumetricFogScatteringDistribution(0.35f);
    Air->SetVolumetricFogExtinctionScale(1.2f);
    Air->SetVolumetricFogDistance(1700.0f);
    Air->RegisterComponent();

    UPostProcessComponent* Eye = NewObject<UPostProcessComponent>(&Owner);
    Start(Eye, FVector::ZeroVector, FRotator::ZeroRotator);
    Eye->bUnbound = true;
    FPostProcessSettings& S = Eye->Settings;
    S.bOverride_AutoExposureMinBrightness = S.bOverride_AutoExposureMaxBrightness = true;
    S.AutoExposureMinBrightness = S.AutoExposureMaxBrightness = HmEv;
    S.bOverride_BloomIntensity = true;
    S.BloomIntensity = 0.35f;
    S.bOverride_VignetteIntensity = true;
    S.VignetteIntensity = 0.32f;
    S.bOverride_MotionBlurAmount = S.bOverride_MotionBlurMax = true;
    S.MotionBlurAmount = 0.18f;
    S.MotionBlurMax = 1.6f;
    Eye->RegisterComponent();
}

void FHallRoom::AimFill(const float ViewYaw)
{
    if (Fill.IsValid())
    {
        Fill->SetWorldRotation(FRotator(-30.0, ViewYaw + 34.0, 0.0));
    }
}

void FHallRoom::SetRack(const bool bBamboo, const bool bLamp)
{
    for (const auto& Part : BambooInRack) if (Part.IsValid()) Part->SetVisibility(bBamboo);
    for (const auto& Part : LampInRack) if (Part.IsValid()) Part->SetVisibility(bLamp);
}

void FHallRoom::SetScoreText(const FString& Lines)
{
    if (Score.IsValid())
    {
        Score->SetText(FText::FromString(Lines));
    }
}

void FHallRoom::Update(const float DeltaSeconds, const bool bReducedMotion)
{
    if (!bBuilt)
    {
        return;
    }
    Clock += DeltaSeconds;
    Door = FMath::FInterpConstantTo(Door, bDoorOpen ? 1.0f : 0.0f, DeltaSeconds, bDoorOpen ? 4.5f : 3.0f);
    const float Ease = Door * Door * (3.0f - 2.0f * Door);
    if (Leaf.IsValid())
    {
        // It swings away from the hall, round its hinge.
        const FVector Hinge(RoomHalfX + 14.0, -69.0, 0.0);
        const FTransform About = FTransform(-Hinge) * FTransform(FRotator(0.0, -104.0 * Ease, 0.0)) * FTransform(Hinge);
        Leaf->SetRelativeTransform(LeafShut * About);
    }
    if (WayOutDark.IsValid()) WayOutDark->SetVisibility(!bDoorOpen);
    if (WayOutLit.IsValid()) WayOutLit->SetVisibility(bDoorOpen);
    if (DoorLight.IsValid()) DoorLight->SetIntensity(420.0f * Ease);
    for (int32 I = 0; I < Fans.Num(); ++I)
    {
        if (Fans[I].IsValid()) Fans[I]->SetRelativeRotation(FRotator(0.0, FMath::Fmod(Clock * (bReducedMotion ? 60.0f : 330.0f) + 40.0f * I, 360.0f), 0.0));
    }
    // Now and then one of the thirteen marks on the board moves by a finger's breadth. Nobody knows why.
    if (Strips.Num() == 14 && !bReducedMotion)
    {
        const int32 Beat = static_cast<int32>(Clock / 23.0f);
        const int32 Which = 7 + (Beat * 5) % 7;
        const float In = FMath::Fmod(Clock, 23.0f);
        const float Lift = In < 1.6f && Beat > 0 ? 1.4f * FMath::Sin(In / 1.6f * UE_PI) : 0.0f;
        if (Strips[Which].IsValid() && (Lift > 0.0f || StripMove > 0.0f))
        {
            FVector At = Strips[Which]->GetRelativeLocation();
            At.Z += Lift - StripMove;
            Strips[Which]->SetRelativeLocation(At);
            StripMove = Lift;
        }
    }
}
} // namespace PWHall
