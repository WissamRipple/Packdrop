@echo off
title Packtown
cd /d "%TEMP%"
powershell -NoProfile -ExecutionPolicy Bypass -Command "$h = Join-Path $env:LOCALAPPDATA 'Packtown'; Get-CimInstance Win32_Process -Filter \"Name like 'python%%'\" | Where-Object { $_.CommandLine -like \"*$h\repo\dator\vakt_dator.py*\" } | ForEach-Object { Stop-Process -Id $_.ProcessId -Force }; Remove-Item (Join-Path ([Environment]::GetFolderPath('Startup')) 'Packtown-vakten.lnk') -ErrorAction SilentlyContinue; Start-Sleep 2; Remove-Item $h -Recurse -Force; Write-Host 'Vakten ar borttagen. GitHub fortsatter kolla butikerna.'"
pause
