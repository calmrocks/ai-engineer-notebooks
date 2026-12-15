"""Part 03, scoring: run every model on the frozen golden set and keep the raw answers.

usage: python score.py detectors [--limit N]     three off-the-shelf detectors, on this machine's CPU
       python score.py vlm [--limit N] [--originals] [--wait]
                                                 the VLM on Groq: originals first, then social, then screenshots.
                                                 The free tier's 200,000 tokens a day are about 100 images: --wait
                                                 sleeps until the limit frees up instead of stopping
       python score.py provenance                read the AI marks in the original files and in the copies

The models, prompt and thresholds are the walkthrough's (01-walkthrough.ipynb), unchanged: tuning them on the golden
set would spend it. Answers go to scores_detectors.csv, scores_vlm.jsonl and scores_provenance.csv as they arrive,
keyed by the copy's SHA-256, so a stopped run resumes and no call is paid twice. Then: python report.py

Needs torch, torchvision, transformers, onnxruntime, huggingface_hub, Pillow, numpy.
"""
import base64, csv, hashlib, io, json, os, re, sys, time, urllib.error, urllib.request
import numpy as np
from PIL import Image

HERE = os.path.dirname(os.path.abspath(__file__))
SET = os.path.join(HERE, "..", "02-golden-set")
VERSION = "v0.2"
MAX_SIDE = 512
VISION_MODEL = "qwen/qwen3.8-27b"
VERSIONS = ["original", "social", "screenshot"]

VLM_PROMPT = (
    "You audit images under EU AI Act Article 50(4). Look at the image and reply with ONLY a JSON object:\n"
    '{"p_fake": <0-1, probability the image is AI-generated or AI-manipulated; ordinary compression, '
    "resizing or filters are NOT manipulation>,\n"
    ' "real_entity": <true if it depicts an existing, identifiable person, place, object or event '
    "and could falsely appear authentic>,\n"
    ' "evident_fiction": <true if it is evidently artistic, satirical, fantastical or fictional>,\n'
    ' "visible_ai_label": <true if the image itself shows a visible notice that it is AI-generated>,\n'
    ' "evidence": "<one short sentence>"}'
)


def copies():
    """Every copy in the frozen set, shuffled within each version: a run stopped early is still a fair sample."""
    rows = list(csv.DictReader(open(os.path.join(SET, f"golden_set_{VERSION}.csv"))))
    return sorted(rows, key=lambda r: (VERSIONS.index(r["version"]), hashlib.sha256(r["id"].encode()).hexdigest()))


def read(row):
    raw = open(os.path.join(SET, row["file"]), "rb").read()
    if hashlib.sha256(raw).hexdigest() != row["sha256"]:
        sys.exit(f"{row['file']} is not the frozen {VERSION} file")
    return raw


def view(raw, side=MAX_SIDE):
    img = Image.open(io.BytesIO(raw))
    img.draft("RGB", (side, side))
    img = img.convert("RGB")
    img.thumbnail((side, side))
    return img


# ---------------------------------------------------------------- detectors

class Detector:
    def __init__(self, repo, fake_label, temperature=1.0):
        from transformers import AutoImageProcessor, AutoModelForImageClassification
        self.proc = AutoImageProcessor.from_pretrained(repo)
        self.model = AutoModelForImageClassification.from_pretrained(repo).eval()
        self.fake = {v.lower(): int(k) for k, v in self.model.config.id2label.items()}[fake_label]
        self.temperature = temperature

    def __call__(self, raw):
        x = self.proc(images=[view(raw)], return_tensors="pt")
        return (self.model(**x).logits.float() / self.temperature).softmax(-1)[0, self.fake].item()


class CNNDetection:
    """Wang et al. 2020: a torchvision ResNet-50 whose single output is the logit of 'fake'."""
    URL = "https://www.dropbox.com/s/2g2jagq2jn1fd0i/blur_jpg_prob0.5.pth?dl=1"   # from the repo's download script
    PATH = os.path.join(HERE, "weights", "cnndetection_blur_jpg_prob0.5.pth")

    def __init__(self):
        import torch, torchvision
        if not os.path.exists(self.PATH):
            os.makedirs(os.path.dirname(self.PATH), exist_ok=True)
            data = urllib.request.urlopen(urllib.request.Request(self.URL, headers={"User-Agent": "Mozilla/5.0"}), timeout=300).read()
            open(self.PATH, "wb").write(data)
        self.model = torchvision.models.resnet50(num_classes=1)
        self.model.load_state_dict(torch.load(self.PATH, map_location="cpu", weights_only=True)["model"])   # no pickled code
        self.model.eval()
        self.norm = torchvision.transforms.Compose([torchvision.transforms.ToTensor(),
            torchvision.transforms.Normalize([0.485, 0.456, 0.406], [0.229, 0.224, 0.225])])

    def __call__(self, raw):
        return self.model(self.norm(view(raw, 1024))[None]).sigmoid().item()


class SlopeScope:
    """GPTchatly/slope-scope: a fine-tuned CLIP ViT-B/16 in ONNX; one logit, > 0 leans AI."""
    def __init__(self):
        import onnxruntime
        from huggingface_hub import hf_hub_download
        self.session = onnxruntime.InferenceSession(hf_hub_download("GPTchatly/slope-scope", "pixel-detector-5-f1.onnx"))

    @staticmethod
    def crop(img):
        """The 224 x 224 view it was trained on, exactly as its model card builds it."""
        w, h = img.size
        s = 320 / max(w, h) if max(w, h) > 320 else 1.0
        W, H = max(1, round(w * s)), max(1, round(h * s))
        W2, H2 = (W, H // 16 * 16) if W >= H else (W // 16 * 16, H)
        if (W, H) != img.size:
            img = img.resize((W, H), Image.LANCZOS)
        left, top = (W - W2) // 2, (H - H2) // 2
        img = img.crop((left, top, left + W2, top + H2))
        s = 224 / min(W2, H2)
        W3, H3 = max(224, round(W2 * s)), max(224, round(H2 * s))
        img = img.resize((W3, H3), Image.BICUBIC)
        left, top = (W3 - 224) // 2, (H3 - 224) // 2
        return img.crop((left, top, left + 224, top + 224))

    def __call__(self, raw):
        img = Image.open(io.BytesIO(raw)).convert("RGB")
        x = np.asarray(self.crop(img), dtype=np.float32).transpose(2, 0, 1)[None]
        return float(1 / (1 + np.exp(-float(self.session.run(["logit"], {"view": x})[0][0]))))


def load_detectors():
    import torch
    torch.set_grad_enabled(False)
    return {"openfake": Detector("bendavidsteel/openfake-swinv2-base", "fake", temperature=2.0),   # its card: divide by 2
            "cnn": CNNDetection(), "clip": SlopeScope()}


def detectors(limit):
    path = os.path.join(HERE, "scores_detectors.csv")
    done = {r["sha256"] for r in csv.DictReader(open(path))} if os.path.exists(path) else set()
    todo = [r for r in copies() if r["sha256"] not in done][:limit]
    models = load_detectors()
    with open(path, "a", newline="") as f:
        w = csv.DictWriter(f, ["sha256", "id", "version", *models])
        if not done:
            w.writeheader()
        for n, r in enumerate(todo, 1):
            raw = read(r)
            w.writerow({"sha256": r["sha256"], "id": r["id"], "version": r["version"],
                        **{k: f"{m(raw):.6f}" for k, m in models.items()}})
            f.flush()
            if n % 50 == 0 or n == len(todo):
                print(f"{n}/{len(todo)}", flush=True)


# ---------------------------------------------------------------- VLM

class Limit(Exception):
    def __init__(self, wait, text):
        super().__init__(f"asked to wait {wait:.0f}s: {text}")
        self.wait = wait


def post(key, body):
    req = urllib.request.Request("https://api.groq.com/openai/v1/chat/completions", json.dumps(body).encode(),
                                 {"Authorization": f"Bearer {key}", "Content-Type": "application/json",
                                  "User-Agent": "Mozilla/5.0"})
    for attempt in range(8):
        try:
            with urllib.request.urlopen(req, timeout=120) as r:
                return json.load(r), r.headers
        except urllib.error.HTTPError as e:
            text = e.read().decode(errors="replace")
            wait = e.headers.get("retry-after") or ""
            wait = float(wait) + 1 if re.fullmatch(r"[0-9.]+", wait) else 15 * (attempt + 1)
            if e.code == 429 and wait > 300:
                raise Limit(wait, re.sub(r"org_\w+", "org_...", text)[:300])
            if e.code not in (429, 500, 502, 503, 504) or attempt == 7:
                raise RuntimeError(f"HTTP {e.code}: " + re.sub(r"org_\w+", "org_...", text)[:300])
        except (urllib.error.URLError, TimeoutError):
            if attempt == 7:
                raise
            wait = 15 * (attempt + 1)
        time.sleep(wait)


def parse(text):
    m = re.search(r"\{.*\}", re.sub(r"<think>.*?</think>", "", text or "", flags=re.S), re.S)
    try:
        out = json.loads(m.group()) if m else {}
    except json.JSONDecodeError:
        out = {}
    try:
        p = min(max(float(out["p_fake"]), 0.0), 1.0)
    except (KeyError, TypeError, ValueError):
        p = None                                  # no usable answer: counted as such in the report, not guessed
    return {"p_fake": p, **{k: out.get(k) is True for k in ("real_entity", "evident_fiction", "visible_ai_label")},
            "evidence": str(out.get("evidence", ""))[:200]}


def question(raw):
    buf = io.BytesIO()
    view(raw).save(buf, format="PNG")
    return {"model": VISION_MODEL, "max_tokens": 1024, "temperature": 0, "messages": [{"role": "user", "content": [
        {"type": "text", "text": VLM_PROMPT},
        {"type": "image_url", "image_url": {"url": "data:image/png;base64," + base64.b64encode(buf.getvalue()).decode()}}]}]}


def vlm(limit, originals=False, patient=False):
    sys.path.insert(0, SET)
    from prompts import api_key
    key = api_key()
    path = os.path.join(HERE, "scores_vlm.jsonl")
    done = {json.loads(l)["sha256"] for l in open(path)} if os.path.exists(path) else set()
    todo = [r for r in copies() if r["sha256"] not in done and (r["version"] == "original" or not originals)][:limit]
    for n, r in enumerate(todo, 1):
        body = question(read(r))
        while True:
            try:
                resp, headers = post(key, body)
                break
            except Limit as e:
                if patient:
                    time.sleep(e.wait)
                    continue
                return print(f"LIMIT after {n - 1} of {len(todo)}: {e}\nRerun later; finished calls are kept.", flush=True)
        choice = resp["choices"][0]
        out = {"sha256": r["sha256"], "id": r["id"], "version": r["version"], **parse(choice["message"]["content"]),
               "finish": choice["finish_reason"], "tokens": resp["usage"]["total_tokens"],
               "output_tokens": resp["usage"]["completion_tokens"], "model": resp["model"]}
        with open(path, "a") as f:
            f.write(json.dumps(out, ensure_ascii=False) + "\n")
        if n % 25 == 0 or n == len(todo):
            print(f"{n}/{len(todo)} {r['version']}; left: {headers.get('x-ratelimit-remaining-requests')} requests today, "
                  f"{headers.get('x-ratelimit-remaining-tokens')} tokens this minute", flush=True)
    print("DONE", flush=True)


# ---------------------------------------------------------------- provenance

def provenance():
    """The walkthrough's byte check, on the file a generator or camera wrote and on each copy."""
    rows, seen = [], set()
    for r in copies():
        files = [(r["version"], r["file"])]
        if r["id"] not in seen:
            seen.add(r["id"])
            files.append(("as generated", r["provenance_file"]))
        for version, file in files:
            raw = open(os.path.join(SET, file), "rb").read()
            rows.append({"id": r["id"], "version": version, "ai_metadata": b"trainedAlgorithmicMedia" in raw,
                         "c2pa_manifest": b"jumb" in raw and b"c2pa" in raw})
    with open(os.path.join(HERE, "scores_provenance.csv"), "w", newline="") as f:
        w = csv.DictWriter(f, list(rows[0]))
        w.writeheader()
        w.writerows(rows)
    print(len(rows), "files read")


if __name__ == "__main__":
    limit = int(sys.argv[sys.argv.index("--limit") + 1]) if "--limit" in sys.argv else None
    command = sys.argv[1] if len(sys.argv) > 1 else ""
    if command not in ("detectors", "vlm", "provenance"):
        sys.exit(__doc__)
    if command == "provenance":
        provenance()
    elif command == "detectors":
        detectors(limit)
    else:
        vlm(limit, "--originals" in sys.argv, "--wait" in sys.argv)
