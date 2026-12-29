# Recovering two optical profiles from real e-ink captures

## Provenance and reproducibility

[Markus Juvonen, Samuli Siltanen and Fernando Silva de Moura, Helsinki Deblur Challenge 2021 test dataset, v1.0](https://doi.org/10.5281/zenodo.5713637), CC BY 4.0. See NOTICE, the [organizers' capture notes](https://fips.fi/data-challenges/helsinki-deblur-challenge-2021/) and the [camera paper](https://arxiv.org/abs/2105.10233). The dataset includes paired views of the same display, separate calibration exposures and the original text. The released HDC metric focused on the center line. This task asks for profile reconciliation and exact readings on all three lines across both typefaces.

The source archive is steps_10_to_14.zip (published MD5 fce7c455d4ea9056bdc7defed2a2a28b). Individual ZIP members were retrieved via HTTP Range and checked against their ZIP CRCs. The complete archive was not downloaded. The file sources.json records the uncompressed names, sizes and SHA-256 checksums. No source paths, TIFF metadata, query labels or query sharp images are in the environment.

* X uses focus step 12 and verdanaRef size 30. Y uses focus step 14 and timesR size 30. The font is coupled to the blur profile, so typographic clues are legitimate. This experiment measures joint identification and reading, not isolated optical classification accuracy.
* In both series sample 0001 is the paired reference. All samples 0002 to 0006 from each series are included, together with each step's point exposure. The single-profile pilot was solved. The final experiment adds an entire second block and shuffles all ten together. No individual image was selected or rejected according to restoration error.
* Only the defocused camera is used for queries. To reduce storage, average each nonoverlapping 2 by 2 block in the original 16-bit monochrome TIFF and round half up to an integer. Save the resulting 1180 by 730 arrays as 16-bit PNGs. There is no artificial blur or generated text overlay.
* Read the original camera-2 TXT files for the selected exposures. Each has three ten-position lines. Strip ASCII spaces while retaining exact case. There are 288 non-space characters in total. The profile labels come from the capture conditions independently of any solver.

Run from the task directory with Python 3, NumPy and Pillow. The builder accepts a local ZIP or the parent directory of its extracted steps_10_to_14 folder.

    python3 authoring/prepare.py /data/steps_10_to_14.zip /tmp/rebuilt
    diff -u tests/gt.json /tmp/rebuilt/tests/gt.json
    diff -u authoring/sources.json /tmp/rebuilt/authoring/sources.json

## Independent optical evidence

    python3 authoring/profiles.py environment/assets
    python3 authoring/reveal.py environment/assets /tmp/readings

Neither diagnostic reads tracking metadata, truth, model weights, font files or query transcriptions. The first estimates the image plane radius of each defocused spot from the radial second moment and refines it against the independent paired control after correcting illumination. The first zero of an ideal uniform disk's spatial response occurs near 0.61/R cycles per pixel. Compare the mean windowed Fourier amplitudes near the two calibrated minima, normalize by their ratio, and assign five exposures per group. This assigns all ten profiles correctly. The weakest high-group ratio is 1.256 and the strongest low-group ratio is 0.746. These values are diagnostics, not scoring tolerances.

| Profile | Moment radius | Calibrated radius | Control scale | Correlation |
| --- | ---: | ---: | ---: | ---: |
| X | 22.319 | 22.75 | 0.925 | 0.8591 |
| Y | 25.961 | 26.00 | 0.910 | 0.8189 |

The diagnostic downsamples by two again. Double the radii for pixels of the actual task images. The second script uses those same independent controls and bounded deconvolution to produce both candidate renderings of every query. Compare the corresponding folder's images to the paired control and check case by local x-height, ascenders, dots, bowls and descenders. Narrow strokes in the serif typeface merit closer inspection. Errors in a single case distinction change the binary result.

## Verification boundary

The optical scripts help an observer see the text. They do not transcribe it. The Harbor oracle in solution/solve.sh replays a frozen transcription for verifier regression, consistent with the project's transcription tasks. It does not serve as evidence of optical recovery. The linked capture record and the two input-only programs provide independent evidence.

## Independent check of the narrow strokes

A first full blind trial identified all ten optical profiles and 29 of 30 rows. The discrepant glyph is the penultimate character on the bottom line of F. To inspect that region with a different inverse model, run the following from the task root with SciPy and OpenCV in addition to the dependencies above.

    OPENBLAS_NUM_THREADS=1 python3 authoring/fine_detail.py environment/assets /tmp/fine Y F

This second diagnostic fits the control pair's affine mapping and an edge-softened pupil, refines the kernel from the same control, and uses a bounded total-variation inverse. It has no access to the source answer. Inspect the adjacent slender stems and their curved tops in the bottom row. Look for the repeated f shape, in particular the rightward curve over the second stem, then compare the same location in the less smoothed output from reveal.py. The exact case judgment is difficult, and neither diagnostic on its own proves uniqueness.

For review only, I checked the original in-focus exposure CAM01_focused/focusStep_14_timesR_size_30_sample_0004.tif from the source ZIP (SHA-256 786886628b5826d6600170e553a335e800931b5a5657890dad1decf098bbeedc). Two consecutive lowercase f glyphs and their crossbars are evident. Both the camera-1 companion TXT and the original camera-2 TXT agree. This held-out image was acquired after the first full trial. It is excluded from the input, all restoration scripts and the Git submission.

## Conditional forward check after the two blind runs

Both blind readers proposed fI instead of ff in the same location. The second letter is difficult to distinguish on the inverse image. For a separate check in observation space, run the following command from the task root.

    OPENBLAS_NUM_THREADS=1 python3 authoring/stroke_check.py environment/assets /tmp/inspect

The first narrow character and the search box come from inspection of the enlarged inverse. The two competing hypotheses are post hoc. Take the f shape from the sharp Y control's second row. A literal capital I is absent there, so mirror the upper half of its J to create a serifed capital-stem proxy. The two alternatives share the first letter. Search the same baseline and spacing grid for each alternative. Replace only the local pair, keep the surrounding inverse fixed, blur with the calibrated response and fit a common gain per pair in [0.75, 1.25]. Measure root mean square error against the query's observed, linearized attenuation on a fixed region.

| Right edge of replacement mask | Repeated f | First f followed by capital proxy |
| ---: | ---: | ---: |
| 288 | 0.007365 | 0.008360 |
| 290 | 0.007397 | 0.008315 |
| 292 | 0.007543 | 0.008244 |

The repeated shape provides the lower residual at all three window boundaries. This comparison is sensitive to the control-font approximation and to how the neighboring strokes are estimated. It tests the two readings under one optical model and makes no claim of a uniqueness proof over all fonts or strings. The code reads only the supplied PNGs and no sharp query. Ground truth was fixed by the original text files before the trials. The later inspection of the two disputed in-focus originals is recorded in [evaluation.md](evaluation.md).

## Subsequent blind review

The later GPT-6.3 Astra High test also confused two open lowercase forms with closed ones. To cross-check, the in-focus images for samples 0002 and 0003 of step 14 were retrieved after submission. Inspection of D at the seventh position of row three and E at the last position of row one shows an open lowercase c in each case. Both camera logs agree. The corresponding two added review hashes are in held-out-checks.json alongside the earlier checks. Neither photograph was supplied to the solver. The earlier comparison of the repeated stems is a separate diagnostic.

## Contributor's visual check

The contributor reviewed the aperture-model reconstruction of F produced by [reveal.py](reveal.py). They reported that they could make out a lowercase f at position 9 of the third row, although the shape was difficult to distinguish. They judged that position readable. Both camera transcripts record f there, and the held-out sharp capture supports this reading. Both GPT-6.3 Astra High submissions instead contain a capital I at that position.

The disputed position had been identified in advance. This was a targeted visual check of one character. It establishes neither a full human transcription score nor uniqueness of the inverse solution. The source labels, task statement and scoring rule remain unchanged.
