@echo off
setlocal
cd /d "%~dp0"
if not exist "Binaries\Win64\UnrealEditor-Veil.dll" (
 call Build.cmd
 if errorlevel 1 (pause & exit /b 1)
)
set "UPSCALE=r.ScreenPercentage 100"
if exist "Plugins\DLSS\DLSS.uplugin" set "UPSCALE=r.NGX.DLSS.Enable 1,r.ScreenPercentage 66.667"
start "Veil" "C:\Program Files\Epic Games\UE_5.8\Engine\Binaries\Win64\UnrealEditor.exe" "%~dp0Veil.uproject" %1 -game -dx12 -nosplash -NoAsyncShaderCompile -NoScreenMessages -windowed -ResX=1920 -ResY=1080 -ExecCmds="sg.ShadowQuality 3,sg.GlobalIlluminationQuality 3,sg.ReflectionQuality 3,sg.TextureQuality 3,%UPSCALE%,r.Tonemapper.Sharpen 0.35,t.MaxFPS 60"


