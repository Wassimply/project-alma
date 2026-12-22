# Pipe benchmark protocol · v1

**Question.** Can a detector trained on one pipe layout recognize a leak on the other layout of the same rig? What happens when demand changes too?

The unit is one combination of layout, flow and physical state. The two instruments of each kind, repeated time windows and alternative noise recordings stay together. We use the [Aghashahi, Sela and Banks testbed, version 1](https://doi.org/10.17632/tbrnp6vrnj.1). Pressure and acceleration measurements come from the pipe apparatus. A hydrophone senses sound in water. This experiment cannot validate ground geophones or satellite inferences.

* Build 40 scenarios from two layouts, four flows and five states (four induced leaks and an intact control). Use the noisy hydrophone condition for all primary comparisons. Join sensors by experimental condition. We have no basis for time-aligning samples across instruments.
* Each file contributes the first 30 seconds. Use the timestamp grid in each CSV, and the authors’ 8 kHz PCM32 specification for raw audio. Aggregate the median power in nine bands from 8 to 3,800 Hz over 30 non-overlapping, demeaned, Hann-windowed one-second frames. Work in decibels relative to each instrument’s numerical units. No physical calibration is implied.
* Compare a constant leak alarm, a single hydrophone level feature (sum power across bands, then average the two dB values), the two sensors of each kind separately, all six together, and a gain-invariant version that subtracts each sensor’s mean log power across bands. Compare distance to class means with distance to the closest example of each class. Fit on training folds only, with equal class costs, Euclidean distance and no learned thresholds. No feature uses the label, filename, duration, layout, noise or flow code.
* Primary split holds out each layout in turn. A second split holds out each demand across both layouts. The strict split removes **all** scenarios sharing either the test layout or test demand. No randomly mixed time windows. Report balanced accuracy, leak recall, false alarms and fold-level counts. An always-leak rule gets 80% raw accuracy and 50% balanced accuracy.
* Compare noisy and quiet hydrophones on the 20 matched scenarios where both exist. Use the same opposite-layout training set and frozen decision boundary for both. Do not count these as 20 additional independent experiments.

The evaluation is exploratory. Only eight intact controls and two configurations of a single apparatus are available. Do not select the highest score as a deployment guarantee. External confirmation would require new installations, separate recording days, flow metering and independent labels.

## Follow-up after observing the layout gap

Test whether local commissioning helps. For each held-out layout and flow, keep the strict split for the source training set. For **each** of the three other flows in turn, obtain a known intact target reference at that flow. Offset each target feature by the difference between source and target intact log power at that reference flow. Predict using the same nearest-example model and the translated test vector. Report both the single-reference majority vote across the three choices and the prediction after subtracting their mean shift. Each method requires three local intact measurements for its reported result. Report decision disagreement as a reference-sensitivity check. No intact reference from the evaluated flow is available. This is a retrospective analysis of the same apparatus, not an independent replication.

### Local reference detector

The offsets missed most leaks. As a second exploratory follow-up, test a local detector that needs only three previously verified intact references from the same layout at other flows. For each test, measure the distance to the nearest reference. Set the alarm radius to the largest leave-one-out nearest-neighbour distance among the three references. Compare all six instruments with hydrophones alone, accelerometers alone and pressure alone using the same rule. This evaluates an intact-only commissioning scenario. It is ineligible for claims of cold-start transfer. No test record sets its own threshold.

### Size of each change

A third exploratory analysis measures how far the features move when one condition changes. Leak pairs share layout and demand and compare each induced leak with the intact control (32 pairs). Demand pairs compare intact controls within a layout (12 pairs). Layout pairs compare intact controls at equal demand (4 pairs). The distance is the root-mean-square difference in dB across the features. For each leak pair we also ask whether the layout pair at the same demand is larger. The 32 comparisons reuse four layout pairs, so they are not independent and we report no p-value.

Two checks were added after seeing the first count. The stricter comparison sets each leak pair against a layout pair that carries the same leak (20 layout pairs including the intact ones). We also report the distance between two different leaks at the same layout and demand (48 pairs). The dataset has no repeated condition, so neither check measures the variation between identical recordings. Results are given for all sensors, for each sensor type and with the mean level of each sensor removed.
