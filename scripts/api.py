"""
UI-Vision API (FastAPI).

    uvicorn api:app --app-dir scripts --port 8000
    open http://localhost:8000/docs

POST /compare            two files: design, code  -> verdicts, score, changed regions, overlay picture
GET  /examples           ready-made pairs from the clean hold-out (for the dashboard demo)
GET  /examples/{id}/{design|code}   one example image
GET  /health             quick check that the model is loaded
"""
import csv

from fastapi import FastAPI, File, HTTPException, UploadFile
from fastapi.middleware.cors import CORSMiddleware
from fastapi.responses import FileResponse

from uivision import LABELS, MODEL_PATH, SAMPLES, compare, load_model

MAX_BYTES = 8 * 1024 * 1024  # 8 MB per image

app = FastAPI(title="UI-Vision API", description="Does the coded page match the design?")
app.add_middleware(
    CORSMiddleware,
    allow_origins=["http://localhost:3000", "http://127.0.0.1:3000"],
    allow_methods=["GET", "POST"],
    allow_headers=["*"],
)

load_model()  # load once at start-up, not on every request

# A few hold-out pairs that show interesting cases (see list_errors.py).
EXAMPLE_IDS = ["profile_0001", "profile_0003", "profile_0004", "profile_0000", "profile_0005", "profile_0010"]


def _examples():
    with open(LABELS, encoding="utf-8") as f:
        rows = {r["id"]: r for r in csv.DictReader(f)}
    return [{"id": i, "label": rows[i]["label"], "change": rows[i]["change"]} for i in EXAMPLE_IDS if i in rows]


@app.get("/health")
def health():
    return {"ok": True, "model": MODEL_PATH.name}


@app.get("/examples")
def examples():
    return _examples()


@app.get("/examples/{sample_id}/{kind}")
def example_image(sample_id: str, kind: str):
    # Only allow the known ids, so no other file on disk can be requested.
    if sample_id not in EXAMPLE_IDS or kind not in ("design", "code"):
        raise HTTPException(status_code=404, detail="Unknown example")
    return FileResponse(SAMPLES / f"{sample_id}_{kind}.png", media_type="image/png")


async def _read(f: UploadFile) -> bytes:
    data = await f.read()
    if not data:
        raise HTTPException(status_code=400, detail=f"{f.filename or 'file'} is empty")
    if len(data) > MAX_BYTES:
        raise HTTPException(status_code=413, detail="Image is larger than 8 MB")
    return data


@app.post("/compare")
async def compare_endpoint(design: UploadFile = File(...), code: UploadFile = File(...)):
    d, c = await _read(design), await _read(code)
    try:
        return compare(d, c, with_overlay=True)
    except Exception:
        raise HTTPException(status_code=400, detail="Could not read one of the images (use PNG or JPG)")
