@echo off
title Packtown
powershell -NoProfile -ExecutionPolicy Bypass -Command "$f = Join-Path $env:TEMP 'packtown-installera.ps1'; Invoke-WebRequest -UseBasicParsing https://raw.githubusercontent.com/WissamRipple/Packdrop/main/dator/installera.ps1 -OutFile $f; & $f"
pause
