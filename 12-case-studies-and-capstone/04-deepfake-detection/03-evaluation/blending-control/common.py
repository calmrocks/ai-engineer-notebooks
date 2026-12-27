"""Paths, photo names and the list of conditions, shared by the scripts of the blending control."""
import csv, os, sys, zlib

HERE = os.path.dirname(os.path.abspath(__file__))
EVALUATION = os.path.dirname(HERE)
GOLDEN = os.path.join(os.path.dirname(EVALUATION), "02-golden-set")
WORK = os.environ.get("CONTROL_WORK") or os.path.join(EVALUATION, "weights", "blending-control")  # images and maps, gitignored
sys.path[:0] = [GOLDEN, EVALUATION]

EDGES = ("hard", "feather")


def both(background, patches, saving="J"):
    return [f"{background}-{p}-{e}-{saving}" for p in patches for e in EDGES]


# background - patch - edge - saving (J = JPEG q95, L = lossless PNG); "neg" is the untouched photo. See design.md.
CONDITIONS = (
    ["N-neg-J"] + both("N", ("splice", "aiown", "aiup", "realown", "realup", "aiownx", "realownx"))
    + ["N-neg-L", "N-splice-hard-L", "N-aiown-hard-L"]
    + ["P-neg-J"] + both("P", ("splice", "splicenat", "ai", "aix"))
    + ["R-neg-J"] + both("R", ("splice", "ai", "aix"))
    + ["R-neg-L", "R-splice-hard-L", "R-ai-hard-L"]
    + ["T-neg-J", "T-splice-hard-J"])


def rows(name):
    with open(os.path.join(HERE, name), newline="") as f:
        return list(csv.DictReader(f))


def photo_file(name):
    return "real/" + name.replace("-", "/", 1) + ".jpg"


def seed(s):
    return zlib.crc32(s.encode())


def image_path(condition, name):
    return os.path.join(WORK, "img", condition, name + (".png" if condition.endswith("L") else ".jpg"))
