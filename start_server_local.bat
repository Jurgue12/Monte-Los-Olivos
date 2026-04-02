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
  echo No se encontro Python en el sistema.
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
echo MODO LOCAL sin ngrok.
echo Para que el telefono escanee desde la misma red, debes ingresar la URL base del servidor.
echo Ejemplo: http://192.168.1.50:5000
echo.

set /p SERVER_BASE_URL=Ingresa SERVER_BASE_URL:
if "%SERVER_BASE_URL%"=="" (
  set SERVER_BASE_URL=http://127.0.0.1:5000
)

set NO_AUTO_NGROK=1
set "SERVER_BASE_URL=%SERVER_BASE_URL%"

echo.
echo Iniciando servidor con:
echo SERVER_BASE_URL=%SERVER_BASE_URL%
echo NO_AUTO_NGROK=1
echo.

python "%BASEDIR%App.py"

pause

