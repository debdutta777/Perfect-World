#pragma once

#include "PerfectWorldAcceptanceSubsystem.h"

namespace PWAcceptance
{
/** practice_hall: from the title through the marked row; bamboo, keyboard and mouse; all four fights, the score and the way back to the title. */
void AppendPracticeHallSteps(TArray<FStepDef>& OutSteps);
/** practice_hall_lamp: started with -PWPracticeHall; lamp and wedge, a controller; not one strike. */
void AppendPracticeHallLampSteps(TArray<FStepDef>& OutSteps);
/** practice_hall_falls: started with -PWPracticeHall; a student who only stands there falls four times, is shown the end, and begins again. */
void AppendPracticeHallFallsSteps(TArray<FStepDef>& OutSteps);
}
