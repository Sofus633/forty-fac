# Rush 00 — Anglais Scientifique & Oral L2

```
+-------------------------------------------------------------------+
|  42-L2-INFO  ::  BONUS RUSH 00  ::  ANGLAIS SCIENTIFIQUE (S3)     |
|  Course ref : fac_cmtm/fiches-revision/anglais                    |
|               fac_cmtm/fiches-revision/rattrapage/src/ang.html    |
|  Language   : Python 3 (stdlib only)                              |
|  XP         : 600 XP  |  Mandatory: 100 pts  |  Bonus: +25 pts    |
+-------------------------------------------------------------------+
```

> *"The limits of my language mean the limits of my world."* — Ludwig Wittgenstein  
> *(And in L2 Info UPEC, English is 3 ECTS: Oral 33%, Listening 33%, Essay 33%!)*

---

## General Rules

1. Write **pure Python 3** using only the Python standard library.
2. **Do not rename** any files, functions, or dictionary keys specified below.
3. Starter files contain `"TODO"` sentinels or `raise NotImplementedError("TODO")`. Replace them with your own implementation.
4. Run `make test` (or `make ex00`, `make ex01`, `make ex02`) to check syntax and run the Moulinette grader when available.
5. **Mandatory part**: `ex00` (50 pts) + `ex01` (50 pts) = **100 pts**.
6. **Bonus part**: `ex02` (+25 pts). Evaluated only if you attempt it.

---

## Exercise 00 — Scientific Vocabulary, False Friends & Academic Connectors (`50 pts`)

- **Turn-in directory**: `ex00/`
- **Files to turn in**: `ex00/vocab_drill.py`
- **Course grounding**: *Peptides & FDA*, *Light Pollution* (pp. 17–25, Rjukan, Reflect Orbital), *Phrasal Verbs* (p. 22), *Grammar in Context*, and *Oral Linking Words* (`fiche.html`).

### Objective

Implement four drill functions in `ex00/vocab_drill.py`:

#### 1. `fix_false_friends() -> dict[str, str]`
Return a dictionary mapping each French-English trap key to the **exact English word** (lowercase):

| Key | French meaning you want to express | Hint / Trap to avoid |
|---|---|---|
| `"actuellement"` | *actuellement / en ce moment* | Not *actually*! |
| `"en_fait"` | *en fait / en réalité* | The real meaning of *actually* |
| `"finalement"` | *finalement / à terme* | Not *finally* only — think of the false friend of *éventuellement* |
| `"eventuellement"` | *éventuellement / peut-être* | Not *eventually*! |
| `"librairie"` | *librairie (magasin de livres)* | Not *library*! (`bookshop` or `bookstore`) |
| `"bibliotheque"` | *bibliothèque* | Where you borrow books |
| `"donnee_singulier"` | *une donnée (singulier latin)* | Plural is *data* |
| `"raisonnable"` | *raisonnable / sensé* | Not *sensitive*! |

#### 2. `match_course_vocab() -> dict[str, str]`
Match each course term (from `ang.html`: *Light Pollution* & *Phrasal Verbs p. 22*) to its exact synonym from this **Word Bank**:

> **Word Bank**:  
> `"hindering"`, `"detrimentally"`, `"to reduce the effects"`, `"to disrupt"`, `"cause"`, `"perform"`, `"invent"`, `"eradicate"`, `"be depleted"`, `"a warning story"`

Keys to map:
- `"impairing"`
- `"adversely"`
- `"to_mitigate_the_impact"`
- `"to_interfere_with"`
- `"bring_about"` *(Watch out! `bring about` ≠ `bring out`)*
- `"carry_out"`
- `"come_up_with"`
- `"wipe_out"`
- `"run_out"`
- `"a_cautionary_tale"`

#### 3. `pick_connectors() -> dict[str, str]`
Choose the exact academic connector or time preposition from `fiche.html` and `ang.html`:

| Key | Sentence to complete | Choices |
|---|---|---|
| `"contrast_concession"` | *LEDs are cheaper; ___, they worsen light pollution.* | `however` / `moreover` / `therefore` |
| `"addition"` | *Peptides are unproven; ___, they may cause side effects.* | `however` / `moreover` / `whereas` |
| `"consequence"` | *Kelsey saw insufficient safety data; ___, she refused approval.* | `however` / `therefore` / `whereas` |
| `"direct_comparison"` | *Light pollution rose globally, ___ it fell in 16 war-torn countries.* | `therefore` / `moreover` / `whereas` |
| `"purpose_infinitive"` | *Mirrors were installed ___ reflect sunlight onto Rjukan's square.* | `in order to` / `so as to` / `so that` |
| `"time_starting_point"` | *Light pollution has increased ___ 2012.* | `since` / `for` / `during` / `while` |
| `"time_duration"` | *The patient was monitored ___ three weeks.* | `since` / `for` / `during` / `while` |
| `"time_noun_period"` | *Sky brightness dropped in Syria ___ the war.* | `since` / `for` / `during` / `while` |
| `"time_clause"` | *The doctor took notes ___ the video was playing.* | `since` / `for` / `during` / `while` |

#### 4. `grammar_drills() -> dict[str, str]`
Complete these 4 grammar items directly from `ang.html` (*Voix passive* & *Present perfect vs. Past simple*):

- `"passive_trials"`: Rewrite in the passive voice: *"Researchers carried out human trials."* (agent `"by researchers"` is optional).
- `"passive_drug"`: Rewrite in the passive voice: *"The FDA did not approve the drug."* (agent `"by the FDA"` is optional).
- `"tense_since_2012"`: Conjugate `(increase)` in: *"Light pollution ___ since 2012."* (return the verb phrase only).
- `"tense_in_2010"`: Conjugate `(commission)` in: *"The management ___ an audit in 2010."* (return the verb phrase only).

---

## Exercise 01 — Scientific Abstract & Data Description Analyzer (`50 pts`)

- **Turn-in directory**: `ex01/`
- **Files to turn in**: `ex01/abstract_builder.py`

### Objective

Build a small scientific-English NLP & data-reporting toolkit with three functions:

#### 1. `classify_imrad(sentence: str) -> str`
Classify a scientific abstract sentence into exactly one of the 5 **IMRaD** sections:
- `"Background"` — context, historical trends, known problems (e.g., *over the past decade*, *in recent years*, *is known to*, *has become a major threat*, *craze*, *pollutant*).
- `"Objective"` — research goal/purpose (e.g., *the aim of*, *this study aims*, *we investigate*, *the objective*, *in order to examine*, *the issue at stake*, *seeks to*).
- `"Methodology"` — experimental/analytical procedure, passive voice methods (e.g., *were carried out*, *was conducted*, *were measured*, *we analyzed*, *we collected*, *using satellite*, *participants were*, *human trials were*).
- `"Results"` — empirical findings, measurements, numbers/percentages (e.g., *results show*, *findings indicate*, *increased by*, *decreased by*, *rose by*, *dropped by*, *we observed*, *data revealed*, *turned out to*, `%`).
- `"Conclusion"` — synthesis, implications, warnings, recommendations (e.g., *to sum up*, *in conclusion*, *therefore*, *these findings suggest*, *the bottom line*, *highlights the importance*, *we recommend*, *a cautionary tale*, *should be emphasized*).

#### 2. `analyze_trend(values: list[float]) -> dict[str, str]`
Analyze a numeric time series (`len(values) >= 2`; raise `ValueError` if fewer than 2 values) and return:
```python
{"direction": "...", "intensity": "..."}
```

Exact rules:
- Let `span = max(values) - min(values)`, `base = max(abs(values[0]), 1.0)`, `net = values[-1] - values[0]`, `rel = abs(net) / base`, and `deltas = [values[i + 1] - values[i] for i in range(len(values) - 1)]`.
- **`direction`**:
  - `"plateau"` if `span <= 0.02 * base` (overall variation ≤ 2%).
  - `"fluctuate"` if not a plateau and there is at least one positive step (`d > 0`) AND at least one negative step (`d < 0`).
  - `"increase"` if not a plateau and all steps `>= 0` (with `net > 0`).
  - `"decrease"` if not a plateau and all steps `<= 0` (with `net < 0`).
- **`intensity`**:
  - If `direction == "plateau"`: `"steady"`.
  - If `direction == "fluctuate"`: `"sharp"` if `span / base >= 0.20` else `"moderate"`.
  - If `direction in ("increase", "decrease")`: `"sharp"` if `rel >= 0.20` else `"gradual"`.

#### 3. `describe_trend(metric: str, values: list[float], start_year: int, end_year: int) -> str`
Format a clear, grammatically correct scientific English sentence describing the series from `start_year` to `end_year`.
- Must start with a capital letter and end with `"."`.
- Must include `metric`, `str(start_year)`, and `str(end_year)`.
- Must include the English direction & intensity words from `analyze_trend(values)`:
  - `increase` / `decrease`: include both intensity (`gradual` or `sharp`) and direction (`increase` or `decrease`), plus the start and end values (e.g. *"Between 2012 and 2016, light pollution showed a gradual increase from 100.0 to 109.1."*).
  - `fluctuate`: include `"fluctuate"` / `"fluctuated"` (and `"sharply"` or `"moderately"` / `"sharp"` or `"moderate"`), plus min and max values.
  - `plateau`: include `"plateau"` or `"steady"` (preferably both, e.g., *"remained steady at a plateau"*).

---

## Exercise 02 — BONUS: Oral Presentation Pitch Validator (`+25 pts`)

- **Turn-in directory**: `ex02/`
- **Files to turn in**: `ex02/oral_pitch.py`
- **Course grounding**: `fiche.html` — *Oral d'anglais L2 (Mme Odasso), Brochure L2 pp. 28–33*.

### Objective

Prepare for the L2 Zoom oral presentation (2–3 min per person on a scientific video of your choice — **forbidden**: the "space" videos from p. 28!).

#### 1. `build_oral_pitch() -> dict[str, object]`
Return your own structured scientific oral presentation outline as a dictionary with **all 8 keys**:
- `"title"` (`str`): Title of your chosen scientific video/topic.
- `"source"` (`str`): Channel or media source (e.g., *Kurzgesagt*, *Veritasium*, *TED-Ed*, *SciShow*, *Nature Video*, *BBC News*).
- `"hook"` (`str`): Opening greeting & hook (e.g., *"Thank you for coming today. Did you know that...?"*).
- `"problem"` (`str`): Aim of the talk & issue at stake (e.g., *"The aim of my presentation is to..."*).
- `"method"` (`str`): Core explanation / methodology / technical vocabulary defined clearly.
- `"key_finding"` (`str`): Main takeaway data or insight (include an academic connector such as `however`, `moreover`, `therefore`, `whereas`, or `in order to`).
- `"takeaway"` (`str`): Conclusion & Q&A invitation (e.g., *"To sum up, the bottom line is... Thank you for listening. Do you have any questions?"*).
- `"signposting"` (`list[str]`): At least **3** authentic signposting transition sentences from `fiche.html` pp. 31–33.

#### 2. `validate_pitch(pitch: dict[str, object]) -> dict[str, object]`
Validate **any** pitch dictionary and return:
```python
{
    "valid": bool,       # True iff errors is empty
    "word_count": int,   # Total word count of hook, problem, method, key_finding, takeaway, signposting
    "errors": list[str], # Human-readable list of issues found
}
```

Validation rules:
1. All 8 required keys must exist and be non-empty (`signposting` must be a `list` of at least 3 non-empty strings).
2. `word_count` must be between **80** and **450** words inclusive.
3. The pitch text must contain at least **2** signposting phrases from `fiche.html` (e.g., `"did you know"`, `"have you ever heard"`, `"the aim of"`, `"the issue at stake"`, `"first,"`, `"which brings us to"`, `"turn our attention to"`, `"move on to"`, `"it should be emphasized"`, `"draw your attention to"`, `"to sum up"`, `"the bottom line"`, `"any questions"`).
4. The pitch text must contain at least **1** academic connector (`"however"`, `"moreover"`, `"therefore"`, `"whereas"`, `"in order to"`, `"so as to"`, `"so that"`).
5. **No informal contractions** in the formal script: reject `"don't"`, `"can't"`, `"won't"`, `"isn't"`, `"aren't"`, `"it's"`, `"that's"`, `"i'm"`, `"we'll"`, `"gonna"`, `"wanna"`, `"kinda"`.
6. **No Frenchisms / common French-speaker errors**: reject `"informations"`, `"evidences"`, `"equipments"`, `"make a research"`, `"to resume"`, `"cependant"`, `"donc"`, `"par exemple"`.
7. **No forbidden p.28 space video**: reject if `title` or `source` references `"p.28"` or `"page 28"` with `"space"`.

---

## Grading Summary

| Exercise | File | Points | Type |
|---|---|---:|---|
| `ex00` | `ex00/vocab_drill.py` | 50 | Mandatory |
| `ex01` | `ex01/abstract_builder.py` | 50 | Mandatory |
| `ex02` | `ex02/oral_pitch.py` | +25 | Bonus |
| **Total** | | **100 (+25)** | |

Good luck — *and remember: do not read your notes during the Zoom oral!*
