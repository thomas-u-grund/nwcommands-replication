#!/bin/sh
# Rebuilds every table, figure and the ARI results of the paper from the archived raw data, then the PDF (minutes; needs Python 3 with matplotlib and Pillow, and LaTeX).
set -e; cd "$(dirname "$0")/paper"; python3 make_tables.py && python3 make_work_tables.py && python3 make_figures.py && python3 ../scripts/checks/sbm_ari.py && pdflatex main && bibtex main && pdflatex main && pdflatex main
