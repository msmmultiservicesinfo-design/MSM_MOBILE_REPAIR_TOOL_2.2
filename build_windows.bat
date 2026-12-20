@echo off
setlocal
cd /d "%~dp0"
echo ============================================
echo MSM MOBILE REPAIR TOOL 2.2 - BUILD WINDOWS
echo ============================================
where py >nul 2>nul
if errorlevel 1 (
  echo Python 3.10+ nao encontrado. Instale Python 64-bit e marque Add to PATH.
  pause
  exit /b 1
)
py -3 -m venv .venv
if errorlevel 1 goto fail
call .venv\Scripts\activate.bat
python -m pip install --upgrade pip
if errorlevel 1 goto fail
pip install -r requirements.txt
if errorlevel 1 goto fail
pyinstaller --noconfirm --clean MSM_MOBILE_REPAIR_TOOL.spec
if errorlevel 1 goto fail
where ISCC.exe >nul 2>nul
if errorlevel 1 (
  echo.
  echo PyInstaller concluiu. Falta Inno Setup 6 para gerar o instalador Setup.exe.
  echo Instale Inno Setup 6 e execute este ficheiro novamente.
  start https://jrsoftware.org/isdl.php
  pause
  exit /b 2
)
ISCC.exe installer\MSM_Repair_Tool.iss
if errorlevel 1 goto fail
echo.
echo BUILD CONCLUIDO:
echo installer\output\MSM_MOBILE_REPAIR_TOOL_2.2_Setup.exe
echo.
echo O instalador ainda NAO esta assinado. Para isso e necessario certificado OV/EV.
pause
exit /b 0
:fail
echo.
echo ERRO: a compilacao falhou. Leia a mensagem acima.
pause
exit /b 1
