#include "PerfectWorldHallEffects.h"

#include "Components/AudioComponent.h"
#include "Engine/World.h"
#include "Kismet/GameplayStatics.h"
#include "Misc/App.h"
#include "Sound/SoundAttenuation.h"
#include "Sound/SoundWaveProcedural.h"

// Every sound of the practice hall is worked out here from noise and a few ringing tones, once, when it is first asked for.
namespace
{
/** A sound being made: seconds of silence that recipes add to. */
class FHsTape
{
public:
    explicit FHsTape(const float Seconds) { Out.SetNumZeroed(FMath::CeilToInt32(Seconds * PWHall::SoundRate)); }

    /** Noise through a band: Low and High in Hz, both sliding to their end values; the shape is a quick rise and an exponential fall. */
    FHsTape& Hiss(const float At, const float Rise, const float Fall, const float Gain, float Low, float High, const float LowEnd = 0.0f, const float HighEnd = 0.0f, const int32 Seed = 1)
    {
        FRandomStream Random(Seed);
        float A = 0.0f, B = 0.0f;
        const int32 First = FMath::Max(0, static_cast<int32>(At * PWHall::SoundRate));
        const float Total = Rise + Fall * 5.0f;
        for (int32 I = First; I < Out.Num(); ++I)
        {
            const float T = static_cast<float>(I - First) / PWHall::SoundRate;
            if (T > Total) break;
            const float Share = T / Total;
            const float H = FMath::Lerp(High, HighEnd > 0.0f ? HighEnd : High, Share), L = FMath::Lerp(Low, LowEnd > 0.0f ? LowEnd : Low, Share);
            const float Noise = Random.FRandRange(-1.0f, 1.0f);
            A += (Noise - A) * (1.0f - FMath::Exp(-UE_TWO_PI * H / PWHall::SoundRate));
            B += (A - B) * (1.0f - FMath::Exp(-UE_TWO_PI * L / PWHall::SoundRate));
            Out[I] += (A - B) * Gain * (T < Rise ? T / FMath::Max(Rise, 0.0001f) : FMath::Exp(-(T - Rise) / Fall));
        }
        return *this;
    }
    /** A ringing tone that dies away; it may slide from Hz to HzEnd. */
    FHsTape& Ring(const float At, const float Hz, const float Fall, const float Gain, const float HzEnd = 0.0f, const float Rise = 0.001f)
    {
        const int32 First = FMath::Max(0, static_cast<int32>(At * PWHall::SoundRate));
        float Phase = 0.0f;
        for (int32 I = First; I < Out.Num(); ++I)
        {
            const float T = static_cast<float>(I - First) / PWHall::SoundRate;
            if (T > Rise + Fall * 7.0f) break;
            Phase += UE_TWO_PI * (HzEnd > 0.0f ? FMath::Lerp(HzEnd, Hz, FMath::Exp(-T * 14.0f)) : Hz) / PWHall::SoundRate;
            Out[I] += FMath::Sin(Phase) * Gain * FMath::Min(1.0f, T / Rise) * FMath::Exp(-T / Fall);
        }
        return *this;
    }
    TArray<int16> Done(const float Peak)
    {
        float Top = 0.0001f;
        for (const float V : Out) Top = FMath::Max(Top, FMath::Abs(V));
        TArray<int16> Samples;
        Samples.SetNumUninitialized(Out.Num());
        const int32 Tail = FMath::Min(Out.Num(), PWHall::SoundRate / 100);
        for (int32 I = 0; I < Out.Num(); ++I)
        {
            const float End = FMath::Min(1.0f, static_cast<float>(Out.Num() - 1 - I) / FMath::Max(Tail, 1)); // no click at the end
            Samples[I] = static_cast<int16>(FMath::Clamp(Out[I] / Top * Peak * End, -1.0f, 1.0f) * 32000.0f);
        }
        return Samples;
    }

private:
    TArray<float> Out;
};

/** A school hand bell: a strong low tone and the uneven upper ones of cast brass. */
void HsBell(FHsTape& Tape, const float At, const float Hz, const float Gain)
{
    Tape.Ring(At, Hz, 0.9f, Gain).Ring(At, Hz * 2.76f, 0.5f, Gain * 0.55f).Ring(At, Hz * 5.40f, 0.22f, Gain * 0.35f).Ring(At, Hz * 1.004f, 0.9f, Gain * 0.6f);
    Tape.Hiss(At, 0.001f, 0.006f, Gain, 2500.0f, 9000.0f);
}

TArray<int16> HsMake(const EPWHallSound Sound)
{
    switch (Sound)
    {
    case EPWHallSound::Swish: return FHsTape(0.28f).Hiss(0.0f, 0.07f, 0.045f, 1.0f, 500.0f, 2200.0f, 300.0f, 900.0f, 3).Done(0.42f);
    case EPWHallSound::SwishHeavy: return FHsTape(0.42f).Hiss(0.0f, 0.11f, 0.07f, 1.0f, 220.0f, 1300.0f, 140.0f, 500.0f, 5).Hiss(0.03f, 0.08f, 0.05f, 0.4f, 900.0f, 3000.0f, 500.0f, 1200.0f, 6).Done(0.6f);
    case EPWHallSound::Thud: return FHsTape(0.32f).Ring(0.0f, 150.0f, 0.06f, 1.0f, 70.0f).Hiss(0.0f, 0.001f, 0.022f, 1.3f, 150.0f, 1800.0f, 0.0f, 0.0f, 7).Done(0.75f);
    case EPWHallSound::Clack: return FHsTape(0.30f).Ring(0.0f, 640.0f, 0.03f, 0.8f).Ring(0.0f, 1130.0f, 0.02f, 0.5f).Ring(0.0f, 210.0f, 0.05f, 0.8f, 130.0f).Hiss(0.0f, 0.001f, 0.012f, 1.2f, 800.0f, 5000.0f, 0.0f, 0.0f, 9).Done(0.8f);
    case EPWHallSound::Crack: return FHsTape(0.55f).Hiss(0.0f, 0.001f, 0.02f, 1.6f, 900.0f, 7000.0f, 0.0f, 0.0f, 11).Ring(0.0f, 120.0f, 0.11f, 1.2f, 52.0f).Hiss(0.02f, 0.004f, 0.09f, 0.7f, 200.0f, 2400.0f, 0.0f, 900.0f, 12).Ring(0.0f, 900.0f, 0.03f, 0.4f).Done(0.95f);
    case EPWHallSound::Knock: return FHsTape(0.28f).Ring(0.0f, 380.0f, 0.03f, 1.0f).Ring(0.0f, 820.0f, 0.018f, 0.5f).Hiss(0.0f, 0.001f, 0.01f, 0.9f, 500.0f, 3500.0f, 0.0f, 0.0f, 13).Done(0.6f);
    case EPWHallSound::Parry: return FHsTape(0.8f).Ring(0.0f, 1320.0f, 0.16f, 0.7f).Ring(0.0f, 1985.0f, 0.12f, 0.5f).Ring(0.0f, 2960.0f, 0.07f, 0.35f).Ring(0.0f, 240.0f, 0.07f, 0.9f, 120.0f).Hiss(0.0f, 0.001f, 0.014f, 1.3f, 1200.0f, 8000.0f, 0.0f, 0.0f, 15).Done(0.85f);
    case EPWHallSound::GuardBreak: return FHsTape(0.5f).Ring(0.0f, 200.0f, 0.09f, 1.0f, 80.0f).Hiss(0.0f, 0.001f, 0.05f, 1.2f, 300.0f, 2600.0f, 0.0f, 700.0f, 17).Ring(0.03f, 500.0f, 0.05f, 0.5f, 260.0f).Done(0.85f);
    case EPWHallSound::Dodge: return FHsTape(0.34f).Hiss(0.0f, 0.05f, 0.05f, 0.8f, 250.0f, 1500.0f, 180.0f, 600.0f, 19).Hiss(0.14f, 0.002f, 0.03f, 0.6f, 120.0f, 700.0f, 0.0f, 0.0f, 20).Done(0.4f);
    case EPWHallSound::Step: return FHsTape(0.14f).Hiss(0.0f, 0.002f, 0.016f, 1.0f, 90.0f, 900.0f, 0.0f, 0.0f, 21).Ring(0.0f, 95.0f, 0.02f, 0.7f, 70.0f).Done(0.3f);
    case EPWHallSound::HeavyStep: return FHsTape(0.42f).Ring(0.0f, 78.0f, 0.09f, 1.2f, 46.0f).Hiss(0.0f, 0.003f, 0.05f, 0.9f, 90.0f, 900.0f, 0.0f, 0.0f, 23).Hiss(0.03f, 0.01f, 0.05f, 0.3f, 1500.0f, 5000.0f, 0.0f, 0.0f, 24).Done(0.75f);
    case EPWHallSound::Scrape: return FHsTape(0.34f).Hiss(0.0f, 0.09f, 0.045f, 1.0f, 1400.0f, 5200.0f, 1000.0f, 3400.0f, 25).Ring(0.04f, 2450.0f, 0.05f, 0.12f, 2100.0f, 0.03f).Done(0.45f);
    case EPWHallSound::Rattle:
    {
        FHsTape Tape(0.7f);
        for (int32 I = 0; I < 11; ++I) Tape.Hiss(0.012f + 0.052f * I + 0.004f * (I % 3), 0.001f, 0.008f, 0.6f + 0.05f * I, 1500.0f, 6000.0f, 0.0f, 0.0f, 30 + I).Ring(0.012f + 0.052f * I, 1250.0f + 170.0f * (I % 4), 0.012f, 0.35f);
        return Tape.Done(0.5f);
    }
    case EPWHallSound::Rumble: return FHsTape(2.4f).Hiss(0.0f, 0.12f, 0.45f, 1.0f, 28.0f, 260.0f, 0.0f, 170.0f, 41).Hiss(0.0f, 0.15f, 0.4f, 0.35f, 300.0f, 1500.0f, 0.0f, 700.0f, 42).Done(0.85f);
    case EPWHallSound::Skid: return FHsTape(0.9f).Hiss(0.0f, 0.03f, 0.17f, 1.0f, 500.0f, 3600.0f, 260.0f, 1200.0f, 43).Hiss(0.0f, 0.03f, 0.14f, 0.6f, 60.0f, 400.0f, 0.0f, 0.0f, 44).Done(0.65f);
    case EPWHallSound::Crash: return FHsTape(0.9f).Ring(0.0f, 92.0f, 0.14f, 1.3f, 40.0f).Hiss(0.0f, 0.001f, 0.06f, 1.5f, 200.0f, 4200.0f, 0.0f, 1400.0f, 45).Hiss(0.09f, 0.01f, 0.12f, 0.45f, 700.0f, 4200.0f, 0.0f, 2000.0f, 46).Done(0.95f);
    case EPWHallSound::Crumble:
    {
        FHsTape Tape(1.5f);
        FRandomStream Random(47);
        for (int32 I = 0; I < 34; ++I)
        {
            const float At = 1.15f * FMath::Square(Random.FRand());
            Tape.Hiss(At, 0.001f, Random.FRandRange(0.008f, 0.03f), Random.FRandRange(0.3f, 1.0f), 400.0f, Random.FRandRange(1800.0f, 6000.0f), 0.0f, 0.0f, 50 + I).Ring(At, Random.FRandRange(300.0f, 1100.0f), 0.018f, 0.25f);
        }
        return Tape.Hiss(0.0f, 0.02f, 0.2f, 0.5f, 60.0f, 700.0f, 0.0f, 0.0f, 48).Done(0.8f);
    }
    case EPWHallSound::Bell: { FHsTape Tape(2.6f); HsBell(Tape, 0.0f, 860.0f, 1.0f); return Tape.Done(0.6f); }
    case EPWHallSound::BellLow: { FHsTape Tape(3.2f); HsBell(Tape, 0.0f, 620.0f, 1.0f); HsBell(Tape, 0.42f, 620.0f, 0.8f); return Tape.Done(0.65f); }
    case EPWHallSound::Shutter: return FHsTape(0.4f).Ring(0.0f, 1700.0f, 0.02f, 0.6f).Hiss(0.0f, 0.001f, 0.01f, 1.0f, 1500.0f, 7000.0f, 0.0f, 0.0f, 61).Hiss(0.05f, 0.02f, 0.06f, 0.4f, 2500.0f, 8000.0f, 0.0f, 0.0f, 62).Done(0.5f);
    case EPWHallSound::Wood: return FHsTape(0.36f).Ring(0.0f, 290.0f, 0.045f, 1.0f).Ring(0.0f, 610.0f, 0.03f, 0.5f).Hiss(0.0f, 0.001f, 0.014f, 1.0f, 200.0f, 2600.0f, 0.0f, 0.0f, 63).Ring(0.1f, 270.0f, 0.03f, 0.5f).Done(0.65f);
    case EPWHallSound::PinDrop: return FHsTape(0.9f).Ring(0.0f, 2350.0f, 0.10f, 0.7f).Ring(0.0f, 3720.0f, 0.06f, 0.4f).Ring(0.22f, 2350.0f, 0.07f, 0.45f).Ring(0.36f, 2350.0f, 0.05f, 0.3f).Ring(0.44f, 2350.0f, 0.04f, 0.2f).Done(0.55f);
    case EPWHallSound::Hurt: return FHsTape(0.36f).Ring(0.0f, 120.0f, 0.08f, 1.2f, 55.0f).Hiss(0.0f, 0.002f, 0.04f, 0.9f, 80.0f, 900.0f, 0.0f, 0.0f, 65).Done(0.85f);
    case EPWHallSound::Door: return FHsTape(0.8f).Hiss(0.0f, 0.12f, 0.08f, 0.5f, 300.0f, 1900.0f, 0.0f, 0.0f, 67).Ring(0.02f, 330.0f, 0.10f, 0.18f, 430.0f, 0.05f).Ring(0.34f, 130.0f, 0.07f, 1.0f, 80.0f).Hiss(0.34f, 0.001f, 0.03f, 0.9f, 150.0f, 2000.0f, 0.0f, 0.0f, 68).Done(0.6f);
    default: return FHsTape(0.05f).Done(0.0f);
    }
}
} // namespace

const TArray<int16>& PWHall::SoundSamples(const EPWHallSound Sound)
{
    static TArray<int16> Made[static_cast<int32>(EPWHallSound::Count) + 1];
    const int32 Index = FMath::Clamp(static_cast<int32>(Sound), 0, static_cast<int32>(EPWHallSound::Count));
    if (Made[Index].IsEmpty())
    {
        Made[Index] = HsMake(Sound);
    }
    return Made[Index];
}

void UPWHallEffects::Play(const EPWHallSound Sound, const FVector& At, const float Volume, const float Pitch)
{
    UWorld* World = GetWorld();
    if (World == nullptr || !FApp::CanEverRenderAudio() || World->GetAudioDeviceRaw() == nullptr || Playing.Num() > 28)
    {
        return;
    }
    const TArray<int16>& Samples = PWHall::SoundSamples(Sound);
    USoundWaveProcedural* Wave = NewObject<USoundWaveProcedural>(this);
    Wave->SetSampleRate(PWHall::SoundRate);
    Wave->NumChannels = 1;
    Wave->Duration = static_cast<float>(Samples.Num()) / PWHall::SoundRate;
    Wave->SoundGroup = SOUNDGROUP_Effects;
    Wave->bLooping = false;
    Wave->QueueAudio(reinterpret_cast<const uint8*>(Samples.GetData()), Samples.Num() * static_cast<int32>(sizeof(int16)));
    if (UAudioComponent* Voice = UGameplayStatics::SpawnSoundAtLocation(this, Wave, At, FRotator::ZeroRotator, Volume, Pitch, 0.0f, Room))
    {
        Playing.Add({Voice, Wave->Duration / FMath::Max(Pitch, 0.2f) + 0.1f});
    }
}
