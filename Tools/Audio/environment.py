"""Original household objects and periodic stereo lane soundscapes."""
import numpy as np

from audio_dsp import RATE, add_at, envelope, impact, modes, noise, timebase


def motor(rng, seconds, kind):
    t = timebase(seconds)
    if kind == "kettle":
        x = noise(rng, seconds, 500, 6500) * 0.19
        for _ in range(round(seconds * 12)):
            bubble = impact(rng, 0.1, rng.uniform(240, 900), 0.012, 1700, firmness=0.2)
            add_at(x, bubble, rng.uniform(0, seconds), rng.uniform(0.06, 0.2), wrap=True)
        return x
    # All frequencies complete an integer number of cycles per loop.
    if kind == "fan":
        wash = noise(rng, seconds, 35, 900)
        blades = 0.65 + 0.25 * np.sin(2 * np.pi * 3.25 * t)
        x = 0.3 * wash * blades
        return x + 0.17 * np.sin(2 * np.pi * 100 * t) + 0.06 * np.sin(2 * np.pi * 150 * t)
    x = 0.5 * np.sin(2 * np.pi * 100 * t) + 0.15 * np.sin(2 * np.pi * 50 * t)
    x += 0.12 * np.sin(2 * np.pi * 200 * t) + 0.025 * noise(rng, seconds, 1000, 5500)
    return x


def horn(rng, seconds):
    t = timebase(seconds)
    phase = 2 * np.pi * (370 * t + 1.8 * np.sin(2 * np.pi * 3.7 * t))
    # Reed pressure, low-passed by distance; intentionally subdued.
    x = np.sin(phase) + 0.23 * np.sin(phase * 2) + 0.08 * np.sin(phase * 3)
    x += 0.06 * noise(rng, seconds, 150, 1700)
    return x * envelope(t, 0.25, 0.065)


def bird(rng):
    seconds = rng.uniform(0.14, 0.32)
    t = timebase(seconds)
    f = rng.uniform(2100, 4100)
    slope = rng.uniform(-3500, 5000)
    phase = 2 * np.pi * (f * t + slope * t*t / 2 + 9 * np.sin(2*np.pi*24*t) / (2*np.pi*24))
    x = np.sin(phase) + 0.14 * noise(rng, seconds, 2000, 6000)
    return x * np.sin(np.pi * t / seconds) ** 2


def ambience(spec, rng):
    seconds, name = spec["seconds"], spec["id"]
    t = timebase(seconds)
    common = noise(rng, seconds, 35, 900)
    x = np.column_stack([0.4*common + 0.22*noise(rng, seconds, 45, 1400)
                         for _ in range(2)])
    if name.endswith("room"):
        x *= 0.35
        for ch in range(2):
            x[:, ch] += 0.08 * np.sin(2*np.pi*100*t + ch*0.7)
        return x
    # Random, broad traffic swells; no articulated speech or continuous music.
    for _ in range(10 if "midday" in name else 6):
        length = rng.uniform(2, 5)
        event = noise(rng, length, 45, rng.uniform(500, 1100))
        event *= np.sin(np.linspace(0, np.pi, len(event))) ** 2
        add_at(x, event, rng.uniform(0, seconds), rng.uniform(0.18, 0.5), rng.uniform(0.1, 0.9), True)
    if "morning" in name:
        for _ in range(30):
            add_at(x, bird(rng), rng.uniform(0, seconds), rng.uniform(0.04, 0.12), rng.uniform(0, 1), True)
    if "night" in name:
        for _ in range(180):
            length = rng.uniform(0.045, 0.1)
            tt = timebase(length)
            insect = np.sin(2*np.pi*rng.uniform(3600, 5700)*tt)
            insect *= np.sin(np.linspace(0, np.pi, len(tt))) ** 2
            add_at(x, insect, rng.uniform(0, seconds), rng.uniform(0.035, 0.11), rng.uniform(0, 1), True)
    else:
        for _ in range(14):
            clatter = impact(rng, 0.35, rng.uniform(330, 780), 0.045, 1800, "metal", 0.35)
            add_at(x, clatter, rng.uniform(0, seconds), rng.uniform(0.015, 0.055), rng.uniform(0, 1), True)
    return x


def synthesize(spec, variation, rng):
    name, seconds = spec["id"], spec["seconds"]
    if name.startswith("ambience."):
        return ambience(spec, rng)
    t = timebase(seconds)
    if name in ("world.kettle", "world.fan", "world.tube_hum"):
        return motor(rng, seconds, name.split(".")[1])
    if name == "world.auto_horn":
        return horn(rng, seconds)
    if name in ("world.calling_bell", "world.bicycle_bell"):
        bicycle = "bicycle" in name
        base = 2150 if bicycle else 930
        x = modes(rng, seconds, base, 0.38 if bicycle else 0.25, "metal")
        for pos in ([0.075] if bicycle else [0.07, 0.14, 0.21, 0.28]):
            add_at(x, modes(rng, seconds * 0.6, base, 0.24, "metal"), pos, 0.45)
        return x + 0.03 * noise(rng, seconds, 700, 7000) * envelope(t, 0.025)
    if name == "world.latch":
        x = impact(rng, seconds, 1200, 0.04, 5800, "metal", 0.55)
        add_at(x, modes(rng, 0.18, 1700, 0.025, "metal"), 0.075, 0.4)
        return x
    if name.startswith("world.door_"):
        opening = name.endswith("open")
        x = impact(rng, seconds, 120, 0.13, 1200, firmness=0.8)
        friction = noise(rng, seconds, 180, 2100) * envelope(t, 0.43 if opening else 0.11, 0.025)
        rubbing = np.sin(2*np.pi*(265*t + 13*t*t)) * envelope(t, 0.35, 0.018)
        return x + (0.4 if opening else 0.12) * friction + 0.07 * rubbing
    if name.startswith("world.shutter_"):
        x = noise(rng, seconds, 180, 4200)
        x *= np.sin(np.pi*t/seconds) ** 1.5 * (0.18 + 0.12*np.sin(2*np.pi*18*t)**2)
        down = name.endswith("down")
        for i, pos in enumerate(np.arange(0, seconds - 0.12, 0.11)):
            rattle = impact(rng, 0.22, rng.uniform(220, 450), 0.055, 3500, "metal", 0.6)
            gain = (0.5 + 0.4*pos/seconds) if down else (0.9 - 0.4*pos/seconds)
            add_at(x, rattle, pos, gain)
        return x
    raise ValueError(f"Unhandled world sound: {name}")
