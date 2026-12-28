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
├── 30_app1.js 31_app2.js 32_app3.js 33_nav_app.js  # 视图函数 + 路由
└── assemble.py         # 按顺序拼接写回 index.html，打印字节数与 JS 字符数
```

- `assemble.py` 输出后必须记录 `index.html` 字节数和 JS 字符数，便于部署后对比线上。
- 所有数据集中在 `DB`；视图函数只读数据不写死日期/数字。
- 如果只是改内容，改数据文件再跑 `assemble.py`；不要只在生成后的 `index.html` 里改。

## 2. 路线图坐标（上北下南）

- 用每个片区/节点的真实经纬度 `lat/lon` 做等距圆柱投影：

```python
x = (lon - lon_min) / (lon_max - lon_min) * (W - 2*margin) + margin
y = (lat_max - lat) / (lat_max - lat_min) * (H - 2*margin) + margin
```

- 即纬度越大（越北）`y` 越小（越靠上）；经度越大（越东）`x` 越大（越靠右）。画完拿真实地图核对相对方位（例如“东川红土地在昆明北边”）。
- SVG 用 `viewBox="0 0 W H"`，节点 `<g data-area="...">` 绑点击跳 `#/area/<id>`，路径用虚线 + 文字标注 km/时长。

## 3. 桩测试（不开浏览器，秒级）

写一个 Node 脚本（例如 `test.js`）用 `vm` 执行拼好的 JS，桩 `document/window/location/localStorage/IntersectionObserver`，然后：

- 依次调用每个 `view*()`，断言返回长度 > 阈值（预算页可 400，其余 800+）。
- `DB.spots.forEach` 调用 `viewSpot(id)`，断言包含“可颂”且 `s.history/custom/tips` 非空。
- 每个 area、topic、day 都渲染一遍。
- 正则收集所有 `assets/xxx.jpg` 引用并检查文件存在；再额外检查雪碧图 `pose_sheet_1..N.jpg`。
- 输出 `poses: 总数`、`missing: ...`（必须为空）。

## 4. 无头 Chrome 实测（必须做）

- 起一个本地静态服务器（Node `http.createServer`）指向站点目录。
- 用 Chrome `--headless=new --remote-debugging-port=<port>` + CDP（Node 内置 `WebSocket`，Node 22 可用）：
  - `Emulation.setDeviceMetricsOverride` 设 `390×844, deviceScaleFactor:2, mobile:true`，再测 `1280×900`。
  - 监听 `Runtime.exceptionThrown`、`Log.entryAdded(error)`、`window.onerror`。
  - 逐个点击底部 5 个 `#tabbar a`，断言每个路由渲染长度正常、无异常。
  - 遍历 `a[href^="#/"]` 的所有内链，逐个访问，断言无异常且 `#app` 长度 >300；收集 404 资源列表（必须为空）。
  - 特写测试：路线图节点点击、姿势卡片点击放大（检查 `#lbpose` 的 `display/background-image/background-position`）、分类跳转（`scrollY > 0` 且 hash 没被改）、清单勾选、预算切换。
  - 手机与桌面各截关键页图，人工看一遍：标题是否截断、卡片是否挤压、底部栏是否遮内容。
- 结束时 kill Chrome 子进程与 server，避免残留进程影响下一次测试。
- 常见坑：路由是 hash，`href="#sk-xxx"` 会被 `parseHash` 当成页面名导致整页空白——页内锚点必须用 `data-*` + JS 滚动；底部 Tab 路由写错或视图抛错会导致点击报错，每次改完必须重点回归。

## 5. 文件数与体积限制

- 静态托管（traesite.cn 的 StaticWeb）通常要求：**≤99 个文件** 且 **≤50 MiB**；超过可能被强制转换为需要 Node 运行时的形态。
- `manifest.json` 一般不计入；为保险，保持 ≤95 个文件。
- 控制方法：图片压缩（宽 1200—1600、jpg 80—85）、删除不再引用的旧图、把姿势/参考图拼成雪碧图（`scripts/pack_pose_sprites.py`），留下 5—10 个文件余量。
- 每次交付前跑 `scripts/verify_site.py <站点目录>`，确认“文件数/大小/缺失引用/孤立文件”。

## 6. 打包

- zip 根目录直接包含 `index.html` 与 `assets/`（不要把整个父文件夹再包一层）。用 Python `zipfile` 写入相对路径，压缩级别 6。
- 打包后记录 zip 字节数与条目数。

## 7. 发布到 traesite.cn / TRAE

- 发布前必须得到用户确认。若用户已在 TRAE 中打开项目并部署过同一站点，优先复用原站点（链接不变、可见性不变）。
- 通过 TRAE 对话框部署时，给它的指令要明确：项目目录、站点名（如“滇南冬游2027”）、保持所有人可见、链接不变、本次改了什么、完成后返回部署 ID/状态/线上字节数。
- 部署完成后**必须校验线上**：请求线上 `index.html`，比对字节数/特征字符串（如新页面标题、`pose_sheet_`、条目数），确认不是旧版；再报告站点名、URL、部署 ID、可见性。
- 桌面自动化注意（Windows / omni_device_use）：
  - 先读 `computer-operator/SKILL.md`，绑定窗口并 `getState({screenshot:true})` 后再点击；
  - 若报 `INPUT_FOCUS_CHANGED` / 窗口无焦点：可尝试 `handoff()` 后重新 `getApp`；仍不行时不要反复重试，直接如实告知用户“本地已更新但线上未更新”，并给用户在 TRAE 对话框里可复制的一句话。
  - `trae-deploy.exe` 直接命令行调用可能返回 `MISSING_RUNTIME_CONTEXT`，必须经 TRAE 会话触发；不要自行设置 `TRAE_*`/`ICUBE_*` 环境变量。
- 发布后如果用户反馈“手机上点底部按钮报错”：先本地无头 Chrome 复现底部 5 个 Tab 与内部链接，定位到具体路由/视图异常，修复后重跑全部测试、重打包、重新部署并校验线上，再回复。

## 8. 交付前检查清单

- [ ] `index.html` 由 `assemble.py` 最新生成，字节数已记录。
- [ ] `node test.js` 全部视图通过，`missing:` 为空，`poses` 数量正确。
- [ ] 无头 Chrome 手机 + 桌面：5 个底部 Tab 可点、全部内链无异常、404 为空，关键截图人工看过。
- [ ] `verify_site.py`：文件数 ≤95（硬上限 99）、总大小 <50 MiB、无孤立/缺失文件。
- [ ] zip 已按根目录结构重打。
- [ ] 若发布：线上字节数与特征内容已核对；未发布则明确告知用户线上仍是旧版。