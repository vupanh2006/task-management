@echo off
chcp 65001 >nul
set PYTHONUTF8=1
where py >nul 2>nul && (set "PY=py -3.13") || (set "PY=python")
set /p URL=Dan dia chi website (https://...) roi nhan Enter: 
%PY% "%~dp0kiem_thu_tai.py" %URL%
pause
