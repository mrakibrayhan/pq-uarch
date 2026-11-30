# Automated board test and Quartus area (Windows command prompt)

Board: **RZ-EasyFPGA A2.2, Altera Cyclone IV EP4CE6E22C8, with a USB-Blaster** (your RV32IM pipelined
CPU board). Everything runs from the command prompt with no button presses.

Already checked here: the automated top (`top_cpu_riscv_auto.v`) with your unchanged CPU, counters and
snapshot RAMs was simulated in Icarus Verilog for all 6 runs. The board counters gave exactly the expected
cycles, instructions and a0 hashes. Quartus is not available here, so the `.bat` and Tcl scripts were not
run on Quartus; if a step fails, its log file tells you why.

---

## Step 0: Set up once (about 5 min)
1. Install **Quartus Prime Lite** (your version: 25.1 Std) with **Cyclone IV E** device support.
   Add **Cyclone V** support too if you want the DE1-SoC area numbers.
2. Install **Python 3** and tick "Add to PATH".
3. Open a **command prompt** and add Quartus to the PATH (change the path to your install folder):
   ```bat
   set PATH=C:\altera_lite\25.1std\quartus\bin64;%PATH%
   ```
4. Connect the USB-Blaster to the board's JTAG header and power the board. Check the cable:
   ```bat
   quartus_pgm -l
   ```
   You should see `1) USB-Blaster [USB-0]`.

## Step 1: Board measurement (about 20–30 min, unattended)
```bat
cd pq-uarch\step2_rtl_validation\board_auto
run_board_tests.bat "C:\FPGA_Projects\RISC_V_Pipelined_Cpu"
```
The argument is **your existing Quartus project folder** of the RV32IM pipelined CPU, because it
contains the `cpu_issp_status` ISSP IP. The script copies it into `work\` for every run, so your original
project is never changed. For each of the 6 runs (kernels 1–3 × MUL_FAST 0/1) the script:

1. copies your project, the validated core RTL, `top_cpu_riscv_auto.v` and the kernel's `program.hex` / `data.hex`;
2. sets the top to `top_cpu_riscv_auto` with `MUL_FAST`, `IMEM_AW = 11`, `DMEM_AW = 11` (8 KB + 8 KB);
3. compiles (`quartus_sh --flow compile`);
4. programs the board (`quartus_pgm`). The CPU starts by itself after a 255-cycle power-on reset;
5. waits until the halted bit is set, then reads over JTAG (`quartus_stp`):
   - the cycle and instruction counters from the ISSP probe;
   - a0 (x10) from the R00 snapshot RAM;
6. at the end, `compare_board.py` prints the comparison and writes:
   - `results\board_results.csv` (all values);
   - `results\table_board.tex` (a ready table for the paper).

Expected values are in `expected_EP4CE6.csv`, the same as the RTL and PQ-uArch results:

| Kernel | MUL_FAST | Cycles | Instructions | a0 |
|---|---|---|---|---|
| 1 SHAKE256 1 KB | 0 / 1 | 143,221 / 141,175 | 123,911 | 6842414c |
| 2 ML-KEM NTT+INTT ×2 | 0 / 1 | 796,481 / 240,961 | 144,187 | 8ca179f7 |
| 3 ML-DSA NTT+INTT | 0 / 1 | 436,650 / 119,210 | 68,003 | c1c25f7d |

If the cable name is different, set it first, for example: `set CABLE=USB-Blaster [USB-0]`.

## Step 1b: Board test of the core WITH the PQC instructions (about 10–15 min)
Same command with `pq` at the end:
```bat
run_board_tests.bat "C:\FPGA_Projects\RISC_V_Pipelined_Cpu" pq
```
This uses `..\core_rtl_pq` (your core plus the custom-0 instructions `pq.kmul`, `pq.kct`, `pq.kgs`, `pq.dmul`,
… in EX; see `core_rtl_pq\README.md`) and runs kernels 2 and 3 compiled with those instructions.
Results go to `results_pq\`. Expected values (`expected_EP4CE6_pq.csv`, from the RTL and PQ-uArch):

| Kernel | MUL_FAST 0 | MUL_FAST 1 | a0 |
|---|---|---|---|
| 2 ML-KEM NTT+INTT ×2 (with `pq.kct/kgs/kmul`) | 145,089 | 81,601 | 8ca179f7 |
| 3 ML-DSA NTT+INTT (with `pq.dmul`) | 81,010 | 49,266 | c1c25f7d |

Compared with Step 1 (796,481 / 240,961 and 436,650 / 119,210 cycles), this measures the instruction speed-up
on the real board.

## Step 2: Quartus area of the PQC units and the core (about 25–40 min, no board needed)
```bat
cd pq-uarch\step2_rtl_validation\board_auto\area
run_quartus_area.bat
```
Each block is compiled alone with virtual pins:

| Family | Device | Note |
|---|---|---|
| Cyclone IV E | EP4CE22F17C6 | Same LE architecture as your EP4CE6, but large enough for the Keccak unit |
| Cyclone V | 5CSEMA5F31C6 | The DE1-SoC device |

The blocks are `pq_kmont`, `pq_kbfly`, `pq_dmont`, `pq_keccak`, `pq_keccak_ls` (new version with synchronous-read RAMs), `rv32m_mul`, your `cpu_top_pipe_riscv`, and the same core with the custom instructions integrated (`cpu_top_pipe_riscv_with_PQ_ISE`).

Output (all in `area\`):
- `quartus_area.csv`: LEs/ALMs, registers, memory bits, DSP and Fmax for each block;
- `table_quartus_area.tex`: a ready table for the paper.

The lane-serial Keccak unit now reads its state RAMs synchronously, so Quartus should map them to
M9K / M10K block RAM. Check `memory_bits` (about 3,200) and the much smaller register count in `quartus_area.csv`.

## Step 3: Send the results back
Send me `results\board_results.csv`, `results_pq\board_results.csv` and `area\quartus_area.csv`. I will add:
- a "Board" column to the validation table (Table 7);
- the Quartus area table next to the Yosys estimates;

and update the limitations, abstract numbers and change log.

## Files
| File | Purpose |
|---|---|
| `run_board_tests.bat` | Step 1 driver |
| `top_cpu_riscv_auto.v` | Your board top with only 3 changes: parameters, power-on reset, automatic start |
| `top_cpu_riscv_auto_pq.v` | The same, with `ENABLE_PQ = 1` (used by `pq` mode) |
| `kernels_pq\`, `expected_EP4CE6_pq.csv` | Kernels using the custom instructions and their expected values |
| `tcl\setup_project.tcl` | Sets the top-level entity and parameters in the copied project |
| `tcl\read_results.tcl` | Reads the ISSP probe and the R00 snapshot RAM over JTAG |
| `compare_board.py` | Compares with `expected_EP4CE6.csv` and writes the CSV and LaTeX table |
| `kernels\kernel1..3\` | `program.hex` / `data.hex` (8 KB images) |
| `sim\` | Icarus check of the automated top: `tb_board.v` + stand-ins for the two Intel IPs |
| `area\` | Step 2 driver, Tcl, parser, unit RTL, core init files |
