# Build and release scripts

Unattended scripts for the build PC. Run them from this folder; they no longer need copying to `D:\PWWork`. All machine
paths are in `Scripts/pw_paths.json`. The D: drive has been wiped four times (last found 2026-12-29), so push often.

`releaseClone` is reset to the released commit on every release. It must never be the project folder.

| Script | What it does |
|---|---|
| `rung1.ps1` | Portable configure, build, content manifest and CTest for one worktree |
| `rung2.ps1` | Editor compile of the project folder, or of `-Dir` |
| `job_package_staged.ps1` | Resumable build, cook and package |
| `auto_release.ps1` | Merge branches, run both rungs, push, package, run scenarios, zip |
| `run_automation.ps1` | Unreal automation tests without a window |
| `run_codex.ps1`, `run_agy.ps1` | Run one GPT or Gemini job detached from the Claude session |
| `resolve_conflicts.py`, `zip_release.py` | Helpers used by the scripts above |

## After D: is wiped

1. Clone this repository to `D:\dev\Perfect World`.
2. `python -I Scripts/pipeline/restore/fetch_tools.py` puts GitHub CLI, CMake and Blender back in `D:\TOOLS` (SHA-256 checked).
3. `Scripts/pipeline/restore/repair_vs.ps1` restores the Visual Studio Build Tools through the installer on C:. Unreal 5.9 refuses
   MSVC 14.51 and 14.50 before 35723; its accepted versions are in `Engine/Config/Windows/Windows_SDK.json`.
4. Sign in to the Epic Games Launcher and install Unreal 5.9 to `D:\TOOLS\Epic Games`.
5. `python -m venv D:\TOOLS\venvs\render`, then install `numpy opencv-python-headless pillow` in it for `Tools/Art`.
6. Recreate `D:\UnrealDDC\LocalDDC` and `D:\UnrealDDC\Zen\DataC`. Links on C: point there.
7. Optional, when several agents model at once: compile `restore/blender_queue/blender_queue.c`
   (`cl /nologo /O2 /MT blender_queue.c`), rename `D:\TOOLS\blender\blender.exe` to `blender_real.exe` and copy the result there as
   `blender.exe`. Then only one Blender runs at a time and the rest wait. To undo, delete it and rename `blender_real.exe` back.
