#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""校验静态旅行站点：入口文件、assets 引用、文件数、总大小、孤立资源。

用法：python verify_site.py <site_dir> [--max-files 99] [--max-mib 50]
退出码 0 = 通过（允许仅有 warning 的孤立文件），1 = 存在缺失引用或超限。
"""
import argparse, os, re, sys
from pathlib import Path

ASSET_RE = re.compile(r"assets/[A-Za-z0-9_\-./]+?\.(?:jpg|jpeg|png|webp|gif|svg|mp4|webm|mp3|woff2?)", re.I)


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("site")
    ap.add_argument("--max-files", type=int, default=99)
    ap.add_argument("--max-mib", type=float, default=50.0)
    args = ap.parse_args()
    root = Path(args.site).resolve()
    problems, warnings = [], []
    if not root.is_dir():
        print("ERROR: not a directory:", root); sys.exit(1)
    index = root / "index.html"
    if not index.is_file() or index.stat().st_size < 500:
        problems.append("missing or empty index.html")

    files = [p for p in root.rglob("*") if p.is_file() and not any(part.startswith(".") for part in p.relative_to(root).parts)]
    total = sum(p.stat().st_size for p in files)
    count = len(files)
    if count > args.max_files:
        problems.append("file count %d > limit %d" % (count, args.max_files))
    if total > args.max_mib * 1024 * 1024:
        problems.append("total size %.2f MiB > limit %.1f MiB" % (total / 1024 / 1024, args.max_mib))

    refs, missing, dyn_prefixes = set(), [], set()
    if index.is_file():
        html = index.read_text(encoding="utf-8", errors="ignore")
        refs = set(ASSET_RE.findall(html))
        # 动态拼接的路径，如 assets/pose_sheet_"+n+".jpg：按前缀识别并纳入引用
        dyn_prefixes = set(re.findall(r"assets/([A-Za-z0-9_\-]+_)", html))
        for r in sorted(refs):
            if not (root / r).is_file():
                missing.append(r)
        for pre in sorted(dyn_prefixes):
            hits = [p.relative_to(root).as_posix() for p in root.glob("assets/" + pre + "*") if p.is_file()]
            refs.update(hits)
        if missing:
            problems.append("missing referenced assets: " + ", ".join(missing[:15]))
        # 检查站内 hash 链接格式（#/ 开头才是路由；其它 #xxx 需由 JS preventDefault 处理）
        bad_links = sorted(set(re.findall(r'href="#[^/][^"]*"', html)))
        if bad_links:
            warnings.append("non-route hash links found (must be handled by JS preventDefault, or they will break routing): " + ", ".join(bad_links[:10]))

    assets_dir = root / "assets"
    orphans = []
    if assets_dir.is_dir():
        for p in sorted(assets_dir.rglob("*")):
            if p.is_file():
                rel = p.relative_to(root).as_posix()
                if rel not in refs:
                    orphans.append(rel)
        if orphans:
            warnings.append("unreferenced assets (%d): %s" % (len(orphans), ", ".join(orphans[:12])))

    print("site: %s" % root)
    print("index.html: %s bytes" % (index.stat().st_size if index.is_file() else 0))
    print("files: %d / %d  |  size: %.2f / %.1f MiB" % (count, args.max_files, total / 1024 / 1024, args.max_mib))
    print("asset refs in index.html: %d | missing: %d | orphan assets: %d" % (len(refs), len(missing), len(orphans)))
    for w in warnings:
        print("WARN:", w)
    for p in problems:
        print("FAIL:", p)
    print("RESULT:", "PASS" if not problems else "FAIL")
    sys.exit(0 if not problems else 1)


if __name__ == "__main__":
    main()