"""Build the folder that goes to Hugging Face, from a frozen version of the golden set. Uploads nothing.

usage: python build_hf.py v0.1        writes hf_dataset/ (not committed)

Published: the evaluation copies, byte for byte, with labels, prompts, sources and licenses.
Not published, listed in withheld.csv instead: every photo in the people, politicians and private categories, and the
ids in hf_withheld.csv. Real photos among them can be fetched again from Wikimedia Commons with fetch_real.py.
"""
import csv, json, os, shutil, sys
from generate import MODEL
from prompts import HERE, NO_FAKES

OUT = os.path.join(HERE, "hf_dataset")
URLS = {"CC0": "https://creativecommons.org/publicdomain/zero/1.0/", "Public domain": "",
        "CC BY 4.0": "https://creativecommons.org/licenses/by/4.0/", "CC BY-SA 4.0": "https://creativecommons.org/licenses/by-sa/4.0/",
        "CC BY-SA 3.0": "https://creativecommons.org/licenses/by-sa/3.0/", "CC BY 3.0 pl": "https://creativecommons.org/licenses/by/3.0/pl/"}
COPY = {"original": "cropped to a standard shape, scaled to 1024 px, converted to sRGB, saved as JPEG",
        "social": "cropped to a standard shape, scaled to 1024 px, converted to sRGB, recompressed as JPEG q70",
        "screenshot": "cropped, scaled, recompressed as JPEG q70 and shown on a phone-sized canvas"}


def read(name):
    return list(csv.DictReader(open(os.path.join(HERE, name))))


def write(path, rows):
    with open(path, "w", newline="") as f:
        w = csv.DictWriter(f, list(rows[0]))
        w.writeheader()
        w.writerows(rows)


def main():
    version = sys.argv[1]
    frozen = read(f"golden_set_{version}.csv")
    photos = {r["file"]: r for r in read("manifest.csv")}
    events = {r["id"]: r for r in read("events.csv")}
    prompts = {p["file"]: p for p in map(json.loads, open(os.path.join(HERE, "prompts.jsonl")))}
    reasons = {r["id"]: r["reason"] for r in read("hf_withheld.csv")}
    if os.path.isdir(OUT):
        shutil.rmtree(OUT)
    public, withheld = {}, []
    for r in frozen:
        m, photo = r["method"], photos.get(r["photo"])
        reason = reasons.get(r["id"]) or ("photo of a real person" if r["category"] in NO_FAKES else "")
        if reason:
            if r["version"] == "original":
                withheld.append({"id": r["id"], "label": r["label"], "method": m, "category": r["category"], "reason": reason,
                                 "source_page": photo["page"] if m == "real" else "", "source_sha1": photo["sha1"] if m == "real" else ""})
            continue
        folder = "real" if m == "real" else "fake_ai_generated"
        name = f"{folder}/{os.path.basename(r['file'])}"
        os.makedirs(os.path.join(OUT, r["version"], folder), exist_ok=True)
        shutil.copyfile(os.path.join(HERE, r["file"]), os.path.join(OUT, r["version"], name))
        from_photo = m in ("real", "C")                       # these contain the photographer's picture
        changes = COPY[r["version"]] if m != "C" else "part of the photo replaced with AI-generated content; then " + COPY[r["version"]]
        license = photo["license"] if from_photo else "CC BY 4.0"
        public.setdefault(r["version"], []).append({
            "file_name": name, "id": r["id"], "label": r["label"], "ai_generated": {"real": "no", "C": "in part"}.get(m, "entirely"),
            "method": m, "category": r["category"], "real_entity": r["real_entity"], "fiction": r["fiction"],
            "pair": "" if not photo else "R-" + r["photo"][5:-4].replace("/", "-"), "generator": "" if m == "real" else MODEL,
            "prompt": {"real": lambda: "", "A": lambda: prompts[r["photo"]]["caption"], "C": lambda: prompts[r["photo"]]["edit"],
                       "D": lambda: events[r["id"][2:]]["prompt"]}[m](),
            "author": photo["artist"] if from_photo else "", "title": photo["title"][5:] if from_photo else "",
            "source_page": photo["page"] if from_photo else "", "license": license, "license_url": URLS[license],
            "changes": changes if from_photo else "", "width": r["width"], "height": r["height"], "sha256": r["sha256"]})
    for v, rows in public.items():
        write(os.path.join(OUT, v, "metadata.csv"), rows)
    write(os.path.join(OUT, "withheld.csv"), withheld)
    shutil.copyfile(os.path.join(HERE, "hf_card.md"), os.path.join(OUT, "README.md"))
    shutil.copyfile(os.path.join(HERE, "hf_license.md"), os.path.join(OUT, "LICENSE.md"))
    rows = public["original"]
    print(f"{len(rows)} images x {len(public)} versions in hf_dataset/: "
          + ", ".join(f"{m} {sum(r['method'] == m for r in rows)}" for m in ("real", "A", "C", "D")) + f"; {len(withheld)} withheld")


if __name__ == "__main__":
    main()
