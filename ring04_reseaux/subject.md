# Ring 04 — Reseaux (Couches Basses) (`ring04_reseaux`)

> *« De la couche physique au commutateur Ethernet et au decoupage CIDR : chaque bit qui traverse un cable obeit a des lois precises. »*

---

## Informations generales

| Champ | Valeur |
|---|---|
| **Module** | `ring04_reseaux` |
| **Anneau** | Ring 04 |
| **Cours associe** | L2 Informatique UPEC — Reseaux (`fac_cmtm/Reseaux`, `Cours1`..`Cours3_erreurs`, `L2_MAC2021`, CM1-CM3, TD3-TD4) |
| **Langage** | Python 3 (bibliotheque standard uniquement) |
| **Bareme** | 100 pts obligatoires (`ex00`..`ex04` = 20 pts chacun) + 25 pts bonus (`ex05`) |
| **XP** | 1200 XP |
| **Prerequis** | `ring03_ccc` |

### Regles de la Moulinette

- Seule la **bibliotheque standard Python 3** est autorisee.
- **Imports strictement interdits** (statut `FORBIDDEN`) :
  `ipaddress`, `scapy`, `netaddr`, `zlib`, `binascii`.
  En particulier, dans `ex04`, vous devez manipuler les adresses IPv4 et masques CIDR **par operations binaires** (`&`, `|`, `~`, `<<`, `>>`), sans `ipaddress`.
- Ne modifiez ni les noms de fichiers ni les signatures des fonctions/classes.
- Chaque exercice est evalue dans un sous-processus isole (timeout : 10 s).

---

## Exercice 00 — Couche Physique : Debits, Nyquist, Shannon & Latences (20 pts)

| | |
|---|---|
| **Dossier de rendu** | `ex00/` |
| **Fichier a rendre** | `ex00/physique.py` |
| **Reference cours** | `Cours2` (Bande passante, Nyquist, Shannon, temps de transmission/propagation) |

### Signatures attendues

```python
def db_to_linear(snr_db: float) -> float: ...
def linear_to_db(snr_linear: float) -> float: ...
def nyquist_bitrate(bandwidth_hz: float, levels: int) -> float: ...
def shannon_capacity(bandwidth_hz: float, snr_db: float) -> float: ...
def transmission_time(frame_bits: int, bitrate_bps: float) -> float: ...
def propagation_time(distance_m: float, speed_mps: float) -> float: ...
def total_delivery_time(frame_bits: int, bitrate_bps: float, distance_m: float, speed_mps: float) -> float: ...
def bandwidth_delay_product(bitrate_bps: float, rtt_s: float) -> float: ...
```

### Formules du cours

- Conversion decibels $\leftrightarrow$ rapport lineaire :
  $$\frac{S}{B} = 10^{\text{dB}/10}, \qquad \text{dB} = 10\,\log_{10}\!\left(\frac{S}{B}\right)$$
- **Nyquist** (canal sans bruit, bande passante $W$ Hz, $V \ge 2$ niveaux significatifs) :
  $$D_{\max} = 2 \cdot W \cdot \log_2(V) \quad [\text{bit/s}]$$
  *Exemple du cours* : $W = 3000\text{ Hz}, V = 2 \Rightarrow D_{\max} = 6000\text{ bit/s}$.
- **Shannon** (canal bruite, bande passante $W$ Hz, rapport $S/B$ donne en dB) :
  $$C = W \cdot \log_2\!\left(1 + 10^{\text{snr\_db}/10}\right) \quad [\text{bit/s}]$$
  *Exemple du cours* : ligne telephonique $W = 3100\text{ Hz}, \text{SNR} = 30\text{ dB} \Rightarrow C \approx 30\,898\text{ bit/s}$.
- **Temps de transmission** : $T_{\text{trans}} = L / D$ (s) ; **Temps de propagation** : $T_{\text{prop}} = d / v$ (s) ; **Temps total** : $T_{\text{trans}} + T_{\text{prop}}$.
- **Produit delai-bande passante (BDP)** : $\text{BDP} = D \cdot \text{RTT}$ (en bits).

---

## Exercice 01 — Codage en Ligne (20 pts)

| | |
|---|---|
| **Dossier de rendu** | `ex01/` |
| **Fichier a rendre** | `ex01/codage_ligne.py` |
| **Reference cours** | `Cours2` (Codes en bande de base : NRZ, NRZI, biphase/Manchester, 4B/5B) |

### Signatures attendues

```python
def nrz_encode(bits: str) -> list[int]: ...
def nrz_decode(signal: list[int]) -> str: ...
def nrzi_encode(bits: str, init_level: int = -1) -> list[int]: ...
def nrzi_decode(signal: list[int], init_level: int = -1) -> str: ...
def manchester_encode(bits: str) -> list[int]: ...
def manchester_decode(signal: list[int]) -> str: ...
def diff_manchester_encode(bits: str, init_level: int = -1) -> list[int]: ...
def diff_manchester_decode(signal: list[int], init_level: int = -1) -> str: ...
def encode_4b5b(bits: str) -> str: ...
def decode_4b5b(encoded: str) -> str: ...
```

### Conventions explicites

Les niveaux de signal sont representes par des entiers `+1` et `-1`.

1. **NRZ polaire** : `'1'` $\mapsto$ `+1`, `'0'` $\mapsto$ `-1`.
2. **NRZI** (niveau initial `init_level`, defaut `-1`) :
   - `'1'` $\mapsto$ inversion du niveau courant (`level = -level`) ;
   - `'0'` $\mapsto$ maintien du niveau courant.
3. **Manchester (convention IEEE 802.3)** (2 echantillons par bit) :
   - `'0'` $\mapsto$ `[+1, -1]` (front descendant) ;
   - `'1'` $\mapsto$ `[-1, +1]` (front montant).
4. **Manchester differentiel** (2 echantillons par bit, niveau precedent initial `init_level`, defaut `-1`) :
   - Il y a **toujours** une transition au milieu de chaque periode bit.
   - `'0'` $\mapsto$ **transition** au debut de la periode : `[-prev, prev]` (le niveau final redevient `prev`).
   - `'1'` $\mapsto$ **pas de transition** au debut de la periode : `[prev, -prev]` (le niveau final devient `-prev`).
5. **Table 4B/5B standard (FDDI / Fast Ethernet 100BASE-TX)** :

| 4B | 5B | 4B | 5B | 4B | 5B | 4B | 5B |
|---|---|---|---|---|---|---|---|
| `0000` | `11110` | `0100` | `01010` | `1000` | `10010` | `1100` | `11010` |
| `0001` | `01001` | `0101` | `01011` | `1001` | `10011` | `1101` | `11011` |
| `0010` | `10100` | `0110` | `01110` | `1010` | `10110` | `1110` | `11100` |
| `0011` | `10101` | `0111` | `01111` | `1011` | `10111` | `1111` | `11101` |

---

## Exercice 02 — Couche Liaison : Framing & Controle d'Erreurs (20 pts)

| | |
|---|---|
| **Dossier de rendu** | `ex02/` |
| **Fichier a rendre** | `ex02/liaison.py` |
| **Reference cours** | `Cours3_erreurs` (VRC/LRC, CRC), `cours2.pdf` (Checksum Internet, CRC) |

### Signatures attendues

```python
def hdlc_bit_stuff(bits: str) -> str: ...
def hdlc_bit_destuff(bits: str) -> str: ...
def parity2d_encode(matrix: list[list[int]]) -> list[list[int]]: ...
def parity2d_correct(matrix: list[list[int]]) -> tuple[list[list[int]], tuple[int, int] | None]: ...
def internet_checksum(data: bytes) -> int: ...
def verify_internet_checksum(data: bytes, checksum: int) -> bool: ...
def crc_encode(bits: str, generator: str) -> str: ...
def crc_check(frame: str, generator: str) -> bool: ...
```

### Conventions explicites

1. **Bit-stuffing HDLC** : apres chaque suite de cinq `'1'` consecutifs, inserer un `'0'`. Au destuffing, retirer le `'0'` suivant cinq `'1'` consecutifs ; lever `ValueError` si un sixieme `'1'` consecutif apparait.
2. **Parite 2D (VRC / LRC paire)** :
   - `parity2d_encode` prend une matrice $a \times b$ et retourne une matrice $(a+1) \times (b+1)$ dont chaque ligne et chaque colonne a un nombre **pair** de `1` (sans modifier l'entree).
   - `parity2d_correct` prend une matrice $(a+1) \times (b+1)$ :
     - 0 ligne et 0 colonne en erreur $\rightarrow$ `(donnees_a_x_b, None)`.
     - exactement 1 ligne `r` et 1 colonne `c` en erreur $\rightarrow$ corriger `(r, c)` et retourner `(donnees_a_x_b, (r, c))`.
     - tout autre cas d'erreur $\rightarrow$ lever `ValueError`.
3. **Checksum Internet 16 bits (RFC 1071)** :
   - Si `len(data)` est impair, ajouter un octet `0x00` a la fin.
   - Additionner les mots de 16 bits big-endian ; tant que `total > 0xFFFF`, replier les retenues (`total = (total & 0xFFFF) + (total >> 16)`).
   - Retourner le complement a 1 sur 16 bits : `(~total) & 0xFFFF`.
4. **CRC sur chaines binaires** : `crc_encode(bits, generator)` calcule le reste $R$ sur $r = \text{len(generator)} - 1$ bits (division dans $\mathbb{F}_2[X]$ de `bits + '0' * r` par `generator`) et retourne `bits + R`.

---

## Exercice 03 — Couche MAC : ALOHA & CSMA/CD (20 pts)

| | |
|---|---|
| **Dossier de rendu** | `ex03/` |
| **Fichier a rendre** | `ex03/mac_layer.py` |
| **Reference cours** | `L2_MAC2021` (ALOHA, Slotted ALOHA, CSMA/CD, Backoff BEB) |

### Signatures attendues

```python
def pure_aloha_throughput(g: float) -> float: ...
def slotted_aloha_throughput(g: float) -> float: ...
def csma_cd_min_frame_bits(distance_m: float, speed_mps: float, bitrate_bps: float) -> float: ...
def csma_cd_efficiency(t_prop: float, t_trans: float) -> float: ...
def beb_window(collisions: int) -> tuple[int, int] | None: ...
```

### Formules & conventions explicites

- **ALOHA pur** : $S = G \cdot e^{-2G}$ (maximum $1/(2e) \approx 18{,}4\%$ pour $G = 0{,}5$).
- **Slotted ALOHA** : $S = G \cdot e^{-G}$ (maximum $1/e \approx 36{,}8\%$ pour $G = 1$).
- **Taille minimale de trame CSMA/CD** : $L_{\min} = 2 \cdot \tau \cdot D = 2 \cdot (d / v) \cdot D$ bits.
- **Efficacite du canal CSMA/CD** : avec $a = T_{\text{prop}} / T_{\text{trans}}$,
  $$\eta = \frac{1}{1 + 5a}$$
- **Binary Exponential Backoff (BEB, IEEE 802.3 / cours MAC)** :
  - Pour $1 \le n \le 15$ collisions : $k = \min(n, 10)$, fenetre de tirage `(0, 2**k - 1)`.
  - Pour $n \ge 16$ collisions : abandon de la transmission, retourner `None`.
  - Pour $n < 1$ : lever `ValueError`.

---

## Exercice 04 — Trames Ethernet & Sous-reseaux IPv4/CIDR (20 pts)

| | |
|---|---|
| **Dossier de rendu** | `ex04/` |
| **Fichier a rendre** | `ex04/ethernet_ip.py` |
| **Reference cours** | `cours2.pdf`, `cours3.pdf`, `td3`, `td4` (`corrige_td_ip`) |

### Signatures attendues

```python
def parse_mac(mac: str) -> bytes: ...
def classify_mac(mac: str) -> str: ...
def build_ethernet_frame(dst_mac: str, src_mac: str, ethertype: int, payload: bytes) -> bytes: ...
def ip_to_int(ip: str) -> int: ...
def int_to_ip(value: int) -> str: ...
def cidr_info(cidr: str) -> dict: ...
def same_subnet(ip1: str, ip2: str, prefix: int) -> bool: ...
def vlsm_allocate(base_cidr: str, host_counts: list[int]) -> list[str]: ...
```

### Conventions explicites

1. **Adresses MAC** : accepter les separateurs `:` ou `-` (insensible a la casse), exactement 6 octets hexadecimaux de 2 chiffres.
   - `classify_mac` : `"broadcast"` pour `ff:ff:ff:ff:ff:ff`, `"multicast"` si le bit de poids faible du premier octet vaut `1` (et non broadcast), `"unicast"` sinon.
2. **Trame Ethernet II** (`build_ethernet_frame`, sans FCS) :
   - Ordre reel : `MAC_dst (6 o) | MAC_src (6 o) | EtherType (2 o big-endian) | payload (46..1500 o)`.
   - Si `len(payload) < 46`, padder a droite avec `b"\x00"` jusqu'a 46 octets (trame minimale 60 octets hors FCS). Lever `ValueError` si `len(payload) > 1500` ou `ethertype` hors `[0, 0xFFFF]`.
3. **IPv4 / CIDR (sans `ipaddress`)** :
   - `cidr_info("192.168.10.77/26")` retourne :
     ```python
     {
         "network": "192.168.10.64",
         "broadcast": "192.168.10.127",
         "netmask": "255.255.255.192",
         "first_host": "192.168.10.65",
         "last_host": "192.168.10.126",
         "num_hosts": 62,
         "prefix": 26,
     }
     ```
   - Pour `/31` et `/32`, `first_host` et `last_host` valent `None`, et `num_hosts` vaut `0`.
   - *Exemples du TD4* : `85.170.85.171/20` $\rightarrow$ reseau `85.170.80.0` ; `170.85.170.85` et `170.85.171.85` sont dans le meme `/23` mais pas le meme `/24`.
4. **VLSM (`vlsm_allocate(base_cidr, host_counts)`)** :
   - Trier les besoins du plus grand au plus petit (tri stable en cas d'egalite), calculer pour chaque besoin $h > 0$ la plus petite puissance de 2 superieure ou egale a $h + 2$ (au moins 4 adresses, soit `/30`), allouer sequentiellement depuis l'adresse reseau de `base_cidr` en respectant l'alignement binaire, et retourner la liste des chaines CIDR dans **l'ordre d'origine** de `host_counts`.
   - Lever `ValueError` si un besoin est $\le 0$ ou si le bloc `base_cidr` ne suffit pas.

---

## Exercice 05 (BONUS) — Simulateur de Switch Ethernet & Table CAM (25 pts)

| | |
|---|---|
| **Dossier de rendu** | `ex05/` |
| **Fichier a rendre** | `ex05/switch_sim.py` |
| **Reference cours** | `cours2.pdf` (Commutateur Ethernet, apprentissage MAC, table CAM) |

### Classe attendue

```python
class EthernetSwitch:
    def __init__(self, ports: list[int], ttl: float = 300.0) -> None: ...
    def purge_expired(self, now: float) -> list[str]: ...
    def get_cam_table(self, now: float | None = None) -> dict[str, int]: ...
    def process_frame(self, ingress_port: int, src_mac: str, dst_mac: str, now: float) -> tuple[str, list[int]]: ...
```

### Regles de fonctionnement

1. **Normalisation** : les adresses MAC sont normalisees en minuscules (`aa:bb:cc:dd:ee:ff`). Lever `ValueError` si `ingress_port` n'est pas dans les ports du switch ou si une adresse MAC est invalide.
2. **Vieillissement (Aging)** : une entree CAM expire lorsque `now - last_seen > ttl` (strictement superieur a `ttl`).
3. **Apprentissage** : a chaque trame, apres purge des entrees expirees a `now`, enregistrer ou rafraichir `src_mac -> (ingress_port, now)` **uniquement si `src_mac` est unicast** (jamais d'apprentissage pour broadcast ou multicast).
4. **Decision de commutation** :
   - Si `dst_mac` est **broadcast** ou **multicast** $\rightarrow$ `("flood", sorted(p for p in ports if p != ingress_port))`.
   - Si `dst_mac` est dans la table CAM sur le **meme port** que `ingress_port` $\rightarrow$ `("filter", [])`.
   - Si `dst_mac` est dans la table CAM sur un autre port `p` $\rightarrow$ `("forward", [p])`.
   - Si `dst_mac` est **inconnue** $\rightarrow$ `("flood", sorted(p for p in ports if p != ingress_port))`.
