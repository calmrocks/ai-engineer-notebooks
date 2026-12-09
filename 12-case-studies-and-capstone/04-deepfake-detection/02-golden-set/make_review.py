"""Write review.html, to check by eye before the next step: click a card to reject it, then copy the list back.

usage:
  python make_review.py [CATEGORY ...]            the real photos in manifest.csv, with their metadata
  python make_review.py --prompts [CATEGORY ...]  prompts.jsonl: what the VLM says each photo shows, the caption (A),
                                                  the edit (C) with its box drawn on the photo, and events.csv (D)
  python make_review.py --fakes [CATEGORY|ID ...] every fake in fake/ next to the photo it was made from
then open review.html in a browser.
"""
import csv, json, os, sys
from html import escape

HERE = os.path.dirname(os.path.abspath(__file__))
args = sys.argv[1:]
mode = args.pop(0)[2:] if args and args[0].startswith("--") else "photos"
manifest = {r["file"]: r for r in csv.DictReader(open(os.path.join(HERE, "manifest.csv")))}
ids = {a for a in args if a[:2] in ("A-", "C-", "D-")}     # --fakes: only these ids, e.g. the ones just redone
args = [a for a in args if a not in ids]
wanted = lambda cat: not args or cat in args


def card(key, inner, flag=False):
    return f"<figure data-file='{escape(key)}' class='{'flag' if flag else ''}'>{inner}</figure>"


def boxed(src, box=None):
    """An image with an optional [x0, y0, x1, y1] box on a 0-1000 grid drawn over it."""
    over = ""
    if box and len(box) == 4:
        x0, y0, x1, y1 = [v / 10 for v in box]
        over = f"<i style='left:{x0}%;top:{y0}%;width:{x1 - x0}%;height:{y1 - y0}%'></i>"
    return f"<div class='pic'><img src='{escape(src)}' loading='lazy'>{over}</div>"


cards, title, hint = [], "", ""
if mode == "photos":
    for r in manifest.values():
        if not wanted(r["category"]):
            continue
        meta = (f"{r['width']}×{r['height']} · taken {escape(r['taken'][:20])}<br>"
                f"{escape(r['camera'] or 'no camera EXIF')} · {escape(r['license'])}<br>"
                f"<a href='{escape(r['page'])}' target='_blank'>{escape(r['title'][5:70])}</a>")
        cards.append(card(r["file"], f"{boxed(r['file'])}<figcaption><b>{escape(r['file'])}</b> · {escape(r['source'])}<br>"
                          f"real entity: {escape(r['real_entity'])} · fiction: {escape(r.get('fiction', 'False'))}<br>{meta}</figcaption>"))
    title, hint = f"{len(cards)} real photos", "Reject: bad quality, not a photo, wrong topic, looks edited."

elif mode == "prompts":
    for l in open(os.path.join(HERE, "prompts.jsonl")):
        p = json.loads(l)
        if not wanted(p["category"]):
            continue
        ok = p.get("subject_visible") and p.get("is_photo", True)
        text = f"<b>{escape(p['file'])}</b> · {escape(p['source'])}"
        text += "" if ok else " · <span class='warn'>" + ("subject not visible" if not p.get("subject_visible") else "not a single photo") + "</span>"
        text += f"<br><em>shows:</em> {escape(p.get('shows', ''))}"
        if p.get("paired"):
            text += (f"<br><em>A caption:</em> {escape(p.get('caption', '—'))}"
                     f"<br><em>C edit (box in red):</em> {escape(p.get('edit', '—'))}")
        else:
            text += "<br><em>no fakes for this category: check only</em>"
        cards.append(card(p["file"], f"{boxed(p['file'], p.get('edit_box') if p.get('paired') else None)}<figcaption>{text}</figcaption>", not ok))
    events = list(csv.DictReader(open(os.path.join(HERE, "events.csv"))))
    for e in events:
        if wanted(e["category"]):
            cards.append(card(e["id"], f"<figcaption><b>D {escape(e['id'])}</b> · {escape(e['category'])} · {escape(e['entity'])} · "
                              f"{escape(e['size'])}<br>{escape(e['prompt'])}</figcaption>"))
    title = f"{len(cards)} prompts"
    hint = ("Reject a photo (wrong subject, not usable) or a prompt (caption wrong, edit implausible, box in the wrong place, "
            "event prompt you don't want). Red border: the VLM says the subject isn't there or it isn't a single photo.")

elif mode == "fakes":
    fake = os.path.join(HERE, "fake")
    for method in "ACD":
        folder = os.path.join(fake, method)
        for name in sorted(os.listdir(folder)) if os.path.isdir(folder) else []:
            cid = name[:-4]
            if ids and cid not in ids:
                continue
            src = None if method == "D" else f"real/{cid[2:].replace('-', '/', 1)}.jpg"
            cat = src.split("/")[1] if src else "events"
            if not wanted(cat):
                continue
            pics = (boxed(src) if src else "") + boxed(f"fake/{method}/{name}")
            cards.append(card(cid, f"<div class='pair'>{pics}</div><figcaption><b>{escape(cid)}</b>"
                              f"{' · real | fake' if src else ''}</figcaption>"))
    title, hint = f"{len(cards)} fakes", "Reject: failed, wrong subject, an identifiable face, looks nothing like a photo."

html = f"""<!doctype html><meta charset="utf-8"><title>Golden set review</title>
<style>
body {{ font: 13px system-ui, sans-serif; margin: 16px; background: #fafafa; color: #222 }}
#out {{ width: 100%; height: 3em; position: sticky; top: 0; z-index: 2 }}
main {{ display: grid; grid-template-columns: repeat(auto-fill, minmax(320px, 1fr)); gap: 12px }}
figure {{ margin: 0; background: #fff; border: 3px solid transparent; border-radius: 6px; padding: 6px; cursor: pointer }}
figure.flag {{ border-color: #e8a; }}
figure.bad {{ border-color: #d33; opacity: .5 }}
.pic {{ position: relative; background: #eee }}
.pic img {{ width: 100%; display: block }}
.pic i {{ position: absolute; border: 2px solid #f22; background: rgba(255, 0, 0, .12) }}
.pair {{ display: grid; grid-template-columns: 1fr 1fr; gap: 4px; align-items: start }}
.warn {{ color: #c00; font-weight: 600 }}
em {{ color: #666 }}
</style>
<h1>Golden set review: {title}</h1>
<p>Click a card to reject it. {hint} Copy the list below back to Claude.</p>
<textarea id="out" readonly placeholder="rejected items appear here"></textarea>
<main>{''.join(cards)}</main>
<script>
const out = document.getElementById('out'), KEY = 'review:' + document.title;   // clicks survive a reload
const show = () => {{
  out.value = [...document.querySelectorAll('figure.bad')].map(x => x.dataset.file).join(' ');
  localStorage.setItem(KEY, out.value);
}};
const saved = new Set((localStorage.getItem(KEY) || '').split(' '));
document.querySelectorAll('figure').forEach(f => {{
  if (saved.has(f.dataset.file)) f.classList.add('bad');
  f.addEventListener('click', e => {{
    if (e.target.tagName === 'A') return;
    f.classList.toggle('bad');
    show();
  }});
}});
show();
</script>"""
open(os.path.join(HERE, "review.html"), "w").write(html)
print(f"wrote review.html: {title}")
