@echo off
echo Steamworks Traffic Data Extractor
echo ===================================
echo.

REM Check if there's an HTML file in the "HTML file to parse" folder
if not exist "HTML file to parse\*.html" (
    echo ERROR: No HTML file found in "HTML file to parse" folder
    echo Please place your Steamworks HTML file there first.
    echo.
    pause
    exit /b 1
)

REM Find the first HTML file
for %%f in ("HTML file to parse\*.html") do (
    echo Found HTML file: %%~nxf
    echo.
    echo Processing...
    python steam_traffic_extract.py --input "%%f"
    
    if errorlevel 1 (
        echo.
        echo ERROR: Failed to process the file.
        pause
        exit /b 1
    )
    
    echo.
    echo SUCCESS: Data extracted successfully!
    echo.
    echo Moving processed file to "Proceeded" folder...
    move "%%f" "Proceeded\"
    
    echo.
    echo Check the "Output" folder for your CSV files.
    echo.
    goto :done
)

:done
echo Processing complete!
pause
