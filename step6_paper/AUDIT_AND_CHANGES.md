# PQ-uArch paper: audit, to-do list and change log

Paper: `step6_paper/main.tex` (Elsevier `elsarticle`, preprint, 12 pt, numbered references, `elsarticle-num`).
Upload folder (flat, as Editorial Manager requires): `step6_paper/submission/`, rebuilt by `./make_submission.sh`.
Status: compiles with no errors, no undefined references or citations, 33 pages. The only remaining
overfull box (2.6 pt, title page) comes from the elsarticle class itself; it also appears in an empty
elsarticle document.

---

## 1. Requirement and risk table

### 1a. Supervisor checklist (from the guideline text you attached; the .pptx itself was not attached)

| # | Requirement | Status | Location | Fix / note |
|---|---|---|---|---|
| 1 | Abstract 200–300 words: objective, method, results, conclusion | Present | Abstract | 233 words. Also meets the JSA limit (≤ 250) and has no citations. "Updated with all 499B work": does not apply unless this paper is your 499B report [CHECK WITH AUTHOR] |
| 2 | Contributions as bullets, novelty at the end | Present | §1 | 5 bullets + a novelty sentence after them (worded "to our knowledge") |
| 3 | 10–15 recent works, intro paragraph, 3–4 sentence gap paragraph | Present | §3 | 18 works since 2017 (16 since 2020; slightly above 15 — trim if your supervisor wants). Intro paragraph + 4-sentence **Gap** paragraph + Table 1 |
| 4a | Experimental material (benchmarks, RTL, toolchains) | Present | §4.1, §4.5, §4.9 | PQClean commit, Clang 18.1.3, GCC 13.2.0, Icarus 12.0, Yosys 0.71, author's core RTL |
| 4b | Settings table (the "hyper-parameters") | Present | Tables 2, 3 | Timing-model parameters + reference cores |
| 4c | Step-by-step procedure of the main method | Present | §4.9 | 4-step validation procedure; leakage test procedure in §4.7 |
| 4d | Architecture diagram | Partial | Fig. 1 | Fig. 1 is a framework/flow diagram. There is no pipeline or custom-unit block diagram. If your supervisor wants one, draw the 5-stage pipeline with the custom-0 unit in EX (from your core RTL) [AUTHOR TO DECIDE] |
| 4e | Flowchart of the whole system | Present | Fig. 1 | |
| 4f | Relevant equations, numbered | Present | Eqs. (1)–(9) | All numbered and referenced with `\eqref` |
| 5a | Table comparing with existing works at the end of Results | Present | Table 14, §5.7 | Reported values come from the cited works; verify each one [CHECK WITH AUTHOR] |
| 5b | Table of ALL cores and configurations with all metrics | Present | Table 10 + released CSV | Table 10: 4 cores × 5 variants × 6 operations; all 6 schemes in `results/E4_extensions.csv` |
| 5c | Final hardware specifications (board, resources, power) | Partial | Tables 9, 7 | Resources: Yosys GE/LUT4/FF/RAM bits. **No board measurement or power** (not done). Stated as limitations. Board kit ready in `step2_rtl_validation/board_kit` |
| 5d | Ablation study | Present | Fig. 5, Fig. 6, §5.4 | m / mb / k / all / allz; Keccak and modmul latency sweeps |
| 5e | Generalisation / validation evidence | Present | §5.1, Tables 6–8 | RTL cycle-exact (24/24), bit-exact outputs, pqm4 consistency, 3 ML-KEM levels in E6 |
| 6 | Limitations: real ones only | Present | §6 | 8 limitations, all true for this work (one added: single key pair per leakage run) |
| 7 | Future work as a paragraph | Present | §6 | Marked for you to rewrite in your own words |
| 8a | Overleaf edit-access link | Missing | — | You create the project: upload `submission/` to Overleaf and share an edit link [AUTHOR TO DO] |
| 8b | Contribution table (who did what) | Partial | CRediT section + §3 below | Only you are listed; add co-authors / supervisor [CHECK WITH AUTHOR] |
| 8c | Original figure files for the Drive folder | Present | §4 below | Vector PDFs, PNG previews and the scripts that make them |

### 1b. .tex / .bib checks

| Check | Status | Fix made |
|---|---|---|
| Compiles with no errors | Pass | Real elsarticle class installed and used |
| `\label`/`\ref` for every figure, table, equation; no hard-coded numbers | Pass | All 8 figures, 14 tables, 9 equations labelled; every number comes from `facts.tex` macros or generated tables |
| Every equation numbered | Pass | `equation`/`align` only |
| All references from .bib; every cited key exists | Pass | 0 undefined citations; 46 entries |
| No `number={}` / `month={}` in .bib | Pass | Removed from every entry |
| No missing fields | Pass with notes | bibtex warns only about 3 workshop papers without page numbers (they have none). Uncertain fields are flagged with `% [CHECK WITH AUTHOR]` comments above the entry |
| Acronyms protected in titles | Pass | `{RISC-V}`, `{ISA}`, `{FIPS}`, `{SHA-3}`, `{CRYSTALS-Kyber}`, `{ML-KEM}`, `{NIST}`, `{PQC}`, `{ARM}`, … |
| No `\\` to start new lines in text | Pass | Only inside tables |
| No figure/table past the margins; no overfull boxes | Pass | All wide tables fixed (resized or p-columns). Only the class's own 2.6 pt title-page box remains |
| Math symbols consistent | Pass | $t_i, R_r, s_i, \lambda_i, p_{br}, p_j, \ell_{lu}, \beta, L, \Delta\bar c, d$ defined once and reused |

### 1c. JSA (Elsevier) requirements (research report of 18 Nov 2026)

| Requirement | Status | Note |
|---|---|---|
| Abstract ≤ 250 words, no citations, abbreviations defined | Pass | 233 words |
| 1–7 keywords | Pass | 7 |
| Numbered references `[1]`, `elsarticle-num` | Pass | |
| Highlights 3–5 bullets, ≤ 85 characters each, separate file | Pass | `highlights.txt` (74–79 characters) |
| Graphical abstract (optional; no GenAI images) | Not done | Optional [AUTHOR TO DECIDE] |
| CRediT statement | Partial | Co-authors missing [CHECK WITH AUTHOR] |
| Declaration of competing interest (+ declarations tool in Editorial Manager) | Present | Confirm wording; complete the tool at submission |
| Funding sentence | Present | Exact Elsevier no-grant sentence; confirm [CHECK WITH AUTHOR] |
| Data availability | Present | Repo URL; Zenodo DOI missing [CHECK WITH AUTHOR] |
| GenAI declaration, exact heading and template | Present | Needs your decision (see §2 D1) |
| Figures as separate files, vector | Pass | `submission/Figure_1..8.pdf` |
| Tables as editable text | Pass | |
| Flat upload folder (no subfolders) | Pass | `submission/` |
| Author vitae (≤ 100 words) + passport photo per author | Missing | Placeholder `\bio` comment at the end; needed by the first revision at the latest [AUTHOR TO WRITE] |
| Full affiliation with country | Present | Check the postal address [CHECK WITH AUTHOR] |

### 1d. Rejection-risk review (skeptical reviewer / editor screen)

| # | Risk | Likelihood of rejection | Location | Fix |
|---|---|---|---|---|
| R1 | JSA scope says it "does not focus on hardware design" | Medium | Whole paper | Framed as HW/SW co-design: compiler effects, constant-time software, ISA, simulator. Stress this in the cover letter [AUTHOR TO WRITE] |
| R2 | Simulation-only results | Medium (was high) | §5.1, §6 | Cycle-exact RTL validation added. The predictor and cache models are not RTL-validated, which is stated. Board measurement would lower the risk further [CHECK WITH AUTHOR] |
| R3 | Area from a generic Yosys flow, not a cell library or Quartus | Medium | §4.8, Table 9, §6 | Called "estimates" everywhere; stated as a limitation. Option: Quartus synthesis of the units for real ALM numbers [AUTHOR TO DECIDE] |
| R4 | Unfair comparison with prior ISEs (different cores, baselines, technologies) | Medium | §5.7, Table 14 | Text and caption say the values are not directly comparable. Values come from abstracts and snippets, so verify each one [CHECK WITH AUTHOR] |
| R5 | Statistical validity of the t-test in a deterministic simulator | Medium | §4.7, §5.6 | Effect sizes ($\Delta\bar c$, $d$) reported next to $t$; trial counts stated; borderline 400-trial runs disclosed; single key pair added to limitations |
| R6 | Claims stronger than evidence | Low (after fixes) | Abstract, §5, §7 | Softened: "suggest", "in our results", "to our knowledge"; "exploitable in principle"; no key-recovery claim; ML-DSA ratio left unexplained instead of guessed |
| R7 | Novelty overstated | Medium | §1, §3 | No "first ISE / first Keccak instruction / first TVLA" claims. Concurrent work (PQCUARK, HORCRUX, OpenTitan, Phantom, Mishra) cited and positioned |
| R8 | Preprints, slides and incomplete author lists in references | Medium | .bib | 4 preprints + 1 slide deck flagged; author names missing for 3 entries [CHECK WITH AUTHOR]. Replace with the formal publication where one exists |
| R9 | Number mismatch between abstract, text, tables and data | Low | All | All numbers generated from `results/` via `facts.tex`; abstract values are rounded from the same macros |
| R10 | Reproducibility: is everything claimed as released actually released? | Medium | Data availability | GitHub repo has the code, but **the paper changes from today are not pushed yet**; Zenodo DOI missing [CHECK WITH AUTHOR] |
| R11 | Placeholder text left in the PDF | High if left | Red marks | Remove every red `[CHECK WITH AUTHOR]` before submission (or set `\CHK` to empty once resolved) |
| R12 | AI-use disclosure missing or wrong | High if wrong | Declarations | Template present; wording is your decision (§2 D1) |
| R13 | Plagiarism / text reuse | Low–medium | All prose | Prose was newly written, not copied from sources or your earlier reports. Run the draft through a similarity check after you rewrite it [AUTHOR TO DO] |
| R14 | Custom instructions not integrated in the RTL core | Low–medium | §4.3, §6 | Stated; unit latencies come from unit RTL |
| R15 | Figure legibility (small text in Fig. 3 heatmap) | Low | Fig. 3 | Acceptable; enlarge fonts if a reviewer asks |

---

## 2. Items you must write, verify or decide

**Write [AUTHOR TO WRITE]**
1. Rewrite the whole draft in your own words. Your supervisor's rule says AI-written prose is not allowed.
2. Future-work paragraph (§6): already marked.
3. Cover letter: scope fit (HW/SW co-design), novelty, the data link.
4. Author biographies (≤ 100 words each) and passport photos.
5. Acknowledgements (optional).

**Verify against real data or sources [CHECK WITH AUTHOR]**
6. Each value in Table 14 (Alkim, RISQ-V, Karl, PQ.V.ALU.E, PQCUARK) against the full papers.
7. Missing or uncertain .bib fields: Karl et al. (volume/pages/year), Nannipieri (DOI), PQ.V.ALU.E (LNCS volume), Wang et al. (authors), PQCUARK (authors; formal version?), OpenTitan 2025/2028 (authors), Mishra et al. (full names), Phantom 2026/2744 (authors and content), Ibex (commit), pqm4 numbers (re-copy at submission).
8. Zkt specification: which instructions it lists (the text claims multiply/divide must be data-independent only where Zkt says so).
9. Affiliation postal address.
10. Optional: rerun E6 with 1000 trials for ML-KEM-512/1024; explain the ML-DSA/pqm4 ratio; board measurement with `board_kit`.

**Decide [CHECK WITH AUTHOR]**
- **D1. GenAI declaration.** Elsevier requires the section *"Declaration of generative AI and AI-assisted technologies in the manuscript preparation process"* if AI shaped the text. AI used to build the research code must instead be described in Methods (tool, version, developer). Your supervisor's rule forbids AI-written prose, so agree with your supervisor how the text will be produced, then fill in the template honestly.
- D2. Co-authors, author order and corresponding author; complete CRediT.
- D3. Funding statement (no-grant sentence or name the funder).
- D4. Architecture diagram (pipeline + custom unit) in addition to Fig. 1?
- D5. Graphical abstract (optional).
- D6. Subscription (free) vs open access (APC; Research4Life waiver not automatic for this hybrid journal).
- D7. Push the updated paper to GitHub and make a Zenodo release for the DOI.

---

## 3. Contribution table (who did what)

| Person | Roles (CRediT) |
|---|---|
| Md. Rakib Rayhan | Conceptualization, Methodology, Software, Validation, Formal analysis, Investigation, Data curation, Visualization, Writing – original draft, Writing – review and editing |
| [CHECK WITH AUTHOR: supervisor] | e.g. Supervision, Writing – review and editing |
| [CHECK WITH AUTHOR: other co-authors] | — |

---

## 4. Original figure files (for the Drive folder)

| Paper figure | Upload file | Source (vector) | Preview | Made by |
|---|---|---|---|---|
| Fig. 1 framework | `submission/Figure_1.pdf` | `figures/fig1_framework.pdf` | `.png` | `step5_figures/tikz/fig1_framework.tex` (TikZ, drawn by hand) |
| Fig. 2 cycle profile | `Figure_2.pdf` | `figures/fig2_cycle_profile.pdf` | `.png` | `step5_figures/make_figures.py` |
| Fig. 3 DSE heatmap | `Figure_3.pdf` | `figures/fig3_dse_heatmap.pdf` | `.png` | same |
| Fig. 4 cache sensitivity | `Figure_4.pdf` | `figures/fig4_cache_sensitivity.pdf` | `.png` | same |
| Fig. 5 ISE ablation | `Figure_5.pdf` | `figures/fig5_extension_speedup.pdf` | `.png` | same |
| Fig. 6 unit latency | `Figure_6.pdf` | `figures/fig6_unit_latency.pdf` | `.png` | same |
| Fig. 7 area vs speed-up | `Figure_7.pdf` | `figures/fig8_area_speedup.pdf` | `.png` | same |
| Fig. 8 leakage heatmap | `Figure_8.pdf` | `figures/fig7_leakage.pdf` | `.png` | same |

All data plots are drawn directly from `results/*.csv` by the scripts above, with no AI image tools.

---

## 5. Change log (section by section, for highlighting in the PDF)

**Front matter**
- Title written; author, e-mail and full affiliation added (co-authors to add).
- Abstract written (233 words; no citations; abbreviations defined).
- 7 keywords; `\journal{Journal of Systems Architecture}`.
- Class changed to `\documentclass[preprint,12pt]{elsarticle}` with numbered citations (removed `authoryear`); `elsarticle-num` bibliography style.
- Packages: T1 fontenc, lmodern, microtype, xurl, placeins (floats kept within their section).

**§1 Introduction**: full section written: motivation (FIPS 203/204, embedded RISC-V), three design questions, prior-work summary, 5 contribution bullets, novelty sentence, organisation paragraph.

**§2 Background** (new subsections 2.1–2.3): ML-KEM/ML-DSA, NTT butterflies (Eqs. 1–2), Montgomery and Barrett reduction (Eqs. 3–4), Keccak, FO transform; five-stage pipeline; timing channels, Zkt, TVLA.

**§3 Related work**: four groups (pre-standard ISEs, FIPS-era ISEs, Keccak, timing leakage), simulator validation, closing gap paragraph, Table 1 (positioning).

**§4 Framework and methodology**
- Fig. 1 framework diagram (new).
- Timing-model equations (Eqs. 5–8).
- Table 2 (parameters, now including the RTL-matched C-RTL setting), Table 3 (reference cores), Table 4 (ISA), Table 5 (code variants, now including `prefix`, `k-ls`, `all-ls`).
- Workload description; leakage method with Eq. 9 (Welch $t$, Cohen's $d$), both tests, masked select, latency map; area method; 4-step validation procedure.

**§5 Results**
- 5.1 Validation (new): calibration table (Table 6), RTL held-out table (Table 7), pqm4 consistency (Table 8).
- 5.2 Profile (Fig. 2).
- 5.3 DSE and caches (Figs. 3–4).
- 5.4 ISE ablation, latency, area: Figs. 5–7; Table 9 now includes the lane-serial Keccak unit and your core; Table 10 (all cores and configurations, new).
- 5.5 Compiler effects: Table 11 (new; GCC vs Clang divisions).
- 5.6 Timing leakage: Fig. 8 now uses the 1000-trial E6c data with 11 code/compiler variants; Table 12 (effect sizes, new); Table 13 (localisation, compact form).
- 5.7 Comparison with existing works: Table 14 (new).

**§6 Discussion**: design implications; 8 limitations (incl. new: single key pair per leakage run; no board/power; Yosys-only area; predictor/cache models not RTL-validated); future-work paragraph.

**§7 Conclusion**: written.

**End matter** (new, in Elsevier order): CRediT, competing interest, funding, acknowledgements, data availability, GenAI declaration (template), references, biography placeholder.

**Bibliography (`references.bib`)**
- 46 entries. Removed all `number`/`month` fields; protected acronyms.
- Added: FIPS 202, Kyber, Dilithium, FO, Montgomery, Barrett, Keccak reference, Shor, Kocher, TVLA, Welch, Cohen, RISC-V spec, LLVM, GCC, Icarus, pqm4 paper, PQ-uArch repo, your core repo, Saarinen slides.
- Removed two uncertain citations instead of keeping guessed details.
- Moved verification notes into `% [CHECK WITH AUTHOR]` comments so they don't print.

**Supporting files (new)**: `highlights.txt`, `make_submission.sh`, `submission/` (flat upload folder), `main_skeleton_v1.tex` (previous skeleton, kept for reference), this file.

---

## 6. Change log, version 3 (board measurement and Quartus area, 19 Nov 2026)

New data (stored in `results/`):
- `V3_board_EP4CE6.csv`: 6 board runs on the RZ-EasyFPGA A2.2 (Cyclone IV EP4CE6). All equal the RTL and PQ-uArch cycle counts, instruction counts and hashes.
- `E8_quartus_area.csv`: Quartus Prime Lite 25.1, each block alone, Cyclone IV E (EP4CE22F17C6) and Cyclone V (5CSEMA5F31C6).
- [CHECK WITH AUTHOR] Both files were typed in from your command-prompt screenshots. Replace them with your real `board_results.csv` and `quartus_area.csv`, then re-run `make_facts.py` and `make_submission.sh`.

Paper changes:
- **Abstract:** adds the board match. The lane-serial unit is now described as "much slower" rather than "12.7 kGE"; the logic saving holds only with the state in RAM (233 → about 245 words).
- **§1 contributions:** board runs added; ISE bullet now mentions the two FPGA families.
- **§4.8 area method:** Quartus flow described (devices, virtual pins, metrics).
- **§4.9 validation:** fifth step "FPGA board" added (board, clock, script, JTAG read-out).
- **§5.1:** new paragraph and Table `tab:board` (board measurement); Fmax of the core 52.3 MHz on Cyclone IV E.
- **§5.4:**
  - new paragraph and Table `tab:quartus` (FPGA area and Fmax);
  - **important correction:** on FPGAs the lane-serial Keccak unit is not smaller (2,927 vs 2,911 ALMs), because its asynchronously read state becomes registers;
  - Fig. 7 caption now says it shows Yosys estimates.
- **Table 14 (comparison):** our area cell adds the Cyclone V numbers.
- **§6:**
  - design guideline refined (block RAM needed for a small Keccak unit on FPGA);
  - limitations updated: board covers kernels 1–3 only; Quartus per block only; lane-serial async-read issue. "No board measurement" removed;
  - future work: synchronous-read lane-serial unit; DE1-SoC full ML-KEM runs.
- **§7 conclusion:** board match added; the lane-serial claim is qualified ("when its state is held in RAM").
- **Highlights:** bullet 3 replaced (board match + I-cache) because the 12.7 kGE claim does not hold on FPGA.

New items for you:
- [AUTHOR TO DECIDE] Optional design fix: give the lane-serial Keccak unit synchronous reads so it maps to M9K/M10K. This would make it genuinely small on FPGA. It needs an RTL change, a re-check, and a re-run of the area script.

## 7. Change log, version 4 (stronger validation and leakage evidence, 19 Nov 2026)
New data (in `results/`):
- `V4_rtl_ise_validation.csv`: 20 runs on your core **with the custom instructions integrated** (`core_rtl_pq`, ENABLE_PQ=1). NTT kernels and full ML-KEM-512/768 and ML-DSA-44, clang + gcc, both multipliers. All 20 are cycle-exact and bit-exact with the simulator. No parameter was fitted.
- `E6d_leakage_seeds.csv`: E6c repeated for five more key pairs (seeds 1–5): 120 runs, 1000 trials each.
- `E6e_leakage_levels_long.csv`: ML-KEM-512 and ML-KEM-1024 with 1000 trials: 80 runs.
- `E7_area.csv`: lane-serial Keccak v2 (block RAM) and the integrated core (44.4 kGE, +24.4 kGE).
- `E4`/`E5` rerun with the new lane-serial latency (2668 cycles).

RTL changes:
- `step2_rtl_validation/core_rtl_pq/`: your core + `pq_unit.v` in EX (custom-0, funct3 0–6). `pq.keccak` is still illegal there.
- `step4_area/rtl/pq_keccak_ls.v` v2: four 25×32-bit RAMs with registered reads → maps to M9K/M10K. 107 cycles/round, 2568 per permutation, 2668 with the state transfer. Same test vectors pass.

Paper changes:
- **Abstract:** adds the 20 runs on the extended core and the six key pairs; lane-serial 2.1–2.8×. Now 248 words.
- **§1 contributions:** bullets 1, 3 and 5 updated.
- **§4.3:** lane-serial v2 description and latency 2668.
- **New §4.4** "Integration into the RTL core".
- **§4.6 leakage method:** E6d and E6e named.
- **§4.9 validation:** sixth step (RTL core with the custom instructions).
- **§5.1:** new paragraph and Table `tab:isertl`.
- **§5.4 area:**
  - integrated-core area sentence;
  - Quartus paragraph rewritten (v1 → v2);
  - Quartus table has v1/v2 rows and an integrated-core row (pending your rerun).
- **§5.6 leakage:**
  - "Other security levels" paragraph + Table `tab:levels` (79/80 runs agree with ML-KEM-768);
  - "Robustness across key pairs" paragraph + Table `tab:seeds`;
  - GCC rs2 result qualified.
- **Important new finding (honest correction):** GCC code on the rs2-based multiplier is input-dependent for all 6 key pairs, but the FvR t-test flags it for only 2 of 6. The earlier text implied it always "leaks"; the paper now says a single FvR test can miss it.
- **§6:**
  - limitations: ISE now integrated (only `pq.keccak` is not); the DSE uses 2-cycle butterfly/dmul (conservative); one-key-pair caveat replaced; async-read caveat removed;
  - future work: attach the Keccak unit to the core.
- **§7 conclusion, highlights, cover letter** updated. Highlight 3 (I-cache) was replaced by the integrated-ISE result.

Still open (you):
- [CHECK WITH AUTHOR] Run `run_board_tests.bat ... pq` and `area\run_quartus_area.bat`. Send `results_pq\board_results.csv` and `quartus_area.csv`. I will then fill the Quartus v2/integrated-core cells, remove the two red marks in §5.4, and add the 4 board runs with the ISE core to Table `tab:board`.
- [CHECK WITH AUTHOR] `results/E8_quartus_area.csv` still comes from screenshots; replace it with your real `quartus_area.csv`.
- Rewrite the new paragraphs (marked red) in your own words.


## 8. Change log, version 5 (2026-12-01)
Driven by the literature and reviewer-risk report (Advanced Research task, 2026-11-19 to 2026-12-01).
- references.bib: 11 entries added (zhang2025rv, clangover2024, symbolic2023, greconici2021, mohr2024, wang2025contracts, karl2025hash, herdt2020vp, saarinen2025keccak, sparc2026, ibexdoc); phantom2026 author filled. Fields marked CHECK were not confirmed on publisher pages (sparc2026, ibexdoc, DOIs of some entries).
- New experiment E6f (results/E6f_tvla_controls.csv): E6c matrix with A/A test, per-class variance, zero-variance count. 88 runs: all pass A/A, 54 have zero variance in both classes.
- New tables: table_zkt.tex (Zkt status of the four leakage configurations vs flagged builds), table_tvla_controls.tex, table_sota_cycles.tex (pqm4 vs this work; pqm4 values are from the report and marked CHECK).
- main.tex: new Section 5.x "What Zkt does and does not cover" and "TVLA controls"; Table tab:sota; blue [AUTHOR TO WRITE] blanks with facts for: the compiler-study contribution (reframe as confirmation of KyberSlash), additional related work, Zkt text, TVLA text, comparison text, energy.
- Not done (needs the author or hardware): energy/PowerPlay numbers, benchmarking Zhang et al. RV32IM code on the simulator, Clangover per-PC check text, run of E6f on key-pair seeds, citation DOIs, prose for all AUTHOR TO WRITE blanks.
- Facts for the blanks: Zkt-compliant EarlyDiv core leaks on pre-2024 GCC code (yes) and not on Clang (no). PQClean snapshot uses cmov_int16 in poly_frommsg; no CT-ref build shows any timing variation (CHECK against Clangover's affected code before claiming immunity).

## 9. Change log, version 5.1 (2026-12-01, evening)
- Result files checked: the uploaded board screenshot (six kernels, ALL MATCH) and Quartus screenshot (14 rows) agree with results/V3_board_EP4CE6.csv and results/E8_quartus_area.csv (0 mismatches). They come from the earlier kit (no pq kernels, lane-serial v1 with registers, base core only). Still missing: the pq-kit board run, the v2 lane-serial row and the integrated-core row. Those CHK notes remain.
- The six [AUTHOR TO WRITE] blanks now hold draft text written with AI help, shown in teal (\AIDRAFT). The author rewrites or deletes each one; a draft is not final prose.
- v5.2: Zenodo DOI 10.5281/zenodo.24718501 (concept; release v1.0.0 = 10.5281/zenodo.24718502) added to the data statement, bib, CITATION.cff, README.

## 10. Change log, version 5.3 (2026-12-02)
- Resolved the CHECK notes that could be settled from sources: Ibex wording (docs: MUL stalls clog2(op_b) cycles on the slow multiplier, division 1 or 37 cycles, data-independent-timing option removes the early exits), pqm4 ML-KEM-768 clean and m4fspeed cycle counts (benchmarks.md), PQCUARK two Keccak rounds per cycle, poly_frommsg uses cmov_int16, E6c is the default seed (E6d = seeds 1-5), ML-DSA signing = average over ten messages after one warm-up.
- Removed unverified numbers (HORCRUX cycle counts, PQ.V.ALU.E NTT cycles/area, pqm4 ML-DSA rows) and the false statement that the integrated core was compiled in Quartus; the v2 lane-serial and integrated-core rows are no longer in the Quartus table (not run).
- Bibliography: SPARC, OTBN 2025/2028 and Mishra et al. author lists filled.
- Still open: co-authors and roles (CRediT), funding statement, Quartus and pq board reruns, rewriting the teal draft text.

## 11. Version 5.4 (2026-12-02)
- Sole author, no supervisor, no external funding confirmed by the author; the two CHECK notes removed. Draft text (formerly teal) now prints black; locations listed in the chat reply and by \AIDRAFT in main.tex.

## Change log, v5.5 (6 Dec 2026)
- Quartus rerun merged into E8_quartus_area.csv: lane-serial v2 and integrated core. Block-RAM mapping of v2 confirmed (3,200 memory bits). Integrated core Fmax 29.6 MHz (Cyclone IV E) and 35.3 MHz (Cyclone V); text and limitations updated.
- pq board test (results_pq) still pending.
- pq board test done: 4 runs (kernels 2-3 with integrated instructions, both multipliers), all zero cycle error, hashes match (V3b_board_EP4CE6_pq.csv). Paper now reports ten board runs.
- v5.7: Zenodo release v1.1.0 (10.5281/zenodo.24887392, commit afe506f) cited in data statement and bib; concept DOI 10.5281/zenodo.24718501 kept in CITATION.cff and README.
- v5.8: Claude acknowledgement removed from Section 4.1; the declaration now also covers code assistance.
- v5.9: author biography (88 words) and photo_rayhan.jpg added at the end of the paper (visible); photo copied into submission/.
