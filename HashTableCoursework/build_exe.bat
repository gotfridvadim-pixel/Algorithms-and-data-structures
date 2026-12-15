@echo off
setlocal
pushd "%~dp0" || exit /b 1
set "PYTHON=build\venv\Scripts\python.exe"

if not exist "%PYTHON%" (
    where.exe py >nul 2>nul
    if errorlevel 1 (
        python -m venv build\venv || goto failed
    ) else (
        py -3 -m venv build\venv || goto failed
    )
)

"%PYTHON%" -m pip --disable-pip-version-check install pyinstaller==6.22.3 || goto failed
"%PYTHON%" -m PyInstaller --onefile --name HashTable --specpath build --add-data "%CD%\web;web" web_server.py || goto failed

echo Built dist\HashTable.exe
popd
exit /b 0

:failed
echo Build failed. See the error above.
popd
pause
exit /b 1
