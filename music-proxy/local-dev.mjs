import http from 'node:http';
import fs from 'node:fs';
import path from 'node:path';
import { fileURLToPath } from 'node:url';
import { handleProxyRequest, extractSongIdsFromMusicDataJs } from './core.mjs';

const __dirname = path.dirname(fileURLToPath(import.meta.url));
const PORT = Number(process.env.PORT) || 8787;
const localMusicData = path.resolve(__dirname, '..', 'music-data.js');

let localAllowedIds = '';
if (fs.existsSync(localMusicData)) {
  const ids = extractSongIdsFromMusicDataJs(fs.readFileSync(localMusicData, 'utf8'));
  localAllowedIds = [...ids].join(',');
}

const env = {
  NETEASE_COOKIE: process.env.NETEASE_COOKIE || '',
  ALLOWLIST_SOURCE_URL: process.env.ALLOWLIST_SOURCE_URL || '',
  ALLOWED_IDS: process.env.ALLOWED_IDS || localAllowedIds,
  ALLOWED_ORIGINS: process.env.ALLOWED_ORIGINS || 'https://233wr666.github.io',
  ALLOW_LOCALHOST: 'true',
  MAX_LEVEL: process.env.MAX_LEVEL || (process.env.NETEASE_COOKIE ? 'exhigh' : 'standard'),
  RATE_LIMIT_PER_MIN: process.env.RATE_LIMIT_PER_MIN || '60',
};

const server = http.createServer(async (req, res) => {
  try {
    const reqUrl = `http://127.0.0.1:${PORT}${req.url || '/'}`;
    const headers = new Headers();
    for (const [k, v] of Object.entries(req.headers)) {
      if (v != null) headers.set(k, Array.isArray(v) ? v.join(', ') : String(v));
    }
    const webReq = new Request(reqUrl, { method: req.method, headers });
    const webRes = await handleProxyRequest(webReq, env);
    res.writeHead(webRes.status, Object.fromEntries(webRes.headers.entries()));
    const buf = Buffer.from(await webRes.arrayBuffer());
    res.end(buf);
  } catch (err) {
    res.writeHead(500, { 'Content-Type': 'application/json' });
    res.end(JSON.stringify({ ok: false, error: 'local_proxy_error' }));
  }
});

server.listen(PORT, '127.0.0.1', () => {
  console.log(`PROXY_READY http://127.0.0.1:${PORT} allowlist=${localAllowedIds ? localAllowedIds.split(',').length : 0}`);
});
