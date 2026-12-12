# forty-fac

[![Python 3 Stdlib](https://img.shields.io/badge/Python-3%20stdlib%20only-3776AB?logo=python&logoColor=white)](https://www.python.org/)
[![Java 17](https://img.shields.io/badge/Java-17%20(Ring%2000)-ED8B00?logo=openjdk&logoColor=white)](ring00_java3/)
[![OCaml](https://img.shields.io/badge/OCaml-Functional%20(Ring%2001)-EC6813?logo=ocaml&logoColor=white)](ring01_pf_ocaml/)
[![Curriculum](https://img.shields.io/badge/Curriculum-7%20Rings%20%7C%2039%20Exercises-00BABC)](HOLY_GRAPH.md)
[![License: MIT](https://img.shields.io/badge/License-MIT-2EA44F.svg)](LICENSE)

**forty-fac** is an École 42-inspired local revision system for **L2 Informatique**. It combines a physics-driven interactive **Holy Graph**, dedicated **42 Intra-style project pages**, authentic **42-styled A4 subject PDFs**, and a zero-dependency local **Moulinette** auto-grader with **Norminette** checks and progressive hints.

---

## Visual Preview

### Interactive Holy Graph
Orbiting 2D spring-mass progression graph tracking validated rings, in-progress exercises, recommended prerequisites, and bonus nodes in real time.

![forty-fac Holy Graph](docs/holygraph.png)

### 42 Intra Project Page
Dedicated per-ring workspace (`/project/<module_id>`) with inline PDF preview, one-click Moulinette grading, Norminette verification, progressive hints (Levels 1–3), and live execution traces.

![forty-fac Project Page](docs/project-page.png)

---

## Quick Start

```bash
git clone git@github.com:sofus633/forty-fac.git
cd forty-fac
./moulinette serve
```

Then open **`http://127.0.0.1:8042/`** in your browser to explore the Holy Graph, open any project page, read its 42-style A4 subject PDF, and grade your solutions live.

Prefer the terminal? You can run the full workflow from the CLI:

```bash
./moulinette status
./moulinette grade ring00_java3
./moulinette norm ring00_java3
```

---

## Curriculum

All **7 Rings** (**39 exercises** total: 32 mandatory + 7 bonus) map directly to L2 Informatique coursework, each shipping with both an A4 42-style `subject.pdf` and a Markdown `subject.md`.

| Ring | Module | Course | Language | XP | Key Topics | Subject |
| :---: | :--- | :--- | :--- | ---: | :--- | :---: |
| **00** | `ring00_java3` | **Programmation Java 3** | Java 17 | 1000 | OOP, generics (`? extends` & `Comparator`), `record`/`sealed`/`Optional`/`@FunctionalInterface`, custom exceptions & `try-with-resources`, Streams & Collectors, SOLID delivery robot & Visitor pattern (bonus) | [PDF](ring00_java3/subject.pdf) · [MD](ring00_java3/subject.md) |
| **01** | `ring01_pf_ocaml` | **Programmation Fonctionnelle (OCaml)** | OCaml | 1000 | Pure OCaml (CM1–CM3): base types & explicit conversions, `function \| ... when ...` & `let ... in`, currying & partial application, parametric polymorphism & combinators, `let rec` & accumulators, CM1–CM3 synthesis (bonus) | [PDF](ring01_pf_ocaml/subject.pdf) · [MD](ring01_pf_ocaml/subject.md) |
| **02** | `ring02_graphes` | **Graphes et Relations** | Python 3 | 1200 | Binary relations (composition, powers, equivalence), order relations (bounds, Hasse diagrams, lattices), representations & matrix powers, connectivity/bipartite/trees/Euler, directed graphs (topological sort, SCCs), arborescences & Eulerian/Hamiltonian validation (bonus) | [PDF](ring02_graphes/subject.pdf) · [MD](ring02_graphes/subject.md) |
| **03** | `ring03_ccc` | **Compression, Correction & Cryptographie** | Python 3 | 1400 | Compression (Huffman, Canonical Huffman & LZ77), linear codes / Hamming(7,4) / SECDED, finite fields $\text{GF}(2^8)$ & CRC, modular arithmetic, RSA (Carmichael), GHASH in $\text{GF}(2^{128})$ (bonus) | [PDF](ring03_ccc/subject.pdf) · [MD](ring03_ccc/subject.md) |
| **04** | `ring04_reseaux` | **Réseaux (Couches Basses, IP, Routage & Transport)** | Python 3 | 1200 | Physical layer (Nyquist, Shannon, bauds, latencies), line coding (NRZ/RZ/NRZI/Manchester/Miller), error control (2D parity/CRC) & CSMA/CD BEB, IPv4/CIDR, routing tables & distance vector, Ethernet/IPv4 fragmentation/UDP/TCP, HTTP/1.1 & stateless Tic-Tac-Toe (bonus) | [PDF](ring04_reseaux/subject.pdf) · [MD](ring04_reseaux/subject.md) |
| **05** | `ring05_proba` | **Analyse et Probabilités** | Python 3 | 1200 | Combinatorics, event algebra & Bayes, discrete random variables & transfer theorem, the 5 UPEC discrete laws (Uniform, Bernoulli, Binomial, Geometric on $\mathbb{N}^*$, Poisson), joint laws, covariance/correlation & Markov/Bienaymé-Chebyshev, numerical series & UPEC case studies (bonus) | [PDF](ring05_proba/subject.pdf) · [MD](ring05_proba/subject.md) |
| **06** | `rush00_anglais` | **Rush 00 — Anglais Scientifique** | Python 3 / Drills | 600 | Course vocabulary (Peptides & FDA, Light Pollution), phrasal verbs, passive voice & connectors, countable/uncountable nouns, double comparatives & Units 1–2 comprehension, L2 Zoom oral pitch validator & official `/20` rubric (bonus) | [PDF](rush00_anglais/subject.pdf) · [MD](rush00_anglais/subject.md) |

See [HOLY_GRAPH.md](HOLY_GRAPH.md) for the ASCII progression map and recommended prerequisite graph.

---

## CLI Reference

```bash
./moulinette status                                        # Level, XP, and ring summary table
./moulinette graph                                         # Terminal Holy Graph overview
./moulinette grade [module_id] [ex_id] [--verbose] [--no-color]  # Run local Moulinette tests
./moulinette norm [module_id] [ex_id] [--no-color]         # Run Norminette style & structure checks
./moulinette subject <module_id>                           # Print a module's subject.md in terminal
./moulinette hint <module_id> <ex_id> [--level 1|2|3]      # Show progressive hints (levels 1 to 3)
./moulinette serve [--host 127.0.0.1] [--port 8042]        # Launch the web UI & local grading API
./moulinette build-pdfs [module_id]                        # Regenerate 42-style A4 subject PDFs
./moulinette reset [--yes]                                 # Reset saved progress and XP
```

### `Makefile` Shortcuts

| Target | Command | Description |
| :--- | :--- | :--- |
| `make status` | `./moulinette status` | Show current level, XP, and ring progress |
| `make graph` | `./moulinette graph` | Display the terminal Holy Graph |
| `make grade ARGS="..."` | `./moulinette grade $(ARGS)` | Grade all rings, one ring, or a single exercise |
| `make norm ARGS="..."` | `./moulinette norm $(ARGS)` | Run Norminette checks |
| `make serve` | `./moulinette serve` | Start the web server on `http://127.0.0.1:8042/` |
| `make pdfs` | `./moulinette build-pdfs` | Rebuild all `subject.pdf` files |
| `make clean` | `rm -rf .moulinette` | Clear local state and grading traces |
| `make help` | — | List available Make targets |

---

## Scoring & Progression Rules

- **Validation threshold (`80/100`)**: A ring becomes **VALIDATED** as soon as its mandatory exercises reach at least **80%** of mandatory points.
- **Bonus unlock (`100/100` → `125/100` Outstanding)**: Bonus exercises (`+25` pts) only count once all mandatory exercises in that ring achieve **100/100**. Completing both mandatory and bonus awards **125/100 (`OUTSTANDING`)**.
- **Non-blocking prerequisites**: Prerequisite edges on the Holy Graph (`ring02_graphes → ring03_ccc → ring04_reseaux`) are *recommendations* only—you can attempt and grade any ring in any order.
- **XP & Level curve**: XP tracks your best recorded score per exercise across all rings and feeds a progressive 42-style level curve (`1000 + level * 500` XP per level).
- **Local persistence**: Progress (`state.json`) and per-exercise logs (`traces/*.log`) are stored locally in the git-ignored `.moulinette/` directory.

---

## Requirements & Toolchains

- **Python 3** (standard library only — zero external `pip` dependencies required for the CLI, grader, Norminette, or web server).
- **OpenJDK 17+** (`javac` / `java`): required only to compile and grade **Ring 00** (`ring00_java3`).
- **OCaml** (`ocamlc`): optional for **Ring 01** (`ring01_pf_ocaml`). If `ocamlc` is not installed, the grader automatically falls back to a built-in static purity and structure checker.
- **Chromium**: optional — all `subject.pdf` files are pre-built and committed; headless Chromium is only needed if you regenerate PDFs via `./moulinette build-pdfs`.

---

## Repository Structure

```text
forty-fac/
├── moulinette              # CLI entrypoint (dispatches to grader.cli)
├── Makefile                # Convenience targets (serve, grade, norm, pdfs, clean)
├── holygraph.html          # Interactive 2D physics Holy Graph web UI
├── project.html            # Dedicated 42 Intra-style project workspace UI
├── HOLY_GRAPH.md           # Terminal/Markdown progression map
├── LICENSE                 # MIT License
├── docs/
│   ├── holygraph.png       # Holy Graph UI screenshot
│   └── project-page.png    # Project page UI screenshot
├── grader/
│   ├── cli.py              # CLI argument parser & commands
│   ├── server.py           # Local HTTP server & JSON grading API
│   ├── progress.py         # Scoring, XP/level curve, state & trace writer
│   ├── norm.py             # Local Norminette checks
│   ├── pdf_builder.py      # 42-style A4 subject PDF generator
│   ├── ui.py               # Terminal formatting & ASCII graph renderer
│   ├── types.py            # Shared dataclasses for modules & test results
│   └── modules/            # Per-ring exercise specs, hints & test suites
├── ring00_java3/           # Ring 00 — Programmation Java 3 (ex00–ex05, subject.pdf/md)
├── ring01_pf_ocaml/        # Ring 01 — Programmation Fonctionnelle (ex00–ex05, subject.pdf/md)
├── ring02_graphes/         # Ring 02 — Graphes et Relations (ex00–ex05, subject.pdf/md)
├── ring03_ccc/             # Ring 03 — Compression, Correction & Cryptographie (ex00–ex05, subject.pdf/md)
├── ring04_reseaux/         # Ring 04 — Réseaux (Couches Basses, IP, Routage & Transport) (ex00–ex05, subject.pdf/md)
├── ring05_proba/           # Ring 05 — Analyse et Probabilités (ex00–ex05, subject.pdf/md)
└── rush00_anglais/         # Ring 06 — Rush 00 — Anglais Scientifique (ex00–ex02, subject.pdf/md)
```

---

## License

Released under the [MIT License](LICENSE).
