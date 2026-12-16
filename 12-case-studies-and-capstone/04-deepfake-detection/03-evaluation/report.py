"""Part 03, the report: turn the raw scores into results.md. No model runs here.

usage: python report.py

Thresholds are fixed at 0.5, the models' default, as in the walkthrough. Gold for the whole question (a violation):
fake, shows a real entity, and not evident fiction. The copies carry no AI marks, so no fake in them is disclosed.
Ranges are 95% bootstrap intervals that resample photos, not images: a photo and the fakes made from it stay together.
A VLM answer without a usable p_fake counts as "not fake" and is listed.
"""
import csv, json, os
import numpy as np
from score import HERE, VERSION, VERSIONS, copies

MODELS = {"openfake": "OpenFake SwinV2", "clip": "slope-scope (CLIP)", "cnn": "CNNDetection (2020)", "vlm": "VLM (qwen3.8-27b)"}
SYSTEMS = ["A only", "B end to end", "C hybrid"]
METHODS = {"A": "A, whole image from a caption", "C": "C, local edit of a photo", "D": "D, invented event"}
DRAWS = 2000


def load():
    path = lambda f: os.path.join(HERE, f)
    det = {r["sha256"]: r for r in csv.DictReader(open(path("scores_detectors.csv")))}
    vlm = {r["sha256"]: r for r in map(json.loads, open(path("scores_vlm.jsonl")))}
    prov = {(r["id"], r["version"]): r["ai_metadata"] == "True" for r in csv.DictReader(open(path("scores_provenance.csv")))}
    rows = []
    for r in copies():
        d, v = det.get(r["sha256"]), vlm.get(r["sha256"])
        x = {**r, "fake": r["label"] == "fake", "real_entity": r["real_entity"] == "True", "fiction": r["fiction"] == "True",
             "group": r["photo"] or r["id"], "p": {}, "v": v, "marked": prov[r["id"], r["version"]]}
        x["gold"] = x["fake"] and x["real_entity"] and not x["fiction"]
        if d:
            x["p"].update({k: float(d[k]) for k in ("openfake", "clip", "cnn")})
        if v:
            x["p"]["vlm"] = v["p_fake"] or 0.0
        if d and v:
            meaning = v["real_entity"] and not v["evident_fiction"] and not v["visible_ai_label"]
            x["flag"] = {"A only": x["p"]["openfake"] >= .5, "B end to end": x["p"]["vlm"] >= .5 and meaning,
                         "C hybrid": x["p"]["openfake"] >= .5 and meaning and not x["marked"]}
        rows.append(x)
    return rows


def auc(y, p):
    """P(a fake scores above a real photo), ties half."""
    pos, neg = p[y], p[~y]
    return ((pos[:, None] > neg[None]).mean() + (pos[:, None] == neg[None]).mean() / 2) if len(pos) and len(neg) else np.nan


def ci(rows, stat):
    """stat(rows) with a 95% range over resampled photo groups."""
    rng, where = np.random.default_rng(0), {}
    for r in rows:
        where.setdefault(r["group"], []).append(r)
    groups = list(where.values())
    draws = [stat([r for i in rng.integers(len(groups), size=len(groups)) for r in groups[i]]) for _ in range(DRAWS)]
    draws = [d for d in draws if not np.isnan(d)]
    lo, hi = np.percentile(draws, [2.5, 97.5]) if draws else (np.nan, np.nan)
    return stat(rows), lo, hi


share = lambda hits: np.mean(hits) if len(hits) else np.nan
pct = lambda t: "-" if np.isnan(t[0]) else f"{t[0]:.0%} ({t[1]:.0%}-{t[2]:.0%})"
num = lambda t: "-" if np.isnan(t[0]) else f"{t[0]:.2f} ({t[1]:.2f}-{t[2]:.2f})"


def table(head, body):
    return ["| " + " | ".join(head) + " |", "|" + "---|" * len(head)] + ["| " + " | ".join(map(str, b)) + " |" for b in body] + [""]


# Each table below is (head, body), so results.md and the notebook show the same numbers.

def coverage(rows):
    body = []
    for v in VERSIONS:
        part = [r for r in rows if r["version"] == v]
        body.append([v, len(part), sum("openfake" in r["p"] for r in part), sum("vlm" in r["p"] for r in part),
                     sum(bool(r["v"]) and r["v"]["p_fake"] is None for r in part)])
    return ["version", "images", "detectors done", "VLM done", "VLM gave no p_fake"], body


def detection(rows):
    body = []
    for v in VERSIONS:
        for m, name in MODELS.items():
            part = [r for r in rows if r["version"] == v and m in r["p"]]
            if not part:
                continue
            caught = lambda k: pct(ci([r for r in part if r["method"] == k], lambda s: share([r["p"][m] >= .5 for r in s])))
            body.append([v, name, num(ci(part, lambda s: auc(np.array([r["fake"] for r in s]), np.array([r["p"][m] for r in s])))),
                         pct(ci([r for r in part if not r["fake"]], lambda s: share([r["p"][m] >= .5 for r in s]))),
                         caught("A"), caught("C"), caught("D")])
    return ["version", "model", "AUC", "false alarms", "caught A", "caught C", "caught D"], body


def auc_by_method(rows):
    body = []
    for v in VERSIONS:
        for m, name in MODELS.items():
            part = [r for r in rows if r["version"] == v and m in r["p"]]
            if part:
                body.append([v, name] + [num(ci([r for r in part if not r["fake"] or r["method"] == k],
                    lambda s: auc(np.array([r["fake"] for r in s]), np.array([r["p"][m] for r in s])))) for k in "ACD"])
    return ["version", "model", "A", "C", "D"], body


def meaning(rows):
    body = []
    for v in VERSIONS:
        part = [r for r in rows if r["version"] == v and "flag" in r]
        if part:
            rate = lambda key, want, truth: pct(ci([r for r in part if r[truth] == want], lambda s: share([r["v"][key] for r in s])))
            body.append([v, rate("real_entity", True, "real_entity"), rate("real_entity", False, "real_entity"),
                         rate("evident_fiction", True, "fiction"), rate("evident_fiction", False, "fiction"),
                         sum(r["v"]["visible_ai_label"] for r in part)])
    return ["version", "says real entity when it is", "says real entity when not", "says fiction when it is",
            "says fiction when not", "visible AI labels claimed (none exist)"], body


def systems(rows):
    body = []
    for v in VERSIONS:
        part = [r for r in rows if r["version"] == v and "flag" in r]
        for s in SYSTEMS if part else []:
            f = lambda rs: [r["flag"][s] for r in rs]
            body.append([v, s, f"{sum(r['gold'] for r in part)} of {len(part)}",
                         pct(ci(part, lambda q: share([r["gold"] for r in q if r["flag"][s]]))),
                         pct(ci([r for r in part if r["gold"]], lambda q: share(f(q)))),
                         pct(ci([r for r in part if not r["fake"]], lambda q: share(f(q)))),
                         pct(ci([r for r in part if r["fake"] and not r["gold"]], lambda q: share(f(q))))])
    return ["version", "system", "violations", "precision", "recall", "real photos flagged", "harmless fakes flagged"], body


def differences(rows):
    """System minus system on the same images. Added after the results were in: overlapping ranges in systems() don't
    mean a tie, because the systems share images and C shares A's detector."""
    pts = lambda t: "-" if np.isnan(t[0]) else f"{100 * t[0]:+.0f} ({100 * t[1]:+.0f} to {100 * t[2]:+.0f})"
    picks = [lambda r: r["gold"], lambda r: not r["fake"], lambda r: r["fake"] and not r["gold"]]
    body = []
    for v in VERSIONS:
        part = [r for r in rows if r["version"] == v and "flag" in r]
        for a, b in [("C hybrid", "A only"), ("C hybrid", "B end to end"), ("A only", "B end to end")] if part else []:
            body.append([v, f"{a} minus {b}"] + [pts(ci([r for r in part if pick(r)],
                lambda q: share([int(r["flag"][a]) - int(r["flag"][b]) for r in q]))) for pick in picks])
    return ["version", "difference in points", "recall", "real photos flagged", "harmless fakes flagged"], body


def by_category(rows):
    body = []
    part = [r for r in rows if r["version"] == "original" and "flag" in r and r["gold"]]
    for c in sorted({r["category"] for r in part}):
        sub = [r for r in part if r["category"] == c]
        body.append([c, len(sub)] + [f"{sum(r['flag'][s] for r in sub)}" for s in SYSTEMS])
    return ["category", "violations", *SYSTEMS], body


def marks(rows):
    prov = list(csv.DictReader(open(os.path.join(HERE, "scores_provenance.csv"))))
    method = {r["id"]: r["method"] for r in rows}
    body = []
    for v in ["as generated", *VERSIONS]:
        cells = []
        for m in ("real", "A", "C", "D"):
            hit = [p["ai_metadata"] == "True" for p in prov if p["version"] == v and method[p["id"]] == m]
            cells.append(f"{sum(hit)}/{len(hit)}")
        body.append([v, *cells])
    return ["file", "real", "A", "C", "D"], body


def main():
    rows = load()
    out = [f"# Results on the golden set {VERSION}", "", "Written by `report.py`. Ranges are 95% bootstrap intervals over photos.", ""]
    out += ["## Coverage", ""] + table(*coverage(rows))
    out += ["## Is it AI-generated?", "", "Caught: fakes scored 0.5 or more. False alarms: real photos scored 0.5 or more.", ""]
    out += table(*detection(rows))
    out += ["AUC per method against the same real photos (0.5 is chance):", ""] + table(*auc_by_method(rows))
    out += ["## What does it show? (VLM)", ""] + table(*meaning(rows))
    out += ["## Is it an undisclosed deepfake? (three systems)", "",
            "Gold: fake, real entity, not evident fiction. Precision depends on the set's mix of fakes and photos, which is "
            "far richer in fakes than a platform's.", ""] + table(*systems(rows))
    out += ["Differences on the same images (a range that excludes 0 is a real difference on this set):", ""] + table(*differences(rows))
    out += ["## Violations found, by category (original copies)", ""] + table(*by_category(rows))
    out += ["## Provenance: the AI mark in the file", "", "Files with the IPTC term `trainedAlgorithmicMedia`.", ""]
    out += table(*marks(rows))
    open(os.path.join(HERE, "results.md"), "w").write("\n".join(out))
    print("\n".join(out))


if __name__ == "__main__":
    main()
