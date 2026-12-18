"""TruFor results per localization.md: detection with 95% ranges, and localization on the C originals.

Detection needs scores_trufor.csv. Localization also needs TruFor's maps in weights/trufor_maps (written by
trufor_score.py, not committed) and the golden-set images in ../02-golden-set.
"""
import csv, os
import numpy as np
from PIL import Image
from scipy.ndimage import median_filter
import report
from score import HERE, copies

GOLDEN = os.path.join(HERE, "..", "02-golden-set")


def detection_tables():
    tf = {r["sha256"]: float(r["trufor"]) for r in csv.DictReader(open(os.path.join(HERE, "scores_trufor.csv")))}
    rows = report.load()
    for r in rows:
        r["p"] = {"trufor": tf[r["sha256"]], "openfake": r["p"]["openfake"]} if r["sha256"] in tf else {}
    report.MODELS = {"trufor": "TruFor", "openfake": "OpenFake SwinV2"}
    return [report.table(*f(rows)) for f in (report.detection, report.auc_by_method)]


def localization():
    orig = [r for r in copies() if r["version"] == "original"]
    real = {r["photo"]: r for r in orig if r["label"] == "real"}
    f1, iou, hit, area, flagged = [], [], [], [], []
    for c in (r for r in orig if r["method"] == "C" and r["photo"] in real):
        a = np.asarray(Image.open(os.path.join(GOLDEN, c["file"])).convert("RGB"), float)
        b = Image.open(os.path.join(GOLDEN, real[c["photo"]]["file"])).convert("RGB").resize(a.shape[1::-1])
        gt = median_filter(np.abs(a - np.asarray(b, float)).mean(2) > 16, size=5)
        m = np.load(os.path.join(HERE, "weights", "trufor_maps", c["sha256"] + ".npy")).astype(np.float32)
        if m.shape != gt.shape:
            m = np.asarray(Image.fromarray(m).resize(gt.shape[::-1]))
        pr = m >= .5
        tp, fp, fn = (pr & gt).sum(), (pr & ~gt).sum(), (~pr & gt).sum()
        f1.append(2 * tp / (2 * tp + fp + fn) if tp + fp + fn else 1.0)
        iou.append(tp / (tp + fp + fn) if tp + fp + fn else 1.0)
        hit.append(tp > 0), area.append(gt.mean()), flagged.append(pr.mean())
    return report.table(["C edits", "true edited area (median)", "TruFor area flagged (median)", "pixel F1 (mean)",
                         "IoU (mean)", "any overlap"],
                        [[len(f1), f"{np.median(area):.0%}", f"{np.median(flagged):.0%}", f"{np.mean(f1):.2f}",
                          f"{np.mean(iou):.2f}", f"{np.mean(hit):.0%}"]])


if __name__ == "__main__":
    for t in detection_tables() + [localization()]:
        print("\n".join(t))
