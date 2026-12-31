#pragma once

#include "PerfectWorldAcceptanceSubsystem.h"

namespace PWAcceptance
{
/**
 * renew_effects: fixed cameras in the four places of the renewed city, each effect off and on, with the graphics card's time for each picture in
 * renew_effects.csv. Needs -PWCity. -PWFxShots=<name parts, comma separated> takes only the pictures whose name holds one of the parts.
 */
void AppendRenewEffectsSteps(TArray<FStepDef>& OutSteps);
} // namespace PWAcceptance
