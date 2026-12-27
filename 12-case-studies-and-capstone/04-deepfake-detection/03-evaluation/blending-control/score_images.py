"""Score the built images with TruFor: scores.csv, and one map per image in WORK/maps/. Resumable.

usage: python score_images.py [name ...]

Needs TruFor in ../weights/ (see ../trufor_score.py for the download and its license). Uses Apple's GPU (MPS) when there
is one: on ten published copies its scores were within 0.00013 of the CPU's. About 2 seconds an image, 2,613 images.
"""
import csv, os, sys
import numpy as np
import torch
from PIL import Image
from common import CONDITIONS, WORK, image_path, rows
from trufor_score import load_model

OUT = os.environ.get("CONTROL_SCORES") or os.path.join(os.path.dirname(os.path.abspath(__file__)), "scores.csv")

if __name__ == "__main__":
    done = set()
    if os.path.exists(OUT):
        done = {(r["condition"], r["name"]) for r in csv.DictReader(open(OUT))}
    device = "mps" if torch.backends.mps.is_available() else "cpu"
    model = load_model().to(device)
    with open(OUT, "a", newline="") as f:
        w = csv.writer(f)
        if not done:
            w.writerow(["condition", "name", "score"])
        for name in sys.argv[1:] or [r["name"] for r in rows("photos.csv")]:
            for c in CONDITIONS:
                path = image_path(c, name)
                if (c, name) in done or not os.path.exists(path):
                    continue
                rgb = np.array(Image.open(path).convert("RGB")).transpose(2, 0, 1)
                with torch.no_grad():
                    pred, _, det, _ = model(torch.tensor(rgb, dtype=torch.float)[None].to(device) / 256)
                heat = torch.softmax(pred[0], 0)[1].cpu().numpy()
                os.makedirs(os.path.join(WORK, "maps", c), exist_ok=True)
                np.save(os.path.join(WORK, "maps", c, f"{name}.npy"), heat.astype(np.float16))
                w.writerow([c, name, f"{torch.sigmoid(det).item():.6f}"])
                f.flush()
            print(name, flush=True)
