#pragma once

#include "PerfectWorldAcceptanceSubsystem.h"

namespace PWAcceptance
{
/** status_windows: every status window at 1920x1080, 853x480 and 1280x720 with 150% text, by keyboard and by gamepad keys (order SP-7a). */
void AppendStatusWindowSteps(TArray<FStepDef>& OutSteps);
} // namespace PWAcceptance
