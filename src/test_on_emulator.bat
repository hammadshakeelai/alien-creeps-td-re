@echo off
echo ======================================================================
echo           ALIEN CREEPS TD MOD - EMULATOR TEST LAUNCHER
echo ======================================================================
echo.
echo [1/4] Checking running devices / launching Pixel_4_XL emulator...
"C:\Users\HP\AppData\Local\Android\Sdk\platform-tools\adb.exe" devices | findstr /i "device emulator" >nul
if %errorlevel% neq 0 (
    echo [*] No running emulator detected. Launching Pixel_4_XL in background...
    start "" "C:\Users\HP\AppData\Local\Android\Sdk\emulator\emulator.exe" -avd Pixel_4_XL
    echo [*] Waiting for emulator to connect...
    "C:\Users\HP\AppData\Local\Android\Sdk\platform-tools\adb.exe" wait-for-device
) else (
    echo [+] Active device/emulator detected!
)

echo.
echo [2/4] Waiting for Android OS boot to complete...
:boot_loop
"C:\Users\HP\AppData\Local\Android\Sdk\platform-tools\adb.exe" shell getprop sys.boot_completed 2>nul | findstr "1" >nul
if %errorlevel% neq 0 (
    timeout /t 2 /nobreak >nul
    goto boot_loop
)
echo [+] Android OS booted and ready.

echo.
echo [3/4] Installing standalone AlienCreeps_Mod_v1.apk...
"C:\Users\HP\AppData\Local\Android\Sdk\platform-tools\adb.exe" install -r AlienCreeps_Mod_v1.apk
if %errorlevel% neq 0 (
    echo [!] Installation failed. See error above.
    pause
    exit /b %errorlevel%
)
echo [+] Installation complete!

echo.
echo [4/4] Launching modded game...
"C:\Users\HP\AppData\Local\Android\Sdk\platform-tools\adb.exe" shell monkey -p com.outplayentertainment.aliencreeps.mod -c android.intent.category.LAUNCHER 1

echo.
echo ======================================================================
echo  Game launched! In Level 1, you will find:
echo   - 5,000 Starting Gold (instead of 270)
echo   - 50 Lives (instead of 20)
echo   - 100 Energy (instead of 25)
echo   - 4 Total Waves (custom 4th wave included!)
echo   - 999,999 Credits and 99,999 Gems in Bank
echo   - All 10 Heroes available
echo ======================================================================
pause
