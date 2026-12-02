@echo off
rem ==========================================================================
rem  Arranca el planificador de rutas del Metro de Estocolmo.
rem  La primera vez crea el entorno virtual (.venv) e instala las dependencias.
rem ==========================================================================
cd /d "%~dp0"

if not exist ".venv\Scripts\python.exe" (
    echo Creando el entorno virtual .venv ...
    py -3 -m venv .venv 2>nul || python -m venv .venv
    if not exist ".venv\Scripts\python.exe" goto :sin_python
)

".venv\Scripts\python.exe" -c "import importlib.util as u, sys; sys.exit(any(u.find_spec(m) is None for m in ('flask', 'networkx', 'weasyprint')))" 1>nul 2>nul
if errorlevel 1 (
    echo Instalando las dependencias, solo la primera vez ...
    ".venv\Scripts\python.exe" -m pip install --disable-pip-version-check -q -r requirements.txt
    if errorlevel 1 goto :error
)

echo.
echo  Planificador en marcha: http://127.0.0.1:5000
echo  Para pararlo, cierra esta ventana o pulsa Ctrl+C.
echo.
if not defined SIN_NAVEGADOR start "" cmd /c "timeout /t 3 /nobreak >nul & start http://127.0.0.1:5000"
".venv\Scripts\python.exe" app\app.py
goto :eof

:sin_python
echo.
echo No se ha encontrado Python. Instalalo desde https://www.python.org/downloads/
echo y marca la opcion "Add Python to PATH" durante la instalacion.
pause
goto :eof

:error
echo.
echo No se han podido instalar las dependencias. Revisa la conexion a internet.
pause
