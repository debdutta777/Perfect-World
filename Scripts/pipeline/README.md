# Build and release scripts

Backup copies of the unattended scripts that run from `D:\PWWork` on the build PC. That drive has been wiped three times
(2026-10-05, 2026-10-10, 2026-12-25), so change a script here first, then copy it to `D:\PWWork`.

| Script | What it does |
|---|---|
| `rung1.ps1` | Portable configure, build, content manifest and CTest for one worktree |
| `rung2.ps1` | Editor compile of the build clone `D:\Dev\PerfectWorld` |
| `job_package_staged.ps1` | Resumable build, cook and package |
| `auto_release.ps1` | Merge branches, run both rungs, push, package, run scenarios, zip |
| `auto_p4core.ps1` | Example of merging a list of portable branches one at a time |
| `run_automation.ps1` | Unreal automation tests without a window |
| `run_codex.ps1`, `run_agy.ps1` | Run one GPT or Gemini job detached from the Claude session |
| `resolve_conflicts.py`, `zip_release.py` | Helpers used by the scripts above |

## After D: is wiped

1. `python -I Scripts/pipeline/restore/fetch_tools.py` puts GitHub CLI, CMake and Blender back in `D:\Tools` (SHA-256 checked).
2. `Scripts/pipeline/restore/repair_vs.ps1` restores the Visual Studio Build Tools through the installer on C:.
3. Sign in to the Epic Games Launcher, then open `com.epicgames.launcher://apps/UE_5.8?action=verify&silent=true`.
   The request does nothing while the launcher is signed out.
4. Clone this repository to `D:\Dev\PerfectWorld` and copy these scripts to `D:\PWWork`.
5. `D:\Tools\Python313\python.exe -m venv D:\Tools\venvs\render`, then install `numpy opencv-python-headless pillow` in it
   for the scripts in `Tools/Art`.
