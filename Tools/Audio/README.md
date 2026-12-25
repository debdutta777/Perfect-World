# First milestone procedural audio

Original sound effects for the supervised padded-bamboo touch bout described in
`Docs/REALISM_AND_COMBAT_PLAN.md` sections 4.1-4.4, plus its lane and home setting.
No samples, recordings, downloaded assets, speech models, music, or external
content are inputs. There are 41 stable sound IDs and 109 WAV files. The breath is
unvoiced turbulence; it contains no vocal-fold model or spoken content. Birds and
insects are abstract stochastic pressure gestures, not recordings of a species.

## Run

Use an existing Python with NumPy. On this workstation it is
`D:/Tools/Python313/python.exe`, using the existing render environment's packages.
Nothing needs installing.

```powershell
$env:PYTHONPATH = 'D:/Tools/venvs/render/Lib/site-packages'
& D:/Tools/Python313/python.exe -B Tools/Audio/build_sounds.py --out ./_b/sounds
& D:/Tools/Python313/python.exe -B Tools/Audio/check_sounds.py --out ./_b/sounds
```

The builder is one process, limits numerical worker threads to one, uses four
bounded threads for file I/O only, and writes
48 kHz little-endian 16-bit PCM using standard-library `wave`. Effects and object
loops are mono; all four 40-second ambience beds are stereo. No tool plays audio.
`sounds.json` supplies duration, variation count, looping, peak dBFS, target
integrated LUFS and a description. Each variation has a PCG64 seed derived from
the master seed, ID and variation number using BLAKE2b. Python's randomised hash
is not used. File order and provenance contain no timestamps or absolute paths.
Byte determinism is tested on the same Python/NumPy/platform; different FFT or
libm versions are not promised to round identically.

## Models and levels

Impacts combine a low pressure layer, a short friction transient, six damped
inharmonic material modes, and appropriate cloth, sole, grit or secondary contact.
Wood, metal and stone use different mode ratios and damping. Padded body contacts
emphasise pressure and cloth; parries emphasise brighter bamboo modes and an
aftertap. Broken guard means displaced padding and stick chatter, never a broken
bone or snapping stick. Variation index deliberately changes resonance and
filter range, as well as seeded excitation and timing.

Air and motors use filtered spectral noise, physical-rate modulation and selected
mechanical harmonics. Loop events wrap into the beginning. Integer-cycle motor
components and periodic noise preserve a live bed through the seam. A local
smooth boundary correction matches endpoint values without fading the loop to
silence. Stereo ambience shares diffuse traffic and adds independent textures
and panned events. These are intentionally restrained starting assets, not a claim
of documentary Kolkata field acoustics.

Peak and integrated level are adjusted together using a bounded crest-shaping
exponent, then rounded to PCM. The offline meter uses the 48 kHz BS.1770
K-weighting frequency response, 400 ms blocks, 100 ms hops, -70 LUFS absolute and
-10 LU relative gates. It applies the filter in steady state using an FFT rather
than a causal IIR: values are estimates, not broadcast-certified readings. Sounds
shorter than 400 ms are padded for metering. Peaks are sample peaks, not true peaks.
The assets have ample sample headroom; playback gain and mix still need review.

## Checks and outputs

The checker has its own inventory of required IDs/counts and loop flags. It checks
format, exact duration, stereo separation, clipping, per-channel DC below 0.0001,
peak within 0.35 dB, and integrated loudness within 1.5 LU of the manifest targets.
For impacts, signal above the larger of four PCM steps and 0.2% of peak must arrive
before 5 ms. Whooshes, breaths, cloth and distant horn have intentional soft starts.
Loop seam steps must be below four times the per-channel RMS of adjacent steps
within 10 ms, with a four-PCM-step floor. This checks value continuity, not whether
the entire repeating scene is perceptually convincing.

All variation pairs must exceed 0.65 dB RMS distance between mean-centred log
energies in 32 logarithmic frequency bands from 70 Hz to 15 kHz. That is a useful
numerical distinction, not evidence that anybody heard them as different.

The checker reads original files with four bounded I/O threads and performs
another complete build, sequentially in the same process, into a comparing memory
sink. It synthesises, normalises, quantises and encodes every WAV afresh, then
compares every WAV container and `build.json` byte-for-byte with the original file
bytes. This avoids unnecessary temporary writes and second reads; it is not a hash
cache or reused synthesis. Its default 40-second budget includes reading, analysis,
the repeat build and contact sheet. The output folder
must contain exactly the expected WAV inventory; stale WAVs are reported, never
silently deleted. Missing or malformed WAVs fail the check.

`build.json` records source/manifest SHA-256 provenance and every WAV's hash.
`checks.json` contains measured results and timing. `spectrograms.png` shows the
first variation of every ID with per-panel relative intensity; Pillow is preferred,
matplotlib is the fallback, and missing both prints a skip note. Synthesis and
checks require only NumPy and the standard library; plotting dependencies are
optional and are never installed automatically.

Nobody has listened to these assets. The expected weakest sounds are the breath,
birds, horn, hinge and rolling shutter: simple analytic models may read as generic
noise or mechanical texture. Household clatter and material differences also need
a human listening pass. No Unreal import, playback, spatialisation or mix has been
verified. See `STATUS.md` for actual command results.
