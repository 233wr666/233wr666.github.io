# 233wr-music-proxy（方案 C：极简白名单防泄露音乐代理）

专为 `https://233wr666.github.io/` 打造的零依赖 Serverless 音频解析代理，用于给主页侧边吸附播放器实时换取有效 HTTPS 播放地址，同时最大程度保护你的 `NETEASE_COOKIE`。

## 五道安全锁

1. **单端点最小权限**：仅暴露 `GET /api/track?id=<id>` 和 `GET /api/health`，不存在任何登录、发评、查账号等其他接口。
2. **曲目 ID 白名单**：自动从 `https://233wr666.github.io/music-data.js` 同步你歌单里的曲目 ID（每 10 分钟刷新）。任何非白名单歌曲 ID 直接返回 `403`。
3. **服务端加密 Secret + 报错脱敏**：`NETEASE_COOKIE` 仅存于平台加密环境变量中，绝不进入仓库、绝不下发浏览器、报错信息自动清洗任何 Cookie/Token。
4. **音质封顶 + 10 分钟边缘缓存 + 单 IP 限流**：最高限制 `exhigh`（320k，不开放无损），同一首歌 10 分钟内只向网易云发 1 次请求，单 IP 超过每分钟上限返回 `429`。
5. **严格 Origin 锁定**：仅允许 `https://233wr666.github.io` 跨域读取。

---

## 部署方式（任选其一，免费）

### 方式一：Cloudflare Workers（推荐，将来买域名后直接绑自定义域最稳）

```bash
cd music-proxy
npx wrangler login
npx wrangler deploy
# 把你的 MUSIC_U 存入 Cloudflare 加密 Secret（切勿写入 wrangler.toml！）
npx wrangler secret put NETEASE_COOKIE
```

> 可选：如果不设置 `NETEASE_COOKIE`，代理仍会以匿名模式运行（目前你歌单里 22/23 首歌都能免费播完整版，0 账号风控）。

### 方式二：Vercel 一键导入

1. 登录 Vercel → **New Project** → 导入 `233wr666/233wr666.github.io`。
2. **Root Directory** 选择 `music-proxy`。
3. 在 **Environment Variables** 中添加：
   - `ALLOWLIST_SOURCE_URL` = `https://233wr666.github.io/music-data.js`
   - `ALLOWED_ORIGINS` = `https://233wr666.github.io`
   - `MAX_LEVEL` = `exhigh`
   - `NETEASE_COOKIE` = 你的 `MUSIC_U=...`（可选，开启 VIP 曲目解析）
4. 点击 Deploy。

---

## 接入主页（只改 1 行）

部署拿到地址（或以后绑好你自己的自定义域名）后，打开站点根目录的 `music-player.config.js`，把 `proxyBaseUrl` 填成你的代理地址即可：

```js
window.SITE_MUSIC_PLAYER = {
  proxyBaseUrl: 'https://music-api.你的域名.com', // 或 https://233wr-music-proxy.xxx.workers.dev
  enableDirectFallback: true,
  askOnFirstVisit: true,
  defaultVolume: 0.72,
  dockSide: 'right',
};
```
