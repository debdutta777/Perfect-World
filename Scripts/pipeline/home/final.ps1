$m='D:\PWWork\home'; Remove-Item "$m\final.done" -ErrorAction SilentlyContinue
& "$m\tests.ps1" -Log 'tall' -Filters 'PerfectWorld'
& "$m\look.ps1" -Log 'save_restart12' -Step 'save_restart' -Scenario 'save_restart'
'done' | Set-Content "$m\final.done"
