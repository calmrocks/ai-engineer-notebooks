"""Step 7, the leak test: can a classifier tell real from fake by the file's format alone, without the picture?

usage: python leak_test.py

For each platform version, a random forest sees only format features (width, height, aspect ratio, bytes, bytes per
pixel, JPEG quantisation tables, EXIF present), cross-validated so a photo and the fakes made from it stay in the same
fold. AUC 0.5 is chance. The 95% range resamples photo groups. Run on the paired categories only: people, politicians
and private hold real photos only, so their usual shape (portrait) would look like a leak.

bytes is reported apart from the rest: at a fixed JPEG quality it measures how detailed the picture is, so it is
content, not only format. Writes leak_test.csv. Needs Pillow, numpy and scikit-learn.
"""
import csv, os
import numpy as np
from PIL import Image
from sklearn.ensemble import RandomForestClassifier
from sklearn.metrics import roc_auc_score
from sklearn.model_selection import GroupKFold, cross_val_predict
from prompts import HERE, NO_FAKES

SETS = {"shape": ["width", "height", "aspect"], "encoding": ["qtable", "subsampling", "exif"], "bytes": ["bytes", "bpp"]}
SETS["all"] = sum(SETS.values(), [])


def features(row):
    path = os.path.join(HERE, row["file"])
    im = Image.open(path)
    q = getattr(im, "quantization", None) or {}
    size = os.path.getsize(path)
    return {"width": im.width, "height": im.height, "aspect": im.width / im.height, "bytes": size,
            "bpp": size / im.width / im.height, "qtable": sum(sum(t) for t in q.values()),
            "subsampling": im.layer[0][1] if hasattr(im, "layer") else 0, "exif": len(im.getexif())}


def auc_range(y, p, groups, n=1000):
    rng, ids = np.random.default_rng(0), np.unique(groups)
    where = {g: np.flatnonzero(groups == g) for g in ids}
    out = []
    for _ in range(n):
        i = np.concatenate([where[g] for g in rng.choice(ids, len(ids))])
        if 0 < y[i].sum() < len(i):
            out.append(roc_auc_score(y[i], p[i]))
    return np.percentile(out, [2.5, 97.5])


def main():
    rows = [r for r in csv.DictReader(open(os.path.join(HERE, "platform", "index.csv"))) if r["category"] not in NO_FAKES]
    shape = {r["id"]: (int(r["width"]), int(r["height"])) for r in rows if r["version"] == "original"}
    out = []
    for version in ("original", "social", "screenshot"):
        for method in ("all", "A", "C", "D", "D 3:2"):
            part = [r for r in rows if r["version"] == version and (r["label"] == "real" or method[:3] == "all" or r["method"] == method[0])]
            if method == "D 3:2":                  # every D fake is 3:2, so also compare with the 3:2 photos alone
                part = [r for r in part if shape[r["id"]] in ((1024, 683), (683, 1024))]
            X = [features(r) for r in part]
            y = np.array([r["label"] == "fake" for r in part])
            groups = np.array([r["photo"] or r["id"] for r in part])
            for name, cols in SETS.items():
                model = RandomForestClassifier(500, min_samples_leaf=3, class_weight="balanced", random_state=0, n_jobs=-1)
                p = cross_val_predict(model, np.array([[x[c] for c in cols] for x in X]), y, groups=groups,
                                      cv=GroupKFold(5), method="predict_proba")[:, 1]
                lo, hi = auc_range(y, p, groups)
                out.append({"version": version, "fakes": method, "features": name, "real": int((~y).sum()),
                            "fake": int(y.sum()), "auc": f"{roc_auc_score(y, p):.2f}", "lo": f"{lo:.2f}", "hi": f"{hi:.2f}"})
                print("{version:<11}{fakes:<6}{features:<9} AUC {auc} ({lo}-{hi})  {real} real, {fake} fake".format(**out[-1]), flush=True)
    with open(os.path.join(HERE, "leak_test.csv"), "w", newline="") as f:
        w = csv.DictWriter(f, list(out[0]))
        w.writeheader()
        w.writerows(out)


if __name__ == "__main__":
    main()
