"""Offline preflight. Does not import YOLO or train a model."""

import csv
import hashlib
from pathlib import Path

import yaml

base = Path(__file__).resolve().parents[1]
folder = base / "data/yolo"
cfg = yaml.safe_load((folder / "data.yaml").read_text())
assert Path(cfg["path"]) == folder and cfg["names"] == {0: "wada_powierzchni"}
groups = {}
images = set()
n = 0
for r in csv.DictReader((base / "docs/manifest.csv").open()):
    s = r["split"]
    assert groups.setdefault(r["group"], s) == s
    im = folder / cfg[s] / r["file"]
    lab = folder / "labels" / s / im.with_suffix(".txt").name
    for f, key in [(im, "sha256"), (lab, "label_sha256")]:
        assert hashlib.sha256(f.read_bytes()).hexdigest() == r[key], f
    assert r["sha256"] not in images
    images.add(r["sha256"])
    lines = lab.read_text().splitlines()
    assert len(lines) == int(r["boxes"])
    for line in lines:
        k, x, y, w, h = map(float, line.split())
        assert k == 0 and 0 < w <= 1 and 0 < h <= 1
        assert (
            min(x - w / 2, y - h / 2) >= -1e-8 and max(x + w / 2, y + h / 2) <= 1 + 1e-8
        )
        n += 1
assert (len(images), len(groups), n) == (710, 557, 1512)
print(f"OK: {len(images)} zdjęć, {n} ramek, {len(groups)} rozłącznych grup czasowych")
