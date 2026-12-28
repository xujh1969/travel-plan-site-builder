#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""把多张参考图裁成统一画幅并拼成雪碧图，输出 cells.json + sprite.css。

用法：
  python pack_pose_sprites.py --input ./raw --out ../site/assets \
      --prefix pose_sheet --cols 3 --rows 3 --cell-w 720 --cell-h 960

可选 --config items.json 精确指定每张图的处理方式：
[
  {"id": "s01", "file": "a.jpg", "mode": "crop", "focus": [0.5, 0.5]},
  {"id": "g05", "file": "b.jpg", "mode": "blur", "trim": [0, 0, 1200, 800]},
  {"id": "d05", "file": "c.jpg", "mode": "crop", "trim": [0, 300, 1080, 1740]}
]
- mode=crop：按 focus 裁成 cell 比例（默认 center）
- mode=blur：背景高斯模糊压暗 + 完整前景居中（适合宽幅/多人照，不裁人）
- trim=[l,t,r,b]：先裁掉标题/水印再处理
不传 --config 时按文件名排序自动处理，宽幅图自动用 blur。

依赖：Pillow (`pip install pillow`)
"""
import argparse, json, math, os, sys
from PIL import Image, ImageFilter, ImageEnhance, ImageOps


def load_items(args):
    if args.config:
        raw = json.load(open(args.config, encoding="utf-8"))
        if isinstance(raw, dict):
            raw = raw.get("items", [])
        items = []
        for it in raw:
            p = it["file"]
            if not os.path.isabs(p):
                p = os.path.join(args.input, p)
            items.append(dict(id=it["id"], path=p, mode=it.get("mode", "auto"),
                              focus=tuple(it.get("focus", (0.5, 0.5))), trim=it.get("trim")))
        return items
    exts = (".jpg", ".jpeg", ".png", ".webp", ".bmp")
    names = sorted(f for f in os.listdir(args.input) if f.lower().endswith(exts))
    items = []
    for f in names:
        stem = os.path.splitext(f)[0]
        items.append(dict(id=stem, path=os.path.join(args.input, f), mode="auto",
                          focus=(0.5, 0.5), trim=None))
    return items


def make_cell(it, cw, ch, bg_color=(243, 236, 224)):
    im = ImageOps.exif_transpose(Image.open(it["path"])).convert("RGB")
    if it.get("trim"):
        im = im.crop(tuple(it["trim"]))
    w, h = im.size
    tr = cw / ch
    mode = it.get("mode", "auto")
    if mode == "auto":
        ratio = w / h
        mode = "blur" if (ratio > 1.15 or ratio < 0.55) else "crop"
    if mode == "blur":
        bg = im.copy()
        s = max(cw / w, ch / h)
        bg = bg.resize((max(cw, math.ceil(w * s)), max(ch, math.ceil(h * s))), Image.LANCZOS)
        l = (bg.width - cw) // 2
        t = (bg.height - ch) // 2
        bg = bg.crop((l, t, l + cw, t + ch)).filter(ImageFilter.GaussianBlur(26))
        bg = ImageEnhance.Brightness(bg).enhance(0.58)
        fg = im.copy()
        fs = min(cw / w, ch / h)
        fg = fg.resize((max(1, round(w * fs)), max(1, round(h * fs))), Image.LANCZOS)
        bg.paste(fg, ((cw - fg.width) // 2, (ch - fg.height) // 2))
        return bg
    fx, fy = it.get("focus", (0.5, 0.5))
    if w / h > tr:
        nw, nh = int(round(h * tr)), h
        l, t = int(round((w - nw) * fx)), 0
    else:
        nw, nh = w, int(round(w / tr))
        l, t = 0, int(round((h - nh) * fy))
    return im.crop((l, t, l + nw, t + nh)).resize((cw, ch), Image.LANCZOS)


def main():
    ap = argparse.ArgumentParser(description="Pack images into 3:4 sprite sheets")
    ap.add_argument("--input", required=True, help="directory of source images")
    ap.add_argument("--out", required=True, help="output directory, e.g. site/assets")
    ap.add_argument("--prefix", default="pose_sheet", help="output file prefix")
    ap.add_argument("--cols", type=int, default=3)
    ap.add_argument("--rows", type=int, default=3)
    ap.add_argument("--cell-w", type=int, default=720)
    ap.add_argument("--cell-h", type=int, default=960)
    ap.add_argument("--quality", type=int, default=82)
    ap.add_argument("--config", help="optional items.json")
    ap.add_argument("--manifest", default="pose_cells.json")
    ap.add_argument("--css", default="pose_sprite.css")
    ap.add_argument("--rel-url", default="assets/", help="asset url prefix used in css")
    args = ap.parse_args()

    os.makedirs(args.out, exist_ok=True)
    items = load_items(args)
    if not items:
        sys.exit("no input images found")
    cells = [make_cell(it, args.cell_w, args.cell_h) for it in items]
    per = args.cols * args.rows
    nsheets = math.ceil(len(cells) / per)
    mapping = {}
    css = [".pose-im,.lbpose{background-size:%d%% %d%%;background-repeat:no-repeat}" % (args.cols * 100, args.rows * 100)]
    for si in range(nsheets):
        sheet = Image.new("RGB", (args.cell_w * args.cols, args.cell_h * args.rows), (243, 236, 224))
        for k in range(per):
            idx = si * per + k
            if idx >= len(cells):
                break
            col, row = k % args.cols, k // args.cols
            sheet.paste(cells[idx], (col * args.cell_w, row * args.cell_h))
            it = items[idx]
            mapping[it["id"]] = {"sheet": si + 1, "col": col, "row": row}
            px = 0 if args.cols == 1 else col * 100.0 / (args.cols - 1)
            py = 0 if args.rows == 1 else row * 100.0 / (args.rows - 1)
            css.append(".pose-im[data-pose=\"%s\"]{background-image:url('%s%s_%d.jpg');background-position:%.4g%% %.4g%%}"
                       % (it["id"], args.rel_url, args.prefix, si + 1, px, py))
        out = os.path.join(args.out, "%s_%d.jpg" % (args.prefix, si + 1))
        sheet.save(out, quality=args.quality, optimize=True, progressive=True)
        print("sheet %d %s %dx%d %.0f KB" % (si + 1, out, sheet.width, sheet.height, os.path.getsize(out) / 1024))

    manifest = {"cols": args.cols, "rows": args.rows, "cell": [args.cell_w, args.cell_h],
                "sheets": nsheets, "cells": mapping}
    with open(os.path.join(args.out, args.manifest), "w", encoding="utf-8") as f:
        json.dump(manifest, f, ensure_ascii=False, indent=1)
    with open(os.path.join(args.out, args.css), "w", encoding="utf-8") as f:
        f.write("\n".join(css) + "\n")
    print("TOTAL %d images -> %d sheets, manifest=%s, css=%s" %
          (len(items), nsheets, os.path.join(args.out, args.manifest), os.path.join(args.out, args.css)))


if __name__ == "__main__":
    main()