PYTHON ?= python3
MOULINETTE ?= ../moulinette
MODULE = ring04_reseaux

.PHONY: all test check ex00 ex01 ex02 ex03 ex04 ex05 clean

all: check

check:
	$(PYTHON) -m py_compile ex00/physique.py ex01/codage_ligne.py ex02/liaison.py ex03/routage.py ex04/transport_frag.py ex05/http_morpion.py
	@echo "Syntax check OK for $(MODULE)."

test:
	$(MOULINETTE) grade $(MODULE)

ex00:
	$(MOULINETTE) grade $(MODULE) ex00

ex01:
	$(MOULINETTE) grade $(MODULE) ex01

ex02:
	$(MOULINETTE) grade $(MODULE) ex02

ex03:
	$(MOULINETTE) grade $(MODULE) ex03

ex04:
	$(MOULINETTE) grade $(MODULE) ex04

ex05:
	$(MOULINETTE) grade $(MODULE) ex05

clean:
	find . -type d -name "__pycache__" -exec rm -rf {} +
	find . -type f -name "*.pyc" -delete
