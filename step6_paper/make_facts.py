#!/usr/bin/env python3
"""Step 5: turn ../results into LaTeX number macros (facts.tex, leak_facts.tex) and
tables (table_area.tex, table_gap.tex) used by main.tex. Re-run after any experiment
so every number in the paper comes from the data.
Author: Md. Rakib Rayhan
"""
import json, os
import numpy as np
import pandas as pd

H = os.path.dirname(os.path.abspath(__file__)); R = os.path.join(os.path.dirname(H), "results")
T = os.path.join(os.path.dirname(H), "tables")
KEMS = ["ml-kem-512", "ml-kem-768", "ml-kem-1024"]; DSAS = ["ml-dsa-44", "ml-dsa-65", "ml-dsa-87"]
gm = lambda x: float(np.exp(np.log(np.asarray(x, float)).mean()))
F = {}


def f2(x): return f"{x:.2f}"


def main():
    F["NumBuilds"] = str(len(json.load(open(os.path.join(R, "E0_functional_check.json")))))
    p = pd.read_csv(os.path.join(R, "E1_profile.csv"))
    kc = p[p.category == "Keccak-f[1600]"]
    k1 = kc[kc.scheme.isin(KEMS)].share * 100; k2 = kc[kc.scheme.isin(DSAS)].share * 100
    F.update(KeccakShareKemMin=f"{k1.min():.0f}", KeccakShareKemMax=f"{k1.max():.0f}",
             KeccakShareDsaMin=f"{k2.min():.0f}", KeccakShareDsaMax=f"{k2.max():.0f}")
    # DSE
    d = pd.read_csv(os.path.join(R, "E2_dse.csv"), dtype={"mul": str}); d["key"] = d.scheme + d.op
    def g(grp, **kw):
        s = d[d.scheme.isin(grp)]
        for k, v in kw.items(): s = s[s[k] == v]
        return s.set_index("key").cycles
    for nm, grp in [("Kem", KEMS), ("Dsa", DSAS)]:
        it = g(grp, bp="nt", mul="iter", mem="sram"); one = g(grp, bp="nt", mul="1", mem="sram")
        F[f"MulGain{nm}"] = f2(gm(it / one))
        best = max(gm(one / g(grp, bp=b, mul="1", mem="sram")) for b in ["btfn", "bimodal", "gshare"])
        F[f"BpGain{nm}"] = f2(best)
        F[f"CFourLoss{nm}"] = f"{(gm(g(grp, bp='bimodal', mul='1', mem='c4k') / g(grp, bp='bimodal', mul='1', mem='sram')) - 1) * 100:.0f}"
    F["CSixteenLoss"] = f"{max((gm(g(gr, bp='bimodal', mul='1', mem='c16k') / g(gr, bp='bimodal', mul='1', mem='sram')) - 1) * 100 for gr in (KEMS, DSAS)):.0f}"
    # cache
    c = pd.read_csv(os.path.join(R, "E3_cache.csv"))
    ic = c.groupby(["variant", "cache_kb"]).ic_miss.mean() * 100
    F["IcMissBaseTwo"] = f"{ic[('base', 2)]:.0f}"; F["IcMissAllOne"] = f"{ic[('all', 1)]:.1f}"
    F["IcNeedBase"] = str(min(k for k in sorted(c.cache_kb.unique()) if ic[("base", k)] < 1))
    F["IcNeedAll"] = str(min(k for k in sorted(c.cache_kb.unique()) if ic[("all", k)] < 1))
    # extensions
    e = pd.read_csv(os.path.join(R, "E4_extensions.csv")); e = e[e.core == "C1-TB5"]
    base = e[e.variant == "base"].set_index(["scheme", "op"]).cycles
    def sp(v):
        s = e[e.variant == v]
        return [base[(a, o)] / y for a, o, y in zip(s.scheme, s.op, s.cycles)]
    for v, nm in [("all", "All"), ("k", "K"), ("m", "M")]:
        x = sp(v); F[f"{nm}SpeedMin"] = f2(min(x)); F[f"{nm}SpeedMax"] = f2(max(x)); F[f"{nm}SpeedGm"] = f2(gm(x))
    F["KLsSpeed"] = f2(gm(sp("k-ls"))); F["AllLsSpeed"] = f2(gm(sp("all-ls")))
    F["AllLsSpeedMin"] = f2(min(sp("all-ls"))); F["AllLsSpeedMax"] = f2(max(sp("all-ls")))
    F["GccSlow"] = f2(1 / gm(sp("base-gccO2"))); F["GccAllSpeed"] = f2(gm(sp("all-gccO2")))
    pm = pd.read_csv(os.path.join(T, "table_baseline_vs_pqm4.csv"))
    r = pm[pm.scheme.isin(KEMS)].ratio_vs_pqm4
    F["PqmRatioMin"] = f2(r.min()); F["PqmRatioMax"] = f2(r.max())
    l = pd.read_csv(os.path.join(R, "E5_unit_latency.csv")); l = l[l.knob == "lat_keccak"]
    l["sp"] = [base[(a, o)] / y for a, o, y in zip(l.scheme, l.op, l.cycles)]
    F["KLatFast"] = f2(gm(l[l.value == l.value.min()].sp)); F["KLatSlow"] = f2(gm(l[l.value == l.value.max()].sp))
    # area
    ap = os.path.join(T, "area_speedup.csv")
    if os.path.exists(ap):
        a2 = pd.read_csv(ap).set_index("variant").area_overhead_pct
        F["AllAreaPct"] = f"{a2['all']:.0f}"; F["AllLsAreaPct"] = f"{a2['all-ls']:.0f}"
    ar = pd.read_csv(os.path.join(R, "E7_area.csv")).set_index("block")["ge"]
    F["LsGE"] = f"{ar[ar.index.str.startswith('pq.keccak-ls')].iloc[0]:,}"
    F["KfGE"] = f"{ar[ar.index.str.startswith('pq.keccak (')].iloc[0]:,}"
    ff = pd.read_csv(os.path.join(R, "E7_area.csv")).set_index("block")["ff"]
    F["LsFF"] = f"{ff[ff.index.str.startswith('pq.keccak-ls')].iloc[0]:,}"
    cp = ar[ar.index.str.startswith("Core with integrated")]
    if len(cp):
        cb = ar[ar.index.str.startswith("Baseline")].iloc[0]
        F["CorePqGE"] = f"{cp.iloc[0] / 1000:.1f}"; F["CorePqAddGE"] = f"{(cp.iloc[0] - cb) / 1000:.1f}"
    # RTL validation
    vp = os.path.join(R, "V2_rtl_validation.csv")
    if os.path.exists(vp):
        v = pd.read_csv(vp); F["ValRuns"] = str(len(v)); F["ValMaxErr"] = f"{v.error_pct.abs().max():.3f}"
        F["ValAllExact"] = "yes" if v.bit_exact.all() else "no"
    # compilers
    j = json.load(open(os.path.join(R, "E0_functional_check.json")))
    F["GccDivPrefix"] = str(j["ml-kem-768/prefix-gccO2"]["div_instr"]); F["GccDivBase"] = str(j["ml-kem-768/base-gccO2"]["div_instr"])
    with open(os.path.join(H, "facts.tex"), "w") as f:
        f.write("% generated by make_facts.py -- do not edit by hand\n")
        for k, v in F.items():
            f.write(f"\\newcommand{{\\Fact{k}}}{{{v}}}\n")
    print("facts.tex:", len(F), "macros")
    leak_facts(); leak_facts_long(); area_table(); gap_table(); compiler_table()


def leak_facts():
    p = os.path.join(R, "E6_leakage.csv")
    if not os.path.exists(p):
        open(os.path.join(H, "leak_facts.tex"), "w").write("\\item E6 not run yet.\n"); return
    d = pd.read_csv(p); out = []
    for test in d.test.unique():
        s = d[d.test == test]
        for _, r in s[s.leak == 1].groupby(["variant", "hw"]).agg(schemes=("scheme", lambda x: ",".join(sorted(set(x)))),
                                                                  t=("t", lambda x: max((float(v) for v in x), key=abs)), spread=("spread", "max")).reset_index().iterrows():
            out.append(f"\\item {test}: LEAK for variant \\texttt{{{r.variant}}} on \\texttt{{{r.hw}}} ({r.schemes}); "
                       f"max $|t|$={abs(r.t):.1f}, max spread {r.spread} cycles.")
        ok = s.groupby(["variant", "hw"]).leak.max(); n_ok = int((ok == 0).sum())
        out.append(f"\\item {test}: {n_ok} of {len(ok)} (variant, hardware) pairs show no leak at $|t|\\le4.5$ for all three ML-KEM levels.")
    open(os.path.join(H, "leak_facts.tex"), "w").write("\n".join(o.replace("_", "\\_").replace("\\\\_", "\\_") for o in out) + "\n")
    print("leak_facts.tex:", len(out), "items")


def leak_facts_long():
    p = os.path.join(R, "E6c_leakage_long.csv"); out = []
    if os.path.exists(p):
        d = pd.read_csv(p)
        for _, r in d[d.leak == 1].iterrows():
            out.append(f"\\item E6c {r.test}: \\texttt{{{r.variant}}} on \\texttt{{{r.hw}}}: $|t|$={abs(float(r.t)) if str(r.t) != 'inf' else 'inf'}, "
                       f"$\\Delta$mean={r.delta_mean_cycles} cycles, $d$={r.cohen_d}, spread {r.spread} cycles.")
        n = d.groupby(["variant", "hw"]).leak.max()
        out.append(f"\\item E6c: {int((n == 0).sum())} of {len(n)} (code, hardware) pairs show no leak in either test.")
    open(os.path.join(H, "leak_facts_long.tex"), "w").write("\n".join(o.replace("_", "\\_").replace("\\\\_", "\\_") for o in out) + "\n")


def compiler_table():
    j = json.load(open(os.path.join(R, "E0_functional_check.json")))
    order = [("base", "PQClean (current)", "clang", "-O2"), ("Os", "PQClean (current)", "clang", "-Os"),
             ("base-gccO2", "PQClean (current)", "gcc", "-O2"), ("base-gccOs", "PQClean (current)", "gcc", "-Os"),
             ("prefix-clangO2", "pre-2024 (/ q in C)", "clang", "-O2"), ("prefix-clangOs", "pre-2024 (/ q in C)", "clang", "-Os"),
             ("prefix-gccO2", "pre-2024 (/ q in C)", "gcc", "-O2"), ("prefix-gccOs", "pre-2024 (/ q in C)", "gcc", "-Os")]
    with open(os.path.join(T, "table_compiler.tex"), "w") as f:
        f.write("\\begin{tabular}{lllrrr}\\toprule\nSource & Compiler & Opt. & ML-KEM-512 & ML-KEM-768 & ML-KEM-1024 \\\\\\midrule\n")
        for key, src, cc, opt in order:
            vals = [str(j.get(f"{s_}/{key}", {}).get("div_instr", "--")) for s_ in KEMS]
            f.write(f"{src} & {cc} & {opt} & " + " & ".join(vals) + " \\\\\n")
        f.write("\\bottomrule\n\\end{tabular}\n")


def area_table():
    p = os.path.join(R, "E7_area.csv")
    if not os.path.exists(p): return
    a = pd.read_csv(p)
    with open(os.path.join(T, "table_area.tex"), "w") as f:
        f.write("\\begin{tabular}{lrrrr}\\toprule\nBlock & GE logic (est.) & Flip-flops & LUT4 & RAM bits \\\\\\midrule\n")
        for _, r in a.iterrows():
            rb = int(r.ram_bits) if "ram_bits" in r and r.ram_bits == r.ram_bits else 0
            f.write(f"{r.block.replace('$', '').replace('&', 'and').replace('_', ' ')} & {int(r['ge']):,} & {int(r.ff):,} & {int(r.lut4):,} & {rb:,} \\\\\n")
        f.write("\\bottomrule\n\\end{tabular}\n")


def gap_table():
    rows = [("Alkim et al. 2020", "--", "--", "RV32", "partial", "no Keccak", "--"),
            ("RISQ-V 2020", "--", "--", "RV32", "--", "yes", "--"),
            ("Karl et al. 2023", "--", "DSA only", "RV32", "--", "yes", "--"),
            ("PQ.V.ALU.E 2024", "--", "yes", "RV32", "partial", "no Keccak", "--"),
            ("PQCUARK 2025", "yes", "yes", "RV64", "--", "yes", "--"),
            ("KyberSlash 2025", "partly", "KEM", "real HW", "--", "--", "fixed platforms"),
            ("Mishra et al. 2026", "--", "--", "RV64 cores", "whole cores", "--", "yes (not PQC)"),
            ("Phantom 2026", "yes", "KEM", "one M4", "--", "--", "one core"),
            ("This work", "yes", "yes", "RV32 in-order", "yes", "yes, latency-swept", "per knob, with ISE")]
    with open(os.path.join(T, "table_gap.tex"), "w") as f:
        f.write("% from the literature review; verify each cell [CHECK WITH AUTHOR]\n")
        f.write("\\resizebox{\\linewidth}{!}{\\begin{tabular}{lllllll}\\toprule\nWork & FIPS 203/204 & KEM+DSA & Target & $\\mu$arch DSE & ISE incl.\\ Keccak & Timing leakage \\\\\\midrule\n")
        for r in rows: f.write(" & ".join(r) + " \\\\\n")
        f.write("\\bottomrule\n\\end{tabular}}\n")


if __name__ == "__main__":
    main()


# ------------------------------------------------------------------ extra paper tables (v2)
def table_cores():
    """All reference cores x code variants x schemes: cycles per operation (C-RTL from V2 is separate)."""
    e = pd.read_csv(os.path.join(R, "E4_extensions.csv"))
    cores = ["C0-Min", "C1-TB5", "C2-Emb", "C3-App"]
    vs = [("base", "base"), ("m", "m"), ("k", "k"), ("all", "all"), ("all-ls", "all-ls")]
    with open(os.path.join(T, "table_cores.tex"), "w") as f:
        f.write("\\begin{tabular}{llrrrrrr}\\toprule\n & & \\multicolumn{3}{c}{ML-KEM-768 (kcycles)} & \\multicolumn{3}{c}{ML-DSA-65 (kcycles)}\\\\\n"
                "\\cmidrule(lr){3-5}\\cmidrule(lr){6-8}\nCore & Code & KeyGen & Encaps & Decaps & KeyGen & Sign & Verify \\\\\\midrule\n")
        for c in cores:
            for i, (v, lab) in enumerate(vs):
                cells = []
                for s_, ops in (("ml-kem-768", ["KeyGen", "Encaps", "Decaps"]), ("ml-dsa-65", ["KeyGen", "Sign", "Verify"])):
                    for o in ops:
                        r = e[(e.scheme == s_) & (e.core == c) & (e.variant == v) & (e.op == o)]
                        cells.append(f"{r.cycles.iloc[0] / 1000:,.0f}" if len(r) else "--")
                f.write(f"{c if i == 0 else ''} & {lab} & " + " & ".join(cells) + " \\\\\n")
            if c != cores[-1]:
                f.write("\\midrule\n")
        f.write("\\bottomrule\n\\end{tabular}\n")


def table_leak_effect():
    d = pd.read_csv(os.path.join(R, "E6c_leakage_long.csv"))
    d = d[d.hw != "CT-ref"]
    lab = {"base": "PQClean, clang", "prefix": "pre-2024, clang", "prefix-gccO2": "pre-2024, gcc -O2", "prefix-gccOs": "pre-2024, gcc -Os",
           "kslash": "forced division, clang", "base-gccO2": "PQClean, gcc -O2", "m": "+modmul ISE", "all": "+all ISE",
           "all-gccO2": "+all ISE, gcc", "allz": "+all ISE + pq.cmul", "allz-gccO2": "+all ISE + pq.cmul, gcc"}
    with open(os.path.join(T, "table_leak_effect.tex"), "w") as f:
        f.write("\\begin{tabular}{lllrrrr}\\toprule\nCode & Hardware & Test & $|t|$ & $\\Delta\\bar{c}$ (cycles) & $d$ & Spread (cycles) \\\\\\midrule\n")
        rows = d[d.leak == 1]
        for _, r in rows.iterrows():
            t = "inf" if str(r.t) == "inf" else f"{abs(float(r.t)):.1f}"
            test = "FvR" if r.test.startswith("fixed") else "VvI"
            f.write(f"{lab[r.variant]} & {r.hw} & {test} & {t} & {r.delta_mean_cycles:.1f} & {abs(float(r.cohen_d)):.2f} & {r.spread} \\\\\n")
        f.write("\\bottomrule\n\\end{tabular}\n")


if __name__ == "__main__":
    table_cores(); table_leak_effect(); print("extra tables written")


# ------------------------------------------------------------------ board and Quartus tables (v3)
def table_board_quartus():
    b = pd.read_csv(os.path.join(R, "V3_board_EP4CE6.csv"))
    b2 = pd.read_csv(os.path.join(R, "V3b_board_EP4CE6_pq.csv"))
    b = pd.concat([b, b2[b.columns.intersection(b2.columns)]], ignore_index=True)
    with open(os.path.join(T, "table_board.tex"), "w") as f:
        f.write("\\begin{tabular}{llrrrrc}\\toprule\nKernel & Multiplier & Board cycles & RTL cycles & PQ-uArch cycles & Difference & Hash match \\\\\\midrule\n")
        for _, r in b.iterrows():
            f.write(f"{r.kernel} & {'embedded' if r.mul_fast else 'serial'} & {r.board_cycles:,} & {r.rtl_cycles:,} & {r.sim_cycles:,} & {r.diff_cycles} & {'yes' if r.hash_match else 'no'} \\\\\n")
        f.write("\\bottomrule\n\\end{tabular}\n")
    q = pd.read_csv(os.path.join(R, "E8_quartus_area.csv"))
    names = {"cpu_top_pipe_riscv": "RV32IM 5-stage core (author's RTL)", "pq_kmont": "ML-KEM modmul (pq.kmul/kmred/kbar)",
             "pq_kbfly": "ML-KEM packed butterfly (pq.kct/kgs)", "pq_dmont": "ML-DSA modmul (pq.dmul)",
             "pq_keccak": "Keccak, one round per cycle", "pq_keccak_ls_v1": "Keccak, lane-serial v1 (asynchronous read)",
             "pq_keccak_ls": "Keccak, lane-serial v2 (block RAM)", "rv32m_mul": "RV32M single-cycle multiplier",
             "cpu_top_pipe_riscv_with_PQ_ISE": "Core with integrated pq.* instructions"}
    fm = lambda v: "--" if v != v else f"{v:.1f}"
    pend = " & \\multicolumn{4}{c}{\\CHK{rerun Quartus}}"
    with open(os.path.join(T, "table_quartus_area.tex"), "w") as f:
        f.write("\\begin{tabular}{lrrrrrrrr}\\toprule\n & \\multicolumn{4}{c}{Cyclone IV E (EP4CE22F17C6)} & \\multicolumn{4}{c}{Cyclone V (5CSEMA5F31C6)}\\\\\n"
                "\\cmidrule(lr){2-5}\\cmidrule(lr){6-9}\nBlock & LEs & Regs & 9-bit mult. & $F_{\\max}$ & ALMs & Regs & DSP & $F_{\\max}$ \\\\\\midrule\n")
        for blk in [b for b in names if b in set(q.block)]:
            cells = ""
            for fam in ["Cyclone IV E", "Cyclone V"]:
                c = q[(q.block == blk) & (q.family == fam)]
                if len(c):
                    c = c.iloc[0]; cells += f" & {c.logic:,} & {c.registers:,} & {c.dsp} & {fm(c.fmax_mhz)}"
                else:
                    cells += pend
            f.write(f"{names[blk]}{cells} \\\\\n")
        f.write("\\bottomrule\n\\end{tabular}\n")
    print("board and Quartus tables written")


if __name__ == "__main__":
    table_board_quartus()


# ------------------------------------------------------------------ v4: ISE in RTL, seeds, all levels
def table_ise_rtl_and_seeds():
    p = os.path.join(R, "V4_rtl_ise_validation.csv")
    if os.path.exists(p):
        v4 = pd.read_csv(p); v2 = pd.read_csv(os.path.join(R, "V2_rtl_validation.csv"))
        with open(os.path.join(T, "table_ise_rtl.tex"), "w") as f:
            f.write("\\begin{tabular}{lllrrrrc}\\toprule\nKernel & Compiler & Multiplier & Base RTL cycles & ISE RTL cycles & ISE sim.\\ cycles & Speed-up & Exact \\\\\\midrule\n")
            for _, r in v4.iterrows():
                b = v2[(v2.kernel == r.kernel) & (v2.compiler == r.compiler) & (v2.mul_fast == r.mul_fast)].rtl_cycles.iloc[0]
                f.write(f"{r.kernel} ({r.code}) & {r.compiler} & {'embedded' if r.mul_fast else 'serial'} & {b:,} & {r.rtl_cycles:,} & {r.sim_cycles:,} & {b / r.rtl_cycles:.2f}$\\times$ & {'yes' if (r.error_pct == 0 and r.bit_exact) else 'no'} \\\\\n")
            f.write("\\bottomrule\n\\end{tabular}\n")
        sp = []
        for _, r in v4.iterrows():
            b = v2[(v2.kernel == r.kernel) & (v2.compiler == r.compiler) & (v2.mul_fast == r.mul_fast)].rtl_cycles.iloc[0]
            sp.append(b / r.rtl_cycles)
        extra = {"IseRuns": str(len(v4)), "IseMaxErr": f"{v4.error_pct.abs().max():.3f}", "IseSpMin": f2(min(sp)), "IseSpMax": f2(max(sp))}
        ker = [x for x, k in zip(sp, v4.kernel) if "NTT" in k]; full = [x for x, k in zip(sp, v4.kernel) if "NTT" not in k]
        extra.update({"IseKerMin": f2(min(ker)), "IseKerMax": f2(max(ker)), "IseFullMin": f2(min(full)), "IseFullMax": f2(max(full)),
                      "IseExact": str(int(((v4.error_pct == 0) & (v4.bit_exact == 1)).sum()))})
    else:
        extra = {}
    p = os.path.join(R, "E6d_leakage_seeds.csv")
    if os.path.exists(p):
        d = pd.read_csv(p)
        c = pd.read_csv(os.path.join(R, "E6c_leakage_long.csv"))
        c = c[(c.scheme == "ml-kem-768") & c.variant.isin(d.variant.unique()) & c.hw.isin(d.hw.unique())].copy()
        c["seed"] = 0
        d = pd.concat([c[d.columns], d], ignore_index=True)
        lab = {"base": "PQClean, Clang", "base-gccO2": "PQClean, GCC -O2", "prefix-gccO2": "pre-2024, GCC -O2",
               "allz": "\\texttt{allz}, Clang"}
        nk = d.seed.nunique()
        with open(os.path.join(T, "table_leak_seeds.tex"), "w") as f:
            f.write("\\begin{tabular}{llrrrrrr}\\toprule\n & & \\multicolumn{3}{c}{FvR} & \\multicolumn{3}{c}{VvI}\\\\\n"
                    "\\cmidrule(lr){3-5}\\cmidrule(lr){6-8}\n"
                    "Code & Hardware & dep. & flagged & median $|t|$ & dep. & flagged & median $|t|$ \\\\\\midrule\n")
            for v in lab:
                for hw in ["EarlyDiv", "EarlyMul-rs2", "EarlyMul-any"]:
                    cells = []
                    for test in ["fixed-vs-random ct", "valid-vs-invalid ct"]:
                        s_ = d[(d.variant == v) & (d.hw == hw) & (d.test == test)]
                        tt = sorted(float("inf") if str(x) == "inf" else abs(float(x)) for x in s_.t)
                        med = (tt[len(tt) // 2 - 1] + tt[len(tt) // 2]) / 2 if len(tt) % 2 == 0 else tt[len(tt) // 2]
                        cells += [f"{int((s_.distinct > 1).sum())}/{len(s_)}", f"{int(s_.leak.sum())}/{len(s_)}", f"{med:.1f}"]
                    f.write(f"{lab[v]} & {hw} & " + " & ".join(cells) + " \\\\\n")
            f.write("\\bottomrule\n\\end{tabular}\n")
        g = d[(d.hw == "EarlyMul-rs2") & (d.variant == "base-gccO2") & (d.test == "fixed-vs-random ct")]
        extra.update({"SeedKeys": str(nk), "SeedRuns": str(len(d)),
                      "SeedGccRsFlag": str(int(g.leak.sum())), "SeedGccRsDep": str(int((g.distinct > 1).sum()))})
        # every (code, hardware, test) cell: is the input dependence the same for all key pairs?
        dep = d.groupby(["variant", "hw", "test"]).distinct.apply(lambda x: (x > 1).all() or (x == 1).all())
        extra["SeedDepConsistent"] = "all" if dep.all() else f"{int(dep.sum())} of {len(dep)}"
    p = os.path.join(R, "E6e_leakage_levels_long.csv")
    if os.path.exists(p):
        d = pd.read_csv(p)
        with open(os.path.join(T, "table_leak_levels.tex"), "w") as f:
            f.write("\\begin{tabular}{llrrrr}\\toprule\n & & \\multicolumn{2}{c}{ML-KEM-512} & \\multicolumn{2}{c}{ML-KEM-1024}\\\\\n\\cmidrule(lr){3-4}\\cmidrule(lr){5-6}\n"
                    "Code & Hardware & FvR $|t|$ & VvI $|t|$ & FvR $|t|$ & VvI $|t|$ \\\\\\midrule\n")
            for v in ["base", "kslash", "m", "all", "allz"]:
                for hw in ["CT-ref", "EarlyDiv", "EarlyMul-rs2", "EarlyMul-any"]:
                    cells = []
                    for sch in ["ml-kem-512", "ml-kem-1024"]:
                        for test in ["fixed-vs-random ct", "valid-vs-invalid ct"]:
                            r = d[(d.scheme == sch) & (d.variant == v) & (d.hw == hw) & (d.test == test)].iloc[0]
                            t = "inf" if str(r.t) == "inf" else f"{abs(float(r.t)):.1f}"
                            cells.append(t + ("$^\\bullet$" if r.leak else ""))
                    f.write(f"\\texttt{{{v}}} & {hw} & " + " & ".join(cells) + " \\\\\n")
            f.write("\\bottomrule\n\\end{tabular}\n")
    p = os.path.join(R, "E6e_leakage_levels_long.csv")
    if os.path.exists(p):
        e = pd.read_csv(p); c = pd.read_csv(os.path.join(R, "E6c_leakage_long.csv"))
        c = c[c.scheme == "ml-kem-768"].set_index(["variant", "hw", "test"]).leak
        e["ref"] = [c[(v, h, t)] for v, h, t in zip(e.variant, e.hw, e.test)]
        diff = e[e.leak != e.ref]
        extra.update({"LevRuns": str(len(e)), "LevAgree": str(int((e.leak == e.ref).sum())),
                      "LevCtLeaks": str(int(e[e.hw == "CT-ref"].leak.sum()))})
        print("E6e cells that differ from ML-KEM-768:\n", diff[["scheme", "variant", "hw", "test", "t", "leak"]])
    if extra:
        with open(os.path.join(H, "facts.tex"), "a") as f:
            for k, v in extra.items():
                f.write(f"\\newcommand{{\\Fact{k}}}{{{v}}}\n")
    print("v4 tables written")


def table_v5():
    """v5: Zkt labelling table, TVLA-controls table (E6f), comparison with pqm4 and published ISE cycle counts."""
    extra = {}
    # ---- Zkt labelling (by construction of the model) joined with measured leak flags (E6c)
    c = pd.read_csv(os.path.join(R, "E6c_leakage_long.csv"))
    cfg = [("CT-ref", "single-cycle", "yes", "fixed", "n/a"),
           ("EarlyDiv", "single-cycle", "yes", "early-terminating", "outside Zkt"),
           ("EarlyMul-rs2", "early-terminating on rs2", "no", "fixed", "n/a"),
           ("EarlyMul-any", "early-terminating on either operand", "no", "fixed", "n/a")]
    builds = [("base", "clang"), ("base-gccO2", "gcc"), ("prefix", "clang"), ("prefix-gccO2", "gcc"), ("allz", "clang")]
    with open(os.path.join(T, "table_zkt.tex"), "w") as f:
        f.write("\\begin{tabular}{lllcccccc}\\toprule\n & & & & \\multicolumn{5}{c}{FvR or VvI flagged ($|t|>4.5$)}\\\\\n"
                "\\cmidrule(lr){5-9}\nHardware & Multiplier & Divider & Zkt MUL & "
                + " & ".join(f"\\texttt{{{b}}}" for b, _ in builds) + " \\\\\\midrule\n")
        for hw, mul, zk, dv, dz in cfg:
            cells = []
            for b, _ in builds:
                r = c[(c.variant == b) & (c.hw == hw)]
                cells.append("\\checkmark" if r.leak.max() else "--")
            f.write(f"{hw} & {mul} & {dv} & {zk} & " + " & ".join(cells) + " \\\\\n")
        f.write("\\bottomrule\n\\end{tabular}\n")
    zk = {}
    for hw, mul, z, dv, dz in cfg:
        zk[hw] = z
    # ZktPreLeak: a Zkt-compliant core (single-cycle mul) still leaks on pre-2024 gcc code through its divider
    r = c[(c.hw == "EarlyDiv") & (c.variant == "prefix-gccO2")]
    extra["ZktDivGccLeak"] = "yes" if r.leak.max() else "no"
    r = c[(c.hw == "EarlyDiv") & (c.variant == "prefix")]
    extra["ZktDivClangLeak"] = "yes" if r.leak.max() else "no"
    # ---- TVLA controls
    p = os.path.join(R, "E6f_tvla_controls.csv")
    if os.path.exists(p):
        d = pd.read_csv(p)
        d["leak"] = [int(str(x) == "inf" or abs(float(x)) > 4.5) for x in d.t]
        with open(os.path.join(T, "table_tvla_controls.tex"), "w") as f:
            f.write("\\begin{tabular}{lrrrrr}\\toprule\nHardware & runs & zero variance (both classes) & A/A passed & flagged by $t$ & $\\max|t_{AA}|$ \\\\\\midrule\n")
            for hw in ["CT-ref", "EarlyDiv", "EarlyMul-rs2", "EarlyMul-any"]:
                g = d[d.hw == hw]
                aa = [abs(float(x)) for x in list(g.aa_t_class0) + list(g.aa_t_class1) if str(x) != "inf"]
                f.write(f"{hw} & {len(g)} & {int(g.zero_var.sum())} & {int(g.aa_pass.sum())} & {int(g.leak.sum())} & {max(aa):.2f} \\\\\n")
            f.write("\\bottomrule\n\\end{tabular}\n")
        extra.update(AaRuns=str(len(d)), AaPass=str(int(d.aa_pass.sum())), AaZeroVar=str(int(d.zero_var.sum())),
                     AaInfT=str(int(sum(str(x) == "inf" for x in d.t))))
    # ---- comparison with pqm4 and published cycle counts (ML-KEM-768 / ML-DSA-65); external values are from the literature report
    e4 = pd.read_csv(os.path.join(R, "E4_extensions.csv"))
    def ours(core, var, scheme, op):
        r = e4[(e4.core == core) & (e4.variant == var) & (e4.scheme == scheme) & (e4.op == op)]
        return int(r.cycles.iloc[0])
    rows = [("pqm4 Cortex-M4 \\texttt{clean} (PQClean C)", (988722, 1138225, 1387984), None),
            ("pqm4 Cortex-M4 \\texttt{m4fspeed}/\\texttt{m4f} (assembly)", (642096, 658754, 707827), None)]
    ours_rows = []
    for core in ["C2-Emb"]:
        for var, lab in [("base", "\\texttt{base} (PQClean C)"), ("all", "\\texttt{all}"), ("all-ls", "\\texttt{all-ls}")]:
            ours_rows.append((f"This work, {core}, {lab}",
                              tuple(ours(core, var, "ml-kem-768", o) for o in ["KeyGen", "Encaps", "Decaps"]),
                              tuple(ours(core, var, "ml-dsa-65", o) for o in ["KeyGen", "Sign", "Verify"])))
    with open(os.path.join(T, "table_sota_cycles.tex"), "w") as f:
        f.write("\\begin{tabular}{lrrrrrr}\\toprule\n & \\multicolumn{3}{c}{ML-KEM-768} & \\multicolumn{3}{c}{ML-DSA-65}\\\\\n"
                "\\cmidrule(lr){2-4}\\cmidrule(lr){5-7}\nSystem & KeyGen & Encaps & Decaps & KeyGen & Sign & Verify \\\\\\midrule\n")
        for lab, k, s in rows:
            f.write(lab + " & " + " & ".join(f"{x:,}" for x in k) + " & \\multicolumn{3}{c}{not compared} \\\\\n")
        f.write("\\midrule\n")
        for lab, k, s in ours_rows:
            f.write(lab + " & " + " & ".join(f"{x:,}" for x in k + s) + " \\\\\n")
        f.write("\\bottomrule\n\\end{tabular}\n")
    if extra:
        with open(os.path.join(H, "facts.tex"), "a") as f:
            for k, v in extra.items():
                f.write(f"\\newcommand{{\\Fact{k}}}{{{v}}}\n")
    print("v5 tables written", extra)


if __name__ == "__main__":
    table_ise_rtl_and_seeds()
    table_v5()
