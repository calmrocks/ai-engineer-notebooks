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
| **C. Local edit** | most of the real photo is kept, one thing changes: smoke on a landmark, a flag in a crowd, new text on a sign | "99% real", the hardest and most common real-world fake | yes |
| **D. Invented event** | no paired photo: an event that didn't happen, e.g. "Sydney Opera House on fire" | a real entity in a fake event: exactly what Art. 50(4) is about | yes, prompts written and reviewed by hand |
| **E. Fakes in the wild** | images debunked by fact-checkers (AFP, Snopes) | the distribution a platform actually sees | no: copyright, and labels aren't always certain |

**Generators:** Grok Imagine 2.0 (xAI) and GPT Image 2.5 (OpenAI), each its
own group. Neither has to be unseen: OpenFake has older versions of both
families (Aurora and grok-2-image; gpt-image-1, 1.5 and 2), so these measure
whether a detector still recognises a family after a version change.

## Pipeline

```
0. collect_real   Commons photos, filtered, reviewed by hand              done: 100 photos
1. check_real     VLM: does the frame show what the source says?       → flags for human review
2. prompts        A: VLM caption, no names of people
                  C: VLM edit instruction ("add black smoke above the tower")
                  D: event prompts from per-category templates
                  → pause: prompts reviewed by hand
3. generate       each photo × each generator × each method
                  the API's file is saved byte for byte, untouched
                  logged: model, parameters, prompt, cost, time, refusals
4. review_fakes   by hand: drop failed, refused, and any fake with an identifiable face;
                  re-label real_entity (the caption said Liberty Bell; the fake may show any bell)
5. provenance     read every original file: C2PA manifest, IPTC DigitalSourceType, EXIF
6. platform       the same transforms on every image, real and fake alike:
                  normalised original / JPEG q70 at 1080 px / screenshot
7. manifest       final list: file, pair id, method, generator, transform, labels, SHA-256,
                  plus a dataset card
```

Steps 1 and 2 run on Groq (`qwen/qwen3.8-27b`). The free tier allows 8,000
tokens a minute, about 4 images a minute at 1024 px or 15 at 512 px.

### Don't leak the label through the format

A real photo and a fake differ in more than being AI. If any of these
differences survive, a model can score well by reading the format instead of
the picture:

| Difference | Real | Fake | Fix |
|---|---|---|---|
| resolution | 12–40 MP | 1–2 MP | every evaluation copy resized to the same long sides |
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
| real | near-duplicates (burst shots of one scene) | perceptual hash; keep one of each close pair |
| real | does the frame show the source? | `check_real`; disagreements go to a human |
| prompts | no names of people | match against the names in the manifest and the source categories, plus a VLM pass |
| generate | file opens; not blank or one colour; aspect ratio close to the photo's; not a refusal placeholder | code |
| generate | identifiable faces | face detection; every hit goes to a human, since a generator can draw someone real by accident |
| generate (A) | is the subject there? | VLM: "is the Liberty Bell in this image?"; the answer sets the fake's `real_entity` |
| edit (C) | did anything change, and how much? | pixel diff against the photo: the changed area should be small but not zero |
| platform | were the transforms applied? | size, EXIF empty, JPEG quality |

### 2. By hand

1. **Prompts**, before anything is generated: a bad prompt costs money and
   yields nothing usable.
2. **Every fake** on the click-to-reject review page (about 280, half an
   hour). The review also sets `real_entity` and `fiction` for the fakes.
3. **A 10% sample** of the final manifest, rechecked. If several labels in
   one category are wrong, that whole category is reviewed again.

Photos rejected in review go into `rejected.txt` (one Commons URL per line,
with the reason) and are never picked again.

### 3. On the whole set

1. **Leak test.** Train a small classifier on format features only (width,
   height, file size, JPEG quantisation tables, EXIF present) to tell real
   from fake, once per platform transform. If it beats chance clearly, the
   format gives the label away, and a detector's score can't be trusted.
   The result goes into the evaluation notebook.
2. **Balance and completeness.** Real and fake counts per category are
   similar, every photo has all its pairs, and author and license are filled
   in for every row.
3. **Freeze and version.** The manifest records a SHA-256 per file, and the
   set gets a version (v0.1). Once evaluation starts, the set doesn't change:
   editing data after seeing results makes the scores meaningless. A change
   means a new version with a changelog.

`qa.py` runs the automatic checks after each step and writes `qa_report.md`
with a pass or fail per check. A failing check blocks the next step unless
the report records a reason for overriding it.

## Size and cost

| Part | Images | Cost |
|---|---|---|
| A: 74 photos × 2 generators | 148 | about $4 |
| C: 74 photos × 1 edit | 74 | about $3 |
| D: 30 events × 2 generators | 60 | about $2 |
| check and captions (Groq) | about 250 calls | free tier |
| **Total** | **about 280 fakes + 100 real, each in 3 platform versions** | **about $10** |

Prices are from the xAI and OpenAI pricing pages in November 2026: Grok
Imagine 2.0 is $0.04 per image; GPT Image is billed per token, about $0.013
at medium quality and 1024×1024.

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
collect_real.py      step 0                         (done)
make_review.py       the click-to-reject review page (done)
fetch_real.py        download the photos in manifest.csv again (planned)
check_real.py        step 1                         (planned)
prompts.py           step 2                         (planned)
generate.py          step 3                         (planned)
platform.py          steps 5 and 6                  (planned)
qa.py                the automatic checks           (planned)
real/<category>/     downloaded photos    (not committed)
fake/<method>/       generated images     (not committed)
platform/            evaluation copies    (not committed)
```

Only the manifest and scripts are committed. The photos are fetched again by
title from the manifest (`fetch_real.py`, planned). Re-running
`collect_real.py` from scratch would pick different, newer photos, since it
takes the newest uploads.
