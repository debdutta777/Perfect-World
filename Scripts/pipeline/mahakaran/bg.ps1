# Starts a script on its own, so that it outlives the shell that asked for it: bg.ps1 <script.ps1> [arguments]
$s = $args[0]; $rest = ($args | select -Skip 1) -join ' '
Start-Process powershell.exe -WindowStyle Hidden -ArgumentList "-NoProfile -ExecutionPolicy Bypass -File `"$s`" $rest"
