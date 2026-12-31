# 构建、测试与发布（build-test-deploy）

## 1. 目录与源码组织

站点成品：

```text
<项目目录>/
├── index.html          # 单文件：内联 CSS/JS + 数据
├── assets/             # 全部本地图片（jpg，英文小写下划线命名）
└── <项目名>.zip        # 可选，根目录直接是 index.html + assets/
```

开发时若内容多（10 万字符以上），在临时工作目录拆分源码再拼装，避免手改巨型文件：

```text
build/
├── 00_head.html        # <!DOCTYPE>…<head> + 全站 CSS（前半）
├── 05_extra_style.html # 追加 CSS（在 </head> 前注入）
├── 10_data1.js … 16_data5.js  # DB 数据（days/spots/…）
├── 17_nav.js 18_rest.js       # 路线/导航/住宿/预算数据
├── 30_app1.js 31_app2.js 33_nav_app.js 34_map_weather.js 32_app3.js  # 视图与路由
└── assemble.py         # 按顺序拼接写回 index.html，打印字节数与 JS 字符数
```

- `assemble.py` 输出后必须记录 `index.html` 字节数和 JS 字符数，便于部署后对比线上。
- 所有数据集中在 `DB`；视图函数只读数据不写死日期/数字。
- 如果只是改内容，改数据文件再跑 `assemble.py`；不要只在生成后的 `index.html` 里改。
- **分片拼接顺序**要保证：数据 → 通用/导航/地图天气模块 → 主视图/路由；`34_map_weather.js` 若被后置 `32_app3.js` 覆盖同名函数/初始化，需核对最终执行顺序（以基准站顺序：`33_nav_app.js` 后接 `34_map_weather.js` 再接 `32_app3.js`）。
- `features-parity` 硬性要求：**不能为了省事只写 5 个基础 view**；所有 21 条路由（见 `feature-parity.md` §2）及其模块都要在源码里，`assemble.py` 后跑 `check_feature_parity.py` 把关。

## 2. 路线图坐标（上北下南）

- 用每个片区/节点的真实经纬度 `lat/lon` 做等距圆柱投影：

```python
x = (lon - lon_min) / (lon_max - lon_min) * (W - 2*margin) + margin
y = (lat_max - lat) / (lat_max - lat_min) * (H - 2*margin) + margin
```

- 即纬度越大（越北）`y` 越小（越靠上）；经度越大（越东）`x` 越大（越靠右）。画完拿真实地图核对相对方位（例如“东川红土地在昆明北边”）。
- SVG 用 `viewBox="0 0 W H"`，节点 `<g data-area="...">` 绑点击跳 `#/area/<id>`，路径用虚线 + 文字标注 km/时长。
- 轻量降级地图按天聚焦时：对当天点位经纬度求包围盒，换算回 viewBox 并加 padding 更新 `viewBox`（可 CSS transition）；单点给固定视野；切回全部恢复全长 viewBox。
- 高德模式坐标用 GCJ-02；`MAP_POINTS` 的 `[lng, lat]` 与离线 SVG 数据保持一致（离线示意图用真实经纬度做投影）。

## 3. 桩测试（不开浏览器，秒级）

写一个 Node 脚本（例如 `test.js`）用 `vm` 执行拼好的 JS，桩 `document/window/location/localStorage/IntersectionObserver`（注意补 `classList/style/remove` 等 DOM stub，路由清理会调用）。然后：

- 依次调用每个 `view*()`，断言返回长度 > 阈值（预算/清单可 400，其余 800+）；21 条路由全部覆盖（含 `viewMap`、`viewWeather`、`viewPhoto`、`viewSkills`、`viewPoses`、`viewKesong`、`viewNav`、`viewStay`、`viewBudget`、`viewChecklist`、`viewTopics`、`viewTopic`、`viewFood`、`viewTeam`、`viewMore`、`viewArea`）。
- `DB.spots.forEach` 调用 `viewSpot(id)`，断言包含“可颂/历史典故/风土人情/打卡点/实用信息”且字段非空。
- 每个 area、topic、day 都渲染一遍；`PHOTO`、`SKILLS.spots`、`nearby` 引用的 spot 全部有效。
- 正则收集所有 `assets/xxx.jpg` 引用并检查文件存在；额外检查雪碧图 `pose_sheet_1..N.jpg` 与 `POSE_CELLS` 数量一致（45）。
- 断言页面无 `TODO`/`待补齐`/空 onclick；底部 5 Tab 的 href 与顶部 12 导航 href 都在路由表中。
- 输出 `poses: 总数`、`routes: 20`、`missing: ...`（必须为空）。

## 4. 功能完整度脚本（必须跑）

```bash
python scripts/check_feature_parity.py <站点目录> --map amap --transport public
```

- `--map`：`amap` 或 `fallback`；`--transport`：`selfdrive` / `public` / `mixed`；可加 `--strict`（把警告当失败，交付前建议加）。
- 检查项包括：21 条路由标记、底部 5 Tab / 顶部 12 导航入口、摄影四件套（出片时间表/技巧手册/拍照姿势/可颂）关键词与结构、天气与穿衣指数、地图按天/自定义选择面板/自动聚焦、景点深度字段关键词、预算切换/清单本地保存/收藏搜索、住宿/团队/美食/锦囊/更多 14 入口、无原生 `<select>` 作为地图选择器、无 TODO 占位。
- 结果有 FAIL 必须修复后重跑；WARN 至少人工确认（如页内锚点用了 `href="#..."`）。

### 4.1 图片真实性与数量检查（必须跑）

```bash
python scripts/check_images.py <站点目录> [--strict]
```

- 需要站点存在 `assets/image_sources.json`（格式见 `image-sourcing.md`）：每张图记录 file/kind/used_for/source_type/source_url/source_site/title/search_query/ai_generated:false。
- 检查：无 `ai_generated:true`、无占位/假链接、页面引用图都有 manifest 记录、图片总数 ≥ `max(30, 2×spot_count+12)`、每个 `spot:<id>` 至少 2 张不同文件、跨景点不复用、无重复字节、姿势雪碧图 ≥ `ceil(pose_count/9)`、文件数 ≤99。
- 同时人工抽查：每张图确实来自真实摄影（非 AI/插画/无关图）；每景点至少 2 张不同真实图片且图注如实；有水印/大字已裁切或换图。**FAIL 必须补图或修正 manifest 后重跑。**

## 5. 无头 Chrome 实测（必须做）

- 起本地静态服务器（Node `http.createServer`）指向站点目录。
- 用 Chrome `--headless=new --remote-debugging-port=<port>` + CDP（Node 内置 `WebSocket`，Node 22 可用）：
  - `Emulation.setDeviceMetricsOverride` 设 `390×844, deviceScaleFactor:2, mobile:true`，再测 `1280×900`。
  - 监听 `Runtime.exceptionThrown`、`Log.entryAdded(error)`、`window.onerror`，收集 console error 与网络 404（必须为空）。
  - 逐个点击底部 5 个 `#tabbar a`，断言每个路由渲染正常、无异常；再遍历 `a[href^="#/"]` 所有内链、以及直接访问全部 21 条路由，断言 `#app` 长度 >300。
  - **地图专项**（`#/map`）：
    - 手机端打开「按天看」自定义面板，确认出现 `#mpmask`/`#mppanel` 底部抽屉（`position:fixed` 贴底），不是原生 select；
    - 选择 D4/D8 等不同天，断言显示的当天点位数变化、地图/ SVG 自动缩放到当天范围（高德看 zoom/中心，轻量看 viewBox 变化），截图留档；
    - 打开「当天点位」面板选中某点，断言高亮/信息卡出现；
    - 类别筛选切换，点位数量变化；
    - 切回全部日程，恢复全程主线；
    - 高德模式：用 `--host-resolver-rules=MAP <白名单域名> 127.0.0.1` 启动 Chrome 访问 `http://<白名单域名>:<port>`，断言地图 `complete` 成功、标记数=当日点位数、无 JS 错误；若失败断言页面显示失败提示且 SVG 路线/导航页仍可用。轻量模式：确认未请求 `webapi.amap.com`。
  - **摄影四件套专项**：
    - `#/poses` 点击 4 个分类按钮，断言 `scrollY > 0` 且 `location.hash` 仍为 `#/poses`；点击姿势缩略图，断言 `#lbpose` 显示且 `background-image`/`background-position` 正确；
    - `#/skills` 点击横滑主题卡，滚动到位且 hash 不变；
    - `#/photo` 链接到景点/每日页可达；
    - `#/kesong` 点击复制按钮有 toast/按钮反馈。
  - **其他交互**：天气页切换全程/片区 tab 有内容、`#/checklist` 勾选后刷新保持 + 重置、`#/budget` 切换口径刷新保持、`#/spots` 搜索与收藏过滤、`#/stay`、`#/team`、`#/food`、`#/topics`→文章。
  - 手机与桌面各截关键页图（首页、行程、景点页、地图+底部抽屉、天气、出片/摄影/姿势/可颂、预算），人工看一遍：标题是否截断、卡片是否挤压、底部栏是否遮内容、地图工具条是否溢出。
- 结束时 kill Chrome 子进程与 server，避免残留进程影响下一次测试。
- 常见坑：路由是 hash，`href="#sk-xxx"` 会被 `parseHash` 当成页面名导致整页空白——页内锚点必须 `data-*` + JS 滚动；底部 Tab 路由写错或视图抛错会导致点击报错，每次改完重点回归；`route()` 切走地图时记得 `closeMapPicker()` + `map.destroy()`。

## 6. 文件数与体积限制

- 静态托管（traesite.cn 的 StaticWeb）通常要求：**≤99 个文件** 且 **≤50 MiB**；超过可能被强制转换为需要 Node 运行时的形态。
- `manifest.json` 一般不计入；为保险，保持 ≤95 个文件。
- 控制方法：图片压缩（宽 1200—1600、jpg 80—85）、删除不再引用的旧图、把姿势/参考图拼成雪碧图（`scripts/pack_pose_sprites.py`），留下 5—10 个文件余量。
- 每次交付前跑 `python scripts/verify_site.py <站点目录>`，确认“文件数/大小/缺失引用/孤立文件”。

## 7. 打包

- zip 根目录直接包含 `index.html` 与 `assets/`（不要把整个父文件夹再包一层）。用 Python `zipfile` 写入相对路径，压缩级别 6。
- 打包后记录 zip 字节数与条目数；若用户使用 TRAE 上传，提醒其静态站点限制与 zip 根目录结构。

## 8. 发布到 traesite.cn / TRAE

- 发布前必须得到用户确认。若用户已在 TRAE 中打开项目并部署过同一站点，优先复用原站点（链接不变、可见性不变）。
- 通过 TRAE 对话框部署时，给它的指令要明确：项目目录、站点名（如“滇南冬游2027”）、保持所有人可见、链接不变、本次改了什么、完成后返回部署 ID/状态/线上字节数。
- 部署完成后**必须校验线上**：请求线上 `index.html`，比对字节数/特征字符串（如新页面标题、`pose_sheet_`、条目数），确认不是旧版；再报告站点名、URL、部署 ID、可见性。
- 高德模式部署后：确认站点精确域名已加入 Key 白名单（不带协议/路径/通配）；地图不显示先查白名单，再查 Key 是否为 Web 端（JS API）。
- 桌面自动化注意（Windows / omni_device_use）：
  - 先读 `computer-operator/SKILL.md`，绑定窗口并 `getState({screenshot:true})` 后再点击；
  - 若报 `INPUT_FOCUS_CHANGED` / 窗口无焦点：可尝试 `handoff()` 后重新 `getApp`；仍不行时不要反复重试，直接如实告知用户“本地已更新但线上未更新”，并给用户在 TRAE 对话框里可复制的一句话。
  - `trae-deploy.exe` 直接命令行调用可能返回 `MISSING_RUNTIME_CONTEXT`，必须经 TRAE 会话触发；不要自行设置 `TRAE_*`/`ICUBE_*` 环境变量。
- 发布后如果用户反馈“手机上点底部按钮报错”：先本地无头 Chrome 复现底部 5 个 Tab 与内部链接，定位到具体路由/视图异常，修复后重跑全部测试、重打包、重新部署并校验线上，再回复。

## 9. 交付前检查清单

- [ ] `index.html` 由 `assemble.py` 最新生成，字节数已记录。
- [ ] `node test.js` 全部 20 路由视图通过，`missing:` 为空，`poses` 数量 40—50。
- [ ] `check_feature_parity.py --map amap|fallback --transport ...` 无 FAIL。
- [ ] `check_images.py` 无 FAIL：真实来源 manifest 完整、无 AI 标记、每景点 ≥2 张不同图、总图量达标、无重复、姿势雪碧图达标；人工抽查无 AI/占位图。
- [ ] 无头 Chrome 手机 + 桌面：底部 5 Tab、全部内链、21 条路由无异常、404 为空；地图按天底部抽屉/自动聚焦、摄影四件套、天气趋势、预算/清单/收藏交互通过，关键截图人工看过。
- [ ] `verify_site.py`：文件数 ≤95（硬上限 99）、总大小 <50 MiB、无孤立/缺失文件。
- [ ] zip 已按根目录结构重打。
- [ ] 若发布：线上字节数与特征内容已核对；高德模式线上域名在白名单内；未发布则明确告知用户线上仍是旧版。
