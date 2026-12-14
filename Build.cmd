@echo off
call "C:\Program Files\Epic Games\UE_5.8\Engine\Build\BatchFiles\Build.bat" VeilEditor Win64 Development -Project="%~dp0Veil.uproject" -WaitMutex -MaxParallelActions=4
