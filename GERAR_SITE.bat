@echo off
chcp 65001 >nul
set PYTHONUTF8=1
cd /d "%~dp0"
title Diplomapa - gerar site

set PY=python
where py >nul 2>nul && set PY=py -3
%PY% --version >nul 2>nul || goto sempython

if exist ".venv\Scripts\python.exe" goto instalar
echo Preparando pela primeira vez. Pode levar alguns minutos...
%PY% -m venv .venv || goto erro

:instalar
".venv\Scripts\python.exe" -m pip install -q --disable-pip-version-check -r requirements.txt || goto erro
".venv\Scripts\python.exe" gerar_site.py %1 || goto erro
start "" "site\index.html"
start "" "enviar"
echo.
pause
exit /b 0

:sempython
echo O Python nao esta instalado. Baixe em https://www.python.org/downloads/
echo Na instalacao, marque a caixa "Add python.exe to PATH". Depois rode este arquivo de novo.
pause
exit /b 1

:erro
echo.
echo Algo deu errado. Leia a mensagem acima ou mande um print dela.
pause
exit /b 1
