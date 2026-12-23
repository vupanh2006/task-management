@echo off
chcp 65001 >nul
set PYTHONUTF8=1
where py >nul 2>nul && (set "PY=py -3.13") || (set "PY=python")
%PY% "%~dp0tao_phien_ban.py"
pause
