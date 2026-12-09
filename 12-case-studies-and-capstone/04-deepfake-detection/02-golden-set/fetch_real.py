"""Download the real photos in manifest.csv again, byte for byte, by their Commons title.

usage: python fetch_real.py [FILE ...]           every photo not in real/ yet (or only these, e.g. real/places/000.jpg)
       python fetch_real.py --out DIR [FILE ...] download into DIR instead of here (to test, or to compare)
       python fetch_real.py --check              hash the local photos against manifest.csv
       python fetch_real.py --record             write the sha1 of the local photos into manifest.csv (after collect_real)

Images aren't committed, only the manifest, so this is how the set is rebuilt. Re-running collect_real.py
would pick different, newer photos. A Commons file can be overwritten by a new upload under the same title,
so the manifest keeps each photo's SHA-1 and the download takes the revision with that hash from the
file's history. A photo deleted from Commons can't be fetched again: it's reported, and the set loses it.
Standard library only.
"""
import csv, hashlib, json, os, sys, time, urllib.parse
from collect_real import API, HERE, get

MANIFEST = os.path.join(HERE, "manifest.csv")


def sha1(path):
    return hashlib.sha1(open(path, "rb").read()).hexdigest()


def revisions(title):
    """Every upload of a Commons file, newest first: (sha1, url, timestamp)."""
    q = {"action": "query", "format": "json", "titles": title, "prop": "imageinfo",
         "iiprop": "url|sha1|timestamp", "iilimit": 50}
    pages = json.loads(get(f"{API}?{urllib.parse.urlencode(q)}"))["query"]["pages"]
    page = next(iter(pages.values()))
    return [(i["sha1"], i["url"], i["timestamp"]) for i in page.get("imageinfo", [])]


def main():
    args = sys.argv[1:]
    rows = list(csv.DictReader(open(MANIFEST)))
    if args[:1] == ["--record"]:
        for r in rows:
            r["sha1"] = sha1(os.path.join(HERE, r["file"]))
        cols = list(rows[0].keys())
        with open(MANIFEST, "w", newline="") as f:
            w = csv.DictWriter(f, cols)
            w.writeheader()
            w.writerows(rows)
        return print(f"recorded the sha1 of {len(rows)} photos")
    if args[:1] == ["--check"]:
        bad = [r["file"] for r in rows if not os.path.exists(os.path.join(HERE, r["file"]))
               or sha1(os.path.join(HERE, r["file"])) != r.get("sha1")]
        print(f"{len(rows) - len(bad)} of {len(rows)} photos match the manifest", *bad, sep="\n  ")
        sys.exit(1 if bad else 0)
    out = HERE
    if args[:1] == ["--out"]:
        out, args = os.path.abspath(args[1]), args[2:]
    todo = [r for r in rows if (r["file"] in args if args else not os.path.exists(os.path.join(out, r["file"])))]
    lost = []
    for i, r in enumerate(todo, 1):
        revs = revisions(r["title"])
        url = next((u for h, u, _ in revs if h == r.get("sha1")), None) if r.get("sha1") else (revs[0][1] if revs else None)
        if not url:
            lost.append(r["file"])
            print(f"{i}/{len(todo)} {r['file']}: {'deleted from Commons' if not revs else 'no revision with this sha1'}")
            continue
        raw = get(url)
        if r.get("sha1") and hashlib.sha1(raw).hexdigest() != r["sha1"]:
            lost.append(r["file"])
            print(f"{i}/{len(todo)} {r['file']}: downloaded file doesn't match its sha1")
            continue
        path = os.path.join(out, r["file"])
        os.makedirs(os.path.dirname(path), exist_ok=True)
        with open(path, "wb") as f:
            f.write(raw)
        print(f"{i}/{len(todo)} {r['file']} ({len(raw) / 1e6:.1f} MB)", flush=True)
        time.sleep(0.5)
    print(f"fetched {len(todo) - len(lost)} of {len(todo)}" + (f"; lost: {' '.join(lost)}" if lost else ""))
    sys.exit(1 if lost else 0)


if __name__ == "__main__":
    main()
