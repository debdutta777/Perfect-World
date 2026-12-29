#!/usr/bin/env python3
"""Join built assets into one listening reel with a list of start times.

Writes <out>/demo/demo.wav and demo.txt; a subfolder, so that the checker's WAV
inventory of <out> is unaffected. Assets keep their own levels. Plays nothing.
"""
import argparse
from pathlib import Path
import wave

import numpy as np

from audio_dsp import RATE, wav_bytes
from build_sounds import filename, load_manifest

GAP = 0.5
AMBIENCE_SECONDS = 10


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--out", required=True, type=Path)
    args = parser.parse_args()
    specs = load_manifest()["sounds"]
    chosen = [s for prefix in ("combat.", "movement.", "ambience.")
              for s in specs if s["id"].startswith(prefix)]
    parts, lines, position = [], [], 0
    gap = np.zeros((round(GAP*RATE), 2), dtype="<i2")
    for spec in chosen:
        with wave.open(str(args.out / filename(spec, 0)), "rb") as source:
            pcm = np.frombuffer(source.readframes(source.getnframes()), dtype="<i2")
            pcm = pcm.reshape(-1, source.getnchannels())
        if pcm.shape[1] == 1:
            pcm = np.repeat(pcm, 2, axis=1)
        if spec["id"].startswith("ambience."):
            excerpt = pcm[:AMBIENCE_SECONDS*RATE].astype(np.float64)
            fade = np.linspace(0, 1, RATE//50)[:, None]
            excerpt[:len(fade)] *= fade
            excerpt[-len(fade):] *= fade[::-1]
            pcm = np.rint(excerpt).astype("<i2")
        if parts:
            parts.append(gap)
            position += len(gap)
        start = position / RATE
        lines.append(f"{int(start//60)}:{start % 60:05.2f}  {spec['id']}  "
                     f"({len(pcm)/RATE:.2f}s)")
        parts.append(pcm)
        position += len(pcm)
    if position >= 90*RATE:
        raise SystemExit(f"Demo would be {position/RATE:.1f}s; limit is under 90s")
    folder = args.out / "demo"
    folder.mkdir(parents=True, exist_ok=True)
    (folder / "demo.wav").write_bytes(wav_bytes(np.concatenate(parts)))
    lines.append(f"Total {position/RATE:.2f}s")
    (folder / "demo.txt").write_text("\n".join(lines) + "\n", encoding="utf-8")
    print("\n".join(lines))
    print((folder / "demo.wav").resolve())


if __name__ == "__main__":
    main()
