#!/bin/sh
# Builds a flat upload folder for Elsevier Editorial Manager (no subfolders allowed):
# main.tex, references.bib, facts.tex, table_*.tex, Figure_N.pdf in order of appearance, highlights.txt.
set -e
cd "$(dirname "$0")"
python3 make_facts.py > /dev/null
rm -rf submission && mkdir submission
cp main.tex references.bib facts.tex highlights.txt submission/; cp photo_rayhan.jpg submission/
for t in area baseline_vs_pqm4 board calibration compiler cores leak_effect leak_localisation quartus_area rtl_validation ise_rtl leak_seeds leak_levels zkt tvla_controls sota_cycles; do cp ../tables/table_$t.tex submission/; done
cd submission
sed -i 's#\\input{../tables/#\\input{#g; s#\\graphicspath{{../figures/}}#\\graphicspath{{./}}#' main.tex
i=1
for f in $(grep -o 'includegraphics\[[^]]*\]{[^}]*\.pdf}' main.tex | sed 's/.*{\(.*\)\.pdf}/\1/'); do
  cp ../../figures/$f.pdf Figure_$i.pdf
  sed -i "s#{$f.pdf}#{Figure_$i.pdf}#" main.tex
  i=$((i+1))
done
pdflatex -interaction=nonstopmode main > /dev/null; bibtex main > /dev/null
pdflatex -interaction=nonstopmode main > /dev/null; pdflatex -interaction=nonstopmode main > /dev/null
grep -E "^!|undefined" main.log || true
rm -f *.aux *.log *.blg *.out *.spl
echo "submission/ ready: $(ls | wc -l) files"
