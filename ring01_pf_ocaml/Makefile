OCAMLC := ocamlc
OCAMLFLAGS := -w +A-4-42-44-48-70
BUILD_DIR := .build

EXERCISES := ex00 ex01 ex02 ex03 ex04 ex05

.PHONY: all clean $(EXERCISES)

all: $(EXERCISES)

ex00:
	@mkdir -p $(BUILD_DIR)
	$(OCAMLC) $(OCAMLFLAGS) -c -o $(BUILD_DIR)/recursivite.cmo ex00/recursivite.ml

ex01:
	@mkdir -p $(BUILD_DIR)
	$(OCAMLC) $(OCAMLFLAGS) -c -o $(BUILD_DIR)/listes.cmo ex01/listes.ml

ex02:
	@mkdir -p $(BUILD_DIR)
	$(OCAMLC) $(OCAMLFLAGS) -c -o $(BUILD_DIR)/ordre_superieur.cmo ex02/ordre_superieur.ml

ex03:
	@mkdir -p $(BUILD_DIR)
	$(OCAMLC) $(OCAMLFLAGS) -c -o $(BUILD_DIR)/arbres.cmo ex03/arbres.ml

ex04:
	@mkdir -p $(BUILD_DIR)
	$(OCAMLC) $(OCAMLFLAGS) -c -o $(BUILD_DIR)/evaluateur.cmo ex04/evaluateur.ml

ex05:
	@mkdir -p $(BUILD_DIR)
	$(OCAMLC) $(OCAMLFLAGS) -c -o $(BUILD_DIR)/file.cmo ex05/file.ml

clean:
	rm -rf $(BUILD_DIR)
