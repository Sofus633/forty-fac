PYTHON := python3
EXERCISES := \
	ex00/denombrement_bayes.py \
	ex01/va_discretes.py \
	ex02/lois_usuelles.py \
	ex03/couples_va.py \
	ex04/covariance.py \
	ex05/series_et_modeles.py

.PHONY: all check grade clean help

all: check

check:
	@echo "[ring05_proba] Checking Python syntax..."
	@$(PYTHON) -m py_compile $(EXERCISES)
	@echo "[ring05_proba] Syntax OK."

grade:
	@cd .. && $(PYTHON) -m grader ring05_proba

clean:
	@find . -type d -name "__pycache__" -exec rm -rf {} + 2>/dev/null || true

help:
	@echo "Targets: all, check, grade, clean, help"
