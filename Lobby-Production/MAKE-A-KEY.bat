@echo off
cd /d "%~dp0vendor"
if not exist "..\.buildenv\Scripts\python.exe" (
  echo Run BUILD.bat once first. It prepares everything this tool needs.
  pause & exit /b 1
)
if not exist vendor_private.pem (
  echo vendor_private.pem is missing. Run BUILD.bat once, or copy your key into the vendor folder.
  pause & exit /b 1
)
"..\.buildenv\Scripts\python.exe" LicenseMaker.py
