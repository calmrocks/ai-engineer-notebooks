---
pretty_name: Art. 50 deepfake golden set
license: other
license_name: per-image
license_link: LICENSE.md
task_categories:
- image-classification
tags:
- deepfake-detection
- ai-generated-images
- synthetic
- evaluation
size_categories:
- n<1K
configs:
- config_name: original
  default: true
  data_files:
  - split: test
    path: original/**
- config_name: social
  data_files:
  - split: test
    path: social/**
- config_name: screenshot
  data_files:
  - split: test
    path: screenshot/**
---

# Deepfake golden set for EU AI Act Art. 50(4), v0.2

> **Most images here are AI-generated and show things that never happened.** The collapsed landmarks, floods, closures
> and police cordons in the `fake_ai_generated/` folders are invented. They don't show real events, and say nothing
> about the real businesses and places in them. Don't share them as real photographs, and keep the AI label with any
> image you copy.

A small, hand-reviewed test set for one question: can a system find **undisclosed deepfakes**, meaning AI-made images
that resemble real places, objects or events and could pass as authentic? It belongs to a case study in
[ai-engineer-notebooks](https://github.com/calmrocks/ai-engineer-notebooks/tree/main/12-case-studies-and-capstone/04-deepfake-detection),
which has the scripts, the design and the evaluation.

## What's in it

| `method` | What it is | Images |
|---|---|---|
| `real` | Wikimedia Commons photos uploaded in 2025 or later | 68 |
| `A` | whole image generated from a description of a real photo | 68 |
| `C` | a real photo with one region changed by AI, the rest untouched | 67 |
| `D` | a real place, object, brand or event in an invented situation | 30 |

Each image comes in three versions, one per config: `original` (JPEG q95), `social` (JPEG q70, as a feed recompresses
it) and `screenshot` (the social version on a phone-sized canvas). All fakes come from one generator,
`gpt-image-2.5-sunburst-2026-09-08`.

```python
from datasets import load_dataset
ds = load_dataset("calmrocks/art50-deepfake-golden-set", "original", split="test")
ds[0]["image"], ds[0]["label"], ds[0]["method"]
```

Key columns: `label` (real or fake), `ai_generated` (no, in part, entirely), `real_entity` (shows something that exists),
`fiction` (evidently fictional, or evidently fake at a glance), `pair` (the photo a fake was made from), `prompt`, and
`sha256` of the file. A **violation** in the case study is `label = fake`, `real_entity = True`, `fiction = False`.

## What's left out

`withheld.csv` lists 38 images that the case study scored but that aren't here: photos of identifiable people, and
faces generated from a description of them. The photos can be fetched from Wikimedia Commons with
`fetch_real.py` in the repository. Scores computed on this dataset alone will therefore differ from the case study's.

## Limits

- Small: 233 images. Report ranges, not single numbers.
- One generator, so it says nothing about others.
- Every `D` image is 3:2, while the real photos have mixed shapes. Shape alone partly separates the two.
- The evaluation copies carry no metadata, so no AI mark is left in the files: that is what is being tested.
- Labels were set by one reviewer.
- For testing, not for training.

## Licenses

Each image has its own `license`, `author` and `source_page` in `metadata.csv`; see `LICENSE.md`. Use of the generated
images is also subject to [OpenAI's terms](https://openai.com/policies/row-terms-of-use/), which among other things
forbid presenting them as made by a human and using them to develop models that compete with OpenAI.

To have an image removed, open a discussion on this page.
