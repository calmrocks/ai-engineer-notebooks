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
