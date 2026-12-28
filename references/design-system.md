# 设计系统与交互（design-system）

默认风格：**温暖纸感 + 地域主色**（适合云南/古镇/人文路线）。如果是海滨、雪原、沙漠路线，保留结构，把主色换成蓝/白/赭即可。移动端优先。

## 1. 色彩与字体 tokens

```css
:root{
  --paper:#F6EFE1; --paper-2:#FCF8EF; --paper-3:#EFE5D2;
  --ink:#241E18; --ink-2:#5B5046; --ink-3:#8B7F72;
  --line:rgba(36,30,24,.11); --line-2:rgba(36,30,24,.2);
  --terra:#B1462A; --terra-soft:#F3DACF;   /* 主色：陶土红 */
  --amber:#C2841F; --amber-soft:#F6E3BF;   /* 点缀：琥珀 */
  --tea:#2C5C49; --tea-soft:#D5E5DB;       /* 辅色：茶绿 */
  --lake:#2D5F7C; --lake-soft:#D5E3EC;     /* 辅色：湖蓝 */
  --card:#FFFDF8;
  --radius:20px; --radius-s:14px;
  --shadow:0 1px 2px rgba(50,35,20,.05),0 10px 30px -12px rgba(50,35,20,.16);
  --shadow-s:0 1px 2px rgba(50,35,20,.06),0 4px 14px -8px rgba(50,35,20,.14);
  --serif:"Noto Serif SC","Songti SC","STSong","SimSun",serif;
  --sans:"Noto Sans SC","PingFang SC","Microsoft YaHei",system-ui,sans-serif;
  --tab-h:64px; --top-h:56px;
}
@media (prefers-color-scheme: dark){
  :root{
    --paper:#17130F; --paper-2:#201A15; --paper-3:#2A231C;
    --ink:#F1E8DB; --ink-2:#C3B6A6; --ink-3:#94887A;
    --line:rgba(255,240,220,.12); --line-2:rgba(255,240,220,.22);
    --terra:#E07450; --terra-soft:#3A2218; --amber:#E0A84A; --amber-soft:#3A2C15;
    --tea:#78B497; --tea-soft:#1B2E25; --lake:#7FB2CE; --lake-soft:#162833;
    --card:#221C16;
  }
}
```

- 标题用 `--serif`（Noto Serif SC，500/700/900），正文用 `--sans`（Noto Sans SC，300/400/500/700）。字体可外链 Google/飞书字体，但必须写本地回退（`PingFang SC` / `Microsoft YaHei` / `serif`），离线时不崩版式。
- 页面背景：`--paper` + 两团很淡的径向渐变（主色/琥珀），营造纸面暖光。
- 颜色语义：主色 `terra` 用于强调、按钮、当前 Tab；`amber` 用于角标/时间；`tea` 用于适合/自然类标签；`lake` 用于路线/水域。

## 2. 布局

```css
.wrap{max-width:1080px;margin:0 auto;padding:0 18px}
.page{padding-top:calc(var(--top-h) + 8px);padding-bottom:calc(var(--tab-h) + 44px + env(safe-area-inset-bottom));min-height:100vh}
```

- 移动端（≤760px）：单列；双列卡片用 `grid-template-columns:1fr 1fr`（景点/姿势/工具）；文字不小于 13px；按钮触控高度 ≥40px。
- 桌面（≥761px）：顶部导航显示（首页/行程/景点/路线/导航/出片/摄影/姿势/预算/清单/更多），隐藏底部 Tab；`wrap` 最大 1080px；网格 3—4 列。
- 顶部栏固定毛玻璃（`backdrop-filter: blur(14px)`），左侧品牌图标（渐变圆角方块 + 山/太阳线稿）+ 标题，右侧人数车辆 chip + 搜索按钮。
- 底部 Tab 固定：5 个等宽项（图标 + 文字），激活项主色；留出 `env(safe-area-inset-bottom)`；**每个 Tab 的 href 必须对应存在的路由**。

## 3. 基础组件（类名）

| 组件 | 类名 | 说明 |
|---|---|---|
| 页头 | `.phead` + `.eyebrow` + `h1` + `p` | eyebrow 小号大写英文字距加宽；h1 衬线大字；p 简述 |
| 返回线 | `.backline` | `← 更多` 样式，链接到上一级 |
| 卡片 | `.card` | 圆角、白底、细边、轻阴影 |
| 提示卡 | `.note-card` | 浅色底、左边主色条，`b` 标题 + `p` 正文 |
| 按钮 | `.btn` `.btn.terra` `.btn.ghost` `.sm` | 主色/描边/小号 |
| 标签 | `.chip` `.chip.terra` `.chip.amber` `.chip.tea` | 圆角胶囊 |
| 栅格 | `.spot-grid` `.tool-grid` `.pose-grid` `.team-grid` | 响应式 grid |
| 时间轴 | `.tl` / `.tl-hist` + `.h`（圆点/时间） | 每日行程与历史故事 |
| 数据行 | `.seg` `.brow` `.stay-card` | 路线段/预算行/住宿卡 |
| 展开图 | `.lb` + `.lb img` + `p` | 点击图片放大，文本说明；`Escape`/点击关闭 |
| 滚动条 | `.hscroll` | 横向滚动 chips/卡片（隐藏滚动条） |
| 动效 | `.reveal` | IntersectionObserver 进入视口淡入上移；尊重 `prefers-reduced-motion` |

## 4. 关键交互

- **hash 路由**：`location.hash` → `parseHash()` → `{name, arg}` → 视图函数返回 HTML 字符串 → `app.innerHTML`；切换路由时 `scrollTo(0,0)`，设置 `document.title`，更新顶部/底部激活态。未知路由回首页。
- **图片 lightbox**：任何 `[data-lb]` 按钮点击调用 `openLb(src, caption)`；互连续点击多张不冲突。雪碧图用 `[data-lb-pose]` → `openPoseLb(id, caption)`，设置 `#lbpose` 的 `background-image` 和 `background-position`。
- **复制按钮**：`[data-copy]` 点击复制文本（`navigator.clipboard` + 降级 `execCommand`），按钮短暂变“已复制”。
- **清单**：`[data-ck]` 勾选写 `localStorage`；刷新恢复；`重置` 清空；进度条宽度随完成率变化。
- **预算切换**：`[data-m]` 按钮切换 8 人/2 人模式，只重渲染 `#budgetbody`，不改页面其他部分。
- **页内跳转**：不能用 hash（会被路由吃掉）；用 `data-skill` / `data-posejump` + JS `scrollTo` 到目标 id（减去固定顶栏高度 70—80px）。
- **搜索**（可选）：点搜索按钮打开浮层，输入关键词过滤景点/美食/文章标题，点结果走对应 hash 路由。

## 5. 雪碧图样式（受文件数限制时）

45 张 3:4 姿势图拼成 5 张 3×3 雪碧图（每格 720×960，整图 2160×2880）：

```css
.pose-im{display:block;width:100%;aspect-ratio:3/4;background-color:#e9dfcd;
  background-size:300% 300%;background-repeat:no-repeat}
/* JS 内联：background-image:url('assets/pose_sheet_N.jpg');
   background-position:(col*50)% (row*50)%;  col,row ∈ {0,1,2} */
.lbpose{display:none;width:min(92vw,420px);aspect-ratio:3/4;border-radius:10px;
  background-size:300% 300%;background-repeat:no-repeat;background-color:#1b1714}
```

- 单元格 id 与坐标由 `scripts/pack_pose_sprites.py` 输出的 `cells.json` 给出；前端可按数组顺序计算 `sheet=floor(i/9)+1, col=i%3, row=floor((i%9)/3)`，也可以直接内嵌映射。
- 雪碧图必须保证每格等宽等高（3:4），否则 `background-position` 百分比会错位。

## 6. 响应式与可用性检查

- 390×844 下：标题不换行溢出、卡片不横向滚动、底部 Tab 不盖住最后一行内容。
- 1280×900 下：顶部导航不换行、网格列数合理、图片不拉伸。
- 图片 `loading="lazy"`（首屏 hero 除外），`alt` 有意义。
- 点击目标 ≥40×40px；正文对比度足够；深色模式可读。
- 页面切换有轻微过渡（`pageIn`），但不要做阻碍操作的长动画。