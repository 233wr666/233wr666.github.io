# 个人网站（233wr）

左右分栏沉浸式纯静态个人主页，内置课程复习题库与等高木桶流摄影照片墙（主页背景自动从照片墙随机抽取，支持无缝切换与纯净赏图）。

## 目录结构

```text
233wr-site/
├── .nojekyll               # 禁用 Jekyll 解析，纯静态直出
├── index.html              # 个人网站主页（随机照片背景 + 无边框简介 + 工具陈列 + 照片墙预览）
├── tools.config.js         # 工具陈列声明式配置
├── photos.config.js        # 照片墙与随机背景声明式配置
├── scripts/
│   └── import-photos.ps1   # 本地一键批量压图并自动读取 EXIF 脚本
├── assets/
│   ├── avatar.jpg          # 个人圆形头像
│   ├── fonts.css           # 与题库一致的内嵌 Google Sans 字体
│   ├── favicon.png         # 站点图标
│   ├── cover-study.jpg     # 课程复习题库封面插画
│   └── photos/             # 摄影高清图与缩略图
├── photos/
│   └── index.html          # 方案 A 等高木桶流照片墙 + 沉浸灯箱
└── study/                  # 课程复习题库
    ├── index.html          # 课程复习主页
    ├── qm.html             # 量子力学交互式作业复习网页
    └── digital.html        # 数字电子技术交互式习题复习网页
```

## 新增摄影照片

1. 将相机导出的原始 JPG 放入本地任意文件夹，运行脚本即可自动生成高清图 + 缩略图并提取 EXIF：
   ```powershell
   powershell -ExecutionPolicy Bypass -File .\scripts\import-photos.ps1 -SourceDir "你的照片目录" -Category "随拍"
   ```
2. 把脚本输出的条目追加到 `photos.config.js` 的 `window.SITE_PHOTOS` 数组中即可生效。
