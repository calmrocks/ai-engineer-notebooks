"""Write review.html: every photo in manifest.csv with its metadata, to check by eye before anything is generated.

usage: python make_review.py [CATEGORY ...]   then open review.html in a browser

Click a photo to mark it rejected; the box at the top collects the rejected file names to copy.
"""
import csv, os, sys
from html import escape

HERE = os.path.dirname(os.path.abspath(__file__))
rows = [r for r in csv.DictReader(open(os.path.join(HERE, "manifest.csv"))) if not sys.argv[1:] or r["category"] in sys.argv[1:]]

cards = []
for r in rows:
    meta = (f"{r['width']}×{r['height']} · taken {escape(r['taken'][:20])}<br>"
            f"{escape(r['camera'] or 'no camera EXIF')} · {escape(r['license'])}<br>"
            f"<a href='{escape(r['page'])}' target='_blank'>{escape(r['title'][5:70])}</a>")
    cards.append(f"<figure data-file='{escape(r['file'])}'><img src='{escape(r['file'])}' loading='lazy'>"
                 f"<figcaption><b>{escape(r['file'])}</b> · {escape(r['source'])}<br>"
                 f"real entity: {escape(r['real_entity'])} · fiction: {escape(r.get('fiction', 'False'))}<br>{meta}</figcaption></figure>")

html = f"""<!doctype html><meta charset="utf-8"><title>Golden set review</title>
<style>
body {{ font: 13px system-ui, sans-serif; margin: 16px; background: #fafafa; color: #222 }}
#out {{ width: 100%; height: 3em; position: sticky; top: 0; }}
main {{ display: grid; grid-template-columns: repeat(auto-fill, minmax(280px, 1fr)); gap: 12px }}
figure {{ margin: 0; background: #fff; border: 3px solid transparent; border-radius: 6px; padding: 6px; cursor: pointer }}
figure.bad {{ border-color: #d33; opacity: .55 }}
img {{ width: 100%; height: 220px; object-fit: contain; background: #eee }}
</style>
<h1>Golden set review: {len(rows)} real photos</h1>
<p>Click a photo to reject it (bad quality, not a photo, wrong topic, looks edited). Copy the list below back to Claude.</p>
<textarea id="out" readonly placeholder="rejected files appear here"></textarea>
<main>{''.join(cards)}</main>
<script>
const out = document.getElementById('out');
document.querySelectorAll('figure').forEach(f => f.addEventListener('click', e => {{
  if (e.target.tagName === 'A') return;
  f.classList.toggle('bad');
  out.value = [...document.querySelectorAll('figure.bad')].map(x => x.dataset.file).join(' ');
}}));
</script>"""
open(os.path.join(HERE, "review.html"), "w").write(html)
print(f"wrote review.html with {len(rows)} photos")
