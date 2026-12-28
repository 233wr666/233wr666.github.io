/**
 * 233wr Plan C — Hardened Zero-Dependency NetEase Music Serverless Proxy Core
 *
 * Security invariants (5-Lock Architecture):
 *  1. Single read-only surface: ONLY GET /api/track?id=<id> and GET /api/health exist.
 *  2. Dynamic song-ID allowlist synced from ALLOWLIST_SOURCE_URL (music-data.js) + optional ALLOWED_IDS.
 *     Arbitrary song IDs outside the owner's curated list are rejected with 403 Forbidden.
 *  3. NETEASE_COOKIE lives exclusively in server-side encrypted Secrets; never echoed in responses/errors/headers.
 *  4. Quality cap (standard/exhigh — never public lossless/hires), 10-min in-memory URL cache, and per-IP sliding rate limit.
 *  5. Strict Origin CORS allowlist + redaction of any secret/token pattern from logs/errors.
 *
 * Pure Web-Standard JS (zero npm dependencies): runs identically on Cloudflare Workers, Vercel, Deno, and Node 18+.
 */

const DEFAULT_ALLOWLIST_URL = 'https://233wr666.github.io/music-data.js';
const DEFAULT_ALLOWED_ORIGINS = ['https://233wr666.github.io'];
const LOCALHOST_ORIGINS = ['http://127.0.0.1:4173', 'http://localhost:4173', 'http://127.0.0.1:8787', 'http://localhost:8787'];
const ALLOWED_LEVELS = new Set(['standard', 'higher', 'exhigh']);
const URL_CACHE_TTL_MS = 10 * 60 * 1000;       // 10 min cache (NetEase URLs live ~20 min)
const ALLOWLIST_CACHE_TTL_MS = 10 * 60 * 1000; // Refresh music-data.js allowlist every 10 min
const EAPI_KEY_BYTES = new Uint8Array([101, 56, 50, 99, 107, 101, 110, 104, 56, 100, 105, 99, 104, 101, 110, 56]); // "e82ckenh8dichen8"

/* ==================== PURE-JS MD5 (RFC 1321) ==================== */
const MD5_S = [
  7, 12, 17, 22, 7, 12, 17, 22, 7, 12, 17, 22, 7, 12, 17, 22,
  5, 9, 14, 20, 5, 9, 14, 20, 5, 9, 14, 20, 5, 9, 14, 20,
  4, 11, 16, 23, 4, 11, 16, 23, 4, 11, 16, 23, 4, 11, 16, 23,
  6, 10, 15, 21, 6, 10, 15, 21, 6, 10, 15, 21, 6, 10, 15, 21,
];
const MD5_K = new Uint32Array(64);
for (let i = 0; i < 64; i += 1) {
  MD5_K[i] = Math.floor(Math.abs(Math.sin(i + 1)) * 0x100000000) >>> 0;
}

function md5Hex(utf8Bytes) {
  const origLen = utf8Bytes.length;
  const bitLen = origLen * 8;
  const padLen = ((56 - ((origLen + 1) % 64)) + 64) % 64;
  const totalLen = origLen + 1 + padLen + 8;
  const buf = new Uint8Array(totalLen);
  buf.set(utf8Bytes, 0);
  buf[origLen] = 0x80;
  const dv = new DataView(buf.buffer);
  dv.setUint32(totalLen - 8, bitLen >>> 0, true);
  dv.setUint32(totalLen - 4, Math.floor(bitLen / 0x100000000) >>> 0, true);

  let a0 = 0x67452301;
  let b0 = 0xefcdab89;
  let c0 = 0x98badcfe;
  let d0 = 0x10325476;
  const M = new Uint32Array(16);

  for (let offset = 0; offset < totalLen; offset += 64) {
    for (let j = 0; j < 16; j += 1) M[j] = dv.getUint32(offset + j * 4, true);
    let A = a0, B = b0, C = c0, D = d0;
    for (let i = 0; i < 64; i += 1) {
      let F, g;
      if (i < 16) { F = (B & C) | (~B & D); g = i; }
      else if (i < 32) { F = (D & B) | (~D & C); g = (5 * i + 1) & 15; }
      else if (i < 48) { F = B ^ C ^ D; g = (3 * i + 5) & 15; }
      else { F = C ^ (B | ~D); g = (7 * i) & 15; }
      const sum = (A + F + MD5_K[i] + M[g]) >>> 0;
      const rot = ((sum << MD5_S[i]) | (sum >>> (32 - MD5_S[i]))) >>> 0;
      A = D;
      D = C;
      C = B;
      B = (B + rot) >>> 0;
    }
    a0 = (a0 + A) >>> 0;
    b0 = (b0 + B) >>> 0;
    c0 = (c0 + C) >>> 0;
    d0 = (d0 + D) >>> 0;
  }

  const out = new Uint8Array(16);
  const odv = new DataView(out.buffer);
  odv.setUint32(0, a0, true);
  odv.setUint32(4, b0, true);
  odv.setUint32(8, c0, true);
  odv.setUint32(12, d0, true);
  let hex = '';
  for (let i = 0; i < 16; i += 1) hex += out[i].toString(16).padStart(2, '0');
  return hex;
}

/* ==================== PURE-JS AES-128-ECB (PKCS7) ==================== */
const AES_SBOX = new Uint8Array([
  0x63,0x7c,0x77,0x7b,0xf2,0x6b,0x6f,0xc5,0x30,0x01,0x67,0x2b,0xfe,0xd7,0xab,0x76,
  0xca,0x82,0xc9,0x7d,0xfa,0x59,0x47,0xf0,0xad,0xd4,0xa2,0xaf,0x9c,0xa4,0x72,0xc0,
  0xb7,0xfd,0x93,0x26,0x36,0x3f,0xf7,0xcc,0x34,0xa5,0xe5,0xf1,0x71,0xd8,0x31,0x15,
  0x04,0xc7,0x23,0xc3,0x18,0x96,0x05,0x9a,0x07,0x12,0x80,0xe2,0xeb,0x27,0xb2,0x75,
  0x09,0x83,0x2c,0x1a,0x1b,0x6e,0x5a,0xa0,0x52,0x3b,0xd6,0xb3,0x29,0xe3,0x2f,0x84,
  0x53,0xd1,0x00,0xed,0x20,0xfc,0xb1,0x5b,0x6a,0xcb,0xbe,0x39,0x4a,0x4c,0x58,0xcf,
  0xd0,0xef,0xaa,0xfb,0x43,0x4d,0x33,0x85,0x45,0xf9,0x02,0x7f,0x50,0x3c,0x9f,0xa8,
  0x51,0xa3,0x40,0x8f,0x92,0x9d,0x38,0xf5,0xbc,0xb6,0xda,0x21,0x10,0xff,0xf3,0xd2,
  0xcd,0x0c,0x13,0xec,0x5f,0x97,0x44,0x17,0xc4,0xa7,0x7e,0x3d,0x64,0x5d,0x19,0x73,
  0x60,0x81,0x4f,0xdc,0x22,0x2a,0x90,0x88,0x46,0xee,0xb8,0x14,0xde,0x5e,0x0b,0xdb,
  0xe0,0x32,0x3a,0x0a,0x49,0x06,0x24,0x5c,0xc2,0xd3,0xac,0x62,0x91,0x95,0xe4,0x79,
  0xe7,0xc8,0x37,0x6d,0x8d,0xd5,0x4e,0xa9,0x6c,0x56,0xf4,0xea,0x65,0x7a,0xae,0x08,
  0xba,0x78,0x25,0x2e,0x1c,0xa6,0xb4,0xc6,0xe8,0xdd,0x74,0x1f,0x4b,0xbd,0x8b,0x8a,
  0x70,0x3e,0xb5,0x66,0x48,0x03,0xf6,0x0e,0x61,0x35,0x57,0xb9,0x86,0xc1,0x1d,0x9e,
  0xe1,0xf8,0x98,0x11,0x69,0xd9,0x8e,0x94,0x9b,0x1e,0x87,0xe9,0xce,0x55,0x28,0xdf,
  0x8c,0xa1,0x89,0x0d,0xbf,0xe6,0x42,0x68,0x41,0x99,0x2d,0x0f,0xb0,0x54,0xbb,0x16,
]);
const AES_RCON = [0x01, 0x02, 0x04, 0x08, 0x10, 0x20, 0x40, 0x80, 0x1b, 0x36];

function aesExpandKey128(key) {
  const rk = new Uint8Array(176);
  rk.set(key, 0);
  for (let i = 16, r = 0; i < 176; i += 4) {
    let t0 = rk[i - 4], t1 = rk[i - 3], t2 = rk[i - 2], t3 = rk[i - 1];
    if ((i & 15) === 0) {
      const tmp = t0;
      t0 = AES_SBOX[t1] ^ AES_RCON[r++];
      t1 = AES_SBOX[t2];
      t2 = AES_SBOX[t3];
      t3 = AES_SBOX[tmp];
    }
    rk[i]     = rk[i - 16] ^ t0;
    rk[i + 1] = rk[i - 15] ^ t1;
    rk[i + 2] = rk[i - 14] ^ t2;
    rk[i + 3] = rk[i - 13] ^ t3;
  }
  return rk;
}

const EAPI_ROUND_KEYS = aesExpandKey128(EAPI_KEY_BYTES);

function xtime(a) {
  return ((a << 1) ^ ((a & 0x80) ? 0x1b : 0)) & 0xff;
}

function aesEncryptBlock(src, srcOff, dst, dstOff, rk) {
  const s = new Uint8Array(16);
  for (let i = 0; i < 16; i += 1) s[i] = src[srcOff + i] ^ rk[i];

  for (let round = 1; round <= 10; round += 1) {
    for (let i = 0; i < 16; i += 1) s[i] = AES_SBOX[s[i]];
    // ShiftRows (column-major layout)
    let tmp = s[1]; s[1] = s[5]; s[5] = s[9]; s[9] = s[13]; s[13] = tmp;
    tmp = s[2]; s[2] = s[10]; s[10] = tmp; tmp = s[6]; s[6] = s[14]; s[14] = tmp;
    tmp = s[15]; s[15] = s[11]; s[11] = s[7]; s[7] = s[3]; s[3] = tmp;

    if (round < 10) {
      for (let c = 0; c < 16; c += 4) {
        const a0 = s[c], a1 = s[c + 1], a2 = s[c + 2], a3 = s[c + 3];
        const t = a0 ^ a1 ^ a2 ^ a3;
        s[c]     ^= t ^ xtime(a0 ^ a1);
        s[c + 1] ^= t ^ xtime(a1 ^ a2);
        s[c + 2] ^= t ^ xtime(a2 ^ a3);
        s[c + 3] ^= t ^ xtime(a3 ^ a0);
      }
    }
    const ro = round * 16;
    for (let i = 0; i < 16; i += 1) s[i] ^= rk[ro + i];
  }
  dst.set(s, dstOff);
}

const TEXT_ENCODER = new TextEncoder();

export function eapiEncrypt(apiPath, payloadObj) {
  const text = JSON.stringify(payloadObj);
  const digest = md5Hex(TEXT_ENCODER.encode(`nobody${apiPath}use${text}md5forencrypt`));
  const plainBytes = TEXT_ENCODER.encode(`${apiPath}-36cd479b6b5-${text}-36cd479b6b5-${digest}`);
  const pad = 16 - (plainBytes.length % 16);
  const padded = new Uint8Array(plainBytes.length + pad);
  padded.set(plainBytes, 0);
  padded.fill(pad, plainBytes.length);

  const out = new Uint8Array(padded.length);
  for (let off = 0; off < padded.length; off += 16) {
    aesEncryptBlock(padded, off, out, off, EAPI_ROUND_KEYS);
  }
  let hex = '';
  for (let i = 0; i < out.length; i += 1) hex += out[i].toString(16).padStart(2, '0');
  return hex.toUpperCase();
}

/* ==================== SECURITY HELPERS & IN-MEMORY STATE ==================== */
const trackCache = new Map();       // key: `${id}:${level}:${hasCookie}` -> { data, expiresAt }
const ipWindowMap = new Map();      // key: ip -> number[] timestamps within 60s
let allowlistState = { ids: new Set(), fetchedAt: 0, source: 'none' };

export function normalizeCookie(raw) {
  const trimmed = String(raw ?? '').trim();
  if (!trimmed) return '';
  if (trimmed.includes('=')) return trimmed;
  return `MUSIC_U=${trimmed}`;
}

export function sanitizeText(input, secretCookie = '') {
  let msg = String(input ?? '');
  msg = msg.replace(/(MUSIC_U|__csrf|NMTID)=[^;\s"'&,)]+/gi, '$1=[REDACTED]');
  if (secretCookie) {
    msg = msg.split(secretCookie).join('[REDACTED]');
    const m = secretCookie.match(/MUSIC_U=([^;\s]+)/i);
    if (m?.[1] && m[1].length >= 6) msg = msg.split(m[1]).join('[REDACTED]');
  }
  msg = msg.replace(/\b[A-Fa-f0-9]{40,}\b/g, '[REDACTED_HEX]');
  return msg;
}

function parseCsvSet(raw, fallback = []) {
  const list = String(raw ?? '')
    .split(',')
    .map((s) => s.trim())
    .filter(Boolean);
  return new Set(list.length ? list : fallback);
}

function getAllowedOrigins(env) {
  const origins = parseCsvSet(env?.ALLOWED_ORIGINS, DEFAULT_ALLOWED_ORIGINS);
  if (String(env?.ALLOW_LOCALHOST ?? '').toLowerCase() === 'true' || env?.ALLOW_LOCALHOST === '1') {
    for (const o of LOCALHOST_ORIGINS) origins.add(o);
  }
  return origins;
}

export function extractSongIdsFromMusicDataJs(jsText) {
  const ids = new Set();
  const str = String(jsText ?? '');
  // Match song objects in SITE_MUSIC ("id": "1325711115", ... "url": "https://music.163.com/#/song?id=1325711115")
  const songUrlRegex = /music\.163\.com\/#\/song\?id=(\d{4,14})/g;
  let m;
  while ((m = songUrlRegex.exec(str)) !== null) {
    ids.add(m[1]);
  }
  return ids;
}

async function getAllowlist(env, forceRefresh = false) {
  const staticIds = parseCsvSet(env?.ALLOWED_IDS, []);
  const now = Date.now();
  const sourceUrl = String(env?.ALLOWLIST_SOURCE_URL ?? DEFAULT_ALLOWLIST_URL).trim();

  if (sourceUrl && (forceRefresh || !allowlistState.fetchedAt || now - allowlistState.fetchedAt > ALLOWLIST_CACHE_TTL_MS)) {
    try {
      const controller = new AbortController();
      const timer = setTimeout(() => controller.abort(), 5000);
      const res = await fetch(sourceUrl, {
        signal: controller.signal,
        headers: { 'User-Agent': '233wr-music-proxy/1.0' },
      });
      clearTimeout(timer);
      if (res.ok) {
        const text = await res.text();
        const remoteIds = extractSongIdsFromMusicDataJs(text);
        if (remoteIds.size > 0) {
          allowlistState = { ids: remoteIds, fetchedAt: now, source: 'remote' };
        }
      }
    } catch {
      // Preserve last known good remote allowlist on transient fetch failure
      if (!allowlistState.fetchedAt) allowlistState.fetchedAt = now - ALLOWLIST_CACHE_TTL_MS + 30000;
    }
  }

  const merged = new Set([...allowlistState.ids, ...staticIds]);
  return merged;
}

function checkRateLimit(ip, maxPerMin) {
  const now = Date.now();
  const cutoff = now - 60000;
  let hits = ipWindowMap.get(ip);
  if (!hits) {
    hits = [];
    ipWindowMap.set(ip, hits);
  }
  while (hits.length > 0 && hits[0] < cutoff) hits.shift();
  if (hits.length >= maxPerMin) {
    const retryAfterSec = Math.max(1, Math.ceil((hits[0] + 60000 - now) / 1000));
    return { allowed: false, retryAfterSec };
  }
  hits.push(now);
  if (ipWindowMap.size > 1000) {
    for (const [k, arr] of ipWindowMap.entries()) {
      if (!arr.length || arr[arr.length - 1] < cutoff) ipWindowMap.delete(k);
    }
  }
  return { allowed: true, retryAfterSec: 0 };
}

function buildCorsHeaders(origin, allowedOrigins) {
  const headers = {
    'Vary': 'Origin',
    'X-Content-Type-Options': 'nosniff',
    'Referrer-Policy': 'no-referrer',
    'Cache-Control': 'no-store',
  };
  if (origin && allowedOrigins.has(origin)) {
    headers['Access-Control-Allow-Origin'] = origin;
    headers['Access-Control-Allow-Methods'] = 'GET, OPTIONS';
    headers['Access-Control-Allow-Headers'] = 'Content-Type';
    headers['Access-Control-Max-Age'] = '600';
  }
  return headers;
}

function jsonResponse(body, status, extraHeaders = {}) {
  return new Response(JSON.stringify(body), {
    status,
    headers: {
      'Content-Type': 'application/json; charset=utf-8',
      ...extraHeaders,
    },
  });
}

async function fetchNeteaseTrackUrl(songId, level, cookie) {
  const apiPath = '/api/song/enhance/player/url/v1';
  const payload = {
    ids: `[${songId}]`,
    level,
    encodeType: 'mp3',
    header: JSON.stringify({
      os: 'pc',
      appver: '2.9.7',
      osver: '',
      channel: 'netease',
    }),
  };
  const params = eapiEncrypt(apiPath, payload);
  const headers = {
    'Content-Type': 'application/x-www-form-urlencoded',
    'User-Agent': 'Mozilla/5.0 (Windows NT 10.0; Win64; x64) AppleWebKit/537.36 (KHTML, like Gecko) Chrome/126.0.0.0 Safari/537.36',
    'Referer': 'https://music.163.com/',
  };
  if (cookie) headers['Cookie'] = cookie;

  const controller = new AbortController();
  const timer = setTimeout(() => controller.abort(), 7000);
  const res = await fetch('https://interface3.music.163.com/eapi/song/enhance/player/url/v1', {
    method: 'POST',
    headers,
    body: 'params=' + encodeURIComponent(params),
    signal: controller.signal,
  });
  clearTimeout(timer);

  if (!res.ok) throw new Error(`upstream_http_${res.status}`);
  const json = await res.json();
  if (Number(json?.code) !== 200) throw new Error(`upstream_code_${json?.code ?? 'unknown'}`);
  const item = Array.isArray(json?.data) ? json.data[0] : null;
  if (!item || !item.url) return null;

  const httpsUrl = String(item.url).replace(/^http:\/\//i, 'https://');
  return {
    id: String(songId),
    url: httpsUrl,
    br: Number(item.br) || 128000,
    time: Number(item.time) || 0,
    type: String(item.type || 'mp3').toLowerCase(),
    isTrial: Boolean(item.freeTrialInfo && (item.freeTrialInfo.end > item.freeTrialInfo.start)),
    fee: Number(item.fee) || 0,
  };
}

/**
 * Main Fetch-API handler (works directly in Cloudflare Workers, Deno, Bun, and Node/Vercel adapters).
 * @param {Request} request
 * @param {Record<string, string | undefined>} env
 * @returns {Promise<Response>}
 */
export async function handleProxyRequest(request, env = {}) {
  const url = new URL(request.url);
  const origin = request.headers.get('origin') || '';
  const allowedOrigins = getAllowedOrigins(env);
  const corsHeaders = buildCorsHeaders(origin, allowedOrigins);

  if (request.method === 'OPTIONS') {
    if (origin && !allowedOrigins.has(origin)) {
      return jsonResponse({ ok: false, error: 'origin_not_allowed' }, 403, corsHeaders);
    }
    return new Response(null, { status: 204, headers: corsHeaders });
  }

  if (request.method !== 'GET') {
    return jsonResponse({ ok: false, error: 'method_not_allowed' }, 405, corsHeaders);
  }

  // Strict Origin check on browser cross-origin calls
  if (origin && !allowedOrigins.has(origin)) {
    return jsonResponse({ ok: false, error: 'origin_not_allowed' }, 403, corsHeaders);
  }

  const cookie = normalizeCookie(env?.NETEASE_COOKIE);
  const pathname = url.pathname.replace(/\/+$/, '') || '/';

  // 1. Safe Health Check (never leaks secret values!)
  if (pathname === '/api/health' || pathname === '/health') {
    const allowlist = await getAllowlist(env, false);
    return jsonResponse({
      ok: true,
      service: '233wr-music-proxy',
      mode: cookie ? 'cookie-enabled' : 'anonymous',
      allowlistCount: allowlist.size,
      cachedTracks: trackCache.size,
    }, 200, { ...corsHeaders, 'Cache-Control': 'public, max-age=60' });
  }

  // 2. Single Read-Only Track Endpoint
  if (pathname !== '/api/track' && pathname !== '/track') {
    return jsonResponse({ ok: false, error: 'not_found' }, 404, corsHeaders);
  }

  // Per-IP Rate Limiting
  const ip =
    request.headers.get('cf-connecting-ip') ||
    (request.headers.get('x-forwarded-for') || '').split(',')[0].trim() ||
    'unknown';
  const maxPerMin = Math.max(5, Math.min(120, Number(env?.RATE_LIMIT_PER_MIN) || 24));
  const rl = checkRateLimit(ip, maxPerMin);
  if (!rl.allowed) {
    return jsonResponse(
      { ok: false, error: 'rate_limited', retryAfter: rl.retryAfterSec },
      429,
      { ...corsHeaders, 'Retry-After': String(rl.retryAfterSec) }
    );
  }

  const songId = String(url.searchParams.get('id') || '').trim();
  if (!/^\d{4,14}$/.test(songId)) {
    return jsonResponse({ ok: false, error: 'invalid_track_id' }, 400, corsHeaders);
  }

  // Lock 2: Song-ID Allowlist Check (prevents arbitrary VIP hijacking!)
  let allowlist = await getAllowlist(env, false);
  if (!allowlist.has(songId)) {
    // One-time refresh in case music-data.js just synced a brand-new favorite
    if (Date.now() - allowlistState.fetchedAt > 30000) {
      allowlist = await getAllowlist(env, true);
    }
  }
  if (!allowlist.has(songId)) {
    return jsonResponse({ ok: false, error: 'track_not_in_allowlist' }, 403, corsHeaders);
  }

  // Lock 4: Quality Cap (never lossless/hires)
  const rawMaxLevel = String(env?.MAX_LEVEL || (cookie ? 'exhigh' : 'standard')).toLowerCase();
  const maxLevel = ALLOWED_LEVELS.has(rawMaxLevel) ? rawMaxLevel : 'standard';
  const requestedLevel = String(url.searchParams.get('level') || maxLevel).toLowerCase();
  const levelRank = { standard: 1, higher: 2, exhigh: 3 };
  const effectiveLevel =
    ALLOWED_LEVELS.has(requestedLevel) && levelRank[requestedLevel] <= levelRank[maxLevel]
      ? requestedLevel
      : maxLevel;

  // Lock 4b: 10-Min Edge Memory Cache (drastically lowers NetEase Cookie call frequency!)
  const cacheKey = `${songId}:${effectiveLevel}:${cookie ? 'c' : 'a'}`;
  const now = Date.now();
  const cachedEntry = trackCache.get(cacheKey);
  if (cachedEntry && cachedEntry.expiresAt > now) {
    return jsonResponse(
      { ...cachedEntry.data, cached: true, expiresAt: cachedEntry.expiresAt },
      200,
      { ...corsHeaders, 'Cache-Control': 'private, max-age=180' }
    );
  }

  try {
    let resolved = await fetchNeteaseTrackUrl(songId, effectiveLevel, cookie);
    // Graceful anonymous fallback if cookie expired or higher bitrate unavailable
    if (!resolved && cookie) {
      resolved = await fetchNeteaseTrackUrl(songId, 'standard', '');
    }
    if (!resolved || !resolved.url) {
      return jsonResponse({ ok: false, error: 'track_unavailable' }, 404, corsHeaders);
    }

    const expiresAt = now + URL_CACHE_TTL_MS;
    const payload = {
      ok: true,
      id: resolved.id,
      url: resolved.url,
      br: resolved.br,
      time: resolved.time,
      type: resolved.type,
      isTrial: resolved.isTrial,
      source: cookie ? 'proxy' : 'proxy-anon',
    };
    if (trackCache.size >= 120) {
      const oldest = trackCache.keys().next().value;
      if (oldest !== undefined) trackCache.delete(oldest);
    }
    trackCache.set(cacheKey, { data: payload, expiresAt });

    return jsonResponse(
      { ...payload, cached: false, expiresAt },
      200,
      { ...corsHeaders, 'Cache-Control': 'private, max-age=180' }
    );
  } catch (err) {
    // Lock 3b: Strict error redaction — never leak cookie or internal details
    const safeReason = sanitizeText(err?.message || 'upstream_error', cookie);
    return jsonResponse(
      { ok: false, error: 'upstream_unavailable', detail: safeReason.slice(0, 48) },
      502,
      corsHeaders
    );
  }
}

export function __resetProxyStateForTest() {
  trackCache.clear();
  ipWindowMap.clear();
  allowlistState = { ids: new Set(), fetchedAt: 0, source: 'none' };
}
