@echo off
REM ======================================================================================
REM  PQ-uArch automated board test - RZ-EasyFPGA A2.2 (Cyclone IV EP4CE6) + USB-Blaster
REM
REM  Usage (Windows command prompt, from this folder):
REM      run_board_tests.bat "C:\FPGA_Projects\RISC_V_Pipelined_Cpu"        (original core, kernels 1-3)
REM      run_board_tests.bat "C:\FPGA_Projects\RISC_V_Pipelined_Cpu" pq     (core WITH the PQC instructions,
REM                                                                         kernels 2-3 using them)
REM  The argument is your existing Quartus project of the RV32IM pipelined CPU (it contains the
REM  cpu_issp_status IP). The project is COPIED to work\ for every run; your original is not changed.
REM
REM  For each kernel (1 SHAKE256, 2 ML-KEM NTT, 3 ML-DSA NTT) and MUL_FAST (0, 1):
REM    copy project -> set top/parameters -> compile -> program -> wait for halt -> read counters
REM  then compare_board.py checks cycles, instructions and the a0 hash against expected_EP4CE6.csv.
REM  Time: about 3-5 min per run (mostly compilation), 6 runs = about 20-30 min.
REM ======================================================================================
setlocal EnableDelayedExpansion
set "SRC=%~1"
if "%SRC%"=="" (
  echo Usage: run_board_tests.bat "C:\path\to\your\Quartus\project"
  exit /b 1
)
where quartus_sh >nul 2>nul
if errorlevel 1 (
  echo quartus_sh not found. Add Quartus to PATH first, for example:
  echo    set PATH=C:\altera_lite\25.1std\quartus\bin64;%%PATH%%
  exit /b 1
)
where python >nul 2>nul
if errorlevel 1 ( echo python not found in PATH & exit /b 1 )

set "HERE=%~dp0"
set "MODE=%~2"
set "WORK=%HERE%work"
set "OUT=%HERE%results"
set "CORE=%HERE%..\core_rtl"
set "TOPF=%HERE%top_cpu_riscv_auto.v"
set "KDIR=%HERE%kernels"
set "EXP=%HERE%expected_EP4CE6.csv"
set "KLIST=1 2 3"
if /i "%MODE%"=="pq" (
  set "WORK=%HERE%work_pq"
  set "OUT=%HERE%results_pq"
  set "CORE=%HERE%..\core_rtl_pq"
  set "TOPF=%HERE%top_cpu_riscv_auto_pq.v"
  set "KDIR=%HERE%kernels_pq"
  set "EXP=%HERE%expected_EP4CE6_pq.csv"
  set "KLIST=2 3"
)
if not exist "%OUT%" mkdir "%OUT%"
if not exist "%WORK%" mkdir "%WORK%"
set "PROJ="
for %%f in ("%SRC%\*.qpf") do set "PROJ=%%~nf"
if "%PROJ%"=="" ( echo No .qpf file found in %SRC% & exit /b 1 )

REM ---- JTAG cable (override with: set CABLE=USB-Blaster [USB-0])
if "%CABLE%"=="" (
  for /f "tokens=1,* delims=)" %%a in ('quartus_pgm -l ^| findstr /r /c:"^[0-9][0-9]*)"') do (
    if "!CABLE!"=="" set "CABLE=%%b"
  )
)
if "%CABLE%"=="" ( echo No JTAG cable found. Connect the USB-Blaster and power the board. & exit /b 1 )
if "%CABLE:~0,1%"==" " set "CABLE=%CABLE:~1%"
echo Project : %PROJ%
echo Core    : %CORE%
echo Cable   : %CABLE%
echo.

for %%m in (0 1) do (
  for %%k in (%KLIST%) do (
    call :run_one %%k %%m
    if errorlevel 1 goto :fail
  )
)
echo.
echo ===== comparing with expected values =====
python "%HERE%compare_board.py" "%OUT%" "%EXP%"
echo Results: %OUT%\board_results.csv  and  %OUT%\table_board.tex
exit /b 0

:run_one
set "K=%~1"
set "M=%~2"
set "W=%WORK%\k%K%_mf%M%"
echo [%time%] kernel %K%, MUL_FAST=%M%
if exist "%W%" rmdir /s /q "%W%"
xcopy /e /i /q /y "%SRC%" "%W%" >nul
if exist "%W%\db" rmdir /s /q "%W%\db"
if exist "%W%\incremental_db" rmdir /s /q "%W%\incremental_db"
del /s /q "%W%\*.sof" >nul 2>nul
copy /y "%CORE%\*.v"  "%W%\" >nul
copy /y "%CORE%\*.sv" "%W%\" >nul
copy /y "%TOPF%" "%W%\top_cpu_riscv_auto.v" >nul
copy /y "%KDIR%\kernel%K%\program.hex" "%W%\" >nul
copy /y "%KDIR%\kernel%K%\data.hex"    "%W%\" >nul
pushd "%W%"
echo     setting top and parameters
quartus_sh -t "%HERE%tcl\setup_project.tcl" %PROJ% %M% > setup.log 2>&1
if errorlevel 1 ( echo     setup failed - see %W%\setup.log & popd & exit /b 1 )
echo     compiling (2-4 min)
quartus_sh --flow compile %PROJ% > compile.log 2>&1
if errorlevel 1 ( echo     compile failed - see %W%\compile.log & popd & exit /b 1 )
set "SOF="
for /f "delims=" %%s in ('dir /s /b "*.sof"') do set "SOF=%%s"
if "%SOF%"=="" ( echo     no .sof produced & popd & exit /b 1 )
echo     programming the board
quartus_pgm -c "%CABLE%" -m JTAG -o "p;%SOF%" > program.log 2>&1
if errorlevel 1 ( echo     programming failed - see %W%\program.log & popd & exit /b 1 )
echo     waiting for the CPU to halt and reading the counters
quartus_stp -t "%HERE%tcl\read_results.tcl" "%OUT%\k%K%_mf%M%.txt" > read.log 2>&1
if errorlevel 1 ( echo     JTAG read failed - see %W%\read.log & popd & exit /b 1 )
type "%OUT%\k%K%_mf%M%.txt"
popd
exit /b 0

:fail
echo.
echo STOPPED: a step failed (see the log file named above).
exit /b 1
