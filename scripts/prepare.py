"""Rebuild the local detection set. No model is downloaded or trained here."""

import csv
import hashlib
import json
import random
import shutil
import statistics
import subprocess
from collections import defaultdict
from datetime import datetime
from pathlib import Path

import yaml
from PIL import Image, ImageDraw

ROOT = Path(__file__).resolve().parents[1]
RAW = ROOT / "data/raw/SSDA"
OUT = ROOT / "data/yolo"
DOC = ROOT / "docs"
REV = "71fc44fa3358e5cbc0a59d574d38762aaefd676b"
URL = "https://github.com/nbngochan/Surface-Subtle-Defects-Apple.git"


def digest(path):
    return hashlib.sha256(path.read_bytes()).hexdigest()


def prepare():
    if not RAW.exists():
        RAW.parent.mkdir(exist_ok=True, parents=True)
        subprocess.run(["git", "clone", "--no-checkout", URL, str(RAW)], check=True)
        subprocess.run(["git", "-C", str(RAW), "checkout", "--detach", REV], check=True)
    assert (
        subprocess.check_output(
            ["git", "-C", str(RAW), "rev-parse", "HEAD"], text=True
        ).strip()
        == REV
    )
    DOC.mkdir(exist_ok=True)
    files = sorted(
        (RAW / "images").glob("*/*.jpg"), key=lambda f: f.stem.split("_", 1)[1]
    )
    assert len(files) == len(set(f.stem for f in files)) == 710
    assert len(list((RAW / "labels").glob("*/*.txt"))) == len(files)
    groups = defaultdict(list)
    last = None
    for f in files:
        stamp = datetime.strptime(f.stem.split("_", 1)[1], "%Y%m%d_%H%M%S_%f")
        if last is None or (stamp - last).total_seconds() > 1:
            key = stamp.strftime("%Y%m%d_%H%M%S_%f")
        groups[key].append(f)
        last = stamp
    keys = list(groups)
    random.Random(42).shuffle(keys)
    splits = {
        key: "train"
        if j < int(0.7 * len(keys))
        else "val"
        if j < int(0.85 * len(keys))
        else "test"
        for j, key in enumerate(keys)
    }
    for sub in ["images", "labels"]:
        for s in ["train", "val", "test"]:
            (OUT / sub / s).mkdir(parents=True, exist_ok=True)
    rows = []
    clipped = []
    sizes = []
    for group, fs in groups.items():
        s = splits[group]
        for f in fs:
            with Image.open(f) as im:
                im.load()
                assert im.size == (1024, 1024)
            src = RAW / "labels" / f.parent.name / (f.stem + ".txt")
            boxes = []
            for l in src.read_text().splitlines():
                k, x, y, w, h = map(float, l.split())
                assert (
                    k in (0, 1)
                    and 0 <= x <= 1
                    and 0 <= y <= 1
                    and 0 < w <= 1
                    and 0 < h <= 1
                )
                a, b, c, d = x - w / 2, y - h / 2, x + w / 2, y + h / 2
                if min(a, b) < 0 or max(c, d) > 1:
                    clipped.append(f.name)
                    a, b, c, d = max(0, a), max(0, b), min(1, c), min(1, d)
                # Same class for both source IDs. Keep 1e-8 margin for rounding.
                x, y, w, h = (a + c) / 2, (b + d) / 2, c - a, d - b
                boxes.append(f"0 {x:.10f} {y:.10f} {w:.10f} {h:.10f}")
                sizes.append(min(w, h) * 1024)
            assert boxes and len(set(boxes)) == len(boxes)
            dest = OUT / "images" / s / f.name
            shutil.copyfile(f, dest)
            label = OUT / "labels" / s / src.name
            label.write_text("\n".join(boxes) + "\n")
            rows.append(
                dict(
                    file=f.name,
                    group=group,
                    original=f.parent.name,
                    split=s,
                    boxes=len(boxes),
                    id0=sum(l.startswith("0 ") for l in src.read_text().splitlines()),
                    sha256=digest(dest),
                    label_sha256=digest(label),
                )
            )
    assert len(set(r["sha256"] for r in rows)) == 710
    assert {
        str(f.relative_to(OUT / "images")) for f in (OUT / "images").glob("*/*.jpg")
    } == {r["split"] + "/" + r["file"] for r in rows}
    assert len(list((OUT / "labels").glob("*/*.txt"))) == 710
    config = dict(
        path=str(OUT),
        train="images/train",
        val="images/val",
        test="images/test",
        names={0: "wada_powierzchni"},
    )
    (OUT / "data.yaml").write_text(yaml.safe_dump(config, sort_keys=False))
    with (DOC / "manifest.csv").open("w", newline="") as stream:
        writer = csv.DictWriter(stream, fieldnames=rows[0].keys())
        writer.writeheader()
        writer.writerows(rows)
    report = dict(
        revision=REV,
        images=len(rows),
        groups=len(groups),
        clipped=clipped,
        original_mixed_groups=sum(
            len(set(f.parent.name for f in fs)) > 1 for fs in groups.values()
        ),
        median_short_side_px=round(statistics.median(sizes), 2),
        boxes=len(sizes),
        source_ids=[
            sum(r["id0"] for r in rows),
            sum(r["boxes"] - r["id0"] for r in rows),
        ],
        splits={
            s: dict(
                images=sum(r["split"] == s for r in rows),
                groups=list(splits.values()).count(s),
                boxes=sum(r["boxes"] for r in rows if r["split"] == s),
            )
            for s in ["train", "val", "test"]
        },
    )
    (DOC / "audit.json").write_text(json.dumps(report, indent=2) + "\n")
    print(report)
    # Training examples only. Cyan rectangles are annotations, never predictions.
    sheet = Image.new("RGB", (3 * 352, 2 * 352), "#102e29")
    for j, r in enumerate(
        random.Random(11).sample([r for r in rows if r["split"] == "train"], 6)
    ):
        with Image.open(OUT / "images/train" / r["file"]) as src:
            im = src.resize((348, 348))
        draw = ImageDraw.Draw(im)
        for line in (
            (OUT / "labels/train" / Path(r["file"]).with_suffix(".txt"))
            .read_text()
            .splitlines()
        ):
            _, x, y, w, h = map(float, line.split())
            draw.rectangle(
                [
                    (x - w / 2) * 348,
                    (y - h / 2) * 348,
                    (x + w / 2) * 348,
                    (y + h / 2) * 348,
                ],
                outline="#50ffdd",
                width=3,
            )
        sheet.paste(im, (j % 3 * 352 + 2, j // 3 * 352 + 2))
    sheet.save(DOC / "ssda.jpg", quality=94)


if __name__ == "__main__":
    prepare()
