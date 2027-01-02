# 课程复习题库生成标准（以 `study/qm.html` 为母版）

> **核心铁律**：[`study/qm.html`](./qm.html)（《量子力学》分章节交互式复习工作台）是本站**唯一官方标准母版**。
> 以后新增任何学科题库，**严禁从零手写 HTML/CSS/JS 壳层**；必须以 `study/qm.html` 为模板通过 [`scripts/build-subject-from-qm.py`](../scripts/build-subject-from-qm.py) 派生生成，仅在允许的个性化槽位（配色微调、视图模块、题卡披露面板、AI 助教提示词、题目数据）上按学科特征定制，确保全站所有题库的 **UI 视觉、交互结构与物理动效 100% 同源一致**。

---

## 1. 不可破坏核心契约（Immutable Core）

以下能力直接继承自 `study/qm.html`，任何新学科页面均不得删改或弱化：

### 1.1 排版、网格与配色体系
- **字体栈**：`"Google Sans", "Noto Sans SC", "PingFang SC", "HarmonyOS Sans SC", "Microsoft YaHei UI", ...` 与 `"JetBrains Mono"`；线上部署统一外链 `../assets/fonts.css`（保持单页轻量 ~200–350 KB），站点图标统一外链 `../assets/favicon.png`。
- **空间与圆角尺度**：严格沿用 `--sp-1..8`（4px / 8px 基准网格）、侧边栏宽度 `--sidebar-w: 312px`、同心圆角 `--radius-xs (9px)` 至 `--radius-xl (26px)`。
- **明暗表面阶梯**：
  - 浅色模式：`--bg: #ffffff`、`--sidebar: #f8f9fa`、`--surface: #ffffff`、`--surface-recessed: #f7f8fa`；
  - 深色模式（护眼纯黑）：`--bg: #000000`、`--sidebar: #111114`、`--surface: #16161a`、`--surface-elevated: #1c1c22`；
  - 全局交互主色维持统一的 `--primary`（浅 `#1a73e8` / 深 `#8ab4f8`），学科个性仅通过 `--bg-grad` 顶部柔和环境光与题卡局部点缀色体现，确保深浅色对比度与家族一致性。
- **字号缩放**：完整支持 `html[data-font-size="sm"|"md"|"lg"|"xl"]`，与题库主页全局同步。
- **移动端题图自适应与全屏看图**：所有题图与配图容器（`.tb-figure`、`.split-fig`、`.q-body img`、`.panel-body img`）统一启用 `max-width: 100%; height: auto; box-sizing: border-box;` 与弹性收缩（`min-width: 0`）。**严禁**在 `<img>` 标签上裸写固定像素 `style="max-width: 440px"`（会覆盖响应式规则并在手机端裁切），必须写为 `style="max-width: min(440px, 100%)"`；同时由母版 `UNIVERSAL RESPONSIVE MEDIA & LIGHTBOX` 自动兜底钳制自建题内联宽度并提供全学科统一的点击查看大图灯箱。

### 1.2 物理弹簧与 GPU 动效系统
- **三条解析阻尼弹簧曲线**（100% 合成器线程）：`--spring-snappy`、`--spring-bouncy`、`--spring-gentle`，辅以 `--ease-emphasized` / `--ease-decel` / `--ease-accel`。
- **全套 GPU 滑块（Gliders）**：
  1. `.seg-nav > .seg-glider`（顶栏视图分段切换）
  2. `#sbNavGlider`（侧边栏章节列表纵向滑动高亮）
  3. `#filterGlider`（筛选药丸组二维平滑滑动）
  4. `#cmdGlider`（`Ctrl+K` 命令面板高亮滑块）
  5. 弹窗内 `.m-tabs` / `#stThemeSeg` / `#stFontSeg` / `#stEffortSeg` 分段滑块
- **面板与折叠动效**：`setPanelOpen()` 基于 WAAPI 的非线性高度 + 位移平滑展开/收起（支持动画中途打断无缝反向）；`<details>`（章节导语、API 配置、AI 思考过程）同步接入平滑高度展开动画。
- **卡片微交互**：`agFocusPulse`（定位高亮）、`agMasterGlow` + `agTickDraw` + `agRingRipple`（标记已掌握庆祝动效）、`agStarSpin`（收藏旋转弹跳）、按钮按压 `scale3d(0.965, 0.965, 1)`。
- **护眼明暗切换**：`runEyeComfortThemeTransition()` 使用 View Transition API 9 点 sRGB 伽马校正余弦交叉溶解（暗→亮 900ms 防刺眼，亮→暗 780ms 影院渐暗），不支持时自动降级为全屏亮度幕布过渡。
- **跨页空间进出场编排**：防白屏首帧引导脚本 + `playSubjectEntrance()` + `navigateBackToHub()`（返回 `./index.html` 时侧边栏左滑、工作区微缩淡出完成后再跳转）+ `warmOverlayCaches()` 闲时预热弹窗，消除首次弹窗掉帧。

### 1.3 统一交互壳层与 6 大内置能力
- **左侧固定侧边栏（312px）**：
  1. 顶部：课程简称 + `< 主页` 返航按钮；
  2. 搜索框：实时关键词过滤 + 右侧 `Ctrl K` 命令面板入口按钮；
  3. 进度条：点击呼出 **复习总览弹窗（`G`）**（含掌握率动画、收藏/自建/AI 对话统计、各章进度条与「优先攻克」一键跳转）；
  4. 筛选药丸组：按学科启用必要维度（`全部`、`未掌握`、`收藏`、`自建`，理工科可按需保留 `教材` / `选做`）；
  5. 章节导航：每行自带 `--ch-frac` 细进度底纹、完成对勾与 `+N` 自建角标；
  6. **底部统一「设置」按钮（`.sb-footer > .sb-settings-btn`）**：收纳明暗模式（系统/浅色/深色）、字体大小（偏小/标准/偏大/特大）与跨学科共享 AI 接口设置。**禁止把明暗切换条直接堆放到顶栏**。
- **顶部导航栏（`.topbar`）**：
  - 顶部细线阅读进度条 `.read-prog-bar`；
  - 左侧分段视图切换 `.seg-nav.has-glider`；
  - 右侧动作区：`自测`（开启 `.quiz-focus-bar` 计时器、待攻克统计、单题专注模式与移动端左右滑动切题）+ 学科对应批量展开按钮 + 主按钮 `+ 加题`。
- **公共能力全覆盖**：
  - `Ctrl+K` / `Cmd+K` 全局命令面板
  - `G` 复习总览统计弹窗
  - `,` 统一设置弹窗（与 `study/index.html` 共享配置）
  - `?` 键盘快捷键说明面板
  - `+ 加题`（AI 识别拆题 + 手动编辑实时预览 + JSON/离线 HTML 导入导出）
  - 每题内置 Gemini 风格 `问 AI` 流式对话私教（带针对本学科定制的快捷追问标签）
  - 自定义确认框 `agConfirm()`（禁止使用原生丑陋 `window.confirm()`）

---

## 2. 学科分类与个性化定制矩阵（Archetypes）

在严格继承第 1 节母版的基础上，按课程性质分为三类，只调整对应业务槽位：

| 维度 | A 类 · 理工推导型（`stem-physics`，如量子力学、数电、热力学与统计物理） | B 类 · 思政 / 文科背诵型（`politics`，如习思想概论、马原） | C 类 · 混合实验型（`stem-code`，如数字图像处理） |
|---|---|---|---|
| **顶栏分段视图 (`--seg-n`)** | 3 栏：`分章刷题` · `公式总表` · `物理演示` | 2 栏：`分章刷题` · `要点速背`（须同时设置 `.seg-nav.seg-2` 的 `grid-template-columns: repeat(2, 1fr)` 与 `--seg-n: 2`） | 3 栏：`分章刷题` · `考点与公式` · `MATLAB 示例库`（含语法对照卡 + 实跑对比图） |
| **章节导语区 (`details.ch-thought`)** | 本章核心公式（标签 + KaTeX 列表） | 本章核心命题（可点击筛题的命题标签） | 本章核心公式 + 中文主题示例直达标签（默认折叠防冗长） |
| **题卡披露面板 (`ACTIVE_PANELS`)** | `答案 (ans)` · `详解 (sol)` · `知识点 (kp)` · `公式 (fml)` · `问 AI` · `[演示]` | `参考答案 (ans)` · `核心要点 (kp)` · `问 AI`（**不设详解与公式面板**） | `答案 (ans)` · `解析 (sol)` · `知识点 (kp)` · 可选 `MATLAB 代码 (code)`（仅知识点直接匹配时出现）· `问 AI` |
| **顶栏批量按钮** | `自测` · `答案` · `详解` · `知识点` · `+ 加题` | `自测` · `参考答案` · `核心要点` · `+ 加题` | `自测` · `答案` · `解析` · `知识点` · `代码` · `+ 加题` |
| **筛选药丸** | 6 枚（3×2：全部/未掌握/收藏/教材/选做/自建）或 8 枚（`.filter-pills.filter-4` 4×2：全部/未掌握/收藏/自建 + 选择题/填空题/简述题/推导证明） | 4 枚（`.filter-pills.filter-4` 4×1 单行网格）：全部 / 未掌握 / 收藏 / 自建 | 9 枚（3×3 网格）：全部 / 未掌握 / 收藏 / 选择题 / 填空题 / 判断题 / 简答题 / 计算题 / 自建 |
| **KaTeX 数学引擎** | 启用（离线嵌入或共享外链 `../assets/katex-bundle.min.js`，渲染后自动回写 `data-tex` 支持点击复制） | 关闭（`typesetMathIn` 静默空操作，极速轻量） | 启用共享离线包（`../assets/katex.min.css` + `../assets/katex-bundle.min.js`，零外网依赖） |
| **总览第二视图 (`#view-cheatsheet`)** | 公式总表（5 档滑块筛选 + 点击公式复制 LaTeX + 题号↔公式双向联动 + 深浅色矢量示意图） | 要点速背总览（按章列出全书题干与编号要点骨架 + 一键复制本章要点 + 点击题号直达原题 + 打印） | 考点与公式速查表（`全部` / `必背公式` / `概念辨析` / `MATLAB 避坑` 滑块筛选 + 跳转刷题/代码） |
| **派生构建模块** | `scripts/stem_physics_mode.py`（`archetype: "stem-physics"`） | `scripts/build-subject-from-qm.py`（`archetype: "politics"`） | `scripts/stem_code_mode.py`（`archetype: "stem-code"`） |
| **AI 助教与加题提示词** | 严谨推导、检验量纲与边界条件 | 紧扣教材规范表述，提炼得分要点与背诵口诀，不做冗余展开 | 结合教材公式与已学 MATLAB 函数/避坑点逐行讲透 |

---

## 3. 数据规范与构建流水线

### 3.1 学科数据 JSON（存放于 `study/data/<slug>.json`）
每门由母版生成的学科应保留一份结构化 JSON 数据源，便于后续追加章节或一键跟随 `qm.html` 母版升级：

```json
{
  "slug": "xjp",
  "archetype": "politics",
  "pageTitle": "习近平新时代中国特色社会主义思想概论 · 分章节交互式复习工作台",
  "brandTitle": "习思想概论",
  "courseFullName": "习近平新时代中国特色社会主义思想概论",
  "courseDesc": "十章核心思考题 · 教材参考答案汇总",
  "theme": "rose",
  "accentLightBgGrad": "radial-gradient(60% 260px at 50% 0%, rgba(225, 29, 72, 0.055), rgba(244, 63, 94, 0.028) 45%, transparent 100%), #ffffff",
  "storeKey": "xjp_review_state_v1",
  "customQKey": "xjp_custom_questions_v1",
  "customDelKey": "xjp_custom_deleted_v1",
  "aiChatKey": "xjp_ai_chats_v1",
  "fontPreviewSample": "新时代 · 坚持以人民为中心",
  "chapters": [
    { "ch": 1, "title": "新时代坚持和发展中国特色社会主义", "short": "新时代中国特色社会主义" }
  ],
  "questions": [
    {
      "id": "xjp-c01-q01",
      "ch": 1,
      "num": "1.1",
      "type": "思考题",
      "stem": "如何理解中国特色社会主义是党和人民取得的根本成就？",
      "pointCount": 3,
      "blocks": [
        { "type": "lead", "body": "..." },
        { "type": "point", "label": "（1）", "head": "...", "body": "..." },
        { "type": "subpoint", "label": "①", "head": "...", "body": "..." }
      ]
    }
  ]
}
```

### 3.2 一键生成命令
```powershell
uv run python "D:\opencode output\项目\233wr-site\scripts\build-subject-from-qm.py" "D:\opencode output\项目\233wr-site\study\data\<slug>.json" "D:\opencode output\项目\233wr-site\study\<slug>.html"
```

---

## 4. 全站存储与路由集成清单

新增一门学科后，必须同步完成以下 4 处对接：

1. **`localStorage` 键名契约**：
   - 学科独立键：`<slug>_review_state_v1`、`<slug>_review_state_v1:pos`（学科上次停留的视图/章节/筛选/专注题/精确滚动锚点，由母版 `LAST POSITION RESUME ENGINE` 自动维护）、`CUSTOM_Q_KEY = '<slug>_custom_questions_v1'`、`CUSTOM_DEL_KEY = '<slug>_custom_deleted_v1'`、`AI_CHAT_KEY = '<slug>_ai_chats_v1'`；
   - **全站共享键（绝对不可改名）**：
     - `DS_CFG_KEY = 'qm_deepseek_cfg_v1'`（一次填 Key，全学科通用）
     - `HUB_THEME_KEY = 'hub_theme_mode_v1'`（跨页主题同步）
     - `HUB_FONT_KEY = 'hub_font_size_v1'`（跨页字号同步）
     - `HUB_NAV_TRANSITION_KEY = 'hub_nav_transition_v1'`（跨页空间转场）
     - `HUB_LAST_LOC_KEY = 'hub_last_study_loc_v1'`（记录上次停留在题库哪门学科及摘要；直接退出再进入 `study/index.html` 时无缝自动回到上次页面，主动点击 `< 主页` 或浏览器后退时置 `active: false` 停留在学科列表并展示「继续上次位置」提示条）
     - `HUB_RESUME_PREF_KEY = 'hub_resume_last_pos_v1'`（统一设置弹窗「记住上次位置」开关，默认开启）
2. **全局悬浮音乐播放器**：页面 `</body>` 前必须挂载 `<script src="../assets/site-music-player.js" defer></script>`。
3. **题库主页登记与卡片 UI 统一规范**（[`study/index.html`](./index.html)）：
   - 在 `BUILT_IN_SUBJECTS` 数组中追加课程对象（`id`、`code`、`name`、`subtitle`、`href`、`chapters`、`baseQuestions`、`storeKey`、`customQKey`、`tags`、`cover`、`theme`）。
   - **有无封面卡片视觉同构铁律**：无论学科是否配置封面图（`.has-cover` 或 `:not(.has-cover)`），所有学科卡片顶部的**序号徽章（`.subj-code`）**与**「进入复习 →」按钮（`.subj-enter`）**必须完全统一：
     - `.subj-enter` 一律采用带 `1px` 描边、柔和底色与毛玻璃质感的 `--radius-pill` 胶囊按钮形态，悬停时统一向右平滑位移 `3px` 并点亮当前学科主题色底纹与边框，**严禁无封面卡片退化为无框纯文字**；
     - `.subj-code` 一律带 `1px` 主题色描边（浅色模式下使用主题色文字，深色模式下使用同色系高亮柔白文字 `--tc-code-fg`），与有封面卡片视觉重量 100% 对齐。
4. **个人主页同步**（[`home.html`](../home.html) & [`tools.config.js`](../tools.config.js)）：
   - `home.html` 的 `readStudyHubMetrics()` 中累加新学科 `readSubjectMetrics(...)`；
   - `tools.config.js` 的 `study-hub.subtitle` 更新纳入新学科简称。

---

## 5. 上线验收标准（Definition of Done）

每次新增或更新学科题库上线前，须全部通过以下校验：
1. **静态校验**：所有内联 `<script>` 通过 Node `vm.Script` 语法校验，所有 `<style>` 花括号闭合平衡。
2. **母版一致性质检（浏览器实测）**：
   - 0 控制台报错、0 失败网络请求；
   - 顶栏 `.seg-nav` 滑块、侧边栏章节滑块、筛选药丸滑块均平滑滑动；
   - 点击侧边栏底部「设置」弹窗可平滑切换深浅色与 4 档字号；
   - 点击题卡披露按钮（`参考答案` / `核心要点` / `问 AI`）非线性展开流畅，无跳变；
   - 自测模式计时、单题专注模式、「掌握并下一题」正常推进；
   - `Ctrl+K` 命令面板、`G` 复习总览、`?` 快捷键面板、`+ 加题` 弹窗正常开关；
   - 标记掌握后点击 `< 主页` 空间退场返回 `study/index.html`，再返回首页 `home.html`，三处掌握进度完全一致。
