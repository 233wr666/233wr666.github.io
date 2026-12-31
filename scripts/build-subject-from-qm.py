#!/usr/bin/env python3
"""
Standard Subject Bank Generator (Golden Master: study/qm.html)

Derives a new course review workbench directly from study/qm.html so 100% of the
UI design tokens, Material 3 spring physics, GPU gliders, View Transition theme
switcher, cross-page spatial transitions, Command Palette (Ctrl+K), Settings Modal,
Self-Test Focus Bar, Stats Analytics Modal, Custom Question workbench, and
per-question Gemini AI Tutor remain identical to study/qm.html.

Usage:
  uv run python scripts/build-subject-from-qm.py study/data/xjp.json study/xjp.html
"""
import html
import json
import re
import sys
from pathlib import Path


def esc(s: str) -> str:
    return html.escape("" if s is None else str(s), quote=True)


def must_replace(text: str, old: str, new: str, label: str) -> str:
    if old not in text:
        raise RuntimeError(f"[build-subject-from-qm] Missing anchor for {label}: {old[:100]!r}")
    return text.replace(old, new, 1)


def must_replace_re(text: str, pattern: str, repl: str, label: str, flags: int = 0) -> str:
    new_text, n = re.subn(pattern, lambda _: repl, text, count=1, flags=flags)
    if n != 1:
        raise RuntimeError(f"[build-subject-from-qm] Regex anchor failed ({n} matches) for {label}")
    return new_text


def short_stem(stem: str, limit: int = 24) -> str:
    s = re.sub(r"[？?。！!；;：:\s]+$", "", stem.strip())
    return s if len(s) <= limit else s[:limit] + "…"


def render_answer_blocks_html(blocks: list) -> str:
    parts = []
    for b in blocks:
        t = b.get("type")
        if t == "lead":
            parts.append(f'<p class="xjp-lead">{esc(b.get("body", ""))}</p>')
        elif t == "point":
            lbl = esc(b.get("label", ""))
            head = esc(b.get("head", ""))
            body = b.get("body", "")
            body_html = f'<p class="xjp-pt-body">{esc(body).replace(chr(10), "<br>")}</p>' if body else ""
            parts.append(
                f'<div class="xjp-pt">'
                f'<div class="xjp-pt-row"><span class="xjp-pt-lbl">{lbl}</span><span class="xjp-pt-head">{head}</span></div>'
                f'{body_html}</div>'
            )
        elif t == "subpoint":
            lbl = esc(b.get("label", ""))
            head = b.get("head", "")
            body = b.get("body", "")
            head_html = f'<span class="xjp-sub-head">{esc(head)}</span>' if head else ""
            body_html = f'<span>{esc(body)}</span>' if body else ""
            parts.append(
                f'<div class="xjp-sub"><span class="xjp-sub-lbl">{lbl}</span>{head_html}{body_html}</div>'
            )
        else:
            parts.append(f'<p class="xjp-para">{esc(b.get("body", ""))}</p>')
    return "\n".join(parts)


def render_outline_blocks_html(blocks: list) -> str:
    items = []
    for b in blocks:
        t = b.get("type")
        if t == "point":
            lbl = esc(b.get("label", ""))
            head = esc(b.get("head", ""))
            items.append(
                f'<li class="xjp-ol-item"><span class="xjp-ol-lbl">{lbl}</span><span class="xjp-ol-text">{head}</span></li>'
            )
        elif t == "subpoint":
            lbl = esc(b.get("label", ""))
            head = b.get("head", "") or b.get("body", "")
            if len(head) > 90:
                head = head[:90] + "…"
            items.append(
                f'<li class="xjp-ol-sub"><span class="xjp-ol-sub-lbl">{lbl}</span><span>{esc(head)}</span></li>'
            )
    if not items:
        for b in blocks:
            txt = (b.get("head") or b.get("body") or "").strip()
            if txt:
                items.append(f'<li class="xjp-ol-item"><span class="xjp-ol-text">{esc(txt)}</span></li>')
    return '<ul class="xjp-ol-list">\n' + "\n".join(items) + "\n</ul>"


def build_search_blob(ch_obj: dict, q: dict) -> str:
    bits = [
        f"第 {q['ch']} 章",
        f"ch {q['ch']:02d}",
        f"ch{q['ch']}",
        ch_obj["title"],
        ch_obj.get("short", ""),
        q.get("num", ""),
        f"第{q.get('idx', '')}题",
        q.get("type", "思考题"),
        q.get("stem", ""),
    ]
    for b in q.get("blocks", []):
        if b.get("head"):
            bits.append(b["head"])
        if b.get("body"):
            bits.append(b["body"])
    return re.sub(r"\s+", " ", " ".join(bits)).strip().lower()


SUBJECT_EXTRA_CSS = r"""
  /* === SUBJECT PERSONALIZATION CSS (EXTENDING QM GOLDEN MASTER) === */
  .seg-nav.seg-2 {
    grid-template-columns: repeat(2, 1fr);
    --seg-n: 2;
  }
  .filter-pills.filter-4 {
    grid-template-columns: repeat(4, 1fr);
    gap: 6px;
  }
  .filter-pills.filter-4 .filter-glider {
    width: calc((100% - 18px) / 4);
  }
  .filter-pills.filter-4 .f-pill {
    padding: 0 4px;
  }

  .panel-head-row {
    display: flex;
    align-items: center;
    justify-content: space-between;
    gap: 10px;
    margin-bottom: var(--sp-3);
  }
  .panel-head-row .panel-head { margin-bottom: 0; }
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

  .xjp-lead {
    margin: 0 0 14px 0;
    padding: 10px 14px;
    border-left: 3px solid var(--ans-bd);
    border-radius: 0 var(--radius-xs) var(--radius-xs) 0;
    background: var(--surface);
    color: var(--fg-secondary);
    font-size: 13.8px;
    line-height: 1.76;
  }
  .xjp-pt {
    margin: 0 0 11px 0;
    padding: 12px 15px;
    border-radius: var(--radius-sm);
    background: var(--surface);
    border: 1px solid var(--border);
  }
  .xjp-pt:last-child { margin-bottom: 0; }
  .xjp-pt-row {
    display: flex;
    align-items: baseline;
    gap: 8px;
  }
  .xjp-pt-lbl {
    font-family: var(--font-mono);
    font-size: 11.5px;
    font-weight: 700;
    color: var(--ans-fg);
    background: var(--ans-bg);
    border: 1px solid var(--ans-bd);
    padding: 1px 7px;
    border-radius: 7px;
    flex-shrink: 0;
  }
  .xjp-pt-head {
    font-size: 14.4px;
    font-weight: 600;
    color: var(--fg);
    line-height: 1.66;
  }
  .xjp-pt-body {
    margin: 8px 0 0 0;
    font-size: 13.9px;
    line-height: 1.82;
    color: var(--fg-secondary);
  }
  .xjp-sub {
    margin: 6px 0 6px 14px;
    padding: 7px 12px;
    border-left: 2px solid var(--border-strong);
    font-size: 13.6px;
    line-height: 1.76;
    color: var(--fg-secondary);
  }
  .xjp-sub-lbl {
    font-weight: 700;
    color: var(--ans-fg);
    margin-right: 4px;
  }
  .xjp-sub-head {
    font-weight: 600;
    color: var(--fg);
  }
  .xjp-para {
    margin: 10px 0 0 0;
    font-size: 14px;
    line-height: 1.8;
    color: var(--fg-secondary);
  }

  .xjp-ol-list {
    list-style: none;
    margin: 0;
    padding: 0;
    display: flex;
    flex-direction: column;
    gap: 8px;
  }
  .xjp-ol-item {
    display: flex;
    align-items: baseline;
    gap: 8px;
    padding: 9px 12px;
    border-radius: var(--radius-xs);
    background: var(--surface);
    border: 1px solid var(--border);
    font-size: 13.8px;
    line-height: 1.65;
    color: var(--fg);
  }
  .xjp-ol-lbl {
    font-family: var(--font-mono);
    font-size: 11.5px;
    font-weight: 700;
    color: var(--kp-fg);
    background: var(--kp-bg);
    border: 1px solid var(--kp-bd);
    padding: 1px 6px;
    border-radius: 6px;
    flex-shrink: 0;
  }
  .xjp-ol-text { font-weight: 560; }
  .xjp-ol-sub {
    display: flex;
    align-items: baseline;
    gap: 6px;
    margin-left: 20px;
    padding: 4px 10px;
    border-left: 2px solid var(--kp-bd);
    font-size: 13px;
    line-height: 1.62;
    color: var(--fg-secondary);
  }
  .xjp-ol-sub-lbl { font-weight: 700; color: var(--kp-fg); flex-shrink: 0; }

  /* Politics Cheat-Sheet (要点速背总览) Cards */
  .cs-q-blocks {
    display: flex;
    flex-direction: column;
    gap: 12px;
  }
  .cs-q-block {
    padding: 12px 14px;
    border-radius: var(--radius-sm);
    background: var(--surface-recessed);
    border: 1px solid var(--border);
    transition: border-color 160ms var(--ease-emphasized);
  }
  .cs-q-block:hover { border-color: var(--border-strong); }
  .cs-q-jump {
    width: 100%;
    text-align: left;
    display: flex;
    align-items: baseline;
    gap: 8px;
    padding: 0;
    background: transparent;
    border: none;
    cursor: pointer;
    font-family: inherit;
    color: var(--fg);
    margin-bottom: 8px;
  }
  .cs-q-jump:hover .cs-q-stem { color: var(--primary); }
  .cs-q-code {
    font-family: var(--font-mono);
    font-size: 11px;
    font-weight: 650;
    color: var(--primary);
    background: var(--primary-soft);
    padding: 1px 7px;
    border-radius: 6px;
    flex-shrink: 0;
  }
  .cs-q-stem {
    font-size: 13.8px;
    font-weight: 620;
    line-height: 1.55;
    transition: color 160ms var(--ease-emphasized);
  }
  .cs-pt-mini-list {
    list-style: none;
    margin: 0;
    padding: 0;
    display: flex;
    flex-direction: column;
    gap: 4px;
  }
  .cs-pt-mini {
    font-size: 12.8px;
    line-height: 1.62;
    color: var(--fg-secondary);
    display: flex;
    align-items: baseline;
    gap: 6px;
  }
  .cs-pt-mini-lbl {
    font-family: var(--font-mono);
    font-size: 11px;
    font-weight: 650;
    color: var(--kp-fg);
    flex-shrink: 0;
  }
"""


def build_subject(data_path: Path, out_path: Path, qm_path: Path) -> None:
    cfg = json.loads(data_path.read_text(encoding="utf-8"))
    if cfg.get("archetype") == "stem-code":
        from stem_code_mode import build_stem_code_subject
        build_stem_code_subject(cfg, out_path, qm_path)
        return
    if cfg.get("archetype") == "stem-physics":
        from stem_physics_mode import build_stem_physics_subject
        build_stem_physics_subject(cfg, out_path, qm_path)
        return
    qm_text = qm_path.read_text(encoding="utf-8")

    archetype = cfg.get("archetype", "politics")
    is_politics = archetype == "politics"
    has_solution = not is_politics
    has_formulas = not is_politics
    has_lab = not is_politics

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
    total_q = len(questions)

    # 1. Extract boot script (lines 9..56 of qm.html)
    boot_m = re.search(
        r"(<script>\s*// Prevent white flash:[\s\S]*?</script>)", qm_text
    )
    if not boot_m:
        raise RuntimeError("Could not extract anti-flash boot script from qm.html")
    boot_script = boot_m.group(1)
    boot_script = must_replace(
        boot_script,
        "localStorage.getItem('qm_review_state_v2') || localStorage.getItem('qm_review_state_v1')",
        f"localStorage.getItem('{store_key}')",
        "boot STORE_KEY",
    )

    # 2. Extract complete main <style> from qm.html
    style_m = re.search(
        r"(<style>\s*/\* ==================== GOOGLE SANS[\s\S]*?</style>)", qm_text
    )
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
    qm_style = qm_style.replace("</style>", SUBJECT_EXTRA_CSS + "\n</style>", 1)

    # 3. Extract modals & overlays verbatim from qm.html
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
        'placeholder="跳转章节、搜索题目、要点速背或执行操作…"' if not has_lab else 'placeholder="跳转章节、搜索题目、演示或执行操作…"',
        "cmdInput placeholder",
    )

    if is_politics:
        modals_html = must_replace(
            modals_html,
            'placeholder="如：作业12 · 题1"',
            'placeholder="如：第1章 · 补充思考题"',
            "edSource placeholder",
        )
        modals_html = must_replace(
            modals_html,
            'placeholder="如：期中试卷、作业12"',
            'placeholder="如：教材思考题、期末复习提纲"',
            "aiSourceInput placeholder",
        )
        modals_html = must_replace(
            modals_html,
            '<div class="drop-sub">支持 PDF / Word / PPT / TXT / LaTeX / 图片（整份试卷自动拆题分章）</div>',
            '<div class="drop-sub">支持 PDF / Word / PPT / TXT / 图片（整份复习题自动拆题归章）</div>',
            "drop-sub text",
        )
        modals_html = must_replace(
            modals_html,
            '<div class="ai-step" id="aiStep-3">③ 生成详解</div>',
            '<div class="ai-step" id="aiStep-3">③ 生成参考答案</div>',
            "aiStep-3 label",
        )
        modals_html = must_replace(
            modals_html,
            """                  <option value="计算题">计算题</option>
                  <option value="证明题">证明题</option>
                  <option value="简答题">简答题</option>
                  <option value="单选题">单选题</option>
                  <option value="多选题">多选题</option>
                  <option value="填空题">填空题</option>""",
            """                  <option value="思考题">思考题</option>
                  <option value="简答题">简答题</option>
                  <option value="论述题">论述题</option>
                  <option value="材料分析题">材料分析题</option>
                  <option value="单选题">单选题</option>
                  <option value="多选题">多选题</option>
                  <option value="填空题">填空题</option>""",
            "edType options",
        )
        modals_html = must_replace(
            modals_html,
            '<label class="field-lbl" for="edQuestion">题干（支持 LaTeX）</label>',
            '<label class="field-lbl" for="edQuestion">题干</label>',
            "edQuestion label",
        )
        modals_html = must_replace(
            modals_html,
            '<label class="field-lbl" for="edAnswer">答案</label>\n              <textarea id="edAnswer" class="ag-textarea" rows="2" oninput="updateEditorPreview()" placeholder="最终答案…"></textarea>',
            '<label class="field-lbl" for="edAnswer">参考答案</label>\n              <textarea id="edAnswer" class="ag-textarea" rows="5" oninput="updateEditorPreview()" placeholder="输入教材规范参考答案…"></textarea>',
            "edAnswer label",
        )
        modals_html = must_replace(
            modals_html,
            '<div class="ed-field">\n              <label class="field-lbl" for="edSolution">详解</label>',
            '<div class="ed-field" hidden>\n              <label class="field-lbl" for="edSolution">详解</label>',
            "hide edSolution for politics",
        )
        modals_html = must_replace(
            modals_html,
            '<label class="field-lbl" for="edTags">标签（逗号分隔）</label>\n              <input id="edTags" class="ag-input" type="text" oninput="updateEditorPreview()" placeholder="谐振子，升降算符" />',
            '<label class="field-lbl" for="edTags">关键词标签（逗号分隔）</label>\n              <input id="edTags" class="ag-input" type="text" oninput="updateEditorPreview()" placeholder="中国式现代化，共同富裕" />',
            "edTags placeholder",
        )
        modals_html = must_replace(
            modals_html,
            '<label class="field-lbl" for="edPoints">知识点（每行一条）</label>',
            '<label class="field-lbl" for="edPoints">核心要点（每行一条，用于要点速背）</label>',
            "edPoints label",
        )
        modals_html = must_replace(
            modals_html,
            '<div class="preview-head">公式预览</div>',
            '<div class="preview-head">题卡实时预览</div>',
            "preview-head label",
        )
        modals_html = must_replace(
            modals_html,
            """      <div class="sc-row"><span>展开答案</span><span class="sc-kbd">A</span></div>
      <div class="sc-row"><span>展开详解</span><span class="sc-kbd">S</span></div>
      <div class="sc-row"><span>展开知识点</span><span class="sc-kbd">P</span></div>""",
            """      <div class="sc-row"><span>展开参考答案</span><span class="sc-kbd">A</span></div>
      <div class="sc-row"><span>展开核心要点</span><span class="sc-kbd">P</span></div>""",
            "shortcut sheet rows",
        )

    # 4. Build Sidebar Chapter Nav + Main Review Sections + Cheat Sheet Cards
    ch_by_num = {c["ch"]: c for c in chapters}
    qs_by_ch = {c["ch"]: [] for c in chapters}
    for q in questions:
        qs_by_ch[q["ch"]].append(q)

    nav_rows_html = []
    for c in chapters:
        ch_n = c["ch"]
        ch_qs = qs_by_ch[ch_n]
        short_name = c.get("short") or c["title"]
        nav_rows_html.append(
            f"""    <button class="nav-row" data-ch="{ch_n}" onclick="selectChapter({ch_n})" title="第 {ch_n} 章 · {esc(c['title'])}">
      <span class="nav-row-main">
        <span class="nav-idx">{ch_n:02d}</span>
        <span class="nav-name">{esc(short_name)}</span>
      </span>
      <span class="nav-end">
        <span class="nav-plus" id="nav-plus-{ch_n}" hidden></span>
        <span class="nav-ratio" id="nav-cnt-{ch_n}">0/{len(ch_qs)}</span>
      </span>
    </button>"""
        )

    chapters_html = []
    cs_cards_html = []
    copy_svg = '<svg class="ico" viewBox="0 0 24 24" fill="none" stroke="currentColor" stroke-width="1.75" stroke-linecap="round" stroke-linejoin="round"><rect x="9" y="9" width="13" height="13" rx="2"/><path d="M5 15H4a2 2 0 0 1-2-2V4a2 2 0 0 1 2-2h9a2 2 0 0 1 2 2v1"/></svg>'
    chev_svg = '<svg class="ico ico-chev" viewBox="0 0 24 24" fill="none" stroke="currentColor" stroke-width="1.8" stroke-linecap="round" stroke-linejoin="round"><path d="m9 18 6-6-6-6"/></svg>'
    star_svg = '<svg class="ico ico-star" viewBox="0 0 24 24" fill="none" stroke="currentColor" stroke-width="1.7" stroke-linecap="round" stroke-linejoin="round"><polygon points="12 2 15.09 8.26 22 9.27 17 14.14 18.18 21.02 12 17.77 5.82 21.02 7 14.14 2 9.27 8.91 8.26 12 2"/></svg>'
    check_svg = '<svg class="ico ico-check" viewBox="0 0 24 24" fill="none" stroke="currentColor" stroke-width="1.9" stroke-linecap="round" stroke-linejoin="round"><circle cx="12" cy="12" r="9"/><path class="check-tick" d="m8.5 12.5 2.5 2.5 4.5-5"/></svg>'
    spark_svg = '<svg class="ico" viewBox="0 0 24 24" fill="none" stroke="currentColor" stroke-width="1.7" stroke-linecap="round" stroke-linejoin="round"><path d="M12 3l1.9 5.8L20 11l-6.1 2.2L12 19l-1.9-5.8L4 11l6.1-2.2z"/></svg>'

    for c in chapters:
        ch_n = c["ch"]
        ch_qs = qs_by_ch[ch_n]

        # Chapter thought chips (clickable jump/filter by question topic)
        chip_btns = []
        for idx_i, q in enumerate(ch_qs, 1):
            st = short_stem(q["stem"], 22)
            chip_btns.append(
                f'<button type="button" class="chip-ghost" onclick="jumpToQuestion(\'{q["id"]}\', {ch_n})">{ch_n}.{idx_i} {esc(st)}</button>'
            )

        card_chunks = []
        cs_q_blocks = []
        cs_search_bits = [f"ch {ch_n:02d}", f"第 {ch_n} 章", c["title"], c.get("short", "")]

        for idx_i, q in enumerate(ch_qs, 1):
            qid = q["id"]
            pt_cnt = q.get("pointCount", 0)
            q_type = q.get("type", "思考题")
            s_blob = build_search_blob(c, q)
            ans_html = render_answer_blocks_html(q["blocks"])
            ol_html = render_outline_blocks_html(q["blocks"])
            pts_badge = f'<span class="q-badge">{pt_cnt} 个要点</span>' if pt_cnt > 0 else ""

            card_chunks.append(
                f"""        <article class="q-card" id="{qid}" data-id="{qid}" data-ch="{ch_n}" data-hw="{ch_n}" data-optional="0" data-textbook="1" data-search="{esc(s_blob)}">
          <div class="q-meta-bar">
            <div class="q-meta-left">
              <span class="q-index">Ch {ch_n:02d} · 题 {idx_i}</span>
              <span class="q-src-pill">第 {ch_n} 章 · {esc(q['num'])}</span>
              <span class="q-badge">{esc(q_type)}</span>
              {pts_badge}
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

          <div class="q-body"><p>{esc(q['stem'])}</p></div>

          <div class="disclosure-bar">
            <button class="disc-btn disc-ans" onclick="togglePanel('{qid}', 'ans', this)">
              {chev_svg}<span class="disc-dot dot-ans"></span><span>参考答案</span>
            </button>
            <button class="disc-btn disc-kp" onclick="togglePanel('{qid}', 'kp', this)">
              {chev_svg}<span class="disc-dot dot-kp"></span><span>核心要点</span>
            </button>
            <button class="disc-btn disc-ask" onclick="toggleAskPanel('{qid}', this)">
              {spark_svg}<span>问 AI</span><span class="ask-badge" id="{qid}-ask-cnt" hidden></span>
            </button>
            <button class="disc-all" onclick="toggleCardAll('{qid}')">展开</button>
          </div>

          <div class="disc-panel panel-ans" id="{qid}-ans" hidden>
            <div class="disc-inner">
              <div class="panel-head-row">
                <div class="panel-head head-ans">教材参考答案</div>
                <button type="button" class="panel-copy-btn" onclick="copyQuestionPanel('{qid}', 'ans', this)" title="复制本题完整参考答案">{copy_svg}<span>复制答案</span></button>
              </div>
              <div class="panel-body">
                {ans_html}
              </div>
            </div>
          </div>

          <div class="disc-panel panel-kp" id="{qid}-kp" hidden>
            <div class="disc-inner">
              <div class="panel-head-row">
                <div class="panel-head head-kp">核心要点骨架（考前速背）</div>
                <button type="button" class="panel-copy-btn" onclick="copyQuestionPanel('{qid}', 'kp', this)" title="复制本题要点骨架">{copy_svg}<span>复制要点</span></button>
              </div>
              <div class="panel-body">
                {ol_html}
              </div>
            </div>
          </div>

          <div class="disc-panel panel-ask" id="{qid}-ask" hidden><div class="disc-inner"></div></div>
        </article>"""
            )

            # Cheat-sheet mini block
            mini_pts = []
            for b in q["blocks"]:
                if b.get("type") == "point":
                    mini_pts.append(
                        f'<li class="cs-pt-mini"><span class="cs-pt-mini-lbl">{esc(b.get("label", ""))}</span><span>{esc(b.get("head", ""))}</span></li>'
                    )
                    cs_search_bits.append(b.get("head", ""))
            cs_search_bits.append(q["stem"])
            cs_q_blocks.append(
                f"""        <div class="cs-q-block">
          <button type="button" class="cs-q-jump" onclick="jumpToQuestion('{qid}', {ch_n})">
            <span class="cs-q-code">{esc(q['num'])}</span>
            <span class="cs-q-stem">{esc(q['stem'])}</span>
          </button>
          <ul class="cs-pt-mini-list">
            {''.join(mini_pts)}
          </ul>
        </div>"""
            )

        chapters_html.append(
            f"""    <section class="hw-chapter" id="chapter-{ch_n}" data-ch="{ch_n}">
      <div class="ch-head">
        <div class="ch-title-row">
          <h2 class="ch-title">第 {ch_n} 章<span class="ch-sep">/</span><span class="ch-topic">{esc(c['title'])}</span></h2>
          <span class="ch-cnt" id="ch-cnt-{ch_n}">{len(ch_qs)} 题</span>
        </div>

        <details class="ch-thought" open>
          <summary>{chev_svg}<span>本章核心命题（点击直达）</span></summary>
          <div class="ch-thought-body">
            <div class="chip-row">{''.join(chip_btns)}</div>
          </div>
        </details>
      </div>
      <div class="cards-stack">
{chr(10).join(card_chunks)}
      </div>
    </section>"""
        )

        cs_search_attr = esc(re.sub(r"\s+", " ", " ".join(cs_search_bits)).strip().lower())
        cs_cards_html.append(
            f"""    <div class="cs-card" data-cs-ch="{ch_n}" data-cs-search="{cs_search_attr}">
      <div class="cs-head">
        <div class="cs-head-l">
          <span class="cs-num">{ch_n:02d}</span>
          <strong class="cs-title">{esc(c['title'])}</strong>
        </div>
        <div class="cs-head-r">
          <button type="button" class="cs-copy-btn" onclick="copyChapterOutlines({ch_n}, this)" title="复制本章全部题干与要点" aria-label="复制本章要点">{copy_svg}</button>
          <button class="cs-link" id="cs-cnt-{ch_n}" onclick="jumpToChapter({ch_n})">刷本章 ({len(ch_qs)}) →</button>
        </div>
      </div>
      <div class="cs-q-blocks">
{chr(10).join(cs_q_blocks)}
      </div>
    </div>"""
        )

    # 5. Extract and adapt main JS engine from qm.html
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
    ch_meta_json = json.dumps(ch_meta_obj, ensure_ascii=False)

    app_js = must_replace_re(
        app_js,
        r"const CH_META = \[.*?\];",
        f"const CH_META = {ch_meta_json};",
        "CH_META",
    )
    app_js = must_replace(app_js, "const BUILT_IN_TOTAL = 44;", f"const BUILT_IN_TOTAL = {total_q};", "BUILT_IN_TOTAL")
    app_js = must_replace(app_js, "const STORE_KEY = 'qm_review_state_v2';", f"const STORE_KEY = '{store_key}';", "STORE_KEY")
    app_js = must_replace(app_js, "const CUSTOM_Q_KEY = 'qm_custom_questions_v1';", f"const CUSTOM_Q_KEY = '{custom_q_key}';", "CUSTOM_Q_KEY")
    app_js = must_replace(app_js, "const CUSTOM_DEL_KEY = 'qm_custom_deleted_v1';", f"const CUSTOM_DEL_KEY = '{custom_del_key}';", "CUSTOM_DEL_KEY")
    app_js = must_replace(app_js, "const AI_CHAT_KEY = 'qm_ai_chats_v1';", f"const AI_CHAT_KEY = '{ai_chat_key}';", "AI_CHAT_KEY")

    # Legacy fallback cleanup
    app_js = must_replace(
        app_js,
        "const raw = localStorage.getItem(STORE_KEY) || localStorage.getItem('qm_review_state_v1');",
        "const raw = localStorage.getItem(STORE_KEY);",
        "loadState STORE_KEY",
    )

    # Generalize chapter clamping to CH_META.length (supports any course chapter count)
    app_js = must_replace(
        app_js,
        "const chNum = Math.min(10, Math.max(1, parseInt(raw.ch || raw.chapter || 1, 10) || 1));",
        "const chNum = Math.min(CH_META.length, Math.max(1, parseInt(raw.ch || raw.chapter || 1, 10) || 1));",
        "normalizeCustomQuestion dynamic chapter clamp",
    )

    # Custom question normalization defaults for politics
    if is_politics:
        app_js = must_replace(
            app_js,
            "type: String(raw.type || '计算题').trim() || '计算题',",
            "type: String(raw.type || '思考题').trim() || '思考题',",
            "normalizeCustomQuestion default type",
        )
        app_js = must_replace(
            app_js,
            "points: points.length ? points : ['结合本章核心公式与物理边界条件作答'],",
            "points: points.length ? points : ['紧扣教材核心论断与逻辑层次分点作答'],",
            "normalizeCustomQuestion default points",
        )
        app_js = must_replace(
            app_js,
            "pitfall: String(raw.pitfall || '注意物理量量纲、边界条件与正负号检验。').trim(),",
            "pitfall: String(raw.pitfall || '').trim(),",
            "normalizeCustomQuestion default pitfall",
        )

        # Custom card disclosure bar & panels (no sol / fml for politics)
        app_js = must_replace(
            app_js,
            """    '<div class="disclosure-bar">' +
      '<button class="disc-btn disc-ans" onclick="togglePanel(\\'' + q.id + '\\', \\'ans\\', this)">' + SVG_ICONS.chevron + '<span class="disc-dot dot-ans"></span><span>答案</span></button>' +
      '<button class="disc-btn disc-sol" onclick="togglePanel(\\'' + q.id + '\\', \\'sol\\', this)">' + SVG_ICONS.chevron + '<span class="disc-dot dot-sol"></span><span>详解</span></button>' +
      '<button class="disc-btn disc-kp" onclick="togglePanel(\\'' + q.id + '\\', \\'kp\\', this)">' + SVG_ICONS.chevron + '<span class="disc-dot dot-kp"></span><span>知识点</span></button>' +
      '<button class="disc-btn disc-fml" onclick="togglePanel(\\'' + q.id + '\\', \\'fml\\', this)" title="查看本题用到的公式并跳转公式表">' + SVG_ICONS.chevron + '<span class="disc-dot dot-fml"></span><span>公式</span><span class="fml-cnt">' + customFmlIds.length + '</span></button>' +
      '<button class="disc-btn disc-ask" onclick="toggleAskPanel(\\'' + q.id + '\\', this)">' + SVG_ICONS.spark + '<span>问 AI</span><span class="ask-badge" id="' + q.id + '-ask-cnt" hidden></span></button>' +
      '<button class="disc-all" onclick="toggleCardAll(\\'' + q.id + '\\')">展开</button>' +
    '</div>' +
    '<div class="disc-panel panel-ans" id="' + q.id + '-ans" hidden><div class="disc-inner">' +
      '<div class="panel-head head-ans">答案</div>' +
      '<div class="panel-body">' + renderMarkdownMathToHtml(q.answerMd) + '</div>' +
    '</div></div>' +
    '<div class="disc-panel panel-sol" id="' + q.id + '-sol" hidden><div class="disc-inner">' +
      '<div class="panel-head head-sol">详解</div>' +
      '<div class="panel-body">' + renderMarkdownMathToHtml(q.solutionMd) + '</div>' +
    '</div></div>' +
    '<div class="disc-panel panel-kp" id="' + q.id + '-kp" hidden><div class="disc-inner">' +
      '<div class="panel-head head-kp">知识点</div>' +
      '<div class="panel-body">' +
        '<div class="kp-tags">' + tagsHtml + '</div>' +
        '<ul class="kp-list">' + pointsHtml + '</ul>' +
        '<div class="pitfall-row"><span class="pitfall-ic">' + SVG_ICONS.alert + '</span><div><strong>易错：</strong>' + renderInlineMathText(q.pitfall) + '</div></div>' +
      '</div>' +
    '</div></div>' +
    '<div class="disc-panel panel-fml" id="' + q.id + '-fml" data-fml-ids="' + customFmlIds.join(',') + '" data-q-ch="' + q.ch + '" hidden><div class="disc-inner"></div></div>' +""",
            """    '<div class="disclosure-bar">' +
      '<button class="disc-btn disc-ans" onclick="togglePanel(\\'' + q.id + '\\', \\'ans\\', this)">' + SVG_ICONS.chevron + '<span class="disc-dot dot-ans"></span><span>参考答案</span></button>' +
      '<button class="disc-btn disc-kp" onclick="togglePanel(\\'' + q.id + '\\', \\'kp\\', this)">' + SVG_ICONS.chevron + '<span class="disc-dot dot-kp"></span><span>核心要点</span></button>' +
      '<button class="disc-btn disc-ask" onclick="toggleAskPanel(\\'' + q.id + '\\', this)">' + SVG_ICONS.spark + '<span>问 AI</span><span class="ask-badge" id="' + q.id + '-ask-cnt" hidden></span></button>' +
      '<button class="disc-all" onclick="toggleCardAll(\\'' + q.id + '\\')">展开</button>' +
    '</div>' +
    '<div class="disc-panel panel-ans" id="' + q.id + '-ans" hidden><div class="disc-inner">' +
      '<div class="panel-head head-ans">参考答案</div>' +
      '<div class="panel-body">' + renderMarkdownMathToHtml(q.answerMd) + '</div>' +
    '</div></div>' +
    '<div class="disc-panel panel-kp" id="' + q.id + '-kp" hidden><div class="disc-inner">' +
      '<div class="panel-head head-kp">核心要点</div>' +
      '<div class="panel-body">' +
        (tagsHtml ? '<div class="kp-tags">' + tagsHtml + '</div>' : '') +
        '<ul class="kp-list">' + pointsHtml + '</ul>' +
        (q.pitfall ? '<div class="pitfall-row"><span class="pitfall-ic">' + SVG_ICONS.alert + '</span><div><strong>提醒：</strong>' + renderInlineMathText(q.pitfall) + '</div></div>' : '') +
      '</div>' +
    '</div></div>' +""",
            "custom card HTML (politics)",
        )

    # Guard view-lab in applyTheme, switchView, jumpToLab, keydown, playSubjectEntrance
    app_js = must_replace(
        app_js,
        "  if (!document.getElementById('view-lab').hidden) {\n    drawAllLabs();\n  }",
        "  const _vl = document.getElementById('view-lab');\n  if (_vl && !_vl.hidden) {\n    drawAllLabs();\n  }",
        "applyTheme view-lab guard",
    )
    app_js = must_replace(
        app_js,
        """  ['review', 'cheatsheet', 'lab'].forEach((v) => {
    const el = document.getElementById('view-' + v);
    const show = v === view;
    const wasHidden = el.hidden;
    el.hidden = !show;
    if (show && wasHidden) newlyShown = el;
  });""",
        """  ['review', 'cheatsheet', 'lab'].forEach((v) => {
    const el = document.getElementById('view-' + v);
    if (!el) return;
    const show = v === view;
    const wasHidden = el.hidden;
    el.hidden = !show;
    if (show && wasHidden) newlyShown = el;
  });""",
        "switchView null guard",
    )
    app_js = must_replace(
        app_js,
        "  const wasHidden = document.getElementById('view-lab').hidden;",
        "  const _vl = document.getElementById('view-lab');\n  if (!_vl) return;\n  const wasHidden = _vl.hidden;",
        "jumpToLab null guard",
    )

    # Replace Cheatsheet Tier & Linear Algebra JS block with lightweight politics outline helpers
    politics_cs_js = r"""/* === POLITICS OUTLINE CHEATSHEET & COPY HELPERS === */
function inferQuestionFormulas() { return []; }
function mountFormulaPanel() {}
function syncCheatsheetQuestionLinks() {}
function syncCsFilterGlider() {}

function resetCheatsheetFilters() {
  const inp = document.getElementById('searchInput');
  if (inp && inp.value) {
    inp.value = '';
    document.getElementById('searchClear').style.display = 'none';
    document.getElementById('searchKbd').style.display = 'inline-block';
  }
  applyFilters();
}

function applyCheatsheetFilters() {
  const inp = document.getElementById('searchInput');
  const q = inp ? inp.value.trim().toLowerCase() : '';
  const terms = q ? q.split(/\s+/).filter(Boolean) : [];
  let visCards = 0;
  document.querySelectorAll('.cs-card[data-cs-search]').forEach((card) => {
    const ok = !terms.length || terms.every((t) => (card.dataset.csSearch || '').includes(t));
    card.hidden = !ok;
    if (ok) visCards++;
  });
  const csEmpty = document.getElementById('csEmptyState');
  if (csEmpty) csEmpty.style.display = visCards === 0 ? 'block' : 'none';
  const csSub = document.getElementById('csHeroSub');
  if (csSub) {
    csSub.textContent = terms.length
      ? ('匹配 ' + visCards + ' / ' + CH_META.length + ' 章 · 点击题号直达原题')
      : ('按章汇总全书 ' + getTotalQuestions() + ' 道思考题核心要点骨架 · 点击题号直达原题');
  }
}

function copyQuestionPanel(qId, kind, btn) {
  const card = document.getElementById(qId);
  const panel = document.getElementById(qId + '-' + kind);
  if (!card || !panel) return;
  const stem = (card.querySelector('.q-body') ? card.querySelector('.q-body').textContent : '').trim();
  const body = panel.querySelector('.panel-body');
  const lines = [stem, ''];
  if (body) {
    body.querySelectorAll('.xjp-lead, .xjp-pt, .xjp-sub, .xjp-para, .xjp-ol-item, .xjp-ol-sub').forEach((el) => {
      const txt = el.textContent.replace(/\s+/g, ' ').trim();
      if (txt) lines.push(txt);
    });
    if (lines.length === 2) lines.push(body.textContent.trim());
  }
  const out = lines.join('\n');
  if (navigator.clipboard && navigator.clipboard.writeText) {
    navigator.clipboard.writeText(out).then(() => {
      if (btn) {
        btn.classList.add('copied');
        const sp = btn.querySelector('span');
        const orig = sp ? sp.textContent : '';
        if (sp) sp.textContent = '已复制 ✓';
        setTimeout(() => { btn.classList.remove('copied'); if (sp) sp.textContent = orig; }, 1400);
      }
      showToast(kind === 'kp' ? '已复制本题核心要点' : '已复制本题参考答案', 'ok');
    }).catch(() => {});
  }
}

function copyChapterOutlines(chNum, btn) {
  const card = document.querySelector('.cs-card[data-cs-ch="' + chNum + '"]');
  if (!card) return;
  const meta = getChapterMeta(chNum);
  const lines = ['### ' + (meta ? meta.title + ' · ' + meta.topic : '第 ' + chNum + ' 章')];
  card.querySelectorAll('.cs-q-block').forEach((blk) => {
    const code = (blk.querySelector('.cs-q-code') ? blk.querySelector('.cs-q-code').textContent : '').trim();
    const stem = (blk.querySelector('.cs-q-stem') ? blk.querySelector('.cs-q-stem').textContent : '').trim();
    lines.push('\n' + code + ' ' + stem);
    blk.querySelectorAll('.cs-pt-mini').forEach((li) => {
      lines.push('  ' + li.textContent.replace(/\s+/g, ' ').trim());
    });
  });
  if (navigator.clipboard && navigator.clipboard.writeText) {
    navigator.clipboard.writeText(lines.join('\n')).then(() => {
      if (btn) {
        btn.classList.add('copied');
        setTimeout(() => btn.classList.remove('copied'), 1300);
      }
      showToast('已复制第 ' + chNum + ' 章全部核心要点', 'ok');
    }).catch(() => {});
  }
}
/* === /POLITICS OUTLINE CHEATSHEET & COPY HELPERS === */"""

    app_js = must_replace_re(
        app_js,
        r"/\* === CHEATSHEET TIER & LINEAR ALGEBRA JS === \*/[\s\S]*?/\* === /CHEATSHEET TIER & LINEAR ALGEBRA JS === \*/",
        politics_cs_js,
        "cheatsheet JS block",
    )

    # Active disclosure panels for politics: ['ans', 'kp'] (no 'sol')
    if is_politics:
        app_js = must_replace(
            app_js,
            "  ['ans', 'sol', 'kp'].forEach((kind) => {",
            "  ['ans', 'kp'].forEach((kind) => {",
            "syncBatchRevealBtns panels",
        )
        app_js = must_replace(
            app_js,
            "  const allOpen = ['ans', 'sol', 'kp'].every((k) => isPanelOpen(document.getElementById(id + '-' + k)));\n  const allBtn = card.querySelector('.disc-all');",
            "  const allOpen = ['ans', 'kp'].every((k) => isPanelOpen(document.getElementById(id + '-' + k)));\n  const allBtn = card.querySelector('.disc-all');",
            "syncCardAllBtn panels",
        )
        app_js = must_replace(
            app_js,
            "  const allOpen = ['ans', 'sol', 'kp'].every((k) => isPanelOpen(document.getElementById(id + '-' + k)));\n  ['ans', 'sol', 'kp'].forEach((k) => {",
            "  const allOpen = ['ans', 'kp'].every((k) => isPanelOpen(document.getElementById(id + '-' + k)));\n  ['ans', 'kp'].forEach((k) => {",
            "toggleCardAll panels",
        )
        app_js = must_replace(
            app_js,
            "      ['ans', 'sol', 'kp', 'ask'].forEach((k) => {",
            "      ['ans', 'kp', 'ask'].forEach((k) => {",
            "toggleQuizMode panels",
        )
        app_js = must_replace(
            app_js,
            "    ['ans', 'sol', 'kp', 'ask'].forEach((k) => {",
            "    ['ans', 'kp', 'ask'].forEach((k) => {",
            "pickRandomQuestion panels",
        )

    # Adapt DeepSeek Add-Question System Prompt & messages for politics
    if is_politics:
        ch_count = len(chapters)
        app_js = must_replace(
            app_js,
            """    '你是一位严谨的大学物理《量子力学》（参考曾谨言《量子力学教程》与 Griffiths《量子力学概论》）助教。',
    '用户会提供包含一道或多道量子力学题目的文字、截图或整份试卷文档（PDF / Word / PPT / LaTeX / Markdown）。请你：',
    '1. 准确识别其中的全部题目（若用户指定了题号/页码范围，则仅提取指定范围；如为整份试卷/多道题，请按题号逐题拆分，不要把多道独立题目合并成一道）；',
    '2. 完整还原每道题的题干、选项/填空与各小问，修正 OCR 错字或乱码；',
    '3. 将每道题分别归入下列 10 个章节中最贴切的一章（仅填写整数 1~10）：',
    chapterCatalog,
    '4. 严谨推导并核对每一步物理公式与系数，给出简洁准确的“参考答案”和清晰分步的“题目详解”；',
    '5. 为每道题提炼 2~4 个考点标签、2~3 条核心知识点说明、1 条高频易错点。',""",
            f"""    '你是一位专业严谨的高校思政课《{course_full}》助教。',
    '用户会提供包含一道或多道思政课思考题/简答题/论述题的文字、截图或文档（PDF / Word / PPT / TXT / Markdown）。请你：',
    '1. 准确识别其中的全部题目（如包含多道题，按题号逐题拆分，不要合并）；',
    '2. 完整还原题干并修正 OCR 错字或断行；',
    '3. 将每道题归入下列 {ch_count} 个章节中最贴切的一章（仅填写整数 1~{ch_count}）：',
    chapterCatalog,
    '4. 紧扣权威教材表述，给出分条清晰、规范准确的“参考答案”（无需写冗余详解）；',
    '5. 为每道题提炼 2~4 个关键词标签，以及 2~5 条简明得分“核心要点”（用于考前背诵）。',""",
            "DeepSeek system prompt (politics)",
        )
        app_js = must_replace(
            app_js,
            """    '每道题必须严格按如下块结构输出（直接写标准 KaTeX 兼容 LaTeX，例如 $\\\\frac{1}{2}\\\\hbar\\\\omega$、$$...$$，无需双写反斜杠）：',
    '',
    '===QM_ITEM===',
    'CHAPTER: 3',
    'SOURCE: 一、填空题 第1题',
    'TYPE: 计算题',
    'OPTIONAL: false',
    'TAGS: 考点1, 考点2, 考点3',
    '---QUESTION---',
    '完整题干内容（行内公式用 $...$，独立公式用 $$...$$）',
    '---ANSWER---',
    '简洁清晰的最终答案',
    '---SOLUTION---',
    '**第一步：...**',
    '清晰分步推导过程',
    '---POINTS---',
    '- 核心公式与概念说明 1',
    '- 核心公式与概念说明 2',
    '---PITFALL---',
    '考场高频易错点提醒',
    '===END_ITEM===',
    '',
    '【注意】',
    '- TYPE 只能取：简答题、单选题、多选题、填空题、计算题、证明题 之一。',
    '- 多道题时，按题目顺序连续输出多个 ===QM_ITEM=== ... ===END_ITEM=== 块，确保每道题完整独立。',
    '- 所有数学公式使用 KaTeX 兼容的标准 LaTeX（不要用 \\\\newcommand）。',""",
            """    '每道题必须严格按如下块结构输出（纯文本/Markdown 即可，不需要物理/数学公式）：',
    '',
    '===QM_ITEM===',
    'CHAPTER: 1',
    'SOURCE: 第1章 补充思考题',
    'TYPE: 思考题',
    'OPTIONAL: false',
    'TAGS: 关键词1, 关键词2, 关键词3',
    '---QUESTION---',
    '完整题干内容',
    '---ANSWER---',
    '规范准确的教材参考答案（分条分段清晰表述）',
    '---SOLUTION---',
    '',
    '---POINTS---',
    '- 核心得分要点 1',
    '- 核心得分要点 2',
    '---PITFALL---',
    '答题易漏要点提醒（可选）',
    '===END_ITEM===',
    '',
    '【注意】',
    '- TYPE 只能取：思考题、简答题、论述题、材料分析题、单选题、多选题、填空题 之一。',
    '- 多道题时，按题目顺序连续输出多个 ===QM_ITEM=== ... ===END_ITEM=== 块，确保每道题完整独立。',
    '- 思政课无需冗长推导，---SOLUTION--- 留空即可。',""",
            "DeepSeek marker format (politics)",
        )
        app_js = must_replace(
            app_js,
            """          '<details class="batch-details">' +
            '<summary>查看生成的答案、详解与知识点</summary>' +
            '<div class="disc-panel panel-ans"><div class="panel-head head-ans">答案</div><div class="panel-body">' + renderMarkdownMathToHtml(d.answerMd) + '</div></div>' +
            '<div class="disc-panel panel-sol"><div class="panel-head head-sol">详解</div><div class="panel-body">' + renderMarkdownMathToHtml(d.solutionMd) + '</div></div>' +
            '<div class="disc-panel panel-kp"><div class="panel-head head-kp">知识点</div><div class="panel-body">' +
              '<div class="kp-tags">' + (d.tags || []).map((t) => '<span class="kp-tag">' + escapeHtml(t) + '</span>').join('') + '</div>' +
              '<ul class="kp-list">' + (d.points || []).map((p) => '<li>' + renderInlineMathText(p) + '</li>').join('') + '</ul>' +
              '<div class="pitfall-row"><span class="pitfall-ic">' + SVG_ICONS.alert + '</span><div><strong>易错：</strong>' + renderInlineMathText(d.pitfall) + '</div></div>' +
            '</div></div>' +
          '</details>' +""",
            """          '<details class="batch-details">' +
            '<summary>查看生成的参考答案与核心要点</summary>' +
            '<div class="disc-panel panel-ans"><div class="panel-head head-ans">参考答案</div><div class="panel-body">' + renderMarkdownMathToHtml(d.answerMd) + '</div></div>' +
            '<div class="disc-panel panel-kp"><div class="panel-head head-kp">核心要点</div><div class="panel-body">' +
              '<div class="kp-tags">' + (d.tags || []).map((t) => '<span class="kp-tag">' + escapeHtml(t) + '</span>').join('') + '</div>' +
              '<ul class="kp-list">' + (d.points || []).map((p) => '<li>' + renderInlineMathText(p) + '</li>').join('') + '</ul>' +
              (d.pitfall ? '<div class="pitfall-row"><span class="pitfall-ic">' + SVG_ICONS.alert + '</span><div><strong>提醒：</strong>' + renderInlineMathText(d.pitfall) + '</div></div>' : '') +
            '</div></div>' +
          '</details>' +""",
            "batch preview panels (politics)",
        )
        app_js = must_replace(
            app_js,
            "          '阶段 3/4 · 正在逐题生成答案与详解' +",
            "          '阶段 3/4 · 正在逐题生成参考答案与要点' +",
            "streaming step 3 text (politics)",
        )
        app_js = must_replace(
            app_js,
            "      statusEl.textContent = '已生成完成！请核对 KaTeX 预览后点击“确认加入题库”。';",
            "      statusEl.textContent = '已生成完成！请核对题卡预览后点击“确认加入题库”。';",
            "single draft done status (politics)",
        )
        app_js = must_replace(
            app_js,
            "      showToast('DeepSeek 已完成归类与详解，请核对后保存', 'ok');",
            "      showToast('DeepSeek 已完成归类与参考答案整理，请核对后保存', 'ok');",
            "single draft done toast (politics)",
        )
        app_js = must_replace(
            app_js,
            """    (aMd
      ? '<div class="disc-panel panel-ans"><div class="panel-head head-ans">答案</div><div class="panel-body">' +
        renderMarkdownMathToHtml(aMd) +
        '</div></div>'
      : '') +
    (sMd
      ? '<div class="disc-panel panel-sol"><div class="panel-head head-sol">详解</div><div class="panel-body">' +
        renderMarkdownMathToHtml(sMd) +
        '</div></div>'
      : '') +
    (tags.length || pts.length || pit
      ? '<div class="disc-panel panel-kp"><div class="panel-head head-kp">知识点</div><div class="panel-body">' +
        (tags.length ? '<div class="kp-tags">' + tags.map((t) => '<span class="kp-tag">' + escapeHtml(t) + '</span>').join('') + '</div>' : '') +
        (pts.length ? '<ul class="kp-list">' + pts.map((p) => '<li>' + renderInlineMathText(p) + '</li>').join('') + '</ul>' : '') +
        (pit ? '<div class="pitfall-row"><span class="pitfall-ic">' + SVG_ICONS.alert + '</span><div><strong>易错：</strong>' + renderInlineMathText(pit) + '</div></div>' : '') +
        '</div></div>'
      : '');""",
            """    (aMd
      ? '<div class="disc-panel panel-ans"><div class="panel-head head-ans">参考答案</div><div class="panel-body">' +
        renderMarkdownMathToHtml(aMd) +
        '</div></div>'
      : '') +
    (tags.length || pts.length || pit
      ? '<div class="disc-panel panel-kp"><div class="panel-head head-kp">核心要点</div><div class="panel-body">' +
        (tags.length ? '<div class="kp-tags">' + tags.map((t) => '<span class="kp-tag">' + escapeHtml(t) + '</span>').join('') + '</div>' : '') +
        (pts.length ? '<ul class="kp-list">' + pts.map((p) => '<li>' + renderInlineMathText(p) + '</li>').join('') + '</ul>' : '') +
        (pit ? '<div class="pitfall-row"><span class="pitfall-ic">' + SVG_ICONS.alert + '</span><div><strong>提醒：</strong>' + renderInlineMathText(pit) + '</div></div>' : '') +
        '</div></div>'
      : '');""",
            "editor preview panels (politics)",
        )
        app_js = must_replace(
            app_js,
            "    type: document.getElementById('edType').value || '计算题',",
            "    type: document.getElementById('edType').value || '思考题',",
            "saveEditorQuestion default type (politics)",
        )
        app_js = must_replace(
            app_js,
            "    solutionMd: document.getElementById('edSolution').value.trim() || '待补充',",
            "    solutionMd: '',",
            "saveEditorQuestion empty solutionMd (politics)",
        )
        app_js = must_replace(
            app_js,
            "'请完整识别所附文件/图片中的全部量子力学题目（包括公式、选项与各小问），按题号逐题拆分，分别自动归类到对应章节，给出严谨的参考答案、分步详解、考点与易错点，并严格按 ===QM_ITEM=== ... ===END_ITEM=== 格式逐题输出。'",
            f"'请完整识别所附文件/图片中的全部《{course_full}》题目，按题号逐题拆分，归类到对应章节，给出规范教材参考答案与简洁得分要点，并严格按 ===QM_ITEM=== ... ===END_ITEM=== 格式逐题输出。'",
            "DeepSeek file instruction",
        )
        app_js = must_replace(
            app_js,
            "combinedInstruction += '请解析上述文档中的全部量子力学题目，严格按 ===QM_ITEM=== ... ===END_ITEM=== 格式逐题输出。';",
            f"combinedInstruction += '请解析上述文档中的全部《{course_full}》题目，严格按 ===QM_ITEM=== ... ===END_ITEM=== 格式逐题输出。';",
            "DeepSeek combined instruction",
        )
        app_js = must_replace(
            app_js,
            "  document.getElementById('edType').value = q.type || '计算题';",
            "  document.getElementById('edType').value = q.type || '思考题';",
            "populateEditorForm default type",
        )
        app_js = must_replace(
            app_js,
            "    type: '计算题',",
            "    type: '思考题',",
            "resetEditorToNew default type",
        )
        app_js = must_replace(
            app_js,
            "    box.innerHTML = '<div class=\"preview-empty\">在左侧输入或由 DeepSeek 生成后，此处实时展示离线 KaTeX 排版效果。</div>';",
            "    box.innerHTML = '<div class=\"preview-empty\">在左侧输入或由 DeepSeek 识别后，此处实时展示题卡排版效果。</div>';",
            "editor preview empty text",
        )
        app_js = must_replace(
            app_js,
            "    pitfall: document.getElementById('edPitfall').value.trim() || '注意量纲、边界条件与符号检查。',",
            "    pitfall: document.getElementById('edPitfall').value.trim(),",
            "saveEditorQuestion pitfall default",
        )

    # Export filenames & schemas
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

    # Strip the 2200-line QM physics canvas lab engine and replace with lightweight stubs
    app_js = must_replace_re(
        app_js,
        r"/\* ==================== INTERACTIVE PHYSICS LABS \(RETINA HIDPI · 10 LABS\) ==================== \*/[\s\S]*?(?=/\* ==================== GLOBAL EVENTS, KEYBOARD REVIEW & FORMULA COPY ==================== \*/)",
        "/* ==================== INTERACTIVE LAB STUBS (UNUSED FOR POLITICS) ==================== */\nfunction drawAllLabs() {}\nfunction syncLabLoops() {}\nfunction stopAllLabLoops() {}\n\n",
        "strip QM physics labs",
    )

    # Command palette catalog & actions
    app_js = must_replace_re(
        app_js,
        r"const LAB_CATALOG = \[[\s\S]*?\];",
        "const LAB_CATALOG = [];",
        "clear LAB_CATALOG",
    )
    if is_politics:
        app_js = must_replace(
            app_js,
            """    { group: '快捷操作', tag: '视图', label: '打开公式总表', meta: 'Cheat Sheet', kw: 'cheatsheet 公式 总表 打印', run: () => switchView('cheatsheet') },
    { group: '快捷操作', tag: '视图', label: '打开物理演示实验室（10 章全覆盖）', meta: 'Labs', kw: 'lab 物理 演示 实验', run: () => switchView('lab') },""",
            """    { group: '快捷操作', tag: '视图', label: '打开要点速背总览（全书 10 章要点）', meta: 'Outline', kw: 'cheatsheet 要点 速背 总览 打印', run: () => switchView('cheatsheet') },""",
            "command palette views",
        )
        app_js = must_replace(
            app_js,
            "kw: 'hub home 主页 学科 切换 数字电子技术 数电'",
            "kw: 'hub home 主页 学科 切换 量子力学 数字电子技术 数电'",
            "command palette hub keywords",
        )
        app_js = must_replace(
            app_js,
            "listEl.innerHTML = '<div class=\"cmd-empty\">未找到匹配的章节、题目、物理演示或操作</div>';",
            "listEl.innerHTML = '<div class=\"cmd-empty\">未找到匹配的章节、题目、要点或操作</div>';",
            "command palette empty text",
        )

    # Guard keydown '/' & 's'
    app_js = must_replace(
        app_js,
        "    if (!document.getElementById('view-lab').hidden) switchView('review');",
        "    const _vl = document.getElementById('view-lab');\n    if (_vl && !_vl.hidden) switchView('review');",
        "keydown slash view-lab guard",
    )
    if is_politics:
        app_js = must_replace(
            app_js,
            "  } else if (['a', 's', 'p', 'i', 'e', 'm', 'f'].includes(k)) {",
            "  } else if (['a', 'p', 'i', 'e', 'm', 'f'].includes(k)) {",
            "keydown shortcut keys (no s)",
        )
        app_js = must_replace(
            app_js,
            "    else if (k === 's') togglePanel(id, 'sol', card.querySelector('.disc-sol'));\n",
            "",
            "keydown remove s handler",
        )

    # Per-question AI Tutor chips & system prompt for politics
    if is_politics:
        app_js = must_replace_re(
            app_js,
            r"function buildSmartAskChips\(qId\) \{[\s\S]*?return chips",
            """function buildSmartAskChips(qId) {
  const chips = [
    { label: '提炼考前背诵口诀', prompt: '请把这道题的核心要点浓缩成好记的关键词/口诀，方便考前快速记忆' },
    { label: '梳理答题逻辑框架', prompt: '请用“总—分—总”或“是什么—为什么—怎么做”帮我梳理这道题的答题逻辑层次' },
    { label: '结合现实案例理解', prompt: '请结合一两个当代中国的典型现实案例，帮我直观理解这道题的核心论断' },
  ];
  return chips""",
            "buildSmartAskChips (politics)",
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
            f"""  const sysPrompt =
    '你是一位清晰耐心的《{course_full}》思政课复习助教（类似 Gemini 对话风格）。请紧扣下面这道思考题回答学生的追问。\\n' +
    '要求：\\n' +
    '- 准确权威、条理清晰，先给核心要点或记忆框架，再做精炼阐释，不说空话套话；\\n' +
    '- 帮学生区分关键词与得分点，必要时可给出简短背诵口诀或结合现实案例帮助理解。\\n\\n' +
    '【当前题目上下文】\\n' + qCtx;""",
            "AI tutor system prompt (politics)",
        )

    # Remove QM demo hash hooks & guard view-lab in playSubjectEntrance
    app_js = must_replace_re(
        app_js,
        r"  if \(params\.get\('demoChat'\) === '1'\) \{[\s\S]*?  if \(params\.get\('view'\)\) switchView\(params\.get\('view'\), true\);[\s\S]*?\} else \{",
        "  if (params.get('view')) switchView(params.get('view'), true);\n} else {",
        "strip QM demo hash hooks",
    )
    app_js = must_replace(
        app_js,
        """      const activeView = !document.getElementById('view-review').hidden
        ? document.getElementById('view-review')
        : !document.getElementById('view-cheatsheet').hidden
          ? document.getElementById('view-cheatsheet')
          : document.getElementById('view-lab');""",
        """      const activeView = !document.getElementById('view-review').hidden
        ? document.getElementById('view-review')
        : document.getElementById('view-cheatsheet');""",
        "playSubjectEntrance activeView",
    )

    # 6. Assemble complete page preserving qm.html's exact DOM hierarchy
    filter_pills_html = """      <div class="filter-pills filter-4" id="filterPills">
        <span class="filter-glider" id="filterGlider" aria-hidden="true"></span>
        <button class="f-pill active" data-filter="all" onclick="setFilter('all')">全部</button>
        <button class="f-pill" data-filter="unmastered" onclick="setFilter('unmastered')">未掌握</button>
        <button class="f-pill" data-filter="starred" onclick="setFilter('starred')">收藏</button>
        <button class="f-pill" id="customFilterPill" data-filter="custom" onclick="setFilter('custom')">自建</button>
      </div>"""

    seg_nav_html = """        <div class="seg-nav seg-2 has-glider" role="tablist">
          <span class="seg-glider" aria-hidden="true"></span>
          <button class="seg-tab active" data-view="review" onclick="switchView('review')"><svg class="ico" viewBox="0 0 24 24" fill="none" stroke="currentColor" stroke-width="1.7" stroke-linecap="round" stroke-linejoin="round"><path d="M4 19.5A2.5 2.5 0 0 1 6.5 17H20"/><path d="M6.5 2H20v20H6.5A2.5 2.5 0 0 1 4 19.5v-15A2.5 2.5 0 0 1 6.5 2z"/></svg><span>分章刷题</span></button>
          <button class="seg-tab" data-view="cheatsheet" onclick="switchView('cheatsheet')"><svg class="ico" viewBox="0 0 24 24" fill="none" stroke="currentColor" stroke-width="1.7" stroke-linecap="round" stroke-linejoin="round"><path d="M8 6h13M8 12h13M8 18h13M3 6h.01M3 12h.01M3 18h.01"/></svg><span>要点速背</span></button>
        </div>"""

    review_actions_html = """        <div class="topbar-actions" id="reviewActions">
          <button class="tb-btn" id="quizBtn" onclick="toggleQuizMode()"><svg class="ico" viewBox="0 0 24 24" fill="none" stroke="currentColor" stroke-width="1.7" stroke-linecap="round" stroke-linejoin="round"><path d="M17.94 17.94A10.07 10.07 0 0 1 12 20c-7 0-11-8-11-8a18.45 18.45 0 0 1 5.06-5.94M9.9 4.24A9.12 9.12 0 0 1 12 4c7 0 11 8 11 8a18.5 18.5 0 0 1-2.16 3.19m-6.72-1.07a3 3 0 1 1-4.24-4.24"/><line x1="1" y1="1" x2="23" y2="23"/></svg><span>自测</span></button>
          <button class="tb-btn hide-sm" data-batch="ans" onclick="batchReveal('ans')">参考答案</button>
          <button class="tb-btn hide-sm" data-batch="kp" onclick="batchReveal('kp')">核心要点</button>
        </div>"""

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
        <input id="searchInput" class="search-input" type="text" placeholder="搜索题干、要点或关键词" oninput="onSearchInput()" />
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

{filter_pills_html}
    </div>

    <div class="sb-list" id="sbList">
      <span class="sb-nav-glider" id="sbNavGlider" aria-hidden="true"></span>
      <div class="sb-section-lbl">章节</div>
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
          <svg class="ico" viewBox="0 0 24 24" fill="none" stroke="currentColor" stroke-width="1.75" stroke-linecap="round" stroke-linejoin="round"><circle cx="12" cy="12" r="3"/><path d="M19.4 15a1.65 1.65 0 0 0 .33 1.82l.06.06a2 2 0 1 1-2.83 2.83l-.06-.06a1.65 1.65 0 0 0-1.82-.33 1.65 1.65 0 0 0-1 1.51V21a2 2 0 1 1-4 0v-.09A1.65 1.65 0 0 0 9 19.4a1.65 1.65 0 0 0-1.82.33l-.06.06a2 2 0 1 1-2.83-2.83l.06-.06a1.65 1.65 0 0 0 .33-1.82 1.65 1.65 0 0 0-1.51-1H3a2 2 0 1 1 0-4h.09A1.65 1.65 0 0 0 4.6 9a1.65 1.65 0 0 0-.33-1.82l-.06-.06a2 2 0 1 1 2.83-2.83l.06.06a1.65 1.65 0 0 0 1.82.33H9a1.65 1.65 0 0 0 1-1.51V3a2 2 0 1 1 4 0v.09a1.65 1.65 0 0 0 1 1.51 1.65 1.65 0 0 0 1.82-.33l.06-.06a2 2 0 1 1 2.83 2.83l-.06.06a1.65 1.65 0 0 0-.33 1.82V9c.26.6.85 1 1.51 1H21a2 2 0 1 1 0 4h-.09a1.65 1.65 0 0 0-1.51 1z"/></svg>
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
{seg_nav_html}
      </div>

      <div class="topbar-right">
{review_actions_html}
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
        <span class="focus-ctx-hint">Space 参考答案 · P 核心要点 · N 掌握并下一题 · ←/→ 切题</span>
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
          <h2>要点速背总览</h2>
          <p id="csHeroSub">按章汇总全书 {total_q} 道思考题核心要点骨架 · 点击题号直达原题</p>
        </div>
        <button class="tb-btn" onclick="window.print()"><svg class="ico" viewBox="0 0 24 24" fill="none" stroke="currentColor" stroke-width="1.7" stroke-linecap="round" stroke-linejoin="round"><polyline points="6 9 6 2 18 2 18 9"/><path d="M6 18H4a2 2 0 0 1-2-2v-5a2 2 0 0 1 2-2h16a2 2 0 0 1 2 2v5a2 2 0 0 1-2 2h-2"/><rect x="6" y="14" width="12" height="8"/></svg><span>打印</span></button>
      </div>
      <div id="csEmptyState" class="empty-state">
        <p style="font-size:14.5px;font-weight:600;color:var(--fg);margin:0 0 12px 0;">无匹配章节要点</p>
        <button class="tb-btn active" onclick="resetCheatsheetFilters()">重置筛选</button>
      </div>
      <div class="cs-grid">
{chr(10).join(cs_cards_html)}
      </div>
    </section>
  </div>
</div>

{modals_html}

{app_js}
<script src="../assets/site-music-player.js" defer></script>
</body>
</html>
"""

    out_path.parent.mkdir(parents=True, exist_ok=True)
    out_path.write_text(final_html, encoding="utf-8")
    print(f"BUILT {out_path} ({len(final_html.encode('utf-8')):,} bytes, {len(chapters)} chapters, {total_q} questions) from {qm_path.name}")


def main() -> None:
    if len(sys.argv) < 3:
        print("Usage: build-subject-from-qm.py <data.json> <output.html> [qm_master.html]")
        sys.exit(1)
    data_path = Path(sys.argv[1]).resolve()
    out_path = Path(sys.argv[2]).resolve()
    qm_path = Path(sys.argv[3]).resolve() if len(sys.argv) >= 4 else (out_path.parent / "qm.html")
    build_subject(data_path, out_path, qm_path)


if __name__ == "__main__":
    main()
