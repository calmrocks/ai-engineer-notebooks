"""Draw example.jpg: one photo in five conditions, with TruFor's score and map under each. Needs WORK (build, score)."""
import os
import numpy as np
from PIL import Image, ImageDraw, ImageFilter, ImageFont
from common import HERE, WORK, image_path, rows

NAME = "everyday-004"
PANELS = [("P-neg-J", "Untouched photo"), ("P-splice-hard-J", "Other photo, hard edge"), ("P-splice-feather-J", "Other photo, soft edge"),
          ("P-ai-hard-J", "AI edit, hard edge"), ("P-ai-feather-J", "AI edit, soft edge")]
W, GAP, HEAD = 440, 14, 78

if __name__ == "__main__":
    score = {r["condition"]: float(r["score"]) for r in rows("scores.csv") if r["name"] == NAME}
    mask = Image.open(os.path.join(WORK, "mask", f"{NAME}.png"))
    outline = np.asarray(mask.filter(ImageFilter.MaxFilter(7))) != np.asarray(mask.filter(ImageFilter.MinFilter(7)))
    H = round(W * mask.height / mask.width)
    sheet = Image.new("RGB", (len(PANELS) * (W + GAP) + GAP, HEAD + 2 * (H + GAP)), "white")
    draw = ImageDraw.Draw(sheet)
    title, small = ImageFont.load_default(28), ImageFont.load_default(24)
    for i, (c, label) in enumerate(PANELS):
        im = Image.open(image_path(c, NAME)).convert("RGB")
        heat = np.load(os.path.join(WORK, "maps", c, f"{NAME}.npy")).astype(float)
        a = np.asarray(im) * .35
        a[..., 0] += heat * 165
        if i:
            a[outline] = (0, 255, 0)
        x = GAP + i * (W + GAP)
        draw.text((x, 8), label, fill="#191919", font=title)
        draw.text((x, 42), f"TruFor score {score[c]:.2f}", fill="#c0272d" if score[c] >= .5 else "#666666", font=small)
        sheet.paste(im.resize((W, H), Image.LANCZOS), (x, HEAD))
        sheet.paste(Image.fromarray(a.clip(0, 255).astype(np.uint8)).resize((W, H), Image.LANCZOS), (x, HEAD + H + GAP))
    sheet.save(os.path.join(HERE, "example.jpg"), quality=88)
