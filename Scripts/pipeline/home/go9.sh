# go.sh <args of chain9.ps1>: starts it detached
rm -f /d/PWWork/home/chain9.done
powershell -NoProfile -Command "Start-Process powershell -WindowStyle Hidden -ArgumentList '-NoProfile -ExecutionPolicy Bypass -File D:\PWWork\home\chain9.ps1 $*'"
