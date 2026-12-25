#!/usr/bin/env python3
"""Build the F1 audio assets without samples, network access or audio playback."""
import os

# No process pool; cap numerical worker threads before importing NumPy.
for _key in ("OMP_NUM_THREADS", "OPENBLAS_NUM_THREADS", "MKL_NUM_THREADS",
             "NUMEXPR_NUM_THREADS", "VECLIB_MAXIMUM_THREADS"):
    os.environ[_key] = "1"

import argparse
from concurrent.futures import ThreadPoolExecutor
import hashlib
import json
from pathlib import Path
import time

import environment
import foley
from audio_dsp import RATE, finish, rng_for, wav_bytes

MANIFEST = Path(__file__).with_name("sounds.json")


def load_manifest(path=MANIFEST):
    data = json.loads(Path(path).read_text(encoding="utf-8"))
    if data["sample_rate"] != RATE:
        raise ValueError("Only 48000 Hz is supported")
    ids = [s["id"] for s in data["sounds"]]
    if len(ids) != len(set(ids)):
        raise ValueError("Duplicate sound IDs")
    for spec in data["sounds"]:
        if not all(c.isalnum() or c in "._" for c in spec["id"]):
            raise ValueError("Sound IDs must be safe filenames")
        if not 0 < spec["seconds"] <= 40 or not 1 <= spec["variations"] <= 6:
            raise ValueError("Invalid asset duration/count")
    return data


def filename(spec, variation):
    return f"{spec['id']}__{variation + 1:02d}.wav"


def render(spec, variation, seed):
    rng = rng_for(spec["id"], variation, seed)
    synth = environment if spec["id"].startswith(("world.", "ambience.")) else foley
    return wav_bytes(finish(synth.synthesize(spec, variation, rng), spec))


def build(out, manifest=MANIFEST, quiet=False, write_asset=None):
    started = time.perf_counter()
    cpu_started = time.process_time()
    data = load_manifest(manifest)
    assets = []
    pending = []
    # Only file writes run on these threads: synthesis stays sequential, with one
    # numerical worker. This bounds concurrency while tolerating slow file opens.
    with ThreadPoolExecutor(max_workers=4) as io_pool:
        if write_asset is None:
            out = Path(out)
            out.mkdir(parents=True, exist_ok=True)

            def write_asset(name, payload):
                pending.append(io_pool.submit((out / name).write_bytes, payload))

        for spec in data["sounds"]:
            for variation in range(spec["variations"]):
                payload = render(spec, variation, data["seed"])
                name = filename(spec, variation)
                write_asset(name, payload)
                assets.append({"id": spec["id"], "variation": variation + 1, "file": name,
                               "sha256": hashlib.sha256(payload).hexdigest()})
        for future in pending:
            future.result()
        # Deterministic provenance: no clock, absolute path or machine metadata.
        provenance = {"schema_version": 1, "seed": data["seed"], "sample_rate": RATE,
                      "source": "Original analytic synthesis; no sampled material",
                      "source_hashes": {p.name: hashlib.sha256(p.read_bytes()).hexdigest()
                                        for p in sorted(Path(__file__).parent.glob("*.py"))},
                      "manifest_sha256": hashlib.sha256(Path(manifest).read_bytes()).hexdigest(),
                      "assets": assets}
        write_asset("build.json", (json.dumps(provenance, indent=2) + "\n").encode("utf-8"))
        for future in pending:
            future.result()
    elapsed = time.perf_counter() - started
    if not quiet:
        cpu = time.process_time() - cpu_started
        print(f"Built {len(assets)} WAVs / {len(data['sounds'])} IDs in {elapsed:.2f}s "
              f"({cpu:.2f}s CPU; one process, four I/O threads)", flush=True)
        if out is not None:
            print(f"Output: {Path(out).resolve()}", flush=True)
    return elapsed


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--out", required=True, type=Path)
    parser.add_argument("--manifest", type=Path, default=MANIFEST)
    args = parser.parse_args()
    build(args.out, args.manifest)


if __name__ == "__main__":
    main()
