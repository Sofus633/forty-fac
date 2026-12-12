# Rush 00 — Anglais Scientifique & Oral L2

```
+-------------------------------------------------------------------+
|  42-L2-INFO  ::  BONUS RUSH 00  ::  ANGLAIS SCIENTIFIQUE (S3)     |
|  Course ref : fac_cmtm/fiches-revision/anglais                    |
|               fac_cmtm/fiches-revision/rattrapage/src/ang.html    |
|               Brochure L2 pp. 8-9, 21-25, 28-33 & Grille oral     |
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
4. Run `make test` (or `make ex00`, `make ex01`, `make ex02`) to check syntax and run the Moulinette grader.
5. **Mandatory part**: `ex00` (50 pts) + `ex01` (50 pts) = **100 pts**.
6. **Bonus part**: `ex02` (+25 pts). Evaluated only if you attempt it.

---

## Exercise 00 — Course Vocabulary, Phrasal Verbs, Connectors & Grammar (`50 pts`)

- **Turn-in directory**: `ex00/`
- **Files to turn in**: `ex00/vocab_drill.py`
- **Course grounding**: *Peptides & FDA*, *Light Pollution* (pp. 17–25, Rjukan, Reflect Orbital), *Phrasal Verbs* (p. 22), *Grammar in Context* (`ang.html` §4), *Oral Linking Words* (`fiche.html` §4), and *Already/Still/Yet & Despite/Although* (Brochure L2 pp. 8–9, 21 & 25).

### Objective

Implement four drill functions in `ex00/vocab_drill.py`:

#### 1. `match_course_vocab() -> dict[str, str]`
Match each course term (from `ang.html`: *Peptides*, *Light Pollution* & *Phrasal Verbs p. 22*) to its exact synonym from this **Word Bank**:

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

#### 2. `pick_connectors() -> dict[str, str]`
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

#### 3. `grammar_drills() -> dict[str, str]`
Complete these 4 grammar items directly from `ang.html` §4 (*Voix passive* & *Present perfect vs. Past simple*):

- `"passive_trials"`: Rewrite in the passive voice: *"Researchers carried out human trials."* (agent `"by researchers"` is optional).
- `"passive_drug"`: Rewrite in the passive voice: *"The FDA did not approve the drug."* (agent `"by the FDA"` is optional).
- `"tense_since_2012"`: Conjugate `(increase)` in: *"Light pollution ___ since 2012."* (return the verb phrase only).
- `"tense_in_2010"`: Conjugate `(commission)` in: *"The management ___ an audit in 2010."* (return the verb phrase only).

#### 4. `already_still_yet_and_contrast() -> dict[str, str]`
Complete these 6 real Brochure L2 grammar drills (pp. 8–9 & pp. 21/25):

| Key | Sentence to complete | Choices |
|---|---|---|
| `"ongoing_situation"` | *The manager has been here for a while. He is ___ waiting in the hall.* | `already` / `still` / `yet` |
| `"earlier_than_expected"` | *Is the meeting ___ finished? It was quick.* | `already` / `still` / `yet` |
| `"not_up_to_now"` | *I don't think our clients have arrived ___, but they should be here shortly.* | `already` / `still` / `yet` |
| `"contrast_plus_gerund"` | *___ being promoted, he will not get a higher salary.* | `despite` / `in spite of` / `although` / `even though` |
| `"contrast_plus_noun"` | *___ the promises, gerontologists fear it could do more harm than good.* | `despite` / `in spite of` / `although` / `even though` |
| `"contrast_plus_clause"` | *___ he was extremely intelligent, he had trouble explaining his ideas.* | `despite` / `in spite of` / `although` / `even though` |

---

## Exercise 01 — Countable/Uncountable, Double Comparatives & Units 1–2 Comprehension (`50 pts`)

- **Turn-in directory**: `ex01/`
- **Files to turn in**: `ex01/grammar_comprehension.py`
- **Course grounding**: Brochure L2 pp. 8–9 (*Countable & Uncountable nouns*), Brochure L2 pp. 21/25 & `fiche.html` §4 (*Double comparatives*), and `ang.html` §1–§4 (*Unit 1: Peptides & FDA*; *Unit 2: Light Pollution, Rjukan & Reflect Orbital*).

### Objective

Implement three functions in `ex01/grammar_comprehension.py`:

#### 1. `classify_countability(noun: str) -> str`
Classify a scientific noun from Brochure L2 p. 9 as `"countable"` or `"uncountable"` (case-insensitive, stripping leading/trailing whitespace).
- Raise `ValueError` if `noun` is empty or not in the in-scope vocabulary below.

| Category | In-scope nouns |
|---|---|
| `"uncountable"` | `information`, `evidence`, `research`, `equipment`, `advice`, `progress`, `data`, `science`, `pressure`, `work` |
| `"countable"` | `study`, `experiment`, `trial`, `device`, `species`, `drug`, `rate`, `account`, `peptide`, `mirror` |

> **Note (Brochure L2 p. 9)**: Never add `-s` to uncountable nouns (`*informations`, `*evidences`, `*equipments`, `*researches`, `*advices`). In modern scientific English as taught in Brochure L2 p. 9, `data` is treated as `"uncountable"`.

#### 2. `build_double_comparative(cause_adj: str, effect_adj: str) -> str`
Build a double comparative structure matching Brochure L2 pp. 21/25 & `fiche.html` §4:
```
"The <comp1>, the <comp2>"
```
Rules:
- Raise `ValueError` if either `cause_adj` or `effect_adj` is empty/whitespace.
- Handle **irregulars**:
  - `good` → `better`, `bad` → `worse`, `much` / `many` → `more`, `little` → `less`, `far` → `farther`
- Handle **short adjectives (`-er`)**:
  - Standard: `bright` → `brighter`, `high` → `higher`, `dark` → `darker`, `long` → `longer`, `cheap` → `cheaper`, `warm` → `warmer`, `fast` → `faster`, `low` → `lower`, `short` → `shorter`, `strong` → `stronger`
  - Ending in `-e`: `safe` → `safer`, `large` → `larger`, `close` → `closer`
  - Short CVC doubling: `hot` → `hotter`, `big` → `bigger`, `dim` → `dimmer`
  - Ending in consonant + `-y`: `easy` → `easier`, `heavy` → `heavier`, `early` → `earlier`
- Handle **long adjectives (`more <adj>`)**:
  - e.g. `intense` → `more intense`, `harmful` → `more harmful`, `efficient` → `more efficient`, `dangerous` → `more dangerous`, `effective` → `more effective`, `expensive` → `more expensive`, `brightly` → `more brightly`

Examples:
- `build_double_comparative("bright", "harmful")` → `"The brighter, the more harmful"`
- `build_double_comparative("much", "little")` → `"The more, the less"`
- `build_double_comparative("hot", "intense")` → `"The hotter, the more intense"`

#### 3. `units_comprehension() -> dict[str, str]`
Return a dictionary answering 8 comprehension & passive-voice items grounded directly in Unit 1 (*Peptides & FDA regulation*) and Unit 2 (*Light Pollution, Rjukan & Reflect Orbital*) from `ang.html`:

| Key | Question (from `ang.html`) | Expected format |
|---|---|---|
| `"peptides_definition"` | What are peptides chemically? | Exact English phrase (`ang.html` §2) |
| `"fda_pharmacologist"` | Which FDA pharmacologist refused to approve thalidomide in the early 1960s? | Full name |
| `"rejected_drug"` | Which drug did she refuse to approve in the United States? | Drug name |
| `"light_pollution_annual_growth"` | By what annual percentage did global light pollution increase between 2012 and 2016? | Percentage string (e.g. `"X.X%"`) |
| `"countries_with_decline"` | In how many countries did light pollution decrease (e.g. Yemen and Syria due to war)? | Number string |
| `"led_effect"` | True or False: *"LED streetlights have helped reduce global light pollution."* | `"true"` or `"false"` |
| `"rjukan_winter_months"` | For how many months does winter last without direct sunlight in Rjukan's valley? | Number string |
| `"passive_led_moths"` | Rewrite in the passive voice: *"LED streetlights disrupt circadian rhythms."* | Full passive sentence (agent optional) |

---

## Exercise 02 — BONUS: L2 Zoom Oral Pitch Validator & Official `/20` Rubric (`+25 pts`)

- **Turn-in directory**: `ex02/`
- **Files to turn in**: `ex02/oral_pitch.py`
- **Course grounding**: `fiche.html` — *Oral d'anglais L2 (Mme Odasso)*, Brochure L2 pp. 28–33, and `Grille évaluation oral.pdf`.

### Objective

Prepare for the L2 Zoom oral presentation (2–3 min per person on a scientific video of your choice — **forbidden**: the "space" videos from p. 28!) and implement the official `/20` grading rubric.

#### 1. `build_oral_pitch() -> dict[str, object]`
Return your own structured scientific oral presentation outline as a dictionary with **all 8 keys**:
- `"title"` (`str`): Title of your chosen scientific video/topic.
- `"source"` (`str`): Channel or media source (e.g., *Kurzgesagt*, *Veritasium*, *TED-Ed*, *SciShow*, *Nature Video*, *BBC News*).
- `"hook"` (`str`): Opening greeting & hook (e.g., *"Thank you for coming today. I'm going to talk about... Did you know that...?"*).
- `"problem"` (`str`): Aim of the talk & issue at stake (e.g., *"The aim of my presentation is to..."*).
- `"method"` (`str`): Core explanation / methodology / technical vocabulary defined clearly.
- `"key_finding"` (`str`): Main takeaway data or insight (include an academic connector such as `however`, `moreover`, `therefore`, `whereas`, or `in order to`).
- `"takeaway"` (`str`): Conclusion & Q&A invitation (e.g., *"To sum up, the bottom line is... Thank you all for listening. Do you have any questions?"*).
- `"signposting"` (`list[str]`): At least **3** authentic signposting transition sentences from `fiche.html` §5 / Brochure L2 pp. 31–33.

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
3. The pitch text must contain at least **2** signposting phrases from `fiche.html` §5 / Brochure L2 pp. 31–33 (e.g., `"did you know"`, `"have you ever heard"`, `"the aim of"`, `"the issue at stake"`, `"first,"`, `"which brings us to"`, `"turn our attention to"`, `"move on to"`, `"it should be emphasized"`, `"draw your attention to"`, `"to sum up"`, `"the bottom line"`, `"any questions"`).
4. The pitch text must contain at least **1** academic connector from `fiche.html` §4 (`"however"`, `"moreover"`, `"therefore"`, `"whereas"`, `"in order to"`, `"so as to"`, `"so that"`).
5. **No uncountable-noun plural traps** (Brochure L2 p. 9): reject `"informations"`, `"evidences"`, `"equipments"`, `"researches"`, `"advices"`.
6. **No forbidden p. 28 space video**: reject if `title` or `source` references `"p.28"` or `"page 28"` together with `"space"`.

> **Important**: Spoken contractions (`I'm`, `I'll`, `we'll`, `it's`, `let's`, etc.) are **allowed** and encouraged in oral presentations — they appear explicitly in `fiche.html` §5 and Brochure L2 pp. 32–33!

#### 3. `score_oral_rubric(presentation: float, pronunciation: float, proficiency: float, interaction: float) -> dict[str, object]`
Implement the exact official `/20` rubric from `Grille évaluation oral.pdf`:
- `presentation` in `[0, 6]`
- `pronunciation` in `[0, 3]`
- `proficiency` in `[0, 9]`
- `interaction` in `[0, 2]`

Rules:
- Raise `ValueError` if any score is out of bounds (negative, above its criterion max, or not a valid real number).
- Return:
```python
{
    "total": float,      # presentation + pronunciation + proficiency + interaction (rounded to 2 decimals)
    "max": 20,
    "passed": bool,      # True iff total >= 10.0
    "breakdown": {
        "presentation": float,
        "pronunciation": float,
        "proficiency": float,
        "interaction": float,
    },
}
```

---

## Grading Summary

| Exercise | File | Points | Type |
|---|---|---:|---|
| `ex00` | `ex00/vocab_drill.py` | 50 | Mandatory |
| `ex01` | `ex01/grammar_comprehension.py` | 50 | Mandatory |
| `ex02` | `ex02/oral_pitch.py` | +25 | Bonus |
| **Total** | | **100 (+25)** | |

Good luck — *and remember: do not read your notes during the Zoom oral!*
