# go.sh <args of chain2.ps1>: starts it detached
rm -f /d/PWWork/home/chain2.done
powershell -NoProfile -Command "Start-Process powershell -WindowStyle Hidden -ArgumentList '-NoProfile -ExecutionPolicy Bypass -File D:\PWWork\home\chain2.ps1 $*'"
