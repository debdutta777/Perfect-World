"""Original object gestures and event-led stereo soundscapes; no sampled inputs."""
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
    if kind == "fan":
        wash = noise(rng, seconds, 35, 900)
        x = 0.3 * wash * (0.65 + 0.25 * np.sin(2 * np.pi * 3.25 * t))
        return x + 0.17*np.sin(2*np.pi*100*t) + 0.06*np.sin(2*np.pi*150*t)
    x = 0.5*np.sin(2*np.pi*100*t) + 0.15*np.sin(2*np.pi*50*t)
    return x + 0.12*np.sin(2*np.pi*200*t) + 0.025*noise(rng, seconds, 1000, 5500)


def horn(rng, seconds=0.65):
    """Two short reed-pressure gates; stable pitch, no vibrato or pitch sequence."""
    x = np.zeros(round(seconds*RATE))
    frequency = rng.uniform(355, 390)
    for pos, length, gain in [(0, 0.15, 1), (rng.uniform(0.22, 0.27), 0.2, 0.8)]:
        t = timebase(length)
        phase = 2*np.pi*frequency*t
        reed = sum(np.sin(k*phase + 0.07*k)/k**0.85 for k in range(1, 8))
        reed += 0.09*noise(rng, length, 500, 2600)
        gate = np.minimum(t/0.012, 1)*np.minimum((length-t)/0.025, 1)
        add_at(x, reed*gate, pos, gain)
    return x


def bird(rng, species):
    """Three distinct animal phrase contours, never a musical pitch sequence."""
    x = np.zeros(round(1.05*RATE))
    if species == "chirrup":
        positions = np.cumsum(rng.uniform(0.11, 0.22, rng.integers(3, 5))) - 0.1
        base, width = 3600, 0.065
    elif species == "warbler":
        positions, base, width = [0, rng.uniform(0.3, 0.43)], 2300, 0.23
    else:
        positions, base, width = [0, rng.uniform(0.39, 0.5)], 820, 0.31
    for pos in positions:
        length = width*rng.uniform(0.85, 1.15)
        t = timebase(length)
        u = t/length
        if species == "chirrup":
            f = base + 1600*u**2
        elif species == "warbler":
            f = base + 1200*np.sin(np.pi*u) + 220*np.sin(5*np.pi*u)
        else:
            f = base + 430*u**0.7
        phase = 2*np.pi*np.cumsum(f)/RATE
        call = np.sin(phase) + 0.12*np.sin(2*phase)
        call += 0.05*noise(rng, length, 1500, 7000)
        add_at(x, call*np.sin(np.pi*u)**1.6, max(0, pos), rng.uniform(0.6, 1))
    return x


def rough_call(rng, dog=False):
    x = np.zeros(round(1.2*RATE))
    for pos in [0, rng.uniform(0.38, 0.66)]:
        length = rng.uniform(0.12, 0.2) if dog else rng.uniform(0.21, 0.29)
        t = timebase(length)
        base = rng.uniform(130, 180) if dog else rng.uniform(380, 440)
        # Rough excitation and broadband air; no phoneme or human voice model.
        phase = 2*np.pi*np.cumsum(base + 10*noise(rng, length, 5, 65))/RATE
        call = sum(np.sin(k*phase)/k for k in range(1, 7))
        call += noise(rng, length, 300, 1600 if dog else 3200)*0.65
        add_at(x, call*np.sin(np.pi*t/length)**1.3, pos)
    return x


def bell(rng, seconds=2.8, hand=False):
    x = np.zeros(round(seconds*RATE))
    positions = [0, 0.075] if not hand else [0, 0.19, 0.46, 0.59]
    # One physical bell: every contact excites the same partials, so no beating.
    ring = modes(rng, seconds, 1450 if hand else 2150, 0.24 if hand else 0.31, "metal")
    for pos in positions:
        add_at(x, ring, pos, 0.65 if pos else 1)
    return x


def broom(rng):
    x = np.zeros(round(2.2*RATE))
    for pos in [0, rng.uniform(0.56, 0.76), rng.uniform(1.3, 1.55)]:
        length = rng.uniform(0.29, 0.49)
        t = timebase(length)
        sweep = noise(rng, length, 700, rng.uniform(2400, 5000))
        add_at(x, sweep*np.sin(np.pi*t/length)**1.5, pos, rng.uniform(0.4, 0.8))
    return x


def insect_patch(rng):
    x = np.zeros(round(1.9*RATE))
    pos = 0.0
    frequency = rng.uniform(4100, 5600)
    while pos < 1.6:
        length = rng.uniform(0.028, 0.065)
        t = timebase(length)
        chirp = np.sin(2*np.pi*frequency*t)*np.sin(np.pi*t/length)**2
        add_at(x, chirp, pos, rng.uniform(0.5, 1))
        pos += rng.uniform(0.07, 0.18)
    return x


def swell(rng, seconds, train=False):
    t = timebase(seconds)
    x = noise(rng, seconds, 30, 500 if train else 1300)
    if train:
        x += 0.28*np.sin(2*np.pi*110*t) + 0.14*np.sin(2*np.pi*327*t)
        for pos in np.cumsum(rng.uniform(0.18, 0.44, 12)):
            add_at(x, impact(rng, 0.13, 180, 0.025, 1200, "metal"), pos, 0.2)
    return x*np.sin(np.pi*t/seconds)**2


def distance_filter(source, metres):
    n = 1 << (len(source)-1).bit_length()
    f = np.fft.rfftfreq(n, 1/RATE)
    cutoff = 8500/(1 + metres*0.055)
    filtered = np.fft.irfft(np.fft.rfft(source, n)/(1+(f/cutoff)**4), n)[:len(source)]
    return filtered/(1 + metres*0.065)


def ambience(spec, rng):
    seconds, name = spec["seconds"], spec["id"]
    common = noise(rng, seconds, 35, 650)
    x = np.column_stack([0.003*common + 0.0015*noise(rng, seconds, 70, 1800)
                         for _ in range(2)])

    def place(source, pos, distance, gain=1):
        source = source/max(np.sqrt(np.mean(source**2)), 1e-12)*0.45
        source = distance_filter(source, distance)
        pan = rng.uniform(0.08, 0.92)
        add_at(x, source, pos, gain, pan, True)
        add_at(x, source, pos + 0.045 + distance/900, gain*0.12, 1-pan, True)

    if name.endswith("room"):
        for pos in [0.8, 4.7, 9.1, 15.3, 21.8, 28.2, 33.9, 37.6]:
            tick = impact(rng, 0.45, rng.uniform(140, 390), 0.025, 1000, firmness=0.3)
            place(tick, pos+rng.uniform(-0.3, 0.3), rng.uniform(9, 20), 0.4)
        return x
    morning, night = "morning" in name, "night" in name
    if not night:
        schedule = [("chirrup", 0.5), ("warbler", 1.9), ("low_call", 9.1),
                    ("chirrup", 13.4), ("warbler", 22.1), ("low_call", 31.7)]
        if morning:
            schedule += [(rng.choice(["chirrup", "warbler", "low_call"]), rng.uniform(11, 39))
                         for _ in range(7)]
        else:
            schedule = [schedule[i] for i in (0, 2, 4)]
        for species, pos in schedule:
            place(bird(rng, species), pos+rng.uniform(-0.25, 0.25), rng.uniform(5, 36), 0.8)
        for pos in ([3.1, 26.3] if morning else [29.6]):
            place(rough_call(rng), pos+rng.uniform(-0.3, 0.3), 38, 0.8)
        for pos in ([4.2, 24.2] if morning else [16.3]):
            length = rng.uniform(1.3, 1.8)
            hiss = noise(rng, length, 1800, 7300)
            hiss *= np.sin(np.linspace(0, np.pi, len(hiss)))**0.8
            place(hiss, pos+rng.uniform(-0.2, 0.2), 29, 0.65)
        for pos in ([5.7, 19.6, 35.2] if morning else [24.7]):
            vessel = impact(rng, 0.8, 630, 0.065, 4100, "metal", 0.8)
            place(vessel, pos+rng.uniform(-0.25, 0.25), 13, 0.65)
        if morning:
            for pos in [6.5, 16.7, 32.2]:
                place(broom(rng), pos+rng.uniform(-0.3, 0.3), 12, 0.75)
        for pos in ([7.8, 28.9] if morning else [3.4, 14.2, 31.6, 37.9]):
            place(horn(rng), pos+rng.uniform(-0.25, 0.25), 65, 0.9)
        for pos in ([8.8, 30.5] if morning else [6.8, 20.6, 34.1]):
            place(bell(rng, hand=not morning), pos+rng.uniform(-0.3, 0.3), 42, 0.65)
        for pos in ([12.4, 36.1] if morning else [1.1, 9.5, 17.2, 26.3, 35.5]):
            place(swell(rng, rng.uniform(2, 3.5)), pos+rng.uniform(-0.4, 0.4), 55, 0.6)
    else:
        for pos in [0.6, 4.2, 8.3, 13.9, 19.4, 23.1, 28.8, 34.7, 38.1]:
            place(insect_patch(rng), pos+rng.uniform(-0.35, 0.35), rng.uniform(8, 25), 0.6)
        for pos in [5.9, 26.4]:
            place(rough_call(rng, dog=True), pos+rng.uniform(-0.4, 0.4), 85, 0.85)
        for pos in [8.1, 30.2]:
            place(swell(rng, 4.5, train=True), pos+rng.uniform(-0.5, 0.5), 170, 0.9)
    return x


def hinge(rng, seconds):
    x = np.zeros(round(seconds*RATE))
    pos = 0.02
    while pos < seconds-0.28:
        length = rng.uniform(0.006, 0.044)
        t = timebase(length)
        grain = noise(rng, length, rng.uniform(150, 500), rng.uniform(900, 2800))
        grain += 0.3*modes(rng, length, rng.uniform(210, 650), 0.01, "metal")
        grain *= np.sin(np.pi*t/length)**1.4
        add_at(x, grain, pos, rng.uniform(0.05, 0.3))
        pos += length + rng.uniform(0.008, 0.095)
    return x


def shutter(rng, seconds, gesture, down):
    x = np.zeros(round(seconds*RATE))
    # Equal travel distances across the roller, not equal time steps.
    tt = np.arange(0, gesture, 0.001)
    u = tt/gesture
    speed = (0.13 + np.sin(np.pi*u)**1.5) * (1-0.7*np.exp(-((u-0.61)/0.095)**2))
    speed *= np.interp(u, np.linspace(0, 1, 13), rng.uniform(0.72, 1.24, 13))
    travel = np.cumsum(speed)
    crossings = np.linspace(0, travel[-1], 38 if down else 33)
    positions = np.interp(crossings, travel, tt)
    for pos in positions:
        rattle = impact(rng, 0.32, rng.uniform(220, 470), rng.uniform(0.014, 0.035),
                        rng.uniform(2200, 4300), "metal", 0.6)
        gain = rng.uniform(0.3, 0.75)*(0.6+0.4*np.interp(pos, tt, speed))
        add_at(x, rattle, pos, gain)
    add_at(x, impact(rng, 0.65, 125, 0.055, 2100, "metal", 0.4), gesture, 0.65)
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
    if name == "world.bicycle_bell":
        return bell(rng, seconds)
    if name == "world.calling_bell":
        ring = modes(rng, seconds, 930, 0.25, "metal")
        x = ring.copy()
        # The clapper bounces unevenly; a fixed rate reads as flutter.
        for pos in np.cumsum(rng.uniform(0.05, 0.095, 4)):
            add_at(x, ring, pos, rng.uniform(0.35, 0.55))
        return x
    if name == "world.latch":
        x = impact(rng, seconds, 1200, 0.04, 5800, "metal", 0.55)
        add_at(x, modes(rng, 0.3, 1700, 0.025, "metal"), 0.075, 0.4)
        return x
    if name.startswith("world.door_"):
        opening = name.endswith("open")
        x = impact(rng, seconds, 120, 0.07 if opening else 0.11, 1200, firmness=0.8)
        add_at(x, hinge(rng, 1.15 if opening else 0.34), 0.015, 0.55 if opening else 0.13)
        return x
    if name.startswith("world.shutter_"):
        return shutter(rng, seconds, spec["gesture_seconds"], name.endswith("down"))
    raise ValueError(f"Unhandled world sound: {name}")
