/**
 * 主页侧边吸附音乐播放器配置（方案 C：极简白名单 Serverless 代理 + 无缝公开源兜底）
 *
 * 将来部署好 music-proxy/（Cloudflare Workers 或 Vercel）并绑定你自己的域名后，
 * 只需把下方 proxyBaseUrl 填入你的代理地址（例如 'https://music-api.你的域名.com'），
 * 即可自动走加密 Secret 代理（支持 VIP 曲目、320k 音质、10 分钟缓存与曲目白名单）。
 *
 * 在 proxyBaseUrl 为空或国内临时连不上代理时，若 enableDirectFallback 为 true，
 * 播放器会自动无缝降级到网易云公开音频流，并自动跳过需 VIP 权限的曲目，确保点「确定」就能直接播。
 */
window.SITE_MUSIC_PLAYER = {
  proxyBaseUrl: '',
  enableDirectFallback: true,
  askOnFirstVisit: true,
  defaultVolume: 0.72,
  dockSide: 'right',
};
