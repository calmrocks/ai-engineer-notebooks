"""The 67 published C edits again: how big is the pasted area really, and which photos should they be compared with?

usage: python published_edits.py            prints the numbers from published_edits.csv and ../scores_trufor.csv
       python published_edits.py --rebuild  measures the areas again (needs fake/, platform/ and TruFor's maps)

The edit's exact mask is known: paste_back computes it. localization.md used the difference between the two copies instead.
"""
import csv, os, sys
import numpy as np
from analyse import auc, span
from common import EVALUATION, GOLDEN, HERE, photo_file, rows

OUT = "published_edits.csv"


def exact_mask(name, prompts):
    """Repeat paste_back step by step, check it gives the saved image, and return its blend mask."""
    from PIL import Image, ImageChops, ImageFilter, ImageOps
    from generate import edit_inputs
    photo, mask = edit_inputs(prompts[photo_file(name)])
    img = Image.open(os.path.join(GOLDEN, "fake", "raw", f"C-{name}.png")).convert("RGB").resize(photo.size, Image.LANCZOS)
    r = max(photo.size) // 100
    changed = ImageChops.difference(img, photo).convert("L").filter(ImageFilter.GaussianBlur(2)).point(lambda v: 255 if v > 25 else 0)
    changed = changed.filter(ImageFilter.MinFilter(3)).filter(ImageFilter.MaxFilter(2 * r + 1))
    blend = ImageChops.lighter(changed, ImageOps.invert(mask.getchannel("A"))).filter(ImageFilter.GaussianBlur(r))
    published = Image.open(os.path.join(GOLDEN, "fake", "C", f"C-{name}.png")).convert("RGB")
    assert np.array_equal(np.asarray(Image.composite(img, photo, blend)), np.asarray(published)), name
    return blend


def rebuild():
    from build import PROMPTS, final_resize
    from make_platform import standard_size
    from PIL import Image
    from score import copies
    sha = {r["id"]: r["sha256"] for r in copies() if r["version"] == "original"}
    out = []
    for r in rows("photos.csv"):
        name = r["name"]
        blend, size = exact_mask(name, PROMPTS), standard_size(os.path.join(GOLDEN, photo_file(name)))
        _, (left, top, scale) = final_resize(blend, size)
        box = (left, top, left + min(blend.width, size[0] / scale), top + min(blend.height, size[1] / scale))
        true = np.asarray(blend.resize(size, Image.BILINEAR, box=box)) > 127
        found = np.load(os.path.join(EVALUATION, "weights", "trufor_maps", sha["C-" + name] + ".npy")).astype(np.float32) >= .5
        both = (found & true).sum()
        out.append({"name": name, "pasted_area": f"{true.mean():.4f}", "f1": f"{2 * both / (found.sum() + true.sum()):.4f}",
                    "iou": f"{both / (found | true).sum():.4f}"})
    with open(os.path.join(HERE, OUT), "w", newline="") as f:
        w = csv.DictWriter(f, out[0].keys())
        w.writeheader()
        w.writerows(out)


if __name__ == "__main__":
    if "--rebuild" in sys.argv:
        rebuild()
    edits = rows(OUT)
    area = np.array([float(r["pasted_area"]) for r in edits])
    print(f"pasted area: median {np.median(area):.0%}, more than half the frame in {(area > .5).sum()} of {len(area)}")
    print(f"TruFor's map against the exact mask: F1 {np.mean([float(r['f1']) for r in edits]):.2f}, IoU {np.mean([float(r['iou']) for r in edits]):.2f}")

    score = {r["id"]: float(r["trufor"]) for r in csv.DictReader(open(os.path.join(EVALUATION, "scores_trufor.csv"))) if r["version"] == "original"}
    names = [r["name"] for r in edits]
    c, own = np.array([score["C-" + n] for n in names]), np.array([score["R-" + n] for n in names])
    others = np.array([v for k, v in score.items() if k.startswith("R-") and k[2:] not in names])
    rng = np.random.default_rng(0)
    draws = [auc(c[i], own[i]) for i in rng.integers(0, len(names), (2000, len(names)))]
    print(f"AUC of the {len(c)} edits against their own photos: {auc(c, own):.2f} {span(draws)}")
    print(f"against the other {len(others)} photos: {auc(c, others):.2f}; against all {len(own) + len(others)}: {auc(c, np.concatenate([own, others])):.2f}")
    print(f"median score of the photos: {np.median(own):.2f} (edited ones), {np.median(others):.2f} (the others)")
