# Ring 01 — Programmation Fonctionnelle OCaml (`ring01_pf_ocaml`)

> *« En programmation fonctionnelle pure, les fonctions sont des valeurs comme les autres et les données sont immuables. »*
> — UPEC L2 Informatique · S3 · Source : `fac_cmtm/Programmation_fonctionnelle` (CM1–CM3 : `cours1_26.ml`, `cours2_26.ml`, `cours3_26.ml`)

| Propriété | Valeur |
| :--- | :--- |
| **Ring** | `01` |
| **Module ID** | `ring01_pf_ocaml` |
| **Langage / Toolchain** | OCaml (`ocamlc`, `utop`/`ocaml`) |
| **XP** | `1000 XP` |
| **Prérequis** | Aucun |
| **Barème** | `100 pts` obligatoires (`ex00`..`ex04`, 20 pts chacun) + `25 pts` bonus (`ex05`) |

---

## Consignes générales (Pureté Fonctionnelle & Périmètre CM1–CM3)

1. **Pureté absolue** : toute construction impérative est **strictement interdite** (`ref`, `:=`, `while`, `for`, `Array.`, `Hashtbl.`, `Bytes.`, champs `mutable`). La Moulinette rejette immédiatement le fichier avec `FORBIDDEN`.
2. **Périmètre strict CM1–CM3** : n'utilisez que les notions vues dans les CM1–CM3 (`int`, `float`, `bool`, `string`, opérateurs, conversions explicites, `function | ... when ... | _ -> ...`, `let ... in`, curryfication, polymorphisme paramétrique, `let rec` et accumulateurs). **Aucune** liste, tuple, type algébrique, `option`, `match ... with`, `module type`/`sig` ni exception (`raise`/`invalid_arg`) n'est requis.
3. Respectez **strictement** les noms et types des fonctions fournis dans les fichiers squelettes.
4. Votre code doit compiler sans erreur avec `ocamlc -w +A-4-42-44-48-70`.
5. Si `ocamlc` n'est pas encore installé sur votre machine :
   ```bash
   sudo apt install ocaml    # Debian / Ubuntu
   # ou : sudo pacman -S ocaml   (Arch Linux)
   # ou : opam init
   ```
6. Utilisez `make` dans ce dossier pour vérifier la compilation (`make ex00`, `make all`, `make clean`).

---

## `ex00` — Types de base, conversions explicites & opérateurs (20 pts)

- **Fichier de rendu** : `ring01_pf_ocaml/ex00/bases.ml`
- **Référence cours** : CM1 (`cours1.pdf`, `cours1_26.ml`)

### Spécifications

1. `surface_disque : float -> float` — Aire d'un disque de rayon `r` ($\pi r^2$, avec `3.141592653589793` ou `Float.pi`).
2. `celsius_vers_fahrenheit : float -> float` — Convertit une température Celsius en Fahrenheit : `c *. 9.0 /. 5.0 +. 32.0`.
3. `arrondi_entier : float -> int` — Arrondit un flottant à l'entier le plus proche (en demi-entier loin de zéro : `2.5 -> 3`, `-2.5 -> -3`, `2.4 -> 2`) à l'aide de `int_of_float`.
4. `etiquette : string -> int -> string` — Concatène `prefixe`, `"_"` et `string_of_int n` (ex. `etiquette "tp" 3 = "tp_3"`).
5. `est_dans_intervalle : int -> int -> int -> bool` — Renvoie `true` si et seulement si `a <= x && x <= b`.

---

## `ex01` — Filtrage `function | ... when ...` & `let ... in` (20 pts)

- **Fichier de rendu** : `ring01_pf_ocaml/ex01/filtrage.ml`
- **Référence cours** : CM2–CM3 (`cours2.pdf`, `cours2_26.ml`, `cours3.pdf`, `cours3_26.ml`)

### Spécifications

1. `val_abs : int -> int` — Valeur absolue d'un entier par filtrage avec garde (`when`).
2. `sgn : int -> int` — Signe d'un entier : `1` si `> 0`, `0` si `= 0`, `-1` si `< 0`.
3. `est_pair : int -> bool` — Renvoie `true` si `n mod 2 = 0`, `false` sinon.
4. `max2 : int -> int -> int` — Maximum de deux entiers `a` et `b`.
5. `calc : string -> int -> int -> int` — Calcule `a op b` pour `op` valant `"+"`, `"-"`, `"*"`, `"/"` ; renvoie `0` si `op` est inconnu ou en cas de division par `0` (fonction totale, aucune exception).
6. `mention : int -> string` — Mention associée à une note sur 20 : `"TB"` si `>= 16`, `"B"` si `>= 14`, `"AB"` si `>= 12`, `"P"` si `>= 10`, `"Ajourne"` sinon.

---

## `ex02` — Curryfication, application partielle & fonctions multi-arguments (20 pts)

- **Fichier de rendu** : `ring01_pf_ocaml/ex02/curryfication.ml`
- **Référence cours** : CM1–CM3 (`cours1_26.ml`, `cours2_26.ml`, `cours3_26.ml`)

### Spécifications

1. `distance : float -> float -> float -> float -> float` — Distance euclidienne entre `(x1, y1)` et `(x2, y2)` avec `let ... in` et `sqrt`.
2. `distance_origine : float -> float -> float` — Distance d'un point `(x, y)` à l'origine `(0.0, 0.0)`, définie par application partielle de `distance`.
3. `ajoute_deux : int -> int` — Ajoute `2` à son argument, définie par application partielle `(+) 2`.
4. `applique_sur_2 : (int -> 'a) -> 'a` — Applique une fonction `f` à l'entier `2` (`f 2`).
5. `affine : float -> float -> float -> float` — Calcule `a *. x +. b` (attention à l'ordre des paramètres : `a`, `b`, puis `x`).
6. `doubler_plus_un : float -> float` — Calcule `2.0 *. x +. 1.0`, définie par application partielle `affine 2.0 1.0`.

---

## `ex03` — Polymorphisme paramétrique & combinatoires (20 pts)

- **Fichier de rendu** : `ring01_pf_ocaml/ex03/polymorphisme.ml`
- **Référence cours** : CM3 slide 8 (types génériques et combinatoires)

### Spécifications

1. `id : 'a -> 'a` — Fonction identité : `id x = x`.
2. `app : ('a -> 'b) -> 'a -> 'b` — Application : `app f x = f x`.
3. `apply : 'a -> ('a -> 'b) -> 'b` — Application inversée : `apply x f = f x`.
4. `app2 : ('a -> 'b) -> ('b -> 'c) -> 'a -> 'c` — Composition dans l'ordre du flux : `app2 f g x = g (f x)`.
5. `const : 'a -> 'b -> 'a` — Fonction constante : `const x y = x`.
6. `flip : ('a -> 'b -> 'c) -> 'b -> 'a -> 'c` — Échange les deux premiers arguments : `flip f y x = f x y`.
7. `compose : ('b -> 'c) -> ('a -> 'b) -> 'a -> 'c` — Composition mathématique : `compose f g x = f (g x)`.
8. `deux_fois : ('a -> 'a) -> 'a -> 'a` — Applique `f` deux fois : `deux_fois f x = f (f x)`.

---

## `ex04` — Récursivité (`let rec`) & boucle avec accumulateur (20 pts)

- **Fichier de rendu** : `ring01_pf_ocaml/ex04/recursivite.ml`
- **Référence cours** : CM1–CM3 (`cours1_26.ml`, `cours3.pdf`, `cours3_26.ml`)

> Toutes les fonctions sont **totales** (aucune exception levée) : elles renvoient proprement `0` ou `1` (ou `false`) pour les entrées négatives.

### Spécifications

1. `fact : int -> int` — Factorielle : `1` si `n <= 0`, sinon `n * fact (n - 1)`.
2. `somme : int -> int` — Somme $1 + 2 + \dots + n$ (`0` si `n <= 0`).
3. `sommecarre : int -> int` — Somme $1^2 + 2^2 + \dots + n^2$ (`0` si `n <= 0`, ex. `sommecarre 3 = 14`).
4. `est_carre : int -> bool` — Renvoie `true` si `n` est un carré parfait ($n = i \times i$ pour un entier $i \ge 0$), `false` sinon (`est_carre 0 = true`, `est_carre 9 = true`, `est_carre 8 = false`, `est_carre (-4) = false`).
5. `puissance_rapide : int -> int -> int` — Calcule $x^n$ en $O(\log n)$ (`1` si `n <= 0`).
6. `pgcd : int -> int -> int` — Algorithme d'Euclide récursif terminal (gère les entiers négatifs, `pgcd a 0 = abs a`).
7. `fib_tail : int -> int` — Suite de Fibonacci récursive terminale avec accumulateurs (`0` si `n <= 0`, `1` si `n = 1` ; doit calculer `fib_tail 50` instantanément).

---

## `ex05` — BONUS : Synthèse CM1–CM3 — Itération & recherche par accumulateur (25 pts)

- **Fichier de rendu** : `ring01_pf_ocaml/ex05/synthese.ml`
- **Référence cours** : Synthèse CM1–CM3 (ordre supérieur + récursion avec accumulateur)

### Spécifications

1. `iter : int -> ('a -> 'a) -> 'a -> 'a` — Applique `f` exactement `n` fois à `x` (`x` si `n <= 0`), **récursive terminale** (doit supporter `n = 100000`).
2. `somme_f : (int -> int) -> int -> int` — Calcule $\sum_{i=1}^{n} f(i)$ (`0` si `n <= 0`), avec accumulateur.
3. `nb_chiffres : int -> int` — Nombre de chiffres en base 10 de `abs n` (`nb_chiffres 0 = 1`, `nb_chiffres 7 = 1`, `nb_chiffres 42 = 2`, `nb_chiffres (-100) = 3`).
4. `premier_diviseur : int -> int` — Plus petit diviseur $\ge 2$ de `n` si `n >= 2`, sinon `0` (ex. `premier_diviseur 15 = 3`, `premier_diviseur 17 = 17`, `premier_diviseur 1 = 0`).
5. `est_premier : int -> bool` — Renvoie `true` si et seulement si `n >= 2` et `premier_diviseur n = n`.
6. `point_fixe : (int -> int) -> int -> int -> int` — Itère `f` à partir de `x` au plus `max_iter` fois, en s'arrêtant dès que `f cur = cur` (renvoie `cur` ; si `max_iter <= 0`, renvoie `x`).
