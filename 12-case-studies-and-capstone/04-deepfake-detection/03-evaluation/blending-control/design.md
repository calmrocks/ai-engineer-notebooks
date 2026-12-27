# Design of the blending control

Written on 2026-12-26 before any image of the experiment was scored. Later changes are at the end, each with its reason.
What came out is in [README.md](README.md).

Only one check was run before this file: ten published copies scored again, on the CPU and on MPS.

Question: does TruFor miss our C edits because (a) it doesn't respond to this generator's pixels, or
(b) our resizing removed the traces before the paste?

## Images
Base photos: the 67 photos with a published C edit. Every condition uses all of them unless noted.
Final size: make_platform.standard_size(photo), long side 1024, the same in every condition of a photo.
One mask per photo, the same in every condition: an irregular blob, 12% of the final frame, centred on the edit box
(moved inside if needed). "hard" = binary mask; "feather" = Gaussian blur of the mask with the radius paste_back uses.
Truth for F1/IoU = the binary mask. No ICC conversion in any arm. Same encoder for positives and negatives.

Backgrounds:
- N  native: a final-size window cut from the full-resolution photo, no resizing.
- P  pipeline: LANCZOS to size_for (about 1 MP), paste, make_platform crop + LANCZOS to final size.
- R  first resize only: LANCZOS to about 1 MP, paste, centre crop to final size, no second resize.
- T  paste at full resolution first, then the whole photo resized once to final size.

Patches:
- splice     another photo from a different camera, given the same processing as the background
- splicenat  the other camera's photo at native resolution, pasted on a resized background (P, R)
- ai         the generator's raw output, at the place it belongs (P, R)
- aiown      raw output at its own scale on N (content scale doesn't match the scene)
- aiup       raw output enlarged to the photo's full resolution, aligned with the scene, on N
- realown, realup   twins of aiown and aiup made from the photo's own 1 MP version: same resampling, no generator
Saving: J = JPEG q95 4:4:4 no metadata; L = lossless PNG.

Conditions: N-J {neg; splice, aiown, aiup, realown, realup x hard, feather}; N-L {neg; splice, aiown hard};
P-J {neg; splice, splicenat, ai x hard, feather}; R-J and R-L {neg; splice, ai x hard, feather}; T-J {neg, splice hard}.

## Metrics
Image level: TruFor integrity score, flag at 0.5 (its default, no tuning). AUC against the untouched negatives of the
same background and saving; 95% bootstrap over photos (2000 draws, a photo's positive and negative drawn together).
Pixel level: map at 0.5 against the mask, mean F1 and IoU; also mean per-image pixel AUC (threshold-free).
Reference: flagging everything gives F1 0.21. Differences between conditions: paired bootstrap over the same photos.
Extra: the published maps of the 67 C originals against paste_back's exact mask instead of the difference image.
Secondary subset: photos with a camera name and no editing software in EXIF.

## Reading the outcomes, fixed now
- Positive control passes if N-splice-hard-J has AUC >= 0.70 and its range is above 0.5. If it fails, no verdict on (a).
- (b) supported if the splice falls from N to P (paired AUC difference range above 0) AND an AI patch is found better
  on N than ai on P. Splice falls but AI is missed on N too: resizing hurts, but isn't the reason AI edits are missed.
- (a) supported if, on a background where splice is detected, AI patches score clearly lower (paired range below 0).
- AI found on N but realown/realup found equally: TruFor reacts to the resampling mismatch, not to the generator.
- splice still found on P: the resizing alone doesn't explain the published miss, evidence against (b).
- P-neg vs T-neg: the published real copies were resized once, C copies twice. A score shift here is a third cause.
Exploratory: many conditions, n = 67, no correction for multiple comparisons.
- Software check: the three sample images shipped with TruFor (tampered1, tampered2, pristine1) are scored too.
- "Editing software" = EXIF Software matching adobe|lightroom|photoshop|gimp|darktable|dxo|picasa|nx studio|digital photo professional.

## Change after looking at the first composites, before any score
The splice patch has unrelated content and a visible border; the ai patch continues the scene. TruFor also sees RGB, so a
gap between them could be content, not generator. Added twins with the SAME donor content at the same place:
- aix (P, R): the generator's raw output for the donor photo, pasted where `splice` pastes the donor photo itself.
- aiownx / realownx (N): the donor's raw output / the donor's 1 MP version at their own scale on the native background.
The fair test of (a) is aix vs splice (P, R) and aiownx vs realownx (N); ai vs splice alone can't show it.

## Change for run time, after scores of the first 2 photos were seen
Scoring takes about 2 s an image, so four lossless conditions are dropped: R-{splice,ai}-feather-L, R-aix-{hard,feather}-L.
(The first scores already suggest that the hard edge matters a lot; hard and feather are reported separately, as planned.)
