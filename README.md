# 个人网站（233wr）

简洁版纯静态个人主页，与内置课程复习题库保持 1:1 视觉语言、内嵌字体（Google Sans）与动效一致。

## 目录结构

```text
233wr-site/
├── .nojekyll               # 禁用 Jekyll 解析，纯静态直出
├── index.html              # 个人网站主页（头像框 · 海南大学应用物理学简介 · 联系方式 · 工具陈列）
├── assets/
│   ├── fonts.css           # 与题库一致的内嵌 Google Sans 字体
│   ├── favicon.png         # 站点图标 / 头像框默认 Ψ 物理徽章（替换即可自定义永久头像）
│   └── cover-study.jpg     # 课程复习题库封面插画
└── study/                  # 课程复习题库
    ├── index.html          # 课程复习主页
    ├── qm.html             # 量子力学交互式作业复习网页
    └── digital.html        # 数字电子技术交互式习题复习网页
```

## 永久更换头像

只需将你的头像图片命名为 `avatar.png`（或直接替换 `assets/favicon.png`）并更新 `index.html` 中的默认 `src` 即可；页面上的头像框也支持点击进行本地实时预览。
