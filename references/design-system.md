# 设计系统与交互（design-system）

默认风格：**温暖纸感 + 地域主色**（适合云南/古镇/人文路线）。如果是海滨、雪原、沙漠路线，保留结构，把主色换成蓝/白/赭即可。**移动端优先（390×844），桌面 1280×900 适配。**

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

- 标题用 `--serif`（Noto Serif SC，500/700/900），正文用 `--sans`（Noto Sans SC，300/400/500/700）。可外链字体，但必须写本地回退（`PingFang SC` / `Microsoft YaHei` / `serif`），离线不崩版式。
- 页面背景：`--paper` + 两团很淡的径向渐变（主色/琥珀），营造纸面暖光。
- 语义：主色 `terra` 强调/按钮/当前 Tab；`amber` 角标/时间；`tea` 自然/适合标签；`lake` 路线/水域/天气。
- 地图点位分类色：景点 `#B1462A`、住宿 `#2D5F7C`、餐饮 `#2C5C49`、加油/交通 `#C2841F`、休息 `#7E4A2E`；选中 Pin `.am-pin` 放大。
- 天气图表：温度柱用 `--lake`/`--terra`，降水用 `--lake-soft`；1—5 级穿衣指数用由冷到暖的色阶，保证深色模式可读。

## 2. 布局与导航

```css
.wrap{max-width:1080px;margin:0 auto;padding:0 18px}
.page{padding-top:calc(var(--top-h) + 8px);padding-bottom:calc(var(--tab-h) + 44px + env(safe-area-inset-bottom));min-height:100vh}
```

- 移动端（≤760px）：单列；双列卡片用 `grid-template-columns:1fr 1fr`（景点/姿势/工具）；正文 ≥14px，小字 ≥11.5px；按钮触控高度 ≥40px。
- 桌面（≥761px）：**顶部显示 12 项导航**（首页/行程/景点/地图/导航/天气/出片/摄影/姿势/预算/清单/更多），隐藏底部 Tab；`wrap` 最大 1080px；网格 3—4 列。顶部导航项较多时可用 `font-size:13px; padding:7px 10px`，不能换行或溢出。
- 顶部栏固定毛玻璃：品牌图标（渐变圆角方块 + 山/太阳线稿）+ 标题；右侧搜索图标（跳 `#/spots`）+ 人员 chip（「8人 · 2车」/「8人 · 公共交通」）。
- 底部 Tab 固定：5 个等宽项（首页/行程/景点/路线/更多），图标 + 文字，激活项主色；留 `env(safe-area-inset-bottom)`，`z-index` 高于内容低于弹层；**每个 Tab 的 href 对应存在路由**。
- 页面主容器进入时轻微动效 `pageIn`（`opacity/translateY`），尊重 `prefers-reduced-motion`。

## 3. 基础组件（类名）

| 组件 | 类名 | 说明 |
|---|---|---|
| 页头 | `.phead` + `.eyebrow` + `h1` + `p` | eyebrow 小号大写英文字距加宽；h1 衬线大字 |
| 返回线 | `.backline` | `← 更多` 样式，链接到上一级 |
| 卡片 | `.card` | 圆角、白底、细边、轻阴影 |
| 提示卡 | `.note-card` | 浅色底、左边主色条，`b` 标题 + `p` 正文 |
| 按钮 | `.btn` `.btn.terra` `.btn.ghost` `.sm` | 主色/描边/小号 |
| 标签 | `.chip` `.chip.terra` `.chip.amber` `.chip.tea` | 圆角胶囊 |
| 栅格 | `.spot-grid` `.tool-grid` `.pose-grid` `.team-grid` `.stay-grid` | 响应式 grid |
| 首页 Hero | `.hero` `.hero-in` `.hero-stats` | 大图/渐变底 + 标题 + 统计 + 倒计时 |
| 提醒条 | `.alert-strip` `.alert-item` | 首页 3 条可点提醒 |
| 横向滚动 | `.hscroll` | 横滑卡片/chips（隐藏滚动条，负 margin 出血） |
| 时间轴 | `.tl` / `.tl-hist` + `.h` | 每日时间轴、历史时间线 |
| 每日页 | `.day-hero` `.day-facts` `.day-pills` `.mini-spots` | 大图、事实格、日期胶囊、当天景点小卡 |
| 景点页 | `.shero` `.subnav` `.facts` `.hl` `.cust` `.gallery` `.kw` | Hero/收藏、子导航、六格事实、打卡点、风土卡、图集、可颂搜索词 |
| 地图 | `.map-card` `.map-tools` `.map-legend` `.map-info` `.map-list` `.am-pin` | 地图工具条/图例/信息卡/点位列表/标记 |
| 自定义选择 | `.map-daysel` `.mp-mask` `.mp-panel` `.mp-opt` `.mp-close` | **手机底部抽屉 + 桌面锚定下拉**（见 §4） |
| 路线示意 | `.route-svg` `.route-seg` | 上北下南 SVG + 分段明细 |
| 导航/休息 | `.navleg` `.restlist` `.station-list` | 每段导航卡、休息/加油/换乘点 |
| 天气 | `.wx-status` `.wx-summary` `.wx-trend` `.wx-tabs` `.wx-day` `.wx-cloth` | 状态行/摘要/趋势图/逐日卡/穿衣指数 |
| 摄影 | `.sun-line` `.photo-card` `.skill-block` `.skill-cards` | 日出日落条、出片卡、技巧块、横滑主题卡 |
| 姿势 | `.pose-grid` `.pose-card` `.pose-im` `.pose-tip` | 雪碧图卡片、口诀卡 |
| 预算/清单/团队 | `.budget-switch` `.brow` `.ck-item` `.ck-bar` `.team-grid` | 切换按钮、预算行、清单项/进度、团队卡 |
| 展开图 | `.lb` + `.lb img` + `p` | 点击图片放大，文本说明；`Escape`/点击关闭 |
| 复制 toast | `.toast` | 底部居中短提示，自动消失 |
| 动效 | `.reveal` | IntersectionObserver 进入视口淡入上移 |

## 4. 关键交互（必须实现）

- **hash 路由**：`location.hash` → `parseHash()` → `{name, arg}` → 路由表分发到视图函数 → `app.innerHTML`；切换路由 `scrollTo(0,0)`，`document.title`，更新顶部/底部激活态，**清理地图实例与选择面板**（`closeMapPicker()`、销毁 `window.__amapInst`）。未知路由给 404 回首页。
- **图片 lightbox**：`[data-lb]` → `openLb(src, caption)`；雪碧图 `[data-lb-pose]` → `openPoseLb(id, caption)`，设置 `#lbpose` 的 `background-image` 和 `background-position`；点击遮罩/`Escape` 关闭。
- **复制按钮**：`[data-copy]` 复制文本（`navigator.clipboard` + 降级 `execCommand`），按钮短暂变“已复制”，toast 提示（如「已复制：xxx 去可颂搜索」）。
- **自定义选择面板（替代原生 select，重点）**：
  - 用于地图页「按天看」`#mapdaysel` 和「当天点位」`#mappointsel` 两个触发器；
  - 点触发器打开 `#mpmask`（半透明遮罩）+ `#mppanel`（选项 `.mp-opt[data-mp-val]`，当前项 `.on`，关闭按钮 `.mp-close`）；
  - **手机端**：面板 `position:fixed` 贴底，圆角上边，`max-height:72vh`，从下向上滑入，body 锁定滚动，点遮罩/关闭/选中关闭；
  - **桌面端（≥760px）**：面板绝对定位在触发器下方，深色面板/卡片风格，点击外部关闭；
  - 选中后回写触发器文字、过滤地图/点位并自动聚焦，`window.__mapPickerOpen` 记录 `"day"|"point"`；`Escape` 关闭并恢复 body overflow；
  - **禁止直接把原生 `<select>` 暴露给用户**（移动端系统外观不可控、很丑）。
- **地图按天自动聚焦**：
  - 高德模式：按当天可见点计算范围，`setFitView(markers, false, [72,54,58,72], 15)`；单点 `setZoomAndCenter(14, coord)`；切回全部恢复全程主线；
  - 轻量 SVG 模式：计算当天可见点经纬度包围盒 + padding，更新 SVG `viewBox`（可加 CSS transition）实现自动缩放聚焦；切回全部恢复全程视图；
  - 当天点位选择器选中后高亮对应点/滚动到卡片。
- **清单**：`[data-ck]` 勾选写 `localStorage`；刷新恢复；重置清空并 toast；`#ckcount` `已完成/总数`，`#ckbar` 宽度百分比。
- **预算切换**：`[data-m]` 按钮切换口径（自驾 8 人 2 车 / 2 人 1 车；非自驾 全员 / 人均参考），只重渲染 `#budgetbody`，模式存 `localStorage`。
- **收藏**：景点页 `#favbtn` 与景点库「我的收藏」共用 `localStorage`（如 `yn2027_fav`），收藏状态即时更新。
- **页内跳转**：不能用 hash（会被路由吃掉）；用 `data-skill` / `data-posejump` / 景点子导航 `data-sec` + JS 滚动到目标 id（减去固定顶栏高度 70—80px）。
- **搜索**：顶部搜索图标跳 `#/spots`；景点库 `#spotq` 输入实时过滤（名称/英文/标签/亮点/片区/最佳时间），空结果给空状态。
- **路线页离开清理**：`route()` 开头关闭选择面板、销毁高德实例，避免回到页面重复初始化/遮罩残留。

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

- 格子坐标由 `scripts/pack_pose_sprites.py` 输出的 `cells.json` 给出；前端按 `sheet=floor(i/9)+1, col=i%3, row=floor((i%9)/3)` 或内嵌映射。
- 雪碧图每格必须等宽等高（3:4），否则 `background-position` 错位；lightbox 只显示单格。

## 6. 响应式与可用性检查

- 390×844：标题不溢出、卡片不横向滚动、底部 Tab 不盖住最后一行、自定义选择面板贴底且可滚动、地图工具条不挤出屏幕。
- 1280×900：顶部 12 项导航不换行、网格列数合理、自定义下拉面板定位在触发器下方、图片不拉伸。
- 图片 `loading="lazy"`（首屏 hero 除外），`alt` 有意义。
- 点击目标 ≥40×40px；正文对比度足够；深色模式可读（地图/天气/选择面板都要检查）。
- 页面切换有轻微过渡，不要阻碍操作的长动画；尊重 `prefers-reduced-motion`。
