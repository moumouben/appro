@echo off
chcp 65001 >nul
color 0E

echo.
echo ╔═══════════════════════════════════════════════════════════════════════╗
echo ║                                                                       ║
echo ║              📚 دليل إنشاء ملف التثبيت 📚                           ║
echo ║                Setup Creation Guide                                  ║
echo ║                                                                       ║
echo ╚═══════════════════════════════════════════════════════════════════════╝
echo.
echo.
echo اختر الملف الذي تريد قراءته:
echo Choose the file you want to read:
echo.
echo ════════════════════════════════════════════════════════════════════════
echo.
echo  1. ابدأ هنا (الأبسط) - START HERE (Simplest)
echo     ابدأ_هنا_START_HERE.txt
echo.
echo  2. كيفية إنشاء Setup (بسيط)
echo     كيفية_إنشاء_Setup.txt
echo.
echo  3. دليل سريع - Quick Start
echo     SETUP_QUICK_START.txt
echo.
echo  4. دليل كامل بالعربية - Complete Arabic Guide
echo     دليل_إنشاء_ملف_التثبيت.md
echo.
echo  5. دليل كامل بالإنجليزية - Complete English Guide
echo     SETUP_INSTALLER_README.md
echo.
echo  6. فتح جميع الملفات - Open All Files
echo.
echo  0. خروج - Exit
echo.
echo ════════════════════════════════════════════════════════════════════════
echo.

set /p choice="اختر رقماً | Choose a number (0-6): "

if "%choice%"=="1" (
    start notepad "ابدأ_هنا_START_HERE.txt"
    goto end
)

if "%choice%"=="2" (
    start notepad "كيفية_إنشاء_Setup.txt"
    goto end
)

if "%choice%"=="3" (
    start notepad "SETUP_QUICK_START.txt"
    goto end
)

if "%choice%"=="4" (
    start notepad "دليل_إنشاء_ملف_التثبيت.md"
    goto end
)

if "%choice%"=="5" (
    start notepad "SETUP_INSTALLER_README.md"
    goto end
)

if "%choice%"=="6" (
    start notepad "ابدأ_هنا_START_HERE.txt"
    timeout /t 1 >nul
    start notepad "كيفية_إنشاء_Setup.txt"
    timeout /t 1 >nul
    start notepad "SETUP_QUICK_START.txt"
    timeout /t 1 >nul
    start notepad "دليل_إنشاء_ملف_التثبيت.md"
    timeout /t 1 >nul
    start notepad "SETUP_INSTALLER_README.md"
    goto end
)

if "%choice%"=="0" (
    goto end
)

echo.
echo ❌ اختيار غير صحيح - Invalid choice
pause
goto end

:end
echo.
echo ✅ تم - Done
echo.
pause

