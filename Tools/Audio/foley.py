"""Padded practice, shoes and UI: original analytic pressure models."""
import itertools

import numpy as np

from audio_dsp import add_at, envelope, impact, modes, noise, timebase


def evenly_spaced(centres):
    """True if any three folds sit at near-equal intervals, heard as a pulse."""
    for a, b, c in itertools.combinations(centres, 3):
        if abs((c-b) - (b-a)) < 0.3 * min(b-a, c-b):
            return True
    return False


def cloth(rng, seconds, pitch=1):
    x = np.zeros(len(timebase(seconds)))
    # Independent folds: timing, width, colour and pressure all vary. No LFO.
    span = min(seconds * 0.65, 0.36)
    count = rng.integers(3, 6)
    reach = max(0.04, span - 0.085)
    for _ in range(20):
        lengths = rng.uniform(0.018, 0.085, count)
        gaps = rng.permutation(1.7 ** np.arange(count-1)) * rng.uniform(0.85, 1.15, count-1)
        starts = 0.006 + reach * np.concatenate(([0], np.cumsum(gaps))) / gaps.sum()
        if not evenly_spaced(starts + lengths/2):
            break
    for start, length in zip(starts, lengths):
        tt = timebase(length)
        burst = noise(rng, length, rng.uniform(350, 1300) * pitch,
                      rng.uniform(2100, 6500) * pitch)
        burst *= np.sin(np.pi * tt / length) ** rng.uniform(1.1, 2.8)
        add_at(x, burst, start, rng.uniform(0.3, 0.65))
    return x


def foot(rng, seconds, surface, running=False, pitch=1):
    base, decay, bright, material, firm = {
        "concrete": (240, 0.045, 3000, "stone", 0.18),
        "earth": (95, 0.065, 1500, "wood", 0.07),
        "stone": (590, 0.075, 4200, "stone", 0.42),
        "wood": (165, 0.14, 2500, "wood", 0.65),
    }[surface]
    base *= pitch * rng.uniform(0.88, 1.12)
    x = impact(rng, seconds, base, decay, bright * pitch, material, firm)
    toe = impact(rng, seconds * 0.6, base * 1.35, decay * 0.6,
                 bright * 1.3, material, firm * 0.4)
    add_at(x, toe, rng.uniform(0.018, 0.04) if running else rng.uniform(0.04, 0.08), 0.35)
    t = timebase(seconds)
    grit = noise(rng, seconds, 750, bright) * envelope(t, 0.065, 0.003)
    x += (0.3 if surface == "earth" else 0.08) * grit
    return x


def synthesize(spec, variation, rng):
    name = spec["id"]
    seconds = spec["seconds"]
    t = timebase(seconds)
    # Deliberate systematic pitch/timing differences supplement seeded detail.
    pitch = (0.78 + 0.13 * variation) * rng.uniform(0.94, 1.06)
    if name.startswith("movement.walk_") or name.startswith("movement.run_"):
        return foot(rng, seconds, name.rsplit("_", 1)[1], ".run_" in name, pitch)
    if name == "movement.cloth":
        return cloth(rng, seconds, pitch)
    if name == "movement.landing":
        x = foot(rng, seconds, "earth", True, pitch)
        add_at(x, foot(rng, seconds * 0.8, "earth", True, pitch * 0.8), 0.035, 0.75)
        return x + 0.12 * cloth(rng, seconds, pitch)
    if name.startswith("combat.whoosh"):
        heavy = name.endswith("heavy")
        gust = noise(rng, seconds, 150 * pitch, (1600 if heavy else 2800) * pitch)
        gesture = spec.get("gesture_seconds", seconds)
        center = gesture * rng.uniform(0.38, 0.58)
        width = gesture * (0.19 if heavy else 0.15)
        swing = np.exp(-0.5 * ((t - center) / width) ** 2)
        return gust * swing + 0.08 * cloth(rng, seconds, pitch)
    if name in ("combat.body_light", "combat.body_heavy", "combat.guard",
                "combat.parry", "combat.guard_broken"):
        heavy = name.endswith("heavy") or name.endswith("broken")
        parry = name.endswith("parry")
        guarded = name.endswith("guard")
        base = (580 if parry else 220 if guarded else 80 if heavy else 125) * pitch
        decay = 0.11 if parry else 0.06 if guarded else 0.085 if heavy else 0.05
        x = impact(rng, seconds, base, decay, (5200 if parry else 1500) * pitch,
                   firmness=0.85 if parry else 0.32 if guarded else 0.07,
                   # Padding damps the torso: a long resonance beats with the thud.
                   ring=0.35 if name.startswith("combat.body") else 1.0)
        add_at(x, cloth(rng, 0.17, pitch), 0.003, 0.08)
        if parry:
            add_at(x, modes(rng, 0.3, base * 1.42, 0.06), 0.027, 0.3)
        if name.endswith("broken"):
            for pos, gain in [(0.04, 0.45), (0.11, 0.24)]:
                add_at(x, impact(rng, 0.3, 240 * pitch, 0.05), pos, gain)
        return x
    if name == "combat.dodge":
        x = foot(rng, seconds, "earth", True, pitch)
        x += 0.7 * cloth(rng, seconds, pitch)
        scrape = noise(rng, seconds, 400 * pitch, 2400 * pitch)
        return x + scrape * envelope(t, 0.17, 0.012) * 0.3
    if name == "combat.stamina_empty":
        # Mouth air and chest turbulence, irregular pressure; no voiced source.
        slow_t = np.linspace(0, seconds, 19)
        pressure = np.interp(t, slow_t, rng.uniform(0.68, 1.13, len(slow_t)))
        exhale = np.exp(-((t - 0.34) / 0.17) ** 2)
        inhale = 0.3 * np.exp(-((t - 0.96) / 0.14) ** 2)
        chest = noise(rng, seconds, 100 * pitch, 650 * pitch)
        mouth = noise(rng, seconds, 850 * pitch, 3600 * pitch)
        return pressure * ((0.55*chest + mouth)*exhale + (0.3*chest + mouth)*inhale)
    if name in ("combat.touch", "combat.bout_start", "combat.bout_end"):
        count = {"combat.touch": 1, "combat.bout_start": 2, "combat.bout_end": 3}[name]
        x = np.zeros(len(t))
        for i in range(count):
            clap = impact(rng, 0.38, 690, 0.065, 3200, firmness=0.85)
            add_at(x, clap, i * 0.27, 1 - 0.08 * i)
        return x
    if name.startswith("ui."):
        base = {"ui.confirm": 430, "ui.back": 270,
                "ui.refuse": 180, "ui.notice": 860}[name]
        if name == "ui.refuse":
            x = impact(rng, seconds, base, 0.018, 650, firmness=0.35)
            add_at(x, impact(rng, 0.25, base * 0.94, 0.02, 600, firmness=0.3),
                   rng.uniform(0.1, 0.13), 0.65)
            return x
        x = impact(rng, seconds, base, 0.045, 1800, firmness=0.8)
        return x
    raise ValueError(f"Unhandled sound: {name}")
