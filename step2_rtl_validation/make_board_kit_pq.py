#!/usr/bin/env python3
"""Board kit for the core WITH the PQ-uArch custom instructions (core_rtl_pq, ENABLE_PQ = 1), EP4CE6.
Kernels 2 (ML-KEM NTT, code variant mb) and 3 (ML-DSA NTT, code variant m), clang -O2 with gc-sections.
Expected cycles come from the RTL testbench (tb_core_pq.v) with the board memory sizes.
Writes board_auto/kernels_pq/kernel<K>/{program,data}.hex and board_auto/expected_EP4CE6_pq.csv.
Author: Md. Rakib Rayhan"""
import csv, os, re
import run_rtl_validation as V

V.IMEM_AW, V.DMEM_AW = 11, 11
OUT = os.path.join(V.H, "board_auto")
rows = []
for k, var in ((2, "mb"), (3, "m")):
    scheme = V.KERNELS[k][1]
    src = os.path.join(V.ROOT, "step1_simulator", "build", "src", f"{scheme}_{var}")
    d = os.path.join(OUT, "kernels_pq", f"kernel{k}"); os.makedirs(d, exist_ok=True)
    cfiles = [os.path.join(src, f) for f in sorted(os.listdir(src)) if f.endswith(".c") and f != "fips202.c"] + [os.path.join(V.PQ, "common", "fips202.c")]
    inc = [f"-I{src}", f"-I{os.path.join(V.PQ, 'common')}", f"-I{os.path.join(V.FW1, 'include')}", f"-I{V.FW1}"]
    elf = os.path.join(d, "prog.elf")
    V.sh([*V.CC["clang"], "-ffunction-sections", "-fdata-sections", "-Wl,--gc-sections", f"-DKERNEL={k}", f"-DNS={V.NS[scheme]}",
          *inc, "-T", os.path.join(V.H, "fw", "link_rtl.ld"), os.path.join(V.H, "fw", "start_rtl.S"),
          os.path.join(V.FW1, "libc_min.c"), os.path.join(V.FW1, "rng.c"), os.path.join(V.H, "fw", "kernels.c"), *cfiles, "-o", elf])
    V.elf_to_hex(elf, d)
    for mf in (0, 1):
        tb = os.path.join(V.B, f"tb_board_pq_mf{mf}.vvp")
        if not os.path.exists(tb):
            cd = os.path.join(V.H, "core_rtl_pq")
            core = [os.path.join(cd, f) for f in sorted(os.listdir(cd)) if f.endswith((".v", ".sv"))]
            V.sh(["iverilog", "-g2012", "-o", tb, f"-Ptb_core.MUL_FAST={mf}", "-Ptb_core.IMEM_AW=11", "-Ptb_core.DMEM_AW=11",
                  os.path.join(V.H, "tb_core_pq.v"), *core])
        o = V.sh(["vvp", "-n", tb], cwd=d)
        m = re.search(r"RESULT cycles=(\d+) retired=(\d+) a0=(\d+)", o)
        sim = V.run_sim(d, mf, pq=True)
        assert int(m.group(1)) == sim["cycles"], (k, mf, m.group(1), sim["cycles"])
        rows.append(dict(kernel=k, name=V.KERNELS[k][0] + f" ({var})", mul_fast=mf, rtl_cycles=int(m.group(1)),
                         sim_cycles=sim["cycles"], retired=int(m.group(2)), a0_hex=f"{int(m.group(3)) & 0xffffffff:08x}"))
        print(rows[-1])
    os.remove(elf)
with open(os.path.join(OUT, "expected_EP4CE6_pq.csv"), "w", newline="") as f:
    w = csv.DictWriter(f, fieldnames=list(rows[0])); w.writeheader(); w.writerows(rows)
print("wrote board_auto/expected_EP4CE6_pq.csv")
