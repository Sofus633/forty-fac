PYTHON ?= python3
MOULINETTE ?= ../moulinette
MODULE := rush00_anglais

EX00_FILE := ex00/vocab_drill.py
EX01_FILE := ex01/grammar_comprehension.py
EX02_FILE := ex02/oral_pitch.py

.PHONY: all check ex00 ex01 ex02 test norm clean help

all: check

check:
	@echo "==> Syntax checking $(MODULE)..."
	$(PYTHON) -m py_compile $(EX00_FILE) $(EX01_FILE) $(EX02_FILE)
	@echo "All Python files compiled cleanly."

ex00:
	$(MOULINETTE) grade $(MODULE) ex00

ex01:
	$(MOULINETTE) grade $(MODULE) ex01

ex02:
	$(MOULINETTE) grade $(MODULE) ex02

test:
	$(MOULINETTE) grade $(MODULE)

norm:
	$(MOULINETTE) norm $(MODULE)

clean:
	rm -rf __pycache__ ex00/__pycache__ ex01/__pycache__ ex02/__pycache__

help:
	@echo "Targets:"
	@echo "  make check  - Compile-check all exercise files"
	@echo "  make ex00   - Grade Exercise 00 (Course Vocab, Connectors & Grammar)"
	@echo "  make ex01   - Grade Exercise 01 (Countability, Double Comparatives & Units 1-2)"
	@echo "  make ex02   - Grade Exercise 02 (Bonus: Oral Pitch Validator & /20 Rubric)"
	@echo "  make test   - Grade all exercises via Moulinette"
	@echo "  make norm   - Run Norminette checks on $(MODULE)"
	@echo "  make clean  - Remove Python cache directories"
