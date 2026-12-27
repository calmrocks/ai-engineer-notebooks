"""Turn the scores into tables: results.csv (one row per condition) and differences.csv (paired comparisons).

usage: python analyse.py

AUCs need only the committed scores.csv and photos.csv. The pixel columns also need the maps from score_images.py;
without them they're left as they are in results.csv.
"""
import csv, os
import numpy as np
from common import CONDITIONS, HERE, WORK, rows

DRAWS = 2000


def auc(p, q):
    p, q = np.asarray(p)[:, None], np.asarray(q)[None]
    return ((p > q) + .5 * (p == q)).mean()


def negative(condition):
    return f"{condition[0]}-neg-{condition[-1]}"


def span(values):
    return f"({np.percentile(values, 2.5):.2f} to {np.percentile(values, 97.5):.2f})"


def with_draws(scores, condition, names, draws):
    """AUC against the untouched versions of the same photos, and the same for every bootstrap draw of photos."""
    a = np.array([scores[condition][n] for n in names])
    b = np.array([scores[negative(condition)][n] for n in names])
    return auc(a, b), np.array([auc(a[i], b[i]) for i in draws])


def overlap(condition, name):
    """Pixel F1 and IoU of TruFor's map at 0.5 against the exact mask that was pasted."""
    from PIL import Image
    found = np.load(os.path.join(WORK, "maps", condition, f"{name}.npy")).astype(np.float32) >= .5
    true = np.asarray(Image.open(os.path.join(WORK, "mask", f"{name}.png"))) > 127
    both, either = (found & true).sum(), (found | true).sum()
    return 2 * both / (found.sum() + true.sum()), both / either


PAIRS = (
    [(f"P-splice-{e}-J", f"N-splice-{e}-J", "resizing, same splice") for e in ("hard", "feather")]
    + [(f"P-aix-{e}-J", f"P-splice-{e}-J", "generator, same content") for e in ("hard", "feather")]
    + [("N-aiownx-feather-J", "N-realownx-feather-J", "generator, same content")]
    + [(f"P-{p}-feather-J", f"P-{p}-hard-J", "feathering") for p in ("splice", "aix", "ai")]
    + [("N-splice-feather-J", "N-splice-hard-J", "feathering")]
    + [(f"P-ai-{e}-J", f"P-aix-{e}-J", "content that continues the scene") for e in ("hard", "feather")]
    + [(f"P-ai-{e}-J", f"R-ai-{e}-J", "second resize") for e in ("hard", "feather")]
    + [("N-aiup-feather-J", "N-realup-feather-J", "generator, enlarged patch on a native photo")])

if __name__ == "__main__":
    scores = {}
    for r in rows("scores.csv"):
        scores.setdefault(r["condition"], {})[r["name"]] = float(r["score"])
    photos = rows("photos.csv")
    names = [r["name"] for r in photos]
    camera = [r["name"] for r in photos if r["camera_file"] == "True"]
    saved = {r["condition"]: r for r in rows("results.csv")} if os.path.exists(os.path.join(HERE, "results.csv")) else {}
    draws = np.random.default_rng(0).integers(0, len(names), (DRAWS, len(names)))

    out = []
    for c in CONDITIONS:
        if "-neg-" in c:
            continue
        value, spread = with_draws(scores, c, names, draws)
        if os.path.isdir(os.path.join(WORK, "maps", c)):
            f1, iou = np.mean([overlap(c, n) for n in names], axis=0)
            f1, iou = f"{f1:.2f}", f"{iou:.2f}"
        else:
            f1, iou = (saved.get(c, {}).get(k, "") for k in ("f1", "iou"))
        out.append({"condition": c, "n": len(names), "auc": f"{value:.2f}", "auc_95": span(spread),
                    "flagged": f"{np.mean([scores[c][n] >= .5 for n in names]):.0%}",
                    "false_alarms": f"{np.mean([scores[negative(c)][n] >= .5 for n in names]):.0%}",
                    "f1": f1, "iou": iou, "auc_camera_files": f"{with_draws(scores, c, camera, [])[0]:.2f}"})
        print(*out[-1].values(), sep=" | ")
    gaps = []
    for a, b, what in PAIRS:
        (x, xs), (y, ys) = (with_draws(scores, c, names, draws) for c in (a, b))
        gaps.append({"what_changes": what, "condition": a, "compared_with": b, "auc_change": f"{x - y:+.2f}", "range_95": span(xs - ys)})
        print(*gaps[-1].values(), sep=" | ")
    for name, table in (("results.csv", out), ("differences.csv", gaps)):
        with open(os.path.join(HERE, name), "w", newline="") as f:
            w = csv.DictWriter(f, table[0].keys())
            w.writeheader()
            w.writerows(table)
