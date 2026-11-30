@echo off
REM ======================================================================================
REM  PQ-uArch: Quartus area of the PQC units and of the RV32IM core, Cyclone IV E and Cyclone V
REM  Usage (from this folder):   run_quartus_area.bat
REM  Each block is placed alone with virtual pins. Cyclone IV E uses EP4CE22F17C6 (same LE
REM  architecture as the EP4CE6, but large enough for the Keccak unit); Cyclone V uses the DE1-SoC
REM  device 5CSEMA5F31C6. Time: about 1-3 min per block, 18 runs = about 30-45 min.
REM ======================================================================================
setlocal EnableDelayedExpansion
where quartus_sh >nul 2>nul
if errorlevel 1 ( echo quartus_sh not found - add Quartus bin64 to PATH & exit /b 1 )
set "HERE=%~dp0"
set "CORE=%HERE%..\..\core_rtl"
if not exist "%HERE%work" mkdir "%HERE%work"
pushd "%HERE%work"
copy /y "%HERE%core_init\*.hex" . >nul
for %%u in (pq_kmont pq_kbfly pq_dmont pq_keccak pq_keccak_ls rv32m_mul) do (
  call :one %%u "Cyclone IV E" EP4CE22F17C6 c4 "%HERE%rtl\%%u.v"
  call :one %%u "Cyclone V" 5CSEMA5F31C6 c5 "%HERE%rtl\%%u.v"
)
set "CF="
for %%f in ("%CORE%\*.v" "%CORE%\*.sv") do set "CF=!CF! "%%~f""
call :one cpu_top_pipe_riscv "Cyclone IV E" EP4CE22F17C6 c4 !CF!
call :one cpu_top_pipe_riscv "Cyclone V" 5CSEMA5F31C6 c5 !CF!
REM core WITH the PQC instructions (core_rtl_pq, ENABLE_PQ = 1); tag c4pq / c5pq
set "CP="
for %%f in ("%HERE%..\..\core_rtl_pq\*.v" "%HERE%..\..\core_rtl_pq\*.sv") do set "CP=!CP! "%%~f""
call :one cpu_top_pipe_riscv "Cyclone IV E" EP4CE22F17C6 c4pq !CP! "ENABLE_PQ=1"
call :one cpu_top_pipe_riscv "Cyclone V" 5CSEMA5F31C6 c5pq !CP! "ENABLE_PQ=1"
popd
python "%HERE%parse_area.py" "%HERE%work"
exit /b 0

:one
echo [%time%] %1 on %~2
set "T=%1"
set "FAM=%~2"
set "DEV=%3"
set "TAG=%4"
shift & shift & shift & shift
set "FILES="
:collect
if "%~1"=="" goto :run
set "FILES=!FILES! "%~1""
shift
goto :collect
:run
quartus_sh -t "%HERE%area_unit.tcl" %T% "%FAM%" %DEV% %TAG% !FILES! > area_%T%_%TAG%.log 2>&1
if errorlevel 1 echo     failed - see work\area_%T%_%TAG%.log
exit /b 0
