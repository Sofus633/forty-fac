# Ring 05 — Analyse et Probabilités (`ring05_proba`)

> **42 × L2 Informatique UPEC (S3)**
> **Cours de référence** : `fac_cmtm/Analyse_et_Probabilite` (J. Corujo Rodriguez — *Ch1 Intro Proba*, *Ch2 VA Discrètes*, *Ch3 Couples de VA Discrètes*, *TD1–TD3 & Ex. 10*)
> **Langage** : Python 3 (bibliothèque standard uniquement : `math`, `fractions`, `random`)
> **Barème** : 100 pts obligatoires (`ex00`..`ex04`) + 25 pts bonus (`ex05`) · **XP** : 1200

---

## Règles générales (Norme 42-L2)

- **Bibliothèque standard uniquement** : `math`, `fractions`, `random`, `typing`, etc.
- **Imports interdits** : `numpy`, `scipy`, `sympy`, `pandas` (toute importation entraîne immédiatement le statut `FORBIDDEN`).
- Ne modifiez pas les signatures des fonctions demandées dans les fichiers squelettes.
- Tous les paramètres hors domaine doivent lever `ValueError`.
- Les comparaisons flottantes de la Moulinette utilisent une tolérance de `1e-6`.
- Vérifiez votre syntaxe avec `make check` et lancez la Moulinette depuis la racine du dépôt `forty-fac`.

---

## `ex00` — Dénombrement & Formule de Bayes (20 pts)

**Fichier à rendre** : `ex00/denombrement_bayes.py`

Implémentez :
- `arrangements(n: int, k: int) -> int` : $A_n^k = \frac{n!}{(n-k)!}$ ($0$ si $k > n$, `ValueError` si $n < 0$ ou $k < 0$).
- `combinations(n: int, k: int) -> int` : $C_n^k = \binom{n}{k}$ ($0$ si $k > n$, `ValueError` si $n < 0$ ou $k < 0$).
- `permutations_with_repetition(n: int, counts: list[int]) -> int` : $\frac{n!}{k_1! k_2! \cdots k_r!}$ (`ValueError` si $n < 0$, un $k_i < 0$, ou $\sum k_i \ne n$).
- `total_probability(priors: list[float], conditionals: list[float]) -> float` : $P(A) = \sum_i P(A \mid B_i) P(B_i)$ (`ValueError` si listes vides/tailles différentes, probas hors $[0, 1]$, ou $\sum P(B_i) \ne 1$).
- `bayes_theorem(priors: list[float], conditionals: list[float], index: int) -> float` : $P(B_{\text{index}} \mid A) = \frac{P(A \mid B_{\text{index}}) P(B_{\text{index}})}{P(A)}$ (`ValueError` si entrées invalides, indice hors bornes, ou $P(A) = 0$).
- `are_independent(p_a: float, p_b: float, p_a_and_b: float, tol: float = 1e-9) -> bool` : vérifie $|P(A \cap B) - P(A) P(B)| \le \text{tol}$ (`ValueError` si une proba est hors $[0, 1]$).

---

## `ex01` — Variables Aléatoires Discrètes (20 pts)

**Fichier à rendre** : `ex01/va_discretes.py`

Une loi discrète finie est représentée par `pmf: dict[float, float]` associant chaque valeur $x \in X(\Omega)$ à $P(X = x)$.

Implémentez :
- `is_valid_pmf(pmf: dict[float, float], tol: float = 1e-6) -> bool` : non vide, toutes les probabilités dans $[0, 1]$, et $|\sum p - 1| \le \text{tol}$.
- `cdf(pmf: dict[float, float], x: float) -> float` : fonction de répartition $F_X(x) = P(X \le x)$.
- `expectation(pmf: dict[float, float]) -> float` : espérance $E[X] = \sum_x x P(X = x)$.
- `moment(pmf: dict[float, float], k: int) -> float` : moment d'ordre $k \ge 0$, $E[X^k] = \sum_x x^k P(X = x)$ (`ValueError` si $k < 0$).
- `variance(pmf: dict[float, float]) -> float` : $\text{Var}(X) = E[X^2] - E[X]^2$ (Koenig-Huygens, bornée à $\ge 0.0$).
- `std_dev(pmf: dict[float, float]) -> float` : écart-type $\sigma_X = \sqrt{\text{Var}(X)}$.
- `transfer_expectation(pmf: dict[float, float], g) -> float` : théorème de transfert $E[g(X)] = \sum_x g(x) P(X = x)$.

*(Toute fonction recevant une `pmf` invalide lève `ValueError`.)*

---

## `ex02` — Lois Usuelles Discrètes (20 pts)

**Fichier à rendre** : `ex02/lois_usuelles.py`

Conventions exactes du cours UPEC (`Ch2-VADiscretes`) :
- **Bernoulli** $\mathcal{B}(p)$ : $p \in [0, 1]$, support $\{0, 1\}$.
- **Binomiale** $\text{Bin}(n, p)$ : $n \ge 0$, $p \in [0, 1]$, support $\{0, \dots, n\}$.
- **Géométrique** $\text{Geom}(p)$ : $p \in ]0, 1]$, support $\mathbb{N}^* = \{1, 2, \dots\}$, $P(X = k) = p (1-p)^{k-1}$, $E[X] = 1/p$, $\text{Var}(X) = (1-p)/p^2$.
- **Hypergéométrique** $\mathcal{H}(N, K, n)$ : $N \ge 0$, $0 \le K \le N$, $0 \le n \le N$, $P(X = k) = \frac{\binom{K}{k}\binom{N-K}{n-k}}{\binom{N}{n}}$.
- **Poisson** $\text{Poi}(\lambda)$ : $\lambda > 0$, support $\mathbb{N}$, $P(X = k) = e^{-\lambda} \frac{\lambda^k}{k!}$, $E[X] = \text{Var}(X) = \lambda$.

Implémentez :
- `bernoulli_pmf(k: int, p: float) -> float` et `bernoulli_stats(p: float) -> tuple[float, float]`
- `binomial_pmf(k: int, n: int, p: float) -> float`, `binomial_cdf(k: int, n: int, p: float) -> float`, `binomial_stats(n: int, p: float) -> tuple[float, float]`
- `geometric_pmf(k: int, p: float) -> float`, `geometric_cdf(k: int, p: float) -> float`, `geometric_stats(p: float) -> tuple[float, float]`
- `hypergeometric_pmf(k: int, N: int, K: int, n: int) -> float`, `hypergeometric_stats(N: int, K: int, n: int) -> tuple[float, float]`
- `poisson_pmf(k: int, lam: float) -> float`, `poisson_cdf(k: int, lam: float) -> float`, `poisson_stats(lam: float) -> tuple[float, float]`

---

## `ex03` — Couples de VA Discrètes (20 pts)

**Fichier à rendre** : `ex03/couples_va.py`

Une loi conjointe est représentée par `joint: dict[tuple[float, float], float]` associant $(x, y) \mapsto P(X=x, Y=y)$. Toute loi invalide (vide, proba $< 0$ ou somme $\ne 1$) lève `ValueError`.

Implémentez :
- `marginal_x(joint: dict[tuple[float, float], float]) -> dict[float, float]` : loi marginale de $X$.
- `marginal_y(joint: dict[tuple[float, float], float]) -> dict[float, float]` : loi marginale de $Y$.
- `conditional_x_given_y(joint: dict[tuple[float, float], float], y_val: float) -> dict[float, float]` : loi conditionnelle $P(X = x \mid Y = y_{\text{val}})$ (`ValueError` si $P(Y = y_{\text{val}}) = 0$).
- `are_va_independent(joint: dict[tuple[float, float], float], tol: float = 1e-6) -> bool` : teste $X \perp\!\!\!\perp Y$ sur **toutes** les cases $(x, y) \in X(\Omega) \times Y(\Omega)$ (y compris les cases absentes de `joint`, qui valent $0$).
- `sum_distribution(joint: dict[tuple[float, float], float]) -> dict[float, float]` : loi de $S = X + Y$ par convolution.

---

## `ex04` — Covariance, Corrélation & Transformations (20 pts)

**Fichier à rendre** : `ex04/covariance.py`

Implémentez :
- `expectation_product(joint: dict[tuple[float, float], float]) -> float` : $E[XY] = \sum_{x, y} x y P(X=x, Y=y)$.
- `covariance(joint: dict[tuple[float, float], float]) -> float` : $\text{Cov}(X, Y) = E[XY] - E[X] E[Y]$.
- `correlation(joint: dict[tuple[float, float], float]) -> float` : $\rho(X, Y) = \frac{\text{Cov}(X, Y)}{\sigma_X \sigma_Y}$ (`ValueError` si $\sigma_X = 0$ ou $\sigma_Y = 0$).
- `linear_combination_expectation(joint: dict[tuple[float, float], float], a: float, b: float, c: float = 0.0) -> float` : $E[aX + bY + c]$.
- `linear_combination_variance(joint: dict[tuple[float, float], float], a: float, b: float, c: float = 0.0) -> float` : $\text{Var}(aX + bY + c) = a^2\text{Var}(X) + b^2\text{Var}(Y) + 2ab\text{Cov}(X, Y)$.
- `chebyshev_bound(variance_val: float, epsilon: float) -> float` : borne de Bienaymé-Tchebychev $\min(1.0, \text{Var}(X) / \varepsilon^2)$ (`ValueError` si $\text{Var}(X) < 0$ ou $\varepsilon \le 0$).

---

## `ex05` — BONUS : Simulateur Monte Carlo & Convergence (25 pts)

**Fichier à rendre** : `ex05/monte_carlo.py`

Tous les générateurs utilisent une instance locale `random.Random(seed)` pour être **100 % reproductibles**.

Implémentez :
- `sample_bernoulli(p: float, n_samples: int, seed: int = 42) -> list[int]`
- `sample_binomial(n: int, p: float, n_samples: int, seed: int = 42) -> list[int]`
- `sample_geometric(p: float, n_samples: int, seed: int = 42) -> list[int]` (support $\mathbb{N}^* = \{1, 2, \dots\}$)
- `sample_discrete(pmf: dict[float, float], n_samples: int, seed: int = 42) -> list[float]` (par inversion de la fonction de répartition)
- `empirical_stats(samples: list[float]) -> tuple[float, float]` : renvoie `(moyenne_empirique, variance_empirique)` (`ValueError` si liste vide)
- `verify_lln(pmf: dict[float, float], n_samples: int, tol: float, seed: int = 42) -> tuple[bool, float, float]` : vérifie la Loi des Grands Nombres et renvoie `(abs(emp_mean - theo_mean) <= tol, emp_mean, theo_mean)`
