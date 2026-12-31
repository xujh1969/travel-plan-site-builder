# travel-plan-site-builder

一个给 AI Agent 用的 **旅行路书网站生成 Skill**：把一份旅游计划（Excel / Word / PDF / 文本 / 截图）变成移动端优先、PC/手机自适应、可离线浏览的旅行网站。

> 以后只要传入一份旅游计划即可开始生成：`用 travel-plan-site-builder 把这份计划做成路书网站`

## 它能生成什么

- **移动端为主**：底部 5 个 Tab（首页 / 行程 / 景点 / 路线 / 更多），桌面端自动切换为顶部 12 项导航；单文件 `index.html` + `assets/`，hash 路由，静态托管或本地双击都能打开。
- **完整 21 条路由**：首页、每日行程、景点全库/景点深度页/片区页、地图、导航、天气、住宿、预算、清单、出片时间表、摄影技巧、拍照姿势、可颂找机位、出行锦囊/文章、美食、团队、更多。
- **不强制自驾**：支持 `self_drive`（自驾）/ `public`（公共交通 + 打车）/ `mixed`（混合）三种出行方式，导航、地图类别、预算、团队、清单、锦囊随交通方式适配。
- **地图可选**：
  - **高德 JS API 实景地图**：Skill 会给出申请 Web 端 Key + 安全密钥 + 精确域名白名单的步骤，用户提供后再继续接入；支持按天定制抽屉筛选与自动聚焦。
  - **轻量降级版**：不申请任何 Key，用真实经纬度可交互 SVG 路线图，同样支持按天筛选、自动聚焦、点位卡片和高德 URI 跳转。
- **天气趋势与穿衣指数**：Open-Meteo 多片区 16 天预报（无需 Key），全程/片区温度趋势、逐日天气卡、1—5 级穿衣指数、洋葱穿衣法，超期/失败自动回退气候参考值。
- **深度景点页**：每个重点景点独立页，正文 ≥800 字，含简介、6 格实用事实、4—6 个推荐打卡点/项目、历史典故（≥3 条）、风土人情、实用信息、家庭/团队提示、图集、周边、可颂找机位。
- **逐段路程细节**：精准导航目的地（停车场/游客中心/观景台/高铁站/航站楼/出口/打车点）、休息与补给点、搜索词复制、高德打开；每天页内也嵌入当日导航与休息点。
- **摄影四件套**：出片时间表、摄影技巧手册（日出/晚霞/云海/蓝调/银河/星轨/倒影/人像/长焦/手机）、40—50 个**真实摄影分享实拍**的拍照姿势（单人/双人/三人/多人，可拼雪碧图，不用 AI 生成图）、可颂找机位（搜索词复制 + 无公开深链说明）。
- **更多页 14 项子功能**：出片、摄影、姿势、可颂、预算、清单、住宿、团队、美食、锦囊、景点全库、地图、天气、导航，另有 3 张说明卡。
- **真实图片来源与反偷懒**：全站内容图片只能用真实摄影/真实来源，**禁止 AI 绘图、占位图、热链、同图复用**；每个景点至少 2 次不同角度搜索、下载至少 2 张不同实拍图（重点景点 3—4 张），全站本地真实图 ≥ `max(30, 2×景点数+12)`，并在 `assets/image_sources.json` 逐张登记来源、搜索词与 `ai_generated:false`，由 `check_images.py` 自动验收。
- **质量校验**：功能完整度检查脚本 `check_feature_parity.py`、图片真实性与数量检查 `check_images.py`、资源/文件数/体积检查 `verify_site.py`、本地桩测试、无头 Chrome 手机/桌面实测、打包与线上校验流程。

## 目录结构

```text
travel-plan-site-builder/
├── SKILL.md                       # Skill 入口：开工确认、页面树、构建与验收流程
├── references/
│   ├── feature-parity.md          # 完整功能清单与交付验收线（21 路由 / 摄影四件套 / 交通适配）
│   ├── amap-setup.md              # 高德 JS API 可选方案：申请步骤、白名单、轻量降级规范
│   ├── site-architecture.md       # 页面树、路由表、页面模块与互链
│   ├── data-model.md              # 数据字段规范与内容深度标准（含天气/地图/交通）
│   ├── design-system.md           # 视觉 tokens、组件、响应式与交互（含自定义选择抽屉）
│   ├── photography-guide.md       # 摄影四件套、真实姿势取图与雪碧图、可颂边界
│   ├── image-sourcing.md          # 真实图片采集与反偷懒硬规则：配额、搜索流程、来源清单
│   └── build-test-deploy.md       # 坐标投影、测试、功能与图片检查、文件限制、打包与发布
├── scripts/
│   ├── pack_pose_sprites.py       # 把多张参考图裁成 3:4 并拼成雪碧图
│   ├── verify_site.py             # 检查资源缺失、文件数、体积与孤立文件
│   ├── check_feature_parity.py    # 按功能基线检查站点是否漏页/漏模块
│   └── check_images.py            # 检查图片来源清单、AI 图标记、每景点图量、去重与雪碧图
└── assets/
    └── starter/index.html         # 覆盖 21 条路由的响应式单文件脚手架
```

## 安装

1. 下载本仓库（`Code → Download ZIP`）并解压，得到 `travel-plan-site-builder` 文件夹，确保其根目录直接包含 `SKILL.md`。
2. 把整个文件夹放进你的 Agent 用户级 skills 目录（例如豆包工作 / TRAE 的 `.user_skills` 目录，或在其「技能管理」中导入）。
3. 新开一个会话，确认技能列表中出现了 `travel-plan-site-builder`。

## 使用

把旅游计划文件（或粘贴的文字）发给 Agent，然后说：

```text
用 travel-plan-site-builder 把这份旅游计划做成一个路书网站，手机端为主。
```

Agent 会按 `SKILL.md` 的流程执行：读计划并锁定人数/天数/交通方式/预算口径 → 确认地图方案（高德 / 轻量版）→ 画页面树 → 核实景点资料 → 本地化图片 → 构建 → 本地实测与功能完整度检查 → 交付/发布。

如果选择高德 JS API，Agent 会先告诉你怎么申请 Key、安全密钥和添加网站域名白名单；**拿到后把 Key、安全密钥和站点域名告诉 AI，再继续下一步**。不申请则直接使用轻量版地图。

### 脚本单独使用

```bash
# 依赖：Python 3 + Pillow（仅拼雪碧图需要）
pip install pillow

# 把 raw/ 下的图片裁成 720×960 并拼成 3×3 雪碧图
python scripts/pack_pose_sprites.py --input ./raw --out ./site/assets \
  --prefix pose_sheet --cols 3 --rows 3 --cell-w 720 --cell-h 960

# 校验站点（文件数上限 99、体积上限 50MiB，可按需修改）
python scripts/verify_site.py ./site

# 检查功能完整度（地图模式 + 交通方式）
python scripts/check_feature_parity.py ./site --map amap --transport selfdrive
python scripts/check_feature_parity.py ./site --map fallback --transport public

# 检查图片真实来源与数量（反 AI 绘图/反少量图凑数）
python scripts/check_images.py ./site
```

`pack_pose_sprites.py` 支持 `--config items.json` 精确控制每张图的 `mode`（`crop` / `blur`）、`focus`、`trim`，输出 `pose_cells.json` 与 `pose_sprite.css`。

## 适用场景

- 家庭/朋友自驾游、公共交通自由行、多人多车的路书网站。
- 需要给同行者“打开链接就能看”的移动端攻略页。
- 需要深度景点介绍、拍照机位与姿势参考、天气穿衣、预算清单的旅行计划。
- 对已有路书网站做内容增删、改行程、改预算、替换图片、重新发布。

## 说明

- 门票、开放时间、预约规则等有时效性，生成内容会提示“以景区当日公告为准”。
- 站点图片均本地化到 `assets/`，**全部为真实摄影/真实来源，不使用 AI 绘图或占位图**；逐张登记在 `assets/image_sources.json`，图片来源说明随站点提供。
- 高德 Key/安全密钥会出现在纯前端代码中，域名白名单只能降低滥用风险；Skill 中已写明该限制。
- 发布（如 traesite.cn / TRAE）前会先本地验收，发布后校验线上版本再确认成功。
