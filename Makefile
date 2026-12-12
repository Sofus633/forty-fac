.PHONY: status graph grade norm serve pdfs clean help
status:
	./moulinette status
graph:
	./moulinette graph
grade:
	./moulinette grade $(ARGS)
norm:
	./moulinette norm $(ARGS)
serve:
	./moulinette serve
pdfs:
	./moulinette build-pdfs
clean:
	rm -rf .moulinette
help:
	@echo 'Targets: status, graph, grade ARGS="module [exercise]", norm ARGS="module [exercise]", serve, pdfs, clean'
