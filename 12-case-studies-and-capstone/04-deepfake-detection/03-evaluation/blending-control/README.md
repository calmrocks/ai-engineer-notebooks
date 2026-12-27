# Can TruFor find an AI edit that blends in?

**Question:** a photo has one region changed by an AI model, and the change continues the scene and has a soft edge.
Nobody has the original. What can still find the edit?

[TruFor](https://github.com/grip-unina/TruFor) (CVPR 2023), a detector made for spliced images, was at chance on our
67 AI edits. This experiment looks for the reason. Our first guess, that shrinking the photos had erased the
traces TruFor needs, turned out not to be the main cause.

![TruFor on one photo: it finds a pasted region with a hard edge, and misses the same region when the edge is soft, both for another photo and for an AI edit](example.jpg)

*Red is where TruFor sees a manipulation, green is the region that was pasted. This photo was picked because it shows
the effect clearly; the averages over 67 photos are below.*

## Result

Every image went through the same steps as our test set: shrink the photo to about 1 MP, paste, resize to 1024 px,
save as JPEG q95. The pasted region covers 12% of the frame. AUC is against the same 67 photos without a paste;
0.5 is chance.

| What was pasted | Hard edge | Soft edge |
|---|---|---|
| another camera's photo | 0.99 (0.97 to 1.00) | 0.69 (0.62 to 0.75) |
| the AI model's version of that other photo | 1.00 (0.99 to 1.00) | 0.71 (0.64 to 0.78) |
| **the AI edit of this photo, in its place** | 0.64 (0.58 to 0.70) | **0.53 (0.50 to 0.57)** |

- **TruFor works here.** With a hard edge and no resizing it finds every splice (AUC 1.00).
- **Shrinking isn't the main reason.** After it, hard-edged splices are still found. Soft-edged ones drop from 0.75 to
  0.69, a change of -0.06 (-0.15 to 0.02), so a small effect is possible.
- **The generator isn't the reason either.** With the same content in the same place, its pixels score like camera
  pixels.
- **Two things lower the score:** a soft edge, and content that continues the scene. Together they bring TruFor to chance.

On a photo that was never shrunk, the soft-edged AI edit is found more often (0.89 when enlarged to fit). The photo's
own pixels, shrunk and enlarged the same way, also score 0.89. So TruFor reacts to the change in resolution there, not
to AI.

All conditions are in [results.csv](results.csv), the comparisons with their ranges in [differences.csv](differences.csv).

## What we'd like to know

- Is there a signal left when the edit blends in, the photo has been resized and saved again, and there's no original
  to compare with?
- Which open model should be tested next on these images?
- Did we miss an explanation?

An [issue](https://github.com/calmrocks/ai-engineer-notebooks/issues) is a good place for an answer. The test images are
on [Hugging Face](https://huggingface.co/datasets/calmrocks/art50-deepfake-golden-set); the local edits are the rows with
`method` = `C`.

## What else was tried on the 67 published edits

| Model | Result on the original copies |
|---|---|
| OpenFake SwinV2 | AUC 0.50 (0.45 to 0.55) |
| slope-scope (CLIP) | AUC 0.47 (0.41 to 0.51) |
| CNNDetection (2020) | AUC 0.55 (0.51 to 0.60) |
| a vision-language model (qwen3.8-27b) | AUC 0.58 (0.52 to 0.63) |
| TruFor | AUC 0.44 (0.38 to 0.49); 0.51 (0.47 to 0.55) against the edits' own photos, see below |
| SIDA-7B | AUC 0.52 (0.47 to 0.56) against the 68 public real photos; 0.51 (0.46 to 0.55) against the edits' own photos. 59 of 60 right on its own validation images |

The first four are from [results.md](../results.md), the plan for TruFor and SIDA is in
[localization.md](../localization.md).

## Two corrections to our TruFor results

- **It's at chance, not below it.** The published 0.44 compares 67 edits with all 100 real photos. Against the 67
  photos they were made from, it's 0.51. The other 33 photos happen to score higher (median 0.25, against 0.13).
- **Many of the edits aren't small.** The pasted area has a median of 32% of the frame, not 20%, and is more than half
  of it in 19 of 67. Against this exact mask TruFor's pixel F1 is 0.10.

## Limits

- One generator (GPT Image 2.5), 67 photos, one size of region, one feather radius. Many comparisons without a
  correction, so treat it as exploratory.
- The pasted regions here are irregular shapes of equal size, not the regions of the published edits. Some contain only
  part of the edit, and some look almost like the original.
- A hard edge around unrelated content is also easy to see. The experiment can't tell how much TruFor uses the visible
  border and how much the noise under it.
- Nothing here was tuned on these images, and TruFor was used with its default threshold.

## Run it

These two need only the files in this folder and `../scores_trufor.csv`:

```bash
python analyse.py            # the AUCs, from the saved scores
python published_edits.py    # the two corrections
```

Building the images again needs the full-size photos and the generator's raw files, which aren't published. The steps
are `build.py`, `score_images.py`, `analyse.py`; the plan, written before the first score, is in [design.md](design.md).

| File | What it is |
|---|---|
| `photos.csv` | the 67 photos, the photo pasted into each, and whether the file came straight from a camera |
| `scores.csv` | TruFor's score for each of the 2,613 images |
| `published_edits.csv` | pasted area and overlap for the 67 published edits |

Photos in the example: [honey fungus in a basket](https://commons.wikimedia.org/wiki/File:Honey_fungus_in_basket_2026_G2.jpg)
by George Chernilevsky, [CC BY 4.0](https://creativecommons.org/licenses/by/4.0/), cropped, resized and changed: regions
were pasted in, and the snow is AI-generated. The aircraft is from a
[U.S. Air Force photo](https://commons.wikimedia.org/wiki/File:New_Air_Force_One_stops_at_RAF_Mildenhall_(9803486).jpg)
by Airman 1st Class Chloe Masey, public domain.
