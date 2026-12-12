"""Ocena ramek jednej klasy. Współrzędne narożników są w zakresie od 0 do 1."""

import numpy as np


def corners(boxes):
    centers, half = boxes[:, :2], boxes[:, 2:4] / 2
    return np.column_stack((centers - half, centers + half))


def iou(box, others):
    low = np.maximum(others[:, :2], box[:2])
    high = np.minimum(others[:, 2:4], box[2:4])
    intersection = np.prod(np.maximum(high - low, 0), axis=1)
    areas = np.prod(others[:, 2:4] - others[:, :2], axis=1)
    union = areas + np.prod(box[2:4] - box[:2]) - intersection
    return intersection / np.maximum(union, 1e-12)


def nms(boxes, threshold=0.7):
    pending = boxes[np.argsort(-boxes[:, 4], kind="stable")]
    keep = []
    while len(pending) and len(keep) < 300:
        first, rest = pending[0], pending[1:]
        keep.append(first)
        pending = rest[iou(first, rest) <= threshold]
    return np.asarray(keep).reshape(-1, 5)


def match(predictions, labels, min_iou=0.5):
    """Predykcje po NMS są już uporządkowane według malejącego wyniku."""
    available = np.ones(len(labels), dtype=bool)
    matches = []
    for box in predictions:
        overlaps = iou(box, labels) * available
        if overlaps.max(initial=0) >= min_iou:
            index = int(overlaps.argmax())
            available[index] = False
            matches.append(index)
        else:
            matches.append(None)
    return matches


def scores(frames, cutoff):
    hits = count = total = small = small_hits = 0
    for _, predictions, labels in frames:
        chosen = predictions[predictions[:, 4] >= cutoff]
        found = [i for i in match(chosen, labels) if i is not None]
        hits += len(found)
        count += len(chosen)
        total += len(labels)
        # Wszystkie obrazy SSDA mają 1024 × 1024 piksele.
        mask = np.min(labels[:, 2:] - labels[:, :2], axis=1) * 1024 < 42.5
        small += int(mask.sum())
        small_hits += int(mask[found].sum())
    return dict(
        cutoff=cutoff,
        tp=hits,
        fp=count - hits,
        fn=total - hits,
        precision=hits / max(count, 1),
        recall=hits / max(total, 1),
        f1=2 * hits / max(count + total, 1),
        small=small,
        small_hits=small_hits,
    )


def average_precision(frames, min_iou):
    ranked = []
    total = 0
    for _, boxes, labels in frames:
        total += len(labels)
        for box, index in zip(boxes, match(boxes, labels, min_iou)):
            ranked.append((box[4], index is not None))
    if not ranked or not total:
        return 0.0
    ranked.sort(key=lambda pair: -pair[0])
    tp = np.cumsum([hit for _, hit in ranked])
    precision = tp / np.arange(1, len(tp) + 1)
    recall = tp / total
    # Interpolacja w 101 punktach. Poza osiągniętą czułością precyzja wynosi zero.
    return float(
        np.mean([precision[recall >= i / 100].max(initial=0) for i in range(101)])
    )
