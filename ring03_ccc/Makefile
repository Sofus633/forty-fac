PYTHON ?= python3
MOULINETTE ?= ../moulinette
MODULE = ring03_ccc

.PHONY: all test check ex00 ex01 ex02 ex03 ex04 ex05 clean

all: check

check:
	$(PYTHON) -m py_compile ex00/huffman.py ex01/hamming.py ex02/gf2_crc.py ex03/arith_mod.py ex04/rsa_lab.py ex05/ghash.py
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
