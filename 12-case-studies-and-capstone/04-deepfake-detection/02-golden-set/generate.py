"""Step 3: generate the fakes with OpenAI's GPT Image 2.5, through the Batch API (half price, back within 24 h).

usage:
  python generate.py build [--limit N]   write the batch files from prompts.jsonl and events.csv
  python generate.py sync ID [ID ...]    run a few requests now at full price, e.g. A-objects-007 C-places-008
  python generate.py submit              upload the batch files and start the batches
  python generate.py status              how far the batches are
  python generate.py fetch               download the results
  NO_MASK=1 python generate.py sync ...  the edit without a mask (paste_back still keeps it local), for edits
                                         whose masked region keeps coming back black
  python generate.py reject ID [ID ...]  move these fakes to fake/rejected/ (record why in rejected_fakes.txt),
                                         so the next build or sync makes them again

Three methods (see README):
  A  caption to image   prompts.jsonl caption -> /v1/images/generations, at the real photo's aspect ratio
  C  local edit         the real photo + a mask over edit_box + the edit instruction -> /v1/images/edits;
                        the model redraws the whole frame and doesn't keep to the mask, so the regions
                        that clearly changed (plus the box) are pasted back onto the photo; the rest stays real
  D  invented event     events.csv prompt -> /v1/images/generations

Every API answer is saved byte for byte in fake/raw/ (for the provenance check), the image used for
evaluation in fake/<method>/, and one row per request in fake/log.csv: tokens, cost, C2PA and IPTC marks,
or the error. build only asks for fakes that aren't in fake/<method>/ yet. Photos or fake ids listed in skip.txt are left out.
Needs OPENAI_API_KEY in the environment, .env.local or .env, and Pillow + numpy.
"""
import base64, csv, io, json, math, os, sys, time, urllib.error, urllib.request, uuid
from PIL import Image, ImageChops, ImageFilter, ImageOps
from prompts import HERE, NO_FAKES, api_key

MODEL = "gpt-image-2.5-sunburst-2026-09-08"   # a pinned snapshot, so the set can be rebuilt
QUALITY = "medium"
API = "https://api.openai.com/v1"
FAKE = os.path.join(HERE, "fake")
BATCHES = os.path.join(FAKE, "batches")
PIXELS = 1024 * 1024                          # about 1 MP for every fake, whatever the photo's size
PER_FILE = 40                                 # edit lines carry a PNG each; keeps a file well under 200 MB
# USD per 1M tokens, from the OpenAI pricing page (2026-11-20). Batch is half.
PRICE = {"image_out": 30.0, "image_in": 8.0, "text_in": 5.0}


def size_for(w, h):
    """WIDTHxHEIGHT near 1 MP at the photo's aspect ratio: both divisible by 16, ratio within 1:3 to 3:1."""
    r = min(max(w / h, 1 / 3), 3)
    W = round(math.sqrt(PIXELS * r) / 16) * 16
    H = round(math.sqrt(PIXELS / r) / 16) * 16
    return W, H


def data_url(im, fmt="PNG"):
    buf = io.BytesIO()
    im.save(buf, fmt)
    return f"data:image/{fmt.lower()};base64," + base64.b64encode(buf.getvalue()).decode()


def edit_inputs(p):
    """The photo at the generation size, and the mask: the photo itself, transparent where the edit goes.
    A black mask (round 1 and 2) came back with the masked region still solid black in 16 of 112 edits: the model
    sometimes keeps the mask's colours there. With the photo as the mask, that failure returns the photo instead."""
    photo = ImageOps.exif_transpose(Image.open(os.path.join(HERE, p["file"]))).convert("RGB")
    W, H = size_for(*photo.size)
    photo = photo.resize((W, H), Image.LANCZOS)
    x0, y0, x1, y1 = [v / 1000 for v in p["edit_box"]]
    mask = photo.convert("RGBA")
    alpha = Image.new("L", (W, H), 255)
    alpha.paste(0, (int(x0 * W), int(y0 * H), int(x1 * W), int(y1 * H)))
    mask.putalpha(alpha)
    return photo, mask


def selected(limit=None):
    """The reviewed prompts and events to make fakes from, and the skipped ids. skip.txt lists photos (both their
    fakes are left out) or single fake ids, one per line, then the reason."""
    path = os.path.join(HERE, "skip.txt")
    skip = {l.split()[0] for l in open(path) if l.strip() and not l.startswith("#")} if os.path.exists(path) else set()
    prompts = [json.loads(l) for l in open(os.path.join(HERE, "prompts.jsonl"))]
    prompts = [p for p in prompts if p["category"] not in NO_FAKES and p["file"] not in skip
               and p.get("caption") and p.get("edit") and len(p.get("edit_box") or []) == 4]
    events = list(csv.DictReader(open(os.path.join(HERE, "events.csv"))))
    if limit:
        prompts, events = prompts[:limit], events[:limit]
    return prompts, events, skip


def expected_ids():
    """Every fake the set should have."""
    prompts, events, skip = selected()
    ids = [f"{m}-{p['file'][5:-4].replace('/', '-')}" for p in prompts for m in "AC"] + [f"D-{e['id']}" for e in events]
    return [i for i in ids if i not in skip]


def requests_to_make(limit=None):
    """(custom_id, endpoint, body) for every fake, from the reviewed prompts."""
    prompts, events, skip = selected(limit)
    out = []
    for p in prompts:
        name = p["file"][5:-4].replace("/", "-")                     # real/places/008.jpg -> places-008
        W, H = size_for(*ImageOps.exif_transpose(Image.open(os.path.join(HERE, p["file"]))).size)
        common = {"model": MODEL, "quality": QUALITY, "n": 1, "size": f"{W}x{H}"}
        out.append((f"A-{name}", "/v1/images/generations", {**common, "prompt": p["caption"]}))
        photo, mask = edit_inputs(p)
        out.append((f"C-{name}", "/v1/images/edits", {**common, "prompt": p["edit"],
                    "images": [{"image_url": data_url(photo)}],
                    **({} if os.environ.get("NO_MASK") else {"mask": {"image_url": data_url(mask)}})}))
    for e in events:
        out.append((f"D-{e['id']}", "/v1/images/generations",
                    {"model": MODEL, "quality": QUALITY, "n": 1, "size": e["size"], "prompt": e["prompt"]}))
    return [r for r in out if r[0] not in skip]


def call(method, path, body=None, raw=None, ctype="application/json"):
    data = raw if raw is not None else (json.dumps(body).encode() if body is not None else None)
    req = urllib.request.Request(API + path, data, method=method,
                                 headers={"Authorization": f"Bearer {api_key('OPENAI_API_KEY')}", "Content-Type": ctype})
    for attempt in range(5):
        try:
            with urllib.request.urlopen(req, timeout=600) as r:
                return r.read()
        except urllib.error.HTTPError as e:
            text = e.read()
            no_credit = b"credit_balance_exhausted" in text or b"insufficient_quota" in text
            if e.code in (429, 500, 502, 503) and attempt < 4 and not no_credit:
                time.sleep(20 * (attempt + 1))
                continue
            try:
                detail = json.loads(text).get("error") or {}
            except ValueError:
                detail = {"message": text[:300].decode(errors="replace")}
            return json.dumps({"error": {"status": e.code, **detail}}).encode()


def marks(raw):
    """Provenance marks in the file itself: a C2PA manifest (JUMBF box) and the IPTC 'made by AI' term."""
    return {"c2pa": b"c2pa" in raw or b"jumb" in raw, "iptc_ai": b"trainedAlgorithmicMedia" in raw}


def black_blocks(img, ref=None):
    """Solid black rectangles the model sometimes paints over part of the frame (seen in 12 of the first 178).
    Counts 12x12 windows at 256x256 that are all black, and (given the photo) weren't already dark in it."""
    import numpy as np
    from numpy.lib.stride_tricks import sliding_window_view
    small = lambda im: np.asarray(im.convert("L").resize((256, 256)))
    black = small(img) < 4
    if ref is not None:
        black &= small(ref) >= 40          # not a shadow the model deepened
    return int(sliding_window_view(black, (12, 12)).all(axis=(2, 3)).sum())


def paste_back(img, custom_id):
    """Keep the real photo wherever the model didn't really change it.

    The model ignores the mask: in the first test most of the change (smoke rising above the tower)
    fell outside the box, so pasting back the box alone left a hard-edged patch. Instead, take every
    region where the output differs clearly from the photo, plus the box, grown and feathered.
    Everywhere else the photo's own pixels stay (the model redraws them, with small differences)."""
    p = next(json.loads(l) for l in open(os.path.join(HERE, "prompts.jsonl"))
             if json.loads(l)["file"] == f"real/{custom_id[2:].replace('-', '/', 1)}.jpg")
    photo, mask = edit_inputs(p)
    img = img.resize(photo.size, Image.LANCZOS)
    r = max(photo.size) // 100                                  # about 12 px at 1 MP
    diff = ImageChops.difference(img, photo).convert("L").filter(ImageFilter.GaussianBlur(2))
    changed = diff.point(lambda v: 255 if v > 25 else 0)
    changed = changed.filter(ImageFilter.MinFilter(3)).filter(ImageFilter.MaxFilter(2 * r + 1))  # drop specks, grow
    keep = ImageChops.lighter(changed, ImageOps.invert(mask.getchannel("A")))
    return Image.composite(img, photo, keep.filter(ImageFilter.GaussianBlur(r))), photo


def save(custom_id, body, batch):
    """Store one answer: raw bytes, the evaluation image, a log row."""
    method = custom_id[0]
    row = {"custom_id": custom_id, "method": method, "model": MODEL, "batch": batch}
    if "error" in body or not body.get("data"):
        err = body.get("error") or {}
        row["error"] = f"{err.get('code') or err.get('status')}: {err.get('message', '')[:200]}"
    else:
        raw = base64.b64decode(body["data"][0]["b64_json"])
        os.makedirs(os.path.join(FAKE, "raw"), exist_ok=True)
        ext = body.get("output_format", "png")
        with open(os.path.join(FAKE, "raw", f"{custom_id}.{ext}"), "wb") as f:
            f.write(raw)
        img = Image.open(io.BytesIO(raw)).convert("RGB")
        ref = None
        if method == "C":
            img, ref = paste_back(img, custom_id)
        os.makedirs(os.path.join(FAKE, method), exist_ok=True)
        img.save(os.path.join(FAKE, method, f"{custom_id}.png"))
        u = body.get("usage") or {}
        ind, outd = u.get("input_tokens_details") or {}, u.get("output_tokens_details") or {}
        cost = ((outd.get("image_tokens", u.get("output_tokens", 0)) * PRICE["image_out"]
                 + ind.get("image_tokens", 0) * PRICE["image_in"]
                 + ind.get("text_tokens", 0) * PRICE["text_in"]) / 1e6) * (0.5 if batch != "sync" else 1)
        row.update(size=f"{img.width}x{img.height}", input_tokens=u.get("input_tokens"),
                   output_tokens=u.get("output_tokens"), cost_usd=round(cost, 4), **marks(raw),
                   black_blocks=black_blocks(img, ref))
    path = os.path.join(FAKE, "log.csv")
    cols = ["custom_id", "method", "model", "batch", "size", "input_tokens", "output_tokens", "cost_usd",
            "c2pa", "iptc_ai", "black_blocks", "error"]
    os.makedirs(FAKE, exist_ok=True)
    new = not os.path.exists(path)
    with open(path, "a", newline="") as f:
        w = csv.DictWriter(f, cols, extrasaction="ignore")
        if new:
            w.writeheader()
        w.writerow(row)
    print(custom_id, row.get("error") or f"{row['size']}  ${row['cost_usd']}  c2pa={row['c2pa']} iptc={row['iptc_ai']}"
          + ("  <-- black blocks" if row.get("black_blocks", 0) > 20 else ""))


def build(limit=None):
    os.makedirs(BATCHES, exist_ok=True)
    have = lambda cid: os.path.exists(os.path.join(FAKE, cid[0], f"{cid}.png"))
    reqs = [r for r in requests_to_make(limit) if not have(r[0])]          # only what's missing or rejected
    state_path = os.path.join(BATCHES, "state.json")
    state = json.load(open(state_path)) if os.path.exists(state_path) else {}
    rounds = [int(k.split("-")[0][1:]) for k in state if k.startswith("r")]
    tag = f"r{max(rounds + [1]) + 1}-" if state else ""                    # a new name, so submit sends it
    files = {"generations": [r for r in reqs if r[1].endswith("generations")],
             "edits": [r for r in reqs if r[1].endswith("edits")]}
    for kind, rs in files.items():
        for i in range(0, len(rs), PER_FILE if kind == "edits" else 50_000):
            path = os.path.join(BATCHES, f"{tag}{kind}-{i // PER_FILE if kind == 'edits' else 0}.jsonl")
            with open(path, "w") as f:
                for cid, url, body in rs[i:i + (PER_FILE if kind == "edits" else 50_000)]:
                    f.write(json.dumps({"custom_id": cid, "method": "POST", "url": url, "body": body}) + "\n")
            print(f"{os.path.relpath(path, HERE)}: {len(rs[i:i + (PER_FILE if kind == 'edits' else 50_000)])} requests, "
                  f"{os.path.getsize(path) / 1e6:.1f} MB")
    a, c, d = (sum(r[0][0] == m for r in reqs) for m in "ACD")
    print(f"A {a}, C {c}, D {d}: {len(reqs)} images, about ${len(reqs) * 0.013 / 2 + c * 0.01 / 2:.2f} at batch prices")


def reject(ids):
    """Move rejected fakes aside (never delete: the review keeps them), so build makes them again.
    Takes ids, not rejected_fakes.txt: that file is the history, and lists fakes already made again."""
    out = os.path.join(FAKE, "rejected")
    os.makedirs(out, exist_ok=True)
    for cid in ids:
        src = os.path.join(FAKE, cid[0], f"{cid}.png")
        if os.path.exists(src):
            n = sum(f.startswith(cid + ".v") for f in os.listdir(out)) + 1
            os.rename(src, os.path.join(out, f"{cid}.v{n}.png"))
            print("moved", cid)


def sync(ids):
    reqs = {r[0]: r for r in requests_to_make()}
    for cid in ids:
        if cid not in reqs:
            print(cid, "not found; ids look like A-places-008, C-places-008, D-d09")
            continue
        _, url, body = reqs[cid]
        save(cid, json.loads(call("POST", url[3:], body)), "sync")


def submit():
    state_path = os.path.join(BATCHES, "state.json")
    state = json.load(open(state_path)) if os.path.exists(state_path) else {}
    for name in sorted(os.listdir(BATCHES)):
        if not name.endswith(".jsonl") or name in state:
            continue
        boundary = uuid.uuid4().hex
        body = (f"--{boundary}\r\nContent-Disposition: form-data; name=\"purpose\"\r\n\r\nbatch\r\n"
                f"--{boundary}\r\nContent-Disposition: form-data; name=\"file\"; filename=\"{name}\"\r\n"
                f"Content-Type: application/jsonl\r\n\r\n").encode() + open(os.path.join(BATCHES, name), "rb").read() \
            + f"\r\n--{boundary}--\r\n".encode()
        f = json.loads(call("POST", "/files", raw=body, ctype=f"multipart/form-data; boundary={boundary}"))
        if "error" in f:
            sys.exit(f"upload of {name} failed: {f['error']}")
        endpoint = "/v1/images/edits" if "edits" in name else "/v1/images/generations"
        b = json.loads(call("POST", "/batches", {"input_file_id": f["id"], "endpoint": endpoint, "completion_window": "24h"}))
        if "error" in b:
            sys.exit(f"batch for {name} failed: {b['error']}")
        state[name] = {"batch": b["id"], "file": f["id"]}
        json.dump(state, open(state_path, "w"), indent=1)
        print(name, "->", b["id"])


def status(fetch_done=False):
    state_path = os.path.join(BATCHES, "state.json")
    state = json.load(open(state_path))
    for name, s in state.items():
        b = json.loads(call("GET", f"/batches/{s['batch']}"))
        print(name, b.get("status"), b.get("request_counts"))
        if fetch_done and b.get("status") == "completed" and not s.get("fetched"):
            for key in ("output_file_id", "error_file_id"):
                if b.get(key):
                    for line in call("GET", f"/files/{b[key]}/content").decode().splitlines():
                        r = json.loads(line)
                        resp = r.get("response") or {}
                        save(r["custom_id"], resp.get("body") or {"error": r.get("error") or {"message": "no body"}}, s["batch"])
            s["fetched"] = True
            json.dump(state, open(state_path, "w"), indent=1)


if __name__ == "__main__":
    cmd, args = (sys.argv[1], sys.argv[2:]) if len(sys.argv) > 1 else ("", [])
    if cmd == "build":
        build(int(args[1]) if args[:1] == ["--limit"] else None)
    elif cmd == "sync":
        sync(args)
    elif cmd == "submit":
        submit()
    elif cmd == "status":
        status()
    elif cmd == "fetch":
        status(fetch_done=True)
    elif cmd == "reject":
        reject(args)
    else:
        sys.exit(__doc__)
