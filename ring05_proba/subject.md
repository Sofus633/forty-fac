# Ring 05 — Analyse et Probabilités (`ring05_proba`)

> **42 × L2 Informatique UPEC (S3)**
> **Cours de référence** : `fac_cmtm/Analyse_et_Probabilite` (J. Corujo Rodriguez / O. Bouët-Willaumez / I. Sossou — *Ch1 Intro Proba*, *Ch2 VA Discrètes*, *Ch3 Couples de VA Discrètes*, *TD1–TD3*, *api_td1_supp_slides.pdf* « Le filtre anti-spam », *api_td3_supp_2.pdf* « Boosters de cartes »)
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

## `ex00` — Dénombrement, Algèbre d'Événements & Bayes (20 pts)

**Fichier à rendre** : `ex00/denombrement_bayes.py`
**Références cours** : `Ch1`, `api_td1_supp_slides.pdf` (*Le filtre anti-spam*)

Implémentez :
- `permutations(n: int) -> int` : $n!$ (`ValueError` si $n < 0$).
- `arrangements(n: int, k: int) -> int` : $A_n^k = \frac{n!}{(n-k)!}$ ($0$ si $k > n$, `ValueError` si $n < 0$ ou $k < 0$).
- `combinations(n: int, k: int) -> int` : $C_n^k = \binom{n}{k}$ ($0$ si $k > n$, `ValueError` si $n < 0$ ou $k < 0$).
- `prob_union(p_a: float, p_b: float, p_a_and_b: float) -> float` : $P(A \cup B) = P(A) + P(B) - P(A \cap B)$ (`ValueError` si probas hors $[0, 1]$ ou incohérentes).
- `prob_sym_diff(p_a: float, p_b: float, p_a_and_b: float) -> float` : $P(A \triangle B) = P(A) + P(B) - 2P(A \cap B)$ (`ValueError` si probas hors $[0, 1]$ ou incohérentes).
- `prob_conditional(p_a_and_b: float, p_b: float) -> float` : $P(A \mid B) = \frac{P(A \cap B)}{P(B)}$ (`ValueError` si $P(B) \le 0$, probas hors $[0, 1]$, ou $P(A \cap B) > P(B)$).
- `total_probability(priors: list[float], conditionals: list[float]) -> float` : $P(A) = \sum_i P(A \mid B_i) P(B_i)$ (`ValueError` si listes vides/tailles différentes, probas hors $[0, 1]$, ou $\sum P(B_i) \ne 1$).
- `bayes_theorem(priors: list[float], conditionals: list[float], index: int) -> float` : $P(B_{\text{index}} \mid A) = \frac{P(A \mid B_{\text{index}}) P(B_{\text{index}})}{P(A)}$ (`ValueError` si entrées invalides, indice hors bornes, ou $P(A) = 0$).
- `are_independent(p_a: float, p_b: float, p_a_and_b: float, tol: float = 1e-9) -> bool` : vérifie $|P(A \cap B) - P(A) P(B)| \le \text{tol}$ (`ValueError` si une proba est hors $[0, 1]$).

---

## `ex01` — Variables Aléatoires Discrètes & Transfert (20 pts)

**Fichier à rendre** : `ex01/va_discretes.py`
**Références cours** : `Ch2`, `api_td3_supp_2.pdf` (Q3, Q7, Q8)

Une loi discrète finie est représentée par `pmf: dict[float, float]` associant chaque valeur $x \in X(\Omega)$ à $P(X = x)$.

Implémentez :
- `is_valid_pmf(pmf: dict[float, float], tol: float = 1e-6) -> bool` : non vide, toutes les probabilités dans $[0, 1]$, et $|\sum p - 1| \le \text{tol}$.
- `cdf(pmf: dict[float, float], x: float) -> float` : fonction de répartition $F_X(x) = P(X \le x)$.
- `interval_prob(pmf: dict[float, float], a: float, b: float) -> float` : $P(a < X \le b) = F_X(b) - F_X(a)$ (`0.0` si $a \ge b$).
- `expectation(pmf: dict[float, float]) -> float` : espérance $E[X] = \sum_x x P(X = x)$.
- `moment(pmf: dict[float, float], k: int) -> float` : moment d'ordre $k \ge 0$, $E[X^k] = \sum_x x^k P(X = x)$ (`ValueError` si $k < 0$).
- `variance(pmf: dict[float, float]) -> float` : $\text{Var}(X) = E[X^2] - E[X]^2$ (Koenig-Huygens, bornée à $\ge 0.0$).
- `std_dev(pmf: dict[float, float]) -> float` : écart-type $\sigma_X = \sqrt{\text{Var}(X)}$.
- `transfer_expectation(pmf: dict[float, float], g) -> float` : théorème de transfert $E[g(X)] = \sum_x g(x) P(X = x)$.
- `transform_pmf(pmf: dict[float, float], g) -> dict[float, float]` : loi exacte (PMF) de $Y = g(X)$ (ex. $G = 6X - 4$ dans *Boosters de cartes*).

*(Toute fonction recevant une `pmf` invalide lève `ValueError`.)*

---

## `ex02` — Les 5 Lois Usuelles Discrètes UPEC (20 pts)

**Fichier à rendre** : `ex02/lois_usuelles.py`
**Références cours** : `Ch2` §2.6 (§2.6.1 à §2.6.5)

Conventions exactes du cours UPEC (`Ch2-VADiscretes`) :
- **Uniforme** $\text{Unif}(\{1, \dots, n\})$ : $n \ge 1$, $P(X = k) = 1/n$, $E[X] = \frac{n+1}{2}$, $\text{Var}(X) = \frac{n^2 - 1}{12}$.
- **Bernoulli** $\mathcal{B}(p)$ : $p \in [0, 1]$, support $\{0, 1\}$.
- **Binomiale** $\text{Bin}(n, p)$ : $n \ge 0$, $p \in [0, 1]$, support $\{0, \dots, n\}$.
- **Géométrique** $\text{Geom}(p)$ : $p \in ]0, 1]$, support $\mathbb{N}^* = \{1, 2, \dots\}$, $P(X = k) = p (1-p)^{k-1}$, $E[X] = 1/p$, $\text{Var}(X) = (1-p)/p^2$.
- **Poisson** $\text{Poi}(\lambda)$ : $\lambda > 0$, support $\mathbb{N}$, $P(X = k) = e^{-\lambda} \frac{\lambda^k}{k!}$, $E[X] = \text{Var}(X) = \lambda$.

Implémentez :
- `uniform_pmf(k: int, n: int) -> float`, `uniform_cdf(k: int, n: int) -> float`, `uniform_stats(n: int) -> tuple[float, float]`
- `bernoulli_pmf(k: int, p: float) -> float`, `bernoulli_stats(p: float) -> tuple[float, float]`
- `binomial_pmf(k: int, n: int, p: float) -> float`, `binomial_cdf(k: int, n: int, p: float) -> float`, `binomial_stats(n: int, p: float) -> tuple[float, float]`
- `geometric_pmf(k: int, p: float) -> float`, `geometric_cdf(k: int, p: float) -> float`, `geometric_stats(p: float) -> tuple[float, float]`
- `poisson_pmf(k: int, lam: float) -> float`, `poisson_cdf(k: int, lam: float) -> float`, `poisson_stats(lam: float) -> tuple[float, float]`
- `binomial_poisson_approx_error(n: int, p: float, k: int) -> float` : erreur d'approximation $|\text{Bin}(n, p)(k) - \text{Poi}(np)(k)|$ ($n \ge 1$, $p \in ]0, 1]$).

---

## `ex03` — Couples de VA Discrètes (20 pts)

**Fichier à rendre** : `ex03/couples_va.py`
**Références cours** : `Ch3` (Prop. 3.3), `td3_supp.pdf`, `api_td3_supp_2.pdf`

Une loi conjointe est représentée par `joint: dict[tuple[float, float], float]` associant $(x, y) \mapsto P(X=x, Y=y)$. Toute loi invalide (vide, proba $< 0$ ou somme $\ne 1$) lève `ValueError`.

Implémentez :
- `marginal_x(joint: dict[tuple[float, float], float]) -> dict[float, float]` : loi marginale de $X$.
- `marginal_y(joint: dict[tuple[float, float], float]) -> dict[float, float]` : loi marginale de $Y$.
- `conditional_x_given_y(joint: dict[tuple[float, float], float], y_val: float) -> dict[float, float]` : loi conditionnelle $P(X = x \mid Y = y_{\text{val}})$ (`ValueError` si $P(Y = y_{\text{val}}) = 0$).
- `are_va_independent(joint: dict[tuple[float, float], float], tol: float = 1e-6) -> bool` : teste $X \perp\!\!\!\perp Y$ sur **toutes** les cases $(x, y) \in X(\Omega) \times Y(\Omega)$ (y compris les cases absentes de `joint`, qui valent $0$).
- `sum_distribution(joint: dict[tuple[float, float], float]) -> dict[float, float]` : loi de $S = X + Y$ depuis la loi conjointe.
- `independent_convolution(pmf_x: dict[float, float], pmf_y: dict[float, float]) -> dict[float, float]` : loi exacte de $X + Y$ par convolution de deux VA indépendantes (`Ch3` Prop. 3.3 ; `ValueError` si une PMF est invalide).

---

## `ex04` — Covariance, Corrélation & Inégalités de Markov / Bienaymé-Tchebychev (20 pts)

**Fichier à rendre** : `ex04/covariance.py`
**Références cours** : `Ch2` §2.5, `Ch3` §3.2, `api_td3_supp_2.pdf` (Q5–Q6)

Implémentez :
- `expectation_product(joint: dict[tuple[float, float], float]) -> float` : $E[XY] = \sum_{x, y} x y P(X=x, Y=y)$.
- `covariance(joint: dict[tuple[float, float], float]) -> float` : $\text{Cov}(X, Y) = E[XY] - E[X] E[Y]$.
- `correlation(joint: dict[tuple[float, float], float]) -> float` : $\rho(X, Y) = \frac{\text{Cov}(X, Y)}{\sigma_X \sigma_Y}$ (`ValueError` si $\sigma_X = 0$ ou $\sigma_Y = 0$).
- `linear_combination_expectation(joint: dict[tuple[float, float], float], a: float, b: float, c: float = 0.0) -> float` : $E[aX + bY + c]$.
- `linear_combination_variance(joint: dict[tuple[float, float], float], a: float, b: float, c: float = 0.0) -> float` : $\text{Var}(aX + bY + c) = a^2\text{Var}(X) + b^2\text{Var}(Y) + 2ab\text{Cov}(X, Y)$.
- `markov_bound(expectation_val: float, a: float) -> float` : borne de Markov $\min(1.0, E[X] / a)$ pour $X \ge 0$ et $a > 0$ (`ValueError` si $E[X] < 0$ ou $a \le 0$).
- `chebyshev_bound(variance_val: float, epsilon: float) -> float` : borne de Bienaymé-Tchebychev $\min(1.0, \text{Var}(X) / \varepsilon^2)$ (`ValueError` si $\text{Var}(X) < 0$ ou $\varepsilon \le 0$).

---

## `ex05` — BONUS : Séries Numériques & Études de Cas UPEC (25 pts)

**Fichier à rendre** : `ex05/series_et_modeles.py`
**Références cours** : `Ch2` §2.1, `td3_supp.pdf`, `api_td3_supp_2.pdf` (*Boosters de cartes*)

Implémentez :
- `geometric_series_sum(x: float) -> float` : $\sum_{k=0}^{+\infty} x^k = \frac{1}{1 - x}$ pour $|x| < 1$ (`ValueError` si $|x| \ge 1$).
- `riemann_converges(alpha: float) -> bool` : `True` ssi $\sum_{k \ge 1} \frac{1}{k^\alpha}$ converge ($\alpha > 1$).
- `partial_sum_riemann(alpha: float, n: int) -> float` : $\sum_{k=1}^n \frac{1}{k^\alpha}$ (`ValueError` si $n < 1$).
- `exp_series_approx(x: float, n: int) -> float` : somme partielle $\sum_{k=0}^n \frac{x^k}{k!}$ (`ValueError` si $n < 0$).
- `complete_joint_table(partial_joint: dict[tuple[float, float], float], missing_key: tuple[float, float]) -> dict[tuple[float, float], float]` : calcule la probabilité manquante $1 - \sum p$ et renvoie le tableau complété (`ValueError` si `missing_key` existe déjà, si une proba est $< 0$ ou si la somme dépasse $1$).
- `affine_gain_analysis(pmf: dict[float, float], a: float, b: float) -> dict[str, Any]` : analyse complète du gain $G = aX + b$ renvoyant `{"pmf": ..., "expectation": ..., "variance": ..., "risk_negative": P(aX + b < 0)}` (`ValueError` si `pmf` invalide).
