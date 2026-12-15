all:
\tpdflatex -interaction=nonstopmode main.tex
\tbibtex main || true
\tpdflatex -interaction=nonstopmode main.tex
\tpdflatex -interaction=nonstopmode main.tex
clean:
\trm -f *.aux *.bbl *.blg *.log *.out *.toc *.fls *.fdb_latexmk
