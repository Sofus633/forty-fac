JAVAC := javac
JFLAGS := -Xlint:all
BUILD_DIR := .build

EXERCISES := ex00 ex01 ex02 ex03 ex04 ex05

.PHONY: all clean $(EXERCISES)

all: $(EXERCISES)

$(EXERCISES):
	@mkdir -p $(BUILD_DIR)
	@echo "[javac] Compiling $@..."
	$(JAVAC) $(JFLAGS) -d $(BUILD_DIR) $@/*.java

clean:
	rm -rf $(BUILD_DIR)
