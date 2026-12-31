#include "PerfectWorldPresentationSettings.h"

#include "Misc/ConfigCacheIni.h"

UPerfectWorldPresentationSettings& UPerfectWorldPresentationSettings::Get()
{
    return *GetMutableDefault<UPerfectWorldPresentationSettings>();
}

void UPerfectWorldPresentationSettings::SetReducedMotion(bool bValue)
{
    if (bReducedMotion == bValue) return;
    bReducedMotion = bValue;
    OnMotionChanged.Broadcast();
    // Explicit user destination: never writes project defaults or a character save.
    SaveConfig(CPF_Config, *GGameUserSettingsIni);
}

void UPerfectWorldPresentationSettings::SetMotionBlurAllowed(const bool bValue) // RENEW-FX hook
{
    if (bMotionBlur == bValue) return;
    bMotionBlur = bValue;
    SaveConfig(CPF_Config, *GGameUserSettingsIni);
}
