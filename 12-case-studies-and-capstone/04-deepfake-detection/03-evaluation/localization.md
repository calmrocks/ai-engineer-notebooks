# Localization detectors: plan, written before any score

The three detectors in `score.py` miss local edits (method C): AUC about 0.5. This adds two models built to find the
edited region, run on the same frozen golden set v0.2, with nothing tuned on it.

## Models

| Model | What it outputs | Where it runs | License |
|---|---|---|---|
| [TruFor](https://github.com/grip-unina/TruFor) (CVPR 2023), the authors' released weights | an integrity score in [0, 1] and a localization map | this machine's CPU | GRIP-UNINA: informational and nonprofit use only; weights are downloaded, never redistributed |
| [SIDA-7B](https://huggingface.co/saberzl/SIDA-7B) (CVPR 2025) | a class (real, full synthetic, tampered), and a mask when it says tampered | Colab GPU, `sida_colab.ipynb` | Llama 2 license (model card); the code repo states none |

TruFor is run with its own inference settings. SIDA is asked the exact question it was trained on: "Can you identify
if this image is real, full synthetic, or tampered image? Please mask the tampered regions if it is tampered."

## Scores, fixed now

- **TruFor p_fake:** its integrity score. Flag at 0.5, the authors' default.
- **SIDA p_fake:** 1 minus the softmax probability of "real" at its last [CLS] token, read from the same head its
  `evaluate` takes the argmax of. Flag when its predicted class is not "real" (the model's own decision).
- **Detection**, per version (original, social, screenshot): false alarms on the 100 real photos, share caught for
  A, C and D, and AUC of each method against the same real photos. 95% bootstrap ranges over photos, as in
  `report.py`.
- **Localization**, original copies of the 67 C edits only: the true edited region is where the C copy differs from
  its own photo's copy (mean absolute difference over channels above 16 of 255, after a 5 x 5 median filter to drop
  JPEG noise). Report pixel F1 and IoU of the model's mask (TruFor map at 0.5; SIDA's mask) against it, and the
  share of edits where the predicted mask overlaps the true region at all.

## What would count as an improvement

On original copies, C AUC whose 95% range lies above 0.5, with false alarms on real photos no higher than
OpenFake's 5% range allows (up to 10%). Anything else is reported as found, without moving the thresholds.

## Change to the SIDA plan (2026-12-25, before any SIDA score was seen)

The plan reads the class at the last [CLS] token SIDA writes. The public SIDA-7B doesn't write one: on the three real
photos tried, it answered in the style of its base model LISA ("Sure, it is [SEG].") and gave no class, a problem
[also reported in its repository](https://github.com/hzlsaber/SIDA/issues/16). So the class is now read the way SIDA's
own training and validation code reads it: the answer, [CLS] included, is part of the input, and the same head is
applied just before [CLS]. The question, the scores, the flag rule and the improvement criterion are unchanged.

One check is added before the golden set is scored: 60 images from SIDA's own validation set (20 per class). If fewer
than 48 are classified correctly, SIDA is reported as not reproducible here, not scored as a detector.

## Results: TruFor (added after scoring, thresholds unchanged)

All 813 copies scored (`scores_trufor.csv`; rerun the tables with `python localization_report.py`). OpenFake is
shown for comparison. By the criterion above, **TruFor is not an improvement**: its C AUC on originals is 0.44
(0.38-0.49), the whole range below 0.5.

| version | model | AUC | false alarms | caught A | caught C | caught D |
|---|---|---|---|---|---|---|
| original | TruFor | 0.40 (0.35-0.45) | 8% (3%-13%) | 3% (0%-7%) | 4% (0%-10%) | 7% (0%-17%) |
| original | OpenFake SwinV2 | 0.76 (0.72-0.79) | 5% (1%-10%) | 65% (54%-76%) | 4% (0%-10%) | 50% (33%-67%) |
| social | TruFor | 0.44 (0.38-0.49) | 10% (5%-16%) | 12% (5%-20%) | 10% (3%-18%) | 13% (3%-27%) |
| social | OpenFake SwinV2 | 0.69 (0.65-0.73) | 10% (5%-16%) | 53% (42%-64%) | 9% (3%-16%) | 30% (13%-47%) |
| screenshot | TruFor | 0.48 (0.44-0.53) | 13% (7%-20%) | 11% (4%-19%) | 9% (3%-16%) | 3% (0%-10%) |
| screenshot | OpenFake SwinV2 | 0.66 (0.61-0.70) | 8% (3%-13%) | 32% (22%-43%) | 9% (3%-16%) | 27% (10%-43%) |

AUC against the real photos, by method:

| version | model | A | C | D |
|---|---|---|---|---|
| original | TruFor | 0.38 (0.32-0.45) | 0.44 (0.38-0.49) | 0.37 (0.27-0.48) |
| original | OpenFake SwinV2 | 0.93 (0.89-0.96) | 0.50 (0.45-0.55) | 0.91 (0.86-0.96) |
| social | TruFor | 0.40 (0.32-0.47) | 0.46 (0.40-0.51) | 0.49 (0.38-0.61) |
| social | OpenFake SwinV2 | 0.81 (0.75-0.87) | 0.55 (0.50-0.60) | 0.70 (0.59-0.80) |
| screenshot | TruFor | 0.50 (0.44-0.55) | 0.46 (0.41-0.51) | 0.48 (0.36-0.60) |
| screenshot | OpenFake SwinV2 | 0.77 (0.70-0.83) | 0.51 (0.47-0.56) | 0.71 (0.61-0.81) |

Localization, C originals (TruFor map at 0.5):

| C edits | true edited area (median) | TruFor area flagged (median) | pixel F1 (mean) | IoU (mean) | any overlap |
|---|---|---|---|---|---|
| 67 | 20% | 2% | 0.09 | 0.05 | 96% |

- **Corrected on 2026-12-26, see below:** for C, the 0.44 comes from which photos are compared, and the edited area is
  larger than the table says.
- Below 0.5 on originals for every method: real photos score higher than fakes. A likely reason, not tested here:
  TruFor looks for breaks in camera and compression traces, and our real photos are camera JPEGs, while the fakes
  come out of a generator with no such history to break.
- Its maps almost always touch the edited region but cover little of it (F1 0.09). The reference mask is rough.

## Corrections (2026-12-26)

Two readings above were wrong. The scores and tables are unchanged; `python blending-control/published_edits.py` prints
the numbers below.

- **TruFor is at chance on C, not below it.** Against the 67 photos the edits were made from, the C AUC on originals is
  0.51 (0.47-0.55). It's 0.29 against the other 33 real photos, which score higher (median 0.25, against 0.13), and that
  pulls the figure for all 100 down to 0.44. TruFor still isn't an improvement by the criterion above.
- **The edits are larger than reported.** `paste_back` gives the exact pasted area: a median of 32% of the image, not
  20%, and more than half of it in 19 of 67. The difference between the two copies misses the parts that changed little.
  We had put the 20% down to the edit model changing the whole image slightly, but outside the pasted area the
  composite keeps the photo's own pixels. Against the exact mask, F1 is 0.10 and IoU 0.06.

Why TruFor misses these edits is tested in [blending-control](blending-control/).

## Results: SIDA-7B (2026-12-26, thresholds unchanged)

All 699 public copies scored (`scores_sida.csv`). The 38 withheld images can't be scored on Colab, so every model below
is measured on the same 233 images: 68 real photos, 68 A, 67 C and 30 D. `python localization_report.py` prints the
tables for all three versions.

The check passed: 59 of 60 of SIDA's own validation images right, mean mask IoU 0.57 on the tampered ones it caught. So
the model is loaded and read correctly. By the criterion above, **SIDA is not an improvement**: its C AUC on originals is
0.52 (0.47-0.56), a range that includes 0.5. Against the 67 photos the edits were made from it's 0.51 (0.46-0.55).

AUC on originals, by method:

| version | model | A | C | D |
|---|---|---|---|---|
| original | OpenFake SwinV2 | 0.94 (0.89-0.97) | 0.55 (0.51-0.60) | 0.93 (0.87-0.97) |
| original | slope-scope (CLIP) | 0.86 (0.81-0.91) | 0.52 (0.49-0.56) | 0.93 (0.88-0.97) |
| original | CNNDetection (2020) | 0.51 (0.46-0.56) | 0.54 (0.51-0.58) | 0.72 (0.61-0.83) |
| original | TruFor | 0.42 (0.34-0.49) | 0.50 (0.46-0.55) | 0.43 (0.31-0.56) |
| original | SIDA-7B | 0.48 (0.42-0.54) | 0.52 (0.47-0.56) | 0.33 (0.22-0.45) |

Share flagged on originals, each model by its own rule (SIDA: predicted class is not "real"):

| version | model | false alarms | caught A | caught C | caught D |
|---|---|---|---|---|---|
| original | OpenFake SwinV2 | 3% (0%-7%) | 63% (51%-74%) | 4% (0%-10%) | 50% (33%-67%) |
| original | slope-scope (CLIP) | 21% (12%-31%) | 71% (60%-81%) | 19% (10%-28%) | 87% (73%-97%) |
| original | CNNDetection (2020) | 1% (0%-4%) | 0% (0%-0%) | 1% (0%-4%) | 0% (0%-0%) |
| original | TruFor | 3% (0%-7%) | 1% (0%-4%) | 4% (0%-10%) | 7% (0%-17%) |
| original | SIDA-7B | 4% (0%-10%) | 9% (3%-16%) | 7% (1%-13%) | 3% (0%-10%) |

- **It doesn't find whole-image fakes either:** A 0.48, and D 0.33 (0.22-0.45), where real photos score higher than
  the fakes.
- **A different threshold wouldn't help on C.** An AUC at 0.5 means its scores carry no usable order there.
- **Masks:** it called 1 of the 67 edits "tampered", so only that one has a mask, with IoU 0.08.
- **Screenshots set it off, real or not:** it flags 22% (13%-32%) of real photos and 18% (9%-27%) of C edits.
- Near-perfect on its own data and at chance on ours points to what it was trained on: other generators and other edits.
  Which difference matters isn't tested here.
