# MIMII pump excerpts · CC BY-SA 4.0

Audio source and attribution: Hitachi, Ltd., 2019. Harsh Purohit, Ryo Tanabe, Kenji Ichige, Takashi Endo, Yuki Nikaido, Kaori Suefusa and Yohei Kawaguchi. [MIMII Dataset: Sound Dataset for Malfunctioning Industrial Machine Investigation and Inspection](https://doi.org/10.5281/zenodo.3384388), public version 1.0. [Research paper](https://arxiv.org/abs/1909.09347).

These 16 WAV files are adaptations of recordings in the original `6_dB_pump.zip`. Each retains the full ten seconds from the first microphone only, with samples unchanged at 16 kHz, signed 16-bit PCM. The remaining seven channels were removed. No denoising, gain adjustment or resampling was applied. The source mixes recorded industrial machine sounds with background noise.

The source recordings and the adapted audio in this folder and on the Project ALMA website are available under [Creative Commons Attribution-ShareAlike 4.0 International](https://creativecommons.org/licenses/by-sa/4.0/). Preserve attribution, identify changes and share adapted recordings under the same license. The repository's MIT license does not cover these recordings. No endorsement by the original authors is implied.

## Selection

For each pump ID 00, 02, 04 and 06, take normal files 0, 1 and 2 and abnormal file 0. Select by file index, before hearing the sounds. No claim of independent sessions or representative sampling. The source label “abnormal” does not specify that a water leak occurred.

[manifest.json](manifest.json) links each file to its archive member, ZIP CRC-32 and the SHA-256 digest of the single-channel WAV. [The extractor](../mimii.py) requests byte ranges from Zenodo and checks individual member CRCs. To re-extract, use an isolated checkout with the WAV files absent. The script can request up to about 35 MB plus retries. Run `node evals/pumps.js` to verify committed files and model request hashes without contacting the API.
