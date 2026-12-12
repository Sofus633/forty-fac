# Ring 04 — Reseaux (Couches Basses, IP, Routage & Transport) (`ring04_reseaux`)

> *« De la couche physique et du codage en ligne jusqu'au routage IP, a la fragmentation UDP/TCP et au serveur web HTTP sans etat. »*

---

## Informations generales

| Champ | Valeur |
|---|---|
| **Module** | `ring04_reseaux` |
| **Anneau** | Ring 04 |
| **Cours associe** | L2 Informatique UPEC — Reseaux (`fac_cmtm/eprel-cours/Reseaux L2` & `L2 Reseaux Couches Basses`, `Cours2`, `Cours3_erreurs`, `L2_MAC2021`, `cours2`–`cours4`, `td4`–`td8`, `td_transport_udp`) |
| **Langage** | Python 3 (bibliotheque standard uniquement) |
| **Bareme** | 100 pts obligatoires (`ex00`..`ex04` = 20 pts chacun) + 25 pts bonus (`ex05`) |
| **XP** | 1200 XP |
| **Prerequis** | `ring03_ccc` |

### Regles de la Moulinette

- Seule la **bibliotheque standard Python 3** est autorisee.
- **Imports strictement interdits** (statut `FORBIDDEN`) :
  `ipaddress`, `scapy`, `netaddr`, `zlib`, `binascii`.
  En particulier, dans `ex03`, vous devez manipuler les adresses IPv4 et masques CIDR **par operations binaires** (`&`, `|`, `~`, `<<`, `>>`), sans `ipaddress`.
- Ne modifiez ni les noms de fichiers ni les signatures des fonctions.
- Chaque exercice est evalue dans un sous-processus isole (timeout : 10 s).

---

## Exercice 00 — Couche Physique : Nyquist, Shannon, Bauds & Latences (20 pts)

| | |
|---|---|
| **Dossier de rendu** | `ex00/` |
| **Fichier a rendre** | `ex00/physique.py` |
| **Reference cours** | `Cours2.pdf`, `TD1_L2_2020.pdf`, `TD2_L2_2020.pdf` (Ex. 2-5) |

### Signatures attendues

```python
def db_to_linear(snr_db: float) -> float: ...
def linear_to_db(snr_linear: float) -> float: ...
def nyquist_bitrate(bandwidth_hz: float, levels: int) -> float: ...
def shannon_capacity(bandwidth_hz: float, snr_db: float) -> float: ...
def modulation_rate(bitrate_bps: float, levels: int) -> float: ...
def bitrate_from_bauds(bauds: float, levels: int) -> float: ...
def transmission_time(frame_bits: int, bitrate_bps: float) -> float: ...
def propagation_time(distance_m: float, speed_mps: float) -> float: ...
def total_delivery_time(frame_bits: int, bitrate_bps: float, distance_m: float, speed_mps: float) -> float: ...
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
- **Rapidite de modulation (bauds) & debit binaire** (`TD2_L2_2020.pdf` Ex. 2-5) :
  $$R = \frac{D}{\log_2(V)} \quad [\text{bauds}], \qquad D = R \cdot \log_2(V) \quad [\text{bit/s}]$$
  *Exemple du TD2 Ex. 5* : $R = 1200\text{ bauds}, V = 16 \Rightarrow D = 4800\text{ bit/s}$.
- **Temps de transmission** : $T_{\text{trans}} = L / D$ (s) ; **Temps de propagation** : $T_{\text{prop}} = d / v$ (s) ; **Temps total** : $T_{\text{trans}} + T_{\text{prop}}$.

---

## Exercice 01 — Codage en Ligne (20 pts)

| | |
|---|---|
| **Dossier de rendu** | `ex01/` |
| **Fichier a rendre** | `ex01/codage_ligne.py` |
| **Reference cours** | `Cours2.pdf` (pp. 28-34 : NRZ, RZ, NRZI, Miller, Manchester, Manchester diff.), `TD3_L2_2020.pdf` |

### Signatures attendues

```python
def nrz_encode(bits: str) -> list[int]: ...
def nrz_decode(signal: list[int]) -> str: ...
def rz_encode(bits: str) -> list[int]: ...
def rz_decode(signal: list[int]) -> str: ...
def nrzi_encode(bits: str, init_level: int = -1) -> list[int]: ...
def nrzi_decode(signal: list[int], init_level: int = -1) -> str: ...
def manchester_encode(bits: str) -> list[int]: ...
def manchester_decode(signal: list[int]) -> str: ...
def diff_manchester_encode(bits: str, init_level: int = -1) -> list[int]: ...
def diff_manchester_decode(signal: list[int], init_level: int = -1) -> str: ...
def miller_encode(bits: str, init_level: int = 1) -> list[int]: ...
def miller_decode(signal: list[int], init_level: int = 1) -> str: ...
```

### Conventions explicites

Les niveaux de signal sont representes par des entiers `+1`, `0` (pour RZ uniquement) et `-1`.

1. **NRZ polaire** : `'1'` $\mapsto$ `+1`, `'0'` $\mapsto$ `-1`.
2. **RZ (Return to Zero, `Cours2.pdf` p. 30)** (2 echantillons par bit) :
   - `'1'` $\mapsto$ `[+1, 0]` ;
   - `'0'` $\mapsto$ `[-1, 0]`.
3. **NRZI** (niveau initial `init_level`, defaut `-1`) :
   - `'1'` $\mapsto$ inversion du niveau courant (`level = -level`) ;
   - `'0'` $\mapsto$ maintien du niveau courant.
4. **Manchester (convention IEEE 802.3, `Cours2.pdf` p. 33)** (2 echantillons par bit) :
   - `'0'` $\mapsto$ `[+1, -1]` (front descendant) ;
   - `'1'` $\mapsto$ `[-1, +1]` (front montant).
5. **Manchester differentiel (`Cours2.pdf` p. 34)** (2 echantillons par bit, niveau precedent initial `init_level`, defaut `-1`) :
   - Transition systematique au milieu de chaque periode bit.
   - `'0'` $\mapsto$ **transition** au debut de la periode : `[-prev, prev]` (niveau final `prev`).
   - `'1'` $\mapsto$ **pas de transition** au debut de la periode : `[prev, -prev]` (niveau final `-prev`).
6. **Code de Miller (`Cours2.pdf` p. 32)** (2 echantillons par bit, niveau initial `init_level`, defaut `+1`) :
   - `'1'` : **pas de transition** au debut de la periode, **transition au milieu** : `[prev, -prev]` (puis `prev = -prev`).
   - `'0'` : **pas de transition au milieu** ; **transition au debut** uniquement si le bit precedent etait aussi `'0'` (`if prev_bit == '0': prev = -prev`), puis `[prev, prev]`.
   - *Exemple* (`init_level=1`) : `"1001"` $\mapsto$ `[1, -1, -1, -1, 1, 1, 1, -1]`.

---

## Exercice 02 — Controle d'Erreurs (Parite 2D, CRC) & CSMA/CD Backoff (20 pts)

| | |
|---|---|
| **Dossier de rendu** | `ex02/` |
| **Fichier a rendre** | `ex02/liaison.py` |
| **Reference cours** | `Cours3_erreurs.pdf`, `TD4_L2_2020Final.pdf`, `L2_MAC2021.pdf` |

### Signatures attendues

```python
def parity2d_encode(matrix: list[list[int]]) -> list[list[int]]: ...
def parity2d_correct(matrix: list[list[int]]) -> tuple[list[list[int]], tuple[int, int] | None]: ...
def crc_encode(bits: str, generator: str) -> str: ...
def crc_check(frame: str, generator: str) -> bool: ...
def beb_window(collisions: int) -> int | None: ...
```

### Conventions explicites

1. **Parite 2D (VRC / LRC paire)** :
   - `parity2d_encode` prend une matrice $a \times b$ et retourne une matrice $(a+1) \times (b+1)$ dont chaque ligne et chaque colonne a un nombre **pair** de `1` (sans modifier l'entree).
   - `parity2d_correct` prend une matrice $(a+1) \times (b+1)$ :
     - 0 ligne et 0 colonne en erreur $\rightarrow$ `(donnees_a_x_b, None)`.
     - exactement 1 ligne `r` et 1 colonne `c` en erreur $\rightarrow$ corriger `(r, c)` et retourner `(donnees_a_x_b, (r, c))`.
     - tout autre cas d'erreur $\rightarrow$ lever `ValueError`.
2. **CRC sur chaines binaires** : `crc_encode(bits, generator)` calcule le reste $R$ sur $r = \text{len(generator)} - 1$ bits (division dans $\mathbb{F}_2[X]$ de `bits + '0' * r` par `generator`) et retourne `bits + R`.
3. **Binary Exponential Backoff CSMA/CD (`beb_window`, `L2_MAC2021.pdf`)** :
   - Pour $1 \le n \le 15$ collisions : $k = \min(n, 10)$, retourne la borne superieure $2^k - 1$ (entier) de l'intervalle de tirage $[0, 2^k - 1]$.
   - Pour $n \ge 16$ collisions : abandon de la transmission, retourner `None`.
   - Pour $n \le 0$ : lever `ValueError`.

---

## Exercice 03 — IPv4/CIDR, Tables de Routage & Vecteur de Distance (20 pts)

| | |
|---|---|
| **Dossier de rendu** | `ex03/` |
| **Fichier a rendre** | `ex03/routage.py` |
| **Reference cours** | `cours3.pdf`, `td4.pdf`, `corrige_td_ip 1.pdf`, `td5.pdf`, `corrige_td5.pdf` |

### Signatures attendues

```python
def ip_to_int(ip: str) -> int: ...
def int_to_ip(value: int) -> str: ...
def cidr_info(cidr: str) -> dict: ...
def same_subnet(ip1: str, ip2: str, prefix: int) -> bool: ...
def route_lookup(ip: str, table: list[tuple[str, str, str]]) -> tuple[str, str] | None: ...
def distance_vector(graph: dict[str, dict[str, int]]) -> dict[str, dict[str, tuple[int, str | None]]]: ...
```

### Conventions explicites

1. **IPv4 / CIDR (sans `ipaddress`)** :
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
2. **Table de routage (`route_lookup`)** :
   - Chaque entree de `table` est `(cidr_or_star, next_hop, iface)`.
   - `"*"` et `"0.0.0.0/0"` representent la route par defaut (longueur de prefixe `0`).
   - Applique la regle du **plus long prefixe (Longest Prefix Match)** et retourne `(next_hop, iface)`, ou `None` si aucune route ne correspond.
3. **Vecteur de distance (`distance_vector`, `td5.pdf` & `corrige_td5.pdf`)** :
   - `graph` est un dictionnaire `{routeur: {voisin: cout}}` des liens directs (couts strictement positifs).
   - Iterer l'equation de Bellman-Ford $d_x(y) = \min_w (c(x, w) + d_w(y))$ jusqu'au **point fixe**.
   - Retourner `{routeur: {dest: (cout, next_hop)}}` avec `(0, None)` pour `dest == routeur`. En cas d'egalite de cout, preferer le voisin lexicographiquement minimal.
   - *Exemple du TD5 (routeurs A-E)* : `d_A(E) = (6, 'C')`, `d_B(E) = (3, 'D')`, `d_E(A) = (6, 'D')`.

---

## Exercice 04 — Ethernet, Fragmentation IPv4, UDP & TCP (20 pts)

| | |
|---|---|
| **Dossier de rendu** | `ex04/` |
| **Fichier a rendre** | `ex04/transport_frag.py` |
| **Reference cours** | `cours2.pdf`, `cours3.pdf`, `cours4.pdf`, `td7.pdf` (Q2, Q5), `td_transport_udp.pdf` & `td_transport_udp_corrige.pdf` |

### Signatures attendues

```python
def parse_mac(mac: str) -> bytes: ...
def is_broadcast_mac(mac: str) -> bool: ...
def build_ethernet_frame(dst_mac: str, src_mac: str, ethertype: int, payload: bytes) -> bytes: ...
def build_udp_header(src_port: int, dst_port: int, payload_len: int) -> dict[str, int]: ...
def ipv4_fragment(payload_len: int, mtu: int = 1500, ip_header_len: int = 20) -> list[dict[str, int]]: ...
def tcp_segment_plan(data_len: int, mss: int = 1460, client_isn: int = 10000, server_isn: int = 3030) -> dict: ...
```

### Conventions explicites

1. **Adresses MAC & Trame Ethernet II** :
   - `parse_mac` accepte `:` ou `-` (insensible a la casse), exactement 6 octets hexadecimaux de 2 chiffres.
   - `is_broadcast_mac` retourne `True` pour `ff:ff:ff:ff:ff:ff` (apres validation du format MAC).
   - `build_ethernet_frame` : `MAC_dst (6 o) | MAC_src (6 o) | EtherType (2 o big-endian) | payload (46..1500 o)`, padding a droite par `0x00` si `len(payload) < 46`. Lever `ValueError` si `len(payload) > 1500` ou `ethertype` hors `[0, 0xFFFF]`.
2. **En-tete UDP (`build_udp_header`)** :
   - Retourne `{"src_port": src_port, "dst_port": dst_port, "length": 8 + payload_len, "header_len": 8}`.
   - Lever `ValueError` si un port est hors `[0, 65535]` ou `payload_len` hors `[0, 65527]`.
3. **Fragmentation IPv4 (`ipv4_fragment`, `td_transport_udp.pdf`)** :
   - Taille maximale de donnees par fragment (multiple de 8 octets) : `max_data = ((mtu - ip_header_len) // 8) * 8`.
   - Chaque fragment est `{"offset_units": offset_bytes // 8, "mf": 1 ou 0, "data_len": n, "total_len": ip_header_len + n}`.
   - *Exemple du TD UDP* : 2000 octets de donnees + 8 octets d'en-tete UDP = `payload_len=2008` avec `mtu=1500`, `ip_header_len=20` :
     - Fragment 1 : `{"offset_units": 0, "mf": 1, "data_len": 1480, "total_len": 1500}`
     - Fragment 2 : `{"offset_units": 185, "mf": 0, "data_len": 528, "total_len": 548}`
   - Si `payload_len == 0`, retourne un unique fragment `{"offset_units": 0, "mf": 0, "data_len": 0, "total_len": ip_header_len}`.
4. **Planification TCP (`tcp_segment_plan`, `td7.pdf` Q2 & Q5)** :
   - Handshake 3-way : `syn = {"seq": client_isn}`, `syn_ack = {"seq": server_isn, "ack": client_isn + 1}`, `ack = {"seq": client_isn + 1, "ack": server_isn + 1}`.
   - Decoupe `data_len` en segments de taille maximale `mss` : liste de tuples `(seq, ack, length)` avec `ack = server_isn + 1` et `seq` partant de `client_isn + 1`.
   - `final_ack = client_isn + 1 + data_len`.

---

## Exercice 05 (BONUS) — Protocole HTTP/1.1 & Routeur URL Morpion sans etat (25 pts)

| | |
|---|---|
| **Dossier de rendu** | `ex05/` |
| **Fichier a rendre** | `ex05/http_morpion.py` |
| **Reference cours** | `td8.pdf` (Serveur Web HTTP/1.1, Q4-Q6 Morpion sans etat dans l'URL) |

### Signatures attendues

```python
def parse_http_request(raw: str) -> dict: ...
def build_http_response(status_code: int, reason: str, body: str, content_type: str = "text/html; charset=utf-8") -> str: ...
def parse_morpion_url(path: str) -> dict: ...
def render_morpion_html(state: dict) -> str: ...
```

### Specifications & conventions (TD8)

1. **`parse_http_request(raw)`** :
   - Decoupe sur `\r\n` (en s'arretant a la premiere ligne vide `\r\n\r\n` qui separe en-tetes et corps).
   - Premiere ligne : `METHOD PATH VERSION` (exactement 3 champs separes par un espace, `VERSION` commencant par `"HTTP/"`).
   - En-tetes suivants : `Nom: Valeur`, stockes avec les noms en **minuscules** et valeurs nettoyees (`.strip()`).
   - Retourne `{"method": ..., "path": ..., "version": ..., "headers": {...}}`. Lever `ValueError` sur requete mal formee.
2. **`build_http_response(status_code, reason, body, content_type=...)`** :
   - Construit une reponse HTTP/1.1 avec separateurs `\r\n`, `Content-Type`, `Content-Length` egal a **`len(body.encode("utf-8"))`** (en octets UTF-8, pas en caracteres !), ligne vide `\r\n\r\n`, puis `body`.
   - Lever `ValueError` si `status_code` hors `[100, 599]` ou `reason` vide.
3. **`parse_morpion_url(path)`** (`td8.pdf` Q6) :
   - Format attendu : `/morpion/<turn>/<c0>/<c1>/<c2>/<c3>/<c4>/<c5>/<c6>/<c7>/<c8>` (slash final optionnel).
   - `turn` doit valoir `"X"` ou `"O"` ; chaque case `c0..c8` doit valoir `"X"`, `"O"` ou `"_"`. Lever `ValueError` sinon.
   - Calcule l'etat de la partie (8 alignements gagnants) :
     - `{"turn": turn, "board": [c0..c8], "winner": "X"|"O"|None, "status": "win"|"draw"|"ongoing"}`.
4. **`render_morpion_html(state)`** :
   - Genere une page HTML minimale pour `state`.
   - Lorsque `state["status"] == "ongoing"`, chaque case vide (`"_"`) a l'indice `i` doit proposer un lien `<a href="/morpion/<next_turn>/...">` correspondant au coup du joueur courant en `i` (avec bascule du tour `"X" <-> "O"`).
