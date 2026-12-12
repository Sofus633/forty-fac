"""Generate authentic École 42-style A4 subject PDFs from each module's subject.md using headless Chromium."""
from __future__ import annotations

import html
import os
from pathlib import Path
import re
import shutil
import subprocess
import tempfile

from .modules import load_modules

ROOT = Path(__file__).resolve().parents[1]

ROMAN = ["I", "II", "III", "IV", "V", "VI", "VII", "VIII", "IX", "X", "XI", "XII"]

SVG_42_LOGO = """<svg viewBox="0 0 120 84" width="84" height="58" xmlns="http://www.w3.org/2000/svg" aria-label="42">
  <g fill="#111827">
    <polygon points="44,6 10,48 10,60 44,60 44,78 58,78 58,48 27,48 58,10 58,6"/>
    <polygon points="72,6 108,6 108,34 86,52 86,64 110,64 110,78 72,78 72,46 94,28 94,20 72,20"/>
    <polygon points="72,20 84,6 72,6"/>
  </g>
</svg>"""


def _replace_frac(s: str) -> str:
    """Replace \\frac{num}{den} with balanced-brace support for nested braces."""
    while r"\frac{" in s:
        idx = s.find(r"\frac{")
        # Parse first balanced {...}
        i = idx + len(r"\frac")
        if i >= len(s) or s[i] != "{":
            break
        depth = 0
        num_start = i + 1
        num_end = -1
        for j in range(i, len(s)):
            if s[j] == "{" and (j == 0 or s[j - 1] != "\\"):
                depth += 1
            elif s[j] == "}" and (j == 0 or s[j - 1] != "\\"):
                depth -= 1
                if depth == 0:
                    num_end = j
                    break
        if num_end == -1:
            break
        k = num_end + 1
        while k < len(s) and s[k] == " ":
            k += 1
        if k >= len(s) or s[k] != "{":
            break
        depth = 0
        den_start = k + 1
        den_end = -1
        for j in range(k, len(s)):
            if s[j] == "{" and (j == 0 or s[j - 1] != "\\"):
                depth += 1
            elif s[j] == "}" and (j == 0 or s[j - 1] != "\\"):
                depth -= 1
                if depth == 0:
                    den_end = j
                    break
        if den_end == -1:
            break
        num = s[num_start:num_end]
        den = s[den_start:den_end]
        rep = f"<span class='mfrac'><span class='mnum'>{num}</span><span class='mden'>{den}</span></span>"
        s = s[:idx] + rep + s[den_end + 1:]
    return s


def _latex_to_html(expr: str) -> str:
    """Convert common inline/display LaTeX math snippets from subject.md into crisp HTML math."""
    s = expr.strip()
    # Protect literal escaped braces and underscores
    s = s.replace(r"\{", "\x01LBRACE\x01").replace(r"\}", "\x01RBRACE\x01")
    s = s.replace(r"\_", "\x01UNDER\x01")
    # Strip \text{...} / \mathrm{...} / \mathcal{...}
    s = re.sub(r"\\(?:text|mathrm|mathbf|operatorname)\{([^{}]*)\}", r"\1", s)
    s = re.sub(r"\\mathcal\{([^{}]*)\}", r"<span class='mcal'>\1</span>", s)
    s = re.sub(r"\\pmod\{([^{}]*)\}", r" (mod \1)", s)
    s = re.sub(r"\\pmod\s+([A-Za-z0-9_]+)", r" (mod \1)", s)
    # Fractions \frac{a}{b} with balanced braces
    s = _replace_frac(s)
    # Binomial \binom{n}{k}
    s = re.sub(r"\\binom\{([^{}]+)\}\{([^{}]+)\}", r"C(\1, \2)", s)
    # Blackboard bold
    s = s.replace(r"\mathbb{N}^*", "ℕ*").replace(r"\mathbb{N}", "ℕ")
    s = s.replace(r"\mathbb{R}", "ℝ").replace(r"\mathbb{Z}", "ℤ").replace(r"\mathbb{F}", "𝔽")
    # Overline / bar
    s = re.sub(r"\\(?:bar|overline)\{([^{}]+)\}", r"<span class='mbar'>\1</span>", s)
    # Common symbols (longer macros before shorter prefixes like \left before \le)
    replacements = [
        (r"\left", ""), (r"\right", ""),
        (r"\qquad", " &nbsp;&nbsp; "),
        (r"\quad", " &nbsp; "),
        (r"\,", " "),
        (r"\;", " "),
        (r"\!", ""),
        (r"\ ", " "),
        (r"\Leftrightarrow", "⇔"), (r"\Rightarrow", "⇒"), (r"\Leftarrow", "⇐"),
        (r"\leftrightarrow", "↔"), (r"\rightarrow", "→"), (r"\leftarrow", "←"),
        (r"\implies", "⇒"), (r"\iff", "⇔"), (r"\mapsto", "↦"), (r"\to", "→"),
        (r"\subseteq", "⊆"), (r"\subset", "⊂"),
        (r"\notin", "∉"), (r"\in", "∈"),
        (r"\leq", "≤"), (r"\le", "≤"),
        (r"\geq", "≥"), (r"\ge", "≥"),
        (r"\neq", "≠"), (r"\ne", "≠"),
        (r"\approx", "≈"), (r"\equiv", "≡"),
        (r"\times", "×"), (r"\cdot", "·"), (r"\oplus", "⊕"), (r"\circ", "∘"),
        (r"\pm", "±"), (r"\infty", "∞"),
        (r"\cup", "∪"), (r"\cap", "∩"), (r"\emptyset", "∅"),
        (r"\forall", "∀"), (r"\exists", "∃"),
        (r"\land", "∧"), (r"\lor", "∨"), (r"\neg", "¬"),
        (r"\mid", " | "), (r"\perp", "⊥"), (r"\triangle", "△"),
        (r"\ldots", "…"), (r"\cdots", "…"), (r"\dots", "…"),
        (r"\sum", "∑"), (r"\prod", "∏"), (r"\int", "∫"),
        (r"\sqrt", "√"),
        (r"\ell", "ℓ"),
        (r"\pi", "π"), (r"\sigma", "σ"), (r"\mu", "μ"), (r"\lambda", "λ"),
        (r"\rho", "ρ"), (r"\tau", "τ"), (r"\varphi", "φ"), (r"\phi", "φ"),
        (r"\varepsilon", "ε"), (r"\epsilon", "ε"), (r"\alpha", "α"), (r"\beta", "β"),
        (r"\delta", "δ"), (r"\Delta", "Δ"), (r"\Omega", "Ω"), (r"\omega", "ω"),
        (r"\lfloor", "⌊"), (r"\rfloor", "⌋"), (r"\lceil", "⌈"), (r"\rceil", "⌉"),
        (r"\log_2", "log<sub>2</sub>"), (r"\log", "log"), (r"\ln", "ln"), (r"\exp", "exp"),
        (r"\max", "max"), (r"\min", "min"), (r"\sup", "sup"), (r"\inf", "inf"), (r"\gcd", "gcd"),
        (r"\bmod", " mod "), (r"\mod", " mod "),
    ]
    for old, new in replacements:
        if old[-1].isalpha():
            s = re.sub(re.escape(old) + r"(?![A-Za-z])", new, s)
        else:
            s = s.replace(old, new)
    # Superscripts & subscripts (repeat once for nested)
    for _ in range(2):
        s = re.sub(r"\^\{([^{}]+)\}", r"<sup>\1</sup>", s)
        s = re.sub(r"_\{([^{}]+)\}", r"<sub>\1</sub>", s)
    s = re.sub(r"\^([A-Za-z0-9*+\-])", r"<sup>\1</sup>", s)
    s = re.sub(r"_([A-Za-z0-9])", r"<sub>\1</sub>", s)
    s = s.replace("{", "").replace("}", "")
    s = s.replace("\x01LBRACE\x01", "{").replace("\x01RBRACE\x01", "}").replace("\x01UNDER\x01", "_")
    return s


def _render_inline(text: str) -> str:
    # Protect inline code first
    tokens: list[str] = []

    def _hold(snippet: str) -> str:
        idx = len(tokens)
        tokens.append(snippet)
        return f"\x00TOK{idx}\x00"

    # Inline code `...`
    text = re.sub(
        r"`([^`]+)`",
        lambda m: _hold(f"<code>{html.escape(m.group(1))}</code>"),
        text,
    )
    # Display math $$...$$ inline
    text = re.sub(
        r"\$\$(.+?)\$\$",
        lambda m: _hold(f"<div class='math-block'>{_latex_to_html(html.escape(m.group(1)))}</div>"),
        text,
    )
    # Inline math $...$
    text = re.sub(
        r"\$([^$\n]+?)\$",
        lambda m: _hold(f"<span class='math-inline'>{_latex_to_html(html.escape(m.group(1)))}</span>"),
        text,
    )

    escaped = html.escape(text)
    escaped = re.sub(r"\*\*([^*]+)\*\*", r"<strong>\1</strong>", escaped)
    escaped = re.sub(r"\*([^*]+)\*", r"<em>\1</em>", escaped)

    for idx, val in enumerate(tokens):
        escaped = escaped.replace(f"\x00TOK{idx}\x00", val)
    return escaped


def _render_blocks(lines: list[str]) -> str:
    out: list[str] = []
    in_code = False
    code_lang = ""
    code_buf: list[str] = []
    in_list: str | None = None
    in_table = False
    table_rows: list[list[str]] = []

    def close_list():
        nonlocal in_list
        if in_list:
            out.append(f"</{in_list}>")
            in_list = None

    def close_table():
        nonlocal in_table, table_rows
        if not in_table:
            return
        if len(table_rows) >= 2 and all(re.fullmatch(r"[:\-\s]+", c) for c in table_rows[1]):
            head = table_rows[0]
            body = table_rows[2:]
        else:
            head = table_rows[0]
            body = table_rows[1:]
        buf = ["<table class='doc-table'><thead><tr>"]
        for c in head:
            buf.append(f"<th>{_render_inline(c)}</th>")
        buf.append("</tr></thead><tbody>")
        for row in body:
            buf.append("<tr>" + "".join(f"<td>{_render_inline(c)}</td>" for c in row) + "</tr>")
        buf.append("</tbody></table>")
        out.append("".join(buf))
        in_table = False
        table_rows = []

    for raw in lines:
        stripped = raw.strip()

        if stripped.startswith("```"):
            close_list()
            close_table()
            if in_code:
                cls = f" class='lang-{html.escape(code_lang)}'" if code_lang else ""
                out.append(f"<pre><code{cls}>{html.escape(chr(10).join(code_buf))}</code></pre>")
                in_code = False
                code_buf = []
                code_lang = ""
            else:
                in_code = True
                code_lang = stripped[3:].strip()
                code_buf = []
            continue

        if in_code:
            code_buf.append(raw)
            continue

        if stripped.startswith("|") and stripped.endswith("|"):
            close_list()
            cells = [c.strip() for c in stripped[1:-1].split("|")]
            in_table = True
            table_rows.append(cells)
            continue
        elif in_table:
            close_table()

        if not stripped:
            close_list()
            continue

        if re.fullmatch(r"---+", stripped):
            close_list()
            continue

        if stripped.startswith("$$") and stripped.endswith("$$") and len(stripped) > 4:
            close_list()
            inner = html.escape(stripped[2:-2].strip())
            out.append(f"<div class='math-block'>{_latex_to_html(inner)}</div>")
            continue

        hm = re.match(r"^(#{3,4})\s+(.*)$", stripped)
        if hm:
            close_list()
            lvl = len(hm.group(1))
            out.append(f"<h{lvl}>{_render_inline(hm.group(2))}</h{lvl}>")
            continue

        if stripped.startswith("> "):
            close_list()
            out.append(f"<blockquote>{_render_inline(stripped[2:])}</blockquote>")
            continue

        ulm = re.match(r"^[-*]\s+(.*)$", stripped)
        if ulm:
            if in_list != "ul":
                close_list()
                out.append("<ul>")
                in_list = "ul"
            out.append(f"<li>{_render_inline(ulm.group(1))}</li>")
            continue

        olm = re.match(r"^(\d+)\.\s+(.*)$", stripped)
        if olm:
            num = int(olm.group(1))
            if in_list != "ol":
                close_list()
                start_attr = f' start="{num}"' if num != 1 else ""
                out.append(f"<ol{start_attr}>")
                in_list = "ol"
            out.append(f"<li>{_render_inline(olm.group(2))}</li>")
            continue

        close_list()
        out.append(f"<p>{_render_inline(stripped)}</p>")

    if in_code:
        out.append(f"<pre><code>{html.escape(chr(10).join(code_buf))}</code></pre>")
    close_list()
    close_table()
    return "\n".join(out)


def _split_chapters(markdown_text: str):
    """Split a subject.md into (intro_lines, [(heading, lines), ...]) by level-2 headings."""
    lines = markdown_text.replace("\r\n", "\n").splitlines()
    intro: list[str] = []
    chapters: list[tuple[str, list[str]]] = []
    cur_title: str | None = None
    cur_lines: list[str] = []

    for line in lines:
        if re.match(r"^#\s+", line):
            # H1 already appears on the 42 Cover Page
            continue
        m2 = re.match(r"^##\s+(.*)$", line)
        if m2:
            if cur_title is not None:
                chapters.append((cur_title, cur_lines))
            cur_title = m2.group(1).strip()
            cur_lines = []
        else:
            if cur_title is None:
                intro.append(line)
            else:
                cur_lines.append(line)
    if cur_title is not None:
        chapters.append((cur_title, cur_lines))
    return intro, chapters


def _exercise_box_html(module_spec, ex_id: str) -> str:
    ex = next((e for e in module_spec.exercises if e.ex_id == ex_id), None)
    if not ex:
        return ""
    turn_in_dir = f"{module_spec.directory}/{ex.ex_id}/"
    files_str = ", ".join(ex.files)
    pts_str = f"+{ex.points} pts (BONUS — unlocked at 100/100 mandatory)" if ex.is_bonus else f"{ex.points} / 100 pts (Mandatory)"
    return f"""
    <div class="ex-box">
      <div class="ex-box-head">Exercise {html.escape(ex.ex_id.replace('ex', ''))} : {html.escape(ex.title)}</div>
      <table class="ex-meta">
        <tr><td class="k">Turn-in directory</td><td class="v"><code>{html.escape(turn_in_dir)}</code></td></tr>
        <tr><td class="k">Files to turn in</td><td class="v"><code>{html.escape(files_str)}</code></td></tr>
        <tr><td class="k">Weight</td><td class="v">{html.escape(pts_str)}</td></tr>
        <tr><td class="k">Evaluation</td><td class="v"><code>./moulinette grade {html.escape(module_spec.module_id)} {html.escape(ex.ex_id)}</code></td></tr>
      </table>
    </div>"""


def build_42_subject_html(module_spec, markdown_text: str) -> str:
    intro_lines, raw_chapters = _split_chapters(markdown_text)

    chapters: list[tuple[str, list[str], str | None]] = []
    if any(l.strip() for l in intro_lines):
        chapters.append(("Introduction & Overview", intro_lines, None))

    for title, clines in raw_chapters:
        ex_m = re.search(r"\b(ex0\d)\b", title, re.IGNORECASE)
        if not ex_m:
            ex_num = re.search(r"exercice\s+0?(\d)", title, re.IGNORECASE)
            ex_id = f"ex0{ex_num.group(1)}" if ex_num else None
        else:
            ex_id = ex_m.group(1).lower()
        clean_title = title.replace("`", "")
        chapters.append((clean_title, clines, ex_id))

    ring_label = f"Rush 00" if module_spec.ring == 6 else f"Ring 0{module_spec.ring}"
    prereq_str = ", ".join(module_spec.prerequisites) if module_spec.prerequisites else "None (Open entry)"

    toc_items = []
    chapter_blocks = []
    for idx, (title, clines, ex_id) in enumerate(chapters):
        roman = ROMAN[idx] if idx < len(ROMAN) else str(idx + 1)
        sec_id = f"chap-{idx + 1}"
        toc_items.append(
            f'<div class="toc-row"><span class="toc-num">{roman}</span>'
            f'<span class="toc-title">{_render_inline(title)}</span>'
            f'<span class="toc-dots"></span>'
            f'<span class="toc-tag">{html.escape(ex_id.upper() if ex_id else "INFO")}</span></div>'
        )
        ex_box = _exercise_box_html(module_spec, ex_id) if ex_id else ""
        page_break = " page-break" if (idx == 0 or ex_id is not None) else ""
        chapter_blocks.append(f"""
        <section class="chapter{page_break}" id="{sec_id}">
          <div class="chapter-kicker">Chapter {roman}</div>
          <h2 class="chapter-title">{_render_inline(title)}</h2>
          {ex_box}
          <div class="chapter-body">
            {_render_blocks(clines)}
          </div>
        </section>""")

    return f"""<!doctype html>
<html lang="fr">
<head>
  <meta charset="utf-8">
  <title>forty-fac — {html.escape(ring_label)} · {html.escape(module_spec.name)}</title>
  <style>
    @page {{
      size: A4;
      margin: 22mm 19mm 22mm 19mm;
      @top-left {{
        content: "forty-fac";
        font-family: "DejaVu Sans", "Liberation Sans", Arial, sans-serif;
        font-size: 8.5pt;
        font-weight: 700;
        color: #6b7280;
        letter-spacing: 0.08em;
      }}
      @top-right {{
        content: "{html.escape(ring_label)} — {html.escape(module_spec.name)}";
        font-family: "DejaVu Sans", "Liberation Sans", Arial, sans-serif;
        font-size: 8.5pt;
        color: #6b7280;
      }}
      @bottom-left {{
        content: "L2 Informatique · UPEC · {html.escape(module_spec.module_id)}";
        font-family: "DejaVu Sans", "Liberation Sans", Arial, sans-serif;
        font-size: 8pt;
        color: #9ca3af;
      }}
      @bottom-right {{
        content: "Page " counter(page) " / " counter(pages);
        font-family: "DejaVu Sans", "Liberation Sans", Arial, sans-serif;
        font-size: 8.5pt;
        font-weight: 600;
        color: #4b5563;
      }}
    }}
    @page :first {{
      margin: 20mm 20mm 20mm 20mm;
      @top-left {{ content: none; }}
      @top-right {{ content: none; }}
      @bottom-left {{ content: none; }}
      @bottom-right {{ content: none; }}
    }}

    * {{ box-sizing: border-box; }}
    body {{
      margin: 0;
      color: #1f2937;
      font-family: "DejaVu Sans", "Liberation Sans", Arial, sans-serif;
      font-size: 9.8pt;
      line-height: 1.56;
    }}

    /* === COVER PAGE (Classic École 42) === */
    .cover {{
      height: 252mm;
      display: flex;
      flex-direction: column;
      justify-content: space-between;
      page-break-after: always;
    }}
    .cover-top {{
      display: flex;
      justify-content: space-between;
      align-items: flex-start;
    }}
    .cover-campus {{
      font-size: 9pt;
      letter-spacing: 0.16em;
      text-transform: uppercase;
      color: #6b7280;
      font-weight: 700;
      margin-top: 6px;
    }}
    .cover-logo {{
      text-align: right;
    }}
    .cover-logo-sub {{
      font-size: 8.5pt;
      letter-spacing: 0.22em;
      font-weight: 700;
      color: #00989a;
      text-transform: uppercase;
      margin-top: 2px;
    }}
    .cover-center {{
      text-align: center;
      padding: 0 8mm;
    }}
    .cover-rule {{
      height: 1.5px;
      background: #111827;
      margin: 18px auto;
      width: 100%;
    }}
    .cover-rule.thin {{
      height: 1px;
      background: #d1d5db;
      width: 65%;
    }}
    .cover-ring {{
      font-size: 11pt;
      font-weight: 700;
      letter-spacing: 0.22em;
      text-transform: uppercase;
      color: #00989a;
      margin-bottom: 10px;
    }}
    .cover-title {{
      font-size: 27pt;
      font-weight: 800;
      color: #111827;
      letter-spacing: -0.02em;
      line-height: 1.15;
      margin: 0 0 10px;
    }}
    .cover-subtitle {{
      font-size: 12pt;
      color: #4b5563;
      font-weight: 500;
      margin: 0;
      text-align: center;
    }}
    .cover-summary {{
      margin: 26px auto 0;
      max-width: 145mm;
      text-align: left;
      background: #f9fafb;
      border-left: 3px solid #00989a;
      padding: 12px 15px;
      font-size: 9.6pt;
      color: #374151;
    }}
    .cover-summary b {{
      color: #111827;
      display: block;
      margin-bottom: 4px;
      font-size: 9pt;
      letter-spacing: 0.08em;
      text-transform: uppercase;
    }}
    .cover-meta {{
      display: flex;
      justify-content: center;
      gap: 24px;
      margin-top: 22px;
      font-size: 9pt;
      color: #4b5563;
    }}
    .cover-meta span b {{ color: #111827; }}
    .cover-bottom {{
      text-align: center;
      font-size: 9pt;
      color: #6b7280;
      border-top: 1px solid #e5e7eb;
      padding-top: 10px;
    }}

    /* === TABLE OF CONTENTS === */
    .toc-page {{
      page-break-after: always;
    }}
    .toc-heading {{
      font-size: 20pt;
      font-weight: 800;
      color: #111827;
      border-bottom: 2px solid #111827;
      padding-bottom: 6px;
      margin: 0 0 18px;
    }}
    .toc-row {{
      display: flex;
      align-items: baseline;
      gap: 10px;
      margin-bottom: 10px;
      font-size: 10pt;
    }}
    .toc-num {{
      font-weight: 800;
      color: #00989a;
      min-width: 28px;
    }}
    .toc-title {{
      font-weight: 600;
      color: #111827;
    }}
    .toc-dots {{
      flex: 1;
      border-bottom: 1px dotted #cbd5e1;
      margin: 0 6px;
    }}
    .toc-tag {{
      font-family: "DejaVu Sans Mono", "Liberation Mono", monospace;
      font-size: 8.5pt;
      color: #6b7280;
      font-weight: 600;
    }}

    /* === CHAPTERS === */
    .chapter {{
      margin-bottom: 18px;
    }}
    .chapter.page-break {{
      page-break-before: always;
    }}
    .chapter-kicker {{
      font-size: 10pt;
      font-weight: 700;
      text-transform: uppercase;
      letter-spacing: 0.14em;
      color: #00989a;
      margin-bottom: 2px;
    }}
    .chapter-title {{
      font-size: 17pt;
      font-weight: 800;
      color: #111827;
      margin: 0 0 12px;
      padding-bottom: 6px;
      border-bottom: 1.5px solid #111827;
    }}

    /* === CLASSIC 42 EXERCISE METADATA BOX === */
    .ex-box {{
      border: 1.2px solid #374151;
      border-radius: 3px;
      margin: 10px 0 14px;
      overflow: hidden;
      page-break-inside: avoid;
    }}
    .ex-box-head {{
      background: #f3f4f6;
      border-bottom: 1px solid #d1d5db;
      padding: 6px 11px;
      font-weight: 700;
      font-size: 9.8pt;
      color: #111827;
    }}
    .ex-meta {{
      width: 100%;
      border-collapse: collapse;
      font-size: 8.9pt;
    }}
    .ex-meta td {{
      padding: 4.5px 11px;
      border-bottom: 1px solid #e5e7eb;
      vertical-align: top;
    }}
    .ex-meta tr:last-child td {{ border-bottom: none; }}
    .ex-meta td.k {{
      width: 34mm;
      font-weight: 700;
      color: #4b5563;
      background: #fafafa;
      border-right: 1px solid #e5e7eb;
    }}
    .ex-meta td.v {{ color: #111827; }}

    /* === BODY TYPOGRAPHY === */
    h3 {{
      font-size: 11.5pt;
      font-weight: 700;
      color: #111827;
      margin: 14px 0 6px;
      border-left: 3px solid #00989a;
      padding-left: 7px;
    }}
    h4 {{
      font-size: 10.2pt;
      font-weight: 700;
      color: #374151;
      margin: 10px 0 4px;
    }}
    p {{ margin: 0 0 7px; text-align: justify; }}
    ul, ol {{ margin: 0 0 9px; padding-left: 19px; }}
    li {{ margin-bottom: 3.5px; }}
    code {{
      font-family: "DejaVu Sans Mono", "Liberation Mono", monospace;
      font-size: 8.6pt;
      background: #f3f4f6;
      border: 1px solid #e5e7eb;
      border-radius: 3px;
      padding: 0.5px 4px;
      color: #0f172a;
    }}
    pre {{
      background: #f8fafc;
      border: 1px solid #cbd5e1;
      border-left: 3px solid #111827;
      border-radius: 3px;
      padding: 8px 11px;
      margin: 8px 0 11px;
      overflow-x: hidden;
      white-space: pre-wrap;
      word-break: break-word;
      page-break-inside: avoid;
    }}
    pre code {{
      background: none;
      border: none;
      padding: 0;
      font-size: 8.3pt;
      line-height: 1.45;
      color: #0f172a;
    }}
    blockquote {{
      margin: 8px 0 11px;
      padding: 7px 12px;
      background: #f8fafc;
      border-left: 3px solid #6b7280;
      color: #374151;
      font-style: italic;
    }}
    .doc-table {{
      width: 100%;
      border-collapse: collapse;
      margin: 8px 0 12px;
      font-size: 8.8pt;
      page-break-inside: avoid;
    }}
    .doc-table th, .doc-table td {{
      border: 1px solid #d1d5db;
      padding: 5px 8px;
      text-align: left;
      vertical-align: top;
    }}
    .doc-table th {{
      background: #f3f4f6;
      font-weight: 700;
      color: #111827;
    }}
    .math-inline {{
      font-family: "DejaVu Serif", Georgia, serif;
      font-style: italic;
      color: #111827;
    }}
    .math-block {{
      font-family: "DejaVu Serif", Georgia, serif;
      text-align: center;
      margin: 9px 0;
      padding: 6px 10px;
      background: #fafafa;
      border: 1px solid #e5e7eb;
      border-radius: 3px;
      font-size: 10.2pt;
    }}
    .mfrac {{
      display: inline-flex;
      flex-direction: column;
      align-items: center;
      vertical-align: middle;
      font-size: 0.88em;
      margin: 0 2px;
    }}
    .mnum {{ border-bottom: 1px solid #111827; padding: 0 3px; line-height: 1.15; }}
    .mden {{ padding: 0 3px; line-height: 1.15; }}
    .mbar {{ text-decoration: overline; }}
  </style>
</head>
<body>
  <section class="cover">
    <div class="cover-top">
      <div class="cover-campus">forty-fac // L2 Informatique UPEC</div>
      <div class="cover-logo">
        {SVG_42_LOGO}
        <div class="cover-logo-sub">forty-fac</div>
      </div>
    </div>

    <div class="cover-center">
      <div class="cover-ring">{html.escape(ring_label)} · {html.escape(module_spec.module_id)}</div>
      <div class="cover-rule"></div>
      <h1 class="cover-title">{html.escape(module_spec.name)}</h1>
      <p class="cover-subtitle">{html.escape(module_spec.language)} · {module_spec.xp} XP · {len(module_spec.exercises)} Exercises</p>
      <div class="cover-rule thin"></div>

      <div class="cover-summary">
        <b>Summary</b>
        {html.escape(module_spec.description)}
      </div>

      <div class="cover-meta">
        <span><b>Validation:</b> 80 / 100</span>
        <span><b>Bonus cap:</b> 125 / 100</span>
        <span><b>Prerequisites:</b> {html.escape(prereq_str)}</span>
      </div>
    </div>

    <div class="cover-bottom">
      Version 1.0 · Generated for <strong>forty-fac</strong> local Moulinette · Source: {html.escape(module_spec.course_ref)}
    </div>
  </section>

  <section class="toc-page">
    <h1 class="toc-heading">Contents</h1>
    {"".join(toc_items)}
  </section>

  {"".join(chapter_blocks)}
</body>
</html>
"""


def _find_browser() -> str | None:
    for name in ("chromium", "chromium-browser", "google-chrome"):
        path = shutil.which(name)
        if path:
            return path
    return None


def build_module_pdf(module_spec, force: bool = True) -> Path:
    md_path = ROOT / module_spec.directory / "subject.md"
    pdf_path = ROOT / module_spec.directory / "subject.pdf"
    if not force and pdf_path.is_file() and pdf_path.stat().st_mtime >= md_path.stat().st_mtime:
        return pdf_path
    browser = _find_browser()
    if not browser:
        raise RuntimeError("No headless Chromium/Chrome binary found on PATH to generate PDF.")

    html_doc = build_42_subject_html(module_spec, md_path.read_text(encoding="utf-8"))
    with tempfile.TemporaryDirectory(prefix="ffpdf_", dir="/tmp") as tmp:
        html_file = Path(tmp) / f"{module_spec.module_id}.html"
        profile_dir = Path(tmp) / "p"
        html_file.write_text(html_doc, encoding="utf-8")
        env = dict(os.environ)
        env["TMPDIR"] = "/tmp"
        env["XDG_RUNTIME_DIR"] = "/tmp"
        proc = subprocess.run(
            [
                browser,
                "--headless=new",
                "--no-sandbox",
                "--disable-gpu",
                "--disable-dev-shm-usage",
                f"--user-data-dir={profile_dir}",
                "--no-pdf-header-footer",
                f"--print-to-pdf={pdf_path}",
                html_file.as_uri(),
            ],
            capture_output=True,
            text=True,
            timeout=30,
            env=env,
        )
        if proc.returncode != 0 or not pdf_path.is_file():
            raise RuntimeError(f"PDF build failed for {module_spec.module_id}: {proc.stderr.strip()}")
    return pdf_path


def build_all_pdfs(module_id: str | None = None) -> list[Path]:
    modules = load_modules()
    targets = [m for m in modules if not module_id or m.module_id == module_id]
    built = []
    for mod in targets:
        pdf = build_module_pdf(mod, force=True)
        built.append(pdf)
        print(f"[pdf] Built {pdf.relative_to(ROOT)}", flush=True)
    return built
