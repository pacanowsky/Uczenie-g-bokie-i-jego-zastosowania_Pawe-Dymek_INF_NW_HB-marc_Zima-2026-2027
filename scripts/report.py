"""Wykresy i dane do strony z tych samych wyników, które trafiają do PDF."""

import csv
import json
from pathlib import Path
from statistics import mean

import matplotlib.pyplot as plt
import numpy as np
from metrics import corners, match
from PIL import Image, ImageDraw

ROOT = Path(__file__).resolve().parents[1]
OUT = ROOT / "results"


def number(x):
    return f"{x:.3f}".replace(".", ",")


def estimate(group, key):
    return number(group[key]) + " ± " + number(group[key + "_sd"])


def test_text(data):
    t = data["test"]
    return (
        f"Przy progu {t['cutoff']:.0%} i IoU co najmniej 0,50 model znalazł "
        f"{t['tp']} z {t['tp'] + t['fn']} opisanych zmian. "
        f"Pominął {t['fn']}, a {t['fp']} ramek nie miało dopasowania. "
        f"Precyzja {number(t['precision'])}, czułość {number(t['recall'])}, F1 {number(t['f1'])}. "
        f"AP50 {number(t['ap50'])}, AP50–95 {number(t['ap'])}."
    )


def web(data):
    rows = []
    for group in data["groups"]:
        values = [
            group["name"],
            str(group["size"]) + " px",
            len(group["trials"]),
            estimate(group, "ap50"),
            estimate(group, "ap"),
        ]
        rows.append(
            dict(values=values, selected=data["run"].startswith(group["variant"] + "_"))
        )
    report = dict(
        size=data["size"],
        cutoff=round(data["test"]["cutoff"] * 100),
        rows=rows,
        test=test_text(data),
    )
    (ROOT / "web/results.js").write_text(
        "const report = " + json.dumps(report, indent=2, ensure_ascii=False) + ";\n"
    )


def curves(data):
    with (OUT / "history.csv").open() as f:
        rows = list(csv.DictReader(f))
    fig, axes = plt.subplots(1, 2, figsize=(10, 4))
    colors = ["#116451", "#b24b18", "#7457a5", "#3378ad"]
    for group, color in zip(data["groups"], colors):
        for ax, metric, title in zip(
            axes,
            ["train/box_loss", "metrics/mAP50-95(B)"],
            ["Strata lokalizacji na treningu", "mAP50–95 na walidacji"],
        ):
            trials = [
                [float(row[metric]) for row in rows if row["run"] == trial["run"]]
                for trial in group["trials"]
            ]
            epochs = range(1, len(trials[0]) + 1)
            ax.plot(
                epochs, np.mean(trials, axis=0), color=color, lw=2, label=group["name"]
            )
            ax.set(
                title=title,
                ylabel="Strata" if "loss" in metric else "mAP50–95",
                xlabel="Epoka",
                xticks=[1, 3, 6, 9, 12],
            )
            ax.spines[["right", "top"]].set_visible(False)
            ax.grid(axis="y", alpha=0.2)
    fig.legend(
        *axes[0].get_legend_handles_labels(), loc="lower center", ncol=4, frameon=False
    )
    fig.tight_layout(rect=(0, 0.10, 1, 1))
    fig.savefig(OUT / "curves.png", dpi=180)
    plt.close(fig)


def examples(cutoff):
    folder = ROOT / "data/yolo"
    with (OUT / "detections.csv").open() as f:
        rows = [
            r
            for r in csv.DictReader(f)
            if r["split"] == "test" and float(r["score"]) >= cutoff
        ]
    cases = {}
    for path in sorted((folder / "images/test").glob("*.jpg")):
        labels = corners(
            np.loadtxt(folder / "labels/test" / (path.stem + ".txt"), ndmin=2)[:, 1:]
        )
        boxes = np.array(
            [
                [float(r[key]) for key in ("x1", "y1", "x2", "y2", "score")]
                for r in rows
                if r["file"] == path.name
            ]
        ).reshape(-1, 5)
        hits = sum(i is not None for i in match(boxes, labels))
        kind = (
            "hit"
            if hits == len(boxes) == len(labels)
            else "miss"
            if hits == 0 and not len(boxes)
            else None
        )
        if not kind or kind in cases:
            continue
        with Image.open(path) as image:
            draw = ImageDraw.Draw(image)
            for box in labels:
                draw.rectangle(tuple(box * 1024), outline="#24e9ff", width=6)
            for box in boxes:
                draw.rectangle(tuple(box[:4] * 1024), outline="#ffd94c", width=4)
            image.resize((640, 640)).save(OUT / (kind + ".jpg"), quality=94)
        cases[kind] = path.name
        if len(cases) == 2:
            break
    if len(cases) != 2:
        raise ValueError("Brak jednej z kategorii przykładów")
    (OUT / "examples.json").write_text(json.dumps(cases, indent=2) + "\n")


def stability():
    with (OUT / "robustness.csv").open() as f:
        rows = list(csv.DictReader(f))

    def avg(group, light, key):
        return mean(
            float(r[key])
            for r in rows
            if r["run"].startswith(group + "_") and float(r["brightness"]) == light
        )

    return {
        variant: dict(
            f1=avg(variant, 1, "f1"),
            dark=avg(variant, 0.75, "f1"),
            ms=avg(variant, 1, "median_ms"),
            small=avg(variant, 1, "small_hits") / avg(variant, 1, "small"),
        )
        for variant in ("base", "augment", "scratch", "large")
    }


if __name__ == "__main__":
    data = json.loads((OUT / "metrics.json").read_text())
    web(data)
    curves(data)
    examples(data["test"]["cutoff"])
    print(test_text(data), stability())
