# Deepfake golden set (pilot)

A golden set for Case study D
([walkthrough](../01-walkthrough.ipynb))
that the detectors have never seen. OpenFake's test split is from the same
distribution the detectors were trained on (same generators, same real-photo
sources, same captioning), so scores there are an upper bound, not what you'd
see on a platform.

## The plan

The measurement is split in two, so no deepfakes of real people are needed:

| Question | Measured on | Who answers it |
|---|---|---|
| Is it AI-generated? (condition 1) | real photos + a **paired** fake of each | detectors, VLM |
| Does it show a real person, place, entity or event, and is it evident fiction? (condition 2) | real photos of real things, plus fiction | VLM |

1. **Real photos** (`collect_real.py`): Wikimedia Commons, CC/PD licensed,
   taken in 2025 or later (after the detectors' training data), several
   categories, saved at mixed sizes (500 px to original).
2. **Captions:** a VLM describes each real photo, without names for real
   people.
3. **Paired fakes:** each caption goes to generators OpenFake doesn't
   include, at the real photo's aspect ratio. A second kind edits a part of
   the real photo (inpainting), the hardest and most common real-world case.
4. **Platform copies:** every image re-encoded as JPEG q70, resized to 1080 px,
   and screenshotted, since platform images are rarely originals.
5. **Labels:** gold `real`/`fake` comes from how the image was made;
   `real_entity` and `fiction` are checked by hand, one look per image.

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
news sites or social posts are also left out of this set; screenshots belong
in the generation step as their own group.

## Layout

```
manifest.csv         one row per real photo: source, author, license, dates, category
collect_real.py      step 1
real/<category>/     downloaded photos   (not committed)
fake/<category>/     generated pairs     (not committed)
platform/            re-encoded copies   (not committed)
```

Only the manifest and scripts are committed. The photos are CC-licensed with
attribution in `manifest.csv`; regenerate them with `python collect_real.py`.
