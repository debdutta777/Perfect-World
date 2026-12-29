"""Original procedural primitives and metering. NumPy + standard library only."""
import hashlib
import io
import wave

import numpy as np

RATE = 48000


def rng_for(sound_id, variation, seed):
    digest = hashlib.blake2b(f"{seed}:{sound_id}:{variation}".encode(), digest_size=16)
    return np.random.Generator(np.random.PCG64(int.from_bytes(digest.digest(), "little")))


def timebase(seconds):
    return np.arange(round(seconds * RATE), dtype=np.float64) / RATE


def noise(rng, seconds, low=30, high=6000):
    """Periodic band-limited stochastic pressure; no external audio."""
    n = round(seconds * RATE)
    # Random grain lengths can be prime: pad the FFT to keep their cost bounded.
    size = 1 << (n-1).bit_length()
    f = np.fft.rfftfreq(size, 1 / RATE)
    shape = (f / np.maximum(f, low)) ** 2 / (1 + (f / high) ** 6)
    spectrum = (rng.normal(size=len(f)) + 1j * rng.normal(size=len(f))) * shape
    spectrum[0] = 0
    spectrum[-1] = spectrum[-1].real
    x = np.fft.irfft(spectrum, size)[:n]
    return x / max(np.std(x), 1e-12)


def envelope(t, decay=0.08, attack=0.0006):
    return -np.expm1(-t / attack) * np.exp(-t / decay)


def modes(rng, seconds, base=300, decay=0.12, material="wood"):
    """Impulse response of six independently damped, inharmonic resonators."""
    ratios = {"wood": [1, 2.71, 5.13, 8.23, 11.47, 14.8],
              "metal": [1, 1.43, 2.37, 3.91, 5.62, 7.83],
              "stone": [1, 1.87, 3.19, 4.83, 7.12, 9.53]}[material]
    t = timebase(seconds)
    x = np.zeros(len(t))
    for i, ratio in enumerate(ratios):
        freq = base * ratio * rng.uniform(0.965, 1.035)
        if freq >= RATE * 0.43:
            continue
        damping = decay * rng.uniform(0.8, 1.2) / (1 + 0.3 * i)
        x += np.sin(2 * np.pi * freq * t) * envelope(t, damping) / (1 + i) ** 1.2
    return x


def impact(rng, seconds, base=160, decay=0.08, brightness=2200,
           material="wood", firmness=0.3, ring=1.0):
    t = timebase(seconds)
    # One 1-4 ms contact, a slower pressure thud and freely decaying material.
    contact = rng.uniform(0.001, 0.004)
    skin = noise(rng, seconds, 500, brightness)
    skin *= np.sin(np.pi * np.minimum(t / contact, 1)) ** 2 * (t < contact)
    low = noise(rng, seconds, 35, 420) * envelope(t, decay * 0.65, 0.002)
    body = modes(rng, seconds, base, decay * ring, material)
    tail = noise(rng, seconds, 180, brightness * 0.65) * envelope(t, decay * 0.4, 0.004)
    return 0.7 * low + 0.3 * skin + firmness * body + 0.08 * tail


def add_at(dest, source, seconds, gain=1, pan=None, wrap=False):
    start = round(seconds * RATE)
    if dest.ndim == 2:
        p = 0.5 if pan is None else pan
        source = source[:, None] * np.array([np.cos(p * np.pi / 2),
                                             np.sin(p * np.pi / 2)])[None, :]
    if wrap:
        indices = (np.arange(len(source)) + start) % len(dest)
        np.add.at(dest, indices, gain * source)
    else:
        count = min(len(source), len(dest) - start)
        if count > 0:
            dest[start:start + count] += gain * source[:count]


def taper(x, loop):
    x = x.copy()
    if loop:
        # Smooth endpoint correction, compactly supported in 50 ms at each end.
        # Maintains a live bed at the seam, rather than inserting silence.
        n = min(2400, len(x) // 4)
        w = (0.5 + 0.5 * np.cos(np.linspace(0, np.pi, n)))
        if x.ndim == 2:
            w = w[:, None]
        delta = (x[-1] - x[0]) / 2
        x[:n] += w * delta
        x[-n:] -= w[::-1] * delta
    else:
        n = round(0.005 * RATE)
        x[-n:] *= np.linspace(1, 0, n)
        x[:24] *= np.linspace(0, 1, 24)
        # Remove DC in proportion to existing pressure, never by adding a
        # constant to the quiet tail. Zero stays zero, including the last sample.
        weight = np.abs(x)
        return x - weight * (np.sum(x, axis=0) / np.maximum(np.sum(weight, axis=0), 1e-12))
    return x - np.mean(x, axis=0)


def k_power(x):
    """48 kHz BS.1770 K-weighting response, FFT steady-state approximation.

    Circular filtering avoids long Python IIR loops. This is an offline asset
    estimate, not a certified broadcast meter; endpoint transients are excluded
    from the filter model. Stereo channels have unit weighting.
    """
    if x.ndim == 1:
        x = x[:, None]
    z = np.exp(-2j * np.pi * np.fft.rfftfreq(len(x)))
    shelf = ((1.53512485958697 - 2.69169618940638*z + 1.19839281085285*z*z) /
             (1 - 1.69065929318241*z + 0.73248077421585*z*z))
    highpass = (1 - 2*z + z*z) / (1 - 1.99004745483398*z + 0.99007225036621*z*z)
    h = shelf * highpass
    weighted = np.fft.irfft(np.fft.rfft(x, axis=0) * h[:, None], len(x), axis=0)
    return np.sum(weighted * weighted, axis=1)


def integrated_lufs(x):
    power = k_power(x)
    # Short assets are zero-padded to the minimum 400 ms integration block.
    block, hop = 19200, 4800
    if len(power) < block:
        power = np.pad(power, (0, block - len(power)))
    sums = np.concatenate(([0.0], np.cumsum(power)))
    starts = np.arange(0, len(power) - block + 1, hop)
    energy = (sums[starts + block] - sums[starts]) / block
    absolute = energy[energy > 10 ** ((-70 + 0.691) / 10)]
    if not len(absolute):
        return -120.0
    relative = absolute[absolute >= np.mean(absolute) / 10]
    return float(-0.691 + 10 * np.log10(np.mean(relative)))


def peak_dbfs(x):
    return float(20 * np.log10(max(float(np.max(np.abs(x))), 1e-12)))


def lift_quiet_variation(x, spec):
    """Round only the tallest peaks of a variation that is over 1.2 LU quiet.

    Everything under the knee stays linear, so envelopes and tails are kept.
    Gated loudness of a short sound can jump, so the closest ceiling is kept.
    """
    # Measure at the final level: the meter's absolute gate is not scale-free.
    target, gain = spec["integrated_lufs"], 10 ** (spec["peak_dbfs"] / 20)
    best, error = x, target - integrated_lufs(x * gain)
    if error <= 1.2:
        return x
    for ceiling in np.arange(0.95, 0.44, -0.05):
        knee = 0.6 * ceiling
        over = np.maximum(np.abs(x) - knee, 0)
        y = np.where(over > 0, np.sign(x) * (knee + (ceiling-knee) *
                     np.tanh(over / (ceiling-knee))), x)
        # Rounding unequal positive and negative peaks leaves DC; remove it
        # and renormalise before measuring, since that gain is part of the lift.
        y = taper(y / max(float(np.max(np.abs(y))), 1e-12), False)
        y /= max(float(np.max(np.abs(y))), 1e-12)
        off = target - integrated_lufs(y * gain)
        if abs(off) < abs(error):
            best, error = y, off
        if abs(off) <= 1.2:
            break
    return best


def finish(x, spec):
    """Set level. Steady object loops also have their crest shaped to loudness.

    One-shots and ambiences are scaled to their peak; see lift_quiet_variation.
    Impossible targets fail the checker instead of silently clipping.
    """
    x = taper(x, spec["loop"])
    x /= max(float(np.max(np.abs(x))), 1e-12)
    # Preserve gesture envelopes and event/bed contrast: their peak targets are
    # chosen so the natural crest meets the loudness target.
    if not spec["loop"] or spec["id"].startswith("ambience."):
        if not spec["loop"]:
            x = lift_quiet_variation(x, spec)
        x *= 10 ** (spec["peak_dbfs"] / 20)
        return np.rint(x * 32767).astype("<i2")
    goal = spec["integrated_lufs"] - spec["peak_dbfs"]
    power = 1.0
    for _ in range(5):
        y = taper(np.sign(x) * np.abs(x) ** power, spec["loop"])
        y /= max(float(np.max(np.abs(y))), 1e-12)
        measured = integrated_lufs(y)
        error = measured - goal
        if abs(error) < 0.35:
            break
        power = float(np.clip(power * 10 ** (error / 18), 0.32, 3.2))
    y *= 10 ** (spec["peak_dbfs"] / 20)
    return np.rint(np.clip(y, -0.999, 0.999) * 32767).astype("<i2")


def wav_bytes(pcm):
    target = io.BytesIO()
    with wave.open(target, "wb") as out:
        out.setnchannels(1 if pcm.ndim == 1 else pcm.shape[1])
        out.setsampwidth(2)
        out.setframerate(RATE)
        out.writeframes(pcm.tobytes())
    return target.getvalue()
