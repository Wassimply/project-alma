# Groundwater research

**Open research for water security in MENA.** A promising well needs to deliver enough water at a usable depth and salinity. We’re studying whether AI can combine satellite imagery, geological maps and affordable ground measurements to identify places worth investigating. We’ll compare predictions with drilling records, including dry and saline wells.

> **Research status, December 2026.** Our first analyses use historical well records from South Australia and simulations of the proposed tests. Field validation in MENA and testing of the proposed instruments are still ahead.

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

These looked only at where wells are, when they were drilled, how deep they are and what they gave. No satellite, geology or geophysics layer was used.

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
