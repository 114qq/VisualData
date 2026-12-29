@echo off
setlocal EnableExtensions DisableDelayedExpansion
rem Use only an extracted, trusted package and the two supplied fixtures.
set "app=%~dp0"
if not exist "%app%VDCodePrompt.console.exe" set "app=%~dp0Windows\"
set "codec=%app%codec\vdcode-codec.exe"
set "source=%app%samples\binary.bin"
set "stage=locating the Windows package and samples"
if not exist "%app%VDCodePrompt.console.exe" goto failed
if not exist "%app%VDCodePrompt.pck" goto failed
if not exist "%codec%" goto failed
if not exist "%source%" goto failed
if not exist "%source%.png" goto failed
for %%F in ("%source%") do if not "%%~zF"=="7" goto failed
set "stage=creating a fresh result folder"
if not defined TEMP goto failed
set "work=%TEMP%\VisualData-check-%RANDOM%-%RANDOM%"
mkdir "%work%" || goto failed
set "APPDATA=%work%"
set "PYTHONHOME="
set "PYTHONPATH="
set "VDCODE_PYTHON="
set "PATH=%SystemRoot%\System32"
echo VisualData - offline PNG check
echo Results in "%work%"
set "stage=starting the desktop application"
"%app%VDCodePrompt.console.exe" --headless --quit-after 8 >"%work%\startup.log" 2>&1 || goto failed
"%SystemRoot%\System32\findstr.exe" /L /C:"ERROR:" /C:"FAIL:" "%work%\startup.log" >nul
if not "%errorlevel%"=="1" goto failed
"%SystemRoot%\System32\findstr.exe" /L /C:"Godot Engine" "%work%\startup.log" >nul || goto failed
echo [1/3] Desktop started
set "stage=checking the supplied PNG against binary.bin"
"%codec%" decode --image "%source%.png" --output "%work%\sample.bin" >"%work%\check.log" 2>&1 || goto failed
"%SystemRoot%\System32\fc.exe" /b "%source%" "%work%\sample.bin" >nul || goto failed
echo [2/3] Sample PNG matches the original file
set "stage=creating and saving a new PNG"
"%codec%" encode --input "%source%" --output "%work%\new.png" >>"%work%\check.log" 2>&1 || goto failed
"%codec%" save-png --input "%work%\new.png" --output "%work%\attachment.png" >>"%work%\check.log" 2>&1 || goto failed
"%SystemRoot%\System32\fc.exe" /b "%work%\new.png" "%work%\attachment.png" >nul || goto failed
set "stage=reading the PNG and exporting its original bytes"
"%codec%" decode --image "%work%\attachment.png" --output "%work%\decoded.bin" >>"%work%\check.log" 2>&1 || goto failed
"%codec%" save-bytes --input "%work%\decoded.bin" --output "%work%\recovered.bin" >>"%work%\check.log" 2>&1 || goto failed
"%SystemRoot%\System32\fc.exe" /b "%source%" "%work%\recovered.bin" >nul || goto failed
echo [3/3] PNG and recovered file match byte for byte
echo PASS - VisualData offline check, 7 bytes
if not defined VISUALDATA_CHECK_BATCH pause
exit /b 0

:failed
echo FAIL - VisualData offline check stopped while %stage%
if not defined VISUALDATA_CHECK_BATCH pause
exit /b 1
