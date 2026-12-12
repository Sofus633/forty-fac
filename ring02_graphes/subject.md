# Ring 02 — Graphes et Relations (`ring02_graphes`)

> **42 × L2 Informatique UPEC (S3)**
> **Cours de référence** : `fac_cmtm/Graphes_et_relations` (G. Hains / S. Tan — *RelationSlide.pdf*, *Relations-Synthese_Signed.pdf*, *graphe1_2025.pdf*, *graphe2_2026.pdf*, *graphe3_2026.pdf*, *CM-Graphes-Synthese.pdf*, *TD1–TD5*)
> **Langage** : Python 3 (bibliothèque standard uniquement)
> **Barème** : 100 pts obligatoires (`ex00`..`ex04`) + 25 pts bonus (`ex05`) · **XP** : 1200

---

## Règles générales (Norme 42-L2)

- **Bibliothèque standard uniquement** : `collections`, `heapq`, `math`, `typing`, etc.
- **Imports interdits** : `networkx`, `igraph`, `scipy` (toute importation entraîne immédiatement le statut `FORBIDDEN`).
- Ne modifiez pas les signatures des fonctions demandées dans les fichiers squelettes.
- Tous les paramètres invalides (relation qui n'est pas d'équivalence ou d'ordre, graphe non connexe pour un arbre couvrant, etc.) doivent lever `ValueError` lorsque c'est spécifié.
- Vérifiez votre syntaxe avec `make check` et lancez la Moulinette depuis la racine du dépôt `forty-fac`.

---

## `ex00` — Relations Binaires, Composition & Équivalence (20 pts)

**Fichier à rendre** : `ex00/relations.py`
**Références cours** : `RelationSlide.pdf`, `Relations-Synthese_Signed.pdf`, `TD3`–`TD5`

Une relation binaire $R$ sur un ensemble fini $A$ est représentée par `rel: set[tuple]` sur un univers `universe: set`.

Implémentez :
- `is_reflexive(universe: set, rel: set[tuple]) -> bool` : $\forall a \in A,\ (a, a) \in R$.
- `is_symmetric(universe: set, rel: set[tuple]) -> bool` : $\forall a, b \in A,\ (a, b) \in R \Rightarrow (b, a) \in R$.
- `is_antisymmetric(universe: set, rel: set[tuple]) -> bool` : $\forall a, b \in A,\ (a, b) \in R \land (b, a) \in R \Rightarrow a = b$.
- `is_transitive(universe: set, rel: set[tuple]) -> bool` : $\forall a, b, c \in A,\ (a, b) \in R \land (b, c) \in R \Rightarrow (a, c) \in R$.
- `relation_to_matrix(ordered_universe: list, rel: set[tuple]) -> list[list[int]]` : matrice booléenne (0/1) $M_R$ associée à $R$ suivant l'ordre de `ordered_universe`.
- `compose_relations(r2: set[tuple], r1: set[tuple]) -> set[tuple]` : composition $R_2 \circ R_1 = \{(a, c) \mid \exists b,\ (a, b) \in R_1 \land (b, c) \in R_2\}$ (convention de `RelationSlide.pdf`).
- `relation_power(universe: set, rel: set[tuple], n: int) -> set[tuple]` : calcule $R^n$ sur `universe`, avec $R^0 = \Delta_A = \{(a, a) \mid a \in A\}$ et $R^n = R \circ R^{n-1}$. Lève `ValueError` si $n < 0$.
- `is_equivalence(universe: set, rel: set[tuple]) -> bool` : réflexive, symétrique et transitive.
- `equivalence_classes(universe: set, rel: set[tuple]) -> list[frozenset]` : renvoie les classes d'équivalence $[a]_R$ (partition de $A$). Lève `ValueError` si `rel` n'est pas une relation d'équivalence.

---

## `ex01` — Relations d'Ordre, Bornes, Hasse & Treillis (20 pts)

**Fichier à rendre** : `ex01/ordres_hasse.py`
**Références cours** : `RelationSlide.pdf` (p. 25–35), `TD3`–`TD5` (`TD4` Q3.1)

Implémentez :
- `is_order(universe: set, rel: set[tuple]) -> bool` : réflexive, antisymétrique et transitive.
- `is_total_order(universe: set, rel: set[tuple]) -> bool` : ordre tel que $\forall a, b \in A,\ (a, b) \in R \lor (b, a) \in R$.
- `upper_bounds(universe: set, rel: set[tuple], subset: set) -> set` : majorants de `subset` dans `universe`.
- `lower_bounds(universe: set, rel: set[tuple], subset: set) -> set` : minorants de `subset` dans `universe`.
- `greatest_element(universe: set, rel: set[tuple], subset: set) -> Any | None` : plus grand élément ($\max$) de `subset`, ou `None`.
- `least_element(universe: set, rel: set[tuple], subset: set) -> Any | None` : plus petit élément ($\min$) de `subset`, ou `None`.
- `supremum(universe: set, rel: set[tuple], subset: set) -> Any | None` : borne supérieure $\sup(\text{subset})$ (plus petit des majorants), ou `None`.
- `infimum(universe: set, rel: set[tuple], subset: set) -> Any | None` : borne inférieure $\inf(\text{subset})$ (plus grand des minorants), ou `None`.
- `maximal_elements(universe: set, rel: set[tuple], subset: set) -> set` : éléments maximaux de `subset`.
- `hasse_diagram(universe: set, rel: set[tuple]) -> set[tuple]` : relation de couverture (supprime boucles réflexives et arcs transitifs).
- `is_lattice(universe: set, rel: set[tuple]) -> bool` : teste si `(universe, rel)` est un treillis (ordre dont toute paire $\{x, y\}$ admet un `sup` et un `inf`).

*(Les fonctions d'ordre sur `subset` et `hasse_diagram` lèvent `ValueError` si `rel` n'est pas un ordre ou si `subset` n'est pas inclus dans `universe`.)*

---

## `ex02` — Représentations, Degrés, Sous-graphes & Puissances de Matrices (20 pts)

**Fichier à rendre** : `ex02/representations.py`
**Références cours** : `graphe1_2025.pdf`, `graphe2_2026.pdf`, `TD1` (ex. 3), `TD2` (ex. 3)

Implémentez :
- `matrix_to_adj_list(matrix: list[list[int]]) -> dict[int, list[int]]` : convertit une matrice d'adjacence $n \times n$ en liste d'adjacence `{i: [voisins triés]}`.
- `adj_list_to_matrix(adj: dict[int, list[int]], n: int | None = None) -> list[list[int]]` : convertit une liste d'adjacence en matrice binaire $n \times n$.
- `degrees_undirected(adj: dict) -> dict` : renvoie `{x: d(x)}` pour un graphe simple non orienté.
- `in_out_degrees(adj: dict) -> dict` : renvoie `{x: (d⁻(x), d⁺(x))}` pour un graphe orienté.
- `verify_handshaking(adj: dict, directed: bool = False) -> tuple[bool, int, int]` :
  - non orienté : vérifie $\sum d(x) = 2m$, renvoie `(valide, somme_degres, m)`.
  - orienté : vérifie $\sum d^-(x) = \sum d^+(x) = m$, renvoie `(valide, somme_degres_sortants, m)`.
- `is_simple_graph(matrix: list[list[int]]) -> bool` : carrée, symétrique, coefficients dans `{0, 1}`, diagonale nulle.
- `is_regular(adj: dict) -> tuple[bool, int | None]` : renvoie `(True, k)` si graphe non orienté $k$-régulier (ou `(True, None)` si vide), `(False, None)` sinon.
- `is_complete(adj: dict) -> bool` : teste si un graphe simple non orienté est complet ($K_n$).
- `complement_graph(adj: dict) -> dict` : renvoie le graphe complémentaire $\bar{G}$ d'un graphe simple non orienté (voisins triés).
- `induced_subgraph(adj: dict, subset: set) -> dict` : renvoie le sous-graphe induit $G(X'')$ (`ValueError` si `subset` contient un sommet hors de `adj`).
- `matrix_power_walks(matrix: list[list[int]], r: int) -> list[list[int]]` : calcule $A^r$ (nombre de chaînes de longueur $r$, $A^0 = I_n$). Lève `ValueError` si $r < 0$ ou matrice non carrée.
- `is_connected_matrix(matrix: list[list[int]]) -> bool` : teste la connexité d'un graphe non orienté via $\sum_{i=1}^n A^i > 0$ pour $n \ge 2$ (`True` si $n \le 1$).

---

## `ex03` — Connexité, Cycles, Graphes Bipartis, Arbres & Euler (20 pts)

**Fichier à rendre** : `ex03/connexite_arbres.py`
**Références cours** : `graphe2_2026.pdf` (p. 50), `TD2` (ex. 1, 4 & 5)

Implémentez sur graphes non orientés `adj: dict` :
- `connected_components(adj: dict) -> list[set]` : composantes connexes.
- `has_cycle_undirected(adj: dict) -> bool` : détecte la présence d'un cycle.
- `is_bipartite(adj: dict) -> tuple[bool, dict | None]` : teste si le graphe est biparti (2-coloriable avec `0` et `1`). Renvoie `(True, coloration)` ou `(False, None)`.
- `is_tree(adj: dict) -> bool` : teste si le graphe est un arbre (non vide, connexe et sans cycle / $m = n - 1$).
- `is_forest(adj: dict) -> bool` : teste si le graphe est une forêt (sans cycle).
- `spanning_tree(adj: dict) -> dict` : renvoie un arbre couvrant non pondéré (liste d'adjacence symétrique) pour un graphe connexe ; lève `ValueError` si le graphe est vide ou non connexe.
- `eulerian_status(adj: dict) -> str` : applique le théorème d'Euler et renvoie `"cycle"`, `"path"` ou `"none"`.

---

## `ex04` — Graphes Orientés : Sources/Puits, Circuits, Tri Topologique & CFC (20 pts)

**Fichier à rendre** : `ex04/orientes_dag.py`
**Références cours** : `CM-Graphes-Synthese.pdf` (p. 2), `graphe3_2026.pdf` (§11.7), `TD2` (ex. 2)

Implémentez sur graphes orientés `adj: dict` :
- `sources_and_sinks(adj: dict) -> tuple[set, set]` : renvoie `(sources, puits)` ($d^- = 0$ et $d^+ = 0$).
- `underlying_undirected(adj: dict) -> dict` : graphe simple non orienté sous-jacent (orientation retirée, sans boucles ni doublons, voisins triés).
- `has_cycle_directed(adj: dict) -> bool` : détecte la présence d'un circuit.
- `topological_sort(adj: dict) -> list | None` : tri topologique par retrait itératif des sources (renvoie un ordre topologique valide, ou `None` s'il existe un circuit).
- `strongly_connected_components(adj: dict) -> list[set]` : renvoie la liste des composantes fortement connexes (CFC).

---

## `ex05` — BONUS : Arborescences & Validation Eulérien/Hamiltonien (25 pts)

**Fichier à rendre** : `ex05/arborescences.py`
**Références cours** : `graphe3_2026.pdf` (§13), `graphe2_2026.pdf` (§4.3)

Implémentez :
- `is_arborescence(adj: dict) -> bool` : teste si le graphe orienté est une arborescence (non vide, unique racine $d^-(r) = 0$, tout autre sommet $d^-(x) = 1$, tous accessibles depuis $r$, sans circuit).
- `arborescence_root(adj: dict) -> Any | None` : renvoie la racine si `adj` est une arborescence, sinon `None`.
- `arborescence_leaves(adj: dict) -> set` : ensemble des feuilles ($d^+ = 0$) ; lève `ValueError` si `adj` n'est pas une arborescence.
- `arborescence_depths(adj: dict) -> dict` : renvoie `{sommet: profondeur}` depuis la racine (profondeur `0`) ; lève `ValueError` si `adj` n'est pas une arborescence.
- `sub_arborescence(adj: dict, vertex) -> dict` : renvoie la sous-arborescence induite enracinée en `vertex` ; lève `ValueError` si `adj` n'est pas une arborescence ou si `vertex` est absent.
- `is_valid_eulerian_trail(adj: dict, trail: list) -> bool` : vérifie que `trail` est une chaîne ou un cycle eulérien valide dans le graphe non orienté `adj` (chaque arête empruntée exactement une fois).
- `is_valid_hamiltonian_cycle(adj: dict, cycle: list) -> bool` : vérifie que `cycle` est un cycle hamiltonien valide dans le graphe simple non orienté `adj` (visite chaque sommet exactement une fois et revient au départ, pour $n \ge 3$).
