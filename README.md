# 个人网站（233wr）

简洁版纯静态个人主页，内置公开的课程复习题库入口。

## 目录结构

```text
233wr-site/
├── .nojekyll            # 禁用 Jekyll 解析，纯静态直出
├── index.html           # 个人网站主页（233wr + 公开题库入口）
└── study/               # 课程复习题库
    ├── index.html       # 课程复习主页
    ├── qm.html          # 量子力学交互式作业复习网页
    └── digital.html     # 数字电子技术交互式习题复习网页
```

## 本地预览

```bash
npx serve .
```
