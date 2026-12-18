"""TruFor (Guillaro et al., CVPR 2023) on the frozen golden set: an integrity score and a localization map per copy.

usage: python trufor_score.py [--limit N] [--version original]

Plan and metrics: localization.md, fixed before any score. TruFor is GRIP-UNINA software for informational and
nonprofit use only, so its code and weights are fetched into weights/ (gitignored) and never redistributed:
    git clone --depth 1 https://github.com/grip-unina/TruFor.git weights/TruFor
    curl -o weights/TruFor_weights.zip https://www.grip.unina.it/download/prog/TruFor/TruFor_weights.zip
    unzip weights/TruFor_weights.zip -d weights/trufor_ckpt
Needs torch, timm, yacs. Runs on the CPU; the authors' inference feeds the full image, so this does too.
Scores go to scores_trufor.csv keyed by SHA-256, so a stopped run resumes; maps to weights/trufor_maps/ (for the
localization metrics only, not committed).
"""
import csv, io, os, sys
import numpy as np
from PIL import Image
from score import HERE, copies, read

CODE = os.path.join(HERE, "weights", "TruFor", "TruFor_train_test")
CKPT = os.path.join(HERE, "weights", "trufor_ckpt", "weights", "trufor.pth.tar")
MAPS = os.path.join(HERE, "weights", "trufor_maps")
OUT = os.path.join(HERE, "scores_trufor.csv")


def load_model():
    import numpy, torch
    sys.path.insert(0, CODE)
    from lib.config import config
    from lib.utils import get_model
    config.defrost()
    config.merge_from_file(os.path.join(CODE, "lib", "config", "trufor_ph3.yaml"))
    config.freeze()
    # the checkpoint holds tensors plus two numpy types; allow exactly those, not arbitrary pickled code
    from numpy._core.multiarray import scalar      # pickled under its NumPy 1 name, numpy.core.multiarray.scalar
    allowed = [numpy.dtype, type(numpy.dtype("float64")), (scalar, "numpy.core.multiarray.scalar")]
    with torch.serialization.safe_globals(allowed):
        state = torch.load(CKPT, map_location="cpu", weights_only=True)["state_dict"]
    model = get_model(config)
    model.load_state_dict(state)
    return model.eval()


def run(model, raw):
    """As the authors' test.py: RGB / 256, the whole image, softmax map of class 1 and sigmoid of the detection."""
    import torch
    from torch.nn import functional as F
    rgb = np.array(Image.open(io.BytesIO(raw)).convert("RGB"))
    x = torch.tensor(rgb.transpose(2, 0, 1), dtype=torch.float)[None] / 256.0
    with torch.no_grad():
        pred, conf, det, _ = model(x)
    return torch.sigmoid(det).item(), F.softmax(pred[0], dim=0)[1].numpy()


def main():
    limit = int(sys.argv[sys.argv.index("--limit") + 1]) if "--limit" in sys.argv else None
    only = sys.argv[sys.argv.index("--version") + 1] if "--version" in sys.argv else None
    done = {r["sha256"] for r in csv.DictReader(open(OUT))} if os.path.exists(OUT) else set()
    todo = [r for r in copies() if r["sha256"] not in done and (only is None or r["version"] == only)][:limit]
    import torch
    torch.set_num_threads(os.cpu_count() or 4)
    model = load_model()
    os.makedirs(MAPS, exist_ok=True)
    with open(OUT, "a", newline="") as f:
        w = csv.DictWriter(f, ["sha256", "id", "version", "trufor"])
        if not done:
            w.writeheader()
        for n, r in enumerate(todo, 1):
            p, heat = run(model, read(r))
            np.save(os.path.join(MAPS, r["sha256"] + ".npy"), heat.astype(np.float16))
            w.writerow({"sha256": r["sha256"], "id": r["id"], "version": r["version"], "trufor": f"{p:.6f}"})
            f.flush()
            if n % 25 == 0 or n == len(todo):
                print(f"{n}/{len(todo)}", flush=True)


if __name__ == "__main__":
    main()
