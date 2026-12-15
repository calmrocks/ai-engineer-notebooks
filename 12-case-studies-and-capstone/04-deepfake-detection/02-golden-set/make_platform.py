"""Steps 5 and 6: read the provenance of every original file, then make the evaluation copies.

usage: python make_platform.py

Step 5, provenance (platform/provenance.csv): for each image, the file a platform would receive:
  real   the camera file in real/
  A, D   the generator's file in fake/raw/, byte for byte
  C      the composite in fake/C/: an edit pasted back onto a real photo carries no marks, like a real one
and in it: a C2PA manifest (a camera or Adobe app can sign a real photo too, so C2PA alone isn't "AI"), the IPTC DigitalSourceType term, the EXIF camera and software.

Step 6, the same three versions of every image, real and fake alike (platform/<version>/<id>.<ext>):
  original    cropped to a standard shape, long side 1024, JPEG q95, 4:4:4, sRGB, no metadata
  social      the same crop and size, JPEG q70, 4:2:0, no metadata: what a feed serves after recompressing
  screenshot  the social version shown on a 828x1792 phone screen (bilinear, as a browser draws it), PNG
Long side 1024, not 1080: every fake is at least 1024 on its long side, so nothing is ever scaled up. Scaling
fakes up while the camera photos are scaled down would leave a resampling trace that gives the label away.
Cropped first, because the generator's sizes are only close to camera shapes: 4:3 comes out as 1184x880, and the
first leak test told real from fake by height 761 instead of 768. A fake gets the shape of the photo it was made from.

platform/index.csv lists every copy with its labels and SHA-256. A fake takes its labels from its photo
until review sets them in fake_labels.csv (labels_checked=False until then). Needs Pillow.
"""
import csv, hashlib, io, math, os, re
from PIL import Image, ImageCms, ImageOps
from prompts import HERE

OUT = os.path.join(HERE, "platform")
LONG = 1024
SHAPES = [5 / 4, 4 / 3, 3 / 2, 16 / 9, 2, 21 / 9, 3]     # long side / short side
SCREEN = (828, 1792)                 # a phone at 2x: 414 x 896 points
BAR, BOTTOM = 94, 68                 # status bar and home indicator, left plain
SRGB = ImageCms.createProfile("sRGB")


def provenance(path):
    raw = open(path, "rb").read()
    im = Image.open(io.BytesIO(raw))
    exif = im.getexif()
    dst = re.search(rb"digitalsourcetype/([A-Za-z]+)", raw, re.I)
    return {"provenance_file": os.path.relpath(path, HERE),
            "c2pa": b"c2pa" in raw or b"jumb" in raw,
            "digital_source_type": dst.group(1).decode() if dst else "",
            "camera": " ".join(str(exif.get(t, "")).strip("\x00 ") for t in (0x010F, 0x0110)).strip(),
            "software": str(exif.get(0x0131, "")).strip("\x00 ")}


def upright_size(path):
    im = Image.open(path)
    return im.size[::-1] if im.getexif().get(0x0112, 1) >= 5 else im.size


def standard_size(path):
    """The evaluation size (w, h) closest to this image's shape."""
    w, h = upright_size(path)
    a = max(w, h) / min(w, h)
    short = round(LONG / min(SHAPES, key=lambda s: abs(math.log(a / s))))
    return (LONG, short) if w >= h else (short, LONG)


def load(path, size):
    """RGB in sRGB, upright, centre-cropped to the shape of size and scaled down to it."""
    im = Image.open(path)
    icc = im.info.get("icc_profile")
    im = ImageOps.exif_transpose(im).convert("RGB")
    if icc:                                   # iPhones shoot Display P3: convert, or colour alone tells them apart
        im = ImageCms.profileToProfile(im, ImageCms.ImageCmsProfile(io.BytesIO(icc)), SRGB, outputMode="RGB")
    scale = max(size[0] / im.width, size[1] / im.height)
    if scale > 1:
        raise ValueError(f"{path} is {im.size}: smaller than {size}, would be scaled up")
    w, h = min(im.width, size[0] / scale), min(im.height, size[1] / scale)     # min: float rounding
    left, top = (im.width - w) / 2, (im.height - h) / 2
    return im.resize(size, Image.LANCZOS, box=(left, top, left + w, top + h))


def jpeg(im, q, subsampling):
    buf = io.BytesIO()
    im.save(buf, "JPEG", quality=q, subsampling=subsampling, optimize=True)
    return buf.getvalue()


def screenshot(social):
    im = Image.open(io.BytesIO(social))
    W, H = SCREEN
    scale = min(W / im.width, (H - BAR - BOTTOM) / im.height)
    im = im.resize((round(im.width * scale), round(im.height * scale)), Image.BILINEAR)
    screen = Image.new("RGB", SCREEN, (245, 245, 245))
    screen.paste(im, ((W - im.width) // 2, BAR + (H - BAR - BOTTOM - im.height) // 2))
    buf = io.BytesIO()
    screen.save(buf, "PNG")
    return buf.getvalue()


def images():
    """(id, original file, provenance file, labels) for every image in the set."""
    photos = {r["file"]: r for r in csv.DictReader(open(os.path.join(HERE, "manifest.csv")))}
    events = {e["id"]: e for e in csv.DictReader(open(os.path.join(HERE, "events.csv")))}
    path = os.path.join(HERE, "fake_labels.csv")                 # step 4: labels set by hand in review
    reviewed = {r["id"]: r for r in csv.DictReader(open(path))} if os.path.exists(path) else {}
    for f, r in photos.items():
        path = os.path.join(HERE, f)
        yield ("R-" + f[5:-4].replace("/", "-"), path, path,
               dict(label="real", method="real", category=r["category"], photo=f,
                    real_entity=r["real_entity"], fiction=r["fiction"], labels_checked=True))
    for m in "ACD":
        folder = os.path.join(HERE, "fake", m)
        for name in sorted(os.listdir(folder)) if os.path.isdir(folder) else []:
            cid = name[:-4]
            path = os.path.join(folder, name)
            prov = path if m == "C" else os.path.join(HERE, "fake", "raw", name)
            if m == "D":
                e = events[cid[2:]]
                labels = dict(category=e["category"], photo="", real_entity=True, fiction=False)
            else:
                photo = f"real/{cid[2:].replace('-', '/', 1)}.jpg"
                r = photos[photo]
                labels = dict(category=r["category"], photo=photo, real_entity=r["real_entity"], fiction=r["fiction"])
            if cid in reviewed:
                labels.update(real_entity=reviewed[cid]["real_entity"], fiction=reviewed[cid]["fiction"])
            yield cid, path, prov, dict(label="fake", method=m, labels_checked=cid in reviewed, **labels)


def main():
    for v in ("original", "social", "screenshot"):
        os.makedirs(os.path.join(OUT, v), exist_ok=True)
    index, prov = [], []
    for n, (iid, path, prov_path, labels) in enumerate(images(), 1):
        prov.append({"id": iid, "label": labels["label"], "method": labels["method"], **provenance(prov_path)})
        im = load(path, standard_size(os.path.join(HERE, labels["photo"]) if labels["photo"] else path))
        social = jpeg(im, 70, 2)
        for version, data, ext in (("original", jpeg(im, 95, 0), "jpg"), ("social", social, "jpg"),
                                   ("screenshot", screenshot(social), "png")):
            file = os.path.join("platform", version, f"{iid}.{ext}")
            open(os.path.join(HERE, file), "wb").write(data)
            w, h = Image.open(io.BytesIO(data)).size
            index.append({"id": iid, "version": version, "file": file, "width": w, "height": h,
                          "sha256": hashlib.sha256(data).hexdigest(), **labels})
        if n % 50 == 0:
            print(n, "images", flush=True)
    for name, rows in (("index.csv", index), ("provenance.csv", prov)):
        with open(os.path.join(OUT, name), "w", newline="") as f:
            w = csv.DictWriter(f, list(rows[0].keys()))
            w.writeheader()
            w.writerows(rows)
    count = lambda m, key: sum(p["method"] == m and bool(p[key]) for p in prov)
    print(f"{len(index)} copies of {len(prov)} images in platform/. C2PA / IPTC AI term, per method: "
          + ", ".join(f"{m} {count(m, 'c2pa')}/{count(m, 'digital_source_type')} of {sum(p['method'] == m for p in prov)}"
                      for m in ("real", "A", "C", "D")))

if __name__ == "__main__":
    main()
