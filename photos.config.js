/**
 * 我的摄影作品集 & 主页随机背景 / 全屏光影观赏配置表
 * 以后新增照片可直接运行 scripts/import-photos.ps1 自动压图、提取真实 EXIF 并生成条目。
 *
 * 字段说明：
 * - id:           唯一标识（用于 URL 深链 #photo=<id>）
 * - title:        照片标题
 * - subtitle:     简短说明或拍摄场景
 * - category:     分类标签
 * - src:          高清图路径（相对站点根目录）
 * - thumb:        缩略图路径（相对站点根目录）
 * - w / h:        真实像素宽高
 * - asBackground: 是否参与主页随机背景与下滑全屏轮播
 * - bgPos:        全屏铺满时的视觉焦点（CSS object-position）
 * - exif:         真实拍摄 EXIF 信息（填入任意字段即可自动在全屏观赏栏与灯箱中显示）：
 *                 { camera, lens, focal, aperture, shutter, iso, location, date }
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
    exif: {
      // 示例：填入真实参数后自动显示（未填项自动隐藏，绝不显示空白）
      // camera: 'SONY A7M4',
      // lens: 'FE 35mm F1.4 GM',
      // focal: '35mm',
      // aperture: 'f/2.0',
      // shutter: '1/60s',
      // iso: '800',
      location: '海口',
    },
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
