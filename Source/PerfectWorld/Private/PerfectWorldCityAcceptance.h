#pragma once

#include "PerfectWorldAcceptanceSubsystem.h"

namespace PWAcceptance
{
/** city_walk_river: from Main Road's south end over the canal bridge to Batala Ghat on foot, with pictures. Needs -PWCity. */
void AppendCityWalkRiverSteps(TArray<FStepDef>& OutSteps);
/** city_four_tiles: a camera visits every map tile, high and at street level; writes city_four_tiles.csv beside the result. Needs -PWCity. */
void AppendCityFourTilesSteps(TArray<FStepDef>& OutSteps);
/** city_views: fixed cameras on the canal, the river, streets and a narrow lane, by day, at dusk and at night; writes city_views.csv. Needs -PWCity. */
void AppendCityViewsSteps(TArray<FStepDef>& OutSteps);
} // namespace PWAcceptance
