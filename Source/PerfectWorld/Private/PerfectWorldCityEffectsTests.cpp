#include "PerfectWorldCityEffects.h"

#include "Misc/AutomationTest.h"
#include "PerfectWorldPresentationSettings.h"

#if WITH_DEV_AUTOMATION_TESTS

namespace
{
constexpr EAutomationTestFlags EtFlags = EAutomationTestFlags::EditorContext | EAutomationTestFlags::ProductFilter;
}

IMPLEMENT_SIMPLE_AUTOMATION_TEST(FPWCityLooksTest, "PerfectWorld.CityFx.Looks", EtFlags)

bool FPWCityLooksTest::RunTest(const FString&)
{
    using namespace PWCityLook;
    // Nothing may jump while one watches: a tenth of a degree of sun changes the exposure by less than a tenth of a stop.
    for (const bool bMorning : {true, false})
    {
        for (const int32 Month : {2, 4, 7, 12})
        {
            for (const float Overcast : {0.0f, 1.0f})
            {
                FLook Before = At({-18.0, bMorning, Month, Overcast});
                for (double Sun = -17.9; Sun <= 88.0; Sun += 0.1)
                {
                    const FLook Now = At({Sun, bMorning, Month, Overcast});
                    if (FMath::Abs(Now.EvMin - Before.EvMin) > 0.2f || FMath::Abs(Now.EvMax - Before.EvMax) > 0.2f || FMath::Abs(Now.WhiteTemp - Before.WhiteTemp) > 120.0f)
                    {
                        AddError(FString::Printf(TEXT("the look jumps at sun %.1f, month %d, overcast %.0f, %s"), Sun, Month, Overcast, bMorning ? TEXT("morning") : TEXT("evening")));
                        return false;
                    }
                    if (Now.EvMin > Now.EvMax || Now.Haze.R < 0.0f || Now.FogDensity <= 0.0f)
                    {
                        AddError(FString::Printf(TEXT("the look is not usable at sun %.1f"), Sun));
                        return false;
                    }
                    Before = Now;
                }
            }
        }
    }
    TestTrue(TEXT("night is metered darker than noon"), FixedEv(Key(EKey::Night)) < FixedEv(Key(EKey::Noon)) - 5.0f);
    TestTrue(TEXT("the blue hour lies between them"), FixedEv(Key(EKey::Blue)) > FixedEv(Key(EKey::Night)) && FixedEv(Key(EKey::Blue)) < FixedEv(Key(EKey::GoldenLow)));
    TestTrue(TEXT("the sky gives more light the higher the sun"), PWCityFx::SkyLux(-12.0) < PWCityFx::SkyLux(-3.0) && PWCityFx::SkyLux(-3.0) < PWCityFx::SkyLux(6.0) && PWCityFx::SkyLux(6.0) < PWCityFx::SkyLux(60.0));
    return true;
}

IMPLEMENT_SIMPLE_AUTOMATION_TEST(FPWCityWeatherTest, "PerfectWorld.CityFx.Weather", EtFlags)

bool FPWCityWeatherTest::RunTest(const FString&)
{
    using namespace PWCityFx;
    int32 Monsoon = 0, Winter = 0, Dry = 0;
    for (int32 Day = 1; Day <= 365; ++Day)
    {
        bool bRain = false;
        for (double Minute = 0.0; Minute < 1440.0; Minute += 10.0)
        {
            const FWeather Now = WeatherAt(Day, Minute), Again = WeatherAt(Day, Minute);
            TestTrue(TEXT("the same evening always has the same rain"), Now.Rain == Again.Rain && Now.Wet == Again.Wet);
            bRain |= Now.Rain > 0.2f;
            Dry += Now.Rain > 0.3f && Now.Wet < 0.1f ? 1 : 0;
        }
        Monsoon += bRain && Day >= 170 && Day <= 260 ? 1 : 0;
        Winter += bRain && (Day < 80 || Day > 300) ? 1 : 0;
    }
    TestTrue(FString::Printf(TEXT("it rains on many monsoon days (%d of 91)"), Monsoon), Monsoon > 35 && Monsoon < 80);
    TestEqual(TEXT("winter days without rain"), Winter, 0);
    TestEqual(TEXT("moments of rain on dry ground"), Dry, 0);
    const FWeather Eve = WeatherAt(200, 1439.0), Next = WeatherAt(201, 0.0);
    TestTrue(TEXT("midnight changes nothing"), FMath::Abs(Eve.Wet - Next.Wet) < 0.05f);
    return true;
}

IMPLEMENT_SIMPLE_AUTOMATION_TEST(FPWCityMirrorTest, "PerfectWorld.CityFx.Mirror", EtFlags)

bool FPWCityMirrorTest::RunTest(const FString&)
{
    using namespace PWCityFx;
    FVector Eye;
    FRotator Look;
    MirrorView(FVector(100.0, 200.0, 350.0), FRotator(-12.0, 40.0, 0.0), 100.0, Eye, Look);
    TestEqual(TEXT("as far under the water as the eye is over it"), Eye, FVector(100.0, 200.0, -150.0));
    // The ray to a lamp and the ray to its picture in the water meet the water in one point.
    const FVector Forward = FRotator(-12.0, 40.0, 0.0).Vector(), Under = Look.Vector();
    TestTrue(TEXT("the two views are each other's picture"), Under.Equals(FVector(Forward.X, Forward.Y, -Forward.Z), 1.0e-6));
    TestEqual(TEXT("far away nothing is mirrored"), PickMirror(FVector2D(9.0e6, 9.0e6), INDEX_NONE), INDEX_NONE);
    for (int32 I = 0; I < MirrorSites().Num(); ++I)
    {
        TestEqual(FString::Printf(TEXT("%s is chosen beside its own water"), MirrorSites()[I].Name), PickMirror(MirrorSites()[I].At, INDEX_NONE), I);
    }
    return true;
}

IMPLEMENT_SIMPLE_AUTOMATION_TEST(FPWCityComfortTest, "PerfectWorld.CityFx.Comfort", EtFlags)

bool FPWCityComfortTest::RunTest(const FString&)
{
    using namespace PWCityFx;
    TestEqual(TEXT("looking round slowly in first person never blurs"), MotionBlurFor(30.0, true), 0.0f);
    TestTrue(TEXT("a passing tram blurs a little"), MotionBlurFor(0.0, true) > 0.1f && MotionBlurFor(0.0, true) <= 0.3f);
    TestTrue(TEXT("turning in third person blurs less than moving things"), MotionBlurFor(90.0, false) < MotionBlurFor(0.0, false));
    for (int32 I = 0; I < EffectCount; ++I)
    {
        const EEffect Which = static_cast<EEffect>(I);
        for (int32 Level = 2; Level <= 3; ++Level)
        {
            TestTrue(FString::Printf(TEXT("%s reaches no less at a higher level"), EffectName(Which)), ReachOf(Which, Level) >= ReachOf(Which, Level - 1));
        }
    }
    // The setting is read, never written: this test must not change the player's own file.
    const bool bAllowed = !UPerfectWorldPresentationSettings::Get().IsReducedMotion() && UPerfectWorldPresentationSettings::Get().IsMotionBlurAllowed();
    TestEqual(TEXT("reduced motion and the option decide about blur"), LevelOf(EEffect::MotionBlur) > 0, bAllowed);
    return true;
}

#endif
