"""Build every condition for each photo with a published C edit: WORK/img/<condition>/<name> and WORK/mask/<name>.png.

usage: python build.py [name ...]

Needs the full-size photos (fetch_real.py) and the generator's raw files (fake/raw/, not published) in 02-golden-set/.
A finished photo is skipped, so a stopped run resumes. The conditions are described in design.md.
"""
import json, os, sys
import numpy as np
from PIL import Image, ImageDraw, ImageFilter, ImageOps
from common import EDGES, GOLDEN, WORK, image_path, photo_file, rows, seed
from generate import size_for
from make_platform import standard_size

Image.MAX_IMAGE_PIXELS = None
PROMPTS = {}
for line in open(os.path.join(GOLDEN, "prompts.jsonl")):
    p = json.loads(line)
    PROMPTS[p["file"]] = p


def load(name):
    return ImageOps.exif_transpose(Image.open(os.path.join(GOLDEN, photo_file(name)))).convert("RGB")


def raw_edit(name):
    return Image.open(os.path.join(GOLDEN, "fake", "raw", f"C-{name}.png")).convert("RGB")


def blob(name, size, cx, cy, share=.12):
    """An irregular shape covering `share` of the frame, centred on (cx, cy) or as close as it fits."""
    w, h = size
    rng = np.random.default_rng(seed("blob" + name))
    angle = np.linspace(0, 2 * np.pi, 720, endpoint=False)
    r = 1 + sum(rng.uniform(-.13, .13) * np.cos(k * angle + rng.uniform(0, 6.28)) for k in (2, 3, 4, 5))
    area = .5 * np.sum(r ** 2) * (angle[1] - angle[0])
    r *= np.sqrt(share * w * h / area)
    x, y = r * np.cos(angle), r * np.sin(angle)
    pad = 4
    cx = min(max(cx, pad - x.min()), w - pad - x.max())
    cy = min(max(cy, pad - y.min()), h - pad - y.max())
    mask = Image.new("L", size, 0)
    ImageDraw.Draw(mask).polygon([(float(a + cx), float(b + cy)) for a, b in zip(x, y)], fill=255)
    return mask, cx, cy


def window(size, centre, at, full):
    """The top-left corner of a window of `size` on an image of size `full` that puts `centre` at `at`, kept inside."""
    return tuple(int(round(min(max(c - a, 0), f - s))) for c, a, f, s in zip(centre, at, full, size))


def crop(im, corner, size):
    return im.crop((*corner, corner[0] + size[0], corner[1] + size[1]))


def cover(im, size, spot, at):
    """A window of `size` from `im` at its own scale; if `im` is too small, mirror its edges instead of enlarging it."""
    a = np.asarray(im)
    py, px = max(0, size[1] - a.shape[0]), max(0, size[0] - a.shape[1])
    a = np.pad(a, ((py // 2, py - py // 2), (px // 2, px - px // 2), (0, 0)), mode="reflect")
    im = Image.fromarray(a)
    return crop(im, window(size, (spot[0] * im.width, spot[1] * im.height), at, im.size), size)


def final_resize(im, size):
    """The crop and resize of make_platform.load; also returns its offsets and scale."""
    scale = max(size[0] / im.width, size[1] / im.height)
    w, h = min(im.width, size[0] / scale), min(im.height, size[1] / scale)
    left, top = (im.width - w) / 2, (im.height - h) / 2
    return im.resize(size, Image.LANCZOS, box=(left, top, left + w, top + h)), (left, top, scale)


def paste(background, patch, mask, edge, radius):
    return Image.composite(patch, background, mask if edge == "hard" else mask.filter(ImageFilter.GaussianBlur(radius)))


def save(im, condition, name):
    path = image_path(condition, name)
    os.makedirs(os.path.dirname(path), exist_ok=True)
    if path.endswith(".png"):
        im.save(path)
    else:
        im.save(path, "JPEG", quality=95, subsampling=0, optimize=True)


def on_mask(mask, size, left, top, scale):
    """The final-size mask mapped back to an image that final_resize will shrink."""
    back = mask.transform(size, Image.AFFINE, (scale, 0, -left * scale, 0, scale, -top * scale), Image.BILINEAR)
    return back.point(lambda v: 255 if v > 127 else 0)


def build(name, donor_name):
    full, donor = load(name), load(donor_name)
    mp1, final = size_for(*full.size), standard_size(os.path.join(GOLDEN, photo_file(name)))
    small, raw = full.resize(mp1, Image.LANCZOS), raw_edit(name)
    donor_small, donor_raw = donor.resize(size_for(*donor.size), Image.LANCZOS), raw_edit(donor_name)
    assert raw.size == mp1 and donor_raw.size == donor_small.size
    assert donor.width >= final[0] and donor.height >= final[1], (donor_name, donor.size, final)

    box = PROMPTS[photo_file(name)]["edit_box"]
    x, y = (box[0] + box[2]) / 2000, (box[1] + box[3]) / 2000
    untouched, (left, top, scale) = final_resize(small, final)
    mask, cx, cy = blob(name, final, (x * mp1[0] - left) * scale, (y * mp1[1] - top) * scale)
    os.makedirs(os.path.join(WORK, "mask"), exist_ok=True)
    mask.save(os.path.join(WORK, "mask", f"{name}.png"))
    radius = max(mp1) // 100                                           # the feather radius of paste_back
    spot = ((cx / scale + left) / mp1[0], (cy / scale + top) / mp1[1])  # the blob's centre, as a share of the photo

    # N: a window of the full-size photo, never resized
    corner = window(final, (spot[0] * full.width, spot[1] * full.height), (cx, cy), full.size)
    native = crop(full, corner, final)
    same_area = (corner[0] * mp1[0] / full.width, corner[1] * mp1[1] / full.height,
                 (corner[0] + final[0]) * mp1[0] / full.width, (corner[1] + final[1]) * mp1[1] / full.height)
    donor_native = crop(donor, window(final, (spot[0] * donor.width, spot[1] * donor.height), (cx, cy), donor.size), final)
    middle = ((mp1[0] - final[0]) // 2, (mp1[1] - final[1]) // 2)
    small_crop, raw_crop = crop(small, middle, final), crop(raw, middle, final)
    patches = {"splice": donor_native, "aiown": raw_crop, "realown": small_crop,
               "aiup": raw.resize(final, Image.LANCZOS, box=same_area),
               "realup": small.resize(final, Image.LANCZOS, box=same_area),
               "aiownx": cover(donor_raw, final, spot, (cx, cy)), "realownx": cover(donor_small, final, spot, (cx, cy))}
    save(native, "N-neg-J", name)
    save(native, "N-neg-L", name)
    for p, patch in patches.items():
        for e in EDGES:
            save(paste(native, patch, mask, e, radius), f"N-{p}-{e}-J", name)
    save(paste(native, donor_native, mask, "hard", radius), "N-splice-hard-L", name)
    save(paste(native, raw_crop, mask, "hard", radius), "N-aiown-hard-L", name)

    # P: the golden set's pipeline. Resize to about 1 MP, paste, resize again to the final size
    save(untouched, "P-neg-J", name)
    mask1, at = on_mask(mask, mp1, left, top, scale), (cx / scale + left, cy / scale + top)
    patches = {"splice": cover(donor_small, mp1, spot, at), "ai": raw, "aix": cover(donor_raw, mp1, spot, at)}
    if donor.width >= mp1[0] and donor.height >= mp1[1]:
        patches["splicenat"] = crop(donor, window(mp1, (spot[0] * donor.width, spot[1] * donor.height), at, donor.size), mp1)
    for p, patch in patches.items():
        for e in EDGES:
            save(final_resize(paste(small, patch, mask1, e, radius), final)[0], f"P-{p}-{e}-J", name)

    # R: the first resize only
    patches = {"splice": cover(donor_small, final, spot, (cx, cy)), "ai": raw_crop, "aix": cover(donor_raw, final, spot, (cx, cy))}
    for s in "JL":
        save(small_crop, f"R-neg-{s}", name)
    for p, patch in patches.items():
        for e in EDGES:
            save(paste(small_crop, patch, mask, e, radius), f"R-{p}-{e}-J", name)
    for p in ("splice", "ai"):
        save(paste(small_crop, patches[p], mask, "hard", radius), f"R-{p}-hard-L", name)

    # T: paste at full resolution, then resize the whole photo once
    shrunk, (left, top, scale) = final_resize(full, final)
    save(shrunk, "T-neg-J", name)
    a = np.asarray(donor)
    py, px = max(0, full.height - a.shape[0]), max(0, full.width - a.shape[1])
    wide = Image.fromarray(np.pad(a, ((py // 2, py - py // 2), (px // 2, px - px // 2), (0, 0)), mode="symmetric"))
    patch = crop(wide, window(full.size, (spot[0] * wide.width, spot[1] * wide.height),
                              (spot[0] * full.width, spot[1] * full.height), wide.size), full.size)
    whole = Image.composite(patch, full, on_mask(mask, full.size, left, top, scale))
    save(final_resize(whole, final)[0], "T-splice-hard-J", name)


if __name__ == "__main__":
    donors = {r["name"]: r["donor"] for r in rows("photos.csv")}
    os.makedirs(os.path.join(WORK, "built"), exist_ok=True)
    for i, name in enumerate(sys.argv[1:] or donors, 1):
        done = os.path.join(WORK, "built", name)
        if not os.path.exists(done):
            build(name, donors[name])
            open(done, "w").close()
        print(i, name, flush=True)
