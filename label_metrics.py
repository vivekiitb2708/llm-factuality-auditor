"""Measure factuality labels against independently supplied reference labels."""
from collections import Counter

LABELS = ("supported", "contradicted", "insufficient", "conflicting")


def classification_report(reference: dict, predictions: dict) -> dict:
    if not isinstance(reference, dict) or not isinstance(predictions, dict):
        raise ValueError("Expected objects keyed by claim ID")
    if set(predictions) - set(reference):
        raise ValueError("Unknown prediction ID")
    if any(v not in LABELS for v in reference.values()) or any(v not in LABELS for v in predictions.values()):
        raise ValueError("Unknown class label")
    columns = (*LABELS, "missing")
    confusion = {actual: {predicted: 0 for predicted in columns} for actual in LABELS}
    for cid, actual in reference.items():
        confusion[actual][predictions.get(cid, "missing")] += 1
    per_label = {}
    for label in LABELS:
        tp = confusion[label][label]
        support = sum(confusion[label].values())
        predicted = sum(confusion[actual][label] for actual in LABELS)
        precision = tp / predicted if predicted else None
        recall = tp / support if support else None
        # F1 = 2TP / (support + predicted); undefined only when both are zero.
        f1 = 2 * tp / (support + predicted) if support + predicted else None
        per_label[label] = dict(support=support, predicted=predicted, precision=precision,
                                recall=recall, f1=f1)
    present = [v["f1"] for v in per_label.values() if v["support"] > 0]
    return {"count": len(reference), "missing": len(set(reference) - set(predictions)),
            "accuracy": sum(confusion[k][k] for k in LABELS) / len(reference) if reference else None,
            "macro_f1_reference_classes": sum(present) / len(present) if present else None,
            "per_label": per_label, "confusion": confusion,
            "source": "supplied labels; provenance and truth not verified"}


if __name__ == "__main__":
    import argparse
    import json
    from pathlib import Path
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--reference", type=Path, required=True)
    parser.add_argument("--predictions", type=Path, required=True)
    parser.add_argument("--output", type=Path, required=True)
    args = parser.parse_args()
    result = classification_report(json.loads(args.reference.read_text(encoding="utf-8")),
                                   json.loads(args.predictions.read_text(encoding="utf-8")))
    args.output.write_text(json.dumps(result, indent=2, allow_nan=False) + "\n", encoding="utf-8")
