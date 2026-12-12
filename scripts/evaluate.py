"""Wybór treningu na walidacji i ocena wyeksportowanego detektora."""

import csv
import hashlib
import json
from statistics import mean, median, stdev
from time import perf_counter

import numpy as np
import onnxruntime as ort
from experiments import ROOT, SEEDS, VARIANTS, finished
from export_model import export
from metrics import average_precision, corners, nms, scores
from PIL import Image, ImageOps

OUT = ROOT / "results"
DATA = ROOT / "data/yolo"
NAMES = dict(
    base="Bazowy", augment="Jasność i odbicie", scratch="Od zera", large="Większy obraz"
)


def write_csv(path, rows):
    with path.open("w", newline="") as f:
        writer = csv.DictWriter(f, fieldnames=rows[0].keys(), lineterminator="\n")
        writer.writeheader()
        writer.writerows(rows)


def select():
    history, groups = [], []
    for variant, options in VARIANTS.items():
        trials = []
        for seed in SEEDS:
            run = ROOT / "runs" / f"{variant}_{seed}"
            if not finished(run):
                raise RuntimeError(f"Niepełny trening {run.name}")
            with (run / "results.csv").open() as f:
                rows = list(csv.DictReader(f))
            history.extend(dict(run=run.name, **r) for r in rows)
            best = max(rows, key=lambda r: float(r["metrics/mAP50-95(B)"]))
            trials.append(
                dict(
                    run=run.name,
                    epoch=int(best["epoch"]),
                    ap50=float(best["metrics/mAP50(B)"]),
                    ap=float(best["metrics/mAP50-95(B)"]),
                )
            )
        group = dict(
            name=NAMES[variant],
            variant=variant,
            size=options.get("imgsz", 640),
            trials=trials,
        )
        for metric in ("ap50", "ap"):
            values = [t[metric] for t in trials]
            group[metric] = mean(values)
            group[metric + "_sd"] = stdev(values)
        groups.append(group)
    write_csv(OUT / "history.csv", history)
    winner = max(groups, key=lambda g: g["ap"])
    representative = sorted(winner["trials"], key=lambda t: t["ap"])[len(SEEDS) // 2]
    return groups, representative["run"], winner["size"]


class Detector:
    def __init__(self, path):
        options = ort.SessionOptions()
        options.intra_op_num_threads = 4
        self.net = ort.InferenceSession(
            str(path), options, providers=["CPUExecutionProvider"]
        )
        self.input = self.net.get_inputs()[0]
        self.size = self.input.shape[2]

    def predict(self, path, brightness=1.0):
        with Image.open(path) as source:
            image = ImageOps.exif_transpose(source).convert("RGB")
        size = self.size
        scale = size / max(image.size)
        w, h = [max(1, round(dim * scale)) for dim in image.size]
        left, top = (size - w) // 2, (size - h) // 2
        pixels = np.full((size, size, 3), 114, dtype=np.float32)
        pixels[top : top + h, left : left + w] = (
            np.asarray(image.resize((w, h), Image.Resampling.BILINEAR)) * brightness
        )
        tensor = np.ascontiguousarray(pixels.transpose(2, 0, 1)[None] / 255)
        start = perf_counter()
        output = self.net.run(None, {self.input.name: tensor})[0][0].T
        ms = (perf_counter() - start) * 1000
        raw = output[output[:, 4] >= 0.001]
        xy = (corners(raw) - [left, top, left, top]) / [w, h, w, h]
        xy = xy.clip(0, 1)
        valid = (xy[:, 2] > xy[:, 0]) & (xy[:, 3] > xy[:, 1])
        return nms(np.column_stack((xy, raw[:, 4]))[valid]), ms

    def inspect(self, split, brightness=1.0):
        frames, times = [], []
        for path in sorted((DATA / "images" / split).glob("*.jpg")):
            labels = np.loadtxt(DATA / "labels" / split / (path.stem + ".txt"), ndmin=2)
            boxes, ms = self.predict(path, brightness)
            times.append(ms)
            frames.append((path.name, boxes, corners(labels[:, 1:])))
        return frames, median(times[5:])


def external(detector, cutoff):
    rows = []
    for category in ("FreshApple", "RottenApple"):
        images = sorted((ROOT / "data/raw/Mendeley" / category).glob("*"))
        assert len(images) == 200
        for path in images:
            boxes, _ = detector.predict(path)
            rows.append(
                dict(
                    category=category,
                    file=path.name,
                    peak=float(boxes[:, 4].max(initial=0)),
                )
            )
    write_csv(OUT / "external.csv", rows)
    return {
        label: sum(r["peak"] >= cutoff and r["category"] == label for r in rows)
        for label in ("FreshApple", "RottenApple")
    }


def evaluate():
    OUT.mkdir(exist_ok=True)
    groups, run, size = select()
    print("Wybrany trening", run, flush=True)
    path = export(run, size)
    detector = Detector(path)
    val, _ = detector.inspect("val")
    sweep = [scores(val, i / 100) for i in range(5, 96)]
    write_csv(OUT / "thresholds.csv", sweep)
    best = max(sweep, key=lambda row: row["f1"])
    cutoff = best["cutoff"]
    print("Próg z walidacji", cutoff, flush=True)
    test, _ = detector.inspect("test")
    result = scores(test, cutoff)
    ap = [average_precision(test, i / 100) for i in range(50, 96, 5)]
    result.update(ap50=ap[0], ap=mean(ap))
    print(result, flush=True)
    detections = []
    for split, frames in [("val", val), ("test", test)]:
        for name, boxes, _ in frames:
            for x1, y1, x2, y2, score in boxes:
                detections.append(
                    dict(
                        split=split, file=name, x1=x1, y1=y1, x2=x2, y2=y2, score=score
                    )
                )
    write_csv(OUT / "detections.csv", detections)
    report = dict(
        groups=groups,
        run=run,
        size=size,
        validation=best,
        test=result,
        sha256=hashlib.sha256(path.read_bytes()).hexdigest(),
    )
    (OUT / "metrics.json").write_text(
        json.dumps(report, indent=2, ensure_ascii=False) + "\n"
    )
    report["external"] = external(detector, cutoff)
    (OUT / "metrics.json").write_text(
        json.dumps(report, indent=2, ensure_ascii=False) + "\n"
    )


if __name__ == "__main__":
    evaluate()
