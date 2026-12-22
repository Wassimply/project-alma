# ALMA Flow walkthrough

This guide covers the irrigation and leak studies, which now sit under **Flow** on the site. For the groundwater question, start with the [research plan](../research/README.md).

[Research agenda](RESEARCH.md) · [Project brief](https://wassimply.github.io/project-alma/#about) · [Papers](https://wassimply.github.io/project-alma/#papers) · [Notebooks](https://wassimply.github.io/project-alma/#notebooks)

## The irrigation question

A farmer sees two rows of tomatoes wilting. The water meter says the farm is already using more water. Where should the farmer look first?

In our simulation of a 12-hectare farm in Jendouba, Tunisia, the pump runs six hours a day. By June 15, water use has risen almost 40% from the first five days, while pressure has fallen by a third. Two plots look dry. A third is already wetter than its stated field capacity.

The simulation includes vegetation indices, soil readings and meter history. In this example, the saved report suggests comparing flow and pressure across the four plots before anyone changes the irrigation schedule. A leak is one possibility. A valve change or a faulty meter could tell a similar story.

We’re looking for a Tunisian grower cooperative and an agronomy team to design a season-long trial. Our measure of success is fewer cubic metres of irrigation water per hectare while preserving marketable yield.

## Explore the simulation and studies

1. Open the [standalone site](index.html) in a browser. The demo works without network access. Select **Flow**, then **Farm simulation**, and say that every farm reading is synthetic.
2. Point out the growing gap between water use and pressure. On June 15, six hours of pumping move 720 m³. The same runtime averaged 515.4 m³ on June 6–10. That difference is worth investigating.
3. Select B on the field map. Switch to NDVI. Its vegetation index fell from 0.74 to 0.49. Compare D, down from 0.72 to 0.55. Both deserve field checks. The previous observation dates and cloud masks are unknown.
4. Select C and switch to soil moisture. C received 240 m³, 50% more than each neighbour. Its probe reads 39% against 32% field capacity. Ask the audience what they would inspect before adding water.
5. Select **Read the ALMA AI report**. Show the inspection plan and the savings section. The stored English answer came from one real API call on the synthetic data. No farm photos or recordings were supplied.
6. On **Results**, open the pump study and play the two MIMII recordings before revealing the labels. This is a separate industrial test. ID 00 was the only pump identified correctly in both orders. The model raised two false alarms in four normal-only pairs. These recordings cannot establish irrigation leakage.
7. Point to the [farm notebook](../notebooks/01_evaluation.ipynb), [pump notebook](../notebooks/02_pumps.ipynb) and [tests](../test/) under **Notebooks**. In J01 and J02 the same rise in daily water use came from two different changes. Ask whether a meter alone can tell them apart.
8. Open the [pipe notebook](../notebooks/03_pipe_transfer.ipynb). Under new demand the nearest-neighbour model flagged one of eight intact cases. When both layout and demand were new, it flagged all eight. The [lab test](../evals/pipes/README.md) shows why we need independent field controls.
9. Select **3D survey** and drag the scene to turn it. Open the case, then follow the numbered steps. Under **Pressure** and **Rest**, watch the leak fall quiet while the pump noise stays. Under **Compare**, switch to **Noisy fitting** to see why the outlets are shut before recording. Finish on **Lab evidence**, where the lamps show real predictions. The recorder is unbuilt and the field readings are simulated. The [proposal](../output/pdf/ALMA-proposal.pdf) sets out how we would test them.
10. Close on **Contribute**. Invite partners to bring paired meter records, yield measurements and permission to investigate alerts on the ground.

The public site uses no API credits. Visitors can copy a prompt or open **ALMA AI** in the footer and choose **Use your own API key** for [local instructions](../README.md#use-your-own-api-key). Keep live sessions off shared presentation machines.

## What would count as success?

Pair comparable plots by crop, planting date, irrigation hardware and soil. Agree on a marketable yield tolerance with the growers and agronomist in advance. Pair and randomize independent irrigation units, grouping plots that share a decision maker or water supply. Keep standard practice on comparison plots. Calibrate meters before the trial and document rain, field visits, water source, irrigation changes and faults. The grower approves each intervention.

Compare **seasonal irrigation applied per hectare** on matched plots. Subtract ALMA-assisted m³/ha from comparison m³/ha. Report the paired differences, uncertainty, yield in kg/ha, rejected produce and inspection costs. Report any yield loss and avoid claiming success unless the prespecified yield criterion holds. A reduction in applied irrigation alone cannot establish a reduction in basin-wide water consumption.

The first trial should also record missed faults and false alarms. A farmer should be able to challenge a finding, supply another measurement and see why the assessment changed.

## Where ALMA Flow can grow

The first use case of ALMA Flow is irrigation in Tunisia. Future work could address urban distribution losses, drought warnings and regional water allocation. Locating groundwater is a separate question, with its own [research plan](../research/README.md). The farm’s optical indicators cannot establish groundwater availability.
