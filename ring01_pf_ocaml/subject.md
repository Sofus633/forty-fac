# Ring 01 — Programmation Fonctionnelle OCaml (`ring01_pf_ocaml`)

> *« En programmation fonctionnelle pure, les fonctions sont des valeurs comme les autres et les données sont immuables. »*
> — UPEC L2 Informatique · S3 · Source : `fac_cmtm/Programmation_fonctionnelle`

| Propriété | Valeur |
| :--- | :--- |
| **Ring** | `01` |
| **Module ID** | `ring01_pf_ocaml` |
| **Langage / Toolchain** | OCaml (`ocamlc`, `utop`/`ocaml`) |
| **XP** | `1000 XP` |
| **Prérequis** | Aucun |
| **Barème** | `100 pts` obligatoires (`ex00`..`ex04`, 20 pts chacun) + `25 pts` bonus (`ex05`) |

---

## Consignes générales (Pureté Fonctionnelle — Norme 42-L2)

1. **Pureté absolue** : toute construction impérative est **strictement interdite** (`ref`, `:=`, `while`, `for`, `Array.`, `Hashtbl.`, `Bytes.`, champs `mutable`). La Moulinette rejette immédiatement le fichier avec `FORBIDDEN`.
2. Respectez **strictement** les noms de types, de constructeurs, de modules et de fonctions fournis dans les fichiers squelettes.
3. Votre code doit compiler sans erreur avec `ocamlc -w +A-4-42-44-48-70`.
4. Si `ocamlc` n'est pas encore installé sur votre machine :
   ```bash
   sudo apt install ocaml    # Debian / Ubuntu
   # ou : sudo pacman -S ocaml   (Arch Linux)
   # ou : opam init
   ```
5. Utilisez `make` dans ce dossier pour vérifier la compilation (`make ex00`, `make all`, `make clean`).

---

## `ex00` — Fonctions, Curryfication & Récursion Terminale (20 pts)

- **Fichier de rendu** : `ring01_pf_ocaml/ex00/recursivite.ml`
- **Référence cours** : CM1–CM3 (`cours1_26.ml`, `cours2_26.ml`, `cours3_26.ml`)

### Spécifications

1. `pgcd : int -> int -> int` — Algorithme d'Euclide **récursif terminal** (gère les entiers négatifs via `abs`, `pgcd a 0 = abs a`).
2. `puissance_rapide : int -> int -> int` — Exponentiation rapide `x^n` pour `n >= 0` (lève `Invalid_argument "puissance_rapide"` si `n < 0`), **récursive terminale** ($O(\log n)$).
3. `fib_tail : int -> int` — Suite de Fibonacci **récursive terminale** (`fib_tail 0 = 0`, `fib_tail 1 = 1`, lève `Invalid_argument "fib_tail"` si `n < 0`). Doit supporter `fib_tail 50` instantanément sans débordement de pile.
4. `compose : ('b -> 'c) -> ('a -> 'b) -> 'a -> 'c` — Composition mathématique : `compose f g x = f (g x)`.
5. `iter : int -> ('a -> 'a) -> 'a -> 'a` — Applique `f` exactement `n` fois à `x` (`iter 0 f x = x`, lève `Invalid_argument "iter"` si `n < 0`), **récursive terminale**.

---

## `ex01` — Listes & Filtrage par Motifs (20 pts)

- **Fichier de rendu** : `ring01_pf_ocaml/ex01/listes.ml`
- **Interdit** : `List.length`, `List.rev`, `List.flatten`, `List.concat`, `List.partition`, `List.sort`. Réimplémentez tout par filtrage par motifs (`match ... with`).

### Spécifications

1. `longueur : 'a list -> int` — Longueur d'une liste (**récursive terminale**).
2. `renverse : 'a list -> 'a list` — Inversion d'une liste (**récursive terminale**).
3. `aplatir : 'a list list -> 'a list` — Concatène une liste de listes en une seule liste.
4. `elimine_doublons : 'a list -> 'a list` — Supprime les doublons en conservant la **première** occurrence de chaque élément dans l'ordre (`[1; 2; 1; 3; 2] -> [1; 2; 3]`).
5. `partition : ('a -> bool) -> 'a list -> 'a list * 'a list` — Sépare la liste en `(satisfont, ne_satisfont_pas)` en préservant l'ordre relatif.
6. `tri_fusion : ('a -> 'a -> int) -> 'a list -> 'a list` — Tri fusion avec fonction de comparaison `cmp`.

---

## `ex02` — Fonctions d'Ordre Supérieur (20 pts)

- **Fichier de rendu** : `ring01_pf_ocaml/ex02/ordre_superieur.ml`
- **Interdit** : `List.map`, `List.filter`, `List.fold_left`, `List.fold_right`, `List.map2`.

### Spécifications

1. `mon_map : ('a -> 'b) -> 'a list -> 'b list`
2. `mon_filter : ('a -> bool) -> 'a list -> 'a list`
3. `mon_fold_left : ('acc -> 'a -> 'acc) -> 'acc -> 'a list -> 'acc` (**récursive terminale**)
4. `mon_fold_right : ('a -> 'acc -> 'acc) -> 'a list -> 'acc -> 'acc`
5. `zip_with : ('a -> 'b -> 'c) -> 'a list -> 'b list -> 'c list` — Combine deux listes élément par élément jusqu'à la fin de la plus courte.
6. `pipe : ('a -> 'a) list -> 'a -> 'a` — Applique les fonctions de gauche à droite : `pipe [f; g; h] x = h (g (f x))`.

---

## `ex03` — Types Algébriques, `option` & Arbres Binaires (20 pts)

- **Fichier de rendu** : `ring01_pf_ocaml/ex03/arbres.ml`

### Type imposé

```ocaml
type 'a arbre =
  | Vide
  | Noeud of 'a * 'a arbre * 'a arbre
```

### Spécifications

1. `taille : 'a arbre -> int` — Nombre de nœuds (`Vide -> 0`).
2. `hauteur : 'a arbre -> int` — Hauteur (`Vide -> 0`, feuille `-> 1`).
3. `parcours_infixe : 'a arbre -> 'a list` — Parcours gauche, racine, droite.
4. `est_abr : int arbre -> bool` — Vérifie la propriété d'Arbre Binaire de Recherche **strict** sur tout le sous-arbre (tous les éléments à gauche `< v`, tous ceux à droite `> v`, pas uniquement les fils directs !).
5. `inserer_abr : int -> int arbre -> int arbre` — Insère un entier dans un ABR (sans doublon si déjà présent).
6. `map_arbre : ('a -> 'b) -> 'a arbre -> 'b arbre` — Applique `f` à chaque valeur de l'arbre.

---

## `ex04` — Évaluateur d'Expressions & Environnement (20 pts)

- **Fichier de rendu** : `ring01_pf_ocaml/ex04/evaluateur.ml`

### Type imposé

```ocaml
type expr =
  | Const of int
  | Var of string
  | Add of expr * expr
  | Sub of expr * expr
  | Mul of expr * expr
  | Div of expr * expr
```

### Spécifications

1. `eval : (string * int) list -> expr -> int option` — Évalue l'expression dans l'environnement associatif `env`. Renvoie `None` si une variable est absente de `env` ou en cas de division par `0`.
2. `simplifier : expr -> expr` — Simplifie récursivement les sous-expressions puis applique les règles :
   - `e + 0` et `0 + e` $\to$ `e` ; `e - 0` $\to$ `e`
   - `e * 1` et `1 * e` $\to$ `e` ; `e * 0` et `0 * e` $\to$ `Const 0`
   - `e / 1` $\to$ `e`
   - Repliement de constantes (`Const a` op `Const b` $\to$ `Const (a op b)`, sauf division par `0` laissée telle quelle).
3. `vars_libres : expr -> string list` — Liste **triée sans doublons** des noms de variables présents dans `expr`.

---

## `ex05` — BONUS : Modules, Signatures & File Fonctionnelle (25 pts)

- **Fichier de rendu** : `ring01_pf_ocaml/ex05/file.ml`

### Signature imposée

```ocaml
module type FILE = sig
  type 'a t
  val vide : 'a t
  val est_vide : 'a t -> bool
  val taille : 'a t -> int
  val enfiler : 'a -> 'a t -> 'a t
  val tete : 'a t -> 'a option
  val defiler : 'a t -> ('a * 'a t) option
  val vers_liste : 'a t -> 'a list
end
```

Implémentez `module FileDeuxListes : FILE` selon la représentation fonctionnelle persistante à **deux listes** (entrée / sortie, coût amorti $O(1)$) :
- `enfiler x q` ajoute `x` en queue (FIFO) sans muter `q` (persistance !).
- `tete q` renvoie `Some x` (le plus ancien élément) ou `None`.
- `defiler q` renvoie `Some (x, q')` ou `None`.
- `vers_liste q` renvoie les éléments dans l'ordre FIFO (du premier enfilé au dernier).
