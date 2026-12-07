"""Stage 4 - build side-by-side review sheets of the CNN errors (read-only on dataset/).

Run after evaluate.py and list_errors.py:   python scripts/error_gallery.py

Case selection (no cherry-picking): every UNIQUE (component, change) pair among the CNN errors in
results/errors_cnn.csv. Identical pairs are pixel-identical renders, so the duplicates are listed
under the first case instead of being shown again. Cases are numbered E01.. in the order
val -> test -> holdout, then by how confidently the CNN was wrong.

Each row shows: design | code | |design-code| (x4, white = identical). Outputs:
    results/error_gallery_cases.csv      case number, representative id, duplicate ids, metadata
    results/error_gallery_1..N.png       the review sheets
Images in dataset/ are only opened for reading.
"""
import csv
import hashlib
import json
from pathlib import Path

import numpy as np
from PIL import Image, ImageChops, ImageDraw, ImageFont

ROOT = Path(__file__).resolve().parent.parent
RES = ROOT / "results"
PER_SHEET = 7
GAP, HEAD = 10, 40
SPLIT_ORDER = {"val": 0, "test": 1, "holdout": 2}


def md5(path):
    return hashlib.md5(Path(path).read_bytes()).hexdigest()


def main():
    with open(RES / "errors_cnn.csv", encoding="utf-8") as f:
        errors = list(csv.DictReader(f))
    groups = {}
    for e in errors:   # errors are already sorted by rank (confidence)
        groups.setdefault((e["split"], e["component"], e["change"]), []).append(e)
    cases = sorted(groups.values(), key=lambda g: (SPLIT_ORDER[g[0]["split"]], int(g[0]["rank"])))

    # duplicates must be truly identical renders (checked, not assumed)
    for g in cases:
        for e in g[1:]:
            assert md5(ROOT / e["design_image"]) == md5(ROOT / g[0]["design_image"])
            assert md5(ROOT / e["code_image"]) == md5(ROOT / g[0]["code_image"])

    font = ImageFont.load_default(size=13)
    small = ImageFont.load_default(size=11)
    rows_out, tiles = [], []
    for n, g in enumerate(cases, 1):
        e = g[0]
        d = Image.open(ROOT / e["design_image"]).convert("RGB")
        c = Image.open(ROOT / e["code_image"]).convert("RGB")
        w, h = max(d.width, c.width), max(d.height, c.height)
        dp, cp = Image.new("RGB", (w, h), "white"), Image.new("RGB", (w, h), "white")
        dp.paste(d, (0, 0)); cp.paste(c, (0, 0))
        diff = ImageChops.difference(dp, cp).point(lambda v: 255 - min(255, v * 4))
        tiles.append((n, g, e, dp, cp, diff, d.size, c.size))
        rows_out.append({
            "case": f"E{n:02d}", "split": e["split"], "component": e["component"],
            "representative_id": e["id"], "duplicate_ids": ";".join(x["id"] for x in g[1:]),
            "n_rows_with_same_render": len(g), "error_type": e["error_type"], "change": e["change"],
            "cnn_p_match": e["cnn_p_match"], "ssim": e["ssim"], "ssim_pred": e["ssim_pred"],
            "design_size": f"{d.width}x{d.height}", "code_size": f"{c.width}x{c.height}",
            "differing_pixels": int((np.array(ImageChops.difference(dp, cp)).sum(axis=2) > 0).sum()),
        })

    with open(RES / "error_gallery_cases.csv", "w", newline="", encoding="utf-8") as f:
        w_ = csv.DictWriter(f, fieldnames=list(rows_out[0]))
        w_.writeheader(); w_.writerows(rows_out)

    sheets = [tiles[i:i + PER_SHEET] for i in range(0, len(tiles), PER_SHEET)]
    for si, sheet in enumerate(sheets, 1):
        col_w = max(t[3].width for t in sheet)
        W = 3 * col_w + 4 * GAP
        H = sum(HEAD + max(t[3].height for t in [tt]) + 18 + GAP for tt in sheet) + GAP
        img = Image.new("RGB", (W, H), "white")
        dr = ImageDraw.Draw(img)
        y = GAP
        for n, g, e, dp, cp, diff, dsz, csz in sheet:
            ids = e["id"] + (f" (+{len(g) - 1} identical: {', '.join(x['id'] for x in g[1:])})" if len(g) > 1 else "")
            dr.text((GAP, y), f"E{n:02d}  {e['split']}/{e['component']}  {e['error_type'].upper()}  "
                              f"CNN p(match)={e['cnn_p_match']}  SSIM={e['ssim']} ({e['ssim_pred']})", fill="#191919", font=font)
            dr.text((GAP, y + 17), f"change: {e['change']}   id: {ids}", fill="#666666", font=small)
            y += HEAD
            for k, (im, lab) in enumerate([(dp, f"design {dsz[0]}x{dsz[1]}"), (cp, f"code {csz[0]}x{csz[1]}"),
                                           (diff, "|diff| x4 (white = same)")]):
                x = GAP + k * (col_w + GAP)
                img.paste(im, (x, y))
                dr.rectangle([x - 1, y - 1, x + im.width, y + im.height], outline="#cccccc")
                dr.text((x, y + im.height + 2), lab, fill="#666666", font=small)
            y += dp.height + 18 + GAP
        img.save(RES / f"error_gallery_{si}.png")
    print(f"{len(cases)} unique cases (from {len(errors)} error rows) -> {len(sheets)} sheets in results/")


if __name__ == "__main__":
    main()
