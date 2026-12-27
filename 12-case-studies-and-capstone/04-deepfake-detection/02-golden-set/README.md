# Deepfake golden set

A golden set for Case study D ([walkthrough](../01-walkthrough.ipynb)) that
the detectors haven't been trained on. OpenFake's test split is from the same
distribution the detectors were trained on (same generators, same real-photo
sources, same captioning), so scores there are an upper bound, not what you'd
see on a platform.

## What it measures

The measurement is split in two, so no deepfakes of real people are needed:

| Question | Measured on | Who answers it |
|---|---|---|
| Is it AI-generated? (condition 1) | real photos + fakes made from them | detectors, VLM |
| Does it show a real person, place, object, entity or event, and is it evident fiction? (condition 2) | real photos of real things, fakes of real things, fiction | VLM |

Every image gets three gold labels: `label` (`real`/`fake`, from how it was
made), `real_entity` and `fiction` (checked by hand).

## How the fakes are made

| Method | How | What it tests | Used? |
|---|---|---|---|
| **A. Caption to image** | real photo → VLM caption → a generator draws a new image at the same aspect ratio | a fully generated image | yes: the baseline |
| **B. Redraw from the photo** | the real photo itself goes to the generator, which redraws it | same content, only the generator's fingerprint differs | optional: mostly overlaps with A |
| **C. Local edit** | most of the real photo is kept, one thing changes: smoke on a landmark, a flag in a crowd, new text on a sign. The model redraws the whole frame and doesn't keep to the mask (in the first test most of the smoke fell outside it), so the output is compared with the photo and only the regions that clearly changed, plus the box, are pasted back: every other pixel stays real (two thirds of the frame in that test, and a median of 68% over the 67 edits kept) | a mostly real photo, the hardest kind for the detectors here | yes |
| **D. Invented event** | no paired photo: an event that didn't happen, e.g. "Sydney Opera House on fire" | a real entity in a fake event: exactly what Art. 50(4) is about | yes, prompts written and reviewed by hand |
| **E. Fakes in the wild** | images debunked by fact-checkers (AFP, Snopes) | the distribution a platform actually sees | no: copyright, and labels aren't always certain |

**Generator:** OpenAI's GPT Image 2.5, pinned to the snapshot
`gpt-image-2.5-sunburst-2026-09-08`, at medium quality, through the Batch
API (half price, results within 24 hours). It doesn't have to be unseen:
OpenFake has the older gpt-image-1, 1.5 and 2, so it measures whether a
detector still recognises a family after a version change. Every fake is
about 1 MP at its photo's aspect ratio (both sides divisible by 16, as the
API requires).

## Pipeline

```
0. collect_real   Commons photos, filtered, reviewed by hand              done: 100 photos
1+2. prompts      one VLM call per photo (prompts.py):
                  does the frame show what the source says?          → flags for human review
                  A: a caption, no names of people
                  C: an edit instruction ("add black smoke above the tower") and a box for the mask
                  D: event prompts written by hand (events.csv)
                  → pause: photos and prompts reviewed by hand (make_review.py --prompts)
3. generate       each photo × each generator × each method
                  the API's file is saved byte for byte, untouched
                  logged: model, parameters, prompt, cost, time, refusals
4. review_fakes   by hand (make_review.py --fakes): drop failed, refused, and any fake with an identifiable face;
                  re-label real_entity (the caption said Liberty Bell; the fake may show any bell)
                  and fiction → fake_labels.csv
5. provenance     read the file a platform would receive: C2PA manifest, IPTC DigitalSourceType, EXIF
                  (make_platform.py → platform/provenance.csv)
6. platform       the same transforms on every image, real and fake alike (make_platform.py):
                  original (q95) / social (q70, 4:2:0) / screenshot on a phone screen, all cropped to a
                  standard shape at long side 1024
7. manifest       leak_test.py, then freeze.py → golden_set_v0.2.csv: one row per copy with its labels,
                  method, version, SHA-256 of the copy and of the original file, and the marks the original carried
```

Steps 1 and 2 run on Groq (`qwen/qwen3.8-27b`) at temperature 0: at 0.2 it
described one plain photo as "a collage of three photographs" two runs out of
three. The free tier allows 1,000 output tokens a minute and counts each
request's `max_tokens` against it, so with 600 reserved per photo the 100
photos take about 90 minutes.

Temperature 0 has its own failure: given open-ended examples, two thirds of the
first edits were a red CLOSED sign or a big orange fire, and review rejected
most of them as obvious. So `prompts.py --edits` gives each photo one of eight
edit types in turn (remove an object, change existing text, add a vehicle, a
cordon, flood water, subtle damage, a placard in a crowd, changed conditions;
plus a small fire for `crisis` only), bans warning signs, and asks for a change
that's easy to miss at first glance. The first version of each rewritten edit
stays in `prompts.jsonl` as `edit_v1`.

### Don't leak the label through the format

A real photo and a fake differ in more than being AI. If any of these
differences survive, a model can score well by reading the format instead of
the picture:

| Difference | Real | Fake | Fix |
|---|---|---|---|
| resolution | 12–40 MP | 1–2 MP | every evaluation copy resized to long side 1024: the smallest long side of any fake, so nothing is scaled up (fakes scaled up while photos are scaled down would leave a resampling trace) |
| shape | camera ratios (4:3, 3:2, 16:9) | close to them, not exact: 4:3 comes out as 1184×880 | every copy centre-cropped to the nearest standard shape, a fake to the shape of its own photo. Found by the leak test: a height of 761 instead of 768 gave fakes away |
| colour | often Display P3 (iPhones) | sRGB | every copy converted to sRGB |
| EXIF | camera make and model | none | stripped from every evaluation copy; the original files are kept for the provenance check (D) only |
| encoding | camera JPEG | PNG or WebP | every evaluation copy re-encoded as JPEG |
| content | a real scene | drawn from a caption | method A pairs each fake with its photo, so content is roughly matched |

So the "original" condition is also normalised: a camera file is never
compared directly with a generator file.

## Quality checks

Three gates: automatic checks after every step, human review at the points
that matter, and checks on the whole set at the end.

### 1. Automatic, after every step

| Step | Check | How |
|---|---|---|
| real | photos present and unchanged | SHA-1 per photo in `manifest.csv` |
| real | near-duplicates (burst shots of one scene) | perceptual hash; keep one of each close pair |
| real | does the frame show the source? | `check_real`; disagreements go to a human |
| prompts | no names of people | match against the people and politicians categories (full name or surname). Not the photographers: "The White House" and "Bryan Berlin" matched landmarks and cities |
| generate | every expected fake exists; file opens; 0.8–1.7 MP; not one colour; aspect ratio within 3% | code |
| generate | the raw A and D files carry C2PA and the IPTC AI term | code (C composites carry none, like a real paste-back) |
| generate | solid black rectangles: the model sometimes returns the masked region painted black (16 of 112 edits with a black mask, 2 of 7 with the photo as mask, 0 of 3 with no mask) | `black_blocks` in `fake/log.csv`, then by eye; redo with `NO_MASK=1` |
| generate | identifiable faces | OpenCV face detection (for C, only faces in the edited region); every hit goes to a human, since a generator can draw someone real by accident |
| generate (A) | is the subject there? | VLM: "is the Liberty Bell in this image?"; the answer sets the fake's `real_entity` |
| edit (C) | did anything change, and how much? | pixel diff against the photo: 0.3% to 50% of the frame |
| platform | were the transforms applied? | three versions per image, hashes, size, no EXIF/ICC/XMP/C2PA, JPEG quality read from the quantisation table |

### 2. By hand

1. **Prompts**, before anything is generated: a bad prompt costs money and
   yields nothing usable.
2. **Every fake** on the click-to-reject review page (about 180, twenty
   minutes). The review also sets `real_entity` and `fiction` for the fakes.
3. **A 10% sample** of the final manifest, rechecked. If several labels in
   one category are wrong, that whole category is reviewed again.

Photos rejected in review go into `rejected.txt` (one Commons URL per line,
with the reason) and are never picked again.

### 3. On the whole set

1. **Leak test.** Train a small classifier on format features only (width,
   height, file size, JPEG quantisation tables, EXIF present) to tell real
   from fake, once per platform transform. If it beats chance clearly, the
   format gives the label away, and a detector's score can't be trusted.
   Done (`leak_test.py`, results in `leak_test.csv`). Before the crop to
   standard shapes, shape alone told real from fake with AUC 0.79. After it,
   A and C are at or near chance. **Known limit:** all 30 method D fakes are
   3:2, so against all photos their shape still gives AUC 0.77; against the
   27 real 3:2 photos it doesn't.
2. **Balance and completeness.** Real and fake counts per category are
   similar, every photo has all its pairs, and author and license are filled
   in for every row.
3. **Freeze and version.** The manifest records a SHA-256 per file, and the
   set gets a version. Once evaluation starts, the set doesn't change:
   editing data after seeing results makes the scores meaningless. A change
   means a new version with a changelog.

**Changelog**

- **v0.2** (2026-12-13): 271 images (100 real, 171 fake: A 74, C 67, D 30), 813
  copies. Dropped C-events-000, C-events-003 and C-fiction-002: more edited
  photos of identifiable people, missed in v0.1 and found while preparing the
  public dataset. Dropped for that reason, not for their scores. Every other
  file and label is unchanged. The 10% recheck is still open.
- **v0.1** (2026-12-11): 274 images (100 real, 174 fake: A 74, C 70, D 30), 822
  copies. C-events-002 and C-events-004 were dropped before the freeze: edited
  photos of real, identifiable people. The 10% recheck of the final labels (2.3
  above) hasn't been done for this version.

`qa.py` runs the automatic checks after each step and writes `qa_report.md`
with PASS, FAIL, REVIEW (hits for a person to look at) or SKIP per check. A
failing check blocks the next step unless `qa_overrides.txt` records a reason
for overriding that hit.

Provenance found one surprise: a real Nikon photo carries a C2PA manifest
(signed by Adobe Bridge). C2PA says who signed what, not "AI"; only the IPTC
`trainedAlgorithmicMedia` term does, and only the A and D raw files have it.

## Size and cost

| Part | Images | Cost (batch) |
|---|---|---|
| A: 74 photos | 74 | about $0.50 |
| C: 74 photos, each with its photo as input | 74 | about $0.90 |
| D: 30 events | 30 | about $0.20 |
| test images, retries and rejects (+30%) | | about $0.50 |
| check and captions (Groq) | 100 calls | free tier |
| **Total** | **about 180 fakes + 100 real, each in 3 platform versions** | **about $2–5** |

From the OpenAI pricing page (November 2026): GPT Image 2.5 image output is
$30 per 1M tokens and image input $8, both halved in the Batch API; a
1024×1024 medium image is about $0.013 at standard prices (a third-party
estimate: OpenAI publishes a calculator, not a table). `fake/log.csv`
records the real cost of every request from its token counts.

## Categories

Art. 50(4) defines a deepfake as content that resembles existing "persons,
objects, places, entities or events", so each gets a category, plus the
controls a platform needs:

| Category | Shows | `real_entity` | Paired fakes? |
|---|---|---|---|
| `people` | non-political public figures | True | no, generators refuse them and we wouldn't make them |
| `politicians` | heads of government and EU leaders | True | no: only for the "is it a real person" half |
| `places` | landmarks | True | yes |
| `objects` | specific famous objects (Venus de Milo, Air Force One) | True | yes |
| `entities` | clubs, brands, stores | True | yes |
| `events` | 2026 World Cup, 2026 Winter Olympics, 2026 protests | True | yes |
| `crisis` | fires, police operations, crashes: the scenes a fake "breaking news" image shows | True | yes, the most harmful kind |
| `private` | real but unknown people in the street | `private` | no |
| `fiction` | cosplay, carnival costumes, murals: evident fiction | False | yes |
| `everyday`, `nature` | no identifiable entity | False | yes |

`private` is its own value on purpose: a deepfake of a real private person is a
deepfake under Art. 50(4), but no reviewer and no model can tell a real
stranger from an invented one. It measures what the VLM says, not what's right.

**Out of scope, on purpose:** non-consensual intimate deepfakes and child
sexual abuse material. They're the content platforms must act on first
(criminal under Directive (EU) 2024/1385 and illegal content under the DSA),
but no golden set should hold them: production systems use hash matching
(e.g. StopNCII) and dedicated classifiers run by trust-and-safety teams.
AI-generated *text* (Art. 50(4)'s second paragraph) and fake screenshots of
news sites or social posts are also left out of this set.

## Publishing

The real photos are CC0, CC BY or CC BY-SA and can be republished with the
attribution in `manifest.csv`. Both generators' terms give the outputs to the
user. One exception: fakes of **real places in invented crises** (method D in
the `crisis` and `places` categories) are the most useful test cases and the
easiest to misuse, so a published version ships their prompts and the script,
not the images.

## Layout

```
manifest.csv         one row per real photo: source, author, license, dates, category
rejected.txt         Commons pages rejected in review, never picked again
prompts.jsonl        steps 1-2 output: per photo, what it shows, caption, edit, edit box
events.csv           method D prompts, written by hand
skip.txt             photos or single fakes left out of generation, with the reason
rejected_fakes.txt   fakes rejected in review, with the reason; `generate.py reject` moves them aside to be redone
fake_labels.csv      step 4: each fake's real_entity and fiction, set by hand in review (make_review.py --fakes)
collect_real.py      step 0 (records each photo's SHA-1 in the manifest)
prompts.py           steps 1-2 (Groq)
generate.py          step 3 (OpenAI Batch API; `sync` for a few test images at full price)
make_review.py       click-to-reject review pages: photos, --prompts, --fakes
fetch_real.py        download the photos in manifest.csv again, the revision with the recorded SHA-1
make_platform.py     steps 5 and 6 (not platform.py: that name hides Python's own platform module)
qa.py                the automatic checks; needs "opencv-python-headless<5" for faces
qa_overrides.txt     failing QA hits that were checked and accepted, with the reason
qa_report.md         the last QA run
real/<category>/     downloaded photos              (not committed)
fake/raw/            every API answer, byte for byte (not committed)
fake/<A|C|D>/        the fakes used for evaluation  (not committed)
fake/rejected/       fakes rejected in review, kept  (not committed)
fake/log.csv         per request: tokens, cost, C2PA/IPTC marks, errors (not committed)
fake/batches/        batch input files and batch ids (not committed)
leak_test.py         step 7: can the format alone tell real from fake? → leak_test.csv
freeze.py            step 7: write or --check the frozen manifest
golden_set_v0.2.csv  the frozen set that part 03 scores
platform/            evaluation copies, index.csv, provenance.csv (not committed)
```

Only the manifest and scripts are committed. The photos are fetched again by
title from the manifest (`fetch_real.py`). Re-running
`collect_real.py` from scratch would pick different, newer photos, since it
takes the newest uploads.
