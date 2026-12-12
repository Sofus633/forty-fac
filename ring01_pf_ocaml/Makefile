OCAMLC := ocamlc
OCAMLFLAGS := -w +A-4-42-44-48-70
BUILD_DIR := .build

EXERCISES := ex00 ex01 ex02 ex03 ex04 ex05

.PHONY: all clean $(EXERCISES)

all: $(EXERCISES)

ex00:
	@mkdir -p $(BUILD_DIR)
	$(OCAMLC) $(OCAMLFLAGS) -c -o $(BUILD_DIR)/bases.cmo ex00/bases.ml

ex01:
	@mkdir -p $(BUILD_DIR)
	$(OCAMLC) $(OCAMLFLAGS) -c -o $(BUILD_DIR)/filtrage.cmo ex01/filtrage.ml

ex02:
	@mkdir -p $(BUILD_DIR)
	$(OCAMLC) $(OCAMLFLAGS) -c -o $(BUILD_DIR)/curryfication.cmo ex02/curryfication.ml

ex03:
	@mkdir -p $(BUILD_DIR)
	$(OCAMLC) $(OCAMLFLAGS) -c -o $(BUILD_DIR)/polymorphisme.cmo ex03/polymorphisme.ml

ex04:
	@mkdir -p $(BUILD_DIR)
	$(OCAMLC) $(OCAMLFLAGS) -c -o $(BUILD_DIR)/recursivite.cmo ex04/recursivite.ml

ex05:
	@mkdir -p $(BUILD_DIR)
	$(OCAMLC) $(OCAMLFLAGS) -c -o $(BUILD_DIR)/synthese.cmo ex05/synthese.ml

clean:
	rm -rf $(BUILD_DIR)
