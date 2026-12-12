# Ring 02 — Graphes et Relations (`ring02_graphes`)

> **42 × L2 Informatique UPEC (S3)**
> **Cours de référence** : `fac_cmtm/Graphes_et_relations` (G. Hains / S. Tan — *CM Graphes Synthèse*, *CM2 Relations Synthèse*, *TD1–TD5*)
> **Langage** : Python 3 (bibliothèque standard uniquement)
> **Barème** : 100 pts obligatoires (`ex00`..`ex04`) + 25 pts bonus (`ex05`) · **XP** : 1200

---

## Règles générales (Norme 42-L2)

- **Bibliothèque standard uniquement** : `collections`, `heapq`, `math`, `typing`, etc.
- **Imports interdits** : `networkx`, `igraph`, `scipy` (toute importation entraîne immédiatement le statut `FORBIDDEN`).
- Ne modifiez pas les signatures des fonctions demandées dans les fichiers squelettes.
- Tous les parcours déterministes (`BFS`, `DFS`, tri topologique de Kahn, tie-breaking Welsh-Powell) choisissent les sommets par **ordre croissant** (numérique ou lexicographique).
- Vérifiez votre syntaxe avec `make check` et lancez la Moulinette depuis la racine du dépôt `forty-fac`.

---

## `ex00` — Relations Binaires & Propriétés (20 pts)

**Fichier à rendre** : `ex00/relations.py`

Une relation binaire $R$ dans un ensemble fini $A$ est représentée par un ensemble de couples `rel: set[tuple]` sur un univers `universe: set`.

Implémentez :
- `is_reflexive(universe: set, rel: set[tuple]) -> bool` : $\forall a \in A,\ (a, a) \in R$.
- `is_symmetric(universe: set, rel: set[tuple]) -> bool` : $\forall a, b \in A,\ (a, b) \in R \Rightarrow (b, a) \in R$.
- `is_antisymmetric(universe: set, rel: set[tuple]) -> bool` : $\forall a, b \in A,\ (a, b) \in R \land (b, a) \in R \Rightarrow a = b$.
- `is_transitive(universe: set, rel: set[tuple]) -> bool` : $\forall a, b, c \in A,\ (a, b) \in R \land (b, c) \in R \Rightarrow (a, c) \in R$.
- `is_equivalence(universe: set, rel: set[tuple]) -> bool` : réflexive, symétrique et transitive.
- `equivalence_classes(universe: set, rel: set[tuple]) -> list[frozenset]` : renvoie les classes d'équivalence $[a]_R$ (partition de $A$). Lève `ValueError` si `rel` n'est pas une relation d'équivalence.
- `is_order(universe: set, rel: set[tuple]) -> bool` : réflexive, antisymétrique et transitive.
- `minimal_maximal_elements(universe: set, rel: set[tuple]) -> tuple[set, set]` : renvoie `(minimaux, maximaux)` d'une relation d'ordre (lève `ValueError` sinon).
- `transitive_closure(universe: set, rel: set[tuple]) -> set[tuple]` : fermeture transitive par l'algorithme de **Roy-Warshall** (ne conserve que les couples dans `universe × universe`).

---

## `ex01` — Représentations, Degrés & Graphes Spéciaux (20 pts)

**Fichier à rendre** : `ex01/representations.py`

Implémentez :
- `matrix_to_adj_list(matrix: list[list[int]]) -> dict[int, list[int]]` : convertit une matrice d'adjacence $n \times n$ en liste d'adjacence `{i: [voisins triés]}`.
- `adj_list_to_matrix(adj: dict[int, list[int]], n: int | None = None) -> list[list[int]]` : convertit une liste d'adjacence en matrice binaire $n \times n$ (si `n` est `None`, déduit $n$ à partir des clés).
- `degrees_undirected(adj: dict) -> dict` : renvoie `{x: d(x)}` pour un graphe simple non orienté.
- `in_out_degrees(adj: dict) -> dict` : renvoie `{x: (d⁻(x), d⁺(x))}` pour un graphe orienté.
- `verify_handshaking(adj: dict, directed: bool = False) -> tuple[bool, int, int]` :
  - non orienté : vérifie $\sum d(x) = 2m$, renvoie `(valide, somme_degres, m)`.
  - orienté : vérifie $\sum d^-(x) = \sum d^+(x) = m$, renvoie `(valide, somme_degres_sortants, m)`.
- `is_simple_graph(matrix: list[list[int]]) -> bool` : carrée, symétrique, coefficients dans `{0, 1}`, diagonale nulle (ni boucles ni arêtes multiples).
- `is_regular(adj: dict) -> tuple[bool, int | None]` : renvoie `(True, k)` si graphe non orienté $k$-régulier (ou `(True, None)` si vide), `(False, None)` sinon.
- `is_complete(adj: dict) -> bool` : teste si un graphe simple non orienté est complet ($K_n$).
- `transpose_graph(adj: dict) -> dict` : renvoie le graphe orienté transposé $G^T$ (arcs inversés, listes de voisins triées).

---

## `ex02` — Parcours BFS, DFS, Connexité & Cycles (20 pts)

**Fichier à rendre** : `ex02/parcours.py`

Les graphes sont donnés en listes d'adjacence `adj: dict`. Les voisins sont toujours explorés par **ordre croissant**.

Implémentez :
- `bfs(adj: dict, start) -> tuple[list, dict]` : parcours en largeur depuis `start`. Renvoie `(ordre_visite, distances)`.
- `dfs(adj: dict, start) -> list` : parcours en profondeur (préfixe) depuis `start`. Renvoie `ordre_visite`.
- `connected_components(adj: dict) -> list[set]` : composantes connexes d'un graphe non orienté.
- `has_cycle_undirected(adj: dict) -> bool` : détecte la présence d'un cycle dans un graphe non orienté.
- `has_cycle_directed(adj: dict) -> bool` : détecte la présence d'un circuit (cycle orienté) par DFS 3 couleurs.
- `is_bipartite(adj: dict) -> tuple[bool, dict | None]` : teste si un graphe non orienté est biparti (2-coloriable avec `0` et `1`). Renvoie `(True, coloration)` ou `(False, None)`.

---

## `ex03` — Tri Topologique & Composantes Fortement Connexes (20 pts)

**Fichier à rendre** : `ex03/dag_cfc.py`

Implémentez sur graphes orientés `adj: dict` :
- `kahn_topological_sort(adj: dict) -> list | None` : algorithme de **Kahn** (à chaque étape, choisir la source disponible de plus petite étiquette via `heapq`). Renvoie `None` si le graphe contient un circuit.
- `strongly_connected_components(adj: dict) -> list[set]` : algorithme de **Kosaraju** ou **Tarjan** renvoyant la liste des composantes fortement connexes (CFC).
- `condensation_graph(adj: dict) -> tuple[list[frozenset], dict[int, set[int]]]` : renvoie `(composantes, dag)` où `composantes` est la liste des CFC (chacune en `frozenset`) et `dag[i]` l'ensemble des indices `j != i` tels qu'il existe un arc de `composantes[i]` vers `composantes[j]`.

---

## `ex04` — Plus Courts Chemins & Arbres Couvrants (20 pts)

**Fichier à rendre** : `ex04/chemins_arbres.py`

- Graphe orienté pondéré : `adj: dict[Any, list[tuple[Any, float]]]` (arcs `(voisin, poids)`).
- Graphe non orienté pondéré (Kruskal) : `vertices: list`, `edges: list[tuple[Any, Any, float]]` (arêtes `(u, v, poids)`).

Implémentez :
- `dijkstra(adj: dict, start) -> tuple[dict, dict]` : plus courts chemins à poids $\ge 0$ (lève `ValueError` si un poids est négatif). Renvoie `(distances, predecesseurs)` (`float('inf')` si inaccessible, `None` comme prédécesseur de `start` ou d'un sommet inaccessible).
- `reconstruct_path(predecessors: dict, start, target) -> list | None` : reconstruit le chemin `[start, ..., target]` ou `None` si inaccessible.
- `bellman_ford(adj: dict, start) -> tuple[dict, dict] | None` : gère les poids négatifs ; renvoie `(distances, predecesseurs)` ou `None` si un cycle absorbant (de poids strictement négatif) est accessible depuis `start`.
- `kruskal_mst(vertices: list, edges: list[tuple]) -> tuple[list[tuple], float]` : algorithme de **Kruskal** avec Union-Find renvoyant `(aretes_acm, poids_total)`.

---

## `ex05` — BONUS : Graphes Eulériens & Coloration (25 pts)

**Fichier à rendre** : `ex05/euler_coloration.py`

Implémentez sur graphes non orientés `adj: dict` :
- `eulerian_status(adj: dict) -> str` : applique le théorème d'Euler et renvoie `"cycle"` (cycle eulérien), `"path"` (chaîne eulérienne ouverte) ou `"none"`.
- `hierholzer(adj: dict) -> list | None` : algorithme de **Hierholzer** renvoyant une chaîne ou un cycle eulérien `[v0, v1, ..., vm]`, ou `None` s'il n'en existe pas.
- `welsh_powell_coloring(adj: dict) -> dict` : coloration gloutonne **Welsh-Powell** (sommets triés par degré décroissant, puis étiquette croissante ; couleurs `0, 1, 2, ...`).
- `is_valid_coloring(adj: dict, coloring: dict) -> bool` : vérifie que tous les sommets sont coloriés et qu'aucune arête ne relie deux sommets de même couleur.
