# Groundwater research

**Open research for water security in MENA.** A promising well needs to deliver enough water at a usable depth and salinity. We’re studying whether AI can combine satellite imagery, geological maps and affordable ground measurements to identify places worth investigating. We’ll compare predictions with drilling records, including dry and saline wells.

> **Research status, December 2026.** We have run a position baseline in South Australia, simulated planned comparisons and tested real ground vibrations, satellite imagery and geology against nearby well discharges in New York. A retrained version gained one point on sealed dryland wells in South Australia and stayed at chance in arid country. Field validation in MENA and testing of the proposed instruments are still ahead.

[Groundwater Prospectivity Mapping with SI and Earth Observation](../output/pdf/ALMA-prospectivity.pdf) is the Study 05 working paper. It compares reported flows at 3,016 held-out New York wells and proposes an independent test in Tunisia.

## Field research series

- [Study 01 · Satellite imagery, geology and ground vibration](fusion/README.md)
- [Study 02 · Audio transfer to new areas](raw/README.md)
- [Studies 03 and 04 · Tunisian recording duration, bedrock depth and testing on 50 new wells](duration/README.md)
- [Study 05 · Terrain, geology and flow across 3,016 held-out wells](landscape/README.md)
- [Study 06 · A sealed test on 15,953 dryland wells in South Australia](arid/README.md)
- [Study 08 · How multimodal AI reads ground vibrations](fieldbench/astra/README.md) · [Paper](../docs/study-08.pdf) · [Six-country benchmarks](fieldbench/README.md) · [Interactive results](../results/groundwater/fieldbench/study-08.html) · [Notebook](../notebooks/12_field_benchmarks.ipynb)
- [Proposed Tunisia field comparison](duration/FIELD.md)

## Start here

| Document | What it answers |
| --- | --- |
| [PROPOSAL.md](PROPOSAL.md) | What we ask, what would count as yes, and what would count as no |
| [LITERATURE.md](LITERATURE.md) | What others have already shown, and what is still open |
| [DATASETS.md](DATASETS.md) | Which data exist, under what terms, and what is missing |
| [SENSING.md](SENSING.md) | What each ground method measures, what it cannot show, and a proposed field kit |
| [EVALUATION.md](EVALUATION.md) | How every map, sensor and AI model will be judged |
| [ROADMAP.md](ROADMAP.md) | The order of work, what each step depends on, and what it costs |

## Checks made so far

- **Tug Hill, New York.** We processed professional ground recordings, historical satellite imagery and surficial geology, then tested GPT-6.3 Astra and a random forest against reported discharge at 20 nearby wells. All produced water. Site ranking was weak. See the [pilot report](fusion/README.md), [notebook](../notebooks/07_groundwater_fusion.ipynb) and [scores](../results/groundwater/fusion/summary.json).

The following earlier checks use well records and simulations alone.

- **Position alone scores 0.79.** A simple model that knew only where 6,539 wells in arid South Australia are could rank stronger wells above weaker ones 79 times in 100, when tested among its neighbours. In 50 km squares it had never seen, it managed 71. On wells drilled later, a smaller and different set, 63. Guessing gives 50. A groundwater map has to beat these figures before it can claim anything.
- **The planned tests can fail, and some will give no answer.** Simulations show how often each one would find a real gain. Where the chance is low, we say so beforehand.

```sh
python3 research/position_only.py wells.json    # downloads the open well records on the first run
python3 research/layouts.py                     # how strong each planned test is
```

Both need NumPy and SciPy. The stored results are in [results/groundwater/](../results/groundwater/), and two notebooks walk through them: [position alone](../notebooks/05_position_baseline.ipynb) and [test strength](../notebooks/06_test_strength.ipynb). Well positions are never stored here.

## Labels

| Label | Meaning |
| --- | --- |
| **Established** | Shown by published work we have cited |
| **Our result** | Computed by this project, with code in this repository |
| **Proposed** | Planned, not started |
| **Hypothesis** | An idea that a test could prove wrong |

## Rules we work by

- No map of a real place in the region without its water authority and a hydrogeologist. Broad areas only, never a drilling point.
- No well positions, owners' names or community locations in this repository.
- Negative results are published like positive ones.
- Nothing here shows that water is safe to drink, that a well will last, or that a site should be drilled.

Hydrogeologists, geophysicists and holders of well records are the people we most need. See [CONTRIBUTING.md](../CONTRIBUTING.md).
