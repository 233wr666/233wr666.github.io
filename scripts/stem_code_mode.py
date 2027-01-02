#!/usr/bin/env python3
"""
Archetype C (stem-code) Subject Builder — Derived directly from study/qm.html.

Preserves 100% of study/qm.html's design tokens, Material 3 springs, GPU gliders,
View Transition eye-comfort theme switch, cross-page spatial choreography,
Settings Modal, Command Palette (Ctrl+K), Stats Modal (G), Self-Test Focus Bar,
Add-Question workbench, per-question AI Tutor, and offline KaTeX typesetting,
while supporting textbook figures (.tb-figure) and clean, non-intrusive
Knowledge Point <-> MATLAB Code pairing only where concepts match learned scripts.
"""
import html
import json
import re
from pathlib import Path


def esc(s: str) -> str:
    return html.escape("" if s is None else str(s), quote=True)


def must_replace(text: str, old: str, new: str, label: str) -> str:
    if old not in text:
        raise RuntimeError(f"[stem-code] Missing anchor for {label}: {old[:110]!r}")
    return text.replace(old, new, 1)


def must_replace_re(text: str, pattern: str, repl: str, label: str, flags: int = 0) -> str:
    new_text, n = re.subn(pattern, lambda _: repl, text, count=1, flags=flags)
    if n != 1:
        raise RuntimeError(f"[stem-code] Regex anchor failed ({n} matches) for {label}")
    return new_text


MATLAB_KEYWORDS = {
    "break", "case", "catch", "classdef", "continue", "else", "elseif", "end",
    "for", "function", "global", "if", "otherwise", "parfor", "persistent",
    "return", "spmd", "switch", "try", "while", "clear", "clc", "close",
}

MATLAB_BUILTINS = {
    "imread", "imwrite", "imshow", "imfinfo", "im2double", "im2uint8", "imabsdiff",
    "imcomplement", "imresize", "imrotate", "imwarp", "imhist", "histeq", "adapthisteq",
    "imhistmatch", "fspecial", "imfilter", "imgaussfilt", "medfilt2", "imsharpen",
    "imbilatfilt", "imguidedfilter", "imgradient", "imnoise", "psnr", "ssim", "entropy",
    "fft2", "ifft2", "fftshift", "ifftshift", "dct2", "idct2", "dwt2", "radon", "iradon",
    "phantom", "mat2gray", "psf2otf", "deconvwnr", "rgb2gray", "rgb2hsv", "hsv2rgb",
    "rgb2lab", "lab2rgb", "rgb2ycbcr", "ycbcr2rgb", "ind2rgb", "strel", "imerode",
    "imdilate", "imopen", "imclose", "imtophat", "imbothat", "imreconstruct", "imfill",
    "imclearborder", "bwmorph", "bwareaopen", "bwconncomp", "bwboundaries", "bwdist",
    "imhmin", "imimposemin", "watershed", "edge", "graythresh", "otsuthresh",
    "multithresh", "adaptthresh", "imbinarize", "imquantize", "imsegkmeans", "kmeans",
    "regionprops", "label2rgb", "normxcorr2", "corr2", "poly2mask", "fitgeotform2d",
    "graycomatrix", "graycoprops", "imageDatastore", "trainNetwork", "classify",
    "convolution2dLayer", "batchNormalizationLayer", "reluLayer", "maxPooling2dLayer",
    "fullyConnectedLayer", "softmaxLayer", "classificationLayer", "imageInputLayer",
    "blockproc", "padarray", "bitget", "fliplr", "flipud", "meshgrid", "hypot",
    "prctile", "movmean", "histcounts", "cumsum", "figure", "subplot", "title",
    "fprintf", "sprintf", "plot", "xlim", "ylim", "legend", "grid", "xlabel", "ylabel",
}


def highlight_matlab_line(line: str) -> str:
    """Deterministic MATLAB syntax highlighter (handles transpose ' vs string '...')."""
    out = []
    i = 0
    n = len(line)
    prev_tok = "start"
    while i < n:
        ch = line[i]
        if ch == "%":
            out.append(f'<span class="mt-cmt">{esc(line[i:])}</span>')
            break
        if ch == "'" and prev_tok != "val":
            j = i + 1
            while j < n:
                if line[j] == "'":
                    if j + 1 < n and line[j + 1] == "'":
                        j += 2
                        continue
                    j += 1
                    break
                j += 1
            out.append(f'<span class="mt-str">{esc(line[i:j])}</span>')
            i = j
            prev_tok = "val"
            continue
        if ch == '"':
            j = i + 1
            while j < n and line[j] != '"':
                j += 1
            j = min(n, j + 1)
            out.append(f'<span class="mt-str">{esc(line[i:j])}</span>')
            i = j
            prev_tok = "val"
            continue
        if ch.isalpha() or ch == "_":
            j = i + 1
            while j < n and (line[j].isalnum() or line[j] == "_"):
                j += 1
            word = line[i:j]
            if word in MATLAB_KEYWORDS:
                out.append(f'<span class="mt-kw">{esc(word)}</span>')
            elif word in MATLAB_BUILTINS:
                out.append(f'<span class="mt-fn">{esc(word)}</span>')
            else:
                out.append(esc(word))
            i = j
            prev_tok = "val"
            continue
        if ch.isdigit():
            j = i + 1
            while j < n and (line[j].isdigit() or line[j] in ".eE+-"):
                if line[j] in "+-" and line[j - 1] not in "eE":
                    break
                j += 1
            out.append(f'<span class="mt-num">{esc(line[i:j])}</span>')
            i = j
            prev_tok = "val"
            continue
        out.append(esc(ch))
        if ch in ")]}":
            prev_tok = "val"
        elif not ch.isspace():
            prev_tok = "op"
        i += 1
    return "".join(out)


def highlight_matlab(code: str) -> str:
    return "\n".join(highlight_matlab_line(ln) for ln in code.strip("\n").splitlines())


def render_md_math(text: str) -> str:
    """Convert Markdown + KaTeX math ($...$, $$...$$) + figures (![alt](src)) to clean HTML."""
    if not text:
        return ""
    s = str(text).replace("\r\n", "\n").strip()

    # 1. Protect display math $$...$$ and inline math $...$
    math_tokens = []

    def hold_display(m):
        raw = m.group(0)
        inner = raw[2:-2].strip()
        idx = len(math_tokens)
        math_tokens.append(("display", raw, inner))
        return f"\n@@DIP_MATH_{idx}@@\n"

    def hold_inline(m):
        raw = m.group(0)
        inner = raw[1:-1].strip()
        idx = len(math_tokens)
        math_tokens.append(("inline", raw, inner))
        return f"@@DIP_MATH_{idx}@@"

    s = re.sub(r"\$\$[\s\S]+?\$\$", hold_display, s)
    s = re.sub(r"(?<!\$)\$(?!\$)(?:\\\$|[^\n$])+\$(?!\$)", hold_inline, s)

    def fmt_inline(line: str) -> str:
        code_toks = []

        def hold_code(m):
            idx = len(code_toks)
            code_toks.append(m.group(1))
            return f"@@DIP_ICODE_{idx}@@"

        t = re.sub(r"`([^`\n]+)`", hold_code, line)
        t = esc(t)
        t = re.sub(r"\*\*([^*]+)\*\*", r"<strong>\1</strong>", t)
        t = re.sub(
            r"@@DIP_ICODE_(\d+)@@",
            lambda m: f"<code>{esc(code_toks[int(m.group(1))])}</code>",
            t,
        )

        def restore_math(m):
            kind, raw, inner = math_tokens[int(m.group(1))]
            if kind == "display":
                return f'<div class="math-block" data-tex-block="{esc(inner)}">{esc(raw)}</div>'
            return esc(raw)

        t = re.sub(r"@@DIP_MATH_(\d+)@@", restore_math, t)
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
    list_stack = []
    para = []

    def flush_para():
        if para:
            out.append("<p>" + "<br>".join(fmt_inline(x) for x in para) + "</p>")
            para.clear()

    def close_lists():
        while list_stack:
            out.append(f"</{list_stack.pop()}>")

    i = 0
    while i < len(lines):
        raw_ln = lines[i]
        trimmed = raw_ln.strip()
        if not trimmed:
            flush_para()
            close_lists()
            i += 1
            continue

        # Standalone image ![caption](src)
        m_img = re.fullmatch(r"!\[([^\]]*)\]\(([^)\s]+)\)", trimmed)
        if m_img:
            flush_para()
            close_lists()
            cap = m_img.group(1).strip()
            src = m_img.group(2).strip()
            cap_html = f"<figcaption>{fmt_inline(cap)}</figcaption>" if cap else ""
            out.append(
                f'<figure class="tb-figure">'
                f'<div class="tb-img-frame" role="button" tabindex="0" onclick="openDipLightbox(this.querySelector(\'img\').src, this.querySelector(\'img\').alt)" onkeydown="if(event.key===\'Enter\'||event.key===\' \'){{event.preventDefault();this.click();}}" title="点击放大查看"><img src="{esc(src)}" alt="{esc(cap or "题目附图")}" loading="lazy" decoding="async" /></div>'
                f"{cap_html}</figure>"
            )
            i += 1
            continue

        # Fenced code block ```...```
        if trimmed.startswith("```"):
            flush_para()
            close_lists()
            code_lines = []
            i += 1
            while i < len(lines) and not lines[i].strip().startswith("```"):
                code_lines.append(lines[i])
                i += 1
            if i < len(lines):
                i += 1
            out.append(f'<pre class="matlab-pre"><code>{esc(chr(10).join(code_lines))}</code></pre>')
            continue

        # Standalone display math token
        m_math = re.fullmatch(r"@@DIP_MATH_(\d+)@@", trimmed)
        if m_math:
            kind, raw_m, inner = math_tokens[int(m_math.group(1))]
            if kind == "display":
                flush_para()
                close_lists()
                out.append(f'<div class="math-block" data-tex-block="{esc(inner)}">{esc(raw_m)}</div>')
                i += 1
                continue

        # Markdown table
        if "|" in trimmed and i + 1 < len(lines) and is_table_sep(lines[i + 1]):
            flush_para()
            close_lists()
            headers = split_row(trimmed)
            i += 2
            rows = []
            while i < len(lines) and lines[i].strip() and "|" in lines[i]:
                rows.append(split_row(lines[i]))
                i += 1
            thead = "<thead><tr>" + "".join(f"<th>{fmt_inline(h)}</th>" for h in headers) + "</tr></thead>"
            tbody = "<tbody>" + "".join(
                "<tr>" + "".join(f"<td>{fmt_inline(r[c] if c < len(r) else '')}</td>" for c in range(len(headers))) + "</tr>"
                for r in rows
            ) + "</tbody>"
            out.append(f'<div class="md-table-wrap"><table class="q-table">{thead}{tbody}</table></div>')
            continue

        # Blockquote
        m_bq = re.match(r"^>\s?(.*)$", trimmed)
        if m_bq:
            flush_para()
            close_lists()
            out.append(f'<blockquote class="md-quote">{fmt_inline(m_bq.group(1))}</blockquote>')
            i += 1
            continue

        # Unordered list
        m_ul = re.match(r"^[-*•]\s+(.+)$", trimmed)
        if m_ul:
            flush_para()
            if not list_stack or list_stack[-1] != "ul":
                close_lists()
                out.append("<ul>")
                list_stack.append("ul")
            out.append(f"<li>{fmt_inline(m_ul.group(1))}</li>")
            i += 1
            continue

        # Ordered list
        m_ol = re.match(r"^(\d+)[.)、]\s+(.+)$", trimmed)
        if m_ol:
            flush_para()
            if not list_stack or list_stack[-1] != "ol":
                close_lists()
                out.append("<ol>")
                list_stack.append("ol")
            out.append(f"<li>{fmt_inline(m_ol.group(2))}</li>")
            i += 1
            continue

        close_lists()
        para.append(trimmed)
        i += 1

    flush_para()
    close_lists()
    return "\n".join(out)


def short_title(stem: str, limit: int = 20) -> str:
    s = re.sub(r"!\[[^\]]*\]\([^)]+\)", "", stem)
    s = re.sub(r"\$\$[\s\S]+?\$\$", "", s)
    s = re.sub(r"\$[^$]+\$", "", s)
    s = re.sub(r"[*`#>\[\]()]", "", s)
    s = re.sub(r"\s+", " ", s).strip()
    s = re.sub(r"^\d+[.、]\s*", "", s)
    return s if len(s) <= limit else s[:limit] + "…"


DIP_EXTRA_CSS = r"""
  /* === DIP STEM-CODE PERSONALIZATION CSS (EXTENDING QM GOLDEN MASTER) === */
  :root {
    --code-fg: #0369a1;
    --code-bg: #f0f9ff;
    --code-bd: #bae6fd;
    --code-dot: #0ea5e9;
    --mt-bg: #f8fafc;
    --mt-border: #e2e8f0;
    --mt-fg: #1e293b;
    --mt-cmt: #64748b;
    --mt-kw: #7c3aed;
    --mt-fn: #0284c7;
    --mt-str: #059669;
    --mt-num: #d97706;
  }
  [data-theme="dark"] {
    --code-fg: #7dd3fc;
    --code-bg: rgba(14, 165, 233, 0.12);
    --code-bd: rgba(56, 189, 248, 0.30);
    --code-dot: #38bdf8;
    --mt-bg: #0c0d11;
    --mt-border: rgba(255, 255, 255, 0.09);
    --mt-fg: #e2e8f0;
    --mt-cmt: #6b7280;
    --mt-kw: #c4b5fd;
    --mt-fn: #38bdf8;
    --mt-str: #6ee7b7;
    --mt-num: #fbbf24;
  }

  /* Textbook / Exam Figures (crisp white card in both Light & OLED Dark modes) */
  .tb-figure {
    margin: 12px 0;
    text-align: center;
  }
  .tb-img-frame {
    display: inline-block;
    max-width: 100%;
    padding: 10px 14px;
    border-radius: 10px;
    background: #ffffff;
    border: 1px solid var(--border);
    box-shadow: 0 1px 4px rgba(0, 0, 0, 0.04);
    cursor: zoom-in;
    transition: transform 200ms var(--spring-snappy), box-shadow 200ms var(--ease-emphasized);
  }
  .tb-img-frame:hover {
    transform: translateY(-1px);
    box-shadow: 0 6px 18px rgba(0, 0, 0, 0.09);
  }
  .tb-img-frame img {
    border: none;
    padding: 0;
    border-radius: 4px;
    background: transparent;
  }
  @media (max-width: 600px) {
    .tb-img-frame { padding: 6px 8px; }
  }
  [data-theme="dark"] .tb-img-frame {
    border-color: rgba(255, 255, 255, 0.14);
    box-shadow: 0 2px 10px rgba(0, 0, 0, 0.35);
  }
  [data-theme="dark"] .tb-figure:not(.custom-fig) img,
  [data-theme="dark"] .tb-img-frame img,
  [data-theme="dark"] .mc-fig-wrap img,
  [data-theme="dark"] .dip-lb-stage img {
    filter: none !important;
    mix-blend-mode: normal !important;
  }

  /* MATLAB Library Comparison Preview Figure */
  .mc-fig-wrap {
    margin: 4px 0 14px 0;
  }
  .mc-fig-btn {
    position: relative;
    display: block;
    width: 100%;
    padding: 12px 14px;
    border-radius: var(--radius-sm);
    border: 1px solid var(--border);
    background: #ffffff;
    cursor: zoom-in;
    overflow: hidden;
    text-align: center;
    transition: border-color 180ms var(--ease-emphasized), box-shadow 220ms var(--ease-emphasized), transform 220ms var(--spring-snappy);
  }
  [data-theme="dark"] .mc-fig-btn {
    border-color: rgba(255, 255, 255, 0.14);
    box-shadow: 0 2px 12px rgba(0, 0, 0, 0.34);
  }
  .mc-fig-btn:hover {
    border-color: var(--code-bd);
    box-shadow: 0 8px 24px rgba(14, 165, 233, 0.12);
    transform: translateY(-1px);
  }
  .mc-fig-btn img {
    display: block;
    max-width: 100%;
    max-height: 440px;
    width: auto;
    height: auto;
    margin: 0 auto;
    border-radius: 4px;
  }
  .mc-fig-zoom-hint {
    position: absolute;
    right: 12px;
    bottom: 10px;
    display: inline-flex;
    align-items: center;
    gap: 4px;
    padding: 3px 10px;
    border-radius: 99px;
    background: rgba(15, 23, 42, 0.72);
    color: #f8fafc;
    font-size: 11.5px;
    font-weight: 500;
    opacity: 0;
    transform: translateY(3px);
    transition: opacity 180ms var(--ease-emphasized), transform 180ms var(--spring-snappy);
    pointer-events: none;
  }
  .mc-fig-btn:hover .mc-fig-zoom-hint,
  .mc-fig-btn:focus-visible .mc-fig-zoom-hint {
    opacity: 1;
    transform: translateY(0);
  }
  .mc-fig-cap {
    margin-top: 6px;
    font-size: 12px;
    color: var(--fg-muted);
    text-align: center;
    line-height: 1.5;
  }

  /* Click-to-Zoom Image Lightbox Modal */
  .dip-lb-backdrop {
    position: fixed;
    inset: 0;
    z-index: 1600;
    display: flex;
    align-items: center;
    justify-content: center;
    padding: 24px;
    background: rgba(9, 11, 16, 0.76);
    backdrop-filter: blur(8px);
    -webkit-backdrop-filter: blur(8px);
    opacity: 0;
    pointer-events: none;
    transition: opacity 200ms var(--ease-emphasized);
  }
  .dip-lb-backdrop.open {
    opacity: 1;
    pointer-events: auto;
  }
  .dip-lb-card {
    position: relative;
    max-width: min(94vw, 1360px);
    max-height: 90vh;
    display: flex;
    flex-direction: column;
    gap: 10px;
    transform: scale(0.96);
    transition: transform 240ms var(--spring-snappy);
  }
  .dip-lb-backdrop.open .dip-lb-card {
    transform: scale(1);
  }
  .dip-lb-stage {
    padding: 14px 16px;
    border-radius: 14px;
    background: #ffffff;
    box-shadow: 0 24px 60px rgba(0, 0, 0, 0.45);
    overflow: auto;
  }
  .dip-lb-stage img {
    display: block;
    max-width: min(88vw, 1280px);
    max-height: 78vh;
    width: auto;
    height: auto;
    margin: 0 auto;
  }
  .dip-lb-bar {
    display: flex;
    align-items: center;
    justify-content: space-between;
    gap: 12px;
    color: #f1f5f9;
    font-size: 13px;
    padding: 0 4px;
  }
  .dip-lb-close {
    width: 34px;
    height: 34px;
    border-radius: 99px;
    border: 1px solid rgba(255, 255, 255, 0.22);
    background: rgba(15, 23, 42, 0.72);
    color: #ffffff;
    font-size: 18px;
    line-height: 1;
    cursor: pointer;
    display: inline-flex;
    align-items: center;
    justify-content: center;
    flex-shrink: 0;
    transition: background-color 150ms ease, transform 180ms var(--spring-snappy);
  }
  .dip-lb-close:hover {
    background: rgba(255, 255, 255, 0.18);
    transform: scale(1.06);
  }

  /* MATLAB Syntax & Function Quick-Reference Card (in #view-lab) */
  .mt-ref-card {
    margin-bottom: var(--sp-5);
    padding: 18px 20px;
    border-radius: var(--radius-md);
    background: var(--surface);
    border: 1px solid var(--border);
    box-shadow: var(--shadow-sm);
    scroll-margin-top: 132px;
  }
  .mt-ref-head {
    display: flex;
    align-items: center;
    justify-content: space-between;
    gap: 12px;
    flex-wrap: wrap;
    margin-bottom: 12px;
  }
  .mt-ref-title-wrap {
    display: flex;
    align-items: center;
    gap: 10px;
    flex-wrap: wrap;
  }
  .mt-ref-title {
    margin: 0;
    font-size: 16px;
    font-weight: 650;
    color: var(--fg);
  }
  .mt-ref-sub {
    font-size: 12.2px;
    color: var(--fg-muted);
  }
  .mt-ref-bar {
    display: flex;
    align-items: center;
    justify-content: space-between;
    gap: 10px;
    flex-wrap: wrap;
    margin-bottom: 12px;
  }
  .mt-ref-pills {
    display: flex;
    align-items: center;
    gap: 6px;
    flex-wrap: wrap;
  }
  .mt-ref-pill {
    height: 28px;
    padding: 0 11px;
    border-radius: 99px;
    border: 1px solid var(--border);
    background: var(--surface-recessed);
    color: var(--fg-secondary);
    font-family: inherit;
    font-size: 12px;
    font-weight: 550;
    cursor: pointer;
    transition: background-color 150ms ease, color 150ms ease, border-color 150ms ease;
  }
  .mt-ref-pill:hover { color: var(--fg); border-color: var(--border-strong); }
  .mt-ref-pill.active {
    background: var(--code-bg);
    color: var(--code-fg);
    border-color: var(--code-bd);
    font-weight: 650;
  }
  .mt-ref-search {
    height: 30px;
    width: 190px;
    max-width: 100%;
    padding: 0 11px;
    border-radius: 99px;
    border: 1px solid var(--border);
    background: var(--surface-recessed);
    color: var(--fg);
    font-family: inherit;
    font-size: 12.2px;
    outline: none;
    transition: border-color 150ms ease, box-shadow 150ms ease;
  }
  .mt-ref-search:focus {
    border-color: var(--code-dot);
    box-shadow: 0 0 0 3px var(--code-bg);
  }
  .mt-ref-table-wrap {
    overflow-x: auto;
    border-radius: var(--radius-xs);
    border: 1px solid var(--border);
  }
  .mt-ref-table {
    width: 100%;
    border-collapse: collapse;
    font-size: 12.8px;
    line-height: 1.55;
  }
  .mt-ref-table th {
    text-align: left;
    padding: 8px 11px;
    font-size: 11.5px;
    font-weight: 650;
    color: var(--fg-muted);
    background: var(--surface-recessed);
    border-bottom: 1px solid var(--border);
    white-space: nowrap;
  }
  .mt-ref-table td {
    padding: 8px 11px;
    border-bottom: 1px solid var(--border);
    vertical-align: middle;
  }
  .mt-ref-table tr:last-child td { border-bottom: none; }
  .mt-ref-table tr[hidden] { display: none !important; }
  .mt-ref-fn {
    font-family: var(--font-mono);
    font-size: 12.2px;
    font-weight: 650;
    color: var(--mt-fn);
    white-space: nowrap;
  }
  .mt-ref-mean {
    color: var(--fg-secondary);
    min-width: 180px;
  }
  .mt-ref-use-cell {
    display: flex;
    align-items: center;
    justify-content: space-between;
    gap: 8px;
  }
  .mt-ref-code {
    font-family: var(--font-mono);
    font-size: 11.8px;
    padding: 3px 7px;
    border-radius: 6px;
    background: var(--mt-bg);
    border: 1px solid var(--mt-border);
    color: var(--mt-fg);
    white-space: nowrap;
  }
  .mt-ref-cp {
    flex-shrink: 0;
    height: 24px;
    padding: 0 7px;
    border-radius: 6px;
    border: 1px solid var(--border);
    background: var(--surface);
    color: var(--fg-muted);
    font-size: 11px;
    font-family: inherit;
    cursor: pointer;
    transition: color 140ms ease, border-color 140ms ease, background-color 140ms ease;
  }
  .mt-ref-cp:hover { color: var(--fg); border-color: var(--border-strong); background: var(--surface-hover); }
  .mt-ref-cp.copied { color: var(--ans-fg); border-color: var(--ans-bd); background: var(--ans-bg); }
  .mt-ref-empty {
    padding: 18px;
    text-align: center;
    font-size: 12.8px;
    color: var(--fg-muted);
  }
  .tb-img-frame img {
    display: block;
    max-width: 100%;
    max-height: 300px;
    width: auto;
    height: auto;
    margin: 0 auto;
    border-radius: 4px;
  }
  .tb-figure figcaption {
    margin-top: 6px;
    font-size: 12px;
    color: var(--fg-muted);
    line-height: 1.5;
  }

  /* MCQ compact options list */
  .q-body .mcq-opts {
    margin-top: 8px;
  }

  /* Disclosure MATLAB Code Button & Panel */
  .dot-code { background: var(--code-dot); }
  .disc-code.open {
    background: var(--code-bg);
    border-color: var(--code-bd);
    color: var(--code-fg);
  }
  .panel-code {
    background: var(--surface-recessed);
    border: 1px solid var(--code-bd);
  }
  .head-code { color: var(--code-fg); }

  .panel-head-row {
    display: flex;
    align-items: center;
    justify-content: space-between;
    flex-wrap: wrap;
    gap: 8px;
    margin-bottom: var(--sp-3);
  }
  .panel-head-row .panel-head { margin-bottom: 0; }
  .panel-head-left {
    display: flex;
    align-items: center;
    gap: 8px;
    flex-wrap: wrap;
  }
  .code-topic-pill {
    font-size: 11.5px;
    font-weight: 560;
    padding: 2px 9px;
    border-radius: 99px;
    background: var(--code-bg);
    color: var(--code-fg);
    border: 1px solid var(--code-bd);
  }
  .panel-copy-btn {
    display: inline-flex;
    align-items: center;
    gap: 4px;
    height: 26px;
    padding: 0 9px;
    border-radius: 99px;
    border: 1px solid var(--border);
    background: var(--surface);
    color: var(--fg-muted);
    font-size: 11.5px;
    font-weight: 500;
    cursor: pointer;
    font-family: inherit;
    transition: background-color 160ms var(--ease-emphasized), color 160ms var(--ease-emphasized), border-color 160ms var(--ease-emphasized);
  }
  .panel-copy-btn .ico { width: 12.5px; height: 12.5px; }
  .panel-copy-btn:hover { background: var(--surface-hover); color: var(--fg); border-color: var(--border-strong); }
  .panel-copy-btn.copied { color: var(--ans-fg); border-color: var(--ans-bd); background: var(--ans-bg); }

  /* 1-to-1 Knowledge <-> MATLAB Code Mapping Grid */
  .api-chip-row {
    display: flex;
    flex-wrap: wrap;
    gap: 6px;
    margin-bottom: 10px;
  }
  .api-chip {
    font-family: var(--font-mono);
    font-size: 11.5px;
    font-weight: 550;
    padding: 2px 8px;
    border-radius: 6px;
    background: var(--surface);
    border: 1px solid var(--border);
    color: var(--mt-fn);
  }
  .map-grid {
    display: flex;
    flex-direction: column;
    gap: 8px;
    margin-bottom: 10px;
  }
  .map-row {
    display: grid;
    grid-template-columns: minmax(140px, 0.9fr) minmax(220px, 1.5fr);
    gap: 10px;
    padding: 8px 11px;
    border-radius: var(--radius-xs);
    background: var(--surface);
    border: 1px solid var(--border);
    align-items: start;
  }
  .map-concept {
    font-size: 12.8px;
    font-weight: 600;
    color: var(--fg);
    line-height: 1.5;
  }
  .map-code-col {
    display: flex;
    flex-direction: column;
    gap: 4px;
    min-width: 0;
  }
  .map-code-line {
    font-family: var(--font-mono);
    font-size: 12px;
    line-height: 1.5;
    padding: 4px 8px;
    border-radius: 6px;
    background: var(--mt-bg);
    border: 1px solid var(--mt-border);
    color: var(--mt-fg);
    overflow-x: auto;
    white-space: pre-wrap;
    word-break: break-word;
  }
  .map-note {
    font-size: 12px;
    color: var(--fg-secondary);
    line-height: 1.5;
  }

  /* Syntax-highlighted MATLAB code block */
  .matlab-pre {
    margin: 0;
    padding: 12px 14px;
    border-radius: var(--radius-sm);
    background: var(--mt-bg);
    border: 1px solid var(--mt-border);
    color: var(--mt-fg);
    font-family: var(--font-mono);
    font-size: 12.3px;
    line-height: 1.65;
    overflow-x: auto;
    tab-size: 4;
  }
  .matlab-pre.full-script {
    max-height: 460px;
    overflow: auto;
  }
  .mt-cmt { color: var(--mt-cmt); font-style: italic; }
  .mt-kw  { color: var(--mt-kw); font-weight: 600; }
  .mt-fn  { color: var(--mt-fn); font-weight: 560; }
  .mt-str { color: var(--mt-str); }
  .mt-num { color: var(--mt-num); }

  .code-jump-bar {
    display: flex;
    flex-wrap: wrap;
    gap: 8px;
    margin-top: 10px;
  }
  .code-jump-btn {
    display: inline-flex;
    align-items: center;
    gap: 6px;
    height: 29px;
    padding: 0 12px;
    border-radius: 99px;
    border: 1px solid var(--code-bd);
    background: var(--code-bg);
    color: var(--code-fg);
    font-size: 12px;
    font-weight: 600;
    cursor: pointer;
    font-family: inherit;
    transition: transform 160ms var(--spring-snappy), filter 160ms var(--ease-emphasized);
  }
  .code-jump-btn:hover { transform: translateY(-1px); filter: brightness(1.04); }

  /* MATLAB Library Cards (in #view-lab) */
  .matlab-lib-grid {
    display: flex;
    flex-direction: column;
    gap: var(--sp-5);
  }
  .matlab-card {
    scroll-margin-top: 132px;
  }
  .mc-head {
    display: flex;
    align-items: flex-start;
    justify-content: space-between;
    gap: 12px;
    flex-wrap: wrap;
    margin-bottom: 10px;
  }
  .mc-head-l {
    display: flex;
    flex-direction: column;
    gap: 5px;
    min-width: 0;
  }
  .mc-badge-row {
    display: flex;
    align-items: center;
    gap: 8px;
    flex-wrap: wrap;
  }
  .mc-ex-id {
    font-size: 11.5px;
    font-weight: 650;
    padding: 2px 9px;
    border-radius: 99px;
    background: var(--code-bg);
    color: var(--code-fg);
    border: 1px solid var(--code-bd);
  }
  .mc-filename {
    font-family: var(--font-mono);
    font-size: 11.5px;
    color: var(--fg-muted);
  }
  .mc-title {
    margin: 0;
    font-size: 16px;
    font-weight: 650;
    color: var(--fg);
    line-height: 1.4;
  }
  .mc-meta-boxes {
    display: grid;
    grid-template-columns: repeat(auto-fit, minmax(240px, 1fr));
    gap: 10px;
    margin: 10px 0 12px 0;
  }
  .mc-meta-box {
    padding: 10px 12px;
    border-radius: var(--radius-xs);
    background: var(--surface-recessed);
    border: 1px solid var(--border);
    font-size: 12.8px;
    line-height: 1.62;
    color: var(--fg-secondary);
  }
  .mc-meta-lbl {
    font-size: 11.2px;
    font-weight: 700;
    color: var(--fg-muted);
    margin-bottom: 4px;
    letter-spacing: 0.02em;
  }
  .mc-meta-box.is-pitfall {
    border-color: var(--kp-bd);
    background: var(--kp-bg);
  }
  .mc-meta-box.is-pitfall .mc-meta-lbl { color: var(--kp-fg); }
  .mc-linked-row {
    display: flex;
    align-items: center;
    flex-wrap: wrap;
    gap: 6px;
    margin: 0 0 12px 0;
  }
  .mc-linked-lbl {
    font-size: 12px;
    font-weight: 600;
    color: var(--fg-muted);
    margin-right: 2px;
  }
  .mc-q-chip {
    display: inline-flex;
    align-items: center;
    gap: 5px;
    height: 26px;
    padding: 0 10px;
    border-radius: 99px;
    border: 1px solid var(--border);
    background: var(--surface);
    color: var(--fg);
    font-size: 12px;
    font-weight: 550;
    cursor: pointer;
    font-family: inherit;
    transition: border-color 160ms var(--ease-emphasized), color 160ms var(--ease-emphasized), background-color 160ms var(--ease-emphasized);
  }
  .mc-q-chip:hover {
    border-color: var(--primary);
    color: var(--primary);
    background: var(--primary-soft);
  }
  .mc-code-details {
    border-radius: var(--radius-sm);
    border: 1px solid var(--mt-border);
    background: var(--mt-bg);
    overflow: hidden;
  }
  .mc-code-details summary {
    display: flex;
    align-items: center;
    justify-content: space-between;
    padding: 9px 14px;
    cursor: pointer;
    font-size: 12.5px;
    font-weight: 600;
    color: var(--fg-secondary);
    user-select: none;
    list-style: none;
  }
  .mc-code-details summary::-webkit-details-marker { display: none; }
  .mc-code-details[open] summary {
    border-bottom: 1px solid var(--mt-border);
  }
  .mc-code-details .matlab-pre {
    border: none;
    border-radius: 0;
  }

  /* Cheat-sheet structured DIP items */
  .dip-cs-list {
    list-style: none;
    margin: 0;
    padding: 0;
    display: flex;
    flex-direction: column;
    gap: 8px;
  }
  .dip-cs-list .cs-f-item {
    display: flex;
    align-items: flex-start;
    gap: 10px;
    padding: 9px 12px;
    border-radius: var(--radius-xs);
    background: var(--surface-recessed);
    border: 1px solid var(--border);
  }
  .dip-cs-list .cs-f-item[hidden] { display: none !important; }
  .dip-cs-list .cs-f-body {
    flex: 1;
    min-width: 0;
    font-size: 13.4px;
    line-height: 1.7;
    color: var(--fg-secondary);
  }
  .dip-cs-list .cs-f-body strong { color: var(--fg); }
  .dip-cs-list .cs-f-body p { margin: 0; }

  @media (max-width: 720px) {
    .map-row { grid-template-columns: 1fr; gap: 6px; }
    .tb-img-frame { padding: 7px 9px; }
  }
"""


def build_stem_code_subject(cfg: dict, out_path: Path, qm_path: Path) -> None:
    qm_text = qm_path.read_text(encoding="utf-8")

    slug = cfg["slug"]
    brand_title = cfg["brandTitle"]
    course_full = cfg["courseFullName"]
    page_title = cfg["pageTitle"]
    store_key = cfg["storeKey"]
    custom_q_key = cfg["customQKey"]
    custom_del_key = cfg["customDelKey"]
    ai_chat_key = cfg["aiChatKey"]
    font_preview = cfg.get("fontPreviewSample", brand_title)
    chapters = cfg["chapters"]
    questions = cfg["questions"]
    cheatsheet = cfg["cheatsheet"]
    matlab_syntax_ref = cfg.get("matlabSyntaxRef", [])
    matlab_scripts = cfg["matlabScripts"]
    total_q = len(questions)

    script_by_id = {s["id"]: s for s in matlab_scripts}
    q_by_id = {q["id"]: q for q in questions}
    qs_by_ch = {c["ch"]: [] for c in chapters}
    for q in questions:
        qs_by_ch[q["ch"]].append(q)

    # 1. Boot script (anti-flash, adapted STORE_KEY)
    boot_m = re.search(r"(<script>\s*// Prevent white flash:[\s\S]*?</script>)", qm_text)
    if not boot_m:
        raise RuntimeError("Could not extract anti-flash boot script from qm.html")
    boot_script = must_replace(
        boot_m.group(1),
        "localStorage.getItem('qm_review_state_v2') || localStorage.getItem('qm_review_state_v1')",
        f"localStorage.getItem('{store_key}')",
        "boot STORE_KEY",
    )

    # 2. Complete main <style> from qm.html + DIP personalization CSS
    style_m = re.search(r"(<style>\s*/\* ==================== GOOGLE SANS[\s\S]*?</style>)", qm_text)
    if not style_m:
        raise RuntimeError("Could not extract main CSS <style> from qm.html")
    qm_style = style_m.group(1)
    if cfg.get("accentLightBgGrad"):
        qm_style = must_replace(
            qm_style,
            "--bg-grad: radial-gradient(60% 260px at 50% 0%, rgba(99, 102, 241, 0.055), rgba(26, 115, 232, 0.03) 45%, transparent 100%), #ffffff;",
            f"--bg-grad: {cfg['accentLightBgGrad']};",
            "accentLightBgGrad",
        )
    qm_style = qm_style.replace("</style>", DIP_EXTRA_CSS + "\n</style>", 1)

    # 3. Modals & overlays verbatim from qm.html
    modals_m = re.search(
        r"(<!-- === UNIFIED SETTINGS MODAL === -->[\s\S]*?<div class=\"ag-toast\" id=\"agToast\" role=\"status\" aria-live=\"polite\"></div>)",
        qm_text,
    )
    if not modals_m:
        raise RuntimeError("Could not extract modals block from qm.html")
    modals_html = modals_m.group(1)
    modals_html = must_replace(
        modals_html,
        "<code>E = ℏω (n + 1/2)</code>",
        f"<code>{esc(font_preview)}</code>",
        "settings font preview",
    )
    modals_html = must_replace(
        modals_html,
        'placeholder="跳转章节、搜索题目、物理演示或执行操作…"',
        'placeholder="跳转章节、搜索题目、MATLAB 示例或执行操作…"',
        "cmdInput placeholder",
    )
    modals_html = must_replace(
        modals_html,
        'placeholder="如：期中试卷、作业12"',
        'placeholder="如：期末复习、补充题"',
        "aiSourceInput placeholder",
    )
    modals_html = must_replace(
        modals_html,
        'placeholder="如：作业12 · 题1"',
        'placeholder="如：第4章 · 补充题"',
        "edSource placeholder",
    )
    modals_html = must_replace(
        modals_html,
        'placeholder="谐振子，升降算符"',
        'placeholder="直方图均衡化，Sobel，维纳滤波，开运算"',
        "edTags placeholder",
    )
    modals_html = must_replace(
        modals_html,
        """      <div class="sc-row"><span>展开答案</span><span class="sc-kbd">A</span></div>
      <div class="sc-row"><span>展开详解</span><span class="sc-kbd">S</span></div>
      <div class="sc-row"><span>展开知识点</span><span class="sc-kbd">P</span></div>""",
        """      <div class="sc-row"><span>展开答案</span><span class="sc-kbd">A</span></div>
      <div class="sc-row"><span>展开详解</span><span class="sc-kbd">S</span></div>
      <div class="sc-row"><span>展开知识点</span><span class="sc-kbd">P</span></div>
      <div class="sc-row"><span>展开 MATLAB 代码</span><span class="sc-kbd">C</span></div>""",
        "shortcut sheet add C",
    )

    # 4. SVGs matching qm.html
    copy_svg = '<svg class="ico" viewBox="0 0 24 24" fill="none" stroke="currentColor" stroke-width="1.75" stroke-linecap="round" stroke-linejoin="round"><rect x="9" y="9" width="13" height="13" rx="2"/><path d="M5 15H4a2 2 0 0 1-2-2V4a2 2 0 0 1 2-2h9a2 2 0 0 1 2 2v1"/></svg>'
    chev_svg = '<svg class="ico ico-chev" viewBox="0 0 24 24" fill="none" stroke="currentColor" stroke-width="1.8" stroke-linecap="round" stroke-linejoin="round"><path d="m9 18 6-6-6-6"/></svg>'
    star_svg = '<svg class="ico ico-star" viewBox="0 0 24 24" fill="none" stroke="currentColor" stroke-width="1.7" stroke-linecap="round" stroke-linejoin="round"><polygon points="12 2 15.09 8.26 22 9.27 17 14.14 18.18 21.02 12 17.77 5.82 21.02 7 14.14 2 9.27 8.91 8.26 12 2"/></svg>'
    check_svg = '<svg class="ico ico-check" viewBox="0 0 24 24" fill="none" stroke="currentColor" stroke-width="1.9" stroke-linecap="round" stroke-linejoin="round"><circle cx="12" cy="12" r="9"/><path class="check-tick" d="m8.5 12.5 2.5 2.5 4.5-5"/></svg>'
    spark_svg = '<svg class="ico" viewBox="0 0 24 24" fill="none" stroke="currentColor" stroke-width="1.7" stroke-linecap="round" stroke-linejoin="round"><path d="M12 3l1.9 5.8L20 11l-6.1 2.2L12 19l-1.9-5.8L4 11l6.1-2.2z"/></svg>'
    code_svg = '<svg class="ico" viewBox="0 0 24 24" fill="none" stroke="currentColor" stroke-width="1.8" stroke-linecap="round" stroke-linejoin="round"><polyline points="16 18 22 12 16 6"/><polyline points="8 6 2 12 8 18"/></svg>'
    alert_svg = '<svg class="ico" viewBox="0 0 24 24" fill="none" stroke="currentColor" stroke-width="1.8" stroke-linecap="round" stroke-linejoin="round"><path d="M10.29 3.86 1.82 18a2 2 0 0 0 1.71 3h16.94a2 2 0 0 0 1.71-3L13.71 3.86a2 2 0 0 0-3.42 0z"/><line x1="12" y1="9" x2="12" y2="13"/><line x1="12" y1="17" x2="12.01" y2="17"/></svg>'

    # 5. Sidebar chapter nav
    nav_rows_html = []
    for c in chapters:
        ch_n = c["ch"]
        ch_qs = qs_by_ch[ch_n]
        nav_rows_html.append(
            f"""    <button class="nav-row" data-ch="{ch_n}" onclick="selectChapter({ch_n})" title="第 {ch_n} 章 · {esc(c['title'])}">
      <span class="nav-row-main">
        <span class="nav-idx">{ch_n:02d}</span>
        <span class="nav-name">{esc(c.get('short') or c['title'])}</span>
      </span>
      <span class="nav-end">
        <span class="nav-plus" id="nav-plus-{ch_n}" hidden></span>
        <span class="nav-ratio" id="nav-cnt-{ch_n}">0/{len(ch_qs)}</span>
      </span>
    </button>"""
        )

    # 6. Build Chapter Sections + Clean 1-Question-Per-Card Cards
    OBJ_TYPES = {"填空", "选择", "判断"}
    chapters_html = []
    for c in chapters:
        ch_n = c["ch"]
        ch_qs = qs_by_ch[ch_n]

        fml_lis = "".join(
            f'<li><span class="dip-fml-inline">${esc(fml)}$</span></li>'
            for fml in c.get("formulas", [])
        )
        script_chips = "".join(
            f'<button type="button" class="chip-ghost" onclick="jumpToLab(\'matlab-{sid}\')">{code_svg}<span>{esc(script_by_id[sid]["shortTitle"])}</span></button>'
            for sid in c.get("scripts", [])
            if sid in script_by_id
        )

        card_chunks = []
        for idx_i, q in enumerate(ch_qs, 1):
            qid = q["id"]
            qtype = q["type"]
            is_obj = qtype in OBJ_TYPES
            qtype_bucket = "计算" if qtype == "图解" else qtype
            mt = q.get("matlab")
            sids = [sid for sid in (mt.get("scriptIds", []) if mt else []) if sid in script_by_id]
            has_code = bool(mt and sids)

            # Build search blob
            s_parts = [
                f"第 {ch_n} 章", f"ch {ch_n:02d}", f"ch{ch_n}", c["title"], c.get("short", ""),
                qtype, "客观题" if is_obj else "主观题", q["stem"], q["answer"], q["solution"],
                " ".join(q.get("tags", [])), " ".join(q.get("points", [])), q.get("pitfall", ""),
            ]
            if has_code:
                s_parts.extend([
                    " ".join(mt.get("apis", [])),
                    " ".join(script_by_id[s]["shortTitle"] for s in sids),
                    mt.get("snippet", ""),
                    "matlab 代码",
                ])
            s_blob = re.sub(r"\s+", " ", " ".join(s_parts)).strip().lower()

            # Knowledge points HTML (clean & concise)
            tags_html = "".join(f'<span class="kp-tag">{esc(t)}</span>' for t in q.get("tags", []))
            pts_html = "".join(f"<li>{render_md_math(p)}</li>" for p in q.get("points", []))
            pit_html = (
                f'<div class="pitfall-row"><span class="pitfall-ic">{alert_svg}</span>'
                f'<div><strong>易错：</strong>{render_md_math(q["pitfall"])}</div></div>'
                if q.get("pitfall") else ""
            )

            # Optional MATLAB Code Button & Panel (ONLY when directly matched to a learned script)
            code_btn_html = ""
            code_panel_html = ""
            if has_code:
                apis_html = "".join(f'<span class="api-chip">{esc(a)}</span>' for a in mt.get("apis", []))
                map_rows = []
                for mp in mt.get("mapping", []):
                    map_rows.append(
                        f'<div class="map-row">'
                        f'<div class="map-concept">{esc(mp["concept"])}</div>'
                        f'<div class="map-code-col">'
                        f'<div class="map-code-line">{highlight_matlab_line(mp["codeLine"])}</div>'
                        f'<div class="map-note">{esc(mp["note"])}</div>'
                        f'</div></div>'
                    )
                topic_lbl = " · ".join(script_by_id[s]["shortTitle"] for s in sids[:2])
                jump_btns = "".join(
                    f'<button type="button" class="code-jump-btn" onclick="jumpToLab(\'matlab-{sid}\')">'
                    f'{code_svg}<span>查看完整示例：{esc(script_by_id[sid]["shortTitle"])} →</span></button>'
                    for sid in sids
                )
                hl_snippet = highlight_matlab(mt.get("snippet", ""))
                code_btn_html = (
                    f'            <button class="disc-btn disc-code" onclick="togglePanel(\'{qid}\', \'code\', this)" title="查看对应 MATLAB 代码 (快捷键 C)">\n'
                    f'              {chev_svg}<span class="disc-dot dot-code"></span><span>MATLAB 代码</span>\n'
                    f'            </button>'
                )
                code_panel_html = f"""          <div class="disc-panel panel-code" id="{qid}-code" hidden>
            <div class="disc-inner">
              <div class="panel-head-row">
                <div class="panel-head-left">
                  <div class="panel-head head-code">知识点 ↔ MATLAB 代码</div>
                  <span class="code-topic-pill">{esc(topic_lbl)}</span>
                </div>
                <button type="button" class="panel-copy-btn" onclick="copyMatlabPre(this)" title="复制代码">{copy_svg}<span>复制</span></button>
              </div>
              <div class="panel-body">
                {f'<div class="api-chip-row">{apis_html}</div>' if apis_html else ''}
                {f'<div class="map-grid">{"".join(map_rows)}</div>' if map_rows else ''}
                <pre class="matlab-pre"><code>{hl_snippet}</code></pre>
                {f'<div class="code-jump-bar">{jump_btns}</div>' if jump_btns else ''}
              </div>
            </div>
          </div>"""

            card_chunks.append(
                f"""        <article class="q-card" id="{qid}" data-id="{qid}" data-ch="{ch_n}" data-hw="{ch_n}" data-qtype="{esc(qtype_bucket)}" data-textbook="{1 if is_obj else 0}" data-optional="{0 if is_obj else 1}" data-search="{esc(s_blob)}">
          <div class="q-meta-bar">
            <div class="q-meta-left">
              <span class="q-index">Ch {ch_n:02d} · 题 {idx_i}</span>
              <span class="q-badge">{esc(qtype)}</span>
            </div>
            <div class="q-meta-actions">
              <button class="ghost-action star-btn" data-star="{qid}" onclick="toggleStar('{qid}')" title="收藏">
                {star_svg}<span class="act-lbl">收藏</span>
              </button>
              <button class="ghost-action master-btn" data-master="{qid}" onclick="toggleMaster('{qid}')" title="标记已掌握">
                {check_svg}<span class="act-lbl">未掌握</span>
              </button>
            </div>
          </div>

          <div class="q-body">{render_md_math(q['stem'])}</div>

          <div class="disclosure-bar">
            <button class="disc-btn disc-ans" onclick="togglePanel('{qid}', 'ans', this)">
              {chev_svg}<span class="disc-dot dot-ans"></span><span>答案</span>
            </button>
            <button class="disc-btn disc-sol" onclick="togglePanel('{qid}', 'sol', this)">
              {chev_svg}<span class="disc-dot dot-sol"></span><span>解析</span>
            </button>
            <button class="disc-btn disc-kp" onclick="togglePanel('{qid}', 'kp', this)">
              {chev_svg}<span class="disc-dot dot-kp"></span><span>知识点</span>
            </button>
{code_btn_html}
            <button class="disc-btn disc-ask" onclick="toggleAskPanel('{qid}', this)">
              {spark_svg}<span>问 AI</span><span class="ask-badge" id="{qid}-ask-cnt" hidden></span>
            </button>
            <button class="disc-all" onclick="toggleCardAll('{qid}')">展开</button>
          </div>

          <div class="disc-panel panel-ans" id="{qid}-ans" hidden>
            <div class="disc-inner">
              <div class="panel-head head-ans">参考答案</div>
              <div class="panel-body">{render_md_math(q['answer'])}</div>
            </div>
          </div>

          <div class="disc-panel panel-sol" id="{qid}-sol" hidden>
            <div class="disc-inner">
              <div class="panel-head head-sol">解析</div>
              <div class="panel-body">{render_md_math(q['solution'])}</div>
            </div>
          </div>

          <div class="disc-panel panel-kp" id="{qid}-kp" hidden>
            <div class="disc-inner">
              <div class="panel-head head-kp">核心考点</div>
              <div class="panel-body">
                <div class="kp-tags">{tags_html}</div>
                <ul class="kp-list">{pts_html}</ul>
                {pit_html}
              </div>
            </div>
          </div>
{code_panel_html}
          <div class="disc-panel panel-ask" id="{qid}-ask" hidden><div class="disc-inner"></div></div>
        </article>"""
            )

        thought_block = ""
        if fml_lis or script_chips:
            thought_block = f"""        <details class="ch-thought">
          <summary>{chev_svg}<span>本章核心公式与配套 MATLAB 示例</span></summary>
          <div class="ch-thought-body">
            {f'<div class="chip-row">{script_chips}</div>' if script_chips else ''}
            {f'<ul class="formula-list">{fml_lis}</ul>' if fml_lis else ''}
          </div>
        </details>"""

        chapters_html.append(
            f"""    <section class="hw-chapter" id="chapter-{ch_n}" data-ch="{ch_n}">
      <div class="ch-head">
        <div class="ch-title-row">
          <h2 class="ch-title">第 {ch_n} 章<span class="ch-sep">/</span><span class="ch-topic">{esc(c['title'])}</span></h2>
          <span class="ch-cnt" id="ch-cnt-{ch_n}">{len(ch_qs)} 题</span>
        </div>
{thought_block}
      </div>
      <div class="cards-stack">
{chr(10).join(card_chunks)}
      </div>
    </section>"""
        )

    # 7. Build Tab 2: 考点与公式 (#view-cheatsheet)
    tier_map = {
        "formula": ("s", "核心公式", "tier-s"),
        "concept": ("a", "概念辨析", "tier-a"),
        "pitfall": ("la", "易错提醒", "tier-la"),
    }
    tier_counts = {"all": 0, "s": 0, "a": 0, "la": 0}
    cs_cards_html = []
    for cs in cheatsheet:
        ch_n = cs["ch"]
        ch_qs = qs_by_ch[ch_n]
        ch_obj = next(c for c in chapters if c["ch"] == ch_n)
        items_html = []
        search_bits = [f"第 {ch_n} 章", f"ch {ch_n:02d}", cs["title"]]
        for it in cs["items"]:
            t_code, t_lbl, t_cls = tier_map[it["tier"]]
            tier_counts["all"] += 1
            tier_counts[t_code] += 1
            search_bits.extend([it["label"], it["body"], t_lbl])
            items_html.append(
                f'<li class="cs-f-item" data-tier="{t_code}" data-cs-text="{esc((it["label"] + " " + it["body"]).lower())}">'
                f'<span class="cs-tier {t_cls}">{t_lbl}</span>'
                f'<div class="cs-f-body"><strong>{esc(it["label"])}：</strong>{render_md_math(it["body"])}</div>'
                f'</li>'
            )
        ch_scripts = [s for s in ch_obj.get("scripts", []) if s in script_by_id]
        code_link_btn = (
            f'<button type="button" class="cs-link" onclick="jumpToLab(\'matlab-{ch_scripts[0]}\')" title="跳转本章 MATLAB 示例">代码 ({len(ch_scripts)}) →</button>'
            if ch_scripts else ""
        )
        cs_cards_html.append(
            f"""    <div class="cs-card" data-cs-ch="{ch_n}" data-cs-search="{esc(' '.join(search_bits).lower())}">
      <div class="cs-head">
        <div class="cs-head-l">
          <span class="cs-num">{ch_n:02d}</span>
          <strong class="cs-title">{esc(cs['title'])}</strong>
        </div>
        <div class="cs-head-r">
          {code_link_btn}
          <button class="cs-link" id="cs-cnt-{ch_n}" onclick="jumpToChapter({ch_n})">刷本章 ({len(ch_qs)}) →</button>
        </div>
      </div>
      <ul class="dip-cs-list">
        {''.join(items_html)}
      </ul>
    </div>"""
        )

    # 8. Build Tab 3: MATLAB 示例库 (#view-lab) — Syntax Reference Card + 24 Visual Comparison Cards
    dock_pills_html = []
    dock_ch_first = {}
    if matlab_syntax_ref:
        dock_pills_html.append(
            '<button type="button" class="lab-jump-pill active" data-lab="matlab-syntax-ref" onclick="jumpToLab(\'matlab-syntax-ref\')">函数对照卡</button>'
        )
    for c in chapters:
        ch_scripts = [s for s in matlab_scripts if s["ch"] == c["ch"]]
        if not ch_scripts:
            continue
        first_id = f"matlab-{ch_scripts[0]['id']}"
        dock_ch_first[c["ch"]] = first_id
        short_dock = c.get("dockLabel") or re.split(r"[、·与\s]", c["short"])[0][:4]
        active_cls = " active" if not dock_pills_html else ""
        dock_pills_html.append(
            f'<button type="button" class="lab-jump-pill{active_cls}" data-lab="{first_id}" data-ch="{c["ch"]}" onclick="jumpToLab(\'{first_id}\')">Ch {c["ch"]:02d} {esc(short_dock)}</button>'
        )

    # Build MATLAB Syntax Reference Card HTML
    syntax_ref_html = ""
    if matlab_syntax_ref:
        ref_cats = [
            ("hot", f"高频速查 ({sum(1 for r in matlab_syntax_ref if r.get('hot'))})"),
            ("all", f"全部 ({len(matlab_syntax_ref)})"),
            ("basic", "基础读写"),
            ("spatial", "灰度与空域"),
            ("freq", "频域与复原"),
            ("color", "彩色空间"),
            ("morph", "形态学"),
            ("seg", "分割与识别"),
        ]
        ref_pills = "".join(
            f'<button type="button" class="mt-ref-pill{" active" if cid == "hot" else ""}" data-cat="{cid}" onclick="filterMatlabRef(\'{cid}\')">{esc(lbl)}</button>'
            for cid, lbl in ref_cats
        )
        ref_rows = []
        for r in matlab_syntax_ref:
            is_hot = 1 if r.get("hot") else 0
            hidden_attr = "" if is_hot else " hidden"
            blob = f"{r['fn']} {r['meaning']} {r['usage']}".lower()
            ref_rows.append(
                f'<tr data-cat="{esc(r["cat"])}" data-hot="{is_hot}" data-search="{esc(blob)}"{hidden_attr}>'
                f'<td class="mt-ref-fn">{esc(r["fn"])}</td>'
                f'<td class="mt-ref-mean">{esc(r["meaning"])}</td>'
                f'<td><div class="mt-ref-use-cell"><code class="mt-ref-code">{highlight_matlab_line(r["usage"])}</code>'
                f'<button type="button" class="mt-ref-cp" onclick="copyRefUsage(this)" data-code="{esc(r["usage"])}">复制</button></div></td>'
                f'</tr>'
            )
        syntax_ref_html = f"""      <div class="mt-ref-card" id="matlab-syntax-ref" data-dock-target="matlab-syntax-ref">
        <div class="mt-ref-head">
          <div class="mt-ref-title-wrap">
            <h3 class="mt-ref-title">MATLAB 核心函数与语法对照卡</h3>
            <span class="mt-ref-sub">共 {len(matlab_syntax_ref)} 项常用图像处理语法 · 含义 + 一行用法</span>
          </div>
          <input type="text" id="mtRefSearch" class="mt-ref-search" placeholder="筛选函数名，如 fftshift" oninput="applyMatlabRefFilter()" />
        </div>
        <div class="mt-ref-bar">
          <div class="mt-ref-pills" id="mtRefPills">{ref_pills}</div>
        </div>
        <div class="mt-ref-table-wrap">
          <table class="mt-ref-table">
            <thead>
              <tr><th>函数 / 语法</th><th>含义与作用</th><th>一行常用写法</th></tr>
            </thead>
            <tbody id="mtRefBody">
              {''.join(ref_rows)}
            </tbody>
          </table>
          <div class="mt-ref-empty" id="mtRefEmpty" hidden>未找到匹配的函数或语法</div>
        </div>
      </div>"""

    # Build reverse question lookup cleanly
    q_idx_in_ch = {}
    for ch_n, ch_list in qs_by_ch.items():
        for i_q, qobj in enumerate(ch_list, 1):
            q_idx_in_ch[qobj["id"]] = i_q

    matlab_cards_html = []
    for s in matlab_scripts:
        sid = s["id"]
        dock_target = dock_ch_first.get(s["ch"], f"matlab-{sid}")
        apis_html = "".join(f'<span class="api-chip">{esc(a)}</span>' for a in s["apis"])
        linked_chips = []
        for qid in s.get("linkedQuestionIds", [])[:6]:
            qobj = q_by_id.get(qid)
            if qobj:
                q_num_i = q_idx_in_ch.get(qid, 1)
                linked_chips.append(
                    f'<button type="button" class="mc-q-chip" onclick="jumpToQuestion(\'{qid}\', {qobj["ch"]})">'
                    f'Ch {qobj["ch"]:02d} · 题 {q_num_i} {esc(short_title(qobj["stem"], 12))} →</button>'
                )
        hl_full = highlight_matlab(s["code"])
        linked_block = (
            f'<div class="mc-linked-row"><span class="mc-linked-lbl">对应考题：</span>{"".join(linked_chips)}</div>'
            if linked_chips else ""
        )
        preview_block = ""
        if s.get("previewImg"):
            cap_txt = s.get("previewCaption") or f"运行效果对比：{s['title']}"
            preview_block = (
                f'<div class="mc-fig-wrap">'
                f'<button type="button" class="mc-fig-btn" onclick="openDipLightbox(\'{esc(s["previewImg"])}\', \'{esc(s["title"])}\')" title="点击放大查看对比图">'
                f'<img src="{esc(s["previewImg"])}" alt="{esc(s["title"])} 效果对比" loading="lazy" decoding="async" />'
                f'<span class="mc-fig-zoom-hint">点击查看大图</span>'
                f'</button>'
                f'<div class="mc-fig-cap">{esc(cap_txt)}</div>'
                f'</div>'
            )
        matlab_cards_html.append(
            f"""      <article class="lab-card matlab-card" id="matlab-{sid}" data-ch="{s['ch']}" data-dock-target="{dock_target}">
        <div class="mc-head">
          <div class="mc-head-l">
            <div class="mc-badge-row">
              <span class="mc-ex-id">第 {s['ch']} 章 · {esc(s['shortTitle'])}</span>
              <span class="mc-filename">{esc(s['filename'])}</span>
            </div>
            <h3 class="mc-title">{esc(s['title'])}</h3>
          </div>
          <button type="button" class="panel-copy-btn" onclick="copyMatlabCard('matlab-{sid}', this)" title="复制完整 MATLAB 脚本">{copy_svg}<span>复制脚本</span></button>
        </div>

        <div class="api-chip-row">{apis_html}</div>

        {preview_block}

        <div class="mc-meta-boxes">
          <div class="mc-meta-box">
            <div class="mc-meta-lbl">核心原理</div>
            <div>{esc(s['principle'])}</div>
          </div>
          <div class="mc-meta-box is-pitfall">
            <div class="mc-meta-lbl">常见易错</div>
            <div>{esc(s['pitfall'])}</div>
          </div>
        </div>

        {linked_block}

        <details class="mc-code-details">
          <summary><span>展开完整 MATLAB 代码（{s['totalLines']} 行）</span><span>展开 / 收起</span></summary>
          <pre class="matlab-pre full-script"><code>{hl_full}</code></pre>
        </details>
      </article>"""
        )

    # 9. Extract and adapt #appMainScript from qm.html
    js_m = re.search(r"(<script id=\"appMainScript\">[\s\S]*?</script>)", qm_text)
    if not js_m:
        raise RuntimeError("Could not extract #appMainScript from qm.html")
    app_js = js_m.group(1)

    ch_meta_obj = [
        {
            "num": c["ch"],
            "title": f"第 {c['ch']} 章",
            "topic": c["title"],
            "ids": [q["id"] for q in qs_by_ch[c["ch"]]],
        }
        for c in chapters
    ]
    app_js = must_replace_re(app_js, r"const CH_META = \[.*?\];", f"const CH_META = {json.dumps(ch_meta_obj, ensure_ascii=False)};", "CH_META")
    app_js = must_replace(app_js, "const BUILT_IN_TOTAL = 44;", f"const BUILT_IN_TOTAL = {total_q};", "BUILT_IN_TOTAL")
    app_js = must_replace(app_js, "const STORE_KEY = 'qm_review_state_v2';", f"const STORE_KEY = '{store_key}';", "STORE_KEY")
    app_js = must_replace(app_js, "const CUSTOM_Q_KEY = 'qm_custom_questions_v1';", f"const CUSTOM_Q_KEY = '{custom_q_key}';", "CUSTOM_Q_KEY")
    app_js = must_replace(app_js, "const CUSTOM_DEL_KEY = 'qm_custom_deleted_v1';", f"const CUSTOM_DEL_KEY = '{custom_del_key}';", "CUSTOM_DEL_KEY")
    app_js = must_replace(app_js, "const AI_CHAT_KEY = 'qm_ai_chats_v1';", f"const AI_CHAT_KEY = '{ai_chat_key}';", "AI_CHAT_KEY")
    app_js = must_replace(
        app_js,
        "const raw = localStorage.getItem(STORE_KEY) || localStorage.getItem('qm_review_state_v1');",
        "const raw = localStorage.getItem(STORE_KEY);",
        "loadState STORE_KEY",
    )
    app_js = must_replace(
        app_js,
        "const chNum = Math.min(10, Math.max(1, parseInt(raw.ch || raw.chapter || 1, 10) || 1));",
        "const chNum = Math.min(CH_META.length, Math.max(1, parseInt(raw.ch || raw.chapter || 1, 10) || 1));",
        "normalizeCustomQuestion clamp",
    )

    # Add 5-type exam filters (选择 / 填空 / 判断 / 简答 / 计算) cleanly into applyFilters & custom cards
    app_js = must_replace(
        app_js,
        "      if (ok && state.filter === 'textbook') ok = card.dataset.textbook === '1';\n      if (ok && state.filter === 'custom') ok = card.dataset.custom === '1';",
        "      if (ok && state.filter === 'textbook') ok = card.dataset.textbook === '1';\n      if (ok && state.filter === 'type_choice') ok = card.dataset.qtype === '选择';\n      if (ok && state.filter === 'type_blank') ok = card.dataset.qtype === '填空';\n      if (ok && state.filter === 'type_tf') ok = card.dataset.qtype === '判断';\n      if (ok && state.filter === 'type_short') ok = card.dataset.qtype === '简答';\n      if (ok && state.filter === 'type_calc') ok = card.dataset.qtype === '计算';\n      if (ok && state.filter === 'custom') ok = card.dataset.custom === '1';",
        "applyFilters 5 exam types",
    )
    app_js = must_replace(
        app_js,
        "  art.dataset.optional = q.optional ? '1' : '0';",
        "  art.dataset.optional = q.optional ? '1' : '0';\n  const qtRaw = String(q.type || '');\n  art.dataset.qtype = qtRaw.includes('选择') ? '选择' : qtRaw.includes('填空') ? '填空' : qtRaw.includes('判断') ? '判断' : qtRaw.includes('简答') ? '简答' : (qtRaw.includes('计算') || qtRaw.includes('应用') || qtRaw.includes('图解')) ? '计算' : '简答';",
        "custom card data-qtype",
    )

    # Active disclosure panels handle optional 'code' cleanly (only cards that have a code panel!)
    app_js = must_replace(
        app_js,
        "  ['ans', 'sol', 'kp'].forEach((kind) => {",
        "  ['ans', 'sol', 'kp', 'code'].forEach((kind) => {",
        "syncBatchRevealBtns panels",
    )
    app_js = must_replace(
        app_js,
        "  const allOpen = ['ans', 'sol', 'kp'].every((k) => isPanelOpen(document.getElementById(id + '-' + k)));\n  const allBtn = card.querySelector('.disc-all');",
        "  const allOpen = ['ans', 'sol', 'kp', 'code'].every((k) => { const el = document.getElementById(id + '-' + k); return !el || isPanelOpen(el); });\n  const allBtn = card.querySelector('.disc-all');",
        "syncCardAllBtn panels",
    )
    app_js = must_replace(
        app_js,
        "  const allOpen = ['ans', 'sol', 'kp'].every((k) => isPanelOpen(document.getElementById(id + '-' + k)));\n  ['ans', 'sol', 'kp'].forEach((k) => {",
        "  const allOpen = ['ans', 'sol', 'kp', 'code'].every((k) => { const el = document.getElementById(id + '-' + k); return !el || isPanelOpen(el); });\n  ['ans', 'sol', 'kp', 'code'].forEach((k) => {",
        "toggleCardAll panels",
    )
    app_js = must_replace(
        app_js,
        "      ['ans', 'sol', 'kp', 'ask'].forEach((k) => {",
        "      ['ans', 'sol', 'kp', 'code', 'ask'].forEach((k) => {",
        "toggleQuizMode panels",
    )
    app_js = must_replace(
        app_js,
        "    ['ans', 'sol', 'kp', 'ask'].forEach((k) => {",
        "    ['ans', 'sol', 'kp', 'code', 'ask'].forEach((k) => {",
        "pickRandomQuestion panels",
    )

    # Lab dock pill highlighting maps any #matlab-exXX card to its chapter dock pill
    app_js = must_replace(
        app_js,
        """function setActiveLabPill(labId, instant) {
  let activePill = null;
  document.querySelectorAll('#labJumpDock .lab-jump-pill').forEach((p) => {
    const on = p.dataset.lab === labId;
    p.classList.toggle('active', on);
    if (on) activePill = p;
  });""",
        """function setActiveLabPill(labId, instant) {
  const targetCard = document.getElementById(labId);
  const resolvedId = (targetCard && targetCard.dataset.dockTarget) || labId;
  let activePill = null;
  document.querySelectorAll('#labJumpDock .lab-jump-pill').forEach((p) => {
    const on = p.dataset.lab === resolvedId;
    p.classList.toggle('active', on);
    if (on) activePill = p;
  });""",
        "setActiveLabPill chapter mapping",
    )

    # Cheatsheet & Copy helpers
    dip_cs_js = r"""/* === DIP CHEATSHEET & MATLAB COPY HELPERS === */
let csTierFilter = 'all';
function inferQuestionFormulas() { return []; }
function mountFormulaPanel() {}
function syncCheatsheetQuestionLinks() {}

function syncCsFilterGlider(instant) {
  const bar = document.getElementById('csFilterBar');
  const glider = document.getElementById('csFilterGlider');
  if (!bar || !glider) return;
  const active = bar.querySelector('.cs-f-btn.active');
  if (!active || active.offsetWidth === 0) return;
  const x = active.offsetLeft;
  const y = active.offsetTop;
  const w = active.offsetWidth;
  const h = active.offsetHeight;
  const isFirst = !glider.classList.contains('ready');
  bar.classList.add('has-cs-glider');
  if (glider._raf) { cancelAnimationFrame(glider._raf); glider._raf = 0; }
  if (instant || isFirst) {
    glider.classList.add('no-anim');
    glider.style.width = w + 'px';
    glider.style.height = h + 'px';
    glider.style.transform = 'translate3d(' + x + 'px,' + y + 'px,0)';
    glider.classList.add('ready');
    glider._raf = requestAnimationFrame(() => {
      glider._raf = 0;
      glider.classList.remove('no-anim');
    });
  } else {
    glider.classList.remove('no-anim');
    glider.style.width = w + 'px';
    glider.style.height = h + 'px';
    glider.style.transform = 'translate3d(' + x + 'px,' + y + 'px,0)';
    glider.classList.add('ready');
  }
}

function setCsTierFilter(tier) {
  csTierFilter = tier || 'all';
  document.querySelectorAll('#csFilterBar .cs-f-btn').forEach((b) => {
    b.classList.toggle('active', b.dataset.tier === csTierFilter);
  });
  syncCsFilterGlider(false);
  applyCheatsheetFilters();
}

function resetCheatsheetFilters() {
  const inp = document.getElementById('searchInput');
  if (inp && inp.value) {
    inp.value = '';
    document.getElementById('searchClear').style.display = 'none';
    document.getElementById('searchKbd').style.display = 'inline-block';
  }
  csTierFilter = 'all';
  document.querySelectorAll('#csFilterBar .cs-f-btn').forEach((b) => {
    b.classList.toggle('active', b.dataset.tier === 'all');
  });
  syncCsFilterGlider(false);
  applyFilters();
}

function applyCheatsheetFilters() {
  const inp = document.getElementById('searchInput');
  const q = inp ? inp.value.trim().toLowerCase() : '';
  const terms = q ? q.split(/\s+/).filter(Boolean) : [];
  const tier = csTierFilter || 'all';
  let visCards = 0;
  let visItems = 0;
  document.querySelectorAll('.cs-card[data-cs-ch]').forEach((card) => {
    const chTxt = (card.dataset.csSearch || '');
    let cardHas = 0;
    card.querySelectorAll('.cs-f-item[data-tier]').forEach((li) => {
      const tierOk = tier === 'all' || li.dataset.tier === tier;
      const hay = (li.dataset.csText || '') + ' ' + chTxt;
      const qOk = !terms.length || terms.every((t) => hay.includes(t));
      const show = tierOk && qOk;
      li.hidden = !show;
      if (show) { cardHas++; visItems++; }
    });
    card.hidden = cardHas === 0;
    if (cardHas > 0) visCards++;
  });
  const csEmpty = document.getElementById('csEmptyState');
  if (csEmpty) csEmpty.style.display = visCards === 0 ? 'block' : 'none';
  const csSub = document.getElementById('csHeroSub');
  if (csSub) {
    csSub.textContent = (terms.length || tier !== 'all')
      ? ('当前显示 ' + visItems + ' 条考点 · 覆盖 ' + visCards + ' / ' + CH_META.length + ' 章')
      : ('10 章核心公式、概念辨析与考场易错点速查');
  }
}

function copyMatlabText(codeText, btn, msg) {
  if (!codeText) return;
  if (navigator.clipboard && navigator.clipboard.writeText) {
    navigator.clipboard.writeText(codeText).then(() => {
      if (btn) {
        btn.classList.add('copied');
        const sp = btn.querySelector('span');
        const orig = sp ? sp.textContent : '';
        if (sp) sp.textContent = '已复制 ✓';
        setTimeout(() => { btn.classList.remove('copied'); if (sp) sp.textContent = orig; }, 1400);
      }
      showToast(msg || '已复制代码', 'ok');
    }).catch(() => {});
  }
}

function copyMatlabPre(btn) {
  const panel = btn && btn.closest('.disc-panel');
  const pre = panel && panel.querySelector('.matlab-pre');
  if (pre) copyMatlabText(pre.textContent.trim(), btn, '已复制代码片段');
}

function copyMatlabCard(cardId, btn) {
  const card = document.getElementById(cardId);
  const pre = card && card.querySelector('.matlab-pre');
  if (pre) copyMatlabText(pre.textContent.trim(), btn, '已复制完整 MATLAB 脚本');
}

function openDipLightbox(src, title) {
  const lb = document.getElementById('dipImgLightbox');
  const img = document.getElementById('dipLbImg');
  const cap = document.getElementById('dipLbCap');
  if (!lb || !img || !src) return;
  img.src = src;
  img.alt = title || '效果对比大图';
  if (cap) cap.textContent = title || '';
  lb.classList.add('open');
  lb.setAttribute('aria-hidden', 'false');
}

function closeDipLightbox() {
  const lb = document.getElementById('dipImgLightbox');
  if (!lb) return;
  lb.classList.remove('open');
  lb.setAttribute('aria-hidden', 'true');
}

let mtRefCat = 'hot';
function filterMatlabRef(cat) {
  mtRefCat = cat || 'hot';
  document.querySelectorAll('#mtRefPills .mt-ref-pill').forEach((b) => {
    b.classList.toggle('active', b.dataset.cat === mtRefCat);
  });
  applyMatlabRefFilter();
}

function applyMatlabRefFilter() {
  const inp = document.getElementById('mtRefSearch');
  const q = inp ? inp.value.trim().toLowerCase() : '';
  const body = document.getElementById('mtRefBody');
  if (!body) return;
  let shown = 0;
  body.querySelectorAll('tr').forEach((tr) => {
    const hay = tr.dataset.search || '';
    let ok = true;
    if (q) {
      ok = q.split(/\s+/).every((t) => hay.includes(t));
    } else if (mtRefCat === 'hot') {
      ok = tr.dataset.hot === '1';
    } else if (mtRefCat !== 'all') {
      ok = tr.dataset.cat === mtRefCat;
    }
    tr.hidden = !ok;
    if (ok) shown++;
  });
  const emp = document.getElementById('mtRefEmpty');
  if (emp) emp.hidden = shown > 0;
}

function copyRefUsage(btn) {
  const code = btn && btn.dataset.code;
  if (!code) return;
  if (navigator.clipboard && navigator.clipboard.writeText) {
    navigator.clipboard.writeText(code).then(() => {
      btn.classList.add('copied');
      const prev = btn.textContent;
      btn.textContent = '已复制';
      setTimeout(() => { btn.classList.remove('copied'); btn.textContent = prev; }, 1200);
      showToast('已复制语法用法', 'ok');
    }).catch(() => {});
  }
}

document.addEventListener('keydown', (e) => {
  if (e.key === 'Escape') {
    const lb = document.getElementById('dipImgLightbox');
    if (lb && lb.classList.contains('open')) {
      e.preventDefault();
      e.stopPropagation();
      closeDipLightbox();
    }
  }
}, true);
/* === /DIP CHEATSHEET & MATLAB COPY HELPERS === */"""

    app_js = must_replace_re(
        app_js,
        r"/\* === CHEATSHEET TIER & LINEAR ALGEBRA JS === \*/[\s\S]*?/\* === /CHEATSHEET TIER & LINEAR ALGEBRA JS === \*/",
        dip_cs_js,
        "cheatsheet JS block",
    )

    # Strip QM canvas lab engine -> lightweight stubs
    app_js = must_replace_re(
        app_js,
        r"/\* ==================== INTERACTIVE PHYSICS LABS \(RETINA HIDPI · 10 LABS\) ==================== \*/[\s\S]*?(?=/\* ==================== GLOBAL EVENTS, KEYBOARD REVIEW & FORMULA COPY ==================== \*/)",
        "/* ==================== MATLAB LIBRARY STUBS ==================== */\nfunction drawAllLabs() {}\nfunction syncLabLoops() {}\nfunction stopAllLabLoops() {}\n\n",
        "strip QM canvas labs",
    )

    # Populate LAB_CATALOG with Syntax Reference Card + all 24 MATLAB scripts
    lab_catalog_obj = []
    if matlab_syntax_ref:
        lab_catalog_obj.append({
            "id": "matlab-syntax-ref",
            "tag": "速查",
            "label": "MATLAB 核心函数与语法对照卡",
            "kw": " ".join(["matlab 语法 函数 对照卡 速查"] + [r["fn"] + " " + r["meaning"] for r in matlab_syntax_ref]).lower(),
        })
    lab_catalog_obj.extend([
        {
            "id": f"matlab-{s['id']}",
            "tag": f"Ch {s['ch']:02d}",
            "label": s["title"],
            "kw": " ".join([s["id"], s["filename"], s["shortTitle"], s["title"], s["principle"], " ".join(s["apis"]), "matlab 代码"]).lower(),
        }
        for s in matlab_scripts
    ])
    app_js = must_replace_re(
        app_js,
        r"const LAB_CATALOG = \[[\s\S]*?\];",
        f"const LAB_CATALOG = {json.dumps(lab_catalog_obj, ensure_ascii=False)};",
        "LAB_CATALOG",
    )
    app_js = must_replace(
        app_js,
        """      out.push({
        group: '物理演示',
        tag: lab.tag,
        label: lab.label,
        meta: '演示 →',""",
        """      out.push({
        group: 'MATLAB 示例库',
        tag: lab.tag,
        label: lab.label,
        meta: '源码 →',""",
        "command palette group name",
    )
    app_js = must_replace(
        app_js,
        """    { group: '快捷操作', tag: '视图', label: '打开公式总表', meta: 'Cheat Sheet', kw: 'cheatsheet 公式 总表 打印', run: () => switchView('cheatsheet') },
    { group: '快捷操作', tag: '视图', label: '打开物理演示实验室（10 章全覆盖）', meta: 'Labs', kw: 'lab 物理 演示 实验', run: () => switchView('lab') },""",
        """    { group: '快捷操作', tag: '视图', label: '打开考点与公式速查表', meta: 'Cheat Sheet', kw: 'cheatsheet 公式 考点 总表 打印', run: () => switchView('cheatsheet') },
    { group: '快捷操作', tag: '视图', label: '打开 MATLAB 示例库（24 例）', meta: 'MATLAB', kw: 'lab matlab 代码 示例', run: () => switchView('lab') },""",
        "command palette views",
    )
    app_js = must_replace(
        app_js,
        "kw: 'hub home 主页 学科 切换 数字电子技术 数电'",
        "kw: 'hub home 主页 学科 切换 量子力学 数字电子技术 数电 习思想'",
        "command palette hub keywords",
    )
    app_js = must_replace(
        app_js,
        "listEl.innerHTML = '<div class=\"cmd-empty\">未找到匹配的章节、题目、物理演示或操作</div>';",
        "listEl.innerHTML = '<div class=\"cmd-empty\">未找到匹配的章节、题目、MATLAB 示例或操作</div>';",
        "command palette empty text",
    )

    # Add keyboard shortcut 'c' for MATLAB code panel (gracefully no-op if card has no code panel)
    app_js = must_replace(
        app_js,
        "  } else if (['a', 's', 'p', 'i', 'e', 'm', 'f'].includes(k)) {",
        "  } else if (['a', 's', 'p', 'c', 'i', 'e', 'm', 'f'].includes(k)) {",
        "keydown shortcut keys add c",
    )
    app_js = must_replace(
        app_js,
        "    else if (k === 'p') togglePanel(id, 'kp', card.querySelector('.disc-kp'));",
        "    else if (k === 'p') togglePanel(id, 'kp', card.querySelector('.disc-kp'));\n    else if (k === 'c') { const cb = card.querySelector('.disc-code'); if (cb) togglePanel(id, 'code', cb); }",
        "keydown handle c",
    )

    # Include MATLAB code panel in extractQuestionContext for AI Tutor
    app_js = must_replace(
        app_js,
        """  const kpText = clean(extractNodeWithTex(document.querySelector('#' + qId + '-kp .panel-body')));
  return [
    '章节：' + ch.title + ' ' + ch.topic,
    '题干：\\n' + qText,
    ansText ? '参考答案：\\n' + ansText : '',
    solText ? '详解：\\n' + solText : '',
    kpText ? '知识点与易错点：\\n' + kpText : '',
  ]""",
        """  const kpText = clean(extractNodeWithTex(document.querySelector('#' + qId + '-kp .panel-body')));
  const codeEl = document.querySelector('#' + qId + '-code .matlab-pre');
  const codeText = codeEl ? clean(codeEl.textContent) : '';
  return [
    '章节：' + ch.title + ' ' + ch.topic,
    '题干：\\n' + qText,
    ansText ? '参考答案：\\n' + ansText : '',
    solText ? '解析：\\n' + solText : '',
    kpText ? '核心考点：\\n' + kpText : '',
    codeText ? '参考 MATLAB 代码：\\n' + codeText : '',
  ]""",
        "extractQuestionContext include MATLAB code",
    )

    # Customize AI Tutor chips & system prompt
    app_js = must_replace_re(
        app_js,
        r"function buildSmartAskChips\(qId\) \{[\s\S]*?return chips",
        """function buildSmartAskChips(qId) {
  const chips = [
    { label: '换个直观例子讲透', prompt: '请用最通俗的图像直观例子讲透这道题背后的原理，不要说废话' },
    { label: '逐步核对计算过程', prompt: '请把这道题的关键计算或判断步骤逐行拆解，标出最容易算错的地方' },
    { label: '总结考场速记要点', prompt: '请把本题的核心考点提炼成 2–3 句考前速记结论' },
  ];
  return chips""",
        "buildSmartAskChips (DIP)",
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
    '你是一位清晰精炼的《数字图像处理》课程私教（参考冈萨雷斯第4版）。请紧扣下面这道题回答学生的追问。\\n' +
    '要求：\\n' +
    '- 直奔主题，先给结论再给核心步骤，绝不说客套废话；\\n' +
    '- 数学公式使用标准 KaTeX LaTeX（行内 $...$，独立 $$...$$）。\\n\\n' +
    '【当前题目上下文】\\n' + qCtx;""",
        "AI tutor system prompt (DIP)",
    )
    app_js = must_replace(
        app_js,
        """    '你是一位严谨的大学物理《量子力学》（参考曾谨言《量子力学教程》与 Griffiths《量子力学概论》）助教。',
    '用户会提供包含一道或多道量子力学题目的文字、截图或整份试卷文档（PDF / Word / PPT / LaTeX / Markdown）。请你：',""",
        """    '你是一位严谨的《数字图像处理》（参考冈萨雷斯第4版）助教。',
    '用户会提供包含一道或多道数字图像处理题目的文字、截图或试卷文档。请你：',""",
        "DeepSeek system prompt (DIP)",
    )
    app_js = must_replace(
        app_js,
        "'请完整识别所附文件/图片中的全部量子力学题目（包括公式、选项与各小问），按题号逐题拆分，分别自动归类到对应章节，给出严谨的参考答案、分步详解、考点与易错点，并严格按 ===QM_ITEM=== ... ===END_ITEM=== 格式逐题输出。'",
        "'请完整识别所附文件/图片中的全部《数字图像处理》题目，按题号逐题拆分并归类到对应章节，给出简明准确的参考答案、核心解析与考点，并严格按 ===QM_ITEM=== ... ===END_ITEM=== 格式逐题输出。'",
        "DeepSeek file instruction (DIP)",
    )
    app_js = must_replace(
        app_js,
        "combinedInstruction += '请解析上述文档中的全部量子力学题目，严格按 ===QM_ITEM=== ... ===END_ITEM=== 格式逐题输出。';",
        "combinedInstruction += '请解析上述文档中的全部《数字图像处理》题目，严格按 ===QM_ITEM=== ... ===END_ITEM=== 格式逐题输出。';",
        "DeepSeek combined instruction (DIP)",
    )
    app_js = must_replace(
        app_js,
        "points: points.length ? points : ['结合本章核心公式与物理边界条件作答'],",
        "points: points.length ? points : ['紧扣本章定义与核心公式作答'],",
        "normalizeCustomQuestion default points (DIP)",
    )
    app_js = must_replace(
        app_js,
        "pitfall: String(raw.pitfall || '注意物理量量纲、边界条件与正负号检验。').trim(),",
        "pitfall: String(raw.pitfall || '注意边界条件、符号与取整规则。').trim(),",
        "normalizeCustomQuestion default pitfall (DIP)",
    )
    app_js = must_replace(
        app_js,
        "    pitfall: document.getElementById('edPitfall').value.trim() || '注意量纲、边界条件与符号检查。',",
        "    pitfall: document.getElementById('edPitfall').value.trim() || '注意边界条件、符号与取整规则。',",
        "saveEditorQuestion default pitfall (DIP)",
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
        f"'{brand_title}复习题库' + (customQuestions.length ? '（含' + customQuestions.length + '道自建题）' : '') + '.html';",
        "exportStandaloneHtml filename",
    )

    # Strip QM demoChat hash hooks AND typeset all KaTeX math right on startup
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
        "typeset static KaTeX math on init",
    )

    # 10. Assemble complete HTML page (100% qm.html DOM skeleton)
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
        <input id="searchInput" class="search-input" type="text" placeholder="搜索题干、考点或代码" oninput="onSearchInput()" />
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
        <button class="f-pill" data-filter="type_choice" onclick="setFilter('type_choice')">选择题</button>
        <button class="f-pill" data-filter="type_blank" onclick="setFilter('type_blank')">填空题</button>
        <button class="f-pill" data-filter="type_tf" onclick="setFilter('type_tf')">判断题</button>
        <button class="f-pill" data-filter="type_short" onclick="setFilter('type_short')">简答题</button>
        <button class="f-pill" data-filter="type_calc" onclick="setFilter('type_calc')">计算题</button>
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
          <button class="seg-tab" data-view="cheatsheet" onclick="switchView('cheatsheet')"><svg class="ico" viewBox="0 0 24 24" fill="none" stroke="currentColor" stroke-width="1.7" stroke-linecap="round" stroke-linejoin="round"><path d="M12 3l1.9 5.8L20 11l-6.1 2.2L12 19l-1.9-5.8L4 11l6.1-2.2z"/></svg><span>考点与公式</span></button>
          <button class="seg-tab" data-view="lab" onclick="switchView('lab')">{code_svg}<span>MATLAB 示例库</span></button>
        </div>
      </div>

      <div class="topbar-right">
        <div class="topbar-actions" id="reviewActions">
          <button class="tb-btn" id="quizBtn" onclick="toggleQuizMode()"><svg class="ico" viewBox="0 0 24 24" fill="none" stroke="currentColor" stroke-width="1.7" stroke-linecap="round" stroke-linejoin="round"><path d="M17.94 17.94A10.07 10.07 0 0 1 12 20c-7 0-11-8-11-8a18.45 18.45 0 0 1 5.06-5.94M9.9 4.24A9.12 9.12 0 0 1 12 4c7 0 11 8 11 8a18.5 18.5 0 0 1-2.16 3.19m-6.72-1.07a3 3 0 1 1-4.24-4.24"/><line x1="1" y1="1" x2="23" y2="23"/></svg><span>自测</span></button>
          <button class="tb-btn hide-sm" data-batch="ans" onclick="batchReveal('ans')">答案</button>
          <button class="tb-btn hide-sm" data-batch="sol" onclick="batchReveal('sol')">解析</button>
          <button class="tb-btn hide-sm" data-batch="kp" onclick="batchReveal('kp')">知识点</button>
          <button class="tb-btn hide-sm" data-batch="code" onclick="batchReveal('code')">代码</button>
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
        <span class="focus-ctx-hint">Space 答案 · S 解析 · C 代码 · N 掌握并下一题 · ←/→ 切题</span>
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
          <h2>考点与公式速查表</h2>
          <p id="csHeroSub">10 章核心公式、概念辨析与考场易错点速查</p>
        </div>
        <button class="tb-btn" onclick="window.print()"><svg class="ico" viewBox="0 0 24 24" fill="none" stroke="currentColor" stroke-width="1.7" stroke-linecap="round" stroke-linejoin="round"><polyline points="6 9 6 2 18 2 18 9"/><path d="M6 18H4a2 2 0 0 1-2-2v-5a2 2 0 0 1 2-2h16a2 2 0 0 1 2 2v5a2 2 0 0 1-2 2h-2"/><rect x="6" y="14" width="12" height="8"/></svg><span>打印</span></button>
      </div>

      <div class="cs-toolbar">
        <div class="cs-filter-bar" id="csFilterBar" role="tablist" aria-label="按类型筛选考点">
          <span class="cs-filter-glider" id="csFilterGlider" aria-hidden="true"></span>
          <button type="button" class="cs-f-btn active" data-tier="all" onclick="setCsTierFilter('all')"><span>全部</span><span class="cs-f-cnt">{tier_counts['all']}</span></button>
          <button type="button" class="cs-f-btn" data-tier="s" onclick="setCsTierFilter('s')"><span class="cs-dot dot-s"></span><span>核心公式</span><span class="cs-f-cnt">{tier_counts['s']}</span></button>
          <button type="button" class="cs-f-btn" data-tier="a" onclick="setCsTierFilter('a')"><span class="cs-dot dot-a"></span><span>概念辨析</span><span class="cs-f-cnt">{tier_counts['a']}</span></button>
          <button type="button" class="cs-f-btn" data-tier="la" onclick="setCsTierFilter('la')"><span class="cs-dot dot-la"></span><span>易错提醒</span><span class="cs-f-cnt">{tier_counts['la']}</span></button>
        </div>
      </div>

      <div id="csEmptyState" class="empty-state">
        <p style="font-size:14.5px;font-weight:600;color:var(--fg);margin:0 0 12px 0;">无匹配章节考点</p>
        <button class="tb-btn active" onclick="resetCheatsheetFilters()">重置筛选</button>
      </div>

      <div class="cs-grid">
{chr(10).join(cs_cards_html)}
      </div>
    </section>

    <section id="view-lab" class="wide-col" hidden>
      <div class="page-hero">
        <div>
          <h2>MATLAB 示例库（{len(matlab_scripts)} 例）</h2>
          <p>课程配套实验代码与对应知识点考题双向对照</p>
        </div>
      </div>

      <div class="lab-dock" id="labJumpDock">
        <div class="lab-jump-bar" id="labJumpBar" aria-label="按章节跳转 MATLAB 示例">
          <span class="lab-dock-glider" id="labDockGlider" aria-hidden="true"></span>
          {''.join(dock_pills_html)}
        </div>
      </div>

{syntax_ref_html}

      <div class="matlab-lib-grid">
{chr(10).join(matlab_cards_html)}
      </div>
    </section>
  </div>
</div>

{modals_html}

<div class="dip-lb-backdrop" id="dipImgLightbox" aria-hidden="true" onclick="if(event.target===this)closeDipLightbox()">
  <div class="dip-lb-card" role="dialog" aria-modal="true" aria-label="图片放大预览">
    <div class="dip-lb-bar">
      <span id="dipLbCap"></span>
      <button type="button" class="dip-lb-close" onclick="closeDipLightbox()" aria-label="关闭预览">×</button>
    </div>
    <div class="dip-lb-stage">
      <img id="dipLbImg" src="" alt="放大预览" />
    </div>
  </div>
</div>

<script src="../assets/katex-bundle.min.js"></script>
{app_js}
<script src="../assets/site-music-player.js" defer></script>
</body>
</html>
"""

    out_path.parent.mkdir(parents=True, exist_ok=True)
    out_path.write_text(final_html, encoding="utf-8")
    print(f"BUILT {out_path} ({len(final_html.encode('utf-8')):,} bytes, {len(chapters)} chapters, {total_q} questions, {len(matlab_scripts)} MATLAB scripts) from {qm_path.name}")
