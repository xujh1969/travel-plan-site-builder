#!/usr/bin/env python3
"""检查旅行路书站点的图片数量、真实来源、去重与 manifest。

用法:
  python check_images.py <site_dir> [--manifest assets/image_sources.json] [--spots N] [--poses N] [--strict]

强制要求:
  - assets/image_sources.json 存在且每张站内图片有记录
  - 所有记录 ai_generated === false
  - web 图片必须有 source_url / source_site / title / search_query
  - 每个 spot:<id> 至少 2 张不同文件，且不同景点不复用同一文件
  - 图片总数 >= max(30, 2 * 景点数 + 12)
  - 姿势雪碧图 >= ceil(pose_count / 9)，pose_count 40—50
  - 无重复字节图片；文件数 <= 99
"""
import argparse
import hashlib
import json
import math
import os
import re
import sys

ALLOWED_KINDS = {"hero", "spot", "area", "food", "topic", "stay", "pose", "photo", "other"}
IMG_EXT = (".jpg", ".jpeg", ".png", ".webp")
BAD_HOSTS = ("placehold.", "via.placeholder", "placeholder.com", "picsum.photos", "loremflickr", "example.com")
AI_NAME_RE = re.compile(r"(^|[/_\-.])(ai|aigc|midjourney|mj|dalle|sd|flux|seedream|jimeng|stablediffusion|generated)([_\-.]|$)", re.I)


def sha256_file(path):
    h = hashlib.sha256()
    with open(path, "rb") as f:
        for chunk in iter(lambda: f.read(65536), b""):
            h.update(chunk)
    return h.hexdigest()


def image_size(path):
    try:
        from PIL import Image
        with Image.open(path) as im:
            return im.size
    except Exception:
        return None


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("site_dir")
    ap.add_argument("--manifest", default=None, help="默认 <site_dir>/assets/image_sources.json")
    ap.add_argument("--spots", type=int, default=None, help="覆盖 manifest.spot_count")
    ap.add_argument("--poses", type=int, default=None, help="覆盖 manifest.pose_count")
    ap.add_argument("--strict", action="store_true", help="WARN 也视作失败")
    args = ap.parse_args()

    site = os.path.abspath(args.site_dir)
    index = os.path.join(site, "index.html")
    if not os.path.isfile(index):
        print(f"[FAIL] 找不到 {index}")
        sys.exit(1)
    with open(index, "r", encoding="utf-8", errors="replace") as f:
        html = f.read()

    results = []

    def add(level, cid, label, detail=""):
        results.append((level, cid, label, detail))

    # 1. 站内引用的图片
    used = set(m.replace("\\", "/") for m in re.findall(r"assets/[A-Za-z0-9_\-./]+\.(?:jpg|jpeg|png|webp)", html, flags=re.I))
    missing_files = [u for u in sorted(used) if not os.path.isfile(os.path.join(site, u.replace("/", os.sep)))]
    if missing_files:
        add("FAIL", "refs.missing", "页面引用的图片文件存在", "缺失: " + ", ".join(missing_files[:10]))
    else:
        add("PASS", "refs.missing", "页面引用的图片文件存在", f"{len(used)} 张")

    # 2. manifest
    mpath = args.manifest or os.path.join(site, "assets", "image_sources.json")
    if not os.path.isfile(mpath):
        add("FAIL", "manifest.exists", "图片来源清单 image_sources.json", f"缺少 {mpath}；每个真实图片必须有来源记录")
        manifest = {}
        images = []
    else:
        try:
            with open(mpath, "r", encoding="utf-8") as f:
                manifest = json.load(f)
            images = manifest.get("images", manifest) if isinstance(manifest, dict) else manifest
            if not isinstance(images, list):
                raise ValueError("images 必须是数组")
            add("PASS", "manifest.exists", "图片来源清单 image_sources.json", f"{len(images)} 条记录")
        except Exception as e:
            add("FAIL", "manifest.parse", "图片来源清单格式", str(e))
            manifest, images = {}, []

    spot_count = args.spots if args.spots is not None else manifest.get("spot_count")
    pose_count = args.poses if args.poses is not None else manifest.get("pose_count")
    try:
        spot_count = int(spot_count) if spot_count is not None else None
    except Exception:
        spot_count = None

    # 3. 每条 manifest 校验
    by_file = {}
    spot_groups = {}
    bad_manifest = []
    for i, it in enumerate(images):
        if not isinstance(it, dict):
            bad_manifest.append(f"第 {i + 1} 条不是对象")
            continue
        f = str(it.get("file", "")).replace("\\", "/")
        if not f:
            bad_manifest.append(f"第 {i + 1} 条缺 file")
            continue
        if f in by_file:
            bad_manifest.append(f"重复记录: {f}")
            continue
        by_file[f] = it
        kind = it.get("kind")
        if kind not in ALLOWED_KINDS:
            bad_manifest.append(f"{f} kind 无效: {kind}")
        if it.get("ai_generated") is not False:
            bad_manifest.append(f"{f} ai_generated 必须为 false（检测到 AI 生成图或其字段缺失）")
        st = it.get("source_type")
        if st not in ("web", "user_provided"):
            bad_manifest.append(f"{f} source_type 必须为 web 或 user_provided")
        elif st == "web":
            url = str(it.get("source_url", "")).strip()
            if not url.startswith("http"):
                bad_manifest.append(f"{f} 缺少有效 source_url")
            elif any(h in url.lower() for h in BAD_HOSTS):
                bad_manifest.append(f"{f} 使用了占位/随机图源: {url}")
            for k in ("source_site", "title", "search_query"):
                if not str(it.get(k, "")).strip():
                    bad_manifest.append(f"{f} 缺少 {k}")
        else:  # user_provided
            if not (str(it.get("source_url", "")).strip() or str(it.get("source_note", "")).strip()):
                bad_manifest.append(f"{f} 用户素材缺少 source_url/source_note")
        # 文件存在
        if not os.path.isfile(os.path.join(site, f.replace("/", os.sep))):
            bad_manifest.append(f"{f} manifest 中的文件不存在")
        # spot 分组
        if kind == "spot":
            uf = str(it.get("used_for", ""))
            m = re.match(r"spot:(.+)$", uf)
            if not m:
                bad_manifest.append(f"{f} kind=spot 但 used_for 不是 spot:<id>")
            else:
                spot_groups.setdefault(m.group(1), []).append(f)

    if bad_manifest:
        add("FAIL", "manifest.fields", "manifest 字段与来源真实性", "；".join(bad_manifest[:10]))
    else:
        add("PASS", "manifest.fields", "manifest 字段与来源真实性", "无 AI 图、来源字段齐全")

    # 4. 引用与 manifest 对齐
    used_not_in_manifest = sorted(used - set(by_file.keys()))
    if used_not_in_manifest:
        add("FAIL", "manifest.coverage", "每张引用图片都有来源记录", "缺少记录: " + ", ".join(used_not_in_manifest[:10]))
    else:
        add("PASS", "manifest.coverage", "每张引用图片都有来源记录", "")
    unused_manifest = sorted(set(by_file.keys()) - used)
    if unused_manifest:
        add("WARN", "manifest.unused", "manifest 中未被引用的图片", ", ".join(unused_manifest[:10]))

    # 5. 总量与景点配额
    required_total = max(30, 2 * (spot_count or 0) + 12)
    if len(used) < required_total:
        add("FAIL", "quota.total", "真实图片总量", f"仅 {len(used)} 张，低于最低要求 {required_total} 张（max(30, 2×景点数+12)）")
    else:
        add("PASS", "quota.total", "真实图片总量", f"{len(used)} 张 ≥ {required_total}")

    if spot_count:
        if len(spot_groups) < spot_count:
            add("FAIL", "quota.spots", "每个景点都有实拍图", f"manifest 只登记了 {len(spot_groups)} 个景点，计划有 {spot_count} 个")
        else:
            add("PASS", "quota.spots", "每个景点都有实拍图", f"{len(spot_groups)}/{spot_count} 个")
        under = {k: v for k, v in spot_groups.items() if len(set(v)) < 2}
        if under:
            add("FAIL", "quota.spot2", "每个景点至少 2 张不同图", "不足 2 张: " + ", ".join(f"{k}({len(set(v))})" for k, v in under.items())[:300])
        else:
            add("PASS", "quota.spot2", "每个景点至少 2 张不同图", "")
        # 同一文件不得被多个景点使用
        file_owner = {}
        cross = []
        for sid, files in spot_groups.items():
            for f in files:
                if f in file_owner and file_owner[f] != sid:
                    cross.append(f"{f}: {file_owner[f]} & {sid}")
                file_owner[f] = sid
        if cross:
            add("FAIL", "quota.reuse", "不同景点不复用同一图片", "; ".join(cross[:5]))
        else:
            add("PASS", "quota.reuse", "不同景点不复用同一图片", "")
    else:
        add("WARN", "quota.spots", "景点数量未声明", "manifest 缺少 spot_count，且未传 --spots，无法校验每景点 2 张下限")

    # 6. 姿势雪碧图
    asset_dir = os.path.join(site, "assets")
    sheets = []
    if os.path.isdir(asset_dir):
        sheets = [n for n in os.listdir(asset_dir) if re.match(r"pose_sheet_\d+\.(jpg|jpeg|png|webp)$", n, re.I)]
    try:
        pc = int(pose_count) if pose_count is not None else None
    except Exception:
        pc = None
    if pc is None:
        add("FAIL", "poses.count", "姿势数量声明", "manifest 缺少 pose_count，且未传 --poses；需 40—50 个真实姿势")
    else:
        if pc < 40 or pc > 50:
            add("WARN", "poses.count", "姿势数量", f"{pc} 个；建议 40—50 个")
        else:
            add("PASS", "poses.count", "姿势数量", f"{pc} 个")
        need_sheets = math.ceil(pc / 9)
        if len(sheets) < need_sheets:
            add("FAIL", "poses.sheets", "姿势雪碧图数量", f"{pc} 个姿势需要 ≥{need_sheets} 张 3×3 雪碧图，实际只有 {len(sheets)} 张")
        else:
            add("PASS", "poses.sheets", "姿势雪碧图数量", f"{len(sheets)} 张 ≥ {need_sheets}")

    # 7. 重复字节 / 可疑 AI 文件名 / 尺寸
    hashes = {}
    dups = []
    for u in sorted(used):
        fp = os.path.join(site, u.replace("/", os.sep))
        if os.path.isfile(fp):
            h = sha256_file(fp)
            if h in hashes:
                dups.append(f"{u} == {hashes[h]}")
            else:
                hashes[h] = u
    if dups:
        add("FAIL", "dups", "无重复字节图片", "; ".join(dups[:8]))
    else:
        add("PASS", "dups", "无重复字节图片", "")

    suspicious = [u for u in used if AI_NAME_RE.search(u)]
    if suspicious:
        add("WARN", "ai.filename", "可疑 AI 文件名", ", ".join(suspicious[:8]))

    small = []
    dims_ok = 0
    for u in sorted(used):
        fp = os.path.join(site, u.replace("/", os.sep))
        if not os.path.isfile(fp):
            continue
        wh = image_size(fp)
        if wh:
            dims_ok += 1
            w, h = wh
            if re.search(r"pose_sheet_", u, re.I):
                if w < 1800 or h < 2400:
                    add("WARN", "dims.sheet", "姿势雪碧图尺寸", f"{u}: {w}×{h}（建议 2160×2880）")
            elif w < 640 or h < 420:
                small.append(f"{u}({w}×{h})")
    if small:
        add("WARN", "dims.small", "图片尺寸偏小", f"{len(small)} 张低于 640×420: " + ", ".join(small[:6]))
    elif dims_ok:
        add("PASS", "dims", "图片尺寸检查", f"{dims_ok} 张")

    # 8. 文件数限制
    nfiles = sum(len(fs) for _, _, fs in os.walk(site))
    if nfiles > 99:
        add("FAIL", "files.count", "静态托管文件数", f"{nfiles} 个，超过 99 上限；请压缩/合并雪碧图/删除旧图")
    elif nfiles > 95:
        add("WARN", "files.count", "静态托管文件数", f"{nfiles}/99，接近上限")
    else:
        add("PASS", "files.count", "静态托管文件数", f"{nfiles}/99")

    # 输出
    fail = sum(1 for r in results if r[0] == "FAIL")
    warn = sum(1 for r in results if r[0] == "WARN")
    for level, cid, label, detail in results:
        print(f"[{level:4}] {cid:<18} {label}" + (f" — {detail}" if detail else ""))
    print("-" * 72)
    print(f"站点: {index}")
    print(f"图片: 引用 {len(used)} 张 / manifest {len(by_file)} 条 / 景点 {spot_count if spot_count is not None else '?'} / 姿势 {pc if pc is not None else '?'}")
    print(f"结果: PASS={sum(1 for r in results if r[0] == 'PASS')} WARN={warn} FAIL={fail}")
    if fail or (args.strict and warn):
        print("结论: 未通过，请补齐真实图片/来源清单后重跑。")
        sys.exit(1)
    print("结论: 通过。")


if __name__ == "__main__":
    main()
