#!/bin/sh
# Rebuilds every table and figure from the archived raw data, then the paper and its online appendix, with the coverage of the packages (minutes;
# needs Python 3 with matplotlib, numpy and Pillow, and LaTeX).  The table scripts run twice because the figure scripts
# import them, which writes some tables in their first layout again.
set -e; cd "$(dirname "$0")/paper"
tables() { python3 make_tables.py >/dev/null; python3 make_tables_more.py >/dev/null; python3 make_work_tables.py >/dev/null; python3 make_revised.py >/dev/null; }
tables
python3 make_figures.py >/dev/null; python3 make_figures_rev.py >/dev/null; python3 make_rev4.py >/dev/null; python3 make_figures_rev4.py >/dev/null
tables
python3 make_supplement.py >/dev/null; python3 make_rev4.py >/dev/null
python3 ../scripts/checks/sbm_ari.py >/dev/null
python3 mark_software.py
tex() { pdflatex -interaction=nonstopmode -halt-on-error "$1" >/dev/null || { echo "LaTeX failed: see the file $1.log"; exit 1; }; }
rm -f main.aux appendix.aux
# the paper and its online appendix refer to each other's numbers
tex main; bibtex main >/dev/null; tex appendix; tex main; tex appendix; tex main; tex main; tex appendix
echo "built paper/main.pdf and paper/appendix.pdf"
