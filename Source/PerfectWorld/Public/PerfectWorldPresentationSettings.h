#pragma once

#include "CoreMinimal.h"
#include "UObject/Object.h"
#include "PerfectWorldPresentationSettings.generated.h"

/** User comfort preference, independent of a life/save slot and available before a world exists. */
UCLASS(Config=GameUserSettings)
class PERFECTWORLD_API UPerfectWorldPresentationSettings : public UObject
{
    GENERATED_BODY()
public:
    static UPerfectWorldPresentationSettings& Get();
    bool IsReducedMotion() const { return bReducedMotion; }
    void SetReducedMotion(bool bValue);
    /** RENEW-FX hook: light blur of moving things in the open city. Reduced motion turns it off whatever this says. */
    bool IsMotionBlurAllowed() const { return bMotionBlur; }
    void SetMotionBlurAllowed(bool bValue);
    DECLARE_MULTICAST_DELEGATE(FMotionChanged);
    FMotionChanged OnMotionChanged;

private:
    UPROPERTY(Config)
    bool bReducedMotion = false;
    UPROPERTY(Config)
    bool bMotionBlur = true; // RENEW-FX hook
};
