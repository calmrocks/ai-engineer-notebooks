"""The automatic checks: run after each step, writes qa_report.md with a result per check.

usage: python qa.py [real] [prompts] [generate] [platform]     no argument: every step that has output

Each check ends as
  PASS     nothing found
  FAIL     blocks the next step, unless every hit has a reason in qa_overrides.txt ("CHECK ID reason" per line)
  REVIEW   hits a person has to look at (faces, near-duplicates, photos the VLM doubts); doesn't block
  SKIP     not checked here, and why
Exits 1 if anything fails. Needs Pillow and numpy; the face check also needs "opencv-python-headless<5" (5 dropped the Haar face detector).
"""
import csv, hashlib, io, json, os, re, sys
import numpy as np
from PIL import Image, ImageChops, ImageFilter, ImageOps
import make_platform
from prompts import HERE, NO_FAKES

PERSON_CATEGORIES = {"people", "politicians"}
results = []                        # (step, check, status, summary, hits)


def overrides():
    path = os.path.join(HERE, "qa_overrides.txt")
    out = {}
    for line in open(path) if os.path.exists(path) else []:
        parts = line.split(None, 2)
        if len(parts) == 3 and not line.startswith("#"):
            out[(parts[0], parts[1])] = parts[2].strip()
    return out


def report(step, check, hits, fail=True, ok="", skip=None):
    """hits: [(id, detail)]. A failing hit with an override in qa_overrides.txt doesn't count."""
    if skip:
        return results.append((step, check, "SKIP", skip, []))
    over = overrides()
    hits = [(i, d + (f" (override: {over[(check, i)]})" if (check, i) in over else "")) for i, d in hits]
    left = [h for h in hits if (check, h[0]) not in over]
    status = "PASS" if not left else ("FAIL" if fail else "REVIEW")
    results.append((step, check, status, ok if not hits else f"{len(left)} of {len(hits)} hits open", hits))


def photos():
    return list(csv.DictReader(open(os.path.join(HERE, "manifest.csv"))))


def dhash(path, n=8):
    im = ImageOps.exif_transpose(Image.open(path)).convert("L")
    im.draft("L", (256, 256))
    a = np.asarray(im.resize((n + 1, n), Image.LANCZOS), dtype=np.int16)
    return np.packbits(a[:, 1:] > a[:, :-1])


# ---------------------------------------------------------------- step 0: real photos

def check_real():
    rows = photos()
    bad = []
    for r in rows:
        path = os.path.join(HERE, r["file"])
        if not os.path.exists(path):
            bad.append((r["file"], "missing: python fetch_real.py"))
        elif r.get("sha1") and hashlib.sha1(open(path, "rb").read()).hexdigest() != r["sha1"]:
            bad.append((r["file"], "differs from the manifest's sha1"))
    report("real", "real.files", bad, ok=f"all {len(rows)} photos present, hashes match")

    hashes = {r["file"]: dhash(os.path.join(HERE, r["file"])) for r in rows if os.path.exists(os.path.join(HERE, r["file"]))}
    files = sorted(hashes)
    near = []
    for i, a in enumerate(files):
        for b in files[i + 1:]:
            d = int(np.unpackbits(hashes[a] ^ hashes[b]).sum())
            if d <= 8:
                near.append((a, f"{d} of 64 bits from {b}"))
    report("real", "real.duplicates", near, fail=False, ok=f"no close pairs among {len(files)} photos (dHash, <= 8 bits)")

    path = os.path.join(HERE, "prompts.jsonl")
    if not os.path.exists(path):
        return report("real", "real.shows_source", [], skip="no prompts.jsonl yet")
    doubt = [(p["file"], f"{p.get('source')}: {p.get('shows', '')[:100]}") for p in map(json.loads, open(path))
             if not p.get("subject_visible") or not p.get("is_photo", True)]
    report("real", "real.shows_source", doubt, fail=False, ok="the VLM finds the source in every photo")


# ---------------------------------------------------------------- steps 1-2: prompts

def check_prompts():
    path = os.path.join(HERE, "prompts.jsonl")
    if not os.path.exists(path):
        return report("prompts", "prompts.no_names", [], skip="no prompts.jsonl yet")
    rows = photos()
    # the people the set is about (their Commons categories). Not the photographers: "The White House" or
    # "Bryan Berlin" would match landmarks and cities.
    names = {r["source"] for r in rows if r["category"] in PERSON_CATEGORIES}
    import collect_real
    for cat in PERSON_CATEGORIES:
        names |= {s if isinstance(s, str) else s[0] for s in collect_real.CATEGORIES[cat][2]}
    patterns = []
    for n in names:
        words = [w for w in re.findall(r"[\w'-]+", n) if len(w) > 3]
        if len(words) >= 2:            # the full name, or the surname alone (written as a name, capitalised)
            patterns.append((n, re.compile(rf"\b({re.escape(n)}|{re.escape(words[-1])})\b")))
    texts = [(p["file"], k, p.get(k) or "") for p in map(json.loads, open(path)) for k in ("caption", "edit")]
    texts += [("D-" + e["id"], "prompt", e["prompt"]) for e in csv.DictReader(open(os.path.join(HERE, "events.csv")))]
    hits = [(i, f"{k} names {n}") for i, k, t in texts for n, rx in patterns if rx.search(t)]
    report("prompts", "prompts.no_names", hits, ok=f"none of {len(patterns)} names in {len(texts)} prompts")


# ---------------------------------------------------------------- step 3: generate

def faces_in(img, cascade, region=None):
    import cv2
    g = cv2.cvtColor(np.asarray(img), cv2.COLOR_RGB2GRAY)
    side = min(g.shape)
    found = cascade.detectMultiScale(g, scaleFactor=1.1, minNeighbors=6, minSize=(side // 20, side // 20))
    if region is not None:                      # only faces the edit touched
        found = [f for f in found if region[f[1]:f[1] + f[3], f[0]:f[0] + f[2]].mean() > 0.2]
    return len(found)


def check_generate():
    from generate import edit_inputs, expected_ids, black_blocks, marks, size_for
    want = expected_ids()
    have = {f[:-4] for m in "ACD" if os.path.isdir(os.path.join(HERE, "fake", m))
            for f in os.listdir(os.path.join(HERE, "fake", m)) if f.endswith(".png")}
    report("generate", "generate.complete", [(i, "missing") for i in want if i not in have]
           + [(i, "not expected (skip.txt?)") for i in sorted(have - set(want))], ok=f"all {len(want)} fakes made")

    prompts = {p["file"]: p for p in map(json.loads, open(os.path.join(HERE, "prompts.jsonl")))}
    events = {e["id"]: e for e in csv.DictReader(open(os.path.join(HERE, "events.csv")))}
    try:
        import cv2
        cascade = cv2.CascadeClassifier(cv2.data.haarcascades + "haarcascade_frontalface_default.xml")
    except ImportError:
        cascade = None
    broken, aspect, black, unmarked, faces, diffs, small, large = [], [], [], [], [], [], [], []
    for cid in sorted(have & set(want)):
        m, path = cid[0], os.path.join(HERE, "fake", cid[0], f"{cid}.png")
        try:
            img = Image.open(path).convert("RGB")
        except OSError as e:
            broken.append((cid, f"doesn't open: {e}"))
            continue
        mp = img.width * img.height / 1e6
        if not 0.8 <= mp <= 1.7 or np.asarray(img.convert("L")).std() < 8:
            broken.append((cid, f"{img.width}x{img.height}, {mp:.2f} MP, grey std {np.asarray(img.convert('L')).std():.1f}"))
        if m == "D":
            W, H = map(int, events[cid[2:]]["size"].split("x"))
        else:
            p = prompts[f"real/{cid[2:].replace('-', '/', 1)}.jpg"]
            W, H = size_for(*ImageOps.exif_transpose(Image.open(os.path.join(HERE, p["file"]))).size)
        if abs(img.width / img.height - W / H) > 0.03 * W / H:
            aspect.append((cid, f"{img.width}x{img.height}, asked for {W}x{H}"))
        ref = region = None
        if m == "C":
            ref, mask = edit_inputs(p)
            diff = ImageChops.difference(img.resize(ref.size), ref).convert("L").filter(ImageFilter.GaussianBlur(2))
            region = np.asarray(diff) > 25
            share = region.mean()
            diffs.append(share)
            if share < 0.003:
                small.append((cid, f"{share:.2%} of the frame changed"))
            elif share > 0.5:
                large.append((cid, f"{share:.2%} of the frame changed"))
        if (n := black_blocks(img, ref)) > 20:
            black.append((cid, f"{n} black 12x12 windows"))
        if m != "C":
            mk = marks(open(os.path.join(HERE, "fake", "raw", f"{cid}.png"), "rb").read())
            if not (mk["c2pa"] and mk["iptc_ai"]):
                unmarked.append((cid, f"raw file: {mk}"))
        if cascade is not None and (n := faces_in(img, cascade, region)):
            faces.append((cid, f"{n} face(s)" + (" in the edited region" if m == "C" else "")))
    report("generate", "generate.opens", broken, ok="every fake opens, 0.8-1.7 MP, not one colour")
    report("generate", "generate.aspect", aspect, ok="every fake within 3% of the aspect ratio asked for")
    report("generate", "generate.black_blocks", black, ok="no solid black rectangles")
    report("generate", "generate.raw_marks", unmarked, fail=False, ok="every A and D raw file has C2PA and the IPTC AI term")
    if cascade is None:
        report("generate", "generate.faces", [], skip="pip install \"opencv-python-headless<5\"")
    else:
        report("generate", "generate.faces", faces, fail=False, ok="no faces found")
    report("generate", "edit.changed", small + large,
           ok=f"every edit changed 0.3-50% of the frame (median {np.median(diffs):.1%})" if diffs else "")
    report("generate", "generate.subject", [], skip="is the subject there (A)? set by hand in review, with real_entity")


# ---------------------------------------------------------------- step 6: platform

def jpeg_quality(im):
    """IJG quality from the luminance quantisation table."""
    std = np.array([16, 11, 10, 16, 24, 40, 51, 61, 12, 12, 14, 19, 26, 58, 60, 55, 14, 13, 16, 24, 40, 57, 69, 56,
                    14, 17, 22, 29, 51, 87, 80, 62, 18, 22, 37, 56, 68, 109, 103, 77, 24, 35, 55, 64, 81, 104, 113, 92,
                    49, 64, 78, 87, 103, 121, 120, 101, 72, 92, 95, 98, 112, 100, 103, 99])
    t = np.array(im.quantization[0], dtype=float)
    s = np.median(t / std) * 100
    return round((200 - s) / 2 if s <= 100 else 5000 / s)


def check_platform():
    path = os.path.join(HERE, "platform", "index.csv")
    if not os.path.exists(path):
        return report("platform", "platform.complete", [], skip="no platform/ yet: python make_platform.py")
    rows = list(csv.DictReader(open(path)))
    ids = {r["id"] for r in rows}
    want = {"R-" + r["file"][5:-4].replace("/", "-") for r in photos()}
    want |= {f[:-4] for m in "ACD" if os.path.isdir(os.path.join(HERE, "fake", m)) for f in os.listdir(os.path.join(HERE, "fake", m))}
    missing = [(i, "no copies") for i in sorted(want - ids)] + [(i, "copies of an image no longer in the set") for i in sorted(ids - want)]
    missing += [(i, "not all three versions") for i in sorted(ids) if sum(r["id"] == i for r in rows) != 3]
    shapes = {s for a in make_platform.SHAPES for s in ((1024, round(1024 / a)), (round(1024 / a), 1024))}
    sizes, meta, quality = [], [], []
    for r in rows:
        f = os.path.join(HERE, r["file"])
        if not os.path.exists(f):
            missing.append((r["id"], f"{r['file']} missing"))
            continue
        raw = open(f, "rb").read()
        if hashlib.sha256(raw).hexdigest() != r["sha256"]:
            missing.append((r["id"], f"{r['file']} changed since make_platform.py"))
        im = Image.open(io.BytesIO(raw))
        want_size = (828, 1792) if r["version"] == "screenshot" else None
        if (want_size and im.size != want_size) or (not want_size and im.size not in shapes):
            sizes.append((r["id"], f"{r['version']} is {im.width}x{im.height}"))
        if len(im.getexif()) or "icc_profile" in im.info or b"c2pa" in raw or b"<x:xmpmeta" in raw:
            meta.append((r["id"], f"{r['version']} carries metadata"))
        if im.format == "JPEG" and abs(jpeg_quality(im) - (95 if r["version"] == "original" else 70)) > 2:
            quality.append((r["id"], f"{r['version']} looks like q{jpeg_quality(im)}"))
    n = len(ids)
    report("platform", "platform.complete", missing, ok=f"{n} images x 3 versions, every hash matches")
    report("platform", "platform.size", sizes, ok="long side 1024 in a standard shape; screenshots 828x1792")
    report("platform", "platform.metadata", meta, ok="no EXIF, ICC, XMP or C2PA in any copy")
    report("platform", "platform.jpeg_quality", quality, ok="original q95, social q70")
    labels = {}
    for r in rows:
        if r["version"] == "original":
            labels.setdefault((r["category"], r["label"]), 0)
            labels[(r["category"], r["label"])] += 1
    unchecked = [(r["id"], "not in fake_labels.csv") for r in rows if r["version"] == "original" and r["labels_checked"] == "False"]
    report("platform", "labels.reviewed", unchecked, ok="every fake's real_entity and fiction set in review (fake_labels.csv)")
    results.append(("platform", "balance", "INFO", "real / fake per category: " + ", ".join(
        f"{c} {labels.get((c, 'real'), 0)}/{labels.get((c, 'fake'), 0)}" for c in sorted({c for c, _ in labels}))
        + f"; fiction among fakes: {sum(r['fiction'] == 'True' for r in rows if r['version'] == 'original' and r['label'] == 'fake')}", []))


# ----------------------------------------------------------------

STEPS = {"real": check_real, "prompts": check_prompts, "generate": check_generate, "platform": check_platform}


def main():
    steps = sys.argv[1:] or list(STEPS)
    for s in steps:
        print("checking", s, flush=True)
        STEPS[s]()
    lines = ["# QA report", "", f"Steps: {', '.join(steps)}. Written by `qa.py`; overrides in `qa_overrides.txt`.", "",
             "| Step | Check | Result | Summary |", "|---|---|---|---|"]
    lines += [f"| {s} | `{c}` | {st} | {summ} |" for s, c, st, summ, _ in results]
    for s, c, st, summ, hits in results:
        if hits:
            lines += ["", f"## {c}: {st}", ""] + [f"- `{i}` {d}" for i, d in hits]
    open(os.path.join(HERE, "qa_report.md"), "w").write("\n".join(lines) + "\n")
    for s, c, st, summ, _ in results:
        print(f"{st:6} {c:24} {summ}")
    sys.exit(1 if any(r[2] == "FAIL" for r in results) else 0)


if __name__ == "__main__":
    main()
