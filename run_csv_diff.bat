@echo off
REM ================================
REM  Batch wrapper for csv_diff_runner.py
REM ================================

REM Path to your Python executable (adjust if needed)



echo Running data extract script...
pushd C:\Shared\qlik\extraction_scripts
call run_extraction.bat


set PYTHON_EXE=python

REM Path to your script
set SCRIPT_PATH=C:\Shared\qlik\extraction_scripts\LHI_data_extraction\data\output\Metadata\python\python_diff.py

echo Running CSV diff script...
%PYTHON_EXE% "%SCRIPT_PATH%" > dff_log.txt


echo Done.
