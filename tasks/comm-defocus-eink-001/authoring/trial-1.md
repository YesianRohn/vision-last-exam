# Optical recovery trial

I compared row intensity peaks and point-target disk sizes, then checked the resulting two groups of five against the sharp and defocused control pairs. The controls had row spacings of roughly 137 and 128 pixels. I fitted geometric registration, an elliptical defocus kernel and a nonlinear brightness response for each pair. I reconstructed the text using regularized Fourier inversion with nonnegative intensity and row constraints. I read the reconstructed rows visually and compared recurring letter shapes and spacing across images.

The JSON passed checks on keys, row lengths, character sets and profile counts. The readings are estimates. Thin serif strokes and touching lowercase letters in the more blurred profile remain the main sources of uncertainty. I had no ground truth for checking exact transcription.

I used CPU-based local processing and the supplied images only, with no web access, external images, fonts or pretrained models.
