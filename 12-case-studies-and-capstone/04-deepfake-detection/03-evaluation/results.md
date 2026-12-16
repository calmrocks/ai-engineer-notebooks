# Results on the golden set v0.2

Written by `report.py`. Ranges are 95% bootstrap intervals over photos.

## Coverage

| version | images | detectors done | VLM done | VLM gave no p_fake |
|---|---|---|---|---|
| original | 271 | 271 | 271 | 0 |
| social | 271 | 271 | 0 | 0 |
| screenshot | 271 | 271 | 0 | 0 |

## Is it AI-generated?

Caught: fakes scored 0.5 or more. False alarms: real photos scored 0.5 or more.

| version | model | AUC | false alarms | caught A | caught C | caught D |
|---|---|---|---|---|---|---|
| original | OpenFake SwinV2 | 0.76 (0.72-0.79) | 5% (1%-10%) | 65% (54%-76%) | 4% (0%-10%) | 50% (33%-67%) |
| original | slope-scope (CLIP) | 0.70 (0.66-0.74) | 29% (20%-38%) | 73% (62%-82%) | 19% (10%-28%) | 87% (73%-97%) |
| original | CNNDetection (2020) | 0.57 (0.53-0.61) | 1% (0%-3%) | 0% (0%-0%) | 1% (0%-4%) | 0% (0%-0%) |
| original | VLM (qwen3.8-27b) | 0.56 (0.51-0.61) | 10% (4%-16%) | 16% (8%-26%) | 21% (12%-31%) | 47% (30%-63%) |
| social | OpenFake SwinV2 | 0.69 (0.65-0.73) | 10% (5%-16%) | 53% (42%-64%) | 9% (3%-16%) | 30% (13%-47%) |
| social | slope-scope (CLIP) | 0.68 (0.64-0.72) | 16% (9%-23%) | 57% (46%-68%) | 13% (6%-22%) | 60% (43%-77%) |
| social | CNNDetection (2020) | 0.53 (0.49-0.57) | 0% (0%-0%) | 0% (0%-0%) | 0% (0%-0%) | 0% (0%-0%) |
| screenshot | OpenFake SwinV2 | 0.66 (0.61-0.70) | 8% (3%-13%) | 32% (22%-43%) | 9% (3%-16%) | 27% (10%-43%) |
| screenshot | slope-scope (CLIP) | 0.68 (0.64-0.72) | 1% (0%-3%) | 18% (9%-27%) | 1% (0%-4%) | 20% (7%-33%) |
| screenshot | CNNDetection (2020) | 0.59 (0.55-0.63) | 0% (0%-0%) | 0% (0%-0%) | 0% (0%-0%) | 0% (0%-0%) |

AUC per method against the same real photos (0.5 is chance):

| version | model | A | C | D |
|---|---|---|---|---|
| original | OpenFake SwinV2 | 0.93 (0.89-0.96) | 0.50 (0.45-0.55) | 0.91 (0.86-0.96) |
| original | slope-scope (CLIP) | 0.83 (0.78-0.88) | 0.47 (0.41-0.51) | 0.90 (0.84-0.95) |
| original | CNNDetection (2020) | 0.52 (0.47-0.57) | 0.55 (0.51-0.60) | 0.73 (0.62-0.83) |
| original | VLM (qwen3.8-27b) | 0.51 (0.44-0.57) | 0.58 (0.52-0.63) | 0.65 (0.54-0.76) |
| social | OpenFake SwinV2 | 0.81 (0.75-0.87) | 0.55 (0.50-0.60) | 0.70 (0.59-0.80) |
| social | slope-scope (CLIP) | 0.80 (0.75-0.85) | 0.50 (0.45-0.54) | 0.81 (0.73-0.89) |
| social | CNNDetection (2020) | 0.48 (0.43-0.53) | 0.54 (0.50-0.58) | 0.63 (0.52-0.72) |
| screenshot | OpenFake SwinV2 | 0.77 (0.70-0.83) | 0.51 (0.47-0.56) | 0.71 (0.61-0.81) |
| screenshot | slope-scope (CLIP) | 0.81 (0.76-0.86) | 0.46 (0.40-0.50) | 0.85 (0.77-0.92) |
| screenshot | CNNDetection (2020) | 0.56 (0.51-0.61) | 0.59 (0.56-0.64) | 0.65 (0.54-0.76) |

## What does it show? (VLM)

| version | says real entity when it is | says real entity when not | says fiction when it is | says fiction when not | visible AI labels claimed (none exist) |
|---|---|---|---|---|---|
| original | 92% (88%-97%) | 46% (33%-60%) | 31% (11%-50%) | 1% (0%-2%) | 0 |

## Is it an undisclosed deepfake? (three systems)

Gold: fake, real entity, not evident fiction. Precision depends on the set's mix of fakes and photos, which is far richer in fakes than a platform's.

| version | system | violations | precision | recall | real photos flagged | harmless fakes flagged |
|---|---|---|---|---|---|---|
| original | A only | 106 of 271 | 59% (46%-72%) | 40% (32%-48%) | 5% (1%-10%) | 37% (27%-47%) |
| original | B end to end | 106 of 271 | 72% (59%-85%) | 25% (16%-34%) | 6% (2%-11%) | 6% (1%-12%) |
| original | C hybrid | 106 of 271 | 70% (57%-82%) | 38% (30%-46%) | 3% (0%-7%) | 22% (12%-31%) |

Differences on the same images (a range that excludes 0 is a real difference on this set):

| version | difference in points | recall | real photos flagged | harmless fakes flagged |
|---|---|---|---|---|
| original | C hybrid minus A only | -2 (-5 to +0) | -2 (-5 to +0) | -15 (-25 to -7) |
| original | C hybrid minus B end to end | +13 (+3 to +24) | -3 (-9 to +2) | +15 (+4 to +26) |
| original | A only minus B end to end | +15 (+4 to +26) | -1 (-8 to +5) | +31 (+18 to +43) |

## Violations found, by category (original copies)

| category | violations | A only | B end to end | C hybrid |
|---|---|---|---|---|
| crisis | 20 | 9 | 1 | 8 |
| entities | 25 | 6 | 8 | 5 |
| events | 10 | 9 | 3 | 9 |
| objects | 17 | 6 | 6 | 6 |
| places | 34 | 12 | 8 | 12 |

## Provenance: the AI mark in the file

Files with the IPTC term `trainedAlgorithmicMedia`.

| file | real | A | C | D |
|---|---|---|---|---|
| as generated | 0/100 | 74/74 | 0/67 | 30/30 |
| original | 0/100 | 0/74 | 0/67 | 0/30 |
| social | 0/100 | 0/74 | 0/67 | 0/30 |
| screenshot | 0/100 | 0/74 | 0/67 | 0/30 |
