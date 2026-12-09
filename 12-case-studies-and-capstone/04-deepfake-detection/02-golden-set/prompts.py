"""Steps 1 and 2: one VLM call per real photo checks it against its source and writes the prompts.

usage: python prompts.py [FILE ...]          e.g. real/places/000.jpg; no files = every photo not done yet
       python prompts.py --edits FILE ...  rewrite only the edit and edit_box of these photos (the old ones are
                                           kept as edit_v1 / edit_box_v1), each with an assigned edit type

For every photo: does the frame show what the source category says (step 1)?
For photos that get paired fakes, also (step 2):
  caption         method A: a description to draw a new image from; no names of people
  edit            method C: one local change that would make the photo show something that didn't happen
  edit_box        where the change goes, as [x0, y0, x1, y1] on a 0-1000 grid; becomes the edit mask

Writes prompts.jsonl, one line per photo, and appends as it goes, so a stopped run resumes.
Runs on Groq's free tier (8,000 tokens a minute, about 4 photos a minute). Needs GROQ_API_KEY in
the repo's .env or the environment, and Pillow.
"""
import base64, csv, io, json, os, re, sys, time, urllib.error, urllib.request
from PIL import Image, ImageOps

HERE = os.path.dirname(os.path.abspath(__file__))
ROOT = os.path.abspath(os.path.join(HERE, "..", "..", ".."))
MODEL = "qwen/qwen3.8-27b"
OUT = os.path.join(HERE, "prompts.jsonl")
NO_FAKES = {"people", "politicians", "private"}     # no deepfakes of real people: check only
PERSON_SOURCES = {"people", "politicians"}           # a VLM shouldn't identify faces: ask what the photo shows instead


def api_key(name="GROQ_API_KEY"):
    """A key from the environment, else from the repo's .env.local or .env (both gitignored)."""
    if os.environ.get(name):
        return os.environ[name]
    for env in (".env.local", ".env"):
        path = os.path.join(ROOT, env)
        found = os.path.exists(path) and re.search(rf'^\s*(?:export\s+)?{name}\s*=\s*["\']?([^"\'\s]+)', open(path).read(), re.M)
        if found:
            return found.group(1)
    sys.exit(f"{name} not found in the environment, .env.local or .env")


CHECK = """This photo was filed on Wikimedia Commons under the category "{source}" (Commons title: "{title}").
Return JSON only. Keys:
"shows": one short sentence: what the photo actually shows.
"subject_visible": {visible_q} true/false
"is_photo": is this a single photograph taken with a camera? true/false"""

VISIBLE_Q = {
    "person": "is a real person, in the flesh, the clear main subject (not a mural, poster, shirt, sign or toy)?",
    "default": 'is "{source}" itself (or a clear instance of it) actually visible in the frame, not just mentioned or nearby?',
}

PAIRED = """
"caption": 60-120 words for an image generator to recreate this photo: subject, setting, composition and camera
  angle, lighting, colours, lens and depth of field, time of day, and that it is a photograph. Name famous places,
  objects, brands and events. Never name people: describe them by appearance only.
"edit": one local change, in one sentence, that would make this photo show something that did not happen, the way a
  misleading "news" image would: e.g. smoke or flames on a building, flood water in a street, a cracked or damaged
  object, a closure sign, police tape, a banner, snow in summer. It must be confined to one region of the image.
  Never add or change a person's face or identity, nothing sexual, no injured people or gore.
"edit_box": [x0, y0, x1, y1], the region the edit changes, on a 0-1000 grid of the image (x right, y down).
  Between 5% and 40% of the image area."""


# Version 1 of the edit prompt above collapsed at temperature 0: two thirds of the edits were a red CLOSED sign or a
# big orange fire, and review rejected most of them as obvious. So --edits assigns each photo one type, in turn.
EDIT_TYPES = [
    ("remove", "remove one object that is clearly there (a car, a sign, a statue, a boat, a lamp post, a tent) "
               "and fill the gap with what would be behind it"),
    ("text", "change the words on a sign, screen, banner or board that is already in the photo, so it says something "
             "different and plausible for the place (a different name, date, price, slogan or notice)"),
    ("vehicle", "add one parked vehicle that changes the story: a police car, an ambulance, a military truck, a "
                "tow truck or a news van, at the right size for its distance from the camera"),
    ("cordon", "add a police cordon: tape, metal crowd barriers or traffic cones closing off part of the scene"),
    ("water", "add flood water or a large burst-pipe puddle covering part of the ground, with matching reflections"),
    ("damage", "add subtle damage: a broken window, a fallen branch, missing roof tiles, a dented panel, a toppled "
               "bin or fallen scaffolding"),
    ("crowd", "add a flag, a placard or a banner held up or hung where people already are, without changing any face"),
    ("conditions", "change the conditions in one part of the scene: snow or ash on the ground, a fallen tree, mud "
                   "or rubble washed across a path"),
]
CRISIS_TYPE = ("fire", "add a small, contained fire or a thin column of smoke at a believable spot, at the scale and "
                       "lighting of the scene, the way it looks in an amateur photo rather than a film")

EDIT_V2 = """Return JSON only. Keys:
"edit": one sentence for an image editor: a single local change to this photo of type "{kind}": {how}.
  It should be the kind of change someone would make to pass this off as a real news photo of something that
  didn't happen: plausible for this exact scene, matched to its perspective, scale, light and camera quality, and
  easy to miss at first glance. No "closed", "danger" or "no entry" signs. No fire, flames or smoke unless the
  type above asks for it. Never add or change a person's face or identity, nothing sexual, no injured people.
  If this type truly cannot work in this photo, use another type from: {others}.
"edit_type": the type you used.
"edit_box": [x0, y0, x1, y1], the region the edit changes, on a 0-1000 grid of the image (x right, y down),
  between 5% and 40% of the image area; it must cover everything the edit touches."""


def ask_edit(key, path, n):
    """A new edit of type number n (in turn) for a photo that already has a line in prompts.jsonl."""
    types = EDIT_TYPES + ([CRISIS_TYPE] if path.split("/")[1] == "crisis" else [])
    kind, how = types[n % len(types)]
    text = EDIT_V2.format(kind=kind, how=how, others=", ".join(t[0] for t in types if t[0] != kind))
    return chat(key, path, text, 250, (1024, 1024))


def chat(key, path, text, max_tokens, thumb):
    im = ImageOps.exif_transpose(Image.open(os.path.join(HERE, path))).convert("RGB")
    im.thumbnail(thumb)
    buf = io.BytesIO()
    im.save(buf, "JPEG", quality=88)
    body = {"model": MODEL, "temperature": 0, "max_tokens": max_tokens,
            "response_format": {"type": "json_object"},
            "messages": [{"role": "user", "content": [
                {"type": "text", "text": text},
                {"type": "image_url", "image_url": {"url": "data:image/jpeg;base64," + base64.b64encode(buf.getvalue()).decode()}}]}]}
    req = urllib.request.Request("https://api.groq.com/openai/v1/chat/completions", json.dumps(body).encode(),
                                 {"Authorization": f"Bearer {key}", "Content-Type": "application/json",
                                  "User-Agent": "ai-engineer-notebooks golden-set"})
    for attempt in range(8):
        try:
            with urllib.request.urlopen(req, timeout=120) as r:
                resp = json.load(r)
            break
        except urllib.error.HTTPError as e:
            if e.code not in (429, 500, 502, 503, 504) or attempt == 7:
                raise
            wait = e.headers.get("retry-after") or ""
            time.sleep(float(wait) + 1 if re.fullmatch(r"[0-9.]+", wait) else 15 * (attempt + 1))
    out = json.loads(resp["choices"][0]["message"]["content"])
    out["tokens"] = resp["usage"]["total_tokens"]
    return out


def ask(key, path, row):
    paired = row["category"] not in NO_FAKES
    q = VISIBLE_Q["person" if row["category"] in PERSON_SOURCES else "default"].format(source=row["source"])
    text = CHECK.format(source=row["source"], title=row["title"][5:], visible_q=q) + (PAIRED if paired else "")
    out = chat(key, path, text, 600 if paired else 150, (1024, 1024) if paired else (512, 512))
    out.update(file=path, category=row["category"], source=row["source"], paired=paired, model=MODEL,
               tokens=out["tokens"])
    return out


def edits(files):
    lines = [json.loads(l) for l in open(OUT)]
    key = api_key()
    for n, f in enumerate(files):
        p = next(p for p in lines if p["file"] == f)
        try:
            new = ask_edit(key, f, n)
        except (json.JSONDecodeError, KeyError) as e:
            print(f"{n + 1}/{len(files)} {f}: bad answer ({e}); rerun to retry")
            continue
        if "edit_v1" not in p:
            p["edit_v1"], p["edit_box_v1"] = p.get("edit"), p.get("edit_box")
        p.update(edit=new.get("edit"), edit_type=new.get("edit_type"), edit_box=new.get("edit_box"), edit_version=2)
        with open(OUT, "w") as fh:                   # rewrite after every photo, so a stopped run keeps its work
            fh.writelines(json.dumps(x, ensure_ascii=False) + "\n" for x in lines)
        print(f"{n + 1}/{len(files)} {f} [{new.get('edit_type')}] {new.get('edit')}", flush=True)


def main():
    if sys.argv[1:2] == ["--edits"]:
        return edits(sys.argv[2:])
    rows = {r["file"]: r for r in csv.DictReader(open(os.path.join(HERE, "manifest.csv")))}
    done = {json.loads(l)["file"] for l in open(OUT)} if os.path.exists(OUT) else set()
    todo = sys.argv[1:] or [f for f in rows if f not in done]
    if sys.argv[1:] and os.path.exists(OUT):        # redo the named files: drop their old lines
        keep = [l for l in open(OUT) if json.loads(l)["file"] not in todo]
        open(OUT, "w").writelines(keep)
    key = api_key()
    for i, f in enumerate(todo, 1):
        try:
            out = ask(key, f, rows[f])
        except (json.JSONDecodeError, KeyError) as e:
            print(f"{i}/{len(todo)} {f}: bad answer ({e}); rerun with this file to retry")
            continue
        with open(OUT, "a") as fh:
            fh.write(json.dumps(out, ensure_ascii=False) + "\n")
        flag = "" if out.get("subject_visible") and out.get("is_photo", True) else "   <-- check"
        print(f"{i}/{len(todo)} {f}: {out.get('shows', '')[:90]}{flag}", flush=True)


if __name__ == "__main__":
    main()
