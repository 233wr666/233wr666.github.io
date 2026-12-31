/**
 * 我创建的工具配置表（以后新增工具只需在此数组追加对象，无需改 index.html）
 *
 * 字段规范：
 * - id:          唯一标识（英文短横线）
 * - title:       工具名称
 * - subtitle:    简短副标题 / 说明
 * - href:        相对路径（如 './study/'）或完整外链（以 https:// 开头将新标签打开）
 * - cover:       可选封面图路径（留空 '' 则自动渲染极简纯色质感卡片）
 * - coverPos:    可选封面图焦点位置（CSS object-position，默认 '88% 24%'）
 * - theme:       配色主题：'indigo' | 'amber' | 'emerald' | 'sky' | 'rose'
 * - cta:         右上角按钮文案（默认 '进入'）
 * - ctaResume:   有进度时的按钮文案（可选）
 * - metricsType: 可选进度来源：'study-hub'（自动同步题库 localStorage）| 'music-fav'（自动同步网易云音乐歌单数据）| 'none'
 * - tags:        可选标签数组（当 metricsType 不为 'study-hub' 时展示）
 */
window.SITE_TOOLS = [
  {
    id: 'study-hub',
    title: '课程复习题库',
    subtitle: '量子力学 · 数电 · 习思想 · 数字图像处理 · 热统',
    href: './study/',
    cover: './assets/cover-study.jpg',
    coverPos: '88% 24%',
    theme: 'indigo',
    cta: '进入',
    ctaResume: '继续',
    metricsType: 'study-hub',
  },
  {
    id: 'my-favorite',
    title: 'My Favorite',
    subtitle: '网易云音乐 · 最近常听与每日推荐',
    href: './music/',
    cover: '',
    theme: 'rose',
    cta: '进入',
    metricsType: 'music-fav',
  },
];
