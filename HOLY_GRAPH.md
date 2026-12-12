# Holy Graph — forty-fac

Les prérequis donnent un chemin conseillé; ils ne verrouillent pas `grade`.

```text
Ring 00  ring00_java3       Java 17       1000 XP  POO, Generics, Sealed, Exceptions, Streams, Visitor★
Ring 01  ring01_pf_ocaml    OCaml         1000 XP  CM1-CM3 : Bases, Filtrage, Curry, Polymorphisme, Rec, Synthèse★
Ring 02  ring02_graphes     Python 3      1200 XP  Relations, Ordres/Hasse, Degrés/Matrices, Arbres, DAG/CFC, Arborescences★
                       └── Ring 03 ring03_ccc (1400 XP) — Huffman/Canonique/LZ77, Hamming/SECDED, GF(2^8)/CRC, ModArith, RSA, GHASH★
                                      └── Ring 04 ring04_reseaux (1200 XP) — Physique, Codage, Liaison/CSMA, IPv4/Routage, UDP/TCP, HTTP/1.1★
Ring 05  ring05_proba       Python 3      1200 XP  Bayes, VA Discrètes, 5 Lois UPEC, Couples, Cov/Markov/BT, Séries★
Ring 06  rush00_anglais     Drills        600 XP   Course Vocab & Phrasal Verbs, Grammar & Units 1-2, Oral Pitch /20★
```

Le statut de chaque nœud évolue de **IN PROGRESS** à **VALIDATED 100%** à partir de 80/100 obligatoires. Après 100/100 obligatoire, les exercices bonus peuvent porter le total jusqu'à **OUTSTANDING 125%**. Les XP de module sont attribués selon le meilleur score enregistré; le niveau augmente progressivement avec l'XP. Consultez `./moulinette graph` pour l'état courant.

Une version visuelle interactive avec physique des cellules, lecteur de sujets et correction Moulinette locale est disponible dans [holygraph.html](holygraph.html) via `./moulinette serve` (`http://127.0.0.1:8042/`).
