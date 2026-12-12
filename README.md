# forty-fac — Moulinette locale & Holy Graph

Espace de révision inspiré du fonctionnement de 42. Chaque Ring reprend un cours de `fac_cmtm`; la Moulinette locale vérifie les exercices, conserve la progression et affiche le Holy Graph. Python 3 standard library only; Java 17 and OCaml toolchains are needed only for their respective exercises.

## Progression / scoring

Un module est **VALIDATED** dès que le score obligatoire atteint 80/100. Les exercices bonus débloquent leur score seulement après 100/100 obligatoire; le total peut alors atteindre 125/100. Les prérequis affichés sur le Holy Graph sont des recommandations et ne bloquent jamais une correction. L'XP suit la meilleure progression enregistrée et le niveau progresse avec l'XP.

## Commands

```sh
./moulinette status
./moulinette graph
./moulinette grade [module_id] [ex_id] [--verbose] [--no-color]
./moulinette norm [module_id] [ex_id]
./moulinette subject <module_id>
./moulinette hint <module_id> <ex_id> [--level 1|2|3]
./moulinette serve [--port 8042]
./moulinette reset [--yes]
```

`make status`, `make graph`, `make grade ARGS="..."`, `make norm ARGS="..."`, `make clean`, and `make help` are shortcuts. State and traces live in ignored `.moulinette/`.

## Rings and source courses

| Ring | Module | Language | XP | Source in `fac_cmtm` |
|---|---|---|---:|---|
| 00 | `ring00_java3` | Java 17 | 1000 | `ring00_java3` |
| 01 | `ring01_pf_ocaml` | OCaml | 1000 | `ring01_pf_ocaml` |
| 02 | `ring02_graphes` | Python 3 | 1200 | `ring02_graphes` |
| 03 | `ring03_ccc` | Python 3 | 1400 | `ring03_ccc` |
| 04 | `ring04_reseaux` | Python 3 | 1200 | `ring04_reseaux` |
| 05 | `ring05_proba` | Python 3 | 1200 | `ring05_proba` |
| 06 | `rush00_anglais` | Python drills | 600 | `rush00_anglais` |

See [HOLY_GRAPH.md](HOLY_GRAPH.md) for the progression map.

Run `./moulinette serve` (or `make serve`) and open `http://127.0.0.1:8042/` to use the interactive physics Holy Graph with built-in Subject Reader, one-click local Moulinette grading, Norminette checks, progressive hints, and live progress sync.
