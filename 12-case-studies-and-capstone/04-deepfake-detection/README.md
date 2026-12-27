# Case study D: deepfake detection for EU AI Act Art. 50(4)

A platform must label undisclosed deepfakes: AI-generated images that resemble
real persons, objects, places, entities or events, unless they're evident
fiction. This case study asks which system can make that call, and how well it
holds up off the dataset it was trained on.

It has three parts and an open question:

| Part | What it is | Status |
|---|---|---|
| [01 — Walkthrough](01-walkthrough.ipynb) [![Open In Colab](https://colab.research.google.com/assets/colab-badge.svg)](https://colab.research.google.com/github/calmrocks/ai-engineer-notebooks/blob/main/12-case-studies-and-capstone/04-deepfake-detection/01-walkthrough.ipynb) | The proof of concept: off-the-shelf detectors, a VLM, a provenance check and a hybrid, walked through ten hand-picked OpenFake cases, then pointed at any image you give it | done |
| [02 — Golden set](02-golden-set/) | The data pipeline: real photos from 2025 on; fakes from newer generator versions, made three ways (from a caption, a local edit of the photo, an invented event); platform copies (re-encoded, resized, screenshotted); and quality checks at every step. Scripts, not a notebook: it runs once, costs money and pauses for human review | v0.2 frozen: 100 real photos, 171 fakes, 813 copies; [design](02-golden-set/README.md) |
| [03 — Evaluation](03-evaluation/evaluation.ipynb) [![Open In Colab](https://colab.research.google.com/assets/colab-badge.svg)](https://colab.research.google.com/github/calmrocks/ai-engineer-notebooks/blob/main/12-case-studies-and-capstone/04-deepfake-detection/03-evaluation/evaluation.ipynb) | Every system measured on the golden set, split by how the fake was made, by Art. 50(4) category, and original vs platform copy. Reads saved scores, so it needs no GPU or API key; one step downloads the images and scores some again to check | detectors done on all 813 copies, VLM and the three systems on the 271 originals only; tables in [results.md](03-evaluation/results.md) |
| [**Open question: edits that blend in**](03-evaluation/blending-control/) | Every detector tested is at or near chance on local AI edits of real photos. A controlled experiment with TruFor looks for the reason: resizing, the generator, or how well the edit blends in. **Start here if you came for local-edit detection** | TruFor done on 67 photos; SIDA-7B scored on the published edits, also at chance; ideas welcome |

## Why a golden set

The walkthrough scores its systems on OpenFake's test split, which comes from
the same generators, real-photo sources and captioning as the detectors'
training data. That's an upper bound, not what a platform sees. The golden set
changes three things at once, so each can be measured on its own:

- **a newer generator version:** GPT Image 2.5, from a family the
  detectors know only in older versions (gpt-image-1, 1.5 and 2);
- **new real photos:** Wikimedia Commons photos taken in 2025 or later, not
  LAION or Pexels;
- **platform copies:** the same images after the compression and resizing an
  upload goes through, which also strips C2PA and IPTC metadata.

## Data and licenses

- OpenFake (part 01) is CC BY-NC 4.0: the notebook downloads a few rows for
  local use and never redistributes them.
- The real photos (part 02) are CC0, CC BY or CC BY-SA, with author and
  license per photo in `02-golden-set/manifest.csv`. Only the manifest and
  scripts are committed; the images are regenerated from it.
- No deepfakes of real people are generated: people, politicians and private
  persons are measured only on the "does it show a real person" half.
