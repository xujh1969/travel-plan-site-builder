#!/usr/bin/env python3
"""检查生成的旅行路书站点是否满足 feature-parity 基线。

用法:
  python check_feature_parity.py <site_dir> --map amap|fallback --transport selfdrive|public|mixed [--strict]

退出码: 0 全部通过(可有 WARN，除非 --strict); 1 存在 FAIL。
只用标准库，可在任何有 Python 3 的环境运行。
"""
import argparse
import os
import re
import sys

REQUIRED_ROUTES = [
    "#/home", "#/days", "#/day/", "#/spots", "#/spot/", "#/area/",
    "#/map", "#/nav", "#/weather", "#/stay", "#/budget", "#/checklist",
    "#/photo", "#/skills", "#/poses", "#/kesong", "#/topics", "#/topic/",
    "#/food", "#/team", "#/more",
]

# (id, 说明, 必须出现的候选关键词组; 每组内是“任一命中”，组间是 AND)
COMMON_CHECKS = [
    ("nav.tabs", "底部 5 Tab 与顶部导航", [
        ["tabbar"], ["首页", "行程", "景点", "路线", "更多"],
        ["地图"], ["导航"], ["天气"], ["出片"], ["摄影"], ["姿势"], ["预算"], ["清单"],
    ]),
    ("home", "首页模块", [
        ["hero", "Hero"], ["alert", "提醒"], ["hscroll", "横滑"], ["工具", "tool-grid"], ["美食"],
    ]),
    ("day", "每日页模块", [
        ["时间轴", "tl"], ["今天会去", "mini-spots"], ["上一", "下一天", "D1"],
        ["住宿"], ["门票"], ["海拔"], ["天气"],
    ]),
    ("spot.depth", "景点深度字段", [
        ["历史典故"], ["风土人情"], ["打卡点"], ["实用信息"], ["可颂"],
        ["gallery", "图集"], ["nearby", "顺路", "周边"], ["哪些天", "行程衔接"],
    ]),
    ("spots.lib", "景点库搜索/收藏/片区", [
        ["spotq", "搜索"], ["我的收藏", "收藏"], ["片区"], ["area/"],
    ]),
    ("room", "住宿页", [["住宿"], ["订房"], ["晚"] ]),
    ("budget", "预算页", [["费用预算", "预算"], ["人均"], ["合计"], ["budgetbody", "budget"] ]),
    ("check", "行前清单", [["行前清单"], ["重置", "ckreset"], ["localStorage"], ["进度", "ckbar"]]),
    ("team", "团队页", [["团队"], ["分工"], ["分摊"], ["规矩", "约定"]]),
    ("food", "美食页", [["美食"], ["必吃", "吃什么"], ["哪里吃", "推荐"]]),
    ("topics", "锦囊列表与文章", [["锦囊"], ["article", "ARTICLES"], ["topic/"]]),
    ("more", "更多页 14 入口 + 说明卡", [
        ["more", "更多"],
        ["出片", "photo"], ["摄影", "skills"], ["姿势", "poses"], ["可颂", "kesong"],
        ["预算", "budget"], ["清单", "checklist"], ["住宿", "stay"], ["团队", "team"],
        ["美食", "food"], ["锦囊", "topics"], ["景点", "spots"], ["地图", "map"],
        ["天气", "weather"], ["导航", "nav"],
        ["关于", "图片来源", "离线"],
    ]),
    ("photo", "出片时间表 #/photo", [
        ["出片时间表", "出片"], ["日出"], ["日落", "晚霞"], ["蓝调"], ["黄金"],
        ["photo"], ["当天行程", "day/"],
    ]),
    ("skills", "摄影技巧手册 #/skills", [
        ["摄影技巧"], ["日出"], ["晚霞", "日落"], ["银河"], ["星轨"],
        ["steps", "第 1 步", "步骤"], ["mistake", "坑"], ["params", "参数"],
    ]),
    ("poses", "拍照姿势 #/poses", [
        ["拍照姿势", "pose"], ["单人"], ["双人"], ["三人"], ["多人", "家长团"],
        ["pose_sheet_"], ["lbpose", "openPoseLb", "data-lb-pose"], ["口诀", "家长团"], ["来源"],
    ]),
    ("kesong", "可颂找机位 #/kesong", [
        ["可颂"], ["机位"], ["官网", "kesong.co"], ["复制"],
        ["没有公开", "无公开", "深链", "没有公开的网页版"], ["搜索词"],
    ]),
    ("weather", "天气与穿衣指数 #/weather", [
        ["天气"], ["穿衣指数", "外套", "穿衣"], ["洋葱"],
        ["Open-Meteo", "open-meteo", "temperature_2m"], ["日出", "sunrise"],
    ]),
    ("map.base", "地图/路线基础", [
        ["#/map"], ["按天", "日程"], ["全部日程", "全部"], ["当天点位", "点位"],
        ["景点", "住宿", "餐饮", "加油", "交通", "休息"],
    ]),
    ("interactive", "通用交互", [
        ["data-copy", "复制"], ["lightbox", 'class="lb', "openLb"], ["toast"],
        ["reveal", "prefers-reduced-motion"],
    ]),
    ("no.placeholder", "无占位文本", [["TODO", "待补齐", "待填充", "Lorem ipsum"]]),
]

# 这些是“禁止出现”的占位文本，单独处理
FORBIDDEN_PLACEHOLDERS = ["TODO", "待补齐", "待填充", "Lorem ipsum"]


def read_site(site_dir):
    index = os.path.join(site_dir, "index.html")
    if not os.path.isfile(index):
        print(f"[FAIL] 找不到 {index}")
        sys.exit(1)
    with open(index, "r", encoding="utf-8", errors="replace") as f:
        html = f.read()
    return index, html


def any_in(html, words):
    low = html.lower()
    return any(w.lower() in low for w in words)


def check_group(results, cid, label, groups, html):
    missing = []
    for variants in groups:
        if not any_in(html, variants):
            missing.append("/".join(variants))
    if missing:
        results.append(("FAIL", cid, label, "缺少关键词组: " + ", ".join(missing)))
    else:
        results.append(("PASS", cid, label, ""))


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("site_dir", help="站点目录（包含 index.html 和 assets/）")
    ap.add_argument("--map", choices=["amap", "fallback"], required=True)
    ap.add_argument("--transport", choices=["selfdrive", "public", "mixed"], required=True)
    ap.add_argument("--strict", action="store_true", help="WARN 也视作失败")
    args = ap.parse_args()

    index, html = read_site(args.site_dir)
    results = []

    # 1) 路由标记
    missing_routes = [r for r in REQUIRED_ROUTES if r not in html]
    if missing_routes:
        results.append(("FAIL", "routes", "21 条必需路由", "缺少路由标记: " + ", ".join(missing_routes)))
    else:
        results.append(("PASS", "routes", "21 条必需路由", ""))

    # 2) 通用功能
    for cid, label, groups in COMMON_CHECKS:
        if cid == "no.placeholder":
            found = [w for w in FORBIDDEN_PLACEHOLDERS if w.lower() in html.lower()]
            if found:
                results.append(("FAIL", cid, label, "发现占位文本: " + ", ".join(found)))
            else:
                results.append(("PASS", cid, label, ""))
            continue
        check_group(results, cid, label, groups, html)

    # 3) 地图模式
    if args.map == "amap":
        groups = [
            ["AMap", "amap"],
            ["_AMapSecurityConfig", "securityJsCode"],
            ["webapi.amap.com"],
            ["setFitView", "setZoomAndCenter"],
            ["uri.amap.com", "高德打开", "高德"],
            ["mp-panel", "mp-opt", "mapdaysel", "mappointsel"],
        ]
        check_group(results, "map.amap", "高德 JS API 模式", groups, html)
    else:
        groups = [
            ["viewBox", "viewbox"],
            ["<svg", "svg"],
            ["schematic", "route-svg", "routeMap", "route-map", "SVG", "svg"],
            ["mp-panel", "mp-opt", "mapdaysel", "mappointsel"],
            ["setViewBox", "viewBox", "fitToVisible", "fitMapToVisible", "zoom"],
            ["uri.amap.com", "高德"],
        ]
        check_group(results, "map.fallback", "轻量降级地图模式", groups, html)
        if "webapi.amap.com" in html:
            results.append(("WARN", "map.fallback.script", "轻量模式未加载高德脚本", "仍检测到 webapi.amap.com 字符串；确认 fallback 模式不会实际加载"))

    # 禁止原生 select 作为地图选择器（页面里不应有裸露的 <select> 选择器）
    selects = re.findall(r"<select\b[^>]*>", html, flags=re.I)
    if selects:
        results.append(("WARN", "select.native", "自定义选择面板", f"发现 {len(selects)} 个原生 <select>；若用于地图按天/点位选择请改为自定义 .mp-* 面板"))

    # 4) 交通方式
    if args.transport == "selfdrive":
        groups = [["加油"], ["服务区", "休息区", "休息点", "休息"], ["自驾", "租车", "取车", "车程"]]
        check_group(results, "transport.selfdrive", "自驾交通适配", groups, html)
    elif args.transport == "public":
        groups = [["公共交通", "公交", "高铁", "动车", "大巴", "机场"], ["打车", "换乘", "车站", "航站楼", "包车"]]
        check_group(results, "transport.public", "公共交通适配", groups, html)
        if "取车后" in html:
            results.append(("WARN", "transport.public.trace", "公共交通模式残留自驾文案", "检测到“取车后”，确认是条件分支/说明文字而非正文要求"))
    else:
        groups = [["自驾", "租车", "取车"], ["公共交通", "高铁", "动车", "大巴", "打车", "车站"], ["混合", "分段"]]
        check_group(results, "transport.mixed", "混合出行适配", groups, html)

    # 5) assets/pose_sheet 存在性（若站点有 assets 目录）
    assets = os.path.join(args.site_dir, "assets")
    if os.path.isdir(assets):
        names = os.listdir(assets)
        sheets = sorted([n for n in names if re.match(r"pose_sheet_\d+\.(jpg|jpeg|png|webp)$", n, re.I)])
        referenced = set(re.findall(r"pose_sheet_\d+\.(?:jpg|jpeg|png|webp)", html, flags=re.I))
        if len(sheets) < 1:
            results.append(("FAIL", "pose.sheets", "姿势雪碧图文件", "assets/ 下缺少 pose_sheet_N.jpg"))
        elif len(referenced) and len(set(referenced)) > len(sheets):
            results.append(("FAIL", "pose.sheets.ref", "姿势雪碧图引用", f"引用了 {len(set(referenced))} 张但只存在 {len(sheets)} 张"))
        else:
            results.append(("PASS", "pose.sheets", "姿势雪碧图文件", f"{len(sheets)} 张"))
        nfiles = sum(len(fs) for _, _, fs in os.walk(args.site_dir))
        if nfiles > 99:
            results.append(("FAIL", "assets.count", "静态托管文件数", f"{nfiles} 个文件，超过 99 上限"))
        else:
            results.append(("PASS", "assets.count", "静态托管文件数", f"{nfiles}/99"))

    # 输出
    width = max(len(x[1]) for x in results) if results else 10
    fail = warn = 0
    for level, cid, label, detail in results:
        print(f"[{level:4}] {cid:<22} {label}" + (f" — {detail}" if detail else ""))
        if level == "FAIL":
            fail += 1
        elif level == "WARN":
            warn += 1
    print("-" * 70)
    print(f"站点: {index}")
    print(f"模式: map={args.map}, transport={args.transport}")
    print(f"结果: PASS={sum(1 for r in results if r[0]=='PASS')} WARN={warn} FAIL={fail}")
    if fail or (args.strict and warn):
        print("结论: 未通过，请修复后重新运行。")
        sys.exit(1)
    print("结论: 通过。")


if __name__ == "__main__":
    main()
