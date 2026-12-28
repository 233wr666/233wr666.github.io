/**
 * 照片墙与主页随机背景配置表
 * 以后新增照片可直接运行 scripts/import-photos.ps1 自动压图、读取 EXIF 并追加条目，
 * 或按下方结构手动添加到 window.SITE_PHOTOS。
 *
 * 字段说明：
 * - id:           唯一标识（用于 URL 深链 #photo=<id>）
 * - title:        照片标题
 * - subtitle:     简短说明或拍摄地点（可选）
 * - category:     分类标签（照片墙顶部会自动生成对应筛选按钮）
 * - src:          高清图路径（相对于网站根目录，如 'assets/photos/xxx.jpg'）
 * - thumb:        缩略图路径（相对于网站根目录，加快画廊首屏加载）
 * - w / h:        原图真实像素宽高（等高木桶流用于精确保持原始宽高比、零裁切）
 * - asBackground: 是否参与主页随机背景轮换（true / false）
 * - bgPos:        作为主页背景时的焦点位置（CSS object-position）
 * - exif:         可选器材参数 { camera, lens, focal, aperture, shutter, iso, date }
 */
window.SITE_PHOTOS = [
  {
    id: 'sunset-campus',
    title: '暮色校园',
    subtitle: '海口晚霞与灯火渐亮的路口',
    category: '夜色',
    src: 'assets/photos/sunset-campus.jpg',
    thumb: 'assets/photos/thumb-sunset-campus.jpg',
    w: 1920,
    h: 1280,
    asBackground: true,
    bgPos: '52% 38%',
    exif: {},
  },
  {
    id: 'stone-leaves',
    title: '石阶落叶',
    subtitle: '雨后青石台阶上的几片秋黄',
    category: '静物',
    src: 'assets/photos/stone-leaves.jpg',
    thumb: 'assets/photos/thumb-stone-leaves.jpg',
    w: 1280,
    h: 1920,
    asBackground: true,
    bgPos: '50% 62%',
    exif: {},
  },
  {
    id: 'summer-crossroad',
    title: '夏日路口',
    subtitle: '晴空、电线与田野边的停让牌',
    category: '随拍',
    src: 'assets/photos/summer-crossroad.jpg',
    thumb: 'assets/photos/thumb-summer-crossroad.jpg',
    w: 1920,
    h: 1280,
    asBackground: true,
    bgPos: '58% 48%',
    exif: {},
  },
];
