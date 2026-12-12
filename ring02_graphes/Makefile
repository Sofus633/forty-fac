PYTHON := python3
EXERCISES := \
	ex00/relations.py \
	ex01/ordres_hasse.py \
	ex02/representations.py \
	ex03/connexite_arbres.py \
	ex04/orientes_dag.py \
	ex05/arborescences.py

.PHONY: all check grade clean help

all: check

check:
	@echo "[ring02_graphes] Checking Python syntax..."
	@$(PYTHON) -m py_compile $(EXERCISES)
	@echo "[ring02_graphes] Syntax OK."

grade:
	@cd .. && $(PYTHON) -m grader ring02_graphes

clean:
	@find . -type d -name "__pycache__" -exec rm -rf {} + 2>/dev/null || true

help:
	@echo "Targets: all, check, grade, clean, help"
