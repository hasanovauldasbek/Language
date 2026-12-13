@echo off
where py >nul 2>nul
if errorlevel 1 (
    python "%~dp0tools\serve_site.py"
) else (
    py -3 "%~dp0tools\serve_site.py"
)
if errorlevel 1 pause
