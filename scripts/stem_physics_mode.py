#!/usr/bin/env python3
"""
Archetype A (stem-physics) Subject Builder — Derived directly from study/qm.html.

Preserves 100% of study/qm.html's design tokens, Material 3 springs, GPU gliders,
View Transition eye-comfort theme switch, cross-page spatial choreography,
Settings Modal, Command Palette (Ctrl+K), Stats Modal (G), Self-Test Focus Bar,
Add-Question workbench, per-question AI Tutor, native bidirectional Formula <->
Question linkage, and Retina HiDPI interactive physics labs.
"""
import html
import json
import re
from pathlib import Path


def esc(s: str) -> str:
    return html.escape("" if s is None else str(s), quote=True)


def must_replace(text: str, old: str, new: str, label: str) -> str:
    if old not in text:
        raise RuntimeError(f"[stem-physics] Missing anchor for {label}: {old[:110]!r}")
    return text.replace(old, new, 1)


def must_replace_re(text: str, pattern: str, repl: str, label: str, flags: int = 0) -> str:
    new_text, n = re.subn(pattern, lambda _: repl, text, count=1, flags=flags)
    if n != 1:
        raise RuntimeError(f"[stem-physics] Regex anchor failed ({n} matches) for {label}")
    return new_text


def render_md_math(text: str) -> str:
    """Convert Markdown + KaTeX ($...$, $$...$$) to clean HTML, preserving multi-step <ol> numbering."""
    if not text:
        return ""
    s = str(text).replace("\r\n", "\n").strip()

    math_tokens = []

    def hold_display(m):
        raw = m.group(0)
        inner = raw[2:-2].strip()
        idx = len(math_tokens)
        math_tokens.append(("display", raw, inner))
        return f"\n@@TH_MATH_{idx}@@\n"

    def hold_inline(m):
        raw = m.group(0)
        inner = raw[1:-1].strip()
        idx = len(math_tokens)
        math_tokens.append(("inline", raw, inner))
        return f"@@TH_MATH_{idx}@@"

    s = re.sub(r"\$\$[\s\S]+?\$\$", hold_display, s)
    s = re.sub(r"(?<!\$)\$(?!\$)(?:\\\$|[^\n$])+\$(?!\$)", hold_inline, s)

    def fmt_inline(line: str) -> str:
        code_toks = []

        def hold_code(m):
            idx = len(code_toks)
            code_toks.append(m.group(1))
            return f"@@TH_ICODE_{idx}@@"

        t = re.sub(r"`([^`\n]+)`", hold_code, line)
        t = esc(t)
        t = re.sub(r"\*\*([^*]+)\*\*", r"<strong>\1</strong>", t)
        t = re.sub(
            r"@@TH_ICODE_(\d+)@@",
            lambda m: f"<code>{esc(code_toks[int(m.group(1))])}</code>",
            t,
        )

        def restore_math(m):
            kind, raw, inner = math_tokens[int(m.group(1))]
            if kind == "display":
                return f'<div class="math-block" data-tex-block="{esc(inner)}">{esc(raw)}</div>'
            return esc(raw)

        t = re.sub(r"@@TH_MATH_(\d+)@@", restore_math, t)
        return t

    def is_table_sep(ln: str) -> bool:
        return bool(re.match(r"^\s*\|?(\s*:?-{1,}:?\s*\|)+\s*:?-{1,}:?\s*\|?\s*$", ln))

    def split_row(ln: str) -> list:
        t = ln.strip()
        if t.startswith("|"):
            t = t[1:]
        if t.endswith("|"):
            t = t[:-1]
        return [c.strip() for c in t.split("|")]

    lines = s.split("\n")
    out = []
    list_tag = None
    in_li = False
    para = []

    def flush_para():
        if para:
            out.append("<p>" + "<br>".join(fmt_inline(x) for x in para) + "</p>")
            para.clear()

    def close_list():
        nonlocal list_tag, in_li
        if in_li:
            out.append("</li>")
            in_li = False
        if list_tag:
            out.append(f"</{list_tag}>")
            list_tag = None

    def next_nonempty(idx: int):
        j = idx + 1
        while j < len(lines) and not lines[j].strip():
            j += 1
        return lines[j] if j < len(lines) else None

    i = 0
    while i < len(lines):
        raw_ln = lines[i]
        trimmed = raw_ln.strip()

        if not trimmed:
            flush_para()
            if list_tag:
                nxt = next_nonempty(i)
                if nxt is not None:
                    nt = nxt.strip()
                    if list_tag == "ol" and re.match(r"^\d+\.\s+", nt):
                        i += 1
                        continue
                    if list_tag == "ul" and re.match(r"^[-*•]\s+", nt):
                        i += 1
                        continue
                    if nxt.startswith(("  ", "\t")) or re.fullmatch(r"@@TH_MATH_\d+@@", nt):
                        i += 1
                        continue
                close_list()
            i += 1
            continue

        # Standalone display math token
        m_dm = re.fullmatch(r"@@TH_MATH_(\d+)@@", trimmed)
        if m_dm and math_tokens[int(m_dm.group(1))][0] == "display":
            flush_para()
            _, raw_m, inner_m = math_tokens[int(m_dm.group(1))]
            blk = f'<div class="math-block" data-tex-block="{esc(inner_m)}">{esc(raw_m)}</div>'
            out.append(blk)
            i += 1
            continue

        # Markdown table
        if "|" in trimmed and i + 1 < len(lines) and is_table_sep(lines[i + 1]):
            flush_para()
            close_list()
            headers = split_row(trimmed)
            i += 2
            rows = []
            while i < len(lines) and lines[i].strip() and "|" in lines[i]:
                rows.append(split_row(lines[i]))
                i += 1
            th = "".join(f"<th>{fmt_inline(h)}</th>" for h in headers)
            tb = "".join(
                "<tr>" + "".join(f"<td>{fmt_inline(c)}</td>" for c in r) + "</tr>"
                for r in rows
            )
            out.append(
                f'<div class="md-table-wrap"><table class="md-table"><thead><tr>{th}</tr></thead><tbody>{tb}</tbody></table></div>'
            )
            continue

        # Ordered list item
        m_ol = re.match(r"^(\d+)\.\s+(.*)$", trimmed)
        if m_ol and not raw_ln.startswith("    "):
            flush_para()
            num = int(m_ol.group(1))
            content = m_ol.group(2)
            if list_tag != "ol":
                close_list()
                start_attr = f' start="{num}"' if num != 1 else ""
                out.append(f"<ol{start_attr}>")
                list_tag = "ol"
            elif in_li:
                out.append("</li>")
            out.append(f'<li value="{num}">{fmt_inline(content)}')
            in_li = True
            i += 1
            continue

        # Unordered list item
        m_ul = re.match(r"^[-*•]\s+(.*)$", trimmed)
        if m_ul and not raw_ln.startswith("    "):
            flush_para()
            content = m_ul.group(1)
            if list_tag != "ul":
                close_list()
                out.append("<ul>")
                list_tag = "ul"
            elif in_li:
                out.append("</li>")
            out.append(f"<li>{fmt_inline(content)}")
            in_li = True
            i += 1
            continue

        # Indented continuation inside a list item
        if in_li and (raw_ln.startswith(("  ", "\t"))):
            out.append(f'<div class="li-cont">{fmt_inline(trimmed)}</div>')
            i += 1
            continue

        # Normal paragraph line
        close_list()
        para.append(trimmed)
        i += 1

    flush_para()
    close_list()
    return "\n".join(out)


def fmt_inline_simple(text: str) -> str:
    """Format inline bold + inline code while preserving $...$ verbatim for KaTeX auto-render."""
    if not text:
        return ""
    s = str(text)
    toks = []

    def hold(m):
        idx = len(toks)
        toks.append(m.group(0))
        return f"@@M_{idx}@@"

    s = re.sub(r"(?<!\$)\$(?!\$)(?:\\\$|[^\n$])+\$(?!\$)", hold, s)
    s = esc(s)
    s = re.sub(r"\*\*([^*]+)\*\*", r"<strong>\1</strong>", s)
    s = re.sub(r"`([^`\n]+)`", r"<code>\1</code>", s)
    s = re.sub(r"@@M_(\d+)@@", lambda m: esc(toks[int(m.group(1))]), s)
    return s


def norm_search_tex(s: str) -> str:
    t = str(s or "")
    t = re.sub(
        r"\\(?:dfrac|frac|mathrm|text|operatorname|left|right|big|Big|quad|qquad|vec|hat|bar|tilde|displaystyle)",
        " ",
        t,
    )
    t = re.sub(r"[\\{}^_$]", " ", t)
    return re.sub(r"\s+", " ", t).strip().lower()


# ==================== EXTRA CSS (APPENDED TO QM.HTML STYLE) ====================
PHYSICS_EXTRA_CSS = """
  /* === ARCHETYPE A (STEM-PHYSICS) EXTENSIONS === */
  .filter-pills.filter-4 {
    grid-template-columns: repeat(4, 1fr);
    gap: 6px;
  }
  .filter-pills.filter-4 .f-pill {
    padding: 0 3px;
    font-size: 12px;
    letter-spacing: -0.01em;
  }
  .q-badge-exam {
    color: #b45309;
    background: rgba(245, 158, 11, 0.13);
    border-color: rgba(245, 158, 11, 0.42);
    font-weight: 600;
  }
  [data-theme="dark"] .q-badge-exam {
    color: #fbbf24;
    background: rgba(251, 191, 36, 0.12);
    border-color: rgba(251, 191, 36, 0.36);
  }
  .q-card.exam-key { border-color: rgba(245, 158, 11, 0.36); }
  .q-card.exam-key:hover { border-color: rgba(245, 158, 11, 0.56); }
  /* === STRUCTURED CHEATSHEET REDESIGN (FULL-WIDTH CHAPTER BANDS + 2-COL FORMULA CARDS) === */
  .cs-grid {
    grid-template-columns: 1fr;
    gap: 22px;
  }
  .cs-toolbar {
    display: flex;
    flex-direction: column;
    align-items: flex-start;
    gap: 10px;
    margin: -8px 0 22px 0;
  }
  .cs-ch-jump {
    display: flex;
    flex-wrap: wrap;
    align-items: center;
    gap: 6px;
    width: 100%;
  }
  .cs-ch-pill {
    display: inline-flex;
    align-items: center;
    gap: 6px;
    height: 29px;
    padding: 0 11px;
    border-radius: 999px;
    border: 1px solid var(--border);
    background: var(--surface);
    color: var(--fg-secondary);
    font-family: inherit;
    font-size: 12px;
    font-weight: 500;
    cursor: pointer;
    white-space: nowrap;
    transition: border-color 160ms var(--ease-emphasized), background-color 160ms var(--ease-emphasized), color 160ms var(--ease-emphasized);
  }
  .cs-ch-pill:hover {
    border-color: var(--primary);
    background: var(--primary-soft);
    color: var(--fg);
  }
  .cs-ch-pill-idx {
    font-family: var(--font-mono);
    font-size: 10.5px;
    font-weight: 700;
    color: var(--primary);
  }

  .cs-card {
    padding: 22px 24px;
    gap: 16px;
    scroll-margin-top: 84px;
  }
  .cs-card .cs-title {
    font-size: 16px;
    font-weight: 650;
  }

  /* Balanced 2-column formula mini-card grid inside every full-width chapter band */
  .cs-formulas.cs-qm-list,
  .cs-formulas.cs-la-list {
    display: grid;
    grid-template-columns: repeat(2, minmax(0, 1fr));
    gap: 12px;
    align-items: stretch;
  }
  .cs-formulas .cs-f-item.cs-span-full {
    grid-column: 1 / -1;
  }
  .cs-formulas .cs-f-item {
    display: flex;
    flex-direction: column;
    align-items: stretch;
    gap: 0;
    margin: 0;
    padding: 13px 15px 12px;
    border-radius: 13px;
    background: var(--surface-recessed);
    border: 1px solid var(--border);
    border-left: 3px solid var(--border-strong);
    min-width: 0;
    transition: border-color 180ms var(--ease-emphasized), background-color 180ms var(--ease-emphasized), box-shadow 180ms var(--ease-emphasized);
  }
  .cs-formulas .cs-f-item[data-tier="s"] { border-left-color: #d97706; }
  [data-theme="dark"] .cs-formulas .cs-f-item[data-tier="s"] { border-left-color: #f59e0b; }
  @media (prefers-color-scheme: dark) {
    :root:not([data-theme="light"]) .cs-formulas .cs-f-item[data-tier="s"] { border-left-color: #f59e0b; }
  }
  .cs-formulas .cs-f-item[data-tier="a"] { border-left-color: var(--primary); }
  .cs-formulas .cs-f-item[data-tier="b"] { border-left-color: var(--fg-muted); }
  .cs-formulas .cs-f-item[data-tier="la"] { border-left-color: var(--ans-fg); }

  .cs-formulas .cs-f-item:hover {
    background: var(--surface-elevated);
    border-color: var(--border-strong);
  }
  .cs-formulas .cs-f-item[data-tier="s"]:hover { border-left-color: #d97706; }
  [data-theme="dark"] .cs-formulas .cs-f-item[data-tier="s"]:hover { border-left-color: #fbbf24; }
  .cs-formulas .cs-f-item[data-tier="a"]:hover { border-left-color: var(--primary); }
  .cs-formulas .cs-f-item[data-tier="la"]:hover { border-left-color: var(--ans-fg); }

  .cs-f-body {
    display: flex;
    flex-direction: column;
    gap: 9px;
    flex: 1;
    min-width: 0;
    font-size: 13px;
    line-height: 1.62;
    color: var(--fg-secondary);
  }
  .cs-f-head {
    display: flex;
    align-items: center;
    gap: 8px;
    min-width: 0;
  }
  .cs-f-head .cs-tier {
    top: 0;
    height: 20px;
    min-width: 36px;
    font-size: 10.8px;
  }
  .cs-f-title {
    font-size: 13.8px;
    font-weight: 650;
    color: var(--fg);
    line-height: 1.4;
    letter-spacing: -0.01em;
    min-width: 0;
  }
  .cs-f-title .katex { font-size: 0.96em; }

  /* Dedicated core-formula strip: crisp math separated from prose */
  .cs-eq-strip {
    display: flex;
    flex-direction: column;
    gap: 7px;
    padding: 9px 12px;
    border-radius: 9px;
    background: var(--surface);
    border: 1px solid var(--border);
    overflow-x: auto;
    scrollbar-width: thin;
  }
  .cs-eq-line {
    font-size: 13.6px;
    line-height: 1.72;
    color: var(--fg);
    white-space: nowrap;
  }
  .cs-eq-line .katex { font-size: 1.02em; }

  /* Scannable concise takeaways */
  .cs-pt-list {
    list-style: none;
    margin: 0;
    padding: 0;
    display: flex;
    flex-direction: column;
    gap: 5px;
  }
  .cs-pt-list li {
    position: relative;
    padding: 0 0 0 13px;
    margin: 0;
    border-radius: 0;
    font-size: 12.6px;
    line-height: 1.6;
    color: var(--fg-secondary);
  }
  .cs-pt-list li:hover { background: transparent; }
  .cs-pt-list li::before {
    content: "";
    position: absolute;
    left: 2px;
    top: 8px;
    width: 4.5px;
    height: 4.5px;
    border-radius: 99px;
    background: var(--fg-muted);
    opacity: 0.7;
  }
  .cs-pt-list li strong {
    color: var(--fg);
    font-weight: 600;
  }

  /* Anchor question back-links neatly at card bottom */
  .cs-f-body .cs-q-refs {
    margin-top: auto;
    padding-top: 8px;
    border-top: 1px dashed var(--border);
  }

  /* Math & pitfalls sub-band inside chapter */
  .cs-la-box {
    background: var(--ans-bg);
    border: 1px solid var(--ans-bd);
    border-radius: 14px;
    padding: 14px 16px;
    gap: 12px;
  }
  .cs-la-box .cs-f-item {
    background: var(--surface);
  }
  .cs-la-box .cs-eq-strip {
    background: var(--surface-recessed);
  }

  /* Clean inline presentation when cloned into question card's Formula panel */
  .fml-link-row {
    align-items: flex-start;
  }
  .fml-link-body {
    display: flex;
    flex-direction: column;
    gap: 6px;
  }
  .fml-link-body .cs-f-head .cs-tier { display: none; }
  .fml-link-body .cs-f-title { font-size: 13.5px; }
  .fml-link-body .cs-eq-strip {
    padding: 7px 10px;
    background: var(--surface-recessed);
  }
  .fml-link-body .cs-eq-line { white-space: normal; }
  .fml-link-body .cs-pt-list li { font-size: 12.2px; }

  @media (max-width: 960px) {
    .cs-formulas.cs-qm-list,
    .cs-formulas.cs-la-list {
      grid-template-columns: 1fr;
    }
  }
  @media (max-width: 640px) {
    .cs-card { padding: 16px; }
    .cs-formulas .cs-f-item { padding: 11px 12px; }
    .cs-eq-strip { padding: 8px 10px; }
  }
  @media print {
    .cs-ch-jump { display: none !important; }
    .cs-formulas .cs-f-item { break-inside: avoid; }
  }
  .preset-row.cols-2 {
    grid-template-columns: repeat(2, 1fr);
    gap: 6px;
  }
  .preset-row.cols-3 {
    grid-template-columns: repeat(3, 1fr);
    gap: 6px;
  }
  .preset-row.cols-2 .orb-btn,
  .preset-row.cols-3 .orb-btn {
    height: auto;
    min-height: 30px;
    padding: 5px 8px;
    line-height: 1.25;
    white-space: nowrap;
  }
  .li-cont {
    margin-top: 4px;
    line-height: 1.72;
  }
  .md-table-wrap {
    overflow-x: auto;
    margin: 10px 0;
    border: 1px solid var(--border);
    border-radius: 10px;
  }
  .md-table {
    width: 100%;
    border-collapse: collapse;
    font-size: 13.5px;
    line-height: 1.55;
  }
  .md-table th, .md-table td {
    padding: 8px 12px;
    border-bottom: 1px solid var(--border);
    text-align: left;
  }
  .md-table th {
    background: var(--surface-2);
    color: var(--fg);
    font-weight: 600;
  }
  .md-table tr:last-child td { border-bottom: none; }

  /* Inline textbook-style SVG schematic diagrams in Cheatsheet (theme-aware) */
  .th-svg-row {
    display: grid;
    grid-template-columns: repeat(auto-fit, minmax(270px, 1fr));
    gap: 12px;
    margin: 14px 0 6px;
  }
  .th-svg-card {
    background: var(--surface-2);
    border: 1px solid var(--border);
    border-radius: 12px;
    padding: 12px 14px 10px;
    display: flex;
    flex-direction: column;
    gap: 8px;
  }
  .th-svg-title {
    font-size: 12.5px;
    font-weight: 600;
    color: var(--fg);
    display: flex;
    align-items: center;
    justify-content: space-between;
    gap: 8px;
  }
  .th-svg-badge {
    font-family: var(--font-mono);
    font-size: 10.5px;
    color: var(--fg-muted);
    background: var(--surface);
    border: 1px solid var(--border);
    border-radius: 999px;
    padding: 1px 7px;
  }
  .th-svg-card svg.th-fig {
    width: 100%;
    height: auto;
    display: block;
    border-radius: 8px;
    background: var(--surface);
    border: 1px solid var(--border);
  }
  .th-svg-cap {
    font-size: 11.8px;
    line-height: 1.55;
    color: var(--fg-muted);
    margin: 0;
  }
  @media (max-width: 640px) {
    .th-svg-row { grid-template-columns: 1fr; }
  }
"""


# ==================== INLINE THEME-AWARE SVG SCHEMATICS ====================
CH3_SVGS_HTML = """
      <div class="th-svg-row">
        <div class="th-svg-card">
          <div class="th-svg-title"><span>单元系 p–T 相图（含三相点与临界点）</span><span class="th-svg-badge">Ch 03 · 相变</span></div>
          <svg class="th-fig" viewBox="0 0 360 220" role="img" aria-label="单元系 p-T 相图">
            <defs>
              <marker id="thArrP" viewBox="0 0 10 10" refX="8" refY="5" markerWidth="6" markerHeight="6" orient="auto-start-reverse">
                <path d="M 0 1.5 L 9 5 L 0 8.5 z" fill="var(--fg-muted)"/>
              </marker>
            </defs>
            <!-- Subtle phase region tints -->
            <path d="M 48 182 Q 105 162 146 130 L 182 28 L 48 28 Z" fill="var(--primary)" fill-opacity="0.08"/>
            <path d="M 146 130 L 182 28 L 325 28 L 325 182 L 285 68 Q 220 112 146 130 Z" fill="var(--ans-fg)" fill-opacity="0.07"/>
            <path d="M 48 182 Q 105 162 146 130 Q 220 112 285 68 L 325 182 Z" fill="var(--kp-fg)" fill-opacity="0.06"/>
            <!-- Axes -->
            <line x1="48" y1="184" x2="338" y2="184" stroke="var(--fg-muted)" stroke-width="1.4" marker-end="url(#thArrP)"/>
            <line x1="48" y1="184" x2="48" y2="20" stroke="var(--fg-muted)" stroke-width="1.4" marker-end="url(#thArrP)"/>
            <text x="336" y="201" fill="var(--fg)" font-size="12" font-weight="600" text-anchor="end">T</text>
            <text x="34" y="28" fill="var(--fg)" font-size="12" font-weight="600">p</text>
            <!-- Sublimation curve OA -->
            <path d="M 52 180 Q 104 162 146 130" fill="none" stroke="var(--primary)" stroke-width="2.4"/>
            <!-- Melting curve AB (normal dp/dT > 0) -->
            <path d="M 146 130 Q 166 78 182 28" fill="none" stroke="var(--primary)" stroke-width="2.4"/>
            <!-- Melting curve AB' (water/ice dp/dT < 0) -->
            <path d="M 146 130 Q 134 80 120 34" fill="none" stroke="var(--kp-fg)" stroke-width="1.9" stroke-dasharray="4 3"/>
            <!-- Vaporization curve AC terminating at critical point C -->
            <path d="M 146 130 Q 226 112 282 64" fill="none" stroke="var(--ans-fg)" stroke-width="2.5"/>
            <!-- Dashed projections to axes -->
            <line x1="146" y1="130" x2="146" y2="184" stroke="var(--fg-muted)" stroke-width="1" stroke-dasharray="3 3" opacity="0.6"/>
            <line x1="282" y1="64" x2="282" y2="184" stroke="var(--fg-muted)" stroke-width="1" stroke-dasharray="3 3" opacity="0.6"/>
            <line x1="48" y1="64" x2="282" y2="64" stroke="var(--fg-muted)" stroke-width="1" stroke-dasharray="3 3" opacity="0.6"/>
            <!-- Key points -->
            <circle cx="146" cy="130" r="4.4" fill="var(--primary)"/>
            <circle cx="282" cy="64" r="4.6" fill="var(--ans-fg)"/>
            <!-- Labels -->
            <text x="82" y="106" fill="var(--fg)" font-size="13" font-weight="600">固相</text>
            <text x="206" y="76" fill="var(--fg)" font-size="13" font-weight="600">液相</text>
            <text x="234" y="152" fill="var(--fg)" font-size="13" font-weight="600">气相</text>
            <text x="155" y="143" fill="var(--primary)" font-size="11" font-weight="600">A 三相点</text>
            <text x="289" y="61" fill="var(--ans-fg)" font-size="11" font-weight="600">C 临界点</text>
            <text x="187" y="40" fill="var(--primary)" font-size="10.5" font-weight="500">熔解线 (v<tspan dy="2.5" font-size="8">液</tspan><tspan dy="-2.5">&gt;v</tspan><tspan dy="2.5" font-size="8">固</tspan><tspan dy="-2.5">)</tspan></text>
            <text x="54" y="44" fill="var(--kp-fg)" font-size="10.2" font-weight="500">水/冰 (dp/dT&lt;0)</text>
            <text x="204" y="114" fill="var(--ans-fg)" font-size="10.5" font-weight="500">汽化线</text>
            <text x="76" y="154" fill="var(--primary)" font-size="10.5" font-weight="500">升华线</text>
            <text x="146" y="198" fill="var(--fg-muted)" font-size="10.5" text-anchor="middle">T<tspan dy="2.5" font-size="8">t</tspan></text>
            <text x="282" y="198" fill="var(--fg-muted)" font-size="10.5" text-anchor="middle">T<tspan dy="2.5" font-size="8">c</tspan></text>
            <text x="42" y="68" fill="var(--fg-muted)" font-size="10.5" text-anchor="end">p<tspan dy="2.5" font-size="8">c</tspan></text>
          </svg>
          <p class="th-svg-cap">克拉珀龙方程 dp/dT = L / [T(v<sup>β</sup> − v<sup>α</sup>)] 决定三条共存线斜率；汽化线止于临界点 C，三相点 A 处 f = 1 + 2 − 3 = 0。</p>
        </div>

        <div class="th-svg-card">
          <div class="th-svg-title"><span>范德瓦尔斯等温线与麦克斯韦等面积法则</span><span class="th-svg-badge">Ch 03 · 气液相变</span></div>
          <svg class="th-fig" viewBox="0 0 360 220" role="img" aria-label="范德瓦尔斯等温线与麦克斯韦等面积法则">
            <!-- Axes -->
            <line x1="44" y1="186" x2="340" y2="186" stroke="var(--fg-muted)" stroke-width="1.4" marker-end="url(#thArrP)"/>
            <line x1="44" y1="186" x2="44" y2="20" stroke="var(--fg-muted)" stroke-width="1.4" marker-end="url(#thArrP)"/>
            <text x="336" y="203" fill="var(--fg)" font-size="12" font-weight="600" text-anchor="end">v</text>
            <text x="30" y="28" fill="var(--fg)" font-size="12" font-weight="600">p</text>
            <!-- Critical isotherm T = Tc -->
            <path d="M 68 24 C 76 62, 108 78, 152 80 C 204 82, 260 112, 330 132" fill="none" stroke="var(--fg-muted)" stroke-width="1.3" stroke-dasharray="5 3" opacity="0.72"/>
            <circle cx="152" cy="80" r="3.6" fill="var(--fg-muted)"/>
            <text x="160" y="72" fill="var(--fg-muted)" font-size="10.5">C (T = T<tspan dy="2.5" font-size="8">c</tspan><tspan dy="-2.5">)</tspan></text>
            <!-- Equal-area lobes S1 (below p_s) and S2 (above p_s) -->
            <path d="M 96 124 C 108 164, 146 164, 174 124 Z" fill="var(--primary)" fill-opacity="0.24"/>
            <path d="M 174 124 C 202 84, 240 84, 268 124 Z" fill="var(--ans-fg)" fill-opacity="0.24"/>
            <!-- Stable liquid E->A -->
            <path d="M 76 34 C 82 78, 88 104, 96 124" fill="none" stroke="var(--primary)" stroke-width="2.5"/>
            <!-- Metastable superheated liquid A->F -->
            <path d="M 96 124 C 104 148, 118 158, 132 155" fill="none" stroke="var(--kp-fg)" stroke-width="2.0" stroke-dasharray="4 2.5"/>
            <!-- Unstable spinodal F->D->G (dp/dv > 0) -->
            <path d="M 132 155 C 148 151, 162 136, 174 124 C 188 110, 204 94, 220 93" fill="none" stroke="#ef4444" stroke-width="1.9" stroke-dasharray="2.5 3"/>
            <!-- Metastable supercooled vapor G->B -->
            <path d="M 220 93 C 238 92, 254 106, 268 124" fill="none" stroke="var(--kp-fg)" stroke-width="2.0" stroke-dasharray="4 2.5"/>
            <!-- Stable gas B->H -->
            <path d="M 268 124 C 288 144, 310 156, 334 164" fill="none" stroke="var(--primary)" stroke-width="2.5"/>
            <!-- Maxwell horizontal saturation line p_s -->
            <line x1="96" y1="124" x2="268" y2="124" stroke="var(--ans-fg)" stroke-width="2.4"/>
            <line x1="44" y1="124" x2="96" y2="124" stroke="var(--ans-fg)" stroke-width="1.1" stroke-dasharray="3 3" opacity="0.65"/>
            <!-- Key dots -->
            <circle cx="96" cy="124" r="3.8" fill="var(--ans-fg)"/>
            <circle cx="174" cy="124" r="3.2" fill="var(--fg)"/>
            <circle cx="268" cy="124" r="3.8" fill="var(--ans-fg)"/>
            <!-- Labels -->
            <text x="38" y="128" fill="var(--ans-fg)" font-size="10.5" font-weight="600" text-anchor="end">p<tspan dy="2.5" font-size="8">s</tspan></text>
            <text x="86" y="121" fill="var(--fg)" font-size="11" font-weight="600">A</text>
            <text x="174" y="116" fill="var(--fg)" font-size="10.5" text-anchor="middle">D</text>
            <text x="274" y="120" fill="var(--fg)" font-size="11" font-weight="600">B</text>
            <text x="134" y="144" fill="var(--primary)" font-size="11" font-weight="700" text-anchor="middle">S₁</text>
            <text x="218" y="113" fill="var(--ans-fg)" font-size="11" font-weight="700" text-anchor="middle">S₂</text>
            <text x="128" y="173" fill="var(--kp-fg)" font-size="10">AF 过热液</text>
            <text x="224" y="84" fill="var(--kp-fg)" font-size="10">BG 过冷气</text>
            <text x="348" y="178" fill="var(--fg-muted)" font-size="10.2" text-anchor="end">S₁ = S₂ (μ<tspan dy="2.5" font-size="8">A</tspan><tspan dy="-2.5"> = μ</tspan><tspan dy="2.5" font-size="8">B</tspan><tspan dy="-2.5">)</tspan></text>
          </svg>
          <p class="th-svg-cap">T &lt; T<sub>c</sub> 时两相共存化学势相等 μ<sup>α</sup> = μ<sup>β</sup> 等价于等面积法则 ∫(p − p<sub>s</sub>)dv = 0；FG 段 ∂p/∂v &gt; 0 力学不稳定。</p>
        </div>
      </div>
"""

CH5_SVG_HTML = """
      <div class="th-svg-row">
        <div class="th-svg-card">
          <div class="th-svg-title"><span>分子碰壁斜柱体与小孔泻流模型</span><span class="th-svg-badge">Ch 07 · §7.12 麦克斯韦分布</span></div>
          <svg class="th-fig" viewBox="0 0 420 190" role="img" aria-label="分子碰壁斜柱体与小孔泻流示意图">
            <defs>
              <marker id="thArr5" viewBox="0 0 10 10" refX="8" refY="5" markerWidth="6" markerHeight="6" orient="auto-start-reverse">
                <path d="M 0 1.5 L 9 5 L 0 8.5 z" fill="var(--primary)"/>
              </marker>
              <marker id="thArr5g" viewBox="0 0 10 10" refX="8" refY="5" markerWidth="6" markerHeight="6" orient="auto-start-reverse">
                <path d="M 0 1.5 L 9 5 L 0 8.5 z" fill="var(--ans-fg)"/>
              </marker>
            </defs>
            <!-- Container wall with aperture dA -->
            <rect x="256" y="16" width="12" height="58" rx="2" fill="var(--fg-muted)" opacity="0.34"/>
            <rect x="256" y="114" width="12" height="60" rx="2" fill="var(--fg-muted)" opacity="0.34"/>
            <line x1="256" y1="74" x2="256" y2="114" stroke="var(--ans-fg)" stroke-width="2.6" stroke-dasharray="4 2"/>
            <text x="275" y="64" fill="var(--ans-fg)" font-size="11.2" font-weight="600">小孔 dA</text>
            <!-- Normal z axis -->
            <line x1="66" y1="94" x2="365" y2="94" stroke="var(--fg-muted)" stroke-width="1.2" stroke-dasharray="5 3"/>
            <text x="369" y="98" fill="var(--fg-muted)" font-size="11">法线 z</text>
            <!-- Oblique cylinder of length v dt at angle theta -->
            <polygon points="138,34 256,74 256,114 138,74" fill="var(--primary)" fill-opacity="0.18" stroke="var(--primary)" stroke-width="1.8"/>
            <ellipse cx="138" cy="54" rx="7" ry="20" fill="var(--primary)" fill-opacity="0.26" stroke="var(--primary)" stroke-width="1.6"/>
            <!-- Velocity vector -->
            <line x1="156" y1="60" x2="245" y2="90" stroke="var(--primary)" stroke-width="2.3" marker-end="url(#thArr5)"/>
            <text x="198" y="63" fill="var(--primary)" font-size="11.5" font-weight="600">v·dt</text>
            <!-- Angle theta arc -->
            <path d="M 216 94 A 40 40 0 0 1 222 81" fill="none" stroke="var(--kp-fg)" stroke-width="1.8"/>
            <text x="204" y="88" fill="var(--kp-fg)" font-size="11.5" font-weight="600">θ</text>
            <!-- Height v cos(theta) dt bracket -->
            <line x1="138" y1="138" x2="256" y2="138" stroke="var(--fg-muted)" stroke-width="1.2"/>
            <line x1="138" y1="132" x2="138" y2="144" stroke="var(--fg-muted)" stroke-width="1.2"/>
            <line x1="256" y1="132" x2="256" y2="144" stroke="var(--fg-muted)" stroke-width="1.2"/>
            <text x="197" y="155" fill="var(--fg)" font-size="11" text-anchor="middle">h = v cosθ · dt</text>
            <!-- Effusing beam rays outside -->
            <line x1="264" y1="90" x2="348" y2="122" stroke="var(--ans-fg)" stroke-width="1.9" stroke-dasharray="4 3" marker-end="url(#thArr5g)"/>
            <line x1="264" y1="98" x2="352" y2="78" stroke="var(--ans-fg)" stroke-width="1.5" stroke-dasharray="4 3" opacity="0.72"/>
            <text x="296" y="146" fill="var(--ans-fg)" font-size="11.2" font-weight="600">泻流分子束</text>
            <text x="296" y="162" fill="var(--fg-muted)" font-size="10.5">ε̄<tspan dy="2.5" font-size="8">束</tspan><tspan dy="-2.5"> = 2kT &gt; 3/2 kT</tspan></text>
            <!-- Left label -->
            <text x="22" y="34" fill="var(--fg)" font-size="11.5" font-weight="600">容器内部 (n, T)</text>
            <text x="22" y="52" fill="var(--fg-muted)" font-size="10.5">dV = v cosθ dt dA</text>
            <text x="22" y="68" fill="var(--fg-muted)" font-size="10.5">Γ = ¼ n v̄</text>
          </svg>
          <p class="th-svg-cap">dt 时间内穿过 dA 的 (v, θ) 分子均位于高 v cosθ dt 的斜柱内：速率越快、越接近法线，泻流概率多一个 v cosθ 权重，故分子束平均动能提升至 2kT。</p>
        </div>
      </div>
"""


# ==================== 6 INTERACTIVE PHYSICS LABS HTML ====================
THERMO_LABS_HTML = """      <div class="page-hero">
        <div>
          <h2>物理演示实验室</h2>
          <p>6 项热力学与统计物理 Retina 交互仿真 · 实时调参、悬停探针与明暗双主题适配</p>
        </div>
      </div>

      <div class="lab-dock" id="labJumpDock">
        <div class="lab-jump-bar" id="labJumpBar" aria-label="物理演示快速跳转">
          <span class="lab-dock-glider" id="labDockGlider" aria-hidden="true"></span>
          <button type="button" class="lab-jump-pill active" data-lab="lab-carnot" onclick="jumpToLab('lab-carnot')">Ch 01 卡诺循环</button>
          <button type="button" class="lab-jump-pill" data-lab="lab-vdw" onclick="jumpToLab('lab-vdw')">Ch 03 范德瓦尔斯</button>
          <button type="button" class="lab-jump-pill" data-lab="lab-maxwell" onclick="jumpToLab('lab-maxwell')">Ch 07 麦克斯韦</button>
          <button type="button" class="lab-jump-pill" data-lab="lab-heatcap" onclick="jumpToLab('lab-heatcap')">Ch 07 热容量子冻结</button>
          <button type="button" class="lab-jump-pill" data-lab="lab-dist" onclick="jumpToLab('lab-dist')">Ch 07 三大分布</button>
          <button type="button" class="lab-jump-pill" data-lab="lab-planck" onclick="jumpToLab('lab-planck')">Ch 07 黑体辐射</button>
        </div>
      </div>

      <div class="lab-card" id="lab-carnot">
        <div class="lab-head-row"><h3>卡诺循环 · p–V 与 T–S 双视图与热机效率</h3><button type="button" class="lab-ch-link" onclick="jumpToChapter(1)">刷第 1 章 →</button></div>
        <p class="lab-sub">Ch 01 · 两条等温线与两条绝热线围成的净功面积 W = (T₁ − T₂)ΔS，效率 η = 1 − T₂/T₁ 仅由热源温度比决定</p>
        <div class="lab-grid">
          <div class="lab-controls">
            <div class="ctrl-row">
              <label><span>工质绝热指数 γ</span><span id="carnotGammaVal">1.40 (双原子)</span></label>
              <div class="preset-row cols-3" id="carnotGammaGrid">
                <button type="button" class="orb-btn" data-gamma="1.6667" onclick="setCarnotGamma(1.6667)">单原子 5/3</button>
                <button type="button" class="orb-btn active" data-gamma="1.4" onclick="setCarnotGamma(1.4)">双原子 7/5</button>
                <button type="button" class="orb-btn" data-gamma="1.3333" onclick="setCarnotGamma(1.3333)">多原子 4/3</button>
              </div>
            </div>
            <div class="ctrl-row">
              <label><span>高温热源 T₁</span><span id="carnotT1Val">600 K</span></label>
              <input id="carnotT1" type="range" min="360" max="900" step="10" value="600" oninput="drawCarnotLab()" />
            </div>
            <div class="ctrl-row">
              <label><span>低温热源 T₂</span><span id="carnotT2Val">300 K</span></label>
              <input id="carnotT2" type="range" min="150" max="550" step="10" value="300" oninput="drawCarnotLab()" />
            </div>
            <div class="ctrl-row">
              <label><span>等温膨胀比 V₂ / V₁</span><span id="carnotRatioVal">2.50</span></label>
              <input id="carnotRatio" type="range" min="1.4" max="5.0" step="0.1" value="2.5" oninput="drawCarnotLab()" />
            </div>
            <div class="lab-readout" id="carnotReadout"></div>
          </div>
          <canvas id="carnotCanvas" class="lab-canvas" width="760" height="290"></canvas>
        </div>
      </div>

      <div class="lab-card" id="lab-vdw">
        <div class="lab-head-row"><h3>范德瓦尔斯约化等温线与麦克斯韦等面积法则</h3><button type="button" class="lab-ch-link" onclick="jumpToChapter(3)">刷第 3 章 →</button></div>
        <p class="lab-sub">Ch 03 · 实时求解 p_r = 8T_r/(3v_r−1) − 3/v_r² 的饱和蒸汽压 p_s，严格满足等面积 S₁ = S₂（悬停曲线探测稳定性）</p>
        <div class="lab-grid">
          <div class="lab-controls">
            <div class="ctrl-row">
              <label><span>约化温度 T_r = T / T_c</span><span id="vdwTrVal">0.88</span></label>
              <input id="vdwTr" type="range" min="0.82" max="1.15" step="0.01" value="0.88" oninput="drawVdwLab()" />
            </div>
            <div class="ctrl-row">
              <label><span>探针约化体积 v_r = v / v_c</span><span id="vdwVrVal">1.40</span></label>
              <input id="vdwVr" type="range" min="0.50" max="4.50" step="0.02" value="1.40" oninput="drawVdwLab()" />
            </div>
            <div class="lab-readout" id="vdwReadout"></div>
          </div>
          <canvas id="vdwCanvas" class="lab-canvas probe" width="760" height="290" title="悬停或点击等温线探测该体积处的压强与稳定性"></canvas>
        </div>
      </div>

      <div class="lab-card" id="lab-maxwell">
        <div class="lab-head-row"><h3>麦克斯韦速率分布 vs 小孔泻流分子束</h3><button type="button" class="lab-ch-link" onclick="jumpToChapter(7)">刷第 7 章 →</button></div>
        <p class="lab-sub">Ch 07 (§7.12) · 容器内分布 f(v) ∝ v²e<sup>−mv²/2kT</sup> 与泻流束分布 f_束(v) ∝ v³e<sup>−mv²/2kT</sup> 对比，悬停可读实时概率密度</p>
        <div class="lab-grid">
          <div class="lab-controls">
            <div class="ctrl-row">
              <label><span>常见气体预设</span><span id="mwGasVal">N₂ (28 g/mol)</span></label>
              <div class="preset-row" id="mwGasGrid">
                <button type="button" class="orb-btn" data-m="2" onclick="setMwGas(2, 'H₂')">H₂</button>
                <button type="button" class="orb-btn" data-m="4" onclick="setMwGas(4, 'He')">He</button>
                <button type="button" class="orb-btn active" data-m="28" onclick="setMwGas(28, 'N₂')">N₂</button>
                <button type="button" class="orb-btn" data-m="32" onclick="setMwGas(32, 'O₂')">O₂</button>
                <button type="button" class="orb-btn" data-m="40" onclick="setMwGas(40, 'Ar')">Ar</button>
              </div>
            </div>
            <div class="ctrl-row">
              <label><span>热力学温度 T</span><span id="mwTempVal">300 K</span></label>
              <input id="mwTemp" type="range" min="100" max="1200" step="10" value="300" oninput="drawMaxwellLab()" />
            </div>
            <div class="ctrl-row">
              <label><span>摩尔质量 M</span><span id="mwMassVal">28 g/mol</span></label>
              <input id="mwMass" type="range" min="2" max="64" step="1" value="28" oninput="drawMaxwellLab()" />
            </div>
            <div class="lab-readout" id="mwReadout"></div>
          </div>
          <canvas id="mwCanvas" class="lab-canvas probe" width="760" height="290" title="悬停曲线查看容器内与分子束速率分布密度"></canvas>
        </div>
      </div>

      <div class="lab-card" id="lab-heatcap">
        <div class="lab-head-row"><h3>量子冻结热容曲线 · 双原子气体阶梯 &amp; 固体爱因斯坦 / 德拜模型</h3><button type="button" class="lab-ch-link" onclick="jumpToChapter(7)">刷第 7 章 →</button></div>
        <p class="lab-sub">Ch 07 (§7.6 / §7.14) · 观察温度升高时转动、振动自由度逐级解冻（3/2→5/2→7/2）以及固体低温德拜 T³ 律与爱因斯坦指数衰减对比</p>
        <div class="lab-grid">
          <div class="lab-controls">
            <div class="ctrl-row">
              <label><span>演示模式</span><span id="hcModeVal">双原子理想气体</span></label>
              <div class="preset-row cols-2" id="hcModeGrid">
                <button type="button" class="orb-btn active" data-hcmode="diatomic" onclick="setHeatCapMode('diatomic')">双原子气体</button>
                <button type="button" class="orb-btn" data-hcmode="solid" onclick="setHeatCapMode('solid')">固体 爱因斯坦 / 德拜</button>
              </div>
            </div>
            <div class="ctrl-row" id="hcRowTr">
              <label><span>转动特征温度 θ_r</span><span id="hcTrVal">85 K (H₂)</span></label>
              <input id="hcTr" type="range" min="2" max="120" step="1" value="85" oninput="drawHeatCapLab()" />
            </div>
            <div class="ctrl-row" id="hcRowTv">
              <label><span>振动特征温度 θ_v</span><span id="hcTvVal">3000 K</span></label>
              <input id="hcTv" type="range" min="800" max="6200" step="100" value="3000" oninput="drawHeatCapLab()" />
            </div>
            <div class="ctrl-row">
              <label><span id="hcProbeLbl">探针温度 T</span><span id="hcProbeVal">300 K</span></label>
              <input id="hcProbe" type="range" min="0" max="100" step="1" value="49" oninput="drawHeatCapLab()" />
            </div>
            <div class="lab-readout" id="hcReadout"></div>
          </div>
          <canvas id="hcCanvas" class="lab-canvas probe" width="760" height="290" title="悬停或点击曲线读取该温度下的热容值"></canvas>
        </div>
      </div>

      <div class="lab-card" id="lab-dist">
        <div class="lab-head-row"><h3>三大统计分布对比（M.B. / B.E. / F.D.）与费米阶跃展宽</h3><button type="button" class="lab-ch-link" onclick="jumpToChapter(7)">刷第 7 章 →</button></div>
        <p class="lab-sub">Ch 07 (§7.2 / §7.9 / §7.19) · 对比经典极限 e<sup>α+βε</sup> ≫ 1 下三大分布的重合行为，以及低温费米气体在 ε_F 附近 ~kT 热展宽窗口</p>
        <div class="lab-grid">
          <div class="lab-controls">
            <div class="ctrl-row">
              <label><span>视图模式</span><span id="distModeVal">三大分布对比</span></label>
              <div class="preset-row cols-2" id="distModeGrid">
                <button type="button" class="orb-btn active" data-dmode="compare" onclick="setDistMode('compare')">三大分布对比</button>
                <button type="button" class="orb-btn" data-dmode="fermi" onclick="setDistMode('fermi')">费米阶跃展宽</button>
              </div>
            </div>
            <div class="ctrl-row" id="distRowAlpha">
              <label><span>简并参量 α = −μ / kT</span><span id="distAlphaVal">0.40</span></label>
              <input id="distAlpha" type="range" min="0.08" max="2.60" step="0.02" value="0.40" oninput="drawDistLab()" />
            </div>
            <div class="ctrl-row" id="distRowTf" hidden>
              <label><span>约化温度 T / T_F</span><span id="distTfVal">0.08</span></label>
              <input id="distTf" type="range" min="0.01" max="0.50" step="0.01" value="0.08" oninput="drawDistLab()" />
            </div>
            <div class="lab-readout" id="distReadout"></div>
          </div>
          <canvas id="distCanvas" class="lab-canvas probe" width="760" height="290" title="悬停曲线读取单态平均占据数"></canvas>
        </div>
      </div>

      <div class="lab-card" id="lab-planck">
        <div class="lab-head-row"><h3>光子气体与普朗克黑体辐射谱 · 维恩与瑞利-金斯极限</h3><button type="button" class="lab-ch-link" onclick="jumpToChapter(7)">刷第 7 章 →</button></div>
        <p class="lab-sub">Ch 02 / 07 (§2.4 / §7.5 / §7.18) · 化学势 μ = 0 的玻色气体辐射谱 u(ν,T) 与斯特藩-玻耳兹曼定律 J_u = σT⁴（悬停曲线探测 x = hν/kT）</p>
        <div class="lab-grid">
          <div class="lab-controls">
            <div class="ctrl-row">
              <label><span>黑体温度 T</span><span id="bbTempVal">5500 K</span></label>
              <input id="bbTemp" type="range" min="2000" max="8000" step="100" value="5500" oninput="drawPlanckLab()" />
            </div>
            <div class="ctrl-row">
              <label><span>探测频率 ν</span><span id="bbNuVal">520 THz</span></label>
              <input id="bbNu" type="range" min="50" max="1400" step="10" value="520" oninput="drawPlanckLab()" />
            </div>
            <div class="lab-readout" id="bbReadout"></div>
          </div>
          <canvas id="bbCanvas" class="lab-canvas probe" width="760" height="290" title="悬停或点击辐射谱线探测该频率的近似误差"></canvas>
        </div>
      </div>
"""


# ==================== 6 INTERACTIVE PHYSICS LABS JS ENGINE ====================
THERMO_LABS_JS = r"""/* ==================== INTERACTIVE THERMODYNAMICS & STAT-PHYS LABS (RETINA HIDPI · 6 LABS) ==================== */
let carnotGamma = 1.4;
let vdwHoverVr = null;
let mwHoverV = null;
let hcMode = 'diatomic';
let hcHoverFrac = null;
let distMode = 'compare';
let distHoverX = null;
let bbHoverNu = null;
let labEventsBound = false;

function syncRangeFill(el) {
  if (!el) return;
  const min = parseFloat(el.min);
  const max = parseFloat(el.max);
  const val = parseFloat(el.value);
  const pct = max > min ? Math.max(0, Math.min(100, ((val - min) / (max - min)) * 100)) : 0;
  el.style.setProperty('--val-pct', pct.toFixed(2) + '%');
}

function syncAllRangeFills() {
  document.querySelectorAll('#view-lab input[type="range"]').forEach(syncRangeFill);
}

function getLabColors() {
  const dark = state.resolvedTheme === 'dark';
  return {
    bg: dark ? '#1d1d22' : '#f4f5f7',
    panel: dark ? 'rgba(255,255,255,0.035)' : 'rgba(24,24,27,0.03)',
    grid: dark ? 'rgba(255,255,255,0.08)' : 'rgba(24,24,27,0.08)',
    axis: dark ? '#8a8e99' : '#71717a',
    text: dark ? '#f0f1f5' : '#18181b',
    muted: dark ? '#9095a3' : '#646873',
    c1: dark ? '#34d399' : '#059669',
    c2: dark ? '#8ab4f8' : '#1a73e8',
    c3: dark ? '#fbbf24' : '#d97706',
    c4: dark ? '#f87171' : '#dc2626',
    c5: dark ? '#c084fc' : '#7c3aed',
  };
}

function setupHiDpiCanvas(canvas, logW, logH) {
  const dpr = Math.min(window.devicePixelRatio || 1, 2.5);
  const bw = Math.round(logW * dpr);
  const bh = Math.round(logH * dpr);
  if (canvas.width !== bw || canvas.height !== bh) {
    canvas.width = bw;
    canvas.height = bh;
  }
  const ctx = canvas.getContext('2d');
  ctx.setTransform(dpr, 0, 0, dpr, 0, 0);
  return { ctx: ctx, W: logW, H: logH };
}

function fillRoundRect(ctx, x, y, w, h, r) {
  const rr = Math.min(r, w / 2, h / 2);
  ctx.beginPath();
  ctx.moveTo(x + rr, y);
  ctx.arcTo(x + w, y, x + w, y + h, rr);
  ctx.arcTo(x + w, y + h, x, y + h, rr);
  ctx.arcTo(x, y + h, x, y, rr);
  ctx.arcTo(x, y, x + w, y, rr);
  ctx.closePath();
  ctx.fill();
}

/* --- LAB 1: CARNOT CYCLE (p-V & T-S DUAL VIEW) --- */
function setCarnotGamma(g) {
  carnotGamma = g;
  document.querySelectorAll('#carnotGammaGrid .orb-btn').forEach((b) => {
    b.classList.toggle('active', Math.abs(parseFloat(b.dataset.gamma) - g) < 0.01);
  });
  const lbl = g > 1.6 ? '1.67 (单原子)' : g > 1.37 ? '1.40 (双原子)' : '1.33 (多原子)';
  const el = document.getElementById('carnotGammaVal');
  if (el) el.textContent = lbl;
  drawCarnotLab();
}

function drawCarnotLab() {
  const canvas = document.getElementById('carnotCanvas');
  if (!canvas) return;
  const t1El = document.getElementById('carnotT1');
  const t2El = document.getElementById('carnotT2');
  const rEl = document.getElementById('carnotRatio');
  let T1 = parseFloat(t1El.value);
  let T2 = parseFloat(t2El.value);
  if (T2 >= T1 - 30) {
    T2 = Math.max(150, T1 - 30);
    t2El.value = String(T2);
  }
  const r = parseFloat(rEl.value);
  syncRangeFill(t1El);
  syncRangeFill(t2El);
  syncRangeFill(rEl);

  document.getElementById('carnotT1Val').textContent = Math.round(T1) + ' K';
  document.getElementById('carnotT2Val').textContent = Math.round(T2) + ' K';
  document.getElementById('carnotRatioVal').textContent = r.toFixed(2);

  const eta = 1 - T2 / T1;
  const dS = Math.log(r); // Delta S / nR
  const Q1 = T1 * dS;
  const Q2 = T2 * dS;
  const Wnet = Q1 - Q2;
  const cop = T2 / (T1 - T2);

  const col = getLabColors();
  document.getElementById('carnotReadout').innerHTML =
    '<strong>卡诺效率 η：</strong><span style="color:' + col.c1 + ';font-weight:600">' + (eta * 100).toFixed(1) + '%</span> · ' +
    '<strong>制冷系数 ε：</strong>' + cop.toFixed(2) + '<br>' +
    '<strong>吸热 Q₁/nR：</strong>' + Q1.toFixed(0) + ' K · ' +
    '<strong>净功 W/nR：</strong><span style="color:' + col.c2 + ';font-weight:600">' + Wnet.toFixed(0) + ' K</span><br>' +
    '<strong>等温熵变 ΔS/nR：</strong>ln(V₂/V₁) = ' + dS.toFixed(2);

  const { ctx, W, H } = setupHiDpiCanvas(canvas, 760, 290);
  ctx.clearRect(0, 0, W, H);
  ctx.fillStyle = col.bg;
  ctx.fillRect(0, 0, W, H);

  const g = carnotGamma;
  const V1 = 1.0;
  const V2 = r;
  const adFactor = Math.pow(T1 / T2, 1 / (g - 1));
  const V3 = V2 * adFactor;
  const V4 = V1 * adFactor;
  const P1 = T1 / V1;
  const P2 = T1 / V2;
  const P3 = T2 / V3;
  const P4 = T2 / V4;

  // Left panel: p-V diagram
  const pL = 46, pR = 408, pT = 36, pB = 38;
  const pW = pR - pL, pH = H - pT - pB;
  const vMax = Math.max(V3 * 1.12, 6.0);
  const pMax = P1 * 1.14;
  const toVX = (v) => pL + (v / vMax) * pW;
  const toPY = (p) => H - pB - (p / pMax) * pH;

  ctx.strokeStyle = col.grid; ctx.lineWidth = 1;
  [0.25, 0.5, 0.75, 1.0].forEach((f) => {
    const yy = pT + (1 - f) * pH;
    ctx.beginPath(); ctx.moveTo(pL, yy); ctx.lineTo(pR, yy); ctx.stroke();
  });
  ctx.strokeStyle = col.axis; ctx.lineWidth = 1.2;
  ctx.beginPath(); ctx.moveTo(pL, pT); ctx.lineTo(pL, H - pB); ctx.lineTo(pR, H - pB); ctx.stroke();

  // Cycle closed loop shaded area (net work W)
  const pts12 = [], pts23 = [], pts34 = [], pts41 = [];
  const N = 48;
  for (let i = 0; i <= N; i++) {
    const t = i / N;
    const v12 = V1 + (V2 - V1) * t;
    pts12.push([toVX(v12), toPY(T1 / v12)]);
    const v23 = V2 + (V3 - V2) * t;
    pts23.push([toVX(v23), toPY(P2 * Math.pow(V2 / v23, g))]);
    const v34 = V3 + (V4 - V3) * t;
    pts34.push([toVX(v34), toPY(T2 / v34)]);
    const v41 = V4 + (V1 - V4) * t;
    pts41.push([toVX(v41), toPY(P4 * Math.pow(V4 / v41, g))]);
  }
  ctx.fillStyle = state.resolvedTheme === 'dark' ? 'rgba(52,211,153,0.16)' : 'rgba(5,150,105,0.12)';
  ctx.beginPath();
  pts12.forEach((pt, idx) => idx === 0 ? ctx.moveTo(pt[0], pt[1]) : ctx.lineTo(pt[0], pt[1]));
  pts23.forEach((pt) => ctx.lineTo(pt[0], pt[1]));
  pts34.forEach((pt) => ctx.lineTo(pt[0], pt[1]));
  pts41.forEach((pt) => ctx.lineTo(pt[0], pt[1]));
  ctx.closePath();
  ctx.fill();

  const drawSeg = (arr, color, dash) => {
    ctx.strokeStyle = color; ctx.lineWidth = 2.4;
    if (dash) ctx.setLineDash(dash); else ctx.setLineDash([]);
    ctx.beginPath();
    arr.forEach((pt, idx) => idx === 0 ? ctx.moveTo(pt[0], pt[1]) : ctx.lineTo(pt[0], pt[1]));
    ctx.stroke();
    ctx.setLineDash([]);
  };
  drawSeg(pts12, col.c4);
  drawSeg(pts23, col.c3, [5, 3]);
  drawSeg(pts34, col.c2);
  drawSeg(pts41, col.c3, [5, 3]);

  // Vertices 1,2,3,4
  const verts = [
    { x: toVX(V1), y: toPY(P1), lbl: '1', dx: -12, dy: -6 },
    { x: toVX(V2), y: toPY(P2), lbl: '2', dx: 7, dy: -6 },
    { x: toVX(V3), y: toPY(P3), lbl: '3', dx: 7, dy: 4 },
    { x: toVX(V4), y: toPY(P4), lbl: '4', dx: -13, dy: 12 },
  ];
  ctx.font = '600 11px "Google Sans", "Noto Sans SC", sans-serif';
  verts.forEach((v) => {
    ctx.fillStyle = col.text;
    ctx.beginPath(); ctx.arc(v.x, v.y, 3.6, 0, Math.PI * 2); ctx.fill();
    ctx.fillText(v.lbl, v.x + v.dx, v.y + v.dy);
  });

  ctx.fillStyle = col.text; ctx.font = '600 12px "Google Sans", "Noto Sans SC", sans-serif';
  ctx.fillText('p–V 图（面积 = 净功 W）', pL + 4, 21);
  ctx.font = '11px "Google Sans", "Noto Sans SC", sans-serif';
  ctx.fillStyle = col.c4; ctx.fillText('━━ T₁ 等温', pR - 146, 21);
  ctx.fillStyle = col.c2; ctx.fillText('━━ T₂ 等温', pR - 72, 21);
  ctx.fillStyle = col.muted;
  ctx.fillText('V / V₁', pR - 36, H - 14);
  ctx.fillText('p', pL - 18, pT + 10);

  // Divider
  ctx.strokeStyle = col.grid; ctx.lineWidth = 1;
  ctx.beginPath(); ctx.moveTo(432, 18); ctx.lineTo(432, H - 18); ctx.stroke();

  // Right panel: T-S rectangle
  const sL = 472, sR = W - 26, sT = 36, sB = 38;
  const sW = sR - sL, sH = H - sT - sB;
  const sMax = Math.log(5.0) * 1.25;
  const tMax = 960;
  const toSX = (s) => sL + ((0.18 + s) / (0.18 + sMax)) * sW;
  const toTY = (t) => H - sB - (t / tMax) * sH;

  ctx.strokeStyle = col.grid; ctx.lineWidth = 1;
  [300, 600, 900].forEach((tk) => {
    const yy = toTY(tk);
    ctx.beginPath(); ctx.moveTo(sL, yy); ctx.lineTo(sR, yy); ctx.stroke();
    ctx.fillStyle = col.muted; ctx.font = '10.5px "Google Sans", monospace';
    ctx.fillText(String(tk), sL - 30, yy + 3.5);
  });
  ctx.strokeStyle = col.axis; ctx.lineWidth = 1.2;
  ctx.beginPath(); ctx.moveTo(sL, sT); ctx.lineTo(sL, H - sB); ctx.lineTo(sR, H - sB); ctx.stroke();

  const xA = toSX(0), xB = toSX(dS);
  const yT1 = toTY(T1), yT2 = toTY(T2), y0 = toTY(0);

  // Rejected heat Q2 box
  ctx.fillStyle = state.resolvedTheme === 'dark' ? 'rgba(138,180,248,0.14)' : 'rgba(26,115,232,0.11)';
  ctx.fillRect(xA, yT2, xB - xA, y0 - yT2);
  // Net work W box
  ctx.fillStyle = state.resolvedTheme === 'dark' ? 'rgba(52,211,153,0.22)' : 'rgba(5,150,105,0.16)';
  ctx.fillRect(xA, yT1, xB - xA, yT2 - yT1);

  // Rectangle sides colored matching p-V
  ctx.lineWidth = 2.5;
  ctx.strokeStyle = col.c4; ctx.beginPath(); ctx.moveTo(xA, yT1); ctx.lineTo(xB, yT1); ctx.stroke();
  ctx.strokeStyle = col.c2; ctx.beginPath(); ctx.moveTo(xA, yT2); ctx.lineTo(xB, yT2); ctx.stroke();
  ctx.strokeStyle = col.c3; ctx.setLineDash([5, 3]);
  ctx.beginPath(); ctx.moveTo(xB, yT1); ctx.lineTo(xB, yT2); ctx.moveTo(xA, yT2); ctx.lineTo(xA, yT1); ctx.stroke();
  ctx.setLineDash([]);

  ctx.font = '600 11.5px "Google Sans", "Noto Sans SC", sans-serif';
  ctx.fillStyle = col.c1;
  ctx.fillText('W = (T₁−T₂)ΔS', (xA + xB) * 0.5 - 42, (yT1 + yT2) * 0.5 + 4);
  ctx.fillStyle = col.c2;
  ctx.fillText('Q₂ = T₂ΔS', (xA + xB) * 0.5 - 30, (yT2 + y0) * 0.5 + 4);

  ctx.fillStyle = col.text; ctx.font = '600 12px "Google Sans", "Noto Sans SC", sans-serif';
  ctx.fillText('T–S 图（效率 = W / Q₁）', sL + 4, 21);
  ctx.fillStyle = col.muted; ctx.font = '11px "Google Sans", "Noto Sans SC", sans-serif';
  ctx.fillText('ΔS / nR', sR - 46, H - 14);
  ctx.fillText('T (K)', sL - 30, sT - 6);
}

/* --- LAB 2: VAN DER WAALS REDUCED ISOTHERM & MAXWELL EQUAL-AREA --- */
function vdwPr(vr, Tr) {
  return (8 * Tr) / (3 * vr - 1) - 3 / (vr * vr);
}
function vdwDpDv(vr, Tr) {
  const d = 3 * vr - 1;
  return (-24 * Tr) / (d * d) + 6 / (vr * vr * vr);
}
function vdwIntegral(v1, v2, Tr, ps) {
  return (8 * Tr / 3) * Math.log((3 * v2 - 1) / (3 * v1 - 1)) + 3 * (1 / v2 - 1 / v1) - ps * (v2 - v1);
}
function solveVdwMaxwell(Tr) {
  if (Tr >= 0.9995) return null;
  // Find spinodal extrema vMin < 1 < vMax where dp/dv = 0
  let lo = 0.345, hi = 1.0;
  for (let i = 0; i < 45; i++) {
    const mid = 0.5 * (lo + hi);
    if (vdwDpDv(mid, Tr) < 0) lo = mid; else hi = mid;
  }
  const vMin = 0.5 * (lo + hi);
  lo = 1.0; hi = 8.0;
  for (let i = 0; i < 45; i++) {
    const mid = 0.5 * (lo + hi);
    if (vdwDpDv(mid, Tr) > 0) lo = mid; else hi = mid;
  }
  const vMax = 0.5 * (lo + hi);
  const pMin = Math.max(0.001, vdwPr(vMin, Tr));
  const pMax = vdwPr(vMax, Tr);

  const findRoots = (ps) => {
    // Liquid root in (0.34, vMin)
    let a = 0.3401, b = vMin;
    for (let i = 0; i < 45; i++) {
      const m = 0.5 * (a + b);
      if (vdwPr(m, Tr) > ps) a = m; else b = m;
    }
    const vL = 0.5 * (a + b);
    // Middle root in (vMin, vMax)
    a = vMin; b = vMax;
    for (let i = 0; i < 45; i++) {
      const m = 0.5 * (a + b);
      if (vdwPr(m, Tr) < ps) a = m; else b = m;
    }
    const vM = 0.5 * (a + b);
    // Gas root in (vMax, 60)
    a = vMax; b = 60;
    for (let i = 0; i < 48; i++) {
      const m = 0.5 * (a + b);
      if (vdwPr(m, Tr) > ps) a = m; else b = m;
    }
    const vG = 0.5 * (a + b);
    return { vL, vM, vG };
  };

  let pLo = pMin + 1e-5, pHi = pMax - 1e-5;
  for (let i = 0; i < 46; i++) {
    const pm = 0.5 * (pLo + pHi);
    const { vL, vG } = findRoots(pm);
    if (vdwIntegral(vL, vG, Tr, pm) > 0) pLo = pm; else pHi = pm;
  }
  const ps = 0.5 * (pLo + pHi);
  const { vL, vM, vG } = findRoots(ps);
  const s1 = -vdwIntegral(vL, vM, Tr, ps);
  const s2 = vdwIntegral(vM, vG, Tr, ps);
  return { ps, vL, vM, vG, vMin, vMax, s1, s2 };
}

function drawVdwLab() {
  const canvas = document.getElementById('vdwCanvas');
  if (!canvas) return;
  const trEl = document.getElementById('vdwTr');
  const vrEl = document.getElementById('vdwVr');
  syncRangeFill(trEl);
  syncRangeFill(vrEl);
  const Tr = parseFloat(trEl.value);
  const vrProbe = vdwHoverVr != null ? vdwHoverVr : parseFloat(vrEl.value);
  document.getElementById('vdwTrVal').textContent = Tr.toFixed(2);
  document.getElementById('vdwVrVal').textContent = vrProbe.toFixed(2);

  const col = getLabColors();
  const mw = solveVdwMaxwell(Tr);
  const pProbe = vdwPr(vrProbe, Tr);

  let regime = '超临界均匀流体 (T_r ≥ 1)';
  if (mw) {
    if (vrProbe <= mw.vL) regime = '稳定液相 (∂p/∂v < 0)';
    else if (vrProbe < mw.vMin) regime = '亚稳过热液体 (液相过冷/过热)';
    else if (vrProbe <= mw.vMax) regime = '力学不稳定区 (∂p/∂v > 0)';
    else if (vrProbe < mw.vG) regime = '亚稳过冷蒸汽';
    else regime = '稳定气相 (∂p/∂v < 0)';
  }
  const mwHtml = mw
    ? '<strong>饱和蒸汽压 p_s：</strong><span style="color:' + col.c1 + ';font-weight:600">' + mw.ps.toFixed(3) + ' p_c</span> · ' +
      'v_L=' + mw.vL.toFixed(2) + ', v_G=' + mw.vG.toFixed(2) + '<br>' +
      '<strong>等面积检验：</strong>S₁ = ' + mw.s1.toFixed(4) + ' · S₂ = ' + mw.s2.toFixed(4)
    : '<strong>临界/超临界态：</strong>无气液相变，等温线单调下降 (∂p/∂v ≤ 0)';

  document.getElementById('vdwReadout').innerHTML =
    mwHtml + '<br>' +
    '<strong>探针 (v_r=' + vrProbe.toFixed(2) + ')：</strong>p_r = ' + pProbe.toFixed(3) + ' · <span style="color:' + col.c2 + ';font-weight:600">' + regime + '</span>';

  const { ctx, W, H } = setupHiDpiCanvas(canvas, 760, 290);
  ctx.clearRect(0, 0, W, H);
  ctx.fillStyle = col.bg;
  ctx.fillRect(0, 0, W, H);

  const padL = 54, padR = 26, padT = 36, padB = 38;
  const plotW = W - padL - padR, plotH = H - padT - padB;
  const vMinPlot = 0.42, vMaxPlot = 4.6;
  const pMinPlot = 0.0, pMaxPlot = 1.65;
  const toX = (v) => padL + ((v - vMinPlot) / (vMaxPlot - vMinPlot)) * plotW;
  const toY = (p) => H - padB - ((p - pMinPlot) / (pMaxPlot - pMinPlot)) * plotH;

  // Grid
  ctx.strokeStyle = col.grid; ctx.lineWidth = 1;
  ctx.font = '10.5px "Google Sans", monospace';
  [0, 0.5, 1.0, 1.5].forEach((pv) => {
    const yy = toY(pv);
    ctx.beginPath(); ctx.moveTo(padL, yy); ctx.lineTo(W - padR, yy); ctx.stroke();
    ctx.fillStyle = col.muted; ctx.fillText(pv.toFixed(1), padL - 28, yy + 3.5);
  });
  [1, 2, 3, 4].forEach((vv) => {
    const xx = toX(vv);
    ctx.beginPath(); ctx.moveTo(xx, padT); ctx.lineTo(xx, H - padB); ctx.stroke();
    ctx.fillStyle = col.muted; ctx.fillText(String(vv), xx - 3, H - 15);
  });

  ctx.strokeStyle = col.axis; ctx.lineWidth = 1.2;
  ctx.beginPath(); ctx.moveTo(padL, padT); ctx.lineTo(padL, H - padB); ctx.lineTo(W - padR, H - padB); ctx.stroke();

  ctx.save();
  ctx.beginPath(); ctx.rect(padL, padT, plotW, plotH); ctx.clip();

  // Reference critical isotherm T_r = 1
  ctx.strokeStyle = col.muted; ctx.lineWidth = 1.2; ctx.setLineDash([5, 4]); ctx.globalAlpha = 0.55;
  ctx.beginPath();
  let st = false;
  for (let i = 0; i <= 260; i++) {
    const v = vMinPlot + (i / 260) * (vMaxPlot - vMinPlot);
    const p = vdwPr(v, 1.0);
    if (p > pMaxPlot + 0.3 || p < -0.2) continue;
    if (!st) { ctx.moveTo(toX(v), toY(p)); st = true; } else ctx.lineTo(toX(v), toY(p));
  }
  ctx.stroke(); ctx.setLineDash([]); ctx.globalAlpha = 1;

  // Equal-area shading S1 & S2
  if (mw) {
    // S1 below p_s: vL -> vM
    ctx.fillStyle = state.resolvedTheme === 'dark' ? 'rgba(138,180,248,0.22)' : 'rgba(26,115,232,0.16)';
    ctx.beginPath();
    ctx.moveTo(toX(mw.vL), toY(mw.ps));
    for (let i = 0; i <= 80; i++) {
      const v = mw.vL + (i / 80) * (mw.vM - mw.vL);
      ctx.lineTo(toX(v), toY(vdwPr(v, Tr)));
    }
    ctx.lineTo(toX(mw.vM), toY(mw.ps));
    ctx.closePath(); ctx.fill();

    // S2 above p_s: vM -> vG
    ctx.fillStyle = state.resolvedTheme === 'dark' ? 'rgba(52,211,153,0.22)' : 'rgba(5,150,105,0.17)';
    ctx.beginPath();
    ctx.moveTo(toX(mw.vM), toY(mw.ps));
    for (let i = 0; i <= 90; i++) {
      const v = mw.vM + (i / 90) * (Math.min(vMaxPlot, mw.vG) - mw.vM);
      ctx.lineTo(toX(v), toY(vdwPr(v, Tr)));
    }
    ctx.lineTo(toX(Math.min(vMaxPlot, mw.vG)), toY(mw.ps));
    ctx.closePath(); ctx.fill();
  }

  // Draw isotherm piecewise colored by stability
  const plotRange = (vStart, vEnd, color, dash, lw) => {
    if (vEnd <= vStart) return;
    ctx.strokeStyle = color; ctx.lineWidth = lw || 2.5;
    if (dash) ctx.setLineDash(dash); else ctx.setLineDash([]);
    ctx.beginPath();
    let started = false;
    const steps = 100;
    for (let i = 0; i <= steps; i++) {
      const v = vStart + (i / steps) * (vEnd - vStart);
      if (v < vMinPlot || v > vMaxPlot) continue;
      const p = vdwPr(v, Tr);
      if (p > pMaxPlot + 0.5 || p < -0.4) continue;
      if (!started) { ctx.moveTo(toX(v), toY(p)); started = true; }
      else ctx.lineTo(toX(v), toY(p));
    }
    ctx.stroke();
    ctx.setLineDash([]);
  };

  if (mw) {
    plotRange(vMinPlot, mw.vL, col.c2, null, 2.5);
    plotRange(mw.vL, mw.vMin, col.c3, [5, 3], 2.1);
    plotRange(mw.vMin, mw.vMax, col.c4, [2.5, 3], 2.0);
    plotRange(mw.vMax, mw.vG, col.c3, [5, 3], 2.1);
    plotRange(mw.vG, vMaxPlot, col.c2, null, 2.5);

    // Horizontal Maxwell tie-line
    ctx.strokeStyle = col.c1; ctx.lineWidth = 2.6;
    ctx.beginPath();
    ctx.moveTo(toX(mw.vL), toY(mw.ps));
    ctx.lineTo(toX(Math.min(vMaxPlot, mw.vG)), toY(mw.ps));
    ctx.stroke();
    ctx.fillStyle = col.c1;
    ctx.beginPath(); ctx.arc(toX(mw.vL), toY(mw.ps), 4.2, 0, Math.PI * 2); ctx.fill();
    if (mw.vG <= vMaxPlot) {
      ctx.beginPath(); ctx.arc(toX(mw.vG), toY(mw.ps), 4.2, 0, Math.PI * 2); ctx.fill();
    }
  } else {
    plotRange(vMinPlot, vMaxPlot, col.c1, null, 2.6);
  }

  // Critical point C(1, 1)
  ctx.fillStyle = col.text;
  ctx.beginPath(); ctx.arc(toX(1), toY(1), 3.8, 0, Math.PI * 2); ctx.fill();

  // Active probe crosshair & dot
  if (pProbe >= pMinPlot - 0.1 && pProbe <= pMaxPlot + 0.1) {
    ctx.strokeStyle = col.c5; ctx.lineWidth = 1.2; ctx.setLineDash([3, 3]);
    ctx.beginPath(); ctx.moveTo(toX(vrProbe), padT); ctx.lineTo(toX(vrProbe), H - padB); ctx.stroke();
    ctx.setLineDash([]);
    ctx.fillStyle = col.c5;
    ctx.beginPath(); ctx.arc(toX(vrProbe), toY(pProbe), 5.0, 0, Math.PI * 2); ctx.fill();
  }
  ctx.restore();

  // Labels & Legend
  ctx.fillStyle = col.text; ctx.font = '600 12px "Google Sans", "Noto Sans SC", sans-serif';
  ctx.fillText('约化等温线 p_r(v_r)', padL + 4, 21);
  ctx.font = '11px "Google Sans", "Noto Sans SC", sans-serif';
  ctx.fillStyle = col.c1; ctx.fillText('━━ 饱和共存 p_s', W - 306, 21);
  ctx.fillStyle = col.c3; ctx.fillText('┅ 亚稳态', W - 196, 21);
  ctx.fillStyle = col.c4; ctx.fillText('⋯ 不稳定 (∂p/∂v>0)', W - 126, 21);
  ctx.fillStyle = col.muted;
  ctx.fillText('C (1,1)', toX(1) + 7, toY(1) - 6);
  ctx.fillText('v / v_c', W - 56, H - 15);
  ctx.fillText('p / p_c', 8, padT + 10);
}

/* --- LAB 3: MAXWELL SPEED DISTRIBUTION VS EFFUSIVE BEAM --- */
function setMwGas(mass, name) {
  const mEl = document.getElementById('mwMass');
  if (mEl) mEl.value = String(mass);
  document.querySelectorAll('#mwGasGrid .orb-btn').forEach((b) => {
    b.classList.toggle('active', Number(b.dataset.m) === mass);
  });
  const el = document.getElementById('mwGasVal');
  if (el) el.textContent = name + ' (' + mass + ' g/mol)';
  drawMaxwellLab();
}

function drawMaxwellLab() {
  const canvas = document.getElementById('mwCanvas');
  if (!canvas) return;
  const tEl = document.getElementById('mwTemp');
  const mEl = document.getElementById('mwMass');
  syncRangeFill(tEl);
  syncRangeFill(mEl);
  const T = parseFloat(tEl.value);
  const M = parseFloat(mEl.value); // g/mol
  document.getElementById('mwTempVal').textContent = Math.round(T) + ' K';
  document.getElementById('mwMassVal').textContent = Math.round(M) + ' g/mol';
  const presetMap = { 2: 'H₂', 4: 'He', 28: 'N₂', 32: 'O₂', 40: 'Ar' };
  const gVal = document.getElementById('mwGasVal');
  if (gVal) gVal.textContent = (presetMap[Math.round(M)] || '自定义') + ' (' + Math.round(M) + ' g/mol)';
  document.querySelectorAll('#mwGasGrid .orb-btn').forEach((b) => {
    b.classList.toggle('active', Number(b.dataset.m) === Math.round(M));
  });

  const R = 8.3144626;
  const alpha = (M * 1e-3) / (2 * R * T); // m / (2 k T)
  const vm = Math.sqrt(1 / alpha);
  const vbar = vm * Math.sqrt(4 / Math.PI);
  const vs = vm * Math.sqrt(1.5); // also peak of effusive beam!

  const fBulk = (v) => 4 * Math.PI * Math.pow(alpha / Math.PI, 1.5) * v * v * Math.exp(-alpha * v * v);
  const fBeam = (v) => 2 * alpha * alpha * v * v * v * Math.exp(-alpha * v * v);

  const col = getLabColors();
  let probeLine = '<strong>平均动能对比：</strong>容器内 3/2 kT · 分子束 <span style="color:' + col.c3 + ';font-weight:600">2 kT (+33%)</span>';
  if (mwHoverV != null) {
    probeLine =
      '<strong>探针 v=' + Math.round(mwHoverV) + ' m/s：</strong>f(v)=' + (fBulk(mwHoverV) * 1e3).toFixed(2) +
      ' · f_束=' + (fBeam(mwHoverV) * 1e3).toFixed(2) + ' (×10⁻³ s/m)';
  }
  document.getElementById('mwReadout').innerHTML =
    '<strong>v_m：</strong><span style="color:' + col.c1 + ';font-weight:600">' + Math.round(vm) + ' m/s</span> · ' +
    '<strong>v̄：</strong>' + Math.round(vbar) + ' · ' +
    '<strong>v_s (=v_m,束)：</strong><span style="color:' + col.c3 + ';font-weight:600">' + Math.round(vs) + ' m/s</span><br>' +
    '<strong>速度比：</strong>v_m : v̄ : v_s = 1 : 1.128 : 1.225<br>' +
    probeLine;

  const { ctx, W, H } = setupHiDpiCanvas(canvas, 760, 290);
  ctx.clearRect(0, 0, W, H);
  ctx.fillStyle = col.bg;
  ctx.fillRect(0, 0, W, H);

  const padL = 52, padR = 26, padT = 38, padB = 38;
  const plotW = W - padL - padR, plotH = H - padT - padB;
  const vMaxPlot = Math.max(1800, Math.ceil((vs * 2.55) / 500) * 500);
  const yPeak = Math.max(fBulk(vm), fBeam(vs)) * 1.16;
  const toX = (v) => padL + (v / vMaxPlot) * plotW;
  const toY = (y) => H - padB - (y / yPeak) * plotH;

  ctx.strokeStyle = col.grid; ctx.lineWidth = 1;
  [0.25, 0.5, 0.75, 1.0].forEach((f) => {
    const yy = padT + (1 - f) * plotH;
    ctx.beginPath(); ctx.moveTo(padL, yy); ctx.lineTo(W - padR, yy); ctx.stroke();
  });
  ctx.strokeStyle = col.axis; ctx.lineWidth = 1.2;
  ctx.beginPath(); ctx.moveTo(padL, padT); ctx.lineTo(padL, H - padB); ctx.lineTo(W - padR, H - padB); ctx.stroke();

  // Fill bulk distribution
  ctx.fillStyle = state.resolvedTheme === 'dark' ? 'rgba(52,211,153,0.16)' : 'rgba(5,150,105,0.12)';
  ctx.beginPath();
  ctx.moveTo(toX(0), toY(0));
  for (let i = 0; i <= 200; i++) {
    const v = (i / 200) * vMaxPlot;
    ctx.lineTo(toX(v), toY(fBulk(v)));
  }
  ctx.lineTo(toX(vMaxPlot), toY(0));
  ctx.closePath(); ctx.fill();

  // Fill effusive beam distribution
  ctx.fillStyle = state.resolvedTheme === 'dark' ? 'rgba(251,191,36,0.13)' : 'rgba(217,119,6,0.10)';
  ctx.beginPath();
  ctx.moveTo(toX(0), toY(0));
  for (let i = 0; i <= 200; i++) {
    const v = (i / 200) * vMaxPlot;
    ctx.lineTo(toX(v), toY(fBeam(v)));
  }
  ctx.lineTo(toX(vMaxPlot), toY(0));
  ctx.closePath(); ctx.fill();

  // Curves
  ctx.strokeStyle = col.c1; ctx.lineWidth = 2.5;
  ctx.beginPath();
  for (let i = 0; i <= 200; i++) {
    const v = (i / 200) * vMaxPlot;
    if (i === 0) ctx.moveTo(toX(v), toY(fBulk(v))); else ctx.lineTo(toX(v), toY(fBulk(v)));
  }
  ctx.stroke();

  ctx.strokeStyle = col.c3; ctx.lineWidth = 2.4; ctx.setLineDash([6, 3]);
  ctx.beginPath();
  for (let i = 0; i <= 200; i++) {
    const v = (i / 200) * vMaxPlot;
    if (i === 0) ctx.moveTo(toX(v), toY(fBeam(v))); else ctx.lineTo(toX(v), toY(fBeam(v)));
  }
  ctx.stroke();
  ctx.setLineDash([]);

  // Characteristic speed markers
  const marks = [
    { v: vm, lbl: 'v_m', y: fBulk(vm), c: col.c1 },
    { v: vbar, lbl: 'v̄', y: fBulk(vbar), c: col.c2 },
    { v: vs, lbl: 'v_s', y: fBeam(vs), c: col.c3 },
  ];
  ctx.font = '600 11px "Google Sans", "Noto Sans SC", sans-serif';
  marks.forEach((m, idx) => {
    const xx = toX(m.v);
    ctx.strokeStyle = m.c; ctx.lineWidth = 1.2; ctx.setLineDash([3, 3]);
    ctx.beginPath(); ctx.moveTo(xx, toY(m.y)); ctx.lineTo(xx, H - padB); ctx.stroke();
    ctx.setLineDash([]);
    ctx.fillStyle = m.c;
    ctx.beginPath(); ctx.arc(xx, toY(m.y), 3.8, 0, Math.PI * 2); ctx.fill();
    ctx.fillText(m.lbl, xx - 8, toY(m.y) - 8 - idx * 2);
  });

  // Hover probe
  if (mwHoverV != null && mwHoverV <= vMaxPlot) {
    const px = toX(mwHoverV);
    ctx.strokeStyle = col.c5; ctx.lineWidth = 1.2; ctx.setLineDash([3, 3]);
    ctx.beginPath(); ctx.moveTo(px, padT); ctx.lineTo(px, H - padB); ctx.stroke();
    ctx.setLineDash([]);
    ctx.fillStyle = col.c1; ctx.beginPath(); ctx.arc(px, toY(fBulk(mwHoverV)), 4.5, 0, Math.PI * 2); ctx.fill();
    ctx.fillStyle = col.c3; ctx.beginPath(); ctx.arc(px, toY(fBeam(mwHoverV)), 4.5, 0, Math.PI * 2); ctx.fill();
  }

  // Axis ticks & legend
  ctx.fillStyle = col.muted; ctx.font = '10.5px "Google Sans", monospace';
  const tickStep = vMaxPlot > 4000 ? 1000 : 500;
  for (let v = 0; v <= vMaxPlot; v += tickStep) {
    if (toX(v) < W - 78) ctx.fillText(String(v), toX(v) - 10, H - 15);
  }
  ctx.fillText('v (m/s)', W - 54, H - 15);
  ctx.fillStyle = col.text; ctx.font = '600 12px "Google Sans", "Noto Sans SC", sans-serif';
  ctx.fillText('归一化速率概率密度', padL + 4, 21);
  ctx.font = '11px "Google Sans", "Noto Sans SC", sans-serif';
  ctx.fillStyle = col.c1; ctx.fillText('━━ 容器内 f(v) ∝ v²e^(−αv²)', W - 332, 21);
  ctx.fillStyle = col.c3; ctx.fillText('┅ 泻流束 f_束(v) ∝ v³e^(−αv²)', W - 166, 21);
}

/* --- LAB 4: QUANTUM FREEZE-OUT HEAT CAPACITY (DIATOMIC + EINSTEIN/DEBYE) --- */
function setHeatCapMode(mode) {
  hcMode = mode;
  document.querySelectorAll('#hcModeGrid .orb-btn').forEach((b) => {
    b.classList.toggle('active', b.dataset.hcmode === mode);
  });
  const isDia = mode === 'diatomic';
  document.getElementById('hcModeVal').textContent = isDia ? '双原子理想气体' : '固体热容 (爱因斯坦 vs 德拜)';
  document.getElementById('hcRowTr').hidden = !isDia;
  document.getElementById('hcRowTv').hidden = !isDia;
  document.getElementById('hcProbeLbl').textContent = isDia ? '探针温度 T' : '探针约化温度 T / θ';
  drawHeatCapLab();
}

function calcRotCv(T, Tr) {
  const b = Tr / T;
  if (b < 0.03) return 1.0;
  let Z = 0, E1 = 0, E2 = 0;
  const maxL = Math.min(90, Math.max(25, Math.ceil(6 / Math.sqrt(b))));
  for (let l = 0; l <= maxL; l++) {
    const g = 2 * l + 1;
    const e = l * (l + 1);
    const ex = -b * e;
    if (ex < -60) break;
    const w = g * Math.exp(ex);
    Z += w;
    E1 += w * e;
    E2 += w * e * e;
  }
  const meanE = E1 / Z;
  return b * b * (E2 / Z - meanE * meanE);
}

function calcVibCv(T, Tv) {
  const x = Tv / T;
  if (x > 55) return 0;
  if (x < 1e-4) return 1;
  const ex = Math.exp(x);
  return (x * x * ex) / ((ex - 1) * (ex - 1));
}

function calcDebyeCv(tau) {
  // tau = T / theta_D; returns C_V / (3 N k)
  if (tau <= 0.001) return (4 * Math.pow(Math.PI, 4) / 5) * Math.pow(tau, 3);
  const xm = 1 / tau;
  const N = 48; // Simpson's rule on [0, xm]
  const h = xm / N;
  const integrand = (y) => {
    if (y < 1e-5) return y * y;
    if (y > 60) return 0;
    const ey = Math.exp(y);
    return (Math.pow(y, 4) * ey) / ((ey - 1) * (ey - 1));
  };
  let sum = integrand(0) + integrand(xm);
  for (let i = 1; i < N; i++) {
    sum += (i % 2 === 0 ? 2 : 4) * integrand(i * h);
  }
  return 3 * Math.pow(tau, 3) * (sum * h / 3);
}

function drawHeatCapLab() {
  const canvas = document.getElementById('hcCanvas');
  if (!canvas) return;
  const trEl = document.getElementById('hcTr');
  const tvEl = document.getElementById('hcTv');
  const pEl = document.getElementById('hcProbe');
  syncRangeFill(trEl);
  syncRangeFill(tvEl);
  syncRangeFill(pEl);

  const col = getLabColors();
  const { ctx, W, H } = setupHiDpiCanvas(canvas, 760, 290);
  ctx.clearRect(0, 0, W, H);
  ctx.fillStyle = col.bg;
  ctx.fillRect(0, 0, W, H);

  const padL = 54, padR = 26, padT = 38, padB = 38;
  const plotW = W - padL - padR, plotH = H - padT - padB;
  const frac = hcHoverFrac != null ? hcHoverFrac : parseFloat(pEl.value) / 100;

  if (hcMode === 'diatomic') {
    const Tr = parseFloat(trEl.value);
    const Tv = parseFloat(tvEl.value);
    document.getElementById('hcTrVal').textContent = Math.round(Tr) + ' K';
    document.getElementById('hcTvVal').textContent = Math.round(Tv) + ' K';

    // Log10(T) from 1 (10 K) to 4.3 (~20000 K)
    const logMin = 1.0, logMax = 4.3;
    const Tprobe = Math.pow(10, logMin + frac * (logMax - logMin));
    document.getElementById('hcProbeVal').textContent = Math.round(Tprobe) + ' K';

    const cvRot = calcRotCv(Tprobe, Tr);
    const cvVib = calcVibCv(Tprobe, Tv);
    const cvTot = 1.5 + cvRot + cvVib;
    const stage = cvTot < 1.75 ? '仅平动激发 (转/振均冻结)' : cvTot < 2.7 ? '平动 + 转动激发 (振动冻结)' : '平动 + 转动 + 振动全激发';

    document.getElementById('hcReadout').innerHTML =
      '<strong>T = ' + Math.round(Tprobe) + ' K：</strong><span style="color:' + col.c1 + ';font-weight:600">C_V / Nk = ' + cvTot.toFixed(2) + '</span><br>' +
      '<strong>分量：</strong>平动 1.50 + 转动 ' + cvRot.toFixed(2) + ' + 振动 ' + cvVib.toFixed(2) + '<br>' +
      '<strong>状态：</strong><span style="color:' + col.c2 + ';font-weight:600">' + stage + '</span>';

    const toX = (T) => padL + ((Math.log10(T) - logMin) / (logMax - logMin)) * plotW;
    const toY = (v) => H - padB - ((v - 1.0) / 3.0) * plotH;

    // Plateau guides 3/2, 5/2, 7/2
    ctx.strokeStyle = col.grid; ctx.lineWidth = 1;
    [1.5, 2.5, 3.5].forEach((lv) => {
      const yy = toY(lv);
      ctx.beginPath(); ctx.moveTo(padL, yy); ctx.lineTo(W - padR, yy); ctx.stroke();
      ctx.fillStyle = col.muted; ctx.font = '10.5px "Google Sans", monospace';
      ctx.fillText(lv === 1.5 ? '3/2' : lv === 2.5 ? '5/2' : '7/2', padL - 28, yy + 3.5);
    });
    [10, 100, 1000, 10000].forEach((tk) => {
      const xx = toX(tk);
      ctx.beginPath(); ctx.moveTo(xx, padT); ctx.lineTo(xx, H - padB); ctx.stroke();
      if (xx < W - 82) {
        ctx.fillStyle = col.muted; ctx.fillText(tk >= 1000 ? (tk / 1000) + 'kK' : tk + 'K', xx - 12, H - 15);
      }
    });

    ctx.strokeStyle = col.axis; ctx.lineWidth = 1.2;
    ctx.beginPath(); ctx.moveTo(padL, padT); ctx.lineTo(padL, H - padB); ctx.lineTo(W - padR, H - padB); ctx.stroke();

    // Theta_r and Theta_v markers
    [
      { T: Tr, lbl: 'θ_r', c: col.c2 },
      { T: Tv, lbl: 'θ_v', c: col.c3 },
    ].forEach((m) => {
      if (m.T >= 10 && m.T <= 20000) {
        const xx = toX(m.T);
        ctx.strokeStyle = m.c; ctx.lineWidth = 1.2; ctx.setLineDash([4, 3]);
        ctx.beginPath(); ctx.moveTo(xx, padT); ctx.lineTo(xx, H - padB); ctx.stroke();
        ctx.setLineDash([]);
        ctx.fillStyle = m.c; ctx.font = '600 11px "Google Sans", sans-serif';
        ctx.fillText(m.lbl, xx + 4, padT + 13);
      }
    });

    // Shaded area + total C_V curve
    ctx.fillStyle = state.resolvedTheme === 'dark' ? 'rgba(52,211,153,0.16)' : 'rgba(5,150,105,0.12)';
    ctx.beginPath();
    ctx.moveTo(padL, H - padB);
    for (let i = 0; i <= 220; i++) {
      const T = Math.pow(10, logMin + (i / 220) * (logMax - logMin));
      const cv = 1.5 + calcRotCv(T, Tr) + calcVibCv(T, Tv);
      ctx.lineTo(toX(T), toY(cv));
    }
    ctx.lineTo(W - padR, H - padB);
    ctx.closePath(); ctx.fill();

    ctx.strokeStyle = col.c1; ctx.lineWidth = 2.6;
    ctx.beginPath();
    for (let i = 0; i <= 220; i++) {
      const T = Math.pow(10, logMin + (i / 220) * (logMax - logMin));
      const cv = 1.5 + calcRotCv(T, Tr) + calcVibCv(T, Tv);
      if (i === 0) ctx.moveTo(toX(T), toY(cv)); else ctx.lineTo(toX(T), toY(cv));
    }
    ctx.stroke();

    // Probe
    const px = toX(Tprobe), py = toY(cvTot);
    ctx.strokeStyle = col.c5; ctx.lineWidth = 1.2; ctx.setLineDash([3, 3]);
    ctx.beginPath(); ctx.moveTo(px, padT); ctx.lineTo(px, H - padB); ctx.stroke();
    ctx.setLineDash([]);
    ctx.fillStyle = col.c5; ctx.beginPath(); ctx.arc(px, py, 5.0, 0, Math.PI * 2); ctx.fill();

    ctx.fillStyle = col.text; ctx.font = '600 12px "Google Sans", "Noto Sans SC", sans-serif';
    ctx.fillText('双原子理想气体 C_V / Nk（对数温标）', padL + 4, 21);
    ctx.fillStyle = col.muted; ctx.font = '11px "Google Sans", "Noto Sans SC", sans-serif';
    ctx.fillText('T (log₁₀)', W - 58, H - 15);
  } else {
    // Solid mode: Einstein vs Debye vs Dulong-Petit vs Debye T^3 asymptote
    const tauMax = 1.6;
    const tau = Math.max(0.02, frac * tauMax);
    document.getElementById('hcProbeVal').textContent = tau.toFixed(2);

    const cvE = calcVibCv(tau, 1.0); // Einstein with theta_E = theta
    const cvD = calcDebyeCv(tau);    // Debye with theta_D = theta
    const cvT3 = (4 * Math.pow(Math.PI, 4) / 5) * Math.pow(tau, 3);

    document.getElementById('hcReadout').innerHTML =
      '<strong>T / θ = ' + tau.toFixed(2) + '：</strong>杜隆-珀蒂极限 = 1.00 (3Nk)<br>' +
      '<strong>德拜模型：</strong><span style="color:' + col.c1 + ';font-weight:600">' + cvD.toFixed(3) + '</span> · ' +
      '<strong>爱因斯坦模型：</strong><span style="color:' + col.c2 + ';font-weight:600">' + cvE.toFixed(3) + '</span><br>' +
      '<strong>低温 T³ 律：</strong>' + (cvT3 > 2 ? '>2.0 (仅 T≪θ_D 有效)' : cvT3.toFixed(3) + ' (4π⁴/5 · (T/θ_D)³)');

    const toX = (t) => padL + (t / tauMax) * plotW;
    const toY = (v) => H - padB - (Math.min(1.12, v) / 1.15) * plotH;

    ctx.strokeStyle = col.grid; ctx.lineWidth = 1;
    ctx.font = '10.5px "Google Sans", monospace';
    [0, 0.25, 0.5, 0.75, 1.0].forEach((v) => {
      const yy = toY(v);
      ctx.beginPath(); ctx.moveTo(padL, yy); ctx.lineTo(W - padR, yy); ctx.stroke();
      ctx.fillStyle = col.muted; ctx.fillText(v.toFixed(2), padL - 34, yy + 3.5);
    });
    [0, 0.4, 0.8, 1.2].forEach((t) => {
      ctx.fillStyle = col.muted; ctx.fillText(t.toFixed(1), toX(t) - 9, H - 15);
    });

    ctx.strokeStyle = col.axis; ctx.lineWidth = 1.2;
    ctx.beginPath(); ctx.moveTo(padL, padT); ctx.lineTo(padL, H - padB); ctx.lineTo(W - padR, H - padB); ctx.stroke();

    // Dulong-Petit classical limit = 1.0
    ctx.strokeStyle = col.muted; ctx.lineWidth = 1.3; ctx.setLineDash([5, 4]);
    ctx.beginPath(); ctx.moveTo(padL, toY(1.0)); ctx.lineTo(W - padR, toY(1.0)); ctx.stroke();
    ctx.setLineDash([]);

    // Debye T^3 low-T asymptote
    ctx.save();
    ctx.beginPath(); ctx.rect(padL, padT, plotW, plotH); ctx.clip();
    ctx.strokeStyle = col.c3; ctx.lineWidth = 1.6; ctx.setLineDash([4, 3]);
    ctx.beginPath();
    for (let i = 0; i <= 100; i++) {
      const t = (i / 100) * 0.32;
      const v = (4 * Math.pow(Math.PI, 4) / 5) * Math.pow(t, 3);
      if (i === 0) ctx.moveTo(toX(t), toY(v)); else ctx.lineTo(toX(t), toY(v));
    }
    ctx.stroke(); ctx.setLineDash([]);

    // Einstein curve
    ctx.strokeStyle = col.c2; ctx.lineWidth = 2.2;
    ctx.beginPath();
    for (let i = 1; i <= 180; i++) {
      const t = (i / 180) * tauMax;
      const v = calcVibCv(t, 1.0);
      if (i === 1) ctx.moveTo(toX(t), toY(v)); else ctx.lineTo(toX(t), toY(v));
    }
    ctx.stroke();

    // Debye curve
    ctx.strokeStyle = col.c1; ctx.lineWidth = 2.6;
    ctx.beginPath();
    for (let i = 0; i <= 180; i++) {
      const t = (i / 180) * tauMax;
      const v = calcDebyeCv(t);
      if (i === 0) ctx.moveTo(toX(t), toY(v)); else ctx.lineTo(toX(t), toY(v));
    }
    ctx.stroke();
    ctx.restore();

    // Probe dots
    const px = toX(tau);
    ctx.strokeStyle = col.c5; ctx.lineWidth = 1.2; ctx.setLineDash([3, 3]);
    ctx.beginPath(); ctx.moveTo(px, padT); ctx.lineTo(px, H - padB); ctx.stroke();
    ctx.setLineDash([]);
    ctx.fillStyle = col.c1; ctx.beginPath(); ctx.arc(px, toY(cvD), 4.6, 0, Math.PI * 2); ctx.fill();
    ctx.fillStyle = col.c2; ctx.beginPath(); ctx.arc(px, toY(cvE), 4.6, 0, Math.PI * 2); ctx.fill();

    ctx.fillStyle = col.text; ctx.font = '600 12px "Google Sans", "Noto Sans SC", sans-serif';
    ctx.fillText('固体热容 C_V / 3Nk', padL + 4, 21);
    ctx.font = '11px "Google Sans", "Noto Sans SC", sans-serif';
    ctx.fillStyle = col.c1; ctx.fillText('━━ 德拜模型', W - 284, 21);
    ctx.fillStyle = col.c2; ctx.fillText('━━ 爱因斯坦模型', W - 196, 21);
    ctx.fillStyle = col.c3; ctx.fillText('┅ 德拜 T³ 律', W - 96, 21);
    ctx.fillStyle = col.muted;
    ctx.fillText('T / θ', W - 44, H - 15);
  }
}

/* --- LAB 5: THREE DISTRIBUTIONS (M.B. / B.E. / F.D.) & FERMI SMEARING --- */
function setDistMode(mode) {
  distMode = mode;
  document.querySelectorAll('#distModeGrid .orb-btn').forEach((b) => {
    b.classList.toggle('active', b.dataset.dmode === mode);
  });
  const isCmp = mode === 'compare';
  document.getElementById('distModeVal').textContent = isCmp ? '三大分布对比' : '费米阶跃与热展宽';
  document.getElementById('distRowAlpha').hidden = !isCmp;
  document.getElementById('distRowTf').hidden = isCmp;
  drawDistLab();
}

function solveFermiMu(tRatio) {
  // Solve integral_0^inf sqrt(x) / (exp((x - mu)/tRatio) + 1) dx = 2/3 by bisection
  if (tRatio < 0.015) return 1 - (Math.PI * Math.PI / 12) * tRatio * tRatio;
  const fInt = (mu) => {
    const xMax = Math.max(4, mu + 14 * tRatio);
    const N = 160;
    const dx = xMax / N;
    let sum = 0;
    for (let i = 1; i <= N; i++) {
      const x = (i - 0.5) * dx;
      const z = (x - mu) / tRatio;
      const occ = z > 50 ? 0 : z < -50 ? 1 : 1 / (Math.exp(z) + 1);
      sum += Math.sqrt(x) * occ * dx;
    }
    return sum;
  };
  let lo = -3.0, hi = 1.05;
  for (let i = 0; i < 36; i++) {
    const m = 0.5 * (lo + hi);
    if (fInt(m) < 2 / 3) lo = m; else hi = m;
  }
  return 0.5 * (lo + hi);
}

function drawDistLab() {
  const canvas = document.getElementById('distCanvas');
  if (!canvas) return;
  const aEl = document.getElementById('distAlpha');
  const tfEl = document.getElementById('distTf');
  syncRangeFill(aEl);
  syncRangeFill(tfEl);

  const col = getLabColors();
  const { ctx, W, H } = setupHiDpiCanvas(canvas, 760, 290);
  ctx.clearRect(0, 0, W, H);
  ctx.fillStyle = col.bg;
  ctx.fillRect(0, 0, W, H);

  const padL = 52, padR = 26, padT = 38, padB = 38;
  const plotW = W - padL - padR, plotH = H - padT - padB;

  if (distMode === 'compare') {
    const alpha = parseFloat(aEl.value);
    document.getElementById('distAlphaVal').textContent = alpha.toFixed(2);
    const eAlpha = Math.exp(alpha);
    const xMax = 5.0;
    const xProbe = distHoverX != null ? distHoverX : 1.0;

    const fMB = (x) => Math.exp(-(alpha + x));
    const fBE = (x) => 1 / (Math.exp(alpha + x) - 1);
    const fFD = (x) => 1 / (Math.exp(alpha + x) + 1);

    const relDiff = Math.abs((fBE(xProbe) - fFD(xProbe)) / Math.max(1e-9, fMB(xProbe))) * 100;
    document.getElementById('distReadout').innerHTML =
      '<strong>经典判据 e<sup>α</sup>：</strong><span style="color:' + col.c1 + ';font-weight:600">' + eAlpha.toFixed(2) + '</span> ' +
      (eAlpha > 5 ? '（趋近经典非简并极限）' : '（量子简并效应显著）') + '<br>' +
      '<strong>βε = ' + xProbe.toFixed(2) + '：</strong>' +
      '<span style="color:' + col.c4 + '">B.E. ' + fBE(xProbe).toFixed(3) + '</span> · ' +
      '<span style="color:' + col.c3 + '">M.B. ' + fMB(xProbe).toFixed(3) + '</span> · ' +
      '<span style="color:' + col.c2 + '">F.D. ' + fFD(xProbe).toFixed(3) + '</span><br>' +
      '<strong>恒满足序关系：</strong>n_BE &gt; n_MB &gt; n_FD（分歧 ' + relDiff.toFixed(1) + '%）';

    const yMax = Math.min(4.2, Math.max(1.25, fBE(0) * 1.12));
    const toX = (x) => padL + (x / xMax) * plotW;
    const toY = (y) => H - padB - (Math.min(yMax * 1.05, y) / yMax) * plotH;

    ctx.strokeStyle = col.grid; ctx.lineWidth = 1;
    ctx.font = '10.5px "Google Sans", monospace';
    [0, 0.5, 1.0, 2.0, 3.0, 4.0].forEach((v) => {
      if (v > yMax) return;
      const yy = toY(v);
      ctx.beginPath(); ctx.moveTo(padL, yy); ctx.lineTo(W - padR, yy); ctx.stroke();
      ctx.fillStyle = col.muted; ctx.fillText(v.toFixed(1), padL - 28, yy + 3.5);
    });
    [0, 1, 2, 3, 4].forEach((x) => {
      ctx.fillStyle = col.muted; ctx.fillText(String(x), toX(x) - 3, H - 15);
    });
    ctx.strokeStyle = col.axis; ctx.lineWidth = 1.2;
    ctx.beginPath(); ctx.moveTo(padL, padT); ctx.lineTo(padL, H - padB); ctx.lineTo(W - padR, H - padB); ctx.stroke();

    // Pauli limit n = 1 guide
    if (1.0 <= yMax) {
      ctx.strokeStyle = col.c2; ctx.lineWidth = 1.1; ctx.setLineDash([4, 4]); ctx.globalAlpha = 0.55;
      ctx.beginPath(); ctx.moveTo(padL, toY(1.0)); ctx.lineTo(W - padR, toY(1.0)); ctx.stroke();
      ctx.setLineDash([]); ctx.globalAlpha = 1;
    }

    ctx.save();
    ctx.beginPath(); ctx.rect(padL, padT, plotW, plotH); ctx.clip();
    const plotFn = (fn, color, dash, lw) => {
      ctx.strokeStyle = color; ctx.lineWidth = lw || 2.4;
      if (dash) ctx.setLineDash(dash); else ctx.setLineDash([]);
      ctx.beginPath();
      for (let i = 0; i <= 200; i++) {
        const x = (i / 200) * xMax;
        const y = fn(x);
        if (i === 0) ctx.moveTo(toX(x), toY(y)); else ctx.lineTo(toX(x), toY(y));
      }
      ctx.stroke();
      ctx.setLineDash([]);
    };
    plotFn(fBE, col.c4, null, 2.4);
    plotFn(fMB, col.c3, [6, 3], 2.2);
    plotFn(fFD, col.c2, null, 2.5);
    ctx.restore();

    // Probe
    const px = toX(xProbe);
    ctx.strokeStyle = col.c5; ctx.lineWidth = 1.2; ctx.setLineDash([3, 3]);
    ctx.beginPath(); ctx.moveTo(px, padT); ctx.lineTo(px, H - padB); ctx.stroke();
    ctx.setLineDash([]);
    [
      { y: fBE(xProbe), c: col.c4 },
      { y: fMB(xProbe), c: col.c3 },
      { y: fFD(xProbe), c: col.c2 },
    ].forEach((pt) => {
      if (pt.y <= yMax) {
        ctx.fillStyle = pt.c; ctx.beginPath(); ctx.arc(px, toY(pt.y), 4.4, 0, Math.PI * 2); ctx.fill();
      }
    });

    ctx.fillStyle = col.text; ctx.font = '600 12px "Google Sans", "Noto Sans SC", sans-serif';
    ctx.fillText('单态平均粒子数 n̄(ε)', padL + 4, 21);
    ctx.font = '11px "Google Sans", "Noto Sans SC", sans-serif';
    ctx.fillStyle = col.c4; ctx.fillText('━━ B.E. (玻色聚集)', W - 344, 21);
    ctx.fillStyle = col.c3; ctx.fillText('┅ M.B. (经典)', W - 216, 21);
    ctx.fillStyle = col.c2; ctx.fillText('━━ F.D. (泡利 ≤1)', W - 122, 21);
    ctx.fillStyle = col.muted; ctx.fillText('βε = ε / kT', W - 70, H - 15);
  } else {
    // Fermi-Dirac step & thermal smearing
    const tRatio = parseFloat(tfEl.value);
    document.getElementById('distTfVal').textContent = tRatio.toFixed(2);
    const muRatio = solveFermiMu(tRatio);
    const xMax = 2.4;
    const xProbe = distHoverX != null ? Math.min(xMax, (distHoverX / 5.0) * xMax) : 1.0;

    const fFD = (x) => {
      const z = (x - muRatio) / tRatio;
      return z > 50 ? 0 : z < -50 ? 1 : 1 / (Math.exp(z) + 1);
    };

    document.getElementById('distReadout').innerHTML =
      '<strong>化学势 μ(T) / ε_F：</strong><span style="color:' + col.c1 + ';font-weight:600">' + muRatio.toFixed(4) + '</span>（随 T 升高而下降）<br>' +
      '<strong>热激发窗口：</strong>ε_F ± 2kT 宽度 ≈ <span style="color:' + col.c3 + ';font-weight:600">' + (4 * tRatio).toFixed(2) + ' ε_F</span><br>' +
      '<strong>探针 ε/ε_F=' + xProbe.toFixed(2) + '：</strong>占据几率 f = ' + fFD(xProbe).toFixed(3) + ' · 电子热容 C_V ∝ T/T_F';

    const toX = (x) => padL + (x / xMax) * plotW;
    const toY = (y) => H - padB - (y / 1.15) * plotH;

    ctx.strokeStyle = col.grid; ctx.lineWidth = 1;
    ctx.font = '10.5px "Google Sans", monospace';
    [0, 0.5, 1.0].forEach((v) => {
      const yy = toY(v);
      ctx.beginPath(); ctx.moveTo(padL, yy); ctx.lineTo(W - padR, yy); ctx.stroke();
      ctx.fillStyle = col.muted; ctx.fillText(v.toFixed(1), padL - 28, yy + 3.5);
    });
    [0, 0.5, 1.0, 1.5, 2.0].forEach((x) => {
      ctx.fillStyle = col.muted; ctx.fillText(x.toFixed(1), toX(x) - 8, H - 15);
    });
    ctx.strokeStyle = col.axis; ctx.lineWidth = 1.2;
    ctx.beginPath(); ctx.moveTo(padL, padT); ctx.lineTo(padL, H - padB); ctx.lineTo(W - padR, H - padB); ctx.stroke();

    // Thermal smearing band mu +/- 2 kT
    const bL = Math.max(padL, toX(muRatio - 2 * tRatio));
    const bR = Math.min(W - padR, toX(muRatio + 2 * tRatio));
    ctx.fillStyle = state.resolvedTheme === 'dark' ? 'rgba(251,191,36,0.14)' : 'rgba(217,119,6,0.10)';
    ctx.fillRect(bL, padT, bR - bL, plotH);

    // T = 0 sharp step function reference
    ctx.strokeStyle = col.muted; ctx.lineWidth = 1.5; ctx.setLineDash([5, 4]);
    ctx.beginPath();
    ctx.moveTo(toX(0), toY(1));
    ctx.lineTo(toX(1), toY(1));
    ctx.lineTo(toX(1), toY(0));
    ctx.lineTo(toX(xMax), toY(0));
    ctx.stroke(); ctx.setLineDash([]);

    // Finite-T Fermi curve + shaded fill
    ctx.fillStyle = state.resolvedTheme === 'dark' ? 'rgba(52,211,153,0.16)' : 'rgba(5,150,105,0.12)';
    ctx.beginPath();
    ctx.moveTo(toX(0), toY(0));
    for (let i = 0; i <= 220; i++) {
      const x = (i / 220) * xMax;
      ctx.lineTo(toX(x), toY(fFD(x)));
    }
    ctx.lineTo(toX(xMax), toY(0));
    ctx.closePath(); ctx.fill();

    ctx.strokeStyle = col.c1; ctx.lineWidth = 2.6;
    ctx.beginPath();
    for (let i = 0; i <= 220; i++) {
      const x = (i / 220) * xMax;
      if (i === 0) ctx.moveTo(toX(x), toY(fFD(x))); else ctx.lineTo(toX(x), toY(fFD(x)));
    }
    ctx.stroke();

    // Mark mu(T) where f = 0.5
    if (muRatio > 0 && muRatio < xMax) {
      ctx.fillStyle = col.c3;
      ctx.beginPath(); ctx.arc(toX(muRatio), toY(0.5), 4.6, 0, Math.PI * 2); ctx.fill();
      ctx.font = '600 11px "Google Sans", sans-serif';
      ctx.fillText('μ(T)', toX(muRatio) + 7, toY(0.5) - 4);
    }

    // Probe
    const px = toX(xProbe);
    ctx.strokeStyle = col.c5; ctx.lineWidth = 1.2; ctx.setLineDash([3, 3]);
    ctx.beginPath(); ctx.moveTo(px, padT); ctx.lineTo(px, H - padB); ctx.stroke();
    ctx.setLineDash([]);
    ctx.fillStyle = col.c5; ctx.beginPath(); ctx.arc(px, toY(fFD(xProbe)), 4.6, 0, Math.PI * 2); ctx.fill();

    ctx.fillStyle = col.text; ctx.font = '600 12px "Google Sans", "Noto Sans SC", sans-serif';
    ctx.fillText('费米-狄拉克占据几率 f(ε)', padL + 4, 21);
    ctx.font = '11px "Google Sans", "Noto Sans SC", sans-serif';
    ctx.fillStyle = col.c1; ctx.fillText('━━ 有限温度 T', W - 260, 21);
    ctx.fillStyle = col.muted; ctx.fillText('┅ T=0 阶跃', W - 160, 21);
    ctx.fillStyle = col.c3; ctx.fillText('■ 热展宽区', W - 82, 21);
    ctx.fillStyle = col.muted; ctx.fillText('ε / ε_F', W - 46, H - 15);
  }
}

/* --- LAB 6: PLANCK BLACKBODY RADIATION SPECTRUM --- */
function blackbodyColorRgb(tempK) {
  const t = Math.max(1500, Math.min(12000, tempK)) / 100;
  let r, g, b;
  if (t <= 66) {
    r = 255;
    g = Math.max(0, Math.min(255, 99.4708025861 * Math.log(t) - 161.1195681661));
    b = t <= 19 ? 0 : Math.max(0, Math.min(255, 138.5177312231 * Math.log(t - 10) - 305.0447927307));
  } else {
    r = Math.max(0, Math.min(255, 329.698727446 * Math.pow(t - 60, -0.1332047592)));
    g = Math.max(0, Math.min(255, 288.1221695283 * Math.pow(t - 60, -0.0755148492)));
    b = 255;
  }
  return 'rgb(' + Math.round(r) + ',' + Math.round(g) + ',' + Math.round(b) + ')';
}

function drawPlanckLab() {
  const canvas = document.getElementById('bbCanvas');
  if (!canvas) return;
  const tEl = document.getElementById('bbTemp');
  const nuEl = document.getElementById('bbNu');
  syncRangeFill(tEl);
  syncRangeFill(nuEl);
  const { ctx, W, H } = setupHiDpiCanvas(canvas, 760, 290);
  const col = getLabColors();
  const T = parseFloat(tEl.value);
  const nuTHz = bbHoverNu != null ? bbHoverNu : parseFloat(nuEl.value);
  document.getElementById('bbTempVal').textContent = Math.round(T) + ' K';
  document.getElementById('bbNuVal').textContent = Math.round(nuTHz) + ' THz';

  const H_OVER_KB_THZ = 47.99243;
  const nuMaxPlot = 1500;
  const planck = (nu, temp) => {
    if (nu <= 0.1) return 0;
    const x = (H_OVER_KB_THZ * nu) / temp;
    if (x > 60) return 0;
    return (nu * nu * nu) / (Math.exp(x) - 1);
  };
  const wien = (nu, temp) => {
    if (nu <= 0.1) return 0;
    const x = (H_OVER_KB_THZ * nu) / temp;
    if (x > 60) return 0;
    return nu * nu * nu * Math.exp(-x);
  };
  const rayleigh = (nu, temp) => (nu * nu * temp) / H_OVER_KB_THZ;

  const nuPeak = (2.82143937 * T) / H_OVER_KB_THZ;
  const lambdaMaxNm = 2897772 / T;
  const uPeak = Math.max(1e-6, planck(nuPeak, T));
  const yMax = uPeak * 1.24;

  const xProbe = (H_OVER_KB_THZ * nuTHz) / T;
  const uP = planck(nuTHz, T);
  const uW = wien(nuTHz, T);
  const uR = rayleigh(nuTHz, T);
  const wienErr = uP > 0 ? Math.abs((uW - uP) / uP) * 100 : 0;
  const rjErr = uP > 0 ? Math.abs((uR - uP) / uP) * 100 : 999;
  const juMW = 5.670374e-8 * Math.pow(T, 4) / 1e6; // MW/m^2
  const swatch = blackbodyColorRgb(T);

  document.getElementById('bbReadout').innerHTML =
    '<span style="display:inline-block;width:9px;height:9px;border-radius:50%;background:' + swatch + ';vertical-align:0;margin-right:6px;box-shadow:0 0 6px ' + swatch + '"></span>' +
    '<strong>峰值：</strong>' + Math.round(nuPeak) + ' THz · λ_m=' + Math.round(lambdaMaxNm) + ' nm<br>' +
    '<strong>辐出度 J_u = σT⁴：</strong><span style="color:' + col.c1 + ';font-weight:600">' + juMW.toFixed(2) + ' MW/m²</span> · x=' + xProbe.toFixed(2) + '<br>' +
    '<strong>误差：</strong>维恩 <span style="color:' + col.c2 + ';font-weight:600">' + (wienErr < 0.1 ? '<0.1' : wienErr.toFixed(1)) + '%</span> · ' +
    '瑞利-金斯 <span style="color:' + col.c3 + ';font-weight:600">' + (rjErr > 999 ? '>999' : rjErr.toFixed(1)) + '%</span>';

  ctx.clearRect(0, 0, W, H);
  ctx.fillStyle = col.bg;
  ctx.fillRect(0, 0, W, H);

  const padL = 52, padR = 26, padT = 36, padB = 38;
  const plotW = W - padL - padR, plotH = H - padT - padB;
  const toX = (nu) => padL + (nu / nuMaxPlot) * plotW;
  const toY = (v) => H - padB - Math.min(1.06, v / yMax) * plotH;

  // Visible light band (400–750 THz)
  const visL = toX(400), visR = toX(750);
  const visGrad = ctx.createLinearGradient(visL, 0, visR, 0);
  const aVis = state.resolvedTheme === 'dark' ? 0.14 : 0.11;
  visGrad.addColorStop(0.0, 'rgba(239,68,68,' + aVis + ')');
  visGrad.addColorStop(0.22, 'rgba(249,115,22,' + aVis + ')');
  visGrad.addColorStop(0.42, 'rgba(234,179,8,' + aVis + ')');
  visGrad.addColorStop(0.62, 'rgba(34,197,94,' + aVis + ')');
  visGrad.addColorStop(0.82, 'rgba(59,130,246,' + aVis + ')');
  visGrad.addColorStop(1.0, 'rgba(139,92,246,' + aVis + ')');
  ctx.fillStyle = visGrad;
  ctx.fillRect(visL, padT, visR - visL, plotH);

  ctx.strokeStyle = col.grid; ctx.lineWidth = 1;
  [0.25, 0.5, 0.75, 1.0].forEach((f) => {
    const yy = padT + (1 - f) * plotH;
    ctx.beginPath(); ctx.moveTo(padL, yy); ctx.lineTo(W - padR, yy); ctx.stroke();
  });
  ctx.strokeStyle = col.axis; ctx.lineWidth = 1.2;
  ctx.beginPath(); ctx.moveTo(padL, padT); ctx.lineTo(padL, H - padB); ctx.lineTo(W - padR, H - padB); ctx.stroke();

  ctx.save();
  ctx.beginPath(); ctx.rect(padL, padT, plotW, plotH); ctx.clip();

  // Rayleigh-Jeans (dashed amber)
  ctx.strokeStyle = col.c3; ctx.lineWidth = 1.8; ctx.setLineDash([5, 4]);
  ctx.beginPath();
  for (let i = 0; i <= 160; i++) {
    const nu = (i / 160) * nuMaxPlot;
    const v = rayleigh(nu, T);
    if (i === 0) ctx.moveTo(toX(nu), toY(v)); else ctx.lineTo(toX(nu), toY(v));
  }
  ctx.stroke();

  // Wien (dashed blue)
  ctx.strokeStyle = col.c2; ctx.lineWidth = 1.8; ctx.setLineDash([4, 3]);
  ctx.beginPath();
  for (let i = 0; i <= 200; i++) {
    const nu = (i / 200) * nuMaxPlot;
    const v = wien(nu, T);
    if (i === 0) ctx.moveTo(toX(nu), toY(v)); else ctx.lineTo(toX(nu), toY(v));
  }
  ctx.stroke();
  ctx.setLineDash([]);

  // Planck filled area + main curve
  ctx.fillStyle = state.resolvedTheme === 'dark' ? 'rgba(52,211,153,0.16)' : 'rgba(5,150,105,0.12)';
  ctx.beginPath();
  ctx.moveTo(toX(0), toY(0));
  for (let i = 0; i <= 220; i++) {
    const nu = (i / 220) * nuMaxPlot;
    ctx.lineTo(toX(nu), toY(planck(nu, T)));
  }
  ctx.lineTo(toX(nuMaxPlot), toY(0));
  ctx.closePath(); ctx.fill();

  ctx.strokeStyle = col.c1; ctx.lineWidth = 2.6;
  ctx.beginPath();
  for (let i = 0; i <= 220; i++) {
    const nu = (i / 220) * nuMaxPlot;
    if (i === 0) ctx.moveTo(toX(nu), toY(planck(nu, T))); else ctx.lineTo(toX(nu), toY(planck(nu, T)));
  }
  ctx.stroke();
  ctx.restore();

  // Probe line & dot
  const px = toX(nuTHz);
  ctx.strokeStyle = col.c5; ctx.lineWidth = 1.2; ctx.setLineDash([3, 3]);
  ctx.beginPath(); ctx.moveTo(px, padT); ctx.lineTo(px, H - padB); ctx.stroke();
  ctx.setLineDash([]);
  ctx.fillStyle = col.c5; ctx.beginPath(); ctx.arc(px, toY(uP), 4.8, 0, Math.PI * 2); ctx.fill();

  ctx.fillStyle = col.muted; ctx.font = '10.5px "Google Sans", monospace';
  [0, 300, 600, 900, 1200].forEach((v) => ctx.fillText(String(v), toX(v) - 10, H - 15));
  ctx.fillText('ν (THz)', W - 52, H - 15);
  ctx.fillStyle = col.text; ctx.font = '600 12px "Google Sans", "Noto Sans SC", sans-serif';
  ctx.fillText('黑体光谱能量密度 u(ν, T)', padL + 4, 21);
  ctx.font = '11px "Google Sans", "Noto Sans SC", sans-serif';
  ctx.fillStyle = col.c1; ctx.fillText('━━ 普朗克', W - 270, 21);
  ctx.fillStyle = col.c2; ctx.fillText('┅ 维恩', W - 188, 21);
  ctx.fillStyle = col.c3; ctx.fillText('┅ 瑞利-金斯', W - 122, 21);
}

function setupLabInteractions() {
  if (labEventsBound) return;
  labEventsBound = true;

  const vdwCv = document.getElementById('vdwCanvas');
  if (vdwCv) {
    const xToVr = (e) => {
      const r = vdwCv.getBoundingClientRect();
      const lx = ((e.clientX - r.left) / r.width) * 760;
      const f = Math.max(0, Math.min(1, (lx - 54) / (760 - 54 - 26)));
      return Math.max(0.50, Math.min(4.50, Math.round((0.42 + f * (4.6 - 0.42)) * 50) / 50));
    };
    vdwCv.addEventListener('pointermove', (e) => { vdwHoverVr = xToVr(e); drawVdwLab(); });
    vdwCv.addEventListener('pointerleave', () => { vdwHoverVr = null; drawVdwLab(); });
    vdwCv.addEventListener('click', (e) => {
      const v = xToVr(e);
      const el = document.getElementById('vdwVr');
      if (el) el.value = v.toFixed(2);
      vdwHoverVr = null;
      drawVdwLab();
    });
  }

  const mwCv = document.getElementById('mwCanvas');
  if (mwCv) {
    const xToV = (e) => {
      const r = mwCv.getBoundingClientRect();
      const lx = ((e.clientX - r.left) / r.width) * 760;
      const f = Math.max(0, Math.min(1, (lx - 52) / (760 - 52 - 26)));
      const T = parseFloat(document.getElementById('mwTemp').value);
      const M = parseFloat(document.getElementById('mwMass').value);
      const vs = Math.sqrt((3 * 8.3144626 * T) / (M * 1e-3));
      const vMax = Math.max(1800, Math.ceil((vs * 2.55) / 500) * 500);
      return Math.round(f * vMax);
    };
    mwCv.addEventListener('pointermove', (e) => { mwHoverV = xToV(e); drawMaxwellLab(); });
    mwCv.addEventListener('pointerleave', () => { mwHoverV = null; drawMaxwellLab(); });
  }

  const hcCv = document.getElementById('hcCanvas');
  if (hcCv) {
    const xToF = (e) => {
      const r = hcCv.getBoundingClientRect();
      const lx = ((e.clientX - r.left) / r.width) * 760;
      return Math.max(0.01, Math.min(1, (lx - 54) / (760 - 54 - 26)));
    };
    hcCv.addEventListener('pointermove', (e) => { hcHoverFrac = xToF(e); drawHeatCapLab(); });
    hcCv.addEventListener('pointerleave', () => { hcHoverFrac = null; drawHeatCapLab(); });
    hcCv.addEventListener('click', (e) => {
      const f = xToF(e);
      const el = document.getElementById('hcProbe');
      if (el) el.value = String(Math.round(f * 100));
      hcHoverFrac = null;
      drawHeatCapLab();
    });
  }

  const distCv = document.getElementById('distCanvas');
  if (distCv) {
    const xToU = (e) => {
      const r = distCv.getBoundingClientRect();
      const lx = ((e.clientX - r.left) / r.width) * 760;
      const f = Math.max(0, Math.min(1, (lx - 52) / (760 - 52 - 26)));
      return f * 5.0;
    };
    distCv.addEventListener('pointermove', (e) => { distHoverX = xToU(e); drawDistLab(); });
    distCv.addEventListener('pointerleave', () => { distHoverX = null; drawDistLab(); });
  }

  const bbCv = document.getElementById('bbCanvas');
  if (bbCv) {
    const xToNu = (e) => {
      const r = bbCv.getBoundingClientRect();
      const lx = ((e.clientX - r.left) / r.width) * 760;
      const f = Math.max(0.033, Math.min(0.933, (lx - 52) / (760 - 52 - 26)));
      return Math.round((f * 1500) / 10) * 10;
    };
    bbCv.addEventListener('pointermove', (e) => { bbHoverNu = Math.max(50, Math.min(1400, xToNu(e))); drawPlanckLab(); });
    bbCv.addEventListener('pointerleave', () => { bbHoverNu = null; drawPlanckLab(); });
    bbCv.addEventListener('click', (e) => {
      const nu = Math.max(50, Math.min(1400, xToNu(e)));
      const el = document.getElementById('bbNu');
      if (el) el.value = String(nu);
      bbHoverNu = null;
      drawPlanckLab();
    });
  }
}

function drawAllLabs() {
  setupLabInteractions();
  drawCarnotLab();
  drawVdwLab();
  drawMaxwellLab();
  drawHeatCapLab();
  drawDistLab();
  drawPlanckLab();
  syncAllRangeFills();
}
function syncLabLoops() {}
function stopAllLabLoops() {}

"""


# ==================== MAIN BUILDER ====================
def build_stem_physics_subject(cfg: dict, out_path: Path, qm_path: Path) -> None:
    qm_text = qm_path.read_text(encoding="utf-8")

    slug = cfg["slug"]
    brand_title = cfg["brandTitle"]
    course_full = cfg["courseFullName"]
    page_title = cfg["pageTitle"]
    textbook = cfg.get("textbook", "")
    store_key = cfg["storeKey"]
    custom_q_key = cfg["customQKey"]
    custom_del_key = cfg["customDelKey"]
    ai_chat_key = cfg["aiChatKey"]
    font_preview = cfg.get("fontPreviewSample", "dU = TdS − pdV + μdn · S = k ln Ω")
    accent_light_grad = cfg.get(
        "accentLightBgGrad",
        "radial-gradient(60% 260px at 50% 0%, rgba(16, 185, 129, 0.06), rgba(20, 184, 166, 0.03) 45%, transparent 100%), #ffffff",
    )

    chapters = cfg["chapters"]
    questions = cfg["questions"]
    cheatsheet = cfg["cheatsheet"]
    total_q = len(questions)

    # 1. Extract golden-master blocks from study/qm.html
    boot_m = re.search(r"(<script>\s*// Prevent white flash:[\s\S]*?</script>)", qm_text)
    if not boot_m:
        raise RuntimeError("Could not extract boot script from qm.html")
    boot_script = must_replace(
        boot_m.group(1),
        "localStorage.getItem('qm_review_state_v2') || localStorage.getItem('qm_review_state_v1')",
        f"localStorage.getItem('{store_key}')",
        "boot script STORE_KEY",
    )

    style_m = re.search(r"(<style>\s*/\* ==================== GOOGLE SANS[\s\S]*?</style>)", qm_text)
    if not style_m:
        raise RuntimeError("Could not extract main <style> from qm.html")
    qm_style = must_replace(
        style_m.group(1),
        "--bg-grad: radial-gradient(60% 260px at 50% 0%, rgba(99, 102, 241, 0.055), rgba(26, 115, 232, 0.03) 45%, transparent 100%), #ffffff;",
        f"--bg-grad: {accent_light_grad};",
        "light theme bg-grad",
    )
    qm_style = must_replace(qm_style, "</style>", PHYSICS_EXTRA_CSS + "\n</style>", "append PHYSICS_EXTRA_CSS")

    modals_m = re.search(
        r'(<!-- === UNIFIED SETTINGS MODAL === -->[\s\S]*?<div class="ag-toast" id="agToast" role="status" aria-live="polite"></div>)',
        qm_text,
    )
    if not modals_m:
        raise RuntimeError("Could not extract modals block from qm.html")
    modals_html = modals_m.group(1)
    modals_html = must_replace(
        modals_html,
        "<code>E = ℏω (n + 1/2)</code>",
        f"<code>{esc(font_preview)}</code>",
        "settings font preview sample",
    )
    modals_html = must_replace(
        modals_html,
        """                <select id="edType" class="ag-select" onchange="updateEditorPreview()">
                  <option value="计算题">计算题</option>
                  <option value="证明题">证明题</option>
                  <option value="简答题">简答题</option>
                  <option value="单选题">单选题</option>
                  <option value="多选题">多选题</option>
                  <option value="填空题">填空题</option>
                </select>""",
        """                <select id="edType" class="ag-select" onchange="updateEditorPreview()">
                  <option value="推导证明">推导证明</option>
                  <option value="选择题">选择题</option>
                  <option value="填空题">填空题</option>
                  <option value="简述题">简述题</option>
                  <option value="计算题">计算题</option>
                  <option value="证明题">证明题</option>
                </select>""",
        "editor edType options",
    )
    modals_html = must_replace(
        modals_html,
        'placeholder="谐振子，升降算符"',
        'placeholder="卡诺循环，麦克斯韦关系"',
        "editor edTags placeholder",
    )
    modals_html = must_replace(
        modals_html,
        'placeholder="如：作业12 · 题1"',
        'placeholder="如：期末真题 · 第1题"',
        "editor edSource placeholder",
    )

    js_m = re.search(r'(<script id="appMainScript">[\s\S]*?</script>)', qm_text)
    if not js_m:
        raise RuntimeError("Could not extract #appMainScript from qm.html")
    app_js = js_m.group(1)

    # 2. Group questions by chapter & build metadata structures
    q_by_ch = {ch["ch"]: [] for ch in chapters}
    for q in questions:
        q_by_ch[q["ch"]].append(q)

    ch_meta_js = [
        {
            "num": ch["ch"],
            "title": f"第 {ch['ch']} 章",
            "topic": ch["title"],
            "ids": [q["id"] for q in q_by_ch[ch["ch"]]],
        }
        for ch in chapters
    ]

    # Build FORMULA_CATALOG and BUILTIN_Q_LINKS for native bidirectional linkage
    formula_catalog = []
    tier_counts = {"all": 0, "s": 0, "a": 0, "b": 0, "la": 0}
    cs_by_ch = {}
    for cs_ch in cheatsheet:
        ch_num = cs_ch["ch"]
        cs_by_ch[ch_num] = cs_ch
        for item in cs_ch["items"]:
            t = item["tier"]
            tier_counts["all"] += 1
            if t in tier_counts:
                tier_counts[t] += 1
            formula_catalog.append(
                {
                    "id": item["id"],
                    "ch": ch_num,
                    "tier": t,
                    "kw": [str(k).lower() for k in item.get("kw", [])],
                }
            )

    builtin_q_links = {}
    for q in questions:
        builtin_q_links[q["id"]] = {
            "ch": q["ch"],
            "num": q["num"],
            "title": q.get("shortTitle") or f"第 {q['num']} 题",
            "formulas": q.get("formulas", []),
        }

    # 3. Render Sidebar chapter nav rows
    nav_rows_html = []
    for ch in chapters:
        n = ch["ch"]
        cnt = len(q_by_ch[n])
        nav_rows_html.append(
            f"""      <button class="nav-row" data-ch="{n}" onclick="selectChapter({n})" title="第 {n} 章 · {esc(ch['title'])}">
        <span class="nav-row-main">
          <span class="nav-idx">{n:02d}</span>
          <span class="nav-name">{esc(ch['short'])}</span>
        </span>
        <span class="nav-end">
          <span class="nav-plus" id="nav-plus-{n}" hidden></span>
          <span class="nav-ratio" id="nav-cnt-{n}">0/{cnt}</span>
        </span>
      </button>"""
        )

    # 4. Render Review Chapters & Question Cards
    chevron_svg = '<svg class="ico ico-chev" viewBox="0 0 24 24" fill="none" stroke="currentColor" stroke-width="1.8" stroke-linecap="round" stroke-linejoin="round"><path d="m9 18 6-6-6-6"/></svg>'
    star_svg = '<svg class="ico ico-star" viewBox="0 0 24 24" fill="none" stroke="currentColor" stroke-width="1.7" stroke-linecap="round" stroke-linejoin="round"><polygon points="12 2 15.09 8.26 22 9.27 17 14.14 18.18 21.02 12 17.77 5.82 21.02 7 14.14 2 9.27 8.91 8.26 12 2"/></svg>'
    check_svg = '<svg class="ico ico-check" viewBox="0 0 24 24" fill="none" stroke="currentColor" stroke-width="1.9" stroke-linecap="round" stroke-linejoin="round"><circle cx="12" cy="12" r="9"/><path class="check-tick" d="m8.5 12.5 2.5 2.5 4.5-5"/></svg>'
    spark_svg = '<svg class="ico" viewBox="0 0 24 24" fill="none" stroke="currentColor" stroke-width="1.7" stroke-linecap="round" stroke-linejoin="round"><path d="M12 3l1.9 5.8L20 11l-6.1 2.2L12 19l-1.9-5.8L4 11l6.1-2.2z"/></svg>'
    lab_svg = '<svg class="ico" viewBox="0 0 24 24" fill="none" stroke="currentColor" stroke-width="1.7" stroke-linecap="round" stroke-linejoin="round"><path d="M4 21v-7M4 10V3M12 21v-9M12 8V3M20 21v-5M20 12V3M1 14h6M9 8h6M17 16h6"/></svg>'
    alert_svg = '<svg class="ico" viewBox="0 0 24 24" fill="none" stroke="currentColor" stroke-width="1.75" stroke-linecap="round" stroke-linejoin="round"><path d="m21.73 18-8-14a2 2 0 0 0-3.48 0l-8 14A2 2 0 0 0 4 21h16a2 2 0 0 0 1.73-3Z"/><path d="M12 9v4M12 17h.01"/></svg>'

    chapters_html = []
    for ch in chapters:
        n = ch["ch"]
        qs = q_by_ch[n]
        chips_html = "".join(
            f"""<button class="chip-ghost" onclick="searchTag('{esc(c).replace("'", "&#39;")}')">{esc(c)}</button>"""
            for c in ch.get("chips", [])
        )
        ch_fmls_html = "".join(f"<li>${esc(f)}$</li>" for f in ch.get("formulas", []))

        cards_html = []
        for q in qs:
            qid = q["id"]
            qtype_key = q.get("typeKey", "proof")
            qtype_lbl = q.get("type", "推导证明")
            fmls = q.get("formulas", [])
            tags = q.get("tags", [])
            points = q.get("points", [])
            pitfall = q.get("pitfall", "")
            lab = q.get("lab")
            is_exam_key = bool(q.get("examKey"))
            exam_lbl = q.get("examLabel") or "★ 考试重点"

            search_blob = " ".join(
                [
                    f"第 {n} 章",
                    f"ch {n:02d}",
                    ch["title"],
                    ch["short"],
                    qtype_lbl,
                    f"{exam_lbl} 重点 考试重点 必考 ★" if is_exam_key else "",
                    q.get("shortTitle", ""),
                    q.get("stem", ""),
                    q.get("answer", ""),
                    q.get("solution", ""),
                    norm_search_tex(q.get("stem", "")),
                    norm_search_tex(q.get("answer", "")),
                    norm_search_tex(q.get("solution", "")),
                    " ".join(tags),
                    " ".join(points),
                    pitfall,
                    lab["label"] if lab else "",
                ]
            ).lower()

            tags_btn_html = "".join(
                f"""<button class="kp-tag" onclick="searchTag('{esc(t).replace("'", "&#39;")}')">{esc(t)}</button>"""
                for t in tags
            )
            pts_li_html = "".join(f"<li>{fmt_inline_simple(pt)}</li>" for pt in points)
            pitfall_html = (
                f'<div class="pitfall-box">{alert_svg}<div><strong>易错：</strong>{fmt_inline_simple(pitfall)}</div></div>'
                if pitfall
                else ""
            )
            lab_btn_html = (
                f"""            <button class="disc-btn disc-lab" onclick="jumpToLab('{esc(lab['id'])}')" title="打开对应的交互物理演示">{lab_svg}<span>{esc(lab['label'])}</span></button>\n"""
                if lab
                else ""
            )
            exam_badge_html = (
                f'\n              <span class="q-badge q-badge-exam">{esc(exam_lbl)}</span>'
                if is_exam_key
                else ""
            )
            card_cls = "q-card exam-key" if is_exam_key else "q-card"
            exam_attr = "1" if is_exam_key else "0"

            cards_html.append(
                f"""        <article class="{card_cls}" id="{esc(qid)}" data-id="{esc(qid)}" data-ch="{n}" data-hw="{n}" data-qtype="{esc(qtype_key)}" data-examkey="{exam_attr}" data-optional="0" data-textbook="0" data-search="{esc(search_blob)}">
          <div class="q-meta-bar">
            <div class="q-meta-left">
              <span class="q-index">Ch {n:02d} · 题 {q['num']}</span>
              <span class="q-badge">{esc(qtype_lbl)}</span>{exam_badge_html}
            </div>
            <div class="q-meta-actions">
              <button class="ghost-action star-btn" data-star="{esc(qid)}" onclick="toggleStar('{esc(qid)}')" title="收藏">
                {star_svg}<span class="act-lbl">收藏</span>
              </button>
              <button class="ghost-action master-btn" data-master="{esc(qid)}" onclick="toggleMaster('{esc(qid)}')" title="标记已掌握">
                {check_svg}<span class="act-lbl">未掌握</span>
              </button>
            </div>
          </div>

          <div class="q-body">{render_md_math(q['stem'])}</div>

          <div class="disclosure-bar">
            <button class="disc-btn disc-ans" onclick="togglePanel('{esc(qid)}', 'ans', this)">
              {chevron_svg}<span class="disc-dot dot-ans"></span><span>答案</span>
            </button>
            <button class="disc-btn disc-sol" onclick="togglePanel('{esc(qid)}', 'sol', this)">
              {chevron_svg}<span class="disc-dot dot-sol"></span><span>详解</span>
            </button>
            <button class="disc-btn disc-kp" onclick="togglePanel('{esc(qid)}', 'kp', this)">
              {chevron_svg}<span class="disc-dot dot-kp"></span><span>知识点</span>
            </button>
            <button class="disc-btn disc-fml" onclick="togglePanel('{esc(qid)}', 'fml', this)" title="查看本题用到的公式并跳转公式表">
              {chevron_svg}<span class="disc-dot dot-fml"></span><span>公式</span><span class="fml-cnt">{len(fmls)}</span>
            </button>
            <button class="disc-btn disc-ask" onclick="toggleAskPanel('{esc(qid)}', this)">
              {spark_svg}<span>问 AI</span><span class="ask-badge" id="{esc(qid)}-ask-cnt" hidden></span>
            </button>
{lab_btn_html}            <button class="disc-all" onclick="toggleCardAll('{esc(qid)}')">展开</button>
          </div>

          <div class="disc-panel panel-ans" id="{esc(qid)}-ans" hidden>
            <div class="disc-inner">
              <div class="panel-head head-ans">答案</div>
              <div class="panel-body">{render_md_math(q['answer'])}</div>
            </div>
          </div>

          <div class="disc-panel panel-sol" id="{esc(qid)}-sol" hidden>
            <div class="disc-inner">
              <div class="panel-head head-sol">详解</div>
              <div class="panel-body">{render_md_math(q['solution'])}</div>
            </div>
          </div>

          <div class="disc-panel panel-kp" id="{esc(qid)}-kp" hidden>
            <div class="disc-inner">
              <div class="panel-head head-kp">知识点与易错点</div>
              <div class="panel-body">
                <div class="kp-tags">{tags_btn_html}</div>
                <ul class="kp-list">{pts_li_html}</ul>
                {pitfall_html}
              </div>
            </div>
          </div>

          <div class="disc-panel panel-fml" id="{esc(qid)}-fml" data-fml-ids="{esc(','.join(fmls))}" data-q-ch="{n}" hidden>
            <div class="disc-inner"></div>
          </div>

          <div class="disc-panel panel-ask" id="{esc(qid)}-ask" hidden>
            <div class="disc-inner"></div>
          </div>
        </article>"""
            )

        chapters_html.append(
            f"""    <section class="hw-chapter" id="chapter-{n}" data-ch="{n}">
      <div class="ch-head">
        <div class="ch-title-row">
          <h2 class="ch-title">第 {n} 章<span class="ch-sep">/</span><span class="ch-topic">{esc(ch['title'])}</span></h2>
          <span class="ch-cnt" id="ch-cnt-{n}">{len(qs)} 题</span>
        </div>

        <details class="ch-thought" open>
          <summary>{chevron_svg}<span>本章核心公式（{esc(ch.get('textbookRef', ''))}）</span></summary>
          <div class="ch-thought-body">
            <div class="chip-row">{chips_html}</div>
            <ul class="formula-list">{ch_fmls_html}</ul>
          </div>
        </details>
      </div>
      <div class="cards-stack">
{chr(10).join(cards_html)}
      </div>
    </section>"""
        )

    # 5. Render Cheatsheet Cards (preserving exact qm.html .cs-card structure + inline SVGs for Ch 3 & Ch 5)
    tier_meta = {
        "s": ("核心", "核心公式"),
        "a": ("判据", "定律与判据"),
        "b": ("概念", "核心概念与结论"),
        "la": ("易错", "数学工具与高频易错"),
    }
    copy_svg = '<svg class="ico" viewBox="0 0 24 24" fill="none" stroke="currentColor" stroke-width="1.75" stroke-linecap="round" stroke-linejoin="round"><rect x="9" y="9" width="13" height="13" rx="2"/><path d="M5 15H4a2 2 0 0 1-2-2V4a2 2 0 0 1 2-2h9a2 2 0 0 1 2 2v1"/></svg>'
    la_svg = '<svg class="ico cs-la-ico" viewBox="0 0 24 24" fill="none" stroke="currentColor" stroke-width="1.8" stroke-linecap="round" stroke-linejoin="round" aria-hidden="true"><path d="M5 4H3v16h2"/><path d="M19 4h2v16h-2"/><circle cx="9" cy="9" r="1.25" fill="currentColor" stroke="none"/><circle cx="15" cy="9" r="1.25" fill="currentColor" stroke="none"/><circle cx="9" cy="15" r="1.25" fill="currentColor" stroke="none"/><circle cx="15" cy="15" r="1.25" fill="currentColor" stroke="none"/></svg>'

    cs_cards_html = []
    for ch in chapters:
        n = ch["ch"]
        cs_ch = cs_by_ch.get(n, {"laSub": "", "items": []})
        items = cs_ch.get("items", [])
        main_items = [it for it in items if it["tier"] != "la"]
        la_items = [it for it in items if it["tier"] == "la"]
        qs = q_by_ch[n]

        # Collect top tags for chapter footer (deduplicated, up to 10)
        ch_tags = []
        seen_t = set()
        for q in qs:
            for t in q.get("tags", []):
                if t not in seen_t:
                    seen_t.add(t)
                    ch_tags.append(t)
        ch_tags = ch_tags[:10]

        def render_cs_li(it):
            fid = it["id"]
            t = it["tier"]
            badge, title_attr = tier_meta.get(t, ("核心", "核心公式"))
            eq_list = it.get("eq") or []
            pts_list = it.get("points") or []
            title_html = fmt_inline_simple(it["title"])

            if eq_list or pts_list:
                eq_html = ""
                if eq_list:
                    eq_lines = "".join(
                        f'<div class="cs-eq-line">${esc("\\displaystyle " + e)}$</div>'
                        for e in eq_list
                    )
                    eq_html = f'<div class="cs-eq-strip">{eq_lines}</div>'
                pts_html = ""
                if pts_list:
                    pts_li = "".join(f"<li>{fmt_inline_simple(pt)}</li>" for pt in pts_list)
                    pts_html = f'<ul class="cs-pt-list">{pts_li}</ul>'
                return (
                    f'<li class="cs-f-item" id="{esc(fid)}" data-fml-id="{esc(fid)}" data-fml-ch="{n}" data-tier="{esc(t)}">'
                    f'<div class="cs-f-body">'
                    f'<div class="cs-f-head">'
                    f'<span class="cs-tier tier-{esc(t)}" title="{esc(title_attr)}">{esc(badge)}</span>'
                    f'<strong class="cs-f-title">{title_html}</strong>'
                    f'</div>'
                    f'{eq_html}{pts_html}'
                    f'<div class="cs-q-refs" data-refs-for="{esc(fid)}" hidden></div>'
                    f'</div></li>'
                )

            return (
                f'<li class="cs-f-item" id="{esc(fid)}" data-fml-id="{esc(fid)}" data-fml-ch="{n}" data-tier="{esc(t)}">'
                f'<div class="cs-f-body">'
                f'<div class="cs-f-head">'
                f'<span class="cs-tier tier-{esc(t)}" title="{esc(title_attr)}">{esc(badge)}</span>'
                f'<strong class="cs-f-title">{title_html}</strong>'
                f'</div>'
                f'<div class="cs-f-text">{fmt_inline_simple(it["body"])}</div>'
                f'<div class="cs-q-refs" data-refs-for="{esc(fid)}" hidden></div>'
                f'</div></li>'
            )

        main_li_html = "".join(render_cs_li(it) for it in main_items)
        la_li_html = "".join(render_cs_li(it) for it in la_items)
        pills_html = "".join(f'<span class="cs-pill">{esc(c)}</span>' for c in ch.get("chips", []))
        footer_html = "".join(
            f"""<button class="kp-tag" onclick="jumpWithTag('{esc(t).replace("'", "&#39;")}')">{esc(t)}</button>"""
            for t in ch_tags
        )

        svg_block = CH3_SVGS_HTML if n == 3 else (CH5_SVG_HTML if n == 7 else "")

        cs_search_parts = [
            f"ch {n:02d}",
            f"第 {n} 章",
            ch["title"],
            ch["short"],
            " ".join(ch.get("chips", [])),
            " ".join(ch_tags),
            cs_ch.get("laSub", ""),
            "数学 易错 工具",
        ]
        for it in items:
            cs_search_parts.append(it["title"])
            cs_search_parts.append(it["body"])
            cs_search_parts.append(norm_search_tex(it["body"]))
            cs_search_parts.extend(it.get("kw", []))
        cs_search_blob = " ".join(cs_search_parts).lower()

        la_box_html = ""
        if la_items:
            la_box_html = (
                f'<div class="cs-la-box" data-la-box="1">'
                f'<div class="cs-la-head"><span class="cs-la-title">{la_svg}<span>数学与易错</span></span>'
                f'<span class="cs-la-sub">{esc(cs_ch.get("laSub", ""))}</span></div>'
                f'<ul class="formula-list cs-formulas cs-la-list">{la_li_html}</ul></div>'
            )

        cs_cards_html.append(
            f"""    <div class="cs-card" data-cs-ch="{n}" data-cs-search="{esc(cs_search_blob)}">
      <div class="cs-head">
        <div class="cs-head-l">
          <span class="cs-num">{n:02d}</span>
          <strong class="cs-title">{esc(ch['title'])}</strong>
        </div>
        <div class="cs-head-r"><button type="button" class="cs-copy-btn" onclick="copyChapterFormulas({n}, this)" title="复制本章全部 LaTeX 公式" aria-label="复制本章公式">{copy_svg}</button><button class="cs-link" id="cs-cnt-{n}" onclick="jumpToChapter({n})">刷本章 ({len(qs)}) →</button></div>
      </div>
      <div class="cs-pills">{pills_html}</div>
      <ul class="formula-list cs-formulas cs-qm-list">{main_li_html}</ul>{svg_block}
      {la_box_html}
      <div class="cs-q-sum" data-qsum-ch="{n}" hidden></div>
      <div class="cs-footer">{footer_html}</div>
    </div>"""
        )

    cs_jump_pills_html = "".join(
        f'<button type="button" class="cs-ch-pill" onclick="jumpToFormulaChapter({ch["ch"]})">'
        f'<span class="cs-ch-pill-idx">{ch["ch"]:02d}</span><span>{esc(ch["short"])}</span></button>'
        for ch in chapters
    )

    # 6. Patch #appMainScript cleanly (preserving 100% of qm.html's engine)
    app_js = must_replace_re(
        app_js,
        r"const CH_META = \[[\s\S]*?\];",
        f"const CH_META = {json.dumps(ch_meta_js, ensure_ascii=False)};",
        "CH_META",
    )
    app_js = must_replace(app_js, "const BUILT_IN_TOTAL = 44;", f"const BUILT_IN_TOTAL = {total_q};", "BUILT_IN_TOTAL")
    app_js = must_replace(app_js, "const STORE_KEY = 'qm_review_state_v2';", f"const STORE_KEY = '{store_key}';", "STORE_KEY")
    app_js = must_replace(app_js, "const CUSTOM_Q_KEY = 'qm_custom_questions_v1';", f"const CUSTOM_Q_KEY = '{custom_q_key}';", "CUSTOM_Q_KEY")
    app_js = must_replace(app_js, "const CUSTOM_DEL_KEY = 'qm_custom_deleted_v1';", f"const CUSTOM_DEL_KEY = '{custom_del_key}';", "CUSTOM_DEL_KEY")
    app_js = must_replace(app_js, "const AI_CHAT_KEY = 'qm_ai_chats_v1';", f"const AI_CHAT_KEY = '{ai_chat_key}';", "AI_CHAT_KEY")
    app_js = must_replace(
        app_js,
        "localStorage.getItem(STORE_KEY) || localStorage.getItem('qm_review_state_v1')",
        "localStorage.getItem(STORE_KEY)",
        "loadState legacy key removal",
    )

    # Support non-contiguous textbook chapter numbers (e.g., 1, 2, 3, 4, 6, 7, 8)
    app_js = must_replace(
        app_js,
        """function getChapterMeta(chNum) {
  return CH_META.find((c) => c.num === Number(chNum)) || CH_META[0];
}""",
        """function getChapterMeta(chNum) {
  return CH_META.find((c) => c.num === Number(chNum)) || CH_META[0];
}

function normalizeChapterNum(val) {
  const n = parseInt(val, 10);
  return CH_META.some((c) => c.num === n) ? n : CH_META[0].num;
}""",
        "normalizeChapterNum helper",
    )
    app_js = must_replace(
        app_js,
        "const chNum = Math.min(10, Math.max(1, parseInt(raw.ch || raw.chapter || 1, 10) || 1));",
        "const chNum = normalizeChapterNum(raw.ch || raw.chapter || CH_META[0].num);",
        "normalizeCustomQuestion chNum",
    )
    app_js = must_replace(
        app_js,
        "const chNum = Math.min(10, Math.max(1, chMatch ? parseInt(chMatch[0], 10) : 1));",
        "const chNum = normalizeChapterNum(chMatch ? chMatch[0] : CH_META[0].num);",
        "parseAiBatch chNum",
    )
    app_js = must_replace(
        app_js,
        "aiBatchDrafts[idx].ch = Math.min(10, Math.max(1, parseInt(chVal, 10) || 1));",
        "aiBatchDrafts[idx].ch = normalizeChapterNum(chVal);",
        "changeBatchChapter chNum",
    )
    app_js = must_replace(
        app_js,
        "ch: Math.min(10, Math.max(1, parseInt(r.chapter, 10) || 1)),",
        "ch: normalizeChapterNum(r.chapter),",
        "importAiDrafts chNum",
    )
    app_js = must_replace(
        app_js,
        """function stepChapter(delta) {
  const cur = Number(state.chapter);
  if (!cur) return;
  const next = cur + delta;
  if (next >= 1 && next <= CH_META.length) selectChapter(next);
}""",
        """function stepChapter(delta) {
  const cur = Number(state.chapter);
  if (!cur) return;
  const idx = CH_META.findIndex((c) => c.num === cur);
  if (idx < 0) return;
  const nextMeta = CH_META[idx + delta];
  if (nextMeta) selectChapter(nextMeta.num);
}""",
        "stepChapter index-based navigation",
    )
    app_js = must_replace(
        app_js,
        """    prevBtn.style.visibility = cur > 1 ? 'visible' : 'hidden';
    nextBtn.style.visibility = cur < CH_META.length ? 'visible' : 'hidden';
    if (cur > 1) prevBtn.textContent = '← ' + CH_META[cur - 2].title + ' · ' + CH_META[cur - 2].topic;
    if (cur < CH_META.length) nextBtn.textContent = CH_META[cur].title + ' · ' + CH_META[cur].topic + ' →';""",
        """    const curIdx = CH_META.findIndex((c) => c.num === cur);
    prevBtn.style.visibility = curIdx > 0 ? 'visible' : 'hidden';
    nextBtn.style.visibility = curIdx >= 0 && curIdx < CH_META.length - 1 ? 'visible' : 'hidden';
    if (curIdx > 0) prevBtn.textContent = '← ' + CH_META[curIdx - 1].title + ' · ' + CH_META[curIdx - 1].topic;
    if (curIdx >= 0 && curIdx < CH_META.length - 1) nextBtn.textContent = CH_META[curIdx + 1].title + ' · ' + CH_META[curIdx + 1].topic + ' →';""",
        "updateChapterPager index-based navigation",
    )

    # Keep last odd visible cheatsheet item balanced across full width inside 2-col card grids
    app_js = must_replace(
        app_js,
        """    let laVis = 0;
    if (laBox) {
      const showLa = tier === 'all' || tier === 'la';
      laBox.hidden = !showLa;
      if (showLa) laVis = laBox.querySelectorAll('.cs-f-item').length;
    }""",
        """    const balanceOddGrid = (listEl) => {
      if (!listEl) return;
      const vis = [];
      listEl.querySelectorAll('.cs-f-item').forEach((li) => {
        li.classList.remove('cs-span-full');
        if (!li.hidden) vis.push(li);
      });
      if (vis.length % 2 === 1) vis[vis.length - 1].classList.add('cs-span-full');
    };
    if (qmList) balanceOddGrid(qmList);

    let laVis = 0;
    if (laBox) {
      const showLa = tier === 'all' || tier === 'la';
      laBox.hidden = !showLa;
      if (showLa) {
        const laList = laBox.querySelector('.cs-la-list');
        laVis = laBox.querySelectorAll('.cs-f-item').length;
        balanceOddGrid(laList);
      }
    }""",
        "applyCheatsheetFilters balanceOddGrid",
    )

    # Ensure extractFormulaLine formats structured card (title + eq lines + bullet points) cleanly without duplicate tier badge
    app_js = must_replace(
        app_js,
        """function extractFormulaLine(li) {
  const tierEl = li.querySelector('.cs-tier');
  const tierTag = tierEl ? '[' + tierEl.textContent.trim() + '] ' : '';
  const body = li.querySelector('.cs-f-body') || li;
  const parts = [];
  const walk = (node) => {
    if (node.nodeType === 3) {
      parts.push(node.nodeValue);
    } else if (node.nodeType === 1) {
      if (node.classList && node.classList.contains('cs-q-refs')) return;
      if (node.classList && node.classList.contains('katex') && node.dataset.tex) {
        parts.push('$' + node.dataset.tex + '$');
      } else {
        node.childNodes.forEach(walk);
      }
    }
  };
  body.childNodes.forEach(walk);
  const line = parts.join('').replace(/\\s+/g, ' ').trim();
  if (line) return '- ' + tierTag + line;
  const texNodes = li.querySelectorAll('.katex[data-tex]');
  if (texNodes.length) {
    return '- ' + tierTag + Array.from(texNodes).map((k) => '$' + k.dataset.tex + '$').join(' ');
  }
  return '';
}""",
        """function extractFormulaLine(li) {
  const tierEl = li.querySelector('.cs-tier');
  const tierTag = tierEl ? '[' + tierEl.textContent.trim() + '] ' : '';
  const body = li.querySelector('.cs-f-body') || li;
  const readInline = (root) => {
    const segs = [];
    const walk = (node) => {
      if (node.nodeType === 3) {
        segs.push(node.nodeValue);
      } else if (node.nodeType === 1) {
        if (node.classList && (node.classList.contains('cs-q-refs') || node.classList.contains('cs-tier'))) return;
        if (node.classList && node.classList.contains('katex') && node.dataset.tex) {
          segs.push('$' + node.dataset.tex.replace(/^\\\\displaystyle\\s+/, '') + '$');
        } else {
          node.childNodes.forEach(walk);
        }
      }
    };
    root.childNodes.forEach(walk);
    return segs.join('').replace(/\\s+/g, ' ').trim();
  };
  const titleEl = body.querySelector('.cs-f-title');
  const eqLines = Array.from(body.querySelectorAll('.cs-eq-line')).map(readInline).filter(Boolean);
  const ptLines = Array.from(body.querySelectorAll('.cs-pt-list li')).map(readInline).filter(Boolean);
  if (titleEl && (eqLines.length || ptLines.length)) {
    const head = readInline(titleEl);
    const tail = [eqLines.join('；'), ptLines.join('；')].filter(Boolean).join(' — ');
    return '- ' + tierTag + head + (tail ? '：' + tail : '');
  }
  const line = readInline(body);
  if (line) return '- ' + tierTag + line;
  const texNodes = li.querySelectorAll('.katex[data-tex]');
  if (texNodes.length) {
    return '- ' + tierTag + Array.from(texNodes).map((k) => '$' + k.dataset.tex.replace(/^\\\\displaystyle\\s+/, '') + '$').join(' ');
  }
  return '';
}""",
        "extractFormulaLine structured card format",
    )

    # Stamp data-tex on every KaTeX span rendered by auto-render so click-to-copy & formula extraction match qm.html 100%
    app_js = must_replace(
        app_js,
        """      throwOnError: false,
      strict: 'ignore',
    });
  } catch (e) {}""",
        """      throwOnError: false,
      strict: 'ignore',
    });
    el.querySelectorAll('.katex').forEach((k) => {
      if (!k.dataset.tex) {
        const ann = k.querySelector('annotation[encoding="application/x-tex"]');
        if (ann && ann.textContent) k.dataset.tex = ann.textContent.trim().replace(/^\\\\displaystyle\\s+/, '');
      }
    });
  } catch (e) {}""",
        "typesetMathIn data-tex stamper",
    )

    # Support 3x3 examkey + question-type filters (choice / blank / short / proof)
    app_js = must_replace(
        app_js,
        """      if (ok && state.filter === 'optional') ok = card.dataset.optional === '1';
      if (ok && state.filter === 'textbook') ok = card.dataset.textbook === '1';
      if (ok && state.filter === 'custom') ok = card.dataset.custom === '1';""",
        """      if (ok && state.filter === 'examkey') ok = card.dataset.examkey === '1';
      if (ok && state.filter === 'custom') ok = card.dataset.custom === '1';
      if (ok && state.filter === 'type_choice') ok = card.dataset.qtype === 'choice';
      if (ok && state.filter === 'type_blank') ok = card.dataset.qtype === 'blank';
      if (ok && state.filter === 'type_short') ok = card.dataset.qtype === 'short';
      if (ok && state.filter === 'type_proof') ok = card.dataset.qtype === 'proof';""",
        "applyFilters type_* support",
    )
    app_js = must_replace(
        app_js,
        "  art.dataset.custom = '1';",
        "  art.dataset.custom = '1';\n  art.dataset.examkey = '0';\n  art.dataset.qtype = /选择|单选|多选/.test(q.type || '') ? 'choice' : /填空/.test(q.type || '') ? 'blank' : /简述|简答/.test(q.type || '') ? 'short' : 'proof';",
        "buildCustomCardElement dataset.qtype",
    )

    # Native bidirectional FORMULA_CATALOG & BUILTIN_Q_LINKS
    app_js = must_replace_re(
        app_js,
        r"const FORMULA_CATALOG = \[[\s\S]*?\];",
        f"const FORMULA_CATALOG = {json.dumps(formula_catalog, ensure_ascii=False)};",
        "FORMULA_CATALOG",
    )
    app_js = must_replace_re(
        app_js,
        r"const BUILTIN_Q_LINKS = \{[\s\S]*?\};",
        f"const BUILTIN_Q_LINKS = {json.dumps(builtin_q_links, ensure_ascii=False)};",
        "BUILTIN_Q_LINKS",
    )
    app_js = must_replace(
        app_js,
        "const tierNames = { s: '必考', a: '高频', b: '速查', la: '搭配线代' };",
        "const tierNames = { s: '核心公式', a: '定律判据', b: '核心概念', la: '数学易错' };",
        "cheatsheet tierNames (filter)",
    )
    app_js = must_replace(
        app_js,
        "chunks.push('#### 搭配线代' + laSub + '\\n' + laItems.join('\\n'));",
        "chunks.push('#### 数学工具与高频易错' + laSub + '\\n' + laItems.join('\\n'));",
        "copyChapterFormulas la heading",
    )
    app_js = must_replace(
        app_js,
        "const tierNames = { all: '全部', s: '必考', a: '高频', b: '速查', la: '搭配线代' };",
        "const tierNames = { all: '全部', s: '核心公式', a: '定律判据', b: '核心概念', la: '数学易错' };",
        "copyChapterFormulas tierNames",
    )

    # Replace QM 10-lab engine with Thermo 6-lab Retina engine
    app_js = must_replace_re(
        app_js,
        r"/\* ==================== INTERACTIVE PHYSICS LABS \(RETINA HIDPI · 10 LABS\) ==================== \*/[\s\S]*?(?=/\* ==================== GLOBAL EVENTS, KEYBOARD REVIEW & FORMULA COPY ==================== \*/)",
        THERMO_LABS_JS,
        "Thermo 6 interactive labs JS",
    )

    # Command Palette LAB_CATALOG & labels
    lab_catalog_obj = [
        {"id": "lab-carnot", "tag": "Ch 01", "label": "卡诺循环 · p–V 与 T–S 双视图与热机效率", "kw": "carnot 卡诺 热机 效率 制冷 等温 绝热"},
        {"id": "lab-vdw", "tag": "Ch 03", "label": "范德瓦尔斯约化等温线与麦克斯韦等面积法则", "kw": "vdw 范德瓦尔斯 麦克斯韦 等面积 相变 临界点 亚稳态"},
        {"id": "lab-maxwell", "tag": "Ch 07", "label": "麦克斯韦速率分布 vs 小孔泻流分子束", "kw": "maxwell 麦克斯韦 速率分布 泻流 分子束 2kT"},
        {"id": "lab-heatcap", "tag": "Ch 07", "label": "量子冻结热容曲线 · 双原子阶梯 & 固体爱因斯坦 / 德拜", "kw": "heatcap 热容 量子冻结 双原子 爱因斯坦 德拜 T3 杜隆珀蒂"},
        {"id": "lab-dist", "tag": "Ch 07", "label": "三大统计分布对比（M.B. / B.E. / F.D.）与费米阶跃展宽", "kw": "dist 玻耳兹曼 玻色 费米 简并 费米能 化学势"},
        {"id": "lab-planck", "tag": "Ch 07", "label": "光子气体与普朗克黑体辐射谱 · 维恩与瑞利-金斯极限", "kw": "planck blackbody 黑体 光子气体 维恩 瑞利金斯 斯特藩"},
    ]
    app_js = must_replace_re(
        app_js,
        r"const LAB_CATALOG = \[[\s\S]*?\];",
        f"const LAB_CATALOG = {json.dumps(lab_catalog_obj, ensure_ascii=False)};",
        "LAB_CATALOG",
    )
    app_js = must_replace(
        app_js,
        "label: '打开物理演示实验室（10 章全覆盖）'",
        "label: '打开物理演示实验室（6 项交互演示）'",
        "command palette lab label",
    )
    app_js = must_replace(
        app_js,
        "kw: 'hub home 主页 学科 切换 数字电子技术 数电'",
        "kw: 'hub home 主页 学科 切换 量子力学 数字电子技术 数电 习思想 数字图像处理'",
        "command palette hub keywords",
    )
    app_js = must_replace(
        app_js,
        "const allBlob = 'all 全部章节 所有章节 10章';",
        f"const allBlob = 'all 全部章节 所有章节 {len(chapters)}章';",
        "command palette allBlob",
    )

    # AI Tutor smart chips & system prompts
    app_js = must_replace_re(
        app_js,
        r"function buildSmartAskChips\(qId\) \{[\s\S]*?return chips",
        """function buildSmartAskChips(qId) {
  const card = document.getElementById(qId);
  const qtype = card ? card.dataset.qtype : '';
  const chips = [
    { label: '用直观热统物理图像讲一遍', prompt: '请用最直观的热力学与统计物理图像把这道题的核心思想讲透，不要说客套废话' },
  ];
  if (card && card.dataset.examkey === '1') {
    chips.push({ label: '拆解考试重点得分步骤', prompt: '这道题是期末考试重点题，请按评分采分点帮我拆解最标准的答题步骤与防丢分检查清单。' });
  }
  if (qtype === 'proof') {
    chips.push({ label: '梳理推导主线与偏导技巧', prompt: '请把这道推导证明题的关键变换思路、麦克斯韦关系或配分函数技巧逐步拆解清楚' });
  } else {
    chips.push({ label: '拆解核心公式与量纲校验', prompt: '请把这道题最关键的公式来源、适用条件与量纲/极限检验讲清楚' });
  }
  chips.push({ label: '考场避坑与同类题迁移', prompt: '考场上遇到同类热统题目怎么快速切入？有哪些容易踩坑的正负号或前提条件？' });
  return chips""",
        "buildSmartAskChips (Thermo)",
    )
    app_js = must_replace(
        app_js,
        """  const sysPrompt =
    '你是一位清晰耐心的量子力学私教（类似 Gemini 对话风格）。请紧扣下面这道题回答学生的追问。\\n' +
    '要求：\\n' +
    '- 简洁直白，先给结论或直觉，再给关键步骤，不说客套废话；\\n' +
    '- 所有数学公式使用标准 KaTeX LaTeX（行内 $...$，独立 $$...$$）；\\n' +
    '- 如学生追问某一步推导，直接聚焦该步讲透。\\n\\n' +
    '【当前题目上下文】\\n' + qCtx;""",
        """  const sysPrompt =
    '你是一位清晰严谨的大学物理《热力学与统计物理学》（参考林宗涵教材）私教。请紧扣下面这道题回答学生的追问。\\n' +
    '要求：\\n' +
    '- 简洁直白，先给物理结论或核心直觉，再给关键推导步骤，绝不说客套废话；\\n' +
    '- 所有数学公式使用标准 KaTeX LaTeX（行内 $...$，独立 $$...$$，不完全微分用 \\\\bar{d}）；\\n' +
    '- 推导偏导数时务必明确标注保持不变的热力学变量下标。\\n\\n' +
    '【当前题目上下文】\\n' + qCtx;""",
        "AI tutor system prompt (Thermo)",
    )
    app_js = must_replace(
        app_js,
        """    '你是一位严谨的大学物理《量子力学》（参考曾谨言《量子力学教程》与 Griffiths《量子力学概论》）助教。',
    '用户会提供包含一道或多道量子力学题目的文字、截图或整份试卷文档（PDF / Word / PPT / LaTeX / Markdown）。请你：',""",
        f"""    '你是一位严谨的大学物理《{course_full}》（参考{textbook}）助教。',
    '用户会提供包含一道或多道热力学与统计物理题目的文字、截图或试卷文档（PDF / Word / PPT / LaTeX / Markdown）。请你：',""",
        "DeepSeek system prompt (Thermo)",
    )
    ch_num_list_str = "、".join(str(c["ch"]) for c in chapters)
    app_js = must_replace(
        app_js,
        "    '3. 将每道题分别归入下列 10 个章节中最贴切的一章（仅填写整数 1~10）：',",
        f"    '3. 将每道题分别归入下列 {len(chapters)} 个章节中最贴切的一章（仅填写对应课本章号：{ch_num_list_str}）：',",
        "DeepSeek prompt chapter count",
    )
    app_js = must_replace(
        app_js,
        "'请完整识别所附文件/图片中的全部量子力学题目（包括公式、选项与各小问），按题号逐题拆分，分别自动归类到对应章节，给出严谨的参考答案、分步详解、考点与易错点，并严格按 ===QM_ITEM=== ... ===END_ITEM=== 格式逐题输出。'",
        "'请完整识别所附文件/图片中的全部《热力学与统计物理》题目（包括公式、选项与各小问），按题号逐题拆分并归类到对应章节，给出严谨的参考答案、分步详解、考点与易错点，并严格按 ===QM_ITEM=== ... ===END_ITEM=== 格式逐题输出。'",
        "DeepSeek file instruction (Thermo)",
    )
    app_js = must_replace(
        app_js,
        "combinedInstruction += '请解析上述文档中的全部量子力学题目，严格按 ===QM_ITEM=== ... ===END_ITEM=== 格式逐题输出。';",
        "combinedInstruction += '请解析上述文档中的全部《热力学与统计物理》题目，严格按 ===QM_ITEM=== ... ===END_ITEM=== 格式逐题输出。';",
        "DeepSeek combined instruction (Thermo)",
    )

    # Export schemas & filenames
    app_js = must_replace(app_js, "schema: 'qm_custom_questions_v1',", f"schema: '{custom_q_key}',", "exportCustomJson schema")
    app_js = must_replace(
        app_js,
        "downloadBlob(blob, '量子力学_自建题库_' + customQuestions.length + '题.json');",
        f"downloadBlob(blob, '{brand_title}_自建题库_' + customQuestions.length + '题.json');",
        "exportCustomJson filename",
    )
    app_js = must_replace(app_js, "schema: 'qm_full_backup_v1',", f"schema: '{slug}_full_backup_v1',", "exportFullBackupJson schema")
    app_js = must_replace(
        app_js,
        "downloadBlob(blob, '量子力学_完整备份_' + stamp + '.json');",
        f"downloadBlob(blob, '{brand_title}_完整备份_' + stamp + '.json');",
        "exportFullBackupJson filename",
    )
    app_js = must_replace(
        app_js,
        "const isFull = parsed && parsed.schema === 'qm_full_backup_v1';",
        f"const isFull = parsed && parsed.schema === '{slug}_full_backup_v1';",
        "importCustomJson schema check",
    )
    app_js = must_replace(
        app_js,
        "'量子力学交互式作业复习网页' + (customQuestions.length ? '（含' + customQuestions.length + '道自建题）' : '') + '.html';",
        f"'{brand_title}交互式复习题库' + (customQuestions.length ? '（含' + customQuestions.length + '道自建题）' : '') + '.html';",
        "exportStandaloneHtml filename",
    )

    # Strip QM demoChat hash hooks & typeset static KaTeX math right on startup BEFORE syncAllCustomCards
    app_js = must_replace_re(
        app_js,
        r"  if \(params\.get\('demoChat'\) === '1'\) \{[\s\S]*?  if \(params\.get\('view'\)\) switchView\(params\.get\('view'\), true\);[\s\S]*?\} else \{",
        "  if (params.get('view')) switchView(params.get('view'), true);\n} else {",
        "strip QM demo hash hooks",
    )
    app_js = must_replace(
        app_js,
        "syncAllCustomCards();\nsyncDsConfigUI();",
        "typesetMathIn(document.getElementById('view-review'));\ntypesetMathIn(document.getElementById('view-cheatsheet'));\nsyncAllCustomCards();\nsyncDsConfigUI();",
        "typeset static KaTeX math on startup",
    )

    # 7. Assemble complete HTML page (100% qm.html DOM skeleton)
    final_html = f"""<!DOCTYPE html>
<html lang="zh-CN">
<head>
<meta charset="UTF-8" />
<meta name="viewport" content="width=device-width, initial-scale=1.0" />
<meta name="color-scheme" content="light dark" />
<title>{esc(page_title)}</title>
<link rel="icon" type="image/png" href="../assets/favicon.png" />
{boot_script}
<link rel="stylesheet" href="../assets/fonts.css" />
<link rel="stylesheet" href="../assets/katex.min.css" />
{qm_style}
</head>
<body>

<div class="sb-backdrop" id="sbBackdrop" onclick="toggleSidebar(false)"></div>

<div class="app-shell">
  <aside class="sidebar" id="sidebar">
    <div class="sb-header">
      <div class="sb-brand-title" title="{esc(course_full)}">{esc(brand_title)}</div>
      <a class="hub-back-link" href="./index.html" onclick="navigateBackToHub(event, this.getAttribute('href'))" title="返回主页">
        <svg class="ico" viewBox="0 0 24 24" fill="none" stroke="currentColor" stroke-width="2" stroke-linecap="round" stroke-linejoin="round"><path d="m15 18-6-6 6-6"/></svg><span>主页</span>
      </a>
    </div>

    <div class="sb-controls">
      <div class="search-box">
        <svg class="ico" viewBox="0 0 24 24" fill="none" stroke="currentColor" stroke-width="1.75" stroke-linecap="round" stroke-linejoin="round"><circle cx="11" cy="11" r="7"/><path d="m20 20-3.5-3.5"/></svg>
        <input id="searchInput" class="search-input" type="text" placeholder="搜索题干、公式或考点" oninput="onSearchInput()" />
        <button type="button" id="searchKbd" class="search-kbd" onclick="openCommandPalette()" title="打开快速命令面板 (Ctrl+K)">Ctrl K</button>
        <button id="searchClear" class="search-clear" onclick="clearSearch()" aria-label="清空搜索">×</button>
      </div>

      <div class="prog-strip" role="button" tabindex="0" onclick="openStatsModal()" onkeydown="if(event.key==='Enter'||event.key===' '){{event.preventDefault();openStatsModal();}}" title="点击查看各章复习总览与薄弱章节 (G)" aria-label="查看复习总览">
        <div class="prog-top">
          <span>进度</span>
          <strong id="progText">0 / {total_q}</strong>
        </div>
        <div class="prog-track"><div class="prog-bar" id="progFill"></div></div>
        <div class="prog-foot">
          <span id="progPct">0%</span>
          <span class="prog-foot-right">
            <span id="starCount">收藏 0 题</span>
            <button type="button" class="prog-reset-btn" onclick="event.stopPropagation(); resetProgress()" title="清空已掌握与收藏记录">重置</button>
          </span>
        </div>
      </div>

      <div class="filter-pills" id="filterPills">
        <span class="filter-glider" id="filterGlider" aria-hidden="true"></span>
        <button class="f-pill active" data-filter="all" onclick="setFilter('all')">全部</button>
        <button class="f-pill" data-filter="unmastered" onclick="setFilter('unmastered')">未掌握</button>
        <button class="f-pill" data-filter="starred" onclick="setFilter('starred')">收藏</button>
        <button class="f-pill" data-filter="examkey" onclick="setFilter('examkey')">★ 重点</button>
        <button class="f-pill" data-filter="type_proof" onclick="setFilter('type_proof')">推导证明</button>
        <button class="f-pill" data-filter="type_short" onclick="setFilter('type_short')">简述题</button>
        <button class="f-pill" data-filter="type_choice" onclick="setFilter('type_choice')">选择题</button>
        <button class="f-pill" data-filter="type_blank" onclick="setFilter('type_blank')">填空题</button>
        <button class="f-pill" id="customFilterPill" data-filter="custom" onclick="setFilter('custom')">自建</button>
      </div>
    </div>

    <div class="sb-list" id="sbList">
      <span class="sb-nav-glider" id="sbNavGlider" aria-hidden="true"></span>
      <div class="sb-section-lbl">章节目录</div>
      <button class="nav-row active" data-ch="all" onclick="selectChapter('all')" title="查看全部 {len(chapters)} 个章节">
        <span class="nav-row-main">
          <span class="nav-idx">All</span>
          <span class="nav-name">全部章节</span>
        </span>
        <span class="nav-end">
          <span class="nav-ratio" id="nav-cnt-all">0/{total_q}</span>
        </span>
      </button>

{chr(10).join(nav_rows_html)}
    </div>

    <div class="sb-footer">
      <button type="button" class="sb-settings-btn" onclick="openSettingsModal()" title="外观、字体大小与 AI 接口设置 (,)">
        <span class="sb-st-left">
          <svg class="ico" viewBox="0 0 24 24" fill="none" stroke="currentColor" stroke-width="1.75" stroke-linecap="round" stroke-linejoin="round"><circle cx="12" cy="12" r="3"/><path d="M19.4 15a1.65 1.65 0 0 0 .33 1.82l.06.06a2 2 0 1 1-2.83 2.83l-.06-.06a1.65 1.65 0 0 0-1.82-.33 1.65 1.65 0 0 0-1 1.51V21a2 2 0 1 1-4 0v-.09A1.65 1.65 0 0 0 9 19.4a1.65 1.65 0 0 0-1.82.33l-.06.06a2 2 0 1 1-2.83-2.83l-.06-.06a1.65 1.65 0 0 0 .33-1.82 1.65 1.65 0 0 0-1.51-1H3a2 2 0 1 1 0-4h.09A1.65 1.65 0 0 0 4.6 9a1.65 1.65 0 0 0-.33-1.82l-.06-.06a2 2 0 1 1 2.83-2.83l.06.06a1.65 1.65 0 0 0 1.82.33H9a1.65 1.65 0 0 0 1-1.51V3a2 2 0 1 1 4 0v.09a1.65 1.65 0 0 0 1 1.51 1.65 1.65 0 0 0 1.82-.33l.06-.06a2 2 0 1 1 2.83 2.83l-.06.06a1.65 1.65 0 0 0-.33 1.82V9c.26.6.85 1 1.51 1H21a2 2 0 1 1 0 4h-.09a1.65 1.65 0 0 0-1.51 1z"/></svg>
          <span>设置</span>
        </span>
        <span class="sb-st-right">
          <span class="st-status-dot warn" id="sbSettingsDot" aria-hidden="true"></span>
          <span id="sbSettingsMeta">系统 · 标准</span>
        </span>
      </button>
    </div>
  </aside>

  <div class="workspace">
    <header class="topbar">
      <div class="read-prog-bar" id="readProgBar" aria-hidden="true"></div>
      <div class="topbar-left">
        <button class="mobile-menu-btn" onclick="toggleSidebar()" aria-label="展开目录"><svg class="ico" viewBox="0 0 24 24" fill="none" stroke="currentColor" stroke-width="1.8" stroke-linecap="round"><path d="M4 6h16M4 12h16M4 18h16"/></svg></button>
        <div class="seg-nav has-glider" role="tablist">
          <span class="seg-glider" aria-hidden="true"></span>
          <button class="seg-tab active" data-view="review" onclick="switchView('review')"><svg class="ico" viewBox="0 0 24 24" fill="none" stroke="currentColor" stroke-width="1.7" stroke-linecap="round" stroke-linejoin="round"><path d="M4 19.5A2.5 2.5 0 0 1 6.5 17H20"/><path d="M6.5 2H20v20H6.5A2.5 2.5 0 0 1 4 19.5v-15A2.5 2.5 0 0 1 6.5 2z"/></svg><span>分章刷题</span></button>
          <button class="seg-tab" data-view="cheatsheet" onclick="switchView('cheatsheet')"><svg class="ico" viewBox="0 0 24 24" fill="none" stroke="currentColor" stroke-width="1.7" stroke-linecap="round" stroke-linejoin="round"><path d="M12 3l1.9 5.8L20 11l-6.1 2.2L12 19l-1.9-5.8L4 11l6.1-2.2z"/></svg><span>公式总表</span></button>
          <button class="seg-tab" data-view="lab" onclick="switchView('lab')">{lab_svg}<span>物理演示</span></button>
        </div>
      </div>

      <div class="topbar-right">
        <div class="topbar-actions" id="reviewActions">
          <button class="tb-btn" id="quizBtn" onclick="toggleQuizMode()"><svg class="ico" viewBox="0 0 24 24" fill="none" stroke="currentColor" stroke-width="1.7" stroke-linecap="round" stroke-linejoin="round"><path d="M17.94 17.94A10.07 10.07 0 0 1 12 20c-7 0-11-8-11-8a18.45 18.45 0 0 1 5.06-5.94M9.9 4.24A9.12 9.12 0 0 1 12 4c7 0 11 8 11 8a18.5 18.5 0 0 1-2.16 3.19m-6.72-1.07a3 3 0 1 1-4.24-4.24"/><line x1="1" y1="1" x2="23" y2="23"/></svg><span>自测</span></button>
          <button class="tb-btn hide-sm" data-batch="ans" onclick="batchReveal('ans')">答案</button>
          <button class="tb-btn hide-sm" data-batch="sol" onclick="batchReveal('sol')">详解</button>
          <button class="tb-btn hide-sm" data-batch="kp" onclick="batchReveal('kp')">知识点</button>
        </div>
        <button class="tb-btn tb-primary" onclick="openAddModal('ai')">
          <svg class="ico" viewBox="0 0 24 24" fill="none" stroke="currentColor" stroke-width="2" stroke-linecap="round"><path d="M12 5v14M5 12h14"/></svg><span>加题</span><span class="tb-count" id="customCountBadge" hidden>0</span>
        </button>
      </div>
    </header>

    <main id="view-review" class="reading-col">
      <div class="quiz-focus-bar" id="quizFocusBar" hidden>
        <div class="qf-left">
          <span class="qf-dot" aria-hidden="true"></span>
          <span>自测</span>
          <span>·</span>
          <span>待攻克 <strong id="qfRemain">0</strong> / <span id="qfTotal">{total_q}</span></span>
          <span id="qfSessionWrap" hidden>· 已攻克 <strong id="qfSession">0</strong></span>
          <button type="button" class="qf-timer" id="qfTimer" onclick="toggleQuizTimer()" title="点击暂停或继续计时">00:00</button>
        </div>
        <div class="qf-ops">
          <button type="button" class="tb-btn" id="focusModeBtn" onclick="toggleFocusMode()" title="单题卡片专注刷题">单题专注</button>
          <button type="button" class="tb-btn" id="qfUnmasteredBtn" onclick="toggleQuizUnmastered()">仅未掌握</button>
          <button type="button" class="tb-btn" onclick="pickRandomQuestion()">随机抽题</button>
        </div>
        <div class="qf-prog-track" aria-hidden="true"><div class="qf-prog-fill" id="qfProgFill"></div></div>
      </div>

      <div class="focus-ctx-bar" id="focusCtxBar" hidden>
        <span class="focus-ctx-ch" id="focusCtxCh"></span>
        <span class="focus-ctx-hint">Space 答案 · S 详解 · P 知识点 · F 公式 · N 掌握并下一题 · ←/→ 切题</span>
      </div>

      <div class="focus-done-card" id="focusDoneCard" hidden>
        <h4>本轮待攻克已全部掌握</h4>
        <p id="focusDoneStats">本轮攻克 0 题 · 用时 00:00</p>
        <div class="focus-done-ops">
          <button type="button" class="tb-btn active" onclick="setFilter('all')">查看全部题目</button>
          <button type="button" class="tb-btn" onclick="toggleQuizMode()">退出自测</button>
        </div>
      </div>

      <div class="status-line" id="filterStatusLine" hidden>
        <div>筛选结果：<strong id="visibleCount">{total_q}</strong> / <span id="totalCountSpan">{total_q}</span> 题</div>
        <div>
          <button class="text-link-btn" onclick="resetFilters()"><span>清除筛选</span></button>
        </div>
      </div>

      <div id="emptyState" class="empty-state">
        <p style="font-size:14.5px;font-weight:600;color:var(--fg);margin:0 0 12px 0;">无匹配题目</p>
        <button class="tb-btn active" onclick="resetFilters()">重置筛选</button>
      </div>

{chr(10).join(chapters_html)}

      <div class="focus-pager" id="focusPager" hidden>
        <button type="button" class="tb-btn" id="focusPrevBtn" onclick="stepFocusCard(-1)">← 上一题</button>
        <span class="focus-pos" id="focusPosText">1 / 1</span>
        <div class="focus-pager-r">
          <button type="button" class="tb-btn focus-master-next" id="focusMasterNextBtn" onclick="masterAndNextFocusCard()" title="标记已掌握并进入下一题 (快捷键 N)">掌握并下一题</button>
          <button type="button" class="tb-btn active" id="focusNextBtn" onclick="stepFocusCard(1)">下一题 →</button>
        </div>
      </div>

      <div class="chapter-pager" id="chapterPager" hidden>
        <button class="pager-btn" id="prevChBtn" onclick="stepChapter(-1)">← 上一章</button>
        <button class="pager-btn" id="nextChBtn" onclick="stepChapter(1)">下一章 →</button>
      </div>
    </main>

    <section id="view-cheatsheet" class="wide-col" hidden>
      <div class="page-hero">
        <div>
          <h2>公式总表与全章知识速查</h2>
          <p id="csHeroSub">点击公式复制 LaTeX · 点击题号直达原题</p>
        </div>
        <button class="tb-btn" onclick="window.print()"><svg class="ico" viewBox="0 0 24 24" fill="none" stroke="currentColor" stroke-width="1.7" stroke-linecap="round" stroke-linejoin="round"><polyline points="6 9 6 2 18 2 18 9"/><path d="M6 18H4a2 2 0 0 1-2-2v-5a2 2 0 0 1 2-2h16a2 2 0 0 1 2 2v5a2 2 0 0 1-2 2h-2"/><rect x="6" y="14" width="12" height="8"/></svg><span>打印</span></button>
      </div>

      <div class="cs-toolbar">
        <div class="cs-filter-bar" id="csFilterBar" role="tablist" aria-label="按公式层级筛选">
          <span class="cs-filter-glider" id="csFilterGlider" aria-hidden="true"></span>
          <button type="button" class="cs-f-btn active" data-tier="all" onclick="setCsTierFilter('all')"><span>全部</span><span class="cs-f-cnt">{tier_counts['all']}</span></button>
          <button type="button" class="cs-f-btn" data-tier="s" onclick="setCsTierFilter('s')"><span class="cs-dot dot-s"></span><span>核心公式</span><span class="cs-f-cnt">{tier_counts['s']}</span></button>
          <button type="button" class="cs-f-btn" data-tier="a" onclick="setCsTierFilter('a')"><span class="cs-dot dot-a"></span><span>定律判据</span><span class="cs-f-cnt">{tier_counts['a']}</span></button>
          <button type="button" class="cs-f-btn" data-tier="b" onclick="setCsTierFilter('b')"><span class="cs-dot dot-b"></span><span>核心概念</span><span class="cs-f-cnt">{tier_counts['b']}</span></button>
          <button type="button" class="cs-f-btn" data-tier="la" onclick="setCsTierFilter('la')"><span class="cs-dot dot-la"></span><span>数学易错</span><span class="cs-f-cnt">{tier_counts['la']}</span></button>
        </div>
        <div class="cs-ch-jump" id="csChJump" aria-label="公式总表章节快速跳转">{cs_jump_pills_html}</div>
      </div>

      <div id="csEmptyState" class="empty-state">
        <p style="font-size:14.5px;font-weight:600;color:var(--fg);margin:0 0 12px 0;">无匹配章节公式</p>
        <button class="tb-btn active" onclick="resetCheatsheetFilters()">重置筛选</button>
      </div>

      <div class="cs-grid">
{chr(10).join(cs_cards_html)}
      </div>
    </section>

    <section id="view-lab" class="wide-col" hidden>
{THERMO_LABS_HTML}
    </section>
  </div>
</div>

{modals_html}

<script src="../assets/katex-bundle.min.js"></script>
{app_js}
<script src="../assets/site-music-player.js" defer></script>
</body>
</html>
"""

    out_path.parent.mkdir(parents=True, exist_ok=True)
    out_path.write_text(final_html, encoding="utf-8")
    print(
        f"BUILT {out_path} ({len(final_html.encode('utf-8')):,} bytes, "
        f"{len(chapters)} chapters, {total_q} questions, {tier_counts['all']} cheatsheet items, 6 labs) "
        f"from {qm_path.name}"
    )
