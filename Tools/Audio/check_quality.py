#!/usr/bin/env python3
"""Perceptual-fault guards: flutter, unfinished tails, ambience without events.

Used by check_sounds.py; also runs alone on any built folder, so that an older
draft can be measured with the same thresholds.
"""
import argparse
from pathlib import Path
import wave

import numpy as np

from audio_dsp import RATE

FLUTTER_LIMIT = 0.5      # normalised autocorrelation of the detrended envelope
FLUTTER_LAGS_MS = (17, 220)
TAIL_LIMIT_DB = -60.0    # relative to the file's own sample peak
EVENT_DB = 12.0          # an event is this far above the bed
MIN_EVENTS = {"ambience.lane_morning": 12, "ambience.lane_midday": 10,
              "ambience.lane_night": 8, "ambience.room": 5}


def moving_mean(a, n):
    padded = np.pad(a, (n//2, n-1-n//2), mode="reflect")
    total = np.concatenate(([0.0], np.cumsum(padded)))
    return (total[n:] - total[:-n]) / n


def _repeat_score(x):
    """Strongest envelope period that is also seen again at twice its lag."""
    hop = RATE // 1000
    # Analytic-signal power: a low thud's own waveform is not a pulse.
    size = 1 << len(x).bit_length()
    spectrum = np.fft.fft(x, size)
    spectrum[1:size//2] *= 2
    spectrum[size//2+1:] = 0
    analytic = np.abs(np.fft.ifft(spectrum)[:len(x)])
    power = (analytic*analytic)[:len(x)//hop*hop].reshape(-1, hop).mean(axis=1)
    db = 10*np.log10(moving_mean(power, 8) + 1e-20)
    db -= db.max()
    active = np.flatnonzero(db > -40)
    db = np.maximum(db[active[0]:active[-1]+1], -45)
    n = len(db)
    if n < 80:
        return 0.0, 0
    # Remove the gesture's own rise and decay; keep only faster movement.
    r = db - moving_mean(db, min(151, n//2*2-1))
    r -= r.mean()
    lags = min(FLUTTER_LAGS_MS[1], n//2)
    ac = np.array([np.dot(r[:n-k], r[k:]) / max(1e-12, np.sqrt(
        np.dot(r[:n-k], r[:n-k]) * np.dot(r[k:], r[k:]))) for k in range(lags)])
    best = (0.0, 0)
    for k in range(FLUTTER_LAGS_MS[0], lags-1):
        if ac[k] >= ac[k-1] and ac[k] >= ac[k+1]:
            # One echo or double knock gives one peak; a pulse train gives two.
            score = min(ac[k], ac[2*k-4:2*k+5].max()) if 2*k < lags else 0.8*ac[k]
            if score > best[0]:
                best = (float(score), k)
    return best


def flutter(mono):
    """(score, period in ms), on the whole signal and on its part above 1 kHz."""
    spectrum = np.fft.rfft(mono)
    spectrum[np.fft.rfftfreq(len(mono), 1/RATE) < 1000] = 0
    return max(_repeat_score(mono), _repeat_score(np.fft.irfft(spectrum, len(mono))))


def tail_db(mono):
    """Loudest sample in the 20 ms before the closing 5 ms fade, against the peak."""
    end = np.abs(mono[-RATE*25//1000:-RATE*5//1000]).max()
    return float(20*np.log10(max(end, 1e-12) / max(np.abs(mono).max(), 1e-12)))


def event_stats(x):
    """(separate events, event level over bed in dB, fraction of time in events)."""
    size = RATE // 20
    power = np.mean(x*x, axis=1)[:len(x)//size*size].reshape(-1, size).mean(axis=1)
    db = 10*np.log10(power + 1e-20)
    bed = np.percentile(db, 20)
    loud = db > bed + EVENT_DB
    starts = np.flatnonzero(loud & ~np.concatenate(([False], loud[:-1])))
    ends = np.flatnonzero(loud & ~np.concatenate((loud[1:], [False])))
    # Runs separated by less than 300 ms belong to the same phrase.
    events = sum(1 for i, s in enumerate(starts) if i == 0 or s - ends[i-1] > 6)
    peaks = [db[s:e+1].max() for s, e in zip(starts, ends)]
    over = float(np.median(peaks) - bed) if peaks else float(db.max() - bed)
    return events, over, float(loud.mean())


def measure(sound_id, loop, x):
    """Return (metrics, failure messages) for one decoded file shaped (n, channels)."""
    metrics, failures = {}, []
    mono = x.mean(axis=1)
    if not loop:
        score, period = flutter(mono)
        metrics.update(flutter_score=score, flutter_period_ms=period, tail_db=tail_db(mono))
        if score >= FLUTTER_LIMIT:
            failures.append(f"periodic flutter {score:.2f} at {period}ms")
        if metrics["tail_db"] > TAIL_LIMIT_DB:
            failures.append(f"tail still at {metrics['tail_db']:.1f}dB re peak")
    elif sound_id.startswith("ambience."):
        events, over, share = event_stats(x)
        metrics.update(events=events, event_over_bed_db=over, event_time_share=share)
        if events < MIN_EVENTS[sound_id] or over < EVENT_DB or share > 0.6:
            failures.append(f"{events} events (need {MIN_EVENTS[sound_id]}), "
                            f"{over:.1f}dB over bed, {share:.0%} of time in events")
    return metrics, failures


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--out", required=True, type=Path)
    args = parser.parse_args()
    loops = ("ambience.", "world.fan", "world.kettle", "world.tube_hum")
    counts = {"flutter": 0, "tail": 0, "events": 0}
    for path in sorted(args.out.glob("*.wav")):
        sound_id = path.name.split("__")[0]
        with wave.open(str(path), "rb") as source:
            pcm = np.frombuffer(source.readframes(source.getnframes()), dtype="<i2")
            x = pcm.reshape(-1, source.getnchannels()) / 32768
        metrics, failures = measure(sound_id, sound_id.startswith(loops), x)
        if sound_id.startswith("ambience."):
            print(f"{path.name}: {metrics}")
        for message in failures:
            key = "flutter" if "flutter" in message else "tail" if "tail" in message else "events"
            counts[key] += 1
            print(f"FAIL: {path.name}: {message}")
    print("Failures by test: " + ", ".join(f"{k} {v}" for k, v in counts.items()))
    raise SystemExit(1 if any(counts.values()) else 0)


if __name__ == "__main__":
    main()
