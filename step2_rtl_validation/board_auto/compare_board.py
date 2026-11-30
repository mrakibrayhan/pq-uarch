#!/usr/bin/env python3
"""Compare board measurements (results/k<K>_mf<M>.txt from read_results.tcl) with the expected
RTL / PQ-uArch values. Writes results/board_results.csv and results/table_board.tex.
Probe layout (top_cpu_riscv.v): [1] halted [3] fault [99:68] cycles [131:100] instructions
[163:132] load-use stalls [195:164] redirects [67:52] M-stall counter (saturates at 65535)."""
import csv, os, sys

res, exp_csv = sys.argv[1], sys.argv[2]
rows = []
for e in csv.DictReader(open(exp_csv)):
    k, m = e["kernel"], e["mul_fast"]
    p = os.path.join(res, f"k{k}_mf{m}.txt")
    if not os.path.exists(p):
        print(f"kernel {k} MUL_FAST={m}: no result file"); continue
    kv = dict(line.strip().split("=", 1) for line in open(p) if "=" in line)
    v = int(kv["probe"], 16)
    cyc, ins = (v >> 68) & 0xFFFFFFFF, (v >> 100) & 0xFFFFFFFF
    halted, fault = (v >> 1) & 1, (v >> 3) & 1
    a0 = kv.get("a0", "NA").lower().lstrip("0x") or "0"
    exp_cyc = int(e["rtl_cycles"])
    rows.append(dict(kernel=e["name"], mul_fast=m, board_cycles=cyc, rtl_cycles=exp_cyc, sim_cycles=e["sim_cycles"],
                     diff_cycles=cyc - exp_cyc, error_pct=round((cyc - exp_cyc) / exp_cyc * 100, 4),
                     board_instr=ins, expected_instr=e["retired"], halted=halted, fault=fault,
                     a0_board=a0, a0_expected=e["a0_hex"], hash_match=int(a0 == e["a0_hex"].lstrip("0"))))
if not rows:
    sys.exit("no results")
out = os.path.join(res, "board_results.csv")
with open(out, "w", newline="") as f:
    w = csv.DictWriter(f, fieldnames=list(rows[0])); w.writeheader(); w.writerows(rows)
with open(os.path.join(res, "table_board.tex"), "w") as f:
    f.write("\\begin{tabular}{llrrrc}\\toprule\nKernel & Multiplier & Board cycles & RTL / sim.\\ cycles & Difference & Hash match \\\\\\midrule\n")
    for r in rows:
        f.write(f"{r['kernel']} & {'embedded' if r['mul_fast'] == '1' else 'serial'} & {r['board_cycles']:,} & {r['rtl_cycles']:,} & {r['diff_cycles']} & {'yes' if r['hash_match'] else 'no'} \\\\\n")
    f.write("\\bottomrule\n\\end{tabular}\n")
print(f"{'kernel':22s} MF  board_cycles  expected   diff  instr_ok  hash_ok")
for r in rows:
    print(f"{r['kernel']:22s} {r['mul_fast']:>2s}  {r['board_cycles']:12,d} {r['rtl_cycles']:9,d} {r['diff_cycles']:6d}  "
          f"{'yes' if str(r['board_instr']) == r['expected_instr'] else 'NO':8s}  {'yes' if r['hash_match'] else 'NO'}")
ok = all(r["diff_cycles"] == 0 and r["hash_match"] and r["halted"] for r in rows)
print("ALL MATCH" if ok else "DIFFERENCES FOUND - see board_results.csv")
print("wrote", out)
