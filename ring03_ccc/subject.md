# Ring 03 — Compression, Correction d'erreurs & Cryptographie (`ring03_ccc`)

> *« La compression retire la redondance inutile ; les codes correcteurs ajoutent de la redondance utile ; la cryptographie cache le sens meme de l'information. »*

---

## Informations generales

| Champ | Valeur |
|---|---|
| **Module** | `ring03_ccc` |
| **Anneau** | Ring 03 |
| **Cours associe** | L2 Informatique UPEC — CCC (`fac_cmtm/Compression_correction_cryptographie`, TD4-TD8, `poly2`, `poly_crc_ghash_qr`) |
| **Langage** | Python 3 (bibliotheque standard uniquement) |
| **Bareme** | 100 pts obligatoires (`ex00`..`ex04` = 20 pts chacun) + 25 pts bonus (`ex05`) |
| **XP** | 1400 XP |
| **Prerequis** | `ring02_graphes` |

### Regles de la Moulinette

- Seule la **bibliotheque standard Python 3** est autorisee.
- **Imports strictement interdits** (statut `FORBIDDEN`) :
  `cryptography`, `Crypto`, `Cryptodome`, `pycryptodome`, `sympy`, `zlib`, `crc32`, `binascii`.
- **Regle speciale `ex03`** : l'appel a `pow(a, b, m)` a 3 arguments (ou avec l'argument nomme `mod=`) est **interdit** dans `ex03/arith_mod.py` ! Vous devez implementer l'exponentiation rapide (*square-and-multiply*) a la main.
- Ne modifiez ni les noms de fichiers ni les signatures des fonctions.
- Chaque exercice est evalue dans un sous-processus isole (timeout : 10 s).

---

## Exercice 00 — Theorie de l'information & Codage de Huffman (20 pts)

| | |
|---|---|
| **Dossier de rendu** | `ex00/` |
| **Fichier a rendre** | `ex00/huffman.py` |
| **Reference cours** | `poly2.pdf` (Compression, Huffman) |

### Objectif

Implementer les grandeurs fondamentales de la theorie de l'information et un codeur/decodeur de Huffman sans perte.

### Signatures attendues

```python
def shannon_entropy(freqs: dict[str, int]) -> float: ...
def is_prefix_code(codes: dict[str, str]) -> bool: ...
def kraft_sum(code_lengths: list[int]) -> float: ...
def average_code_length(freqs: dict[str, int], codes: dict[str, str]) -> float: ...
def build_huffman_codes(text: str) -> dict[str, str]: ...
def huffman_encode(text: str, codes: dict[str, str]) -> str: ...
def huffman_decode(bitstring: str, codes: dict[str, str]) -> str: ...
```

### Specifications & conventions

1. **Entropie de Shannon** :
   $$H(S) = -\sum_{s \in S} p(s)\,\log_2 p(s), \qquad p(s) = \frac{\text{freqs}[s]}{\sum_x \text{freqs}[x]}$$
   Ignorez les symboles de frequence $\le 0$. Si le dictionnaire est vide ou de somme nulle, retournez `0.0`.
2. **Code prefixe** (`is_prefix_code`) : retourne `True` si et seulement si :
   - chaque mot de code est non vide et compose uniquement de `'0'` et `'1'` ;
   - deux symboles distincts n'ont pas le meme mot de code ;
   - aucun mot de code n'est prefixe d'un autre mot de code.
   Un dictionnaire vide `{}` est considere valide (`True`).
3. **Somme de Kraft-McMillan** : $\sum_{l \in L} 2^{-l}$ (pour tout code prefixe binaire, cette somme est $\le 1$).
4. **Longueur moyenne** : $\bar{L} = \sum_s p(s)\,|\text{codes}[s]|$ (`0.0` si somme des frequences nulle).
5. **Construction de Huffman** (`build_huffman_codes`) :
   - Si `text == ""` : retourner `{}`.
   - Si `text` ne contient qu'un seul symbole distinct `c` : retourner `{c: "0"}`.
   - Sinon : construire un code binaire prefixe de longueur totale minimale (tout bris d'egalite valide est accepte : la Moulinette verifie la propriete prefixe, l'optimalite de la longueur moyenne/totale et la bijectivite encode/decode).
6. **Exemple du cours** : pour `"ABRACADABRA"` (`A:5, B:2, R:2, C:1, D:1`), le message encode par Huffman fait exactement **23 bits** (contre 33 bits en code fixe sur 3 bits).
7. **Decodage** (`huffman_decode`) : doit lever `ValueError` si `bitstring` contient un caractere invalide ou ne se decode pas entierement (bits restants a la fin).

---

## Exercice 01 — Codes Correcteurs Lineaires, Hamming(7,4) & SECDED (20 pts)

| | |
|---|---|
| **Dossier de rendu** | `ex01/` |
| **Fichier a rendre** | `ex01/hamming.py` |
| **Reference cours** | `td7.pdf` (Distance de Hamming, Hamming(7,4), SECDED) |

### Objectif

Calculer les parametres de distance d'un code correcteur, encoder/corriger/decoder avec **Hamming(7,4)** et diagnostiquer un code **SECDED**.

### Signatures attendues

```python
def hamming_distance(a: str, b: str) -> int: ...
def min_distance(codewords: list[str]) -> int: ...
def code_capabilities(d_min: int) -> tuple[int, int]: ...
def hamming74_encode(data_bits: list[int]) -> list[int]: ...
def hamming74_syndrome(received: list[int]) -> int: ...
def hamming74_decode(received: list[int]) -> tuple[list[int], int]: ...
def secded_diagnose(syndrome: int, global_parity: int) -> str: ...
```

### Conventions explicites (exactement celles du TD7)

- **Capacites d'un code** de distance minimale $d_{\min} \ge 1$ :
  - Detection : $d_{\min} - 1$ erreurs.
  - Correction : $\lfloor (d_{\min} - 1) / 2 \rfloor$ erreurs.
- **Placement des bits de Hamming(7,4)** (positions 1 a 7, soit indices Python 0 a 6) :
  - Bits de controle aux positions puissances de 2 : **1, 2, 4** ($p_1, p_2, p_4$).
  - Bits de donnees $(d_1, d_2, d_3, d_4)$ aux positions **3, 5, 6, 7**.
  - Mot encode : `[p1, p2, d1, p4, d2, d3, d4]` avec :
    - $p_1 = d_1 \oplus d_2 \oplus d_4$
    - $p_2 = d_1 \oplus d_3 \oplus d_4$
    - $p_4 = d_2 \oplus d_3 \oplus d_4$
  - Matrice generatrice equivalente $G$ ($4 \times 7$, $c = d \cdot G \bmod 2$) :
    ```text
    G = [
      [1, 1, 1, 0, 0, 0, 0],   # d1
      [1, 0, 0, 1, 1, 0, 0],   # d2
      [0, 1, 0, 1, 0, 1, 0],   # d3
      [1, 1, 0, 1, 0, 0, 1],   # d4
    ]
    ```
- **Syndrome** d'un mot recu $r = [r_1, r_2, r_3, r_4, r_5, r_6, r_7]$ :
  - $s_1 = r_1 \oplus r_3 \oplus r_5 \oplus r_7$
  - $s_2 = r_2 \oplus r_3 \oplus r_6 \oplus r_7$
  - $s_4 = r_4 \oplus r_5 \oplus r_6 \oplus r_7$
  - Syndrome entier : $s = s_1 + 2 s_2 + 4 s_4 \in \{0, \dots, 7\}$.
  - Si $s = 0$ : aucune erreur detectee. Si $s \in \{1..7\}$ : erreur a la position $s$ (1-indexee, soit l'indice `s - 1`).
- **Exemple du cours** : `hamming74_encode([1, 0, 1, 1]) == [0, 1, 1, 0, 0, 1, 1]`. Si le bit 6 est inverse (`[0, 1, 1, 0, 0, 0, 1]`), `hamming74_syndrome` retourne `6` et `hamming74_decode` retourne `([1, 0, 1, 1], 6)`.
- **Diagnostic SECDED** (`secded_diagnose(syndrome, global_parity)`) :
  - `syndrome == 0` et `global_parity == 0` $\rightarrow$ `"OK"`
  - `syndrome != 0` et `global_parity == 1` $\rightarrow$ `"SINGLE_DATA_ERROR"`
  - `syndrome == 0` et `global_parity == 1` $\rightarrow$ `"PARITY_BIT_ERROR"`
  - `syndrome != 0` et `global_parity == 0` $\rightarrow$ `"DOUBLE_ERROR"`

---

## Exercice 02 — Corps Finis $GF(2^n)$ & CRC (20 pts)

| | |
|---|---|
| **Dossier de rendu** | `ex02/` |
| **Fichier a rendre** | `ex02/gf2_crc.py` |
| **Reference cours** | `td4.pdf`, `td5.pdf`, `corps_fini.pdf` |

### Objectif

Manipuler les polynomes sur $\mathbb{F}_2[X]$ en representation entiere bitmask, calculer dans $GF(2^8)$ (AES `0x11B`, QR `0x11D`) et implementer le controle de redondance cyclique (CRC).

### Signatures attendues

```python
def poly_add(a: int, b: int) -> int: ...
def poly_mul(a: int, b: int) -> int: ...
def poly_divmod(a: int, b: int) -> tuple[int, int]: ...
def gf256_mul(a: int, b: int, mod: int = 0x11B) -> int: ...
def gf256_inv(a: int, mod: int = 0x11B) -> int: ...
def crc_compute(message: int, generator: int) -> int: ...
def crc_verify(frame: int, generator: int) -> bool: ...
```

### Conventions explicites

- Un entier non negatif represente un polynome de $\mathbb{F}_2[X]$ : le bit $k$ (de poids $2^k$) est le coefficient de $X^k$.
  - Exemple : `0x11B` = `0b100011011` = $X^8 + X^4 + X^3 + X + 1$ (polynome irreductible d'AES).
  - Exemple : `0x11D` = $X^8 + X^4 + X^3 + X^2 + 1$ (polynome irreductible des QR codes).
- **Exemples du TD5** :
  - `poly_mul(0xB, 0x6) == 0x3A`
  - `crc_compute(0b1101011011, 0b10011) == 0b1110` (avec $G = X^4 + X + 1$, degre $r = 4$)
  - `crc_verify(0b11010110111110, 0b10011) == True`
- Pour `crc_compute(message, generator)` : $r = \text{generator.bit\_length()} - 1$, on calcule le reste de `(message << r)` par `generator` dans $\mathbb{F}_2[X]$. Lever `ValueError` si `generator <= 1`.
- Pour `gf256_inv(a, mod)` : retourne $b \in \{1..255\}$ tel que `gf256_mul(a, b, mod) == 1`. Lever `ZeroDivisionError` si `a == 0`.

---

## Exercice 03 — Arithmetique Modulaire (20 pts)

| | |
|---|---|
| **Dossier de rendu** | `ex03/` |
| **Fichier a rendre** | `ex03/arith_mod.py` |
| **Reference cours** | `td4.pdf`, `td8.pdf`, `CCC2` |

### Objectif

Implementer les briques d'arithmetique modulaire utilisees en cryptographie asymetrique.

### Signatures attendues

```python
def egcd(a: int, b: int) -> tuple[int, int, int]: ...
def mod_inv(a: int, m: int) -> int: ...
def mod_pow(base: int, exp: int, mod: int) -> int: ...
def crt(remainders: list[int], moduli: list[int]) -> tuple[int, int]: ...
def euler_phi(n: int) -> int: ...
```

### Specifications

1. `egcd(a, b)` retourne `(g, u, v)` avec $g = \gcd(|a|, |b|) \ge 0$ et $a \cdot u + b \cdot v = g$.
2. `mod_inv(a, m)` retourne $x \in [0, m - 1]$ tel que $a x \equiv 1 \pmod m$. Lever `ValueError` si $m \le 1$ ou $\gcd(a, m) \ne 1$.
3. `mod_pow(base, exp, mod)` implemente **square-and-multiply** en $O(\log(\text{exp}))$ multiplications modulaires.
   - **Interdiction absolue** d'appeler `pow(a, b, m)` (verifie par analyse AST).
   - Doit gerer des exposants de 256+ bits en quelques millisecondes.
   - `mod_pow(base, 0, mod)` retourne `1 % mod`. Lever `ValueError` si `exp < 0` ou `mod <= 0`.
4. `crt(remainders, moduli)` resout le systeme $x \equiv r_i \pmod{m_i}$ pour des modules $m_i > 0$ deux a deux premiers entre eux, et retourne `(x, M)` avec $M = \prod m_i$ et $0 \le x < M$. Lever `ValueError` si les preconditions ne sont pas respectees.
5. `euler_phi(n)` calcule l'indicatrice d'Euler $\varphi(n)$ pour $n \ge 1$ (lever `ValueError` si $n \le 0$).

---

## Exercice 04 — Cryptosysteme RSA (20 pts)

| | |
|---|---|
| **Dossier de rendu** | `ex04/` |
| **Fichier a rendre** | `ex04/rsa_lab.py` |
| **Reference cours** | `td8.pdf`, `signatures_numeriques.pdf` |

### Objectif

Implementer la generation de cles RSA (convention Carmichael $\lambda(n)$ du TD8), le chiffrement/dechiffrement d'entiers et d'octets, ainsi que la signature numerique pedagogique.

### Signatures attendues

```python
def is_prime(n: int) -> bool: ...
def rsa_keygen(p: int, q: int, e: int) -> tuple[int, int, int]: ...
def rsa_encrypt_int(m: int, e: int, n: int) -> int: ...
def rsa_decrypt_int(c: int, d: int, n: int) -> int: ...
def rsa_encrypt_bytes(data: bytes, e: int, n: int) -> list[int]: ...
def rsa_decrypt_bytes(cipher_blocks: list[int], d: int, n: int) -> bytes: ...
def rsa_sign(msg_hash: int, d: int, n: int) -> int: ...
def rsa_verify(msg_hash: int, signature: int, e: int, n: int) -> bool: ...
```

### Conventions explicites (TD8)

- **Cles (version Carmichael)** :
  - $n = p \cdot q$ (avec $p, q$ premiers distincts)
  - $\lambda(n) = \text{ppcm}(p - 1, q - 1)$
  - $d = e^{-1} \bmod \lambda(n)$ avec $0 < d < \lambda(n)$
  - Retourne `(n, e, d)`. Lever `ValueError` si $p$ ou $q$ n'est pas premier, si $p == q$, ou si $\gcd(e, \lambda(n)) \ne 1$.
- **Exemples du TD8** :
  - `rsa_keygen(11, 17, 7) == (187, 7, 23)` ; `rsa_encrypt_int(42, 7, 187) == 15` ; `rsa_decrypt_int(15, 23, 187) == 42`.
  - `rsa_keygen(11, 17, 3) == (187, 3, 27)` ; `rsa_sign(63, 27, 187) == 57` ; `rsa_verify(63, 57, 3, 187) == True`.
- `rsa_encrypt_bytes` chiffre chaque octet `b` individuellement (lever `ValueError` si `n <= 255`).

---

## Exercice 05 (BONUS) — GHASH & Authentification dans $GF(2^{128})$ (25 pts)

| | |
|---|---|
| **Dossier de rendu** | `ex05/` |
| **Fichier a rendre** | `ex05/ghash.py` |
| **Reference cours** | `td5.pdf`, `poly_crc_ghash_qr.pdf`, `poly_ecdhe_aes_gcm.pdf` |

### Objectif

Implementer la multiplication dans le corps fini $GF(2^{128})$ et la fonction d'authentification **GHASH** utilisee dans AES-GCM, en suivant exactement la representation polynomiale du TD5.

### Signatures attendues

```python
def gf128_mul(a: int, b: int) -> int: ...
def ghash_blocks(h: int, blocks: list[int]) -> int: ...
def ghash(h: int, aad: bytes, ciphertext: bytes) -> int: ...
def verify_ghash_tag(h: int, aad: bytes, ciphertext: bytes, s_mask: int, tag: int) -> bool: ...
```

### Conventions explicites (TD5)

1. **Corps $GF(2^{128})$** :
   - Polynome irreductible : $P(X) = X^{128} + X^7 + X^2 + X + 1$, soit `(1 << 128) | 0x87`.
   - Representation polynomiale standard : le bit $k$ ($0 \le k < 128$) est le coefficient de $X^k$.
   - Exemples du TD5 :
     - `gf128_mul(0xB, 0x6) == 0x3A`
     - `gf128_mul((1 << 127) | (1 << 6), 0x2) == 0x7`
2. **Recurrence GHASH** (`ghash_blocks`) :
   - $Y_0 = 0$
   - Pour chaque bloc $X_i$ de `blocks` : $Y_i = (Y_{i-1} \oplus X_i) \cdot H$ dans $GF(2^{128})$.
   - Pour 3 blocs : $Y_3 = X_1 H^3 \oplus X_2 H^2 \oplus X_3 H$.
3. **Padding & bloc de longueurs** (`ghash(h, aad, ciphertext)`) :
   - Padder `aad` a droite avec des octets `0x00` jusqu'a un multiple de 16 octets (si `aad == b""`, 0 bloc d'AAD).
   - Padder `ciphertext` a droite avec des octets `0x00` jusqu'a un multiple de 16 octets (si `ciphertext == b""`, 0 bloc de chiffre).
   - Convertir chaque bloc de 16 octets en entier 128 bits **big-endian** (`int.from_bytes(block, "big")`).
   - Ajouter le bloc final de longueurs en bits :
     `len_block = ((len(aad) * 8) << 64) | (len(ciphertext) * 8)`.
   - Appliquer `ghash_blocks(h, all_blocks)`.
4. **Verification du tag** (`verify_ghash_tag`) : retourne `True` si et seulement si `tag == (ghash(h, aad, ciphertext) ^ s_mask)`.
