"""Step 7, the freeze: write the final manifest of the set that gets evaluated. After this the set doesn't change.

usage: python freeze.py v0.1          write golden_set_v0.1.csv (refuses to overwrite, or to freeze with a failing QA check)
       python freeze.py v0.1 --check  do the files on disk still match it?

One row per evaluation copy: labels, SHA-256 of the copy and of the original file, and the marks the original carried.
A changed image or label means a new version and a line in the README's changelog.
"""
import csv, hashlib, os, sys
from prompts import HERE


def sha(file):
    return hashlib.sha256(open(os.path.join(HERE, file), "rb").read()).hexdigest()


def main():
    version, check = sys.argv[1], "--check" in sys.argv
    path = os.path.join(HERE, f"golden_set_{version}.csv")
    if check:
        rows = list(csv.DictReader(open(path)))
        bad = [r["file"] for r in rows if not os.path.exists(os.path.join(HERE, r["file"])) or sha(r["file"]) != r["sha256"]]
        bad += sorted({r["provenance_file"] for r in rows if sha(r["provenance_file"]) != r["provenance_sha256"]})
        sys.exit(f"{len(bad)} files differ from {version}: {bad[:5]}" if bad else print(f"{len(rows)} copies match {version}"))
    if os.path.exists(path):
        sys.exit(f"{path} exists: a frozen version doesn't change, use a new version number")
    if "| FAIL |" in open(os.path.join(HERE, "qa_report.md")).read():
        sys.exit("qa_report.md has a FAIL")
    prov = {r["id"]: r for r in csv.DictReader(open(os.path.join(HERE, "platform", "provenance.csv")))}
    originals = {i: sha(p["provenance_file"]) for i, p in prov.items()}
    rows = []
    for r in csv.DictReader(open(os.path.join(HERE, "platform", "index.csv"))):
        p = prov[r["id"]]
        r.pop("labels_checked")
        rows.append({**r, "provenance_file": p["provenance_file"], "provenance_sha256": originals[r["id"]],
                     "c2pa": p["c2pa"], "digital_source_type": p["digital_source_type"]})
    with open(path, "w", newline="") as f:
        w = csv.DictWriter(f, list(rows[0]))
        w.writeheader()
        w.writerows(rows)
    print(f"{version}: {len(rows)} copies of {len(prov)} images frozen in {os.path.basename(path)}")


if __name__ == "__main__":
    main()
