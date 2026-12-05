"""
Compare one design image with one code screenshot from the command line.

    python scripts/predict.py design.png code.png
    python scripts/predict.py design.png code.png --save diff.png   # also save the difference picture
"""
import argparse

import cv2

from uivision import compare, diff_regions, overlay, same_size, to_bgr

parser = argparse.ArgumentParser(description="UI-Vision: does the code match the design?")
parser.add_argument("design")
parser.add_argument("code")
parser.add_argument("--save", help="save the code image with the differences marked in red")
args = parser.parse_args()

r = compare(args.design, args.code)

print(f"\nFinal verdict : {r['verdict']}   (from the CNN)")
print(f"CNN           : P(match) = {r['cnn_match_prob']:.1%}  -> {r['cnn_verdict']}")
print(f"SSIM baseline : {r['ssim']:.3f}  -> {r['ssim_verdict']}")
print(f"Both agree    : {'yes' if r['agree'] else 'NO - look at this pair yourself'}")
print(f"Changed areas : {len(r['regions'])}  {r['regions'] if r['regions'] else ''}")

if args.save:
    d = to_bgr(args.design)
    c = same_size(d, to_bgr(args.code))
    boxes, mask = diff_regions(d, c)
    cv2.imwrite(args.save, overlay(c, boxes, mask))
    print(f"Saved         : {args.save}")
