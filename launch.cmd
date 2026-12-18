@echo off
setlocal
cd /d "%~dp0"
set "TEMP=%CD%\tmp"
set "TMP=%TEMP%"
set "HF_HOME=%CD%\hf"
set "HF_HUB_OFFLINE=1"
set "TRANSFORMERS_OFFLINE=1"
set "HF_HUB_DISABLE_TELEMETRY=1"
set "DO_NOT_TRACK=1"
set "TORCH_HOME=%CD%\torch"
set "PYTHONPYCACHEPREFIX=%CD%\cache\pyc"
if not exist "%TEMP%" mkdir "%TEMP%"
if not exist "user" mkdir user
powershell -NoProfile -Command "if(Get-NetTCPConnection -LocalPort 8190 -State Listen -ErrorAction SilentlyContinue){exit 2}"
if errorlevel 2 (echo Port 8190 in use. Verify existing instance. & exit /b 2)
if not defined COMFY_ROOT set "COMFY_ROOT=%CD%\ComfyUI"
if not defined COMFY_PYTHON set "COMFY_PYTHON=python"
if not exist "%COMFY_ROOT%\main.py" (echo Set COMFY_ROOT to your ComfyUI directory. & exit /b 1)
if not exist input mkdir input
if not exist output mkdir output
"%COMFY_PYTHON%" -E -B -u "%COMFY_ROOT%\main.py" --base-directory "%CD%" --user-directory "%CD%\user" --listen 127.0.0.1 --port 8190 --disable-all-custom-nodes --disable-api-nodes --disable-auto-launch --lowvram --fast-disk --disable-pinned-memory --reserve-vram 1.5 --cache-none --use-pytorch-cross-attention --preview-method none
exit /b %ERRORLEVEL%
