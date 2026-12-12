@echo off
REM Windows launcher: scripts\mm.cmd search "lofi piano"
where py >nul 2>nul && (py -3 "%~dp0mm.py" %*) || (python "%~dp0mm.py" %*)
