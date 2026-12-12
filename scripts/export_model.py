"""Eksport jednej klasy YOLO do formatu obsługiwanego przez przeglądarkę."""

import argparse
from pathlib import Path

import numpy as np
import onnx
import onnxruntime as ort
from ultralytics import YOLO

ROOT = Path(__file__).resolve().parents[1]


def export(run, size, output=None):
    model = YOLO(ROOT / "runs" / run / "weights/best.pt")
    source = model.export(
        format="onnx", opset=17, imgsz=size, device="cpu", simplify=True, dynamic=False
    )
    graph = onnx.load(source)
    # Eksporter dopisuje parametry lokalnego treningu, w tym bezwzględne ścieżki.
    del graph.metadata_props[:]
    onnx.helper.set_model_props(
        graph, {"class": "wada_powierzchni", "license": "AGPL-3.0", "run": run}
    )
    onnx.checker.check_model(graph)
    output = output or ROOT / "web/apple.onnx"
    onnx.save(graph, output)
    session = ort.InferenceSession(str(output), providers=["CPUExecutionProvider"])
    test = np.zeros((1, 3, size, size), dtype="float32")
    boxes = session.run(None, {session.get_inputs()[0].name: test})[0]
    assert boxes.shape[1] == 5 and np.isfinite(boxes).all()
    return output


if __name__ == "__main__":
    parser = argparse.ArgumentParser()
    parser.add_argument("run")
    parser.add_argument("--size", type=int, default=640)
    args = parser.parse_args()
    export(args.run, args.size)
