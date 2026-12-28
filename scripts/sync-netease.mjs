import fs from 'node:fs';
import path from 'node:path';
import { createRequire } from 'node:module';
import { fileURLToPath, pathToFileURL } from 'node:url';

const __filename = fileURLToPath(import.meta.url);
const __dirname = path.dirname(__filename);
const PROJECT_ROOT = path.resolve(__dirname, '..');
const OUTPUT_FILE = path.join(PROJECT_ROOT, 'music-data.js');

const GLOW_PALETTE = [
  'rgba(244, 63, 94, 0.34)',
  'rgba(99, 102, 241, 0.34)',
  'rgba(6, 182, 212, 0.34)',
  'rgba(245, 158, 11, 0.34)',
  'rgba(139, 92, 246, 0.34)',
  'rgba(20, 184, 166, 0.34)',
  'rgba(236, 72, 153, 0.34)',
  'rgba(249, 115, 22, 0.34)',
  'rgba(16, 185, 129, 0.34)',
  'rgba(14, 165, 233, 0.34)',
  'rgba(59, 130, 246, 0.34)',
  'rgba(168, 85, 247, 0.34)',
];

/**
 * Normalizes a NetEase cookie or raw MUSIC_U token without ever logging it.
 * @param {string} raw
 * @returns {string}
 */
export function normalizeCookie(raw) {
  const trimmed = String(raw ?? '').trim();
  if (!trimmed) return '';
  if (trimmed.includes('=')) return trimmed;
  return `MUSIC_U=${trimmed}`;
}

/**
 * Upgrades NetEase image URLs to HTTPS and enforces a square ?param=NxN query.
 * @param {string} url
 * @param {number} [size=240]
 * @returns {string}
 */
export function normalizeImgUrl(url, size = 240) {
  const trimmed = String(url ?? '').trim();
  if (!trimmed) return '';
  const httpsUrl = trimmed.startsWith('//')
    ? `https:${trimmed}`
    : trimmed.replace(/^http:\/\//i, 'https://');
  const stripped = httpsUrl
    .replace(/\?param=[^&#]*&/i, '?')
    .replace(/[?&]param=[^&#]*/gi, '')
    .replace(/\?$/, '');
  const sep = stripped.includes('?') ? '&' : '?';
  return `${stripped}${sep}param=${size}y${size}`;
}

/**
 * Converts millisecond duration to m:ss (e.g. 260000 -> "4:20", 0 or invalid -> "").
 * @param {number|string} ms
 * @returns {string}
 */
export function formatDuration(ms) {
  const num = Number(ms);
  if (!Number.isFinite(num) || num <= 0) return '';
  const totalSeconds = Math.floor(num / 1000);
  if (totalSeconds <= 0) return '';
  const minutes = Math.floor(totalSeconds / 60);
  const seconds = totalSeconds % 60;
  return `${minutes}:${String(seconds).padStart(2, '0')}`;
}

/**
 * Deterministically picks a dark-friendly rgba ambient glow color for a track ID.
 * @param {string|number} id
 * @returns {string}
 */
export function pickGlow(id) {
  const str = String(id ?? '');
  let hash = 2166136261;
  for (let i = 0; i < str.length; i += 1) {
    hash ^= str.charCodeAt(i);
    hash = Math.imul(hash, 16777619);
  }
  const index = (hash >>> 0) % GLOW_PALETTE.length;
  return GLOW_PALETTE[index];
}

/**
 * Formats a Date into "YYYY-MM-DD HH:mm" in UTC+8 (Beijing Time).
 * @param {Date} [date=new Date()]
 * @returns {string}
 */
export function formatUpdatedAtUtc8(date = new Date()) {
  const utc8Ms = date.getTime() + 8 * 60 * 60 * 1000;
  return new Date(utc8Ms).toISOString().slice(0, 16).replace('T', ' ');
}

function extractArtists(song) {
  const rawArtists = Array.isArray(song?.ar)
    ? song.ar
    : Array.isArray(song?.artists)
      ? song.artists
      : [];
  const names = rawArtists
    .map((a) => String(a?.name ?? '').trim())
    .filter(Boolean);
  if (names.length > 0) return names.join(' / ');
  if (typeof song?.artist === 'string' && song.artist.trim()) {
    return song.artist.trim();
  }
  return '未知音乐人';
}

/**
 * Maps a raw NetEase song object into the Task 1 Track contract.
 * @param {object} song
 * @returns {object|null}
 */
export function mapTrack(song) {
  if (!song || song.id == null) return null;
  const id = String(song.id);
  const albumObj = song.al || song.album || {};
  const rawCover =
    albumObj.picUrl || song.picUrl || song.cover || '';
  const rawDuration = song.dt ?? song.duration ?? 0;

  return {
    id,
    name: String(song.name ?? '').trim() || '未知曲目',
    artist: extractArtists(song),
    album: String(albumObj.name ?? song.albumName ?? '').trim(),
    duration: formatDuration(rawDuration),
    cover: normalizeImgUrl(rawCover, 240),
    glow: pickGlow(id),
    url: `https://music.163.com/#/song?id=${id}`,
  };
}

/**
 * Normalizes integer counts into 4 integer percentages summing to exactly 100
 * using the largest-remainder (Hamilton) method.
 * @param {Array<{label: string, count: number}>} buckets
 * @returns {Array<{label: string, pct: number}>}
 */
function normalizeTo100(buckets) {
  const total = buckets.reduce((sum, b) => sum + Math.max(0, b.count), 0);
  if (total <= 0) {
    return buckets.map((b, idx) => ({
      label: b.label,
      pct: idx === 0 ? 100 : 0,
    }));
  }

  const exact = buckets.map((b) => {
    const raw = (Math.max(0, b.count) / total) * 100;
    const floor = Math.floor(raw);
    return {
      label: b.label,
      floor,
      remainder: raw - floor,
    };
  });

  let remaining = 100 - exact.reduce((sum, item) => sum + item.floor, 0);
  const byRemainder = exact
    .map((item, idx) => ({ idx, remainder: item.remainder }))
    .sort((a, b) => b.remainder - a.remainder);

  for (let i = 0; i < remaining; i += 1) {
    exact[byRemainder[i % byRemainder.length].idx].floor += 1;
  }

  return exact.map((item) => ({ label: item.label, pct: item.floor }));
}

/**
 * Builds 4 non-fabricated listening-distribution bars summing to 100.
 * Uses real song tags/genres when present; otherwise computes transparent
 * listening-profile buckets from artist concentration, collaborations, and popularity.
 * @param {Array<object>} songs
 * @param {Array<object>} [topArtists=[]]
 * @returns {Array<{label: string, pct: number}>}
 */
export function buildStylesDistribution(songs = [], topArtists = []) {
  const list = Array.isArray(songs) ? songs.filter(Boolean) : [];
  if (list.length === 0) {
    return [
      { label: '常听音乐人', pct: 25 },
      { label: '高热流行曲', pct: 25 },
      { label: '小众与独立', pct: 25 },
      { label: '多人合作曲', pct: 25 },
    ];
  }

  // If real genre/style tags exist on the majority of tracks, aggregate them directly.
  const tagged = list
    .map((s) => String(s.genre || s.style || s.tag || '').trim())
    .filter(Boolean);
  if (tagged.length >= Math.ceil(list.length * 0.5)) {
    const counts = new Map();
    for (const tag of tagged) {
      counts.set(tag, (counts.get(tag) || 0) + 1);
    }
    const sorted = [...counts.entries()].sort((a, b) => b[1] - a[1]);
    const topThree = sorted.slice(0, 3).map(([label, count]) => ({ label, count }));
    const otherCount = sorted.slice(3).reduce((acc, [, c]) => acc + c, 0);
    const buckets = [...topThree];
    while (buckets.length < 3) {
      buckets.push({ label: `风格样本 ${buckets.length + 1}`, count: 0 });
    }
    buckets.push({ label: '其他曲风', count: otherCount });
    return normalizeTo100(buckets);
  }

  const topArtistIds = new Set(
    (Array.isArray(topArtists) ? topArtists : [])
      .map((a) => String(a?.id ?? '').trim())
      .filter(Boolean)
  );
  const topArtistNames = new Set(
    (Array.isArray(topArtists) ? topArtists : [])
      .map((a) => String(a?.name ?? '').trim())
      .filter(Boolean)
  );

  const buckets = [
    { label: '常听音乐人', count: 0 },
    { label: '多人合作曲', count: 0 },
    { label: '高热流行曲', count: 0 },
    { label: '小众与探索', count: 0 },
  ];

  for (const song of list) {
    const artists = Array.isArray(song.ar)
      ? song.ar
      : Array.isArray(song.artists)
        ? song.artists
        : [];
    const primaryId = String(artists[0]?.id ?? '').trim();
    const primaryName = String(artists[0]?.name ?? '').trim();
    const artistStr = String(song.artist ?? '').trim();

    const isTopArtist =
      (primaryId && topArtistIds.has(primaryId)) ||
      (primaryName && topArtistNames.has(primaryName)) ||
      (artistStr &&
        artistStr.split('/').some((part) => topArtistNames.has(part.trim())));

    const isCollab =
      artists.length > 1 || (artistStr.includes(' / ') && artistStr.split(' / ').length > 1);

    const pop = song.pop != null ? Number(song.pop) : NaN;
    const isHighPop = Number.isFinite(pop) ? pop >= 80 : Boolean(song.playCount > 0);

    if (isTopArtist) {
      buckets[0].count += 1;
    } else if (isCollab) {
      buckets[1].count += 1;
    } else if (isHighPop) {
      buckets[2].count += 1;
    } else {
      buckets[3].count += 1;
    }
  }

  return normalizeTo100(buckets);
}

/**
 * Extracts a numeric NetEase API code from a response or rejection object.
 * @param {unknown} res
 * @returns {number|null}
 */
export function getApiCode(res) {
  const raw = res?.body?.code ?? res?.code;
  if (raw == null || raw === '') return null;
  const num = Number(raw);
  return Number.isFinite(num) ? num : null;
}

/**
 * Checks whether an API response or error indicates an invalid/expired NetEase cookie (code/status 301).
 * @param {unknown} res
 * @returns {boolean}
 */
export function isAuthExpiredResponse(res) {
  const status = Number(res?.status ?? res?.statusCode);
  const code = getApiCode(res);
  return status === 301 || code === 301;
}

/**
 * Strips any cookie-like or token-like fragments from error messages before logging.
 * Cleanly formats plain API rejection objects instead of "[object Object]".
 * @param {unknown} err
 * @returns {string}
 */
export function safeErrorMessage(err) {
  let msg;
  if (err instanceof Error) {
    msg = err.message;
  } else if (err && typeof err === 'object') {
    const status = err.status ?? err.statusCode;
    const body = err.body && typeof err.body === 'object' ? err.body : null;
    const code = body?.code ?? err.code;
    const text = body?.message || body?.msg || err.message || err.msg || '';
    const parts = [];
    if (status != null) parts.push(`status=${status}`);
    if (code != null) parts.push(`code=${code}`);
    if (text) parts.push(String(text).trim());
    if (parts.length > 0) {
      msg = parts.join(' ');
    } else {
      try {
        msg = JSON.stringify(err);
      } catch {
        msg = 'Unknown error object';
      }
    }
  } else {
    msg = String(err ?? 'Unknown error');
  }
  msg = msg.replace(/("cookie"\s*:\s*")[^"]*(")/gi, '$1[REDACTED]$2');
  msg = msg.replace(/(MUSIC_U|__csrf|NMTID)=[^;\s"'&,)]+/gi, '$1=[REDACTED]');
  const rawEnvCookie = String(process.env.NETEASE_COOKIE ?? '').trim();
  if (rawEnvCookie) {
    msg = msg.split(rawEnvCookie).join('[REDACTED]');
  }
  const normalizedEnvCookie = normalizeCookie(rawEnvCookie);
  if (normalizedEnvCookie) {
    msg = msg.split(normalizedEnvCookie).join('[REDACTED]');
  }
  const tokenMatch = normalizedEnvCookie.match(/MUSIC_U=([^;\s]+)/i);
  if (tokenMatch?.[1] && tokenMatch[1].length >= 6) {
    msg = msg.split(tokenMatch[1]).join('[REDACTED]');
  }
  msg = msg.replace(/\b[A-Za-z0-9+/=_-]{32,}\b/g, '[REDACTED_TOKEN]');
  return msg;
}

/**
 * Loads @neteasecloudmusicapienhanced/api via createRequire so NODE_PATH works in ESM.
 * @returns {Promise<object|null>}
 */
async function loadNeteaseApi() {
  const require = createRequire(import.meta.url);
  const pkgName = '@neteasecloudmusicapienhanced/api';

  try {
    return require(pkgName);
  } catch {
    // Fall through to explicit NODE_PATH / /tmp/netease-sync resolution
  }

  const candidateRoots = [
    ...(process.env.NODE_PATH ? process.env.NODE_PATH.split(path.delimiter) : []),
    '/tmp/netease-sync/node_modules',
  ]
    .map((p) => p.trim())
    .filter(Boolean);

  for (const root of candidateRoots) {
    const pkgDir = path.join(root, pkgName);
    if (!fs.existsSync(pkgDir)) continue;
    try {
      return require(pkgDir);
    } catch {
      try {
        const entry = require.resolve(pkgDir);
        const mod = await import(pathToFileURL(entry).href);
        return mod.default ?? mod;
      } catch {
        // Try next candidate
      }
    }
  }

  try {
    const mod = await import(pkgName);
    return mod.default ?? mod;
  } catch {
    return null;
  }
}

function unwrapRecentSong(item) {
  return item?.data || item?.song || item || null;
}

function unwrapRecordItem(item) {
  const rawPlay = Number(item?.playCount ?? 0);
  const rawScore = Number(item?.score ?? 0);
  return {
    playCount: Number.isFinite(rawPlay) && rawPlay > 0 ? rawPlay : 0,
    rawScore: Number.isFinite(rawScore) && rawScore > 0 ? rawScore : 0,
    song: item?.song || item?.data || item,
  };
}

/**
 * Deduplicates user_record items by song ID (keeping first/highest-ranked occurrence)
 * and builds ranked topSongs with strict playCount precedence over [0, 100] rawScore.
 * @param {Array<object>} allData
 * @param {number} [limit=6]
 * @returns {{ topSongs: Array<object>, rawTopSongs: Array<object> }}
 */
export function buildTopSongs(allData, limit = 6) {
  if (!Array.isArray(allData) || allData.length === 0) {
    return { topSongs: [], rawTopSongs: [] };
  }
  const seen = new Set();
  const deduped = [];
  for (const item of allData) {
    const entry = unwrapRecordItem(item);
    if (entry.song?.id == null) continue;
    const id = String(entry.song.id);
    if (seen.has(id)) continue;
    seen.add(id);
    deduped.push(entry);
    if (deduped.length >= limit) break;
  }

  const maxPlay = Math.max(0, ...deduped.map((x) => x.playCount));
  let prevScore = 1;
  const rawTopSongs = [];
  const topSongs = deduped.map((entry, idx) => {
    rawTopSongs.push(entry.song);
    const mapped = mapTrack(entry.song);
    let rawNormalized;
    if (maxPlay > 0 && entry.playCount > 0) {
      rawNormalized = entry.playCount / maxPlay;
    } else if (entry.rawScore > 0) {
      rawNormalized = Math.min(1, entry.rawScore / 100);
    } else {
      rawNormalized = Math.max(0.1, 1 - idx * 0.12);
    }
    const clamped = Math.max(0.01, Math.min(1, Number(rawNormalized.toFixed(2))));
    const score = Math.min(prevScore, clamped);
    prevScore = score;
    return {
      ...mapped,
      playCount: entry.playCount,
      score,
    };
  });

  return { topSongs, rawTopSongs };
}

function aggregateTopArtists(rawSongs, limit = 4) {
  const map = new Map();
  for (const song of rawSongs) {
    const artists = Array.isArray(song?.ar)
      ? song.ar
      : Array.isArray(song?.artists)
        ? song.artists
        : [];
    for (const artist of artists) {
      if (!artist || artist.id == null) continue;
      const id = String(artist.id);
      const name = String(artist.name ?? '').trim();
      if (!name) continue;
      const existing = map.get(id);
      const avatar = normalizeImgUrl(artist.picUrl || artist.img1v1Url || '', 120);
      if (existing) {
        existing.count += 1;
        if (!existing.avatar && avatar) existing.avatar = avatar;
      } else {
        map.set(id, {
          id,
          name,
          count: 1,
          avatar,
          url: `https://music.163.com/#/artist?id=${id}`,
        });
      }
    }
  }
  return [...map.values()]
    .sort((a, b) => b.count - a.count)
    .slice(0, limit);
}

function dedupeById(items) {
  const seen = new Set();
  const result = [];
  for (const item of items) {
    if (!item || !item.id || seen.has(item.id)) continue;
    seen.add(item.id);
    result.push(item);
  }
  return result;
}

function formatMusicDataJs(payload) {
  const header = [
    '/**',
    ' * 网易云音乐「My Favorite」数据契约（由 GitHub Actions 自动同步生成）',
    ' *',
    ' * 字段规范：',
    ' * - synced:     boolean，true 表示已由同步脚本写入真实数据',
    ' * - updatedAt:  string，最近同步时间戳（YYYY-MM-DD HH:mm UTC+8）',
    ' * - profile:    { uid: string, nickname: string }',
    ' * - recent:     最多 6 条 Track（最近听过）',
    ' * - topSongs:   最多 6 条 RankedTrack（听歌排行，含 playCount 与 (0, 1] 单调非递增 score）',
    ' * - daily:      最多 6 条 DailyTrack（每日推荐，含推荐理由 reason）',
    ' * - wall:       最多 15 条 WallTrack（唱片墙展示）',
    ' * - topArtists: 最多 4 条 ArtistStat（常听音乐人统计）',
    ' * - styles:     4 条 StyleStat（分布占比，pct 之和为 100）',
    ' */',
  ].join('\n');

  return `${header}\nwindow.SITE_MUSIC = ${JSON.stringify(payload, null, 2)};\n`;
}

async function runSync() {
  const isDryRun = process.argv.includes('--dry-run');
  const cookie = normalizeCookie(process.env.NETEASE_COOKIE);
  let uid = String(process.env.NETEASE_UID ?? '').trim();

  if (!cookie) {
    console.log(
      '[sync-netease] NETEASE_COOKIE is not configured. Skipping sync and preserving existing music-data.js.'
    );
    console.log(
      '[sync-netease] Setup hint: add NETEASE_COOKIE (and optional NETEASE_UID) in GitHub Repository Secrets to enable automated sync.'
    );
    return;
  }

  const api = await loadNeteaseApi();
  if (!api) {
    console.warn(
      '[sync-netease] Module "@neteasecloudmusicapienhanced/api" was not found (checked require, NODE_PATH, and /tmp/netease-sync/node_modules).'
    );
    console.warn(
      '[sync-netease] Hint: install ephemerally via "npm --prefix /tmp/netease-sync install --no-save @neteasecloudmusicapienhanced/api". Preserving existing music-data.js.'
    );
    return;
  }

  let nickname = '233wr';
  let cookieAuthFailed = false;

  // 1. Discover UID & nickname from login_status / user_detail
  try {
    if (typeof api.login_status === 'function') {
      const res = await api.login_status({ cookie });
      const data = res?.body?.data && typeof res.body.data === 'object' ? res.body.data : res?.body;
      const profile = data?.profile || res?.body?.profile;
      const account = data?.account || res?.body?.account;
      const dataCode = Number(data?.code);
      if (isAuthExpiredResponse(res) || dataCode === 301) {
        cookieAuthFailed = true;
      } else if (profile?.userId != null || account?.id != null) {
        if (!uid) uid = String(profile?.userId ?? account?.id);
        if (profile?.nickname) nickname = String(profile.nickname);
      } else {
        cookieAuthFailed = true;
      }
    }
  } catch (err) {
    if (isAuthExpiredResponse(err)) cookieAuthFailed = true;
    console.warn(`[sync-netease] login_status failed: ${safeErrorMessage(err)}`);
  }

  if (uid && typeof api.user_detail === 'function') {
    try {
      const res = await api.user_detail({ uid, cookie });
      if (isAuthExpiredResponse(res)) {
        cookieAuthFailed = true;
      } else {
        const profile = res?.body?.profile;
        if (profile?.nickname) nickname = String(profile.nickname);
      }
    } catch (err) {
      if (isAuthExpiredResponse(err)) cookieAuthFailed = true;
      console.warn(`[sync-netease] user_detail failed: ${safeErrorMessage(err)}`);
    }
  }

  // 2. Fetch recent songs (up to 6)
  let rawRecentSongs = [];
  if (typeof api.record_recent_song === 'function') {
    try {
      const res = await api.record_recent_song({ limit: 6, cookie });
      if (isAuthExpiredResponse(res)) {
        cookieAuthFailed = true;
      } else {
        const list = res?.body?.data?.list;
        if (Array.isArray(list)) {
          rawRecentSongs = list.map(unwrapRecentSong).filter(Boolean).slice(0, 6);
        }
      }
    } catch (err) {
      if (isAuthExpiredResponse(err)) cookieAuthFailed = true;
      console.warn(`[sync-netease] record_recent_song failed: ${safeErrorMessage(err)}`);
    }
  }

  // 3. Fetch all-time top songs (up to 6)
  let topSongs = [];
  let rawTopSongs = [];
  if (uid && typeof api.user_record === 'function') {
    try {
      const res = await api.user_record({ uid, type: 0, cookie });
      if (isAuthExpiredResponse(res)) {
        cookieAuthFailed = true;
      } else {
        const allData = res?.body?.allData || res?.body?.weekData;
        if (Array.isArray(allData)) {
          const built = buildTopSongs(allData, 6);
          topSongs = built.topSongs;
          rawTopSongs = built.rawTopSongs;
        }
      }
    } catch (err) {
      if (isAuthExpiredResponse(err)) cookieAuthFailed = true;
      console.warn(`[sync-netease] user_record(type=0) failed: ${safeErrorMessage(err)}`);
    }
  }

  // 4. Fetch daily recommendations (up to 6)
  let daily = [];
  const rawDailySongs = [];
  if (typeof api.recommend_songs === 'function') {
    try {
      const res = await api.recommend_songs({ cookie });
      if (isAuthExpiredResponse(res)) {
        cookieAuthFailed = true;
      } else {
        const songs = res?.body?.data?.dailySongs || res?.body?.recommend;
        const reasonMap = new Map();
        const reasons = res?.body?.data?.recommendReasons;
        if (Array.isArray(reasons)) {
          for (const r of reasons) {
            if (r?.songId != null && r?.reason) {
              reasonMap.set(String(r.songId), String(r.reason).trim());
            }
          }
        }
        if (Array.isArray(songs)) {
          for (const song of songs.slice(0, 6)) {
            const mapped = mapTrack(song);
            if (!mapped) continue;
            rawDailySongs.push(song);
            const reason =
              reasonMap.get(mapped.id) ||
              String(song.reason || song.algReason || '').trim() ||
              '每日个性推荐';
            daily.push({
              ...mapped,
              reason,
            });
          }
        }
      }
    } catch (err) {
      if (isAuthExpiredResponse(err)) cookieAuthFailed = true;
      console.warn(`[sync-netease] recommend_songs failed: ${safeErrorMessage(err)}`);
    }
  }

  // 5. Fetch weekly record -> up to 15 unique wall tracks + aggregated topArtists
  let rawWeekSongs = [];
  if (uid && typeof api.user_record === 'function') {
    try {
      const res = await api.user_record({ uid, type: 1, cookie });
      if (isAuthExpiredResponse(res)) {
        cookieAuthFailed = true;
      } else {
        const weekData = res?.body?.weekData || res?.body?.allData;
        if (Array.isArray(weekData)) {
          rawWeekSongs = weekData
            .map((item) => item?.song || item?.data || item)
            .filter((s) => s && s.id != null);
        }
      }
    } catch (err) {
      if (isAuthExpiredResponse(err)) cookieAuthFailed = true;
      console.warn(`[sync-netease] user_record(type=1) failed: ${safeErrorMessage(err)}`);
    }
  }

  const hasAuthTracks =
    rawRecentSongs.length > 0 ||
    topSongs.length > 0 ||
    daily.length > 0 ||
    rawWeekSongs.length > 0;

  if (cookieAuthFailed) {
    if (!hasAuthTracks) {
      console.warn(
        '::warning::NetEase cookie appears invalid or expired (code 301 / unauthenticated). Existing music-data.js preserved untouched — please refresh NETEASE_COOKIE in GitHub Repo Secrets.'
      );
      return;
    }
    console.warn(
      '::warning::Some NetEase endpoints reported code 301 / unauthenticated — please refresh NETEASE_COOKIE in GitHub Repo Secrets. Skipping public playlist fallback.'
    );
  }

  // 6. Fallback to user's liked playlist only when auth did not fail and privacy settings hid records
  if (!cookieAuthFailed && (rawRecentSongs.length === 0 || rawWeekSongs.length === 0) && uid) {
    if (typeof api.user_playlist === 'function' && typeof api.playlist_track_all === 'function') {
      try {
        const plRes = await api.user_playlist({ uid, limit: 2, cookie });
        if (isAuthExpiredResponse(plRes)) {
          cookieAuthFailed = true;
        } else {
          const playlists = plRes?.body?.playlist;
          if (Array.isArray(playlists) && playlists.length > 0) {
            const likedPlaylist =
              playlists.find((p) => p?.specialType === 5) || playlists[0];
            if (likedPlaylist?.id != null) {
              const tracksRes = await api.playlist_track_all({
                id: likedPlaylist.id,
                limit: 15,
                cookie,
              });
              if (isAuthExpiredResponse(tracksRes)) {
                cookieAuthFailed = true;
              } else {
                const likedSongs = tracksRes?.body?.songs;
                if (Array.isArray(likedSongs) && likedSongs.length > 0) {
                  if (rawRecentSongs.length === 0) {
                    rawRecentSongs = likedSongs.slice(0, 6);
                  }
                  if (rawWeekSongs.length === 0) {
                    rawWeekSongs = likedSongs.slice(0, 15);
                  }
                }
              }
            }
          }
        }
      } catch (err) {
        if (isAuthExpiredResponse(err)) cookieAuthFailed = true;
        console.warn(`[sync-netease] playlist fallback failed: ${safeErrorMessage(err)}`);
      }
    }
  }

  const recent = dedupeById(rawRecentSongs.map(mapTrack)).slice(0, 6);
  const wall = dedupeById(
    rawWeekSongs.map((song) => {
      const mapped = mapTrack(song);
      if (!mapped) return null;
      return {
        id: mapped.id,
        name: mapped.name,
        artist: mapped.artist,
        cover: mapped.cover,
        glow: mapped.glow,
        url: mapped.url,
      };
    })
  ).slice(0, 15);

  const artistSourceSongs =
    rawWeekSongs.length > 0
      ? rawWeekSongs
      : [...rawTopSongs, ...rawRecentSongs, ...rawDailySongs];
  const topArtists = aggregateTopArtists(artistSourceSongs, 4);

  // Enrich missing artist avatars cleanly if endpoint available
  if (typeof api.artists === 'function') {
    for (const artist of topArtists) {
      if (artist.avatar) continue;
      try {
        const res = await api.artists({ id: artist.id, cookie });
        const pic = res?.body?.artist?.picUrl || res?.body?.artist?.img1v1Url || '';
        if (pic) artist.avatar = normalizeImgUrl(pic, 120);
      } catch {
        // Ignore single artist avatar failure
      }
    }
  }

  // Non-destructive guard: never overwrite music-data.js with empty arrays
  if (
    recent.length === 0 &&
    topSongs.length === 0 &&
    daily.length === 0 &&
    wall.length === 0
  ) {
    console.warn(
      '[sync-netease] All NetEase endpoints returned empty data (cookie may be expired or invalid). Preserving existing music-data.js.'
    );
    return;
  }

  const styleSourceMap = new Map();
  for (const s of [...rawWeekSongs, ...rawTopSongs, ...rawRecentSongs, ...rawDailySongs]) {
    if (s && s.id != null && !styleSourceMap.has(String(s.id))) {
      styleSourceMap.set(String(s.id), s);
    }
  }
  const styles = buildStylesDistribution([...styleSourceMap.values()], topArtists);

  const payload = {
    synced: true,
    updatedAt: formatUpdatedAtUtc8(),
    profile: {
      uid,
      nickname,
    },
    recent,
    topSongs,
    daily,
    wall,
    topArtists,
    styles,
  };

  if (isDryRun) {
    console.log(
      `[sync-netease] Dry run summary: uid=${uid || '(auto)'}, nickname=${nickname}, recent=${recent.length}, topSongs=${topSongs.length}, daily=${daily.length}, wall=${wall.length}, topArtists=${topArtists.length}, styles=${styles.map((s) => `${s.label}:${s.pct}%`).join(', ')}`
    );
    return;
  }

  const content = formatMusicDataJs(payload);
  fs.writeFileSync(OUTPUT_FILE, content, 'utf8');
  console.log(
    `[sync-netease] Updated music-data.js (recent=${recent.length}, topSongs=${topSongs.length}, daily=${daily.length}, wall=${wall.length}, updatedAt=${payload.updatedAt}).`
  );
}

const isMain = (() => {
  if (!process.argv[1]) return false;
  try {
    return pathToFileURL(fs.realpathSync(process.argv[1])).href === import.meta.url;
  } catch {
    return pathToFileURL(path.resolve(process.argv[1])).href === import.meta.url;
  }
})();

if (isMain) {
  runSync().catch((err) => {
    console.error(`[sync-netease] Unexpected failure (preserving existing music-data.js): ${safeErrorMessage(err)}`);
    process.exitCode = 0;
  });
}
