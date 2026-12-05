"""
UI-Vision shared code.

Every script imports from here, so the image loading, the model and the
SSIM threshold are defined in ONE place (before, they were copied into
5 files and could drift apart).

    from uivision import compare
    result = compare("design.png", "code.png")
"""
from __future__ import annotations

import base64
import io
from pathlib import Path

import cv2
import numpy as np
import torch
import torch.nn as nn
from PIL import Image
from skimage.metrics import structural_similarity as ssim_fn
from torchvision import models

ROOT = Path(__file__).resolve().parent.parent
SAMPLES = ROOT / "dataset" / "samples"
LABELS = ROOT / "dataset" / "labels.csv"
MODEL_PATH = ROOT / "models" / "best.pt"

# Which component type belongs to which split (split by TYPE, never by random pairs).
SPLIT = {
    "card": "train", "button": "train", "navbar": "train",
    "alert": "val",
    "form": "test",
    "profile": "holdout",   # added after the first results; nothing was tuned on it
}

W, H = 704, 256          # fixed canvas, so size changes caused by padding stay visible
SCALE = 0.5              # the canvas is scaled down by half for speed
CANVAS_BG = (243, 244, 246)
SSIM_T = 0.921           # chosen on train + validation only (baseline_eval.py)
CNN_T = 0.5              # CNN says "match" when P(match) >= 0.5

MEAN = torch.tensor([0.485, 0.456, 0.406]).view(1, 3, 1, 1)
STD = torch.tensor([0.229, 0.224, 0.225]).view(1, 3, 1, 1)

MATCH, MISMATCH = "High Match", "Visual Mismatch"


# ---------------------------------------------------------------- images

def _open(src) -> Image.Image:
    """Open a path, a file object or raw bytes as an RGB PIL image."""
    if isinstance(src, (bytes, bytearray)):
        src = io.BytesIO(src)
    return Image.open(src).convert("RGB")


def load(src) -> torch.Tensor:
    """
    Put an image on the fixed 704x256 canvas (top-left), then scale by 0.5.
    New: an image LARGER than the canvas is shrunk to fit (keeping its shape)
    instead of being cut off. Component-sized images are unchanged, so the
    model sees exactly what it saw in training.
    """
    img = _open(src)
    if img.width > W or img.height > H:
        k = min(W / img.width, H / img.height)
        img = img.resize((max(1, int(img.width * k)), max(1, int(img.height * k))), Image.LANCZOS)
    canvas = Image.new("RGB", (W, H), CANVAS_BG)
    canvas.paste(img, (0, 0))
    canvas = canvas.resize((int(W * SCALE), int(H * SCALE)), Image.BILINEAR)
    return torch.from_numpy(np.array(canvas)).permute(2, 0, 1)  # uint8, 3xHxW


def prep(x: torch.Tensor) -> torch.Tensor:
    """uint8 image batch -> float batch normalised like ImageNet."""
    return (x.float() / 255 - MEAN) / STD


def to_bgr(src) -> np.ndarray:
    """Any image source -> OpenCV BGR array."""
    return cv2.cvtColor(np.array(_open(src)), cv2.COLOR_RGB2BGR)


# ---------------------------------------------------------------- model

class SiameseNet(nn.Module):
    """
    Two images go through the SAME ResNet18 (shared weights).
    The head looks at |fa - fb| (how different) and fa * fb (what they share)
    and outputs 2 scores: [mismatch, match].
    """

    def __init__(self, pretrained: bool = False):
        super().__init__()
        weights = models.ResNet18_Weights.DEFAULT if pretrained else None
        backbone = models.resnet18(weights=weights)
        backbone.fc = nn.Identity()
        self.backbone = backbone
        self.head = nn.Sequential(
            nn.Linear(1024, 128), nn.ReLU(), nn.Dropout(0.3), nn.Linear(128, 2)
        )

    def forward(self, a, b):
        f = self.backbone(torch.cat([a, b]))
        fa, fb = f.chunk(2)
        return self.head(torch.cat([(fa - fb).abs(), fa * fb], dim=1))


_model_cache: dict[str, SiameseNet] = {}


def load_model(path: Path | str = MODEL_PATH) -> SiameseNet:
    """Load trained weights once and keep them in memory."""
    key = str(path)
    if key not in _model_cache:
        m = SiameseNet()
        m.load_state_dict(torch.load(path, map_location="cpu", weights_only=True))
        m.eval()
        _model_cache[key] = m
    return _model_cache[key]


@torch.no_grad()
def match_probs(model: SiameseNet, A: torch.Tensor, B: torch.Tensor, batch: int = 32) -> torch.Tensor:
    """P(match) for every pair in two uint8 batches."""
    model.eval()
    out = [torch.softmax(model(prep(A[i:i + batch]), prep(B[i:i + batch])), dim=1)[:, 1]
           for i in range(0, len(A), batch)]
    return torch.cat(out)


# ---------------------------------------------------------------- SSIM + difference map

def same_size(d: np.ndarray, c: np.ndarray) -> np.ndarray:
    """Resize the code image to the design size when they differ."""
    if c.shape != d.shape:
        c = cv2.resize(c, (d.shape[1], d.shape[0]))
    return c


def ssim_score(d: np.ndarray, c: np.ndarray, full: bool = False):
    """SSIM on grayscale images (the baseline). With full=True also returns the SSIM map."""
    c = same_size(d, c)
    return ssim_fn(cv2.cvtColor(d, cv2.COLOR_BGR2GRAY), cv2.cvtColor(c, cv2.COLOR_BGR2GRAY), full=full)


def diff_regions(d: np.ndarray, c: np.ndarray, min_area: int = 30, max_boxes: int = 8):
    """
    WHERE are the two images different?
    Combines two signals, because each one misses things on its own:
      * structure: low values in the SSIM map (shape, spacing, text)
      * colour:    distance in Lab colour space (SSIM is grayscale and misses some colours)
    Returns a list of boxes [x, y, w, h] (biggest first) and the black/white mask of changed pixels.
    """
    c = same_size(d, c)
    _, smap = ssim_score(d, c, full=True)
    structure = np.clip((1 - smap) * 255 * 2, 0, 255).astype(np.uint8)

    lab_d = cv2.cvtColor(d, cv2.COLOR_BGR2LAB).astype(np.float32)
    lab_c = cv2.cvtColor(c, cv2.COLOR_BGR2LAB).astype(np.float32)
    colour = np.clip(np.linalg.norm(lab_d - lab_c, axis=2) * 4, 0, 255).astype(np.uint8)

    diff = np.maximum(structure, colour)
    _, mask = cv2.threshold(diff, 60, 255, cv2.THRESH_BINARY)
    mask = cv2.morphologyEx(mask, cv2.MORPH_CLOSE, np.ones((9, 9), np.uint8))   # join nearby pixels
    mask = cv2.morphologyEx(mask, cv2.MORPH_OPEN, np.ones((3, 3), np.uint8))    # drop single-pixel noise

    contours, _ = cv2.findContours(mask, cv2.RETR_EXTERNAL, cv2.CHAIN_APPROX_SIMPLE)
    boxes = [cv2.boundingRect(k) for k in contours]
    boxes = [b for b in boxes if b[2] * b[3] >= min_area]
    boxes.sort(key=lambda b: b[2] * b[3], reverse=True)
    return [list(map(int, b)) for b in boxes[:max_boxes]], mask


def overlay(c: np.ndarray, boxes, mask: np.ndarray) -> np.ndarray:
    """
    Picture for people: unchanged areas are faded to light grey,
    changed areas keep their real colours, and each area gets a red box.
    """
    faded = cv2.cvtColor(cv2.cvtColor(c, cv2.COLOR_BGR2GRAY), cv2.COLOR_GRAY2BGR)
    faded = cv2.addWeighted(faded, 0.35, np.full_like(c, 255), 0.65, 0)
    out = np.where(mask[..., None] > 0, c, faded)
    h_img, w_img = c.shape[:2]
    for x, y, w, h in boxes:
        x0, y0 = max(x - 2, 1), max(y - 2, 1)
        x1, y1 = min(x + w + 2, w_img - 2), min(y + h + 2, h_img - 2)
        cv2.rectangle(out, (x0, y0), (x1, y1), (38, 38, 220), 2)
    return out


def png_base64(img_bgr: np.ndarray) -> str:
    ok, buf = cv2.imencode(".png", img_bgr)
    return base64.b64encode(buf.tobytes()).decode() if ok else ""


# ---------------------------------------------------------------- the one function the API and CLI use

def compare(design, code, with_overlay: bool = False) -> dict:
    """
    Compare a design image with a screenshot of the coded page.
    design / code: file path, file object or bytes.
    The FINAL verdict comes from the CNN, because it was more accurate on the
    clean hold-out (81% vs 74%). SSIM is shown next to it for comparison.
    """
    d_bytes = design if isinstance(design, (bytes, bytearray)) else Path(design).read_bytes()
    c_bytes = code if isinstance(code, (bytes, bytearray)) else Path(code).read_bytes()

    d, c = to_bgr(d_bytes), same_size(to_bgr(d_bytes), to_bgr(c_bytes))
    score = float(ssim_score(d, c))

    p_match = float(match_probs(load_model(), load(d_bytes).unsqueeze(0), load(c_bytes).unsqueeze(0))[0])

    boxes, mask = diff_regions(d, c)
    result = {
        "ssim": round(score, 4),
        "ssim_verdict": MATCH if score >= SSIM_T else MISMATCH,
        "cnn_match_prob": round(p_match, 4),
        "cnn_verdict": MATCH if p_match >= CNN_T else MISMATCH,
        "verdict": MATCH if p_match >= CNN_T else MISMATCH,
        "agree": (score >= SSIM_T) == (p_match >= CNN_T),
        "regions": boxes,
        "image_size": [int(d.shape[1]), int(d.shape[0])],
    }
    if with_overlay:
        result["overlay_png"] = png_base64(overlay(c, boxes, mask))
    return result
