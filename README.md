# travel-plan-site-builder

一个给 AI Agent 用的 **旅行路书网站生成 Skill**：把一份旅游计划（Excel / Word / PDF / 文本 / 截图）变成移动端优先、PC/手机自适应、可离线浏览的旅行网站。

> 以后只要传入一份旅游计划即可开始生成：`用 travel-plan-site-builder 把这份计划做成路书网站`

## 它能生成什么

- **移动端为主**：底部 5 个 Tab（首页 / 行程 / 景点 / 路线 / 更多），桌面端自动切换为顶部导航；单文件 `index.html` + `assets/`，hash 路由，静态托管或本地双击都能打开。
- **每日行程**：时间轴、路线、里程车程、住宿、餐食、提醒，每天一页。
- **深度景点页**：简介、历史典故（多条）、风土人情、推荐打卡点与项目、拍法、实用信息（门票/时间/时长/停车）、可颂找机位。
- **路线与导航**：按真实经纬度绘制“上北下南”的路线图；逐段给出精准导航目的地、停车、休息点、加油站/充电站。
- **预算与清单**：分项区间 + 合计 + 人均，支持人数/车辆口径切换；行前清单可勾选并本地保存。
- **摄影与姿势**：出片时间表、摄影技巧手册（日出/晚霞/云海/蓝调/银河/星轨/倒影/人像/长焦/手机）；40—50 个**真实摄影分享实拍**的拍照姿势（单人/双人/三人/多人），不用 AI 生成图。
- **可颂找机位**：为每个景点生成搜索词 + 一键复制，并如实说明可颂没有公开的机位深链。
- **发布校验**：本地桩测试、无头 Chrome 手机/桌面实测、文件数与体积检查、打包与线上校验流程。

## 目录结构

```text
travel-plan-site-builder/
├── SKILL.md                       # Skill 入口：触发条件与 7 步工作流
├── references/
│   ├── site-architecture.md       # 完整页面树、路由表、页面模块与互链
│   ├── data-model.md              # 数据字段规范与内容深度标准
│   ├── design-system.md           # 视觉 tokens、组件、响应式与交互
│   ├── photography-guide.md       # 摄影技巧、真实姿势取图与雪碧图、可颂边界
│   └── build-test-deploy.md       # 坐标投影、测试、文件限制、打包与发布
├── scripts/
│   ├── pack_pose_sprites.py       # 把多张参考图裁成 3:4 并拼成雪碧图
│   └── verify_site.py             # 检查资源缺失、文件数、体积与孤立文件
└── assets/
    └── starter/index.html         # 可直接运行的响应式单文件网站骨架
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

Agent 会按 `SKILL.md` 的流程执行：读计划并锁定人数/天数/预算口径 → 画页面树 → 核实景点资料 → 本地化图片 → 构建 → 本地实测 → 交付/发布。

### 脚本单独使用

```bash
# 依赖：Python 3 + Pillow
pip install pillow

# 把 raw/ 下的图片裁成 720×960 并拼成 3×3 雪碧图
python scripts/pack_pose_sprites.py --input ./raw --out ./site/assets \
  --prefix pose_sheet --cols 3 --rows 3 --cell-w 720 --cell-h 960

# 校验站点（文件数上限 99、体积上限 50MiB，可按需修改）
python scripts/verify_site.py ./site
```

`pack_pose_sprites.py` 支持 `--config items.json` 精确控制每张图的 `mode`（`crop` / `blur`）、`focus`、`trim`，输出 `pose_cells.json` 与 `pose_sprite.css`。

## 适用场景

- 家庭/朋友自驾游、多人多车、长线行程的路书网站。
- 需要给同行者“打开链接就能看”的移动端攻略页。
- 需要深度景点介绍、拍照机位与姿势参考、预算清单的旅行计划。
- 对已有路书网站做内容增删、改行程、改预算、替换图片、重新发布。

## 说明

- 门票、开放时间、预约规则等有时效性，生成内容会提示“以景区当日公告为准”。
- 站点图片均本地化到 `assets/`，图片来源说明随站点提供；拍照姿势只采用公开真实摄影分享，不使用 AI 生成图。
- 发布（如 traesite.cn / TRAE）前会先本地验收，发布后校验线上版本再确认成功。