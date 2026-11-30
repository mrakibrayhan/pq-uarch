#!/usr/bin/env python3
"""Collect Quartus fit and timing summaries of the area runs into quartus_area.csv / table_quartus_area.tex."""
import csv, glob, os, re, sys

work = sys.argv[1]
rows = []
for summ in sorted(glob.glob(os.path.join(work, "area_*_c[45]*.fit.summary"))):
    name = os.path.basename(summ)[5:-12]; top, tag = name.rsplit("_", 1)
    if tag.endswith("pq"):
        top, tag = top + "_with_PQ_ISE", tag[:-2]
    t = open(summ, errors="ignore").read()
    num = lambda pat: (lambda m: int(m.group(1).replace(",", "")) if m else "")(re.search(pat, t))
    logic = num(r"Total logic elements\s*:\s*([\d,]+)") if tag == "c4" else num(r"Logic utilization \(in ALMs\)\s*:\s*([\d,]+)")
    dsp = num(r"Embedded Multiplier 9-bit elements\s*:\s*([\d,]+)") if tag == "c4" else num(r"Total DSP Blocks\s*:\s*([\d,]+)")
    mem = num(r"Total (?:block )?memory bits\s*:\s*([\d,]+)")
    regs = num(r"Total registers\s*:\s*([\d,]+)")
    fmax = ""
    sta = summ.replace(".fit.summary", ".sta.rpt")
    if os.path.exists(sta):
        f = [float(x) for x in re.findall(r";\s*([\d.]+) MHz\s*;\s*[\d.]+ MHz\s*;\s*clk", open(sta, errors="ignore").read())]
        fmax = round(min(f), 1) if f else ""
    rows.append(dict(block=top, family="Cyclone IV E" if tag == "c4" else "Cyclone V",
                     logic=logic, logic_unit="LE" if tag == "c4" else "ALM", registers=regs,
                     memory_bits=mem, dsp=dsp, dsp_unit="9-bit mult." if tag == "c4" else "DSP block", fmax_mhz=fmax))
if not rows:
    sys.exit("no .fit.summary files found")
out = os.path.join(os.path.dirname(os.path.abspath(work)), "quartus_area.csv")
with open(out, "w", newline="") as f:
    w = csv.DictWriter(f, fieldnames=list(rows[0])); w.writeheader(); w.writerows(rows)
with open(out.replace(".csv", ".tex").replace("quartus_area", "table_quartus_area"), "w") as f:
    f.write("\\begin{tabular}{llrrrrr}\\toprule\nBlock & Family & Logic & Registers & Memory bits & DSP & $F_{\\max}$ (MHz) \\\\\\midrule\n")
    for r in rows:
        f.write(f"{r['block'].replace('_', chr(92) + '_')} & {r['family']} & {r['logic']} {r['logic_unit']} & {r['registers']} & {r['memory_bits']} & {r['dsp']} & {r['fmax_mhz'] or '--'} \\\\\n")
    f.write("\\bottomrule\n\\end{tabular}\n")
for r in rows: print(r)
print("wrote", out)
