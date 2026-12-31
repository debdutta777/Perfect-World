"""Rain, splashes, leaves, dust and mist for the Mahakaran level.

Runs renew_effects.py for the stages PW_FX_STAGE names (particles, relief).
Commandlet with -AllowCommandletRendering; the last line is MAHAKARAN_FX_OK or MAHAKARAN_FX_FAIL.
"""
import os
import sys
import traceback

import unreal

sys.dont_write_bytecode = True
sys.path.insert(0, os.path.join(os.environ["PW_ART"], "unreal"))
import renew_effects as fx  # noqa: E402

try:
    fx.main()
    unreal.log("MAHAKARAN_FX_OK")
except Exception:
    unreal.log_error("MAHAKARAN_FX_FAIL " + traceback.format_exc().replace("\n", " | "))
    raise
