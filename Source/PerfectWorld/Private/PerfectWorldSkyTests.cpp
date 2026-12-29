
// The sun's path over Kolkata and the exposure it asks for. Pure arithmetic: no world is needed.
// Run in the editor under "PerfectWorld.Sky".

#include "Misc/AutomationTest.h"

#if WITH_DEV_AUTOMATION_TESTS

#include "PerfectWorldSky.h"

IMPLEMENT_SIMPLE_AUTOMATION_TEST(FPWSkySunPathTest, "PerfectWorld.Sky.SunPath", EAutomationTestFlags::EditorContext | EAutomationTestFlags::EngineFilter)
bool FPWSkySunPathTest::RunTest(const FString& Parameters)
{
    using namespace PWSky;
    constexpr int32 OpeningDay = 153; // 2 June
    constexpr int32 Midwinter = 355;

    // Almanac: on 2 June the sun rises over Kolkata at about 04:52 and sets at about 18:17 Indian time.
    TestTrue(TEXT("dark at 04:30"), SunOverKolkata(OpeningDay, 270).Elevation < 0.0);
    TestTrue(TEXT("up at 05:10"), SunOverKolkata(OpeningDay, 310).Elevation > 0.0);
    TestTrue(TEXT("up at 18:00"), SunOverKolkata(OpeningDay, 1080).Elevation > 0.0);
    TestTrue(TEXT("down at 18:35"), SunOverKolkata(OpeningDay, 1115).Elevation < 0.0);
    TestTrue(TEXT("nearly overhead at noon in June"), SunOverKolkata(OpeningDay, 700).Elevation > 85.0);
    TestTrue(TEXT("lower at noon in December"), FMath::IsNearlyEqual(SunOverKolkata(Midwinter, 700).Elevation, 44.0, 2.0));

    const FSunPosition Morning = SunOverKolkata(OpeningDay, 450);
    TestTrue(TEXT("rises in the east"), Morning.Azimuth > 45.0 && Morning.Azimuth < 100.0);
    const FVector Light = LightDirection(Morning);
    TestTrue(TEXT("morning light travels west (-X) and down"), Light.X < -0.5 && Light.Z < 0.0);
    TestTrue(TEXT("evening light travels east (+X)"), LightDirection(SunOverKolkata(OpeningDay, 1020)).X > 0.5);
    TestTrue(TEXT("winter midday light comes from the south (+Y)"), LightDirection(SunOverKolkata(Midwinter, 700)).Y < -0.5);
    TestTrue(TEXT("unit length"), FMath::IsNearlyEqual(Light.Size(), 1.0, 1.0e-6));

    const FExposureRange Noon = ExposureFor(60.0);
    const FExposureRange Night = ExposureFor(-30.0);
    TestTrue(TEXT("ranges are ordered"), Noon.Min < Noon.Max && Night.Min < Night.Max);
    TestTrue(TEXT("night is allowed to be darker"), Night.Min < Noon.Min && Night.Max < Noon.Max);
    return true;
}

#endif
