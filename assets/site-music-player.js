/**
 * 233wr Global Right-Edge Magnetic Vinyl Mini Player (Level 1 / 2 / 3 Cross-Page Module)
 *
 * - Zero external dependencies; self-injects isolated .smp-* CSS matching site dark/light themes.
 * - Plan C hardened whitelist proxy (SITE_MUSIC_PLAYER.proxyBaseUrl) + automatic public stream fallback.
 * - Persists track, timestamp, mode, and playback state across Level 1/2/3 page navigations via sessionStorage.
 * - Zero hidden backdrop-filter passes & zero mobile backdrop-filter (120fps flicker-free GPU pipeline).
 */
(function () {
  if (window.__SITE_MUSIC_PLAYER_BOOTED) return;
  window.__SITE_MUSIC_PLAYER_BOOTED = true;

  // Inside the Persistent App Shell iframe: NEVER mount a duplicate player/audio — bridge cleanly to the single top-level Shell player!
  try {
    if (window.self !== window.top && window.top && window.top.__SITE_SHELL) {
      Object.defineProperty(window, 'SITE_EDGE_PLAYER', {
        configurable: true,
        get() { return window.top.SITE_EDGE_PLAYER || null; },
      });
      return;
    }
  } catch (e) {}

  const PROMPT_KEY = 'site_music_prompt_v1';
  const STATE_KEY = 'site_music_state_v1';
  const VOL_KEY = 'site_music_vol_v1';
  const REDUCED_MQ = window.matchMedia ? window.matchMedia('(prefers-reduced-motion: reduce)') : null;

  /* Derive site root URL from this script's own src so ./ and ../ work at any nesting depth */
  function detectSiteRoot() {
    let scriptEl = document.currentScript;
    if (!scriptEl) {
      const scripts = document.querySelectorAll('script[src*="site-music-player.js"]');
      scriptEl = scripts[scripts.length - 1] || null;
    }
    if (scriptEl && scriptEl.src) {
      try {
        const u = new URL(scriptEl.src, window.location.href);
        return new URL('../', u).href;
      } catch (e) {}
    }
    return new URL('./', window.location.href).href;
  }

  const SITE_ROOT = detectSiteRoot();
  const IS_SHELL = Boolean(window.__SITE_SHELL);
  const IS_HOME = IS_SHELL || (!!document.getElementById('splitStage') && !!document.getElementById('bgPhotoStage'));
  const IS_MUSIC_PAGE = !IS_SHELL && /\/music\/(?:index\.html)?$/i.test(window.location.pathname);

  function loadScriptOnce(url) {
    return new Promise((resolve) => {
      const s = document.createElement('script');
      s.src = url;
      s.async = false;
      s.onload = () => resolve(true);
      s.onerror = () => resolve(false);
      document.head.appendChild(s);
    });
  }

  function escapeHtml(s) {
    return String(s == null ? '' : s)
      .replace(/&/g, '&amp;').replace(/</g, '&lt;').replace(/>/g, '&gt;').replace(/"/g, '&quot;').replace(/'/g, '&#39;');
  }

  function clamp01(v) { return v <= 0 ? 0 : v >= 1 ? 1 : v; }

  function fmtTime(sec) {
    if (!Number.isFinite(sec) || sec < 0) return '0:00';
    const s = Math.floor(sec);
    return Math.floor(s / 60) + ':' + String(s % 60).padStart(2, '0');
  }

  function notifyToast(msg) {
    if (typeof window.showToast === 'function') {
      try { window.showToast(msg); return; } catch (e) {}
    }
    let toast = document.getElementById('smpToast');
    if (!toast) {
      toast = document.createElement('div');
      toast.id = 'smpToast';
      toast.className = 'smp-toast';
      toast.setAttribute('role', 'status');
      toast.setAttribute('aria-live', 'polite');
      document.body.appendChild(toast);
    }
    toast.textContent = msg;
    toast.classList.add('is-show');
    clearTimeout(toast._t);
    toast._t = setTimeout(() => toast.classList.remove('is-show'), 2500);
  }

  function injectStyles() {
    if (document.getElementById('smpStyles')) return;
    const zBase = IS_HOME ? 44 : 92;
    const zPrompt = IS_HOME ? 48 : 94;
    const style = document.createElement('style');
    style.id = 'smpStyles';
    style.textContent = `
      .smp-root {
        --smp-fg: #18181b;
        --smp-fg2: #52525b;
        --smp-muted: #71717a;
        --smp-border: rgba(24, 24, 27, 0.12);
        --smp-border-strong: rgba(24, 24, 27, 0.18);
        --smp-hover: rgba(24, 24, 27, 0.065);
        --smp-ear-bg: rgba(255, 255, 255, 0.86);
        --smp-card-bg: rgba(255, 255, 255, 0.92);
        --smp-shadow: 0 18px 46px rgba(15, 23, 42, 0.16);
        --smp-badge-bg: rgba(244, 63, 94, 0.12);
        --smp-badge-bd: rgba(244, 63, 94, 0.28);
        --smp-badge-fg: #e11d48;
        --smp-font: "Inter", "Noto Sans SC", -apple-system, BlinkMacSystemFont, "Segoe UI", sans-serif;
        --smp-mono: "JetBrains Mono", ui-monospace, SFMono-Regular, Consolas, monospace;
        position: fixed;
        right: 0;
        bottom: ${IS_HOME ? '74px' : '28px'};
        z-index: ${zBase};
        display: flex;
        align-items: flex-end;
        justify-content: flex-end;
        pointer-events: none;
        font-family: var(--smp-font);
        transition: opacity 260ms cubic-bezier(0.16, 1, 0.3, 1), bottom 340ms cubic-bezier(0.22, 1.12, 0.36, 1);
      }
      .smp-root.is-subpage { bottom: 28px; }
      .smp-root.is-modal-hidden {
        opacity: 0 !important;
        pointer-events: none !important;
      }
      .smp-root.is-modal-hidden * { pointer-events: none !important; }
      @media (prefers-color-scheme: dark) {
        :root:not([data-theme="light"]) .smp-root,
        :root:not([data-theme="light"]) .smp-prompt,
        :root:not([data-theme="light"]) .smp-toast {
          --smp-fg: #f4f5f8;
          --smp-fg2: #c4c8d4;
          --smp-muted: #9398a8;
          --smp-border: rgba(255, 255, 255, 0.12);
          --smp-border-strong: rgba(255, 255, 255, 0.18);
          --smp-hover: rgba(255, 255, 255, 0.09);
          --smp-ear-bg: rgba(18, 19, 27, 0.84);
          --smp-card-bg: rgba(18, 19, 27, 0.90);
          --smp-shadow: 0 22px 56px rgba(0, 0, 0, 0.56);
          --smp-badge-bg: rgba(244, 63, 94, 0.18);
          --smp-badge-bd: rgba(253, 164, 175, 0.34);
          --smp-badge-fg: #fda4af;
        }
      }
      [data-theme="dark"] .smp-root,
      [data-theme="dark"] .smp-prompt,
      [data-theme="dark"] .smp-toast {
        --smp-fg: #f4f5f8;
        --smp-fg2: #c4c8d4;
        --smp-muted: #9398a8;
        --smp-border: rgba(255, 255, 255, 0.12);
        --smp-border-strong: rgba(255, 255, 255, 0.18);
        --smp-hover: rgba(255, 255, 255, 0.09);
        --smp-ear-bg: rgba(18, 19, 27, 0.84);
        --smp-card-bg: rgba(18, 19, 27, 0.90);
        --smp-shadow: 0 22px 56px rgba(0, 0, 0, 0.56);
        --smp-badge-bg: rgba(244, 63, 94, 0.18);
        --smp-badge-bd: rgba(253, 164, 175, 0.34);
        --smp-badge-fg: #fda4af;
      }
      .smp-root *, .smp-prompt * { box-sizing: border-box; }
      .smp-root [hidden] { display: none !important; }
      .smp-root button { font-family: inherit; cursor: pointer; }
      .smp-root.is-showcase:not(.is-open) { opacity: 0.44; }
      .smp-root.is-showcase:not(.is-open):hover { opacity: 0.96; }

      .smp-ear {
        pointer-events: auto;
        position: relative;
        display: inline-flex;
        align-items: center;
        gap: 8px;
        height: 50px;
        padding: 0 11px 0 9px;
        border-radius: 25px 0 0 25px;
        border: 1px solid var(--smp-border-strong);
        border-right: none;
        background: var(--smp-ear-bg);
        color: var(--smp-fg);
        box-shadow: -6px 8px 26px rgba(0, 0, 0, 0.18);
        transform: translate3d(0, 0, 0);
        transition: transform 360ms cubic-bezier(0.22, 1.12, 0.36, 1), border-color 180ms ease, box-shadow 200ms ease, opacity 180ms ease;
      }
      .smp-ear:hover {
        transform: translate3d(-4px, 0, 0);
        border-color: rgba(244, 63, 94, 0.48);
        box-shadow: -8px 10px 30px rgba(244, 63, 94, 0.22);
      }
      .smp-root.is-open .smp-ear {
        opacity: 0;
        pointer-events: none;
        transform: translate3d(24px, 0, 0);
      }
      .smp-ear-resume {
        font-size: 11px;
        font-weight: 700;
        color: #fff;
        background: linear-gradient(135deg, #f43f5e, #e11d48);
        padding: 2px 7px;
        border-radius: 999px;
        white-space: nowrap;
        box-shadow: 0 3px 10px rgba(244, 63, 94, 0.36);
      }
      .smp-ear-disc {
        position: relative;
        width: 34px;
        height: 34px;
        border-radius: 50%;
        padding: 3px;
        background: radial-gradient(circle at 50% 50%, #1c1d26 0 22%, #0a0a0f 23% 100%);
        box-shadow: 0 0 0 1px rgba(255, 255, 255, 0.16), 0 4px 12px rgba(0, 0, 0, 0.34);
        flex-shrink: 0;
      }
      .smp-root.is-playing .smp-ear-disc {
        animation: smpSpin 11s linear infinite;
      }
      .smp-ear-disc img {
        width: 100%;
        height: 100%;
        border-radius: 50%;
        object-fit: cover;
        display: block;
      }
      .smp-ear-disc::after {
        content: "";
        position: absolute;
        left: 50%;
        top: 50%;
        width: 7px;
        height: 7px;
        transform: translate(-50%, -50%);
        border-radius: 50%;
        background: #f43f5e;
        box-shadow: 0 0 0 2px rgba(10, 10, 15, 0.85);
      }
      @keyframes smpSpin {
        from { transform: rotate(0deg); }
        to { transform: rotate(360deg); }
      }
      @keyframes smpLoadSpin {
        to { transform: rotate(360deg); }
      }
      .smp-eq {
        display: inline-flex;
        align-items: flex-end;
        gap: 2px;
        height: 12px;
      }
      .smp-eq i {
        display: block;
        width: 2.5px;
        height: 4px;
        border-radius: 2px;
        background: linear-gradient(180deg, #fb7185, #f43f5e);
      }
      .smp-eq i:nth-child(2) { height: 7px; }
      .smp-eq i:nth-child(3) { height: 5px; }
      .smp-root.is-playing .smp-eq i:nth-child(1) { animation: smpEq 0.78s ease-in-out infinite alternate; }
      .smp-root.is-playing .smp-eq i:nth-child(2) { animation: smpEq 0.62s ease-in-out 0.18s infinite alternate; }
      .smp-root.is-playing .smp-eq i:nth-child(3) { animation: smpEq 0.86s ease-in-out 0.32s infinite alternate; }
      @keyframes smpEq {
        0% { height: 3px; }
        100% { height: 12px; }
      }

      /* Collapsed panel uses visibility:hidden + ZERO backdrop-filter so idle scroll allocates ZERO extra GPU passes! */
      .smp-card {
        position: absolute;
        right: 16px;
        bottom: 0;
        width: 324px;
        border-radius: 22px;
        border: 1px solid var(--smp-border-strong);
        background: var(--smp-card-bg);
        color: var(--smp-fg);
        box-shadow: var(--smp-shadow);
        padding: 14px 15px 14px;
        opacity: 0;
        visibility: hidden;
        pointer-events: none;
        transform: translate3d(34px, 6px, 0) scale(0.95);
        transform-origin: right bottom;
        transition: transform 380ms cubic-bezier(0.22, 1.12, 0.36, 1), opacity 200ms ease, visibility 0s linear 220ms;
      }
      .smp-root.is-open .smp-card {
        opacity: 1;
        visibility: visible;
        pointer-events: auto;
        transform: translate3d(0, 0, 0) scale(1);
        backdrop-filter: blur(20px) saturate(1.18);
        -webkit-backdrop-filter: blur(20px) saturate(1.18);
        transition: transform 380ms cubic-bezier(0.22, 1.12, 0.36, 1), opacity 200ms ease, visibility 0s linear 0s;
      }

      .smp-head {
        display: flex;
        align-items: center;
        justify-content: space-between;
        gap: 8px;
        margin-bottom: 11px;
      }
      .smp-head-l {
        display: inline-flex;
        align-items: center;
        gap: 6px;
        min-width: 0;
      }
      .smp-dot {
        width: 7px;
        height: 7px;
        border-radius: 50%;
        background: #f43f5e;
        box-shadow: 0 0 8px rgba(244, 63, 94, 0.72);
        flex-shrink: 0;
      }
      .smp-brand {
        font-size: 11.5px;
        font-weight: 600;
        color: var(--smp-fg2);
        white-space: nowrap;
      }
      .smp-badge {
        font-family: var(--smp-mono);
        font-size: 10px;
        font-weight: 600;
        padding: 2px 6px;
        border-radius: 999px;
        background: var(--smp-badge-bg);
        border: 1px solid var(--smp-badge-bd);
        color: var(--smp-badge-fg);
        white-space: nowrap;
      }
      .smp-head-r {
        display: inline-flex;
        align-items: center;
        gap: 4px;
      }
      .smp-icon-btn {
        width: 28px;
        height: 28px;
        border-radius: 50%;
        border: 1px solid transparent;
        background: transparent;
        color: var(--smp-fg2);
        display: inline-flex;
        align-items: center;
        justify-content: center;
        text-decoration: none;
        padding: 0;
        transition: background-color 150ms ease, color 150ms ease, transform 240ms ease;
      }
      .smp-icon-btn:hover { background: var(--smp-hover); color: var(--smp-fg); }
      .smp-icon-btn.is-active { color: #f43f5e; background: rgba(244, 63, 94, 0.12); }
      .smp-icon-btn svg { width: 14px; height: 14px; display: block; }

      .smp-now {
        display: flex;
        align-items: center;
        gap: 12px;
        margin-bottom: 12px;
      }
      .smp-cover-wrap {
        position: relative;
        width: 54px;
        height: 54px;
        flex-shrink: 0;
      }
      .smp-cover-disc {
        width: 54px;
        height: 54px;
        border-radius: 50%;
        padding: 5px;
        background: repeating-radial-gradient(circle at 50% 50%, #1c1d25 0 2px, #0a0b10 2px 4px);
        box-shadow: 0 6px 18px rgba(0, 0, 0, 0.34), 0 0 0 1px rgba(255, 255, 255, 0.14);
      }
      .smp-root.is-open.is-playing .smp-cover-disc {
        animation: smpSpin 14s linear infinite;
      }
      .smp-cover-disc img {
        width: 100%;
        height: 100%;
        border-radius: 50%;
        object-fit: cover;
        display: block;
      }
      .smp-cover-wrap::after {
        content: "";
        position: absolute;
        left: 50%;
        top: 50%;
        width: 10px;
        height: 10px;
        transform: translate(-50%, -50%);
        border-radius: 50%;
        background: linear-gradient(135deg, #fb7185, #e11d48);
        box-shadow: 0 0 0 2.5px rgba(10, 11, 16, 0.9);
        pointer-events: none;
      }
      .smp-meta { min-width: 0; flex: 1; }
      .smp-title {
        margin: 0 0 2px;
        font-size: 14.5px;
        font-weight: 700;
        color: var(--smp-fg);
        white-space: nowrap;
        overflow: hidden;
        text-overflow: ellipsis;
        line-height: 1.3;
      }
      .smp-artist {
        margin: 0;
        font-size: 12px;
        color: var(--smp-fg2);
        white-space: nowrap;
        overflow: hidden;
        text-overflow: ellipsis;
        line-height: 1.35;
      }

      .smp-progress { margin-bottom: 10px; }
      .smp-bar {
        position: relative;
        height: 16px;
        display: flex;
        align-items: center;
        cursor: pointer;
        touch-action: none;
      }
      .smp-bar-track {
        position: relative;
        width: 100%;
        height: 4px;
        border-radius: 99px;
        background: rgba(128, 134, 152, 0.24);
        overflow: hidden;
      }
      .smp-bar-fill {
        width: 0%;
        height: 100%;
        border-radius: inherit;
        background: linear-gradient(90deg, #f43f5e, #fb7185);
        box-shadow: 0 0 10px rgba(244, 63, 94, 0.45);
      }
      .smp-times {
        display: flex;
        justify-content: space-between;
        font-family: var(--smp-mono);
        font-size: 10.5px;
        color: var(--smp-muted);
        font-variant-numeric: tabular-nums;
        margin-top: 2px;
      }

      .smp-controls {
        display: flex;
        align-items: center;
        justify-content: space-between;
        gap: 6px;
      }
      .smp-ctrl-group {
        display: inline-flex;
        align-items: center;
        gap: 4px;
      }
      .smp-play-btn {
        width: 38px;
        height: 38px;
        border-radius: 50%;
        border: none;
        background: linear-gradient(135deg, #f43f5e, #e11d48);
        color: #ffffff;
        display: inline-flex;
        align-items: center;
        justify-content: center;
        padding: 0;
        box-shadow: 0 6px 18px rgba(244, 63, 94, 0.36);
        transition: transform 240ms cubic-bezier(0.22, 1.12, 0.36, 1), box-shadow 180ms ease;
      }
      .smp-play-btn:hover { transform: scale(1.06); box-shadow: 0 8px 22px rgba(244, 63, 94, 0.48); }
      .smp-play-btn:active { transform: scale(0.94); }
      .smp-play-btn svg { width: 16px; height: 16px; display: block; }
      .smp-play-btn.is-loading svg { animation: smpLoadSpin 720ms linear infinite; }

      .smp-vol-wrap { display: inline-flex; align-items: center; gap: 4px; }
      .smp-vol { width: 54px; accent-color: #f43f5e; cursor: pointer; height: 4px; }

      .smp-playlist {
        margin-top: 10px;
        padding-top: 8px;
        border-top: 1px solid var(--smp-border);
        max-height: 196px;
        overflow-y: auto;
        overscroll-behavior: contain;
        display: flex;
        flex-direction: column;
        gap: 3px;
      }
      .smp-row {
        width: 100%;
        border: none;
        background: transparent;
        border-radius: 11px;
        padding: 6px 8px;
        display: flex;
        align-items: center;
        gap: 9px;
        text-align: left;
        color: var(--smp-fg);
        transition: background-color 140ms ease;
      }
      .smp-row:hover { background: var(--smp-hover); }
      .smp-row.active { background: rgba(244, 63, 94, 0.12); color: var(--smp-badge-fg); }
      .smp-row-idx {
        font-family: var(--smp-mono);
        font-size: 10.5px;
        color: var(--smp-muted);
        width: 18px;
        text-align: center;
        flex-shrink: 0;
      }
      .smp-row.active .smp-row-idx { color: #f43f5e; font-weight: 700; }
      .smp-row-cover {
        width: 28px;
        height: 28px;
        border-radius: 6px;
        object-fit: cover;
        flex-shrink: 0;
        background: rgba(128, 134, 152, 0.18);
      }
      .smp-row-info { min-width: 0; flex: 1; }
      .smp-row-name {
        display: block;
        font-size: 12.5px;
        font-weight: 600;
        white-space: nowrap;
        overflow: hidden;
        text-overflow: ellipsis;
        line-height: 1.25;
      }
      .smp-row-art {
        display: block;
        font-size: 11px;
        color: var(--smp-muted);
        white-space: nowrap;
        overflow: hidden;
        text-overflow: ellipsis;
      }
      .smp-row-dur {
        font-family: var(--smp-mono);
        font-size: 10.5px;
        color: var(--smp-muted);
        flex-shrink: 0;
      }

      /* First-visit gentle consent card (zero backdrop-filter while hidden!) */
      .smp-prompt {
        --smp-fg: #18181b;
        --smp-fg2: #52525b;
        --smp-border: rgba(24, 24, 27, 0.12);
        --smp-border-strong: rgba(24, 24, 27, 0.18);
        --smp-hover: rgba(24, 24, 27, 0.065);
        --smp-card-bg: rgba(255, 255, 255, 0.92);
        --smp-shadow: 0 14px 36px rgba(15, 23, 42, 0.16);
        position: fixed;
        left: clamp(24px, 4.6vw, 88px);
        bottom: 20px;
        z-index: ${zPrompt};
        max-width: 368px;
        display: flex;
        align-items: center;
        gap: 11px;
        padding: 9px 11px 9px 10px;
        border-radius: 18px;
        border: 1px solid var(--smp-border-strong);
        background: var(--smp-card-bg);
        color: var(--smp-fg);
        font-family: "Inter", "Noto Sans SC", -apple-system, BlinkMacSystemFont, "Segoe UI", sans-serif;
        box-shadow: var(--smp-shadow);
        opacity: 0;
        visibility: hidden;
        pointer-events: none;
        transform: translate3d(0, 14px, 0) scale(0.96);
        transition: transform 380ms cubic-bezier(0.22, 1.12, 0.36, 1), opacity 220ms ease, visibility 0s linear 240ms;
      }
      .smp-prompt.is-visible {
        opacity: 1;
        visibility: visible;
        pointer-events: auto;
        transform: translate3d(0, 0, 0) scale(1);
        backdrop-filter: blur(18px);
        -webkit-backdrop-filter: blur(18px);
        transition: transform 380ms cubic-bezier(0.22, 1.12, 0.36, 1), opacity 220ms ease, visibility 0s linear 0s;
      }
      .smp-mp-cover {
        width: 36px;
        height: 36px;
        border-radius: 10px;
        object-fit: cover;
        flex-shrink: 0;
        box-shadow: 0 4px 12px rgba(0, 0, 0, 0.24);
      }
      .smp-mp-text { min-width: 0; flex: 1; }
      .smp-mp-q { margin: 0; font-size: 12.5px; font-weight: 700; color: var(--smp-fg); line-height: 1.3; }
      .smp-mp-sub {
        margin: 1px 0 0;
        font-size: 11px;
        color: var(--smp-fg2);
        white-space: nowrap;
        overflow: hidden;
        text-overflow: ellipsis;
      }
      .smp-mp-actions { display: inline-flex; align-items: center; gap: 6px; flex-shrink: 0; }
      .smp-mp-btn {
        height: 30px;
        padding: 0 11px;
        border-radius: 999px;
        font-size: 12px;
        font-weight: 600;
        border: 1px solid var(--smp-border);
        background: transparent;
        color: var(--smp-fg2);
        white-space: nowrap;
        cursor: pointer;
        font-family: inherit;
        transition: background-color 150ms ease, color 150ms ease, transform 220ms ease;
      }
      .smp-mp-btn:hover { background: var(--smp-hover); color: var(--smp-fg); }
      .smp-mp-ok {
        border-color: transparent;
        background: linear-gradient(135deg, #f43f5e, #e11d48);
        color: #ffffff;
        box-shadow: 0 4px 14px rgba(244, 63, 94, 0.34);
      }
      .smp-mp-ok:hover { background: linear-gradient(135deg, #fb7185, #f43f5e); color: #ffffff; transform: translateY(-1px); }

      .smp-toast {
        --smp-fg: #18181b;
        --smp-border-strong: rgba(24, 24, 27, 0.16);
        --smp-card-bg: #ffffff;
        position: fixed;
        left: 50%;
        bottom: 28px;
        z-index: 120;
        transform: translate3d(-50%, 16px, 0) scale(0.96);
        opacity: 0;
        pointer-events: none;
        padding: 10px 18px;
        border-radius: 999px;
        background: var(--smp-card-bg);
        border: 1px solid var(--smp-border-strong);
        color: var(--smp-fg);
        font-family: "Inter", "Noto Sans SC", -apple-system, BlinkMacSystemFont, "Segoe UI", sans-serif;
        font-size: 13px;
        font-weight: 500;
        box-shadow: 0 12px 32px rgba(0, 0, 0, 0.24);
        transition: transform 320ms cubic-bezier(0.22, 1.12, 0.36, 1), opacity 180ms ease;
        white-space: nowrap;
      }
      .smp-toast.is-show { opacity: 1; transform: translate3d(-50%, 0, 0) scale(1); }

      /* Mobile & coarse touch fast path: zero backdrop-filter, crisp opaque panels (zero bleed-through!) */
      @media (max-width: 640px), (pointer: coarse) {
        .smp-ear,
        .smp-root.is-open .smp-card,
        .smp-prompt.is-visible {
          backdrop-filter: none !important;
          -webkit-backdrop-filter: none !important;
        }
        .smp-root,
        .smp-prompt {
          --smp-ear-bg: rgba(255, 255, 255, 0.94);
          --smp-card-bg: #ffffff;
        }
        @media (prefers-color-scheme: dark) {
          :root:not([data-theme="light"]) .smp-root,
          :root:not([data-theme="light"]) .smp-prompt {
            --smp-ear-bg: rgba(20, 21, 30, 0.94);
            --smp-card-bg: #14151e;
          }
        }
        [data-theme="dark"] .smp-root,
        [data-theme="dark"] .smp-prompt {
          --smp-ear-bg: rgba(20, 21, 30, 0.94);
          --smp-card-bg: #14151e;
        }
      }
      @media (max-width: 640px) {
        .smp-root { bottom: ${IS_HOME ? '84px' : '22px'}; }
        .smp-root.is-subpage { bottom: 22px; }
        .smp-ear { height: 46px; padding: 0 9px 0 8px; gap: 6px; }
        .smp-ear-disc { width: 30px; height: 30px; }
        .smp-card {
          right: 12px;
          width: min(320px, calc(100vw - 24px));
          padding: 13px 14px;
        }
        .smp-vol { display: none; }
        .smp-prompt {
          left: 12px;
          right: 12px;
          bottom: 14px;
          max-width: none;
          z-index: ${IS_HOME ? 54 : 96};
        }
      }
      @media (prefers-reduced-motion: reduce) {
        .smp-ear-disc, .smp-cover-disc, .smp-eq i { animation: none !important; }
      }
    `;
    document.head.appendChild(style);
  }

  function getConfig() {
    const base = (window.SITE_MUSIC_PLAYER && typeof window.SITE_MUSIC_PLAYER === 'object')
      ? window.SITE_MUSIC_PLAYER
      : {};
    let proxyUrl = String(base.proxyBaseUrl || '').trim().replace(/\/+$/, '');
    if (location.hostname === '127.0.0.1' || location.hostname === 'localhost') {
      try {
        const qp = new URLSearchParams(location.search).get('musicProxy');
        if (qp && /^http:\/\/(127\.0\.0\.1|localhost)(:\d+)?$/i.test(qp.trim())) {
          proxyUrl = qp.trim().replace(/\/+$/, '');
        }
      } catch (e) {}
    }
    return {
      proxyBaseUrl: proxyUrl,
      enableDirectFallback: base.enableDirectFallback !== false,
      askOnFirstVisit: base.askOnFirstVisit !== false,
      defaultVolume: (typeof base.defaultVolume === 'number' && base.defaultVolume >= 0 && base.defaultVolume <= 1) ? base.defaultVolume : 0.72,
    };
  }

  function collectTracks() {
    const m = window.SITE_MUSIC;
    if (!m || typeof m !== 'object') return [];
    const raw = []
      .concat(Array.isArray(m.recent) ? m.recent : [])
      .concat(Array.isArray(m.topSongs) ? m.topSongs : [])
      .concat(Array.isArray(m.daily) ? m.daily : [])
      .concat(Array.isArray(m.wall) ? m.wall : []);
    const seen = new Set();
    const out = [];
    for (let i = 0; i < raw.length; i += 1) {
      const t = raw[i];
      if (!t || !t.id) continue;
      const id = String(t.id).trim();
      if (!/^\d+$/.test(id) || seen.has(id)) continue;
      seen.add(id);
      out.push({
        id,
        name: String(t.name || '未知曲目'),
        artist: String(t.artist || '未知音乐人'),
        album: String(t.album || ''),
        duration: String(t.duration || ''),
        cover: String(t.cover || ''),
      });
    }
    return out;
  }

  function readSavedState() {
    try {
      const raw = sessionStorage.getItem(STATE_KEY);
      if (!raw) return null;
      const parsed = JSON.parse(raw);
      return parsed && typeof parsed === 'object' ? parsed : null;
    } catch (e) {
      return null;
    }
  }

  function mountDOM() {
    const wrap = document.createElement('div');
    wrap.innerHTML = `
      <aside class="smp-root" id="edgePlayer" aria-label="侧边音乐播放器">
        <button type="button" class="smp-ear" id="epEarBtn" aria-expanded="false" aria-controls="epCard" title="展开我喜欢的音乐随身听">
          <span class="smp-ear-resume" id="epResumeBadge" hidden>点击续播</span>
          <span class="smp-ear-disc"><img id="epEarCover" alt="" /></span>
          <span class="smp-eq" aria-hidden="true"><i></i><i></i><i></i></span>
        </button>

        <div class="smp-card" id="epCard" role="region" aria-label="随身听控制面板">
          <div class="smp-head">
            <div class="smp-head-l">
              <span class="smp-dot" aria-hidden="true"></span>
              <span class="smp-brand">My Favorite</span>
              <span class="smp-badge" id="epSourceBadge">就绪</span>
            </div>
            <div class="smp-head-r">
              <a class="smp-icon-btn" id="epFullMusicLink" href="${escapeHtml(SITE_ROOT + 'music/')}" ${IS_MUSIC_PAGE ? 'hidden ' : ''}title="打开完整 My Favorite 音乐页" aria-label="打开完整 My Favorite 音乐页"><svg viewBox="0 0 24 24" fill="none" stroke="currentColor" stroke-width="1.9" stroke-linecap="round" stroke-linejoin="round"><path d="M7 17 17 7"/><path d="M7 7h10v10"/></svg></a>
              <button type="button" class="smp-icon-btn" id="epCollapseBtn" title="收起吸附至侧边 (Esc)" aria-label="收起吸附至侧边">
                <svg viewBox="0 0 24 24" fill="none" stroke="currentColor" stroke-width="1.9" stroke-linecap="round" stroke-linejoin="round"><path d="m9 18 6-6-6-6"/><path d="M19 5v14"/></svg>
              </button>
            </div>
          </div>

          <div class="smp-now">
            <div class="smp-cover-wrap"><div class="smp-cover-disc"><img id="epCoverImg" alt="" /></div></div>
            <div class="smp-meta">
              <p class="smp-title" id="epTitle">加载曲目中…</p>
              <p class="smp-artist" id="epArtist"></p>
            </div>
          </div>

          <div class="smp-progress">
            <div class="smp-bar" id="epSeekBar" role="slider" aria-label="播放进度" aria-valuemin="0" aria-valuemax="100" aria-valuenow="0" tabindex="0">
              <div class="smp-bar-track"><div class="smp-bar-fill" id="epBarFill"></div></div>
            </div>
            <div class="smp-times">
              <span id="epCurTime">0:00</span>
              <span id="epDurTime">0:00</span>
            </div>
          </div>

          <div class="smp-controls">
            <div class="smp-ctrl-group">
              <button type="button" class="smp-icon-btn" id="epModeBtn" title="循环模式：顺序循环" aria-label="切换循环模式">
                <svg id="epModeIco" viewBox="0 0 24 24" fill="none" stroke="currentColor" stroke-width="1.9" stroke-linecap="round" stroke-linejoin="round"><polyline points="17 1 21 5 17 9"/><path d="M3 11V9a4 4 0 0 1 4-4h14"/><polyline points="7 23 3 19 7 15"/><path d="M21 13v2a4 4 0 0 1-4 4H3"/></svg>
              </button>
            </div>

            <div class="smp-ctrl-group">
              <button type="button" class="smp-icon-btn" id="epPrevBtn" title="上一首" aria-label="上一首">
                <svg viewBox="0 0 24 24" fill="none" stroke="currentColor" stroke-width="2" stroke-linecap="round" stroke-linejoin="round"><polygon points="19 20 9 12 19 4 19 20"/><line x1="5" y1="19" x2="5" y2="5"/></svg>
              </button>
              <button type="button" class="smp-play-btn" id="epPlayBtn" title="播放 / 暂停" aria-label="播放或暂停">
                <svg id="epPlayIco" viewBox="0 0 24 24" fill="currentColor"><polygon points="7 4 20 12 7 20 7 4"/></svg>
              </button>
              <button type="button" class="smp-icon-btn" id="epNextBtn" title="下一首" aria-label="下一首">
                <svg viewBox="0 0 24 24" fill="none" stroke="currentColor" stroke-width="2" stroke-linecap="round" stroke-linejoin="round"><polygon points="5 4 15 12 5 20 5 4"/><line x1="19" y1="5" x2="19" y2="19"/></svg>
              </button>
            </div>

            <div class="smp-ctrl-group">
              <div class="smp-vol-wrap">
                <button type="button" class="smp-icon-btn" id="epMuteBtn" title="静音切换" aria-label="静音切换">
                  <svg id="epMuteIco" viewBox="0 0 24 24" fill="none" stroke="currentColor" stroke-width="1.9" stroke-linecap="round" stroke-linejoin="round"><polygon points="11 5 6 9 2 9 2 15 6 15 11 19 11 5"/><path d="M15.54 8.46a5 5 0 0 1 0 7.07"/><path d="M19.07 4.93a10 10 0 0 1 0 14.14"/></svg>
                </button>
                <input type="range" class="smp-vol" id="epVolSlider" min="0" max="1" step="0.02" value="0.72" aria-label="音量" />
              </div>
              <button type="button" class="smp-icon-btn" id="epListBtn" title="展开歌单" aria-label="展开或收起歌单" aria-expanded="false">
                <svg viewBox="0 0 24 24" fill="none" stroke="currentColor" stroke-width="1.9" stroke-linecap="round" stroke-linejoin="round"><line x1="8" y1="6" x2="21" y2="6"/><line x1="8" y1="12" x2="21" y2="12"/><line x1="8" y1="18" x2="21" y2="18"/><line x1="3" y1="6" x2="3.01" y2="6"/><line x1="3" y1="12" x2="3.01" y2="12"/><line x1="3" y1="18" x2="3.01" y2="18"/></svg>
              </button>
            </div>
          </div>

          <div class="smp-playlist" id="epPlaylist" hidden role="listbox" aria-label="我喜欢的音乐列表"></div>
        </div>
      </aside>

      <div class="smp-prompt" id="musicPrompt" role="dialog" aria-label="是否播放我喜欢的音乐" aria-hidden="true">
        <img class="smp-mp-cover" id="mpCover" alt="" />
        <div class="smp-mp-text">
          <p class="smp-mp-q">播放我喜欢的音乐？</p>
          <p class="smp-mp-sub" id="mpSub">正在同步歌单…</p>
        </div>
        <div class="smp-mp-actions">
          <button type="button" class="smp-mp-btn" id="mpCancelBtn">暂不</button>
          <button type="button" class="smp-mp-btn smp-mp-ok" id="mpConfirmBtn">确定</button>
        </div>
      </div>

      <audio id="siteAudio" preload="none" referrerpolicy="no-referrer"></audio>
    `;
    while (wrap.firstElementChild) {
      document.body.appendChild(wrap.firstElementChild);
    }
  }

  async function boot() {
    const loads = [];
    if (!window.SITE_MUSIC) loads.push(loadScriptOnce(SITE_ROOT + 'music-data.js'));
    if (!window.SITE_MUSIC_PLAYER) loads.push(loadScriptOnce(SITE_ROOT + 'music-player.config.js'));
    if (loads.length) await Promise.all(loads);

    const tracks = collectTracks();
    if (!tracks.length) return;

    injectStyles();
    mountDOM();

    const cfg = getConfig();
    const audio = document.getElementById('siteAudio');
    const rootEl = document.getElementById('edgePlayer');
    const resumeBadge = document.getElementById('epResumeBadge');

    const st = {
      tracks,
      index: 0,
      playing: false,
      loading: false,
      open: false,
      listOpen: false,
      mode: 'list',
      volume: cfg.defaultVolume,
      muted: false,
      reqToken: 0,
      consecutiveSkips: 0,
      urlCache: new Map(),
      pendingResumeSec: 0,
      needsTapResume: false,
      promptDismissed: false,
      inShowcaseDim: false,
      lastPersistAt: 0,
    };

    try {
      const savedVol = parseFloat(localStorage.getItem(VOL_KEY));
      if (Number.isFinite(savedVol) && savedVol >= 0 && savedVol <= 1) st.volume = savedVol;
    } catch (e) {}

    const prev = readSavedState();
    let shouldAutoResume = false;
    if (prev) {
      if (prev.mode === 'list' || prev.mode === 'one' || prev.mode === 'shuffle') st.mode = prev.mode;
      if (typeof prev.muted === 'boolean') st.muted = prev.muted;
      if (prev.trackId) {
        const found = tracks.findIndex((t) => t.id === String(prev.trackId));
        if (found >= 0) st.index = found;
      } else if (Number.isInteger(prev.index) && prev.index >= 0 && prev.index < tracks.length) {
        st.index = prev.index;
      }
      if (typeof prev.currentTime === 'number' && prev.currentTime > 0.5) {
        st.pendingResumeSec = prev.currentTime;
      }
      if (prev.playing && typeof prev.savedAt === 'number' && (Date.now() - prev.savedAt) < 20000) {
        shouldAutoResume = true;
      }
    }

    function persistState(force) {
      const now = Date.now();
      if (!force && now - st.lastPersistAt < 750) return;
      st.lastPersistAt = now;
      const track = st.tracks[st.index];
      if (!track) return;
      try {
        sessionStorage.setItem(STATE_KEY, JSON.stringify({
          trackId: track.id,
          index: st.index,
          currentTime: (audio.currentTime && Number.isFinite(audio.currentTime)) ? audio.currentTime : st.pendingResumeSec,
          playing: st.playing || st.needsTapResume,
          mode: st.mode,
          muted: st.muted,
          savedAt: now,
        }));
      } catch (e) {}
    }

    function setSourceBadge(label) {
      const el = document.getElementById('epSourceBadge');
      if (el) el.textContent = label;
    }

    function setOpen(nextOpen) {
      st.open = Boolean(nextOpen);
      rootEl.classList.toggle('is-open', st.open);
      const earBtn = document.getElementById('epEarBtn');
      if (earBtn) earBtn.setAttribute('aria-expanded', st.open ? 'true' : 'false');
    }

    function hidePrompt(remember) {
      const el = document.getElementById('musicPrompt');
      if (el) {
        el.classList.remove('is-visible');
        el.setAttribute('aria-hidden', 'true');
      }
      if (remember) {
        st.promptDismissed = true;
        try { sessionStorage.setItem(PROMPT_KEY, '1'); } catch (e) {}
      }
    }

    function updateUI() {
      const track = st.tracks[st.index];
      if (!track) return;
      rootEl.classList.toggle('is-playing', st.playing);
      if (resumeBadge) resumeBadge.hidden = !st.needsTapResume;

      const titleEl = document.getElementById('epTitle');
      const artistEl = document.getElementById('epArtist');
      const coverEl = document.getElementById('epCoverImg');
      const earCoverEl = document.getElementById('epEarCover');
      const playBtn = document.getElementById('epPlayBtn');
      const playIco = document.getElementById('epPlayIco');
      const modeBtn = document.getElementById('epModeBtn');
      const modeIco = document.getElementById('epModeIco');
      const muteBtn = document.getElementById('epMuteBtn');
      const muteIco = document.getElementById('epMuteIco');

      if (titleEl) titleEl.textContent = track.name;
      if (artistEl) artistEl.textContent = track.artist + (track.album ? (' · ' + track.album) : '');
      if (coverEl && track.cover && coverEl.src !== track.cover) coverEl.src = track.cover;
      if (earCoverEl && track.cover && earCoverEl.src !== track.cover) earCoverEl.src = track.cover;

      if (playBtn && playIco) {
        playBtn.classList.toggle('is-loading', st.loading);
        if (st.loading) {
          playIco.setAttribute('fill', 'none');
          playIco.setAttribute('stroke', 'currentColor');
          playIco.setAttribute('stroke-width', '2.2');
          playIco.innerHTML = '<path d="M21 12a9 9 0 1 1-6.219-8.56"/>';
        } else if (st.playing) {
          playIco.setAttribute('fill', 'currentColor');
          playIco.removeAttribute('stroke');
          playIco.innerHTML = '<rect x="6" y="4" width="4" height="16" rx="1"/><rect x="14" y="4" width="4" height="16" rx="1"/>';
        } else {
          playIco.setAttribute('fill', 'currentColor');
          playIco.removeAttribute('stroke');
          playIco.innerHTML = '<polygon points="7 4 20 12 7 20 7 4"/>';
        }
      }

      if (modeBtn && modeIco) {
        modeBtn.title = st.mode === 'one' ? '循环模式：单曲循环' : st.mode === 'shuffle' ? '循环模式：随机播放' : '循环模式：顺序循环';
        modeBtn.classList.toggle('is-active', st.mode !== 'list');
        if (st.mode === 'shuffle') {
          modeIco.innerHTML = '<polyline points="16 3 21 3 21 8"/><line x1="4" y1="20" x2="21" y2="3"/><polyline points="21 16 21 21 16 21"/><line x1="15" y1="15" x2="21" y2="21"/><line x1="4" y1="4" x2="9" y2="9"/>';
        } else if (st.mode === 'one') {
          modeIco.innerHTML = '<polyline points="17 1 21 5 17 9"/><path d="M3 11V9a4 4 0 0 1 4-4h14"/><polyline points="7 23 3 19 7 15"/><path d="M21 13v2a4 4 0 0 1-4 4H3"/><path d="M11 10h1v4"/>';
        } else {
          modeIco.innerHTML = '<polyline points="17 1 21 5 17 9"/><path d="M3 11V9a4 4 0 0 1 4-4h14"/><polyline points="7 23 3 19 7 15"/><path d="M21 13v2a4 4 0 0 1-4 4H3"/>';
        }
      }

      if (muteBtn && muteIco) {
        const silent = st.muted || st.volume <= 0.01;
        muteBtn.classList.toggle('is-active', silent);
        muteIco.innerHTML = silent
          ? '<polygon points="11 5 6 9 2 9 2 15 6 15 11 19 11 5"/><line x1="23" y1="9" x2="17" y2="15"/><line x1="17" y1="9" x2="23" y2="15"/>'
          : '<polygon points="11 5 6 9 2 9 2 15 6 15 11 19 11 5"/><path d="M15.54 8.46a5 5 0 0 1 0 7.07"/><path d="M19.07 4.93a10 10 0 0 1 0 14.14"/>';
      }

      const rows = document.querySelectorAll('#epPlaylist .smp-row');
      rows.forEach((row, idx) => {
        const active = idx === st.index;
        row.classList.toggle('active', active);
        row.setAttribute('aria-selected', active ? 'true' : 'false');
      });

      if ('mediaSession' in navigator && typeof MediaMetadata === 'function') {
        try {
          navigator.mediaSession.metadata = new MediaMetadata({
            title: track.name,
            artist: track.artist,
            album: track.album || 'My Favorite',
            artwork: track.cover ? [{ src: track.cover, sizes: '240x240', type: 'image/jpeg' }] : [],
          });
          navigator.mediaSession.playbackState = st.playing ? 'playing' : 'paused';
        } catch (e) {}
      }
    }

    async function resolveStream(track) {
      const now = Date.now();
      const cached = st.urlCache.get(track.id);
      if (cached && cached.expiresAt > now) return cached;

      if (cfg.proxyBaseUrl) {
        try {
          const controller = new AbortController();
          const timer = setTimeout(() => controller.abort(), 5500);
          const res = await fetch(cfg.proxyBaseUrl + '/api/track?id=' + encodeURIComponent(track.id), {
            signal: controller.signal,
            mode: 'cors',
          });
          clearTimeout(timer);
          if (res.ok) {
            const data = await res.json();
            if (data && data.ok && data.url) {
              const entry = {
                url: String(data.url),
                source: data.source === 'proxy' ? 'VIP 代理' : '代理直连',
                isTrial: Boolean(data.isTrial),
                expiresAt: Number(data.expiresAt) || (now + 9 * 60 * 1000),
              };
              st.urlCache.set(track.id, entry);
              return entry;
            }
          }
        } catch (e) {}
      }

      if (cfg.enableDirectFallback) {
        return {
          url: 'https://music.163.com/song/media/outer/url?id=' + encodeURIComponent(track.id) + '.mp3',
          source: '在线直连',
          isTrial: false,
          expiresAt: now + 5 * 60 * 1000,
        };
      }
      return null;
    }

    function getNextIdx(step) {
      const len = st.tracks.length;
      if (len <= 1) return 0;
      if (st.mode === 'shuffle') {
        let pick = st.index;
        for (let i = 0; i < 6 && pick === st.index; i += 1) pick = Math.floor(Math.random() * len);
        return pick;
      }
      return (st.index + step + len) % len;
    }

    function handleFailure() {
      const len = st.tracks.length;
      if (len <= 1) return;
      st.consecutiveSkips += 1;
      if (st.consecutiveSkips >= Math.min(4, len)) {
        st.consecutiveSkips = 0;
        setSourceBadge('音源受限');
        notifyToast('当前曲目暂不可用，请稍后重试或配置代理');
        return;
      }
      const skipped = st.tracks[st.index];
      notifyToast('「' + (skipped ? skipped.name : '当前曲目') + '」暂不可直播，已自动切换下一首');
      playTrack(getNextIdx(1), true, 0, false);
    }

    async function playTrack(idx, autoStart, resumeSec, isAutoCrossPage) {
      const len = st.tracks.length;
      if (!len) return;
      const targetIdx = ((Number(idx) || 0) % len + len) % len;
      st.index = targetIdx;
      const track = st.tracks[targetIdx];
      const myToken = ++st.reqToken;
      const seekSec = (typeof resumeSec === 'number' && resumeSec > 0.5) ? resumeSec : 0;
      st.pendingResumeSec = seekSec;
      st.needsTapResume = false;

      const curEl = document.getElementById('epCurTime');
      const durEl = document.getElementById('epDurTime');
      const fillEl = document.getElementById('epBarFill');
      if (curEl) curEl.textContent = fmtTime(seekSec);
      if (durEl) durEl.textContent = track.duration || '0:00';
      if (fillEl) fillEl.style.width = '0%';

      if (!autoStart) {
        st.loading = false;
        st.playing = false;
        updateUI();
        persistState(true);
        return;
      }

      st.loading = true;
      setSourceBadge('解析中…');
      updateUI();

      const stream = await resolveStream(track);
      if (myToken !== st.reqToken) return;
      if (!stream || !stream.url) {
        st.loading = false;
        st.playing = false;
        setSourceBadge('暂不可播');
        updateUI();
        handleFailure();
        return;
      }

      setSourceBadge(stream.isTrial ? '试听片段' : stream.source);
      audio.volume = st.muted ? 0 : st.volume;
      audio.src = stream.url;

      if (seekSec > 0.5) {
        const applySeek = () => {
          if (myToken !== st.reqToken) return;
          if (audio.duration && Number.isFinite(audio.duration) && seekSec < audio.duration - 2) {
            try { audio.currentTime = seekSec; } catch (e) {}
          }
        };
        audio.addEventListener('loadedmetadata', applySeek, { once: true });
      }

      try {
        await audio.play();
        if (myToken !== st.reqToken) return;
        st.loading = false;
        st.playing = true;
        st.needsTapResume = false;
        st.consecutiveSkips = 0;
        updateUI();
        persistState(true);
      } catch (err) {
        if (myToken !== st.reqToken) return;
        st.loading = false;
        st.playing = false;
        if (err && err.name === 'NotAllowedError') {
          st.needsTapResume = Boolean(isAutoCrossPage);
          setSourceBadge(isAutoCrossPage ? '点击续播' : '点击播放');
          updateUI();
          persistState(true);
          if (!isAutoCrossPage) notifyToast('浏览器拦截了自动播放，请再点一次播放按钮');
        } else {
          updateUI();
          handleFailure();
        }
      }
    }

    function togglePlay() {
      hidePrompt(true);
      if (st.loading) return;
      if (st.playing) {
        audio.pause();
        st.playing = false;
        st.needsTapResume = false;
        updateUI();
        persistState(true);
        return;
      }
      if (audio.src && audio.readyState >= 2) {
        audio.volume = st.muted ? 0 : st.volume;
        audio.play().then(() => {
          st.playing = true;
          st.needsTapResume = false;
          updateUI();
          persistState(true);
        }).catch(() => playTrack(st.index, true, st.pendingResumeSec, false));
      } else {
        playTrack(st.index, true, st.pendingResumeSec, false);
      }
    }

    function renderPlaylist() {
      const listEl = document.getElementById('epPlaylist');
      if (!listEl) return;
      listEl.innerHTML = '';
      st.tracks.forEach((t, idx) => {
        const btn = document.createElement('button');
        btn.type = 'button';
        btn.className = 'smp-row' + (idx === st.index ? ' active' : '');
        btn.setAttribute('role', 'option');
        btn.setAttribute('aria-selected', idx === st.index ? 'true' : 'false');
        btn.innerHTML =
          '<span class="smp-row-idx">' + String(idx + 1).padStart(2, '0') + '</span>' +
          '<img class="smp-row-cover" src="' + escapeHtml(t.cover) + '" alt="" loading="lazy" />' +
          '<span class="smp-row-info"><span class="smp-row-name">' + escapeHtml(t.name) + '</span><span class="smp-row-art">' + escapeHtml(t.artist) + '</span></span>' +
          '<span class="smp-row-dur">' + escapeHtml(t.duration) + '</span>';
        btn.onclick = () => {
          hidePrompt(true);
          st.consecutiveSkips = 0;
          playTrack(idx, true, 0, false);
        };
        listEl.appendChild(btn);
      });
    }

    const volSlider = document.getElementById('epVolSlider');
    if (volSlider) volSlider.value = String(st.volume);
    audio.volume = st.muted ? 0 : st.volume;

    setSourceBadge(cfg.proxyBaseUrl ? '代理就绪' : '点击即播');
    renderPlaylist();

    const earBtn = document.getElementById('epEarBtn');
    const collapseBtn = document.getElementById('epCollapseBtn');
    const playBtn = document.getElementById('epPlayBtn');
    const prevBtn = document.getElementById('epPrevBtn');
    const nextBtn = document.getElementById('epNextBtn');
    const modeBtn = document.getElementById('epModeBtn');
    const muteBtn = document.getElementById('epMuteBtn');
    const listBtn = document.getElementById('epListBtn');
    const seekBar = document.getElementById('epSeekBar');
    const epCard = document.getElementById('epCard');
    const fullMusicLink = document.getElementById('epFullMusicLink');
    if (fullMusicLink && window.__SITE_SHELL && typeof window.__SITE_SHELL.navigate === 'function') {
      fullMusicLink.addEventListener('click', (ev) => {
        if (ev.metaKey || ev.ctrlKey || ev.shiftKey || ev.altKey || ev.button !== 0) return;
        ev.preventDefault();
        setOpen(false);
        window.__SITE_SHELL.navigate('./music/');
      });
    }

    if (earBtn) earBtn.onclick = () => {
      if (st.needsTapResume) {
        st.needsTapResume = false;
        togglePlay();
      }
      setOpen(true);
    };
    if (collapseBtn) collapseBtn.onclick = () => setOpen(false);
    if (playBtn) playBtn.onclick = togglePlay;
    if (prevBtn) prevBtn.onclick = () => { hidePrompt(true); st.consecutiveSkips = 0; playTrack(getNextIdx(-1), true, 0, false); };
    if (nextBtn) nextBtn.onclick = () => { hidePrompt(true); st.consecutiveSkips = 0; playTrack(getNextIdx(1), true, 0, false); };
    if (modeBtn) modeBtn.onclick = () => {
      st.mode = st.mode === 'list' ? 'shuffle' : st.mode === 'shuffle' ? 'one' : 'list';
      updateUI();
      persistState(true);
    };
    if (muteBtn) muteBtn.onclick = () => {
      st.muted = !st.muted;
      audio.volume = st.muted ? 0 : st.volume;
      updateUI();
      persistState(true);
    };
    if (volSlider) volSlider.oninput = () => {
      const v = clamp01(parseFloat(volSlider.value));
      st.volume = v;
      st.muted = v <= 0.001;
      audio.volume = v;
      try { localStorage.setItem(VOL_KEY, String(v)); } catch (e) {}
      updateUI();
      persistState(true);
    };
    if (listBtn) listBtn.onclick = () => {
      const listEl = document.getElementById('epPlaylist');
      if (!listEl) return;
      st.listOpen = !st.listOpen;
      listEl.hidden = !st.listOpen;
      listBtn.classList.toggle('is-active', st.listOpen);
      listBtn.setAttribute('aria-expanded', st.listOpen ? 'true' : 'false');
    };

    if (seekBar) {
      const seekAt = (clientX) => {
        if (!audio.duration || !Number.isFinite(audio.duration)) return;
        const rect = seekBar.getBoundingClientRect();
        const ratio = clamp01((clientX - rect.left) / Math.max(1, rect.width));
        audio.currentTime = ratio * audio.duration;
        persistState(true);
      };
      seekBar.addEventListener('pointerdown', (ev) => {
        seekAt(ev.clientX);
        const onMove = (m) => seekAt(m.clientX);
        const onUp = () => {
          window.removeEventListener('pointermove', onMove);
          window.removeEventListener('pointerup', onUp);
        };
        window.addEventListener('pointermove', onMove);
        window.addEventListener('pointerup', onUp);
      });
    }

    // Isolate wheel scrolling inside the expanded playlist drawer on ALL pages
    if (epCard) {
      epCard.addEventListener('wheel', (e) => {
        const listEl = document.getElementById('epPlaylist');
        const inList = !!(listEl && !listEl.hidden && listEl.contains(e.target) && listEl.scrollHeight > listEl.clientHeight + 1);
        if (!inList) {
          e.preventDefault();
          e.stopPropagation();
          return;
        }
        const atTop = listEl.scrollTop <= 0;
        const atBottom = listEl.scrollTop + listEl.clientHeight >= listEl.scrollHeight - 1;
        if ((e.deltaY < 0 && atTop) || (e.deltaY > 0 && atBottom)) e.preventDefault();
        e.stopPropagation();
      }, { passive: false });
    }

    audio.addEventListener('timeupdate', () => {
      const curEl = document.getElementById('epCurTime');
      const durEl = document.getElementById('epDurTime');
      const fillEl = document.getElementById('epBarFill');
      if (curEl) curEl.textContent = fmtTime(audio.currentTime);
      if (audio.duration && Number.isFinite(audio.duration)) {
        if (durEl) durEl.textContent = fmtTime(audio.duration);
        const pct = clamp01(audio.currentTime / audio.duration) * 100;
        if (fillEl) fillEl.style.width = pct.toFixed(2) + '%';
        if (seekBar) seekBar.setAttribute('aria-valuenow', String(Math.round(pct)));
      }
      if (st.playing) persistState(false);
    });
    audio.addEventListener('ended', () => {
      if (st.mode === 'one') {
        audio.currentTime = 0;
        audio.play().catch(() => {});
      } else {
        playTrack(getNextIdx(1), true, 0, false);
      }
    });
    audio.addEventListener('pause', () => {
      if (!st.loading && st.playing) {
        st.playing = false;
        updateUI();
        persistState(true);
      }
    });
    audio.addEventListener('play', () => {
      st.playing = true;
      st.loading = false;
      st.needsTapResume = false;
      updateUI();
      persistState(true);
    });
    audio.addEventListener('error', () => {
      if (st.playing || st.loading) {
        st.loading = false;
        st.playing = false;
        updateUI();
        handleFailure();
      }
    });

    document.addEventListener('pointerdown', (e) => {
      if (!st.open) return;
      if (rootEl.contains(e.target)) return;
      setOpen(false);
    });
    window.addEventListener('keydown', (e) => {
      if (e.key === 'Escape' && st.open) {
        e.preventDefault();
        setOpen(false);
      }
    });
    window.addEventListener('pagehide', () => persistState(true));
    window.addEventListener('beforeunload', () => persistState(true));

    if ('mediaSession' in navigator) {
      try {
        navigator.mediaSession.setActionHandler('play', () => togglePlay());
        navigator.mediaSession.setActionHandler('pause', () => togglePlay());
        navigator.mediaSession.setActionHandler('previoustrack', () => playTrack(getNextIdx(-1), true, 0, false));
        navigator.mediaSession.setActionHandler('nexttrack', () => playTrack(getNextIdx(1), true, 0, false));
      } catch (e) {}
    }

    // Expose clean API for Persistent App Shell, homepage showcase dimming, modals & /music/ integration
    window.SITE_EDGE_PLAYER = {
      isOpen: () => st.open,
      close: () => setOpen(false),
      isPlaying: () => st.playing,
      getCurrentTrack: () => st.tracks[st.index] || null,
      setRouteContext: (ctx) => {
        const isHome = Boolean(ctx && ctx.isHome);
        const isMusic = Boolean(ctx && ctx.isMusicPage);
        rootEl.classList.toggle('is-subpage', !isHome);
        if (!isHome && st.inShowcaseDim) {
          st.inShowcaseDim = false;
          rootEl.classList.remove('is-showcase');
        }
        rootEl.classList.remove('is-modal-hidden');
        if (fullMusicLink) fullMusicLink.hidden = isMusic;
      },
      setModalDim: (dim) => {
        const hidden = Boolean(dim);
        if (hidden && st.open) setOpen(false);
        rootEl.classList.toggle('is-modal-hidden', hidden);
      },
      setShowcaseDim: (dim) => {
        const nextDim = Boolean(dim);
        if (nextDim && !st.inShowcaseDim) {
          st.inShowcaseDim = true;
          hidePrompt(false);
          if (st.open) setOpen(false);
          rootEl.classList.add('is-showcase');
        } else if (!nextDim && st.inShowcaseDim) {
          st.inShowcaseDim = false;
          rootEl.classList.remove('is-showcase');
        }
      },
      playTrackById: (id) => {
        const found = st.tracks.findIndex((t) => t.id === String(id));
        if (found >= 0) {
          hidePrompt(true);
          st.consecutiveSkips = 0;
          setOpen(true);
          playTrack(found, true, 0, false);
          return true;
        }
        return false;
      },
    };

    // Start either by cross-page auto-resume OR resting at current track
    if (shouldAutoResume) {
      playTrack(st.index, true, st.pendingResumeSec, true);
    } else {
      playTrack(st.index, false, st.pendingResumeSec, false);
    }

    // First-visit confirmation prompt (once per session across the entire site)
    let prompted = false;
    try { prompted = sessionStorage.getItem(PROMPT_KEY) === '1'; } catch (e) {}
    if (cfg.askOnFirstVisit && !prompted && !shouldAutoResume) {
      const promptEl = document.getElementById('musicPrompt');
      const mpCover = document.getElementById('mpCover');
      const mpSub = document.getElementById('mpSub');
      const mpCancel = document.getElementById('mpCancelBtn');
      const mpConfirm = document.getElementById('mpConfirmBtn');
      const first = st.tracks[st.index] || st.tracks[0];
      if (mpCover && first.cover) mpCover.src = first.cover;
      if (mpSub) mpSub.textContent = first.name + ' · ' + first.artist;
      if (mpCancel) mpCancel.onclick = () => hidePrompt(true);
      if (mpConfirm) mpConfirm.onclick = () => {
        hidePrompt(true);
        st.consecutiveSkips = 0;
        playTrack(st.index, true, 0, false);
        setOpen(true);
      };
      setTimeout(() => {
        if (!promptEl || st.promptDismissed || st.playing || st.inShowcaseDim) return;
        if (document.documentElement.getAttribute('data-showcase') === 'true') return;
        if (document.getElementById('toolsOverview')?.classList.contains('is-open')) return;
        promptEl.classList.add('is-visible');
        promptEl.setAttribute('aria-hidden', 'false');
      }, 720);
    }
  }

  if (document.readyState === 'loading') {
    document.addEventListener('DOMContentLoaded', () => boot(), { once: true });
  } else {
    boot();
  }
})();
