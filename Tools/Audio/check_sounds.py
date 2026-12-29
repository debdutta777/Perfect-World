#!/usr/bin/env python3
"""Numerical asset checks and a full independent repeat build; never plays audio.

Flutter, tail and ambience-event tests live in check_quality.py.
"""
import os

for _key in ("OMP_NUM_THREADS", "OPENBLAS_NUM_THREADS", "MKL_NUM_THREADS",
             "NUMEXPR_NUM_THREADS", "VECLIB_MAXIMUM_THREADS"):
    os.environ[_key] = "1"

import argparse
from concurrent.futures import ThreadPoolExecutor
import io
import itertools
import json
from pathlib import Path
import time
import wave

import numpy as np

from audio_dsp import RATE, integrated_lufs, peak_dbfs
from build_sounds import MANIFEST, build, filename, load_manifest
from check_quality import measure

# Independent requirement inventory: editing sounds.json cannot hide a missing ID.
EXPECTED = {
    "combat.whoosh_light": 4, "combat.whoosh_heavy": 4,
    "combat.body_light": 5, "combat.body_heavy": 5, "combat.guard": 4,
    "combat.parry": 3, "combat.guard_broken": 2, "combat.dodge": 4,
    "combat.stamina_empty": 2, "combat.touch": 1,
    "combat.bout_start": 1, "combat.bout_end": 1,
    **{f"movement.{gait}_{surface}": 6 for gait in ("walk", "run")
       for surface in ("concrete", "earth", "stone", "wood")},
    "movement.landing": 2, "movement.cloth": 4,
    **{f"world.{name}": 1 for name in ("door_open", "door_close", "latch",
       "shutter_up", "shutter_down", "calling_bell", "bicycle_bell", "auto_horn",
       "kettle", "fan", "tube_hum")},
    **{f"ambience.{name}": 1 for name in ("lane_morning", "lane_midday", "lane_night", "room")},
    **{f"ui.{name}": 1 for name in ("confirm", "back", "refuse", "notice")},
}
LOOPS = {"world.kettle", "world.fan", "world.tube_hum",
         "ambience.lane_morning", "ambience.lane_midday", "ambience.lane_night", "ambience.room"}
NON_IMPACTS = {"combat.whoosh_light", "combat.whoosh_heavy", "combat.stamina_empty",
               "movement.cloth", "world.auto_horn"} | LOOPS
PEAK_TOLERANCE = 0.35
LOUDNESS_TOLERANCE = 1.5
DC_LIMIT = 0.0001
SPECTRAL_THRESHOLD_DB = 0.65


def read_wav(payload):
    if payload is None:
        raise OSError("Missing/unreadable WAV")
    with wave.open(io.BytesIO(payload), "rb") as source:
        params = source.getparams()
        pcm = np.frombuffer(source.readframes(source.getnframes()), dtype="<i2")
        pcm = pcm.reshape(-1, source.getnchannels())
    return params, pcm


def spectral_signature(x):
    mono = x.mean(axis=1)
    n = len(mono)
    power = np.abs(np.fft.rfft(mono * np.hanning(n))) ** 2
    frequencies = np.fft.rfftfreq(n, 1/RATE)
    bounds = np.geomspace(70, 15000, 33)
    bands = np.array([power[(frequencies >= a) & (frequencies < b)].mean()
                      for a, b in zip(bounds[:-1], bounds[1:])])
    db = 10 * np.log10(np.maximum(bands, max(float(bands.max()) * 1e-7, 1e-20)))
    return db - db.mean()


def seam_stats(x):
    seam = np.abs(x[0] - x[-1])
    local = np.concatenate((np.diff(x[:481], axis=0), np.diff(x[-481:], axis=0)))
    # A seam must be no larger than ordinary nearby derivative excursions.
    limit = np.maximum(4/32768, 4 * np.sqrt(np.mean(local*local, axis=0)))
    return float(np.max(seam)), bool(np.all(seam <= limit)), float(np.max(limit))


def thumbnail(x):
    mono = x.mean(axis=1)
    size = 1024
    starts = np.linspace(0, max(0, len(mono)-size), 240).astype(int)
    frames = np.stack([mono[s:s+size] for s in starts])
    spectrum = np.abs(np.fft.rfft(frames * np.hanning(size), axis=1))
    # Log frequency up the image; per-panel relative colour scale is labelled.
    bins = np.geomspace(1, size//2, 100).astype(int)
    db = 20*np.log10(np.maximum(spectrum[:, bins], 1e-8))
    level = np.clip((db - db.max() + 65) / 65, 0, 1).T[::-1]
    return (255 * np.stack([level**0.6, level**1.8, level**4], axis=2)).astype(np.uint8)


def contact_sheet(panels, out):
    try:
        from PIL import Image, ImageDraw
    except ImportError:
        try:
            import matplotlib
            matplotlib.use("Agg")
            import matplotlib.pyplot as plt
        except ImportError:
            print("Contact sheet skipped: neither Pillow nor matplotlib is installed.", flush=True)
            return False
        rows = (len(panels)+4)//5
        fig, axes = plt.subplots(rows, 5, figsize=(16, rows*1.25), squeeze=False)
        for ax in axes.flat:
            ax.axis("off")
        for ax, (name, pixels) in zip(axes.flat, panels):
            ax.imshow(pixels, aspect="auto")
            ax.set_title(name, fontsize=7)
        fig.suptitle("Original synthesis | first variation | 47 Hz to 24 kHz | relative -65 to 0 dB")
        fig.tight_layout()
        fig.savefig(out, dpi=110)
        plt.close(fig)
        return True
    columns, width, height = 5, 260, 136
    rows = (len(panels)+columns-1)//columns
    sheet = Image.new("RGB", (columns*width, rows*height+32), (17, 20, 25))
    draw = ImageDraw.Draw(sheet)
    draw.text((8, 8), "First variation; log 47Hz-24kHz; time L-R; relative -65..0dB per panel", fill="white")
    for index, (name, pixels) in enumerate(panels):
        left, top = (index % columns)*width+8, (index//columns)*height+32
        draw.text((left, top), name, fill="white")
        sheet.paste(Image.fromarray(pixels), (left, top+20))
    sheet.save(out)
    return True


def run(out, manifest=MANIFEST, budget=40):
    started = time.perf_counter()
    cpu_started = time.process_time()
    data = load_manifest(manifest)
    failures, metrics, panels = [], [], []

    def require(condition, message):
        if not condition:
            failures.append(message)

    require({s["id"]: s["variations"] for s in data["sounds"]} == EXPECTED,
            "Manifest differs from the independent required ID/variation inventory")
    require({s["id"] for s in data["sounds"] if s["loop"]} == LOOPS, "Loop inventory differs")
    expected_files = {filename(s, v) for s in data["sounds"] for v in range(s["variations"])}
    require({p.name for p in out.glob("*.wav")} == expected_files, "WAV inventory/count differs")
    # Four bounded I/O readers; all analysis remains sequential. Retain original
    # bytes so the repeat build can compare complete WAV containers in memory.
    def load_original(name):
        try:
            return name, (out/name).read_bytes()
        except OSError as error:
            return name, None

    with ThreadPoolExecutor(max_workers=4) as readers:
        originals = dict(readers.map(load_original, sorted(expected_files | {"build.json"})))
    min_distance = float("inf")
    for spec in data["sounds"]:
        signatures = []
        require(not spec["id"].startswith("ambience.") or spec["seconds"] == 40,
                f"{spec['id']}: ambience must be 40 seconds")
        for v in range(spec["variations"]):
            name = filename(spec, v)
            try:
                params, pcm = read_wav(originals.get(name))
            except (OSError, EOFError, wave.Error) as error:
                failures.append(f"{name}: {error}")
                continue
            channels = 2 if spec["id"].startswith("ambience.") else 1
            require((params.framerate, params.sampwidth, params.nchannels, params.comptype) ==
                    (RATE, 2, channels, "NONE"), f"{name}: WAV format")
            require(len(pcm) == round(spec["seconds"]*RATE), f"{name}: duration")
            require(not np.any((pcm == -32768) | (pcm == 32767)), f"{name}: clipped PCM")
            x = pcm.astype(np.float64) / 32768
            peak, loudness = peak_dbfs(x), integrated_lufs(x)
            dc = float(np.max(np.abs(np.mean(x, axis=0))))
            require(dc < DC_LIMIT, f"{name}: DC {dc:.6f}")
            require(abs(peak-spec["peak_dbfs"]) <= PEAK_TOLERANCE, f"{name}: peak {peak:.2f}")
            require(abs(loudness-spec["integrated_lufs"]) <= LOUDNESS_TOLERANCE,
                    f"{name}: loudness {loudness:.2f}, target {spec['integrated_lufs']}")
            metric = {"file": name, "peak_dbfs": peak, "integrated_lufs_estimate": loudness, "dc": dc}
            if spec["loop"]:
                step, ok, limit = seam_stats(x)
                require(ok, f"{name}: seam step {step:.6f} > local limit {limit:.6f}")
                metric.update(seam_step=step, seam_limit=limit)
            elif spec["id"] not in NON_IMPACTS:
                active = np.flatnonzero(np.max(np.abs(x), axis=1) > max(4/32768, np.max(np.abs(x))*0.002))
                onset = float(active[0] / RATE) if len(active) else 999
                require(onset < 0.005, f"{name}: impact onset {onset*1000:.2f}ms")
                metric["onset_ms"] = onset*1000
            quality, faults = measure(spec["id"], spec["loop"], x)
            metric.update(quality)
            for fault in faults:
                require(False, f"{name}: {fault}")
            if channels == 2:
                require(not np.array_equal(pcm[:, 0], pcm[:, 1]), f"{name}: dual mono ambience")
            signatures.append(spectral_signature(x))
            if v == 0:
                panels.append((spec["id"], thumbnail(x)))
            metrics.append(metric)
        for a, b in itertools.combinations(signatures, 2):
            distance = float(np.sqrt(np.mean((a-b)**2)))
            min_distance = min(min_distance, distance)
            require(distance >= SPECTRAL_THRESHOLD_DB,
                    f"{spec['id']}: variation spectral distance {distance:.3f}dB")
    print(f"Measured {len(metrics)} WAVs; starting complete repeat synthesis.", flush=True)
    # Run the exact builder with a comparing byte sink. This is fresh synthesis,
    # normalisation, quantisation, WAV encoding and provenance, with no temp I/O.
    repeat_start = time.perf_counter()
    repeat_seen = set()

    def compare(name, payload):
        repeat_seen.add(name)
        require(originals.get(name) == payload, f"{name}: repeat build differs byte-for-byte")

    build(None, manifest, quiet=True, write_asset=compare)
    require(repeat_seen == expected_files | {"build.json"}, "Repeat build inventory differs")
    repeat_seconds = time.perf_counter()-repeat_start
    sheet = contact_sheet(panels, out / "spectrograms.png")
    elapsed = time.perf_counter()-started
    require(elapsed < budget, f"Check runtime {elapsed:.2f}s exceeds {budget:.2f}s budget")
    report = {"passed": not failures, "wav_count": len(metrics), "ids": len(data["sounds"]),
              "elapsed_seconds": elapsed, "repeat_build_seconds": repeat_seconds,
              "cpu_seconds": time.process_time()-cpu_started,
              "minimum_variation_spectral_distance_db": min_distance,
              "contact_sheet": sheet, "failures": failures, "assets": metrics,
              "listening": "Nobody has listened; numerical verification only."}
    (out/"checks.json").write_text(json.dumps(report, indent=2)+"\n", encoding="utf-8")
    for failure in failures:
        print(f"FAIL: {failure}", flush=True)
    print(f"{'PASS' if not failures else 'FAIL'}: {len(metrics)} WAVs / {len(data['sounds'])} IDs; "
          f"min spectral distance {min_distance:.2f}dB; {elapsed:.2f}s; repeat {repeat_seconds:.2f}s", flush=True)
    print("Byte comparison includes every WAV and build.json. Nobody has listened.", flush=True)
    return 1 if failures else 0


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--out", required=True, type=Path)
    parser.add_argument("--manifest", type=Path, default=MANIFEST)
    parser.add_argument("--budget-seconds", type=float, default=40)
    args = parser.parse_args()
    raise SystemExit(run(args.out, args.manifest, args.budget_seconds))


if __name__ == "__main__":
    main()
