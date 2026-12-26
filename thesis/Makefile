.PHONY: all thesis summary figures open clean

ENGINE := $(shell command -v tectonic >/dev/null 2>&1 && echo tectonic || echo latexmk)

all: thesis summary

thesis:
ifeq ($(ENGINE),tectonic)
	tectonic main.tex
else
	latexmk -xelatex -interaction=nonstopmode -halt-on-error main.tex
endif

summary:
ifeq ($(ENGINE),tectonic)
	tectonic summary.tex
else
	latexmk -xelatex -interaction=nonstopmode -halt-on-error summary.tex
endif

figures:
	./build.sh --figures

open: all
	open main.pdf summary.pdf

clean:
	rm -f *.aux *.bbl *.blg *.fdb_latexmk *.fls *.lof *.log *.lot *.out *.toc *.xdv *.synctex.gz main.pdf summary.pdf
