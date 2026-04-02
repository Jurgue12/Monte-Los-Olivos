@echo off
setlocal

if /i "%~1" NEQ "KEEP" (
  start "" cmd /k ""%~f0" KEEP"
  exit /b
)

cd /d "%~dp0"

set "BASEDIR=%~dp0"

where python >nul 2>nul
if errorlevel 1 (
  echo.
  echo No se encontro Python en el sistema.
  echo Instala Python version 3.11 o similar y marca "Add Python to PATH".
  echo.
  pause
  exit /b 1
)

if not exist "venv\Scripts\activate.bat" (
  echo Creando entorno virtual venv...
  python -m venv venv
)

call venv\Scripts\activate.bat

echo Instalando dependencias...
python -m pip install --upgrade pip >nul
python -m pip install -r "%BASEDIR%requirements.txt"

echo.
echo Iniciando servidor...
echo Si ngrok esta instalado, generara una URL publica para que el telefono funcione.
echo.

python "%BASEDIR%App.py"

pause

