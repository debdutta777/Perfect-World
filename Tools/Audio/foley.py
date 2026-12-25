"""Padded practice, shoes and UI: original analytic pressure models."""
import numpy as np

from audio_dsp import add_at, envelope, impact, modes, noise, timebase


def cloth(rng, seconds, pitch=1):
    t = timebase(seconds)
    scrape = noise(rng, seconds, 650 * pitch, 5000 * pitch)
    folds = 0.15 + np.sin(2 * np.pi * rng.uniform(7, 15) * t) ** 4
    return scrape * folds * envelope(t, seconds * 0.23, 0.008)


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
        center = seconds * rng.uniform(0.38, 0.58)
        width = seconds * (0.19 if heavy else 0.15)
        swing = np.exp(-0.5 * ((t - center) / width) ** 2)
        air = 0.65 + 0.35 * np.sin(2 * np.pi * (16 + 8 * pitch) * t) ** 2
        return gust * swing * air + 0.08 * cloth(rng, seconds, pitch)
    if name in ("combat.body_light", "combat.body_heavy", "combat.guard",
                "combat.parry", "combat.guard_broken"):
        heavy = name.endswith("heavy") or name.endswith("broken")
        parry = name.endswith("parry")
        guarded = name.endswith("guard")
        base = (580 if parry else 220 if guarded else 80 if heavy else 125) * pitch
        decay = 0.11 if parry else 0.06 if guarded else 0.085 if heavy else 0.05
        x = impact(rng, seconds, base, decay, (5200 if parry else 1500) * pitch,
                   firmness=0.85 if parry else 0.32 if guarded else 0.07)
        x += 0.23 * cloth(rng, seconds, pitch)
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
        # No vocal folds/formants: one turbulent exhalation with a soft recovery.
        air = noise(rng, seconds, 500 * pitch, 2200 * pitch)
        shape = np.exp(-((t - 0.37) / 0.2) ** 2)
        shape += 0.27 * np.exp(-((t - 0.98) / 0.17) ** 2)
        return air * shape * (0.8 + 0.2 * np.sin(2 * np.pi * 19 * pitch * t))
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
        x = impact(rng, seconds, base, 0.045, 1800, firmness=0.8)
        if name == "ui.refuse":
            x += 0.35 * cloth(rng, seconds)
        return x
    raise ValueError(f"Unhandled sound: {name}")
