# Contribute to Project ALMA

What would help your community assess a potential water source? We welcome questions from across the Middle East and North Africa, local expertise and independent tests of our methods. [Open a research proposal](https://github.com/Wassimply/project-alma/issues/new?template=research.md) or submit a small pull request. Arabic, French and English are welcome.

## Partner on independent validation

We welcome proposals to host a [blinded comparison](research/study11/README.md) or verify the [evidence review](research/study11/REVIEW.md). [What to request and what stays private](research/study11/HANDOFF.md) · [Partner roles](research/study11/PARTNERS.md)

## What the groundwater work needs most

- **Hydrogeologists** — set the yield, salinity and depth thresholds, and challenge the [evaluation rules](research/EVALUATION.md) before the next independent comparison.
- **Geophysicists** — check the [field methods](research/SENSING.md), and help design a hidden test at known wells.
- **Holders of well records** — share records that include dry and salty wells, under terms you set. Open an issue that says only what kind of records you hold. Never attach records or positions to it.
- **Engineers and data scientists** — reproduce the [planning checks](research/README.md) and try to break them.

## Useful first contributions to ALMA Flow

- **Agronomy** — review the [trial design](output/pdf/ALMA-trial.pdf) and describe a defensible way to choose the yield margin before recruitment.
- **Audio** — extend the J13 negative control across noise conditions and freeze the reference detector before testing.
- **Earth observation** — specify cloud masking, timestamps and plot alignment for a ground comparison around Jendouba.
- **Accessibility** — test the inspection text with growers and review Arabic layout, field vocabulary and units.
- **Engineering** — add a test for a missing measurement, localization or keyboard access.

## Evidence and privacy

Keep well and farm locations, owners’ and communities’ names, timestamps that identify people, credentials and private media out of Git and public issues. For proposed field data, start with the consent and licensing plan and a synthetic example. Keep labels separate from inference inputs. Report sample construction, hardware, units, omissions, uncertainty, baseline, failure cases and the conditions that would contradict the claim.

Do not publish private model transcripts or reuse the evaluation set to estimate field accuracy. Never present a map as a place to drill. A successful irrigation intervention requires metered water and comparable yield records. The assistant has no authority to operate equipment.

## Pull requests

1. Explain the question and the smallest reproducible example. For model tests describe the intervention, expected change and acceptable error before collecting answers.
2. Run the offline checks in the [README](README.md). Model access is optional. Never require a contributor to put an API key in a pull request.
3. For site changes edit `public/` or `lib/offline.js`, run `npm run build`, then test `docs/index.html` with the network disconnected. Check narrow screens, reduced motion and right-to-left layout.
4. Retain failed cases and use a new results folder for replications. Do not overwrite the published baseline to improve the score.
5. Include the scope, tests run, remaining limitations and permission to share each proposed asset under the project license.
