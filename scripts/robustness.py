"""Porównanie modeli przy tym samym progu na walidacji SSDA."""

from evaluate import OUT, ROOT, Detector, scores, select, write_csv
from export_model import export


def compare():
    groups, _, _ = select()
    rows = []
    for group in groups:
        for trial in group["trials"]:
            run = trial["run"]
            path = ROOT / "runs" / run / "weights/best.onnx"
            export(run, group["size"], path)
            detector = Detector(path)
            for brightness in (1.0, 0.75):
                frames, ms = detector.inspect("val", brightness)
                result = scores(frames, 0.35)
                print(run, brightness, round(ms, 2), result, flush=True)
                rows.append(
                    dict(run=run, brightness=brightness, median_ms=ms, **result)
                )
    write_csv(OUT / "robustness.csv", rows)


if __name__ == "__main__":
    compare()
