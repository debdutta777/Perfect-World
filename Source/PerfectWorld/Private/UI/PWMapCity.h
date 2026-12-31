#pragma once

#include "CoreMinimal.h"
#include "LaneMapView.h"

struct FGeometry;
class FSlateRect;
class FSlateWindowElementList;
class UWorld;

/** The real city under the lane's own map (-PWCity). Without the city nothing here is called. */
namespace PWMap
{
/** Metres shown shrink into a wider view as the player leaves the invented parcel: 25 m from the centre inside it, 90 m in the city. */
double CityViewRadiusCm(PerfectWorld::LaneMap::Point PlayerCm);

/** Ground, water, streets and houses round the view's centre, in one draw. Returns the number of triangles. */
int32 PaintCity(const UWorld* World, const PerfectWorld::LaneMap::View& View, const FVector2f& WidgetSize, const FGeometry& Geometry, FSlateWindowElementList& Elements,
                int32 Layer, const FLinearColor& Tint);
} // namespace PWMap
