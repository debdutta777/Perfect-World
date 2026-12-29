"""Compile the Unreal Editor target. Does not launch the editor or package a game.

The engine folder comes from Scripts/pw_paths.json. Pass --engine-root to
override it for an engine installed somewhere else.
"""
import argparse
import json
import os
from pathlib import Path
import subprocess

root = Path(__file__).resolve().parents[1]
uproject = root / 'PerfectWorld.uproject'
association = json.loads(uproject.read_text(encoding='utf-8')).get('EngineAssociation', '5.9')
CFG = json.loads((Path(__file__).resolve().parent / 'pw_paths.json').read_text(encoding='utf-8'))

parser = argparse.ArgumentParser()
parser.add_argument('--engine-root', type=Path,
                    default=Path(CFG['engineRoot']))
args = parser.parse_args()

build = args.engine_root / 'Engine/Build/BatchFiles/Build.bat'
if not build.exists():
    raise SystemExit(f'Build.bat not found under {args.engine_root}. The project expects Unreal '
                     f'Engine {association}; install it or supply --engine-root.')
log = root / 'Saved/Logs/Build.log'
log.parent.mkdir(parents=True, exist_ok=True)
env = {k.upper() if os.name == 'nt' else k: v for k, v in os.environ.items()}
subprocess.run([str(build), 'PerfectWorldEditor', 'Win64', 'Development',
                str(uproject), '-WaitMutex', '-NoHotReloadFromIDE', '-NoUBA', '-Log=' + str(log)],
               env=env, check=True)
