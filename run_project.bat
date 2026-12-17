@echo off
echo Starting ISRO NRSC Precision Agriculture Platform...
start cmd /k "run_backend.bat"
start cmd /k "run_frontend.bat"
echo Both services started.
