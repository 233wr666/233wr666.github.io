# 个人网站（233wr）

左右分栏沉浸式纯静态个人主页，与内置课程复习题库保持 1:1 视觉语言、内嵌字体（Google Sans）与动效一致。

## 目录结构

```text
233wr-site/
├── .nojekyll               # 禁用 Jekyll 解析，纯静态直出
├── index.html              # 个人网站主页（左侧无边框沉浸简介 + 右侧方框工具陈列）
├── assets/
│   ├── avatar.jpg          # 个人圆形头像
│   ├── fonts.css           # 与题库一致的内嵌 Google Sans 字体
│   ├── favicon.png         # 站点图标
│   └── cover-study.jpg     # 课程复习题库封面插画
└── study/                  # 课程复习题库
    ├── index.html          # 课程复习主页
    ├── qm.html             # 量子力学交互式作业复习网页
    └── digital.html        # 数字电子技术交互式习题复习网页
```
