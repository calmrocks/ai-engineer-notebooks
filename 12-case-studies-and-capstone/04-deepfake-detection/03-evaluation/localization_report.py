"""TruFor and SIDA results per localization.md: detection with 95% ranges, and localization on the C originals.

Detection needs scores_trufor.csv and scores_sida.csv. Localization also needs the models' masks, not committed:
weights/trufor_maps (written by trufor_score.py) and weights/sida_masks (from sida_colab.ipynb), and the golden-set
images in ../02-golden-set.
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


def same_images():
    """Every model on the 699 public copies SIDA scored: AUC by method, then the share flagged by each model's own rule."""
    read = lambda f: {r["sha256"]: r for r in csv.DictReader(open(os.path.join(HERE, f)))}
    tf, sida = read("scores_trufor.csv"), read("scores_sida.csv")
    rows = [r for r in report.load() if r["sha256"] in sida]
    names = {"openfake": "OpenFake SwinV2", "clip": "slope-scope (CLIP)", "cnn": "CNNDetection (2020)", "trufor": "TruFor",
             "sida": "SIDA-7B"}
    report.MODELS = names
    for r in rows:
        r["p"].update(trufor=float(tf[r["sha256"]]["trufor"]), sida=float(sida[r["sha256"]]["sida"]))
    flag = lambda r, m: sida[r["sha256"]]["sida_class"] != "real" if m == "sida" else r["p"][m] >= .5
    body = [[v, name] + [report.pct(report.ci([r for r in rows if r["version"] == v and (r["method"] or "real") == k],
                                              lambda s: report.share([flag(r, m) for r in s]))) for k in ("real", "A", "C", "D")]
            for v in report.VERSIONS for m, name in names.items()]
    return [report.table(*report.auc_by_method(rows)),
            report.table(["version", "model", "false alarms", "caught A", "caught C", "caught D"], body)]


def sida_mask(c, shape):
    """SIDA draws a mask only when it says "tampered"; no mask counts as nothing marked."""
    p = os.path.join(HERE, "weights", "sida_masks", c["sha256"] + ".png")
    return np.asarray(Image.open(p).resize(shape[::-1], Image.NEAREST)) > 127 if os.path.exists(p) else np.zeros(shape, bool)


def trufor_mask(c, shape):
    m = np.load(os.path.join(HERE, "weights", "trufor_maps", c["sha256"] + ".npy")).astype(np.float32)
    return (m if m.shape == shape else np.asarray(Image.fromarray(m).resize(shape[::-1]))) >= .5


def localization(name, mask_of):
    orig = [r for r in copies() if r["version"] == "original"]
    real = {r["photo"]: r for r in orig if r["label"] == "real"}
    f1, iou, hit, area, flagged = [], [], [], [], []
    for c in (r for r in orig if r["method"] == "C" and r["photo"] in real):
        a = np.asarray(Image.open(os.path.join(GOLDEN, c["file"])).convert("RGB"), float)
        b = Image.open(os.path.join(GOLDEN, real[c["photo"]]["file"])).convert("RGB").resize(a.shape[1::-1])
        gt = median_filter(np.abs(a - np.asarray(b, float)).mean(2) > 16, size=5)
        pr = mask_of(c, gt.shape)
        tp, fp, fn = (pr & gt).sum(), (pr & ~gt).sum(), (~pr & gt).sum()
        f1.append(2 * tp / (2 * tp + fp + fn) if tp + fp + fn else 1.0)
        iou.append(tp / (tp + fp + fn) if tp + fp + fn else 1.0)
        hit.append(tp > 0), area.append(gt.mean()), flagged.append(pr.mean())
    return report.table(["C edits", "true edited area (median)", f"{name} area flagged (median)", "pixel F1 (mean)",
                         "IoU (mean)", "any overlap", "edits with a mask"],
                        [[len(f1), f"{np.median(area):.0%}", f"{np.median(flagged):.0%}", f"{np.mean(f1):.2f}",
                          f"{np.mean(iou):.2f}", f"{np.mean(hit):.0%}", sum(x > 0 for x in flagged)]])


if __name__ == "__main__":
    for t in detection_tables() + same_images() + [localization("TruFor", trufor_mask), localization("SIDA", sida_mask)]:
        print("\n".join(t))
