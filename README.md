# 个人网站（233wr）

左右分栏沉浸式纯静态个人主页，与内置课程复习题库保持 1:1 视觉语言、内嵌字体（Google Sans）与动效一致。

## 目录结构

```text
233wr-site/
├── .nojekyll               # 禁用 Jekyll 解析，纯静态直出
├── index.html              # 个人网站主页（左侧无边框沉浸简介 + 右侧无外框工具卡片罗列）
├── tools.config.js         # 工具陈列声明式配置（新增工具只需改此文件）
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

## 新增工具规范

在 `tools.config.js` 的 `window.SITE_TOOLS` 数组中追加一项即可自动渲染卡片并更新计数：

```js
{
  id: 'my-tool',
  title: '新工具名称',
  subtitle: '一句话简介',
  href: './tools/my-tool/',       // 相对路径或 https:// 外链
  cover: '',                      // 留空自动采用极简质感卡片；填图片路径启用沉浸封面样式
  theme: 'sky',                   // indigo | amber | emerald | sky | rose
  cta: '打开',
  tags: ['标签 1', '标签 2'],
}
```
