#!/bin/sh
# shot.sh <html> <png> [w h]
"/c/Program Files/Google/Chrome/Application/chrome.exe" --headless=new --disable-gpu --hide-scrollbars --no-first-run --user-data-dir="D:\\PWWork\\ui_design\\.chrome" --allow-file-access-from-files --force-device-scale-factor=1 --window-size=${3:-1920},${4:-1080} --screenshot="$(cygpath -w "$PWD/$2")" "file:///$(cygpath -m "$PWD/$1")" >/dev/null 2>&1
ls -la "$2" | awk '{print $5,$9}'
