"""Builds a review sheet for one group of error cases (read-only on dataset/ and results/).
Usage: python review_gallery/make_group.py 1   (group 1 = cases E01-E05)"""
import csv, json, sys, shutil
from pathlib import Path
from PIL import Image, ImageDraw, ImageFont
ROOT = Path(__file__).resolve().parent.parent
g = int(sys.argv[1]); per = 5
rows = list(csv.DictReader(open(ROOT / "results/error_gallery_cases.csv", encoding="utf-8")))
sel = rows[(g - 1) * per: g * per]
out = Path(__file__).resolve().parent
orig = out / f"group{g}_originals"; orig.mkdir(exist_ok=True)
F = lambda s, b=False: ImageFont.truetype("/usr/share/fonts/truetype/dejavu/DejaVuSans%s.ttf" % ("-Bold" if b else ""), s)
S, PAD, W = 2, 16, 1800
blocks = []
for r in sel:
    d = Image.open(ROOT / "dataset/samples" / f"{r['representative_id']}_design.png").convert("RGB")
    c = Image.open(ROOT / "dataset/samples" / f"{r['representative_id']}_code.png").convert("RGB")
    for k in ("design", "code"):
        shutil.copy(ROOT / "dataset/samples" / f"{r['representative_id']}_{k}.png", orig / f"{r['case']}_{r['representative_id']}_{k}.png")
    d2, c2 = d.resize((d.width * S, d.height * S), Image.NEAREST), c.resize((c.width * S, c.height * S), Image.NEAREST)
    ch = ", ".join(f"{k.strip('-')}={v}" for k, v in json.loads(r["change"]).items())
    kind = "Missed bug (real mismatch, predicted match)" if r["error_type"] == "missed_bug" else "False alarm (real match, predicted mismatch)"
    lines = [(f"{r['case']}   |   split: {r['split']} ({r['component']})   |   {kind}", True),
             (f"Generated change: {ch}   |   CNN p(match) = {float(r['cnn_p_match']):.3f}   |   SSIM = {float(r['ssim']):.3f} -> {r['ssim_pred']}", False),
             (f"Sizes design vs code: {r['design_size']} vs {r['code_size']}   |   same render also in: {r['duplicate_ids'] or 'none'}   |   file id: {r['representative_id']}", False)]
    h = 3 * 26 + 30 + max(d2.height, c2.height) + 14
    b = Image.new("RGB", (W, h), "white"); dr = ImageDraw.Draw(b)
    for i, (t, bold) in enumerate(lines): dr.text((PAD, 8 + i * 26), t, fill="#191919", font=F(16 if bold else 14, bold))
    y = 3 * 26 + 18
    cw = (W - 3 * PAD) // 2
    for j, (lab, im) in enumerate((("DESIGN (what it should look like)", d2), ("CODE (what was built)", c2))):
        x = PAD + j * (cw + PAD)
        dr.text((x, y), lab, fill="#555555", font=F(13, True))
        dr.rectangle([x, y + 20, x + cw, y + 20 + max(d2.height, c2.height) + 8], fill="#e9e9e9")
        b.paste(im, (x + 4, y + 24))
    dr.line([0, h - 2, W, h - 2], fill="#bbbbbb", width=2)
    blocks.append(b)
H = sum(b.height for b in blocks) + 60
sheet = Image.new("RGB", (W, H), "white"); dr = ImageDraw.Draw(sheet)
dr.text((PAD, 12), f"UI-Vision error review - group {g}: {sel[0]['case']} to {sel[-1]['case']}   (images shown at 2x, nearest-neighbour)", fill="#1F3A68", font=F(18, True))
y = 50
for b in blocks: sheet.paste(b, (0, y)); y += b.height
sheet.save(out / f"review_group{g}.png"); print(sheet.size, [r["case"] for r in sel])
