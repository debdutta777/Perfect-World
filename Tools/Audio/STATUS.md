# Audio generation result - 2026-12-25

Scope: the F1 supervised padded-stick touch bout in
`Docs/REALISM_AND_COMBAT_PLAN.md` sections 4.1-4.4, plus the requested movement,
household, lane and interface sounds. Completion criterion: all 41 IDs / 109 WAVs
generated deterministically, all numerical checks passing, build around a minute,
checker below 40 seconds, no playback or Unreal changes.

Implemented and numerically verified. Listening and Unreal integration are
unverified. Nobody has listened to these sounds.

Only source/document files under `Tools/Audio` were created. Generated output is
in the explicitly requested `_b/sounds` directory. `Tools/Art` was not modified.
This local status file records the result because the task restricts source and
documentation changes to `Tools/Audio`; `Docs/STATUS.md` was not modified.
No network, installs, commits or pushes were performed.

## Commands and actual results

Executed from `D:/PWWork/worktrees/w-real`, using existing Python 3.13.15,
NumPy 2.5.5 and Pillow. Matplotlib is absent. The shell's initial `python`, `git`
and `rg` probes failed because those names were unavailable on PATH. The base
Python installation has no NumPy; the existing render environment supplies it.

```powershell
$env:PYTHONPATH = 'D:/Tools/venvs/render/Lib/site-packages'
& 'D:/Tools/Python313/python.exe' -B Tools/Audio/build_sounds.py --out ./_b/sounds
& 'D:/Tools/Python313/python.exe' -B Tools/Audio/check_sounds.py --out ./_b/sounds
```

Final builder, exit 0:

```text
Built 109 WAVs / 41 IDs in 27.41s (15.34s CPU; one process, four I/O threads)
Output: D:\PWWork\worktrees\w-real\_b\sounds
```

Final checker, exit 0:

```text
Measured 109 WAVs; starting complete repeat synthesis.
PASS: 109 WAVs / 41 IDs; min spectral distance 1.13dB; 34.61s; repeat 26.83s
Byte comparison includes every WAV and build.json. Nobody has listened.
```

The checker's CPU time was 20.94 seconds. Its elapsed time includes reading,
measurement, a complete fresh build to an in-memory comparing sink, and writing
the contact sheet. Every WAV container and the deterministic provenance JSON
matched the first build's bytes. Synthesis uses one process and one numerical
worker. Four bounded I/O threads only read/write independent files.

Earlier, the checker with sequential reads and a disk-based repeat took 209.99
seconds (126.997 seconds in the repeat build), exited 1, and failed only its
40-second runtime requirement. All audio and determinism checks passed on that
run. That failure led to bounded I/O concurrency and comparison in memory. Two
interrupted trial repeat directories were removed after their processes stopped;
their resolved paths were checked to be children of `_b/sounds` before removal.
Interrupted launcher trials are not counted as verification passes.

## Measurements and artifacts

- Maximum sample-peak target error: 0.00260 dB; tolerance 0.35 dB.
- Maximum estimated integrated loudness target error: 0.82252 LU; tolerance 1.5 LU.
- Maximum absolute per-channel DC: 0.000001407; limit 0.0001.
- Maximum loop seam step: exactly zero PCM steps, also checked against nearby
  sample-to-sample steps per channel.
- Latest measured impact onset: 0.16667 ms; limit strictly below 5 ms.
- Minimum pairwise spectral distance: 1.12950 dB; threshold 0.65 dB.
- All counts, durations, 48 kHz / 16-bit PCM formats and channel requirements pass;
  no clipped samples; stereo ambience channels differ.
- Every source, JSON and documentation file is below 500 lines.

Generated artifacts: 109 WAVs, `build.json` with source/manifest and WAV hashes,
`checks.json` with individual measurements, and one `spectrograms.png` showing the
first variation of each ID. The contact sheet was visually inspected, not played.

Expected weakest sounds, based on their models rather than listening: breath,
birds, auto-rickshaw horn, door hinge and rolling shutter. They may sound generic
or synthetic. Material differences, pleasantness, non-startling playback and parry
satisfaction still require human listening and an in-game mix. Numeric level and
spectral checks cannot establish those qualities. Loudness is an offline
K-weighted gated estimate, not a certified broadcast measurement. Timing is this
machine's measured result, not a guarantee under future contention.
