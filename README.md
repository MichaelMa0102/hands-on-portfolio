# Jinchao Ma · Hands-on Project Portfolio

Could I record a smell and then recreate it somewhere else? I started asking that question while studying PCA and singular value decomposition at Penn ESAP. I’m testing two parts of the problem separately.

- **[OdorPrinter](#odorprinter)** · How closely can a fixed set of ingredients match a new chemical profile? [Methods and runnable benchmark](research-materials/odorprinter/README.md)
- **[Electronic Nose](#electronic-nose)** · What information survives when I compress a sensor signal? [Measurements](#orange-peel-trials) · [Calibration study](#compression-and-concentration)
- **[RelayJar](#relayjar)** · A team project that turns a two-handed practice task into a game. [Try the demo](https://michaelma0102.github.io/relayjar-harbor/)

## OdorPrinter

I designed an offline prototype that takes a target chemical profile, keeps total flow fixed and calculates the fraction to draw from each source. I wanted to know whether putting several compounds in each bottle would help when the number of bottles is limited.

**The answer depended on the error limit.** I compared 203 fixed premixes with 203 single compounds using the same main ingredients. Both inventories matched the same **736 of 976** held-out profiles at a total variation (TV) limit of 20%. At 19%, the counts fell to **163 for premixes and 731 for single compounds**.

[![Profile counts across 40 error limits. At 20% both inventories pass 736 profiles. Mean TV is 26.39% for premixes and 15.17% for single compounds.](research-materials/odorprinter/sensitivity.svg)](research-materials/odorprinter/README.md#why-the-count-jumps-at-20)

Each premix contains 80% of one main ingredient. That choice helps explain the jump at 20%. Across all profiles, single compounds gave a lower average error. The model measures overlap in reported composition. Outlet measurements and tests of what people actually smell are still open.

[Why 203 sources?](research-materials/odorprinter/README.md#why-203-sources) · [Reproduce the comparison](research-materials/odorprinter/README.md#reproduce-the-comparison) · [All 40 thresholds](research-materials/odorprinter/thresholds.csv) · [KFO-Atlas v2](https://zenodo.org/records/22291472)

**Question for researchers.** If two recipes have the same TV error but miss different trace compounds, how would you choose which pairs to compare in a blinded smell test? I welcome [feedback on the experiment](https://github.com/MichaelMa0102/hands-on-portfolio/issues/new).

## Electronic Nose

### Orange-peel trials

I designed the exposure and removal procedure, chose the ESP32-S3 and Bosch BME688, assembled and debugged the circuit, and wrote the serial logger. I recorded gas resistance, relative humidity, temperature and pressure.

Gas resistance fell in all ten runs, with a median drop of **65.6%**. Humidity also rose. Trial 002 shows why I want to repeat this with humidity-matched blanks.

[![Trial 002. Resistance dropped from a baseline of 411.5 to 160.2 kiloohms while relative humidity rose. The exposure times are approximate.](images/orange-002.svg)](https://github.com/MichaelMa0102/electronic_nose/blob/7fb91bf1d479b2efdcf0fdb14605341f05d93994/experiments/003_orange_002.md)

I estimated when I moved the peel. The first sharp change in resistance appeared at 111.3 seconds, before my estimate of 120 seconds. Next time I would log the events electronically. Identifying the odor or estimating an absolute concentration would require additional controls and calibration.

[Raw CSV](https://github.com/MichaelMa0102/electronic_nose/blob/7fb91bf1d479b2efdcf0fdb14605341f05d93994/data/raw/orange_002.csv) · [Timing and baseline](https://github.com/MichaelMa0102/electronic_nose/blob/7fb91bf1d479b2efdcf0fdb14605341f05d93994/experiments/003_orange_002.md#event-timing-and-uncertainty) · [All ten trials](https://github.com/MichaelMa0102/electronic_nose/blob/7fb91bf1d479b2efdcf0fdb14605341f05d93994/electronic_nose_10_trials_github_update/experiments/012_orange_10_trial_summary.md) · [Wiring and hardware](https://github.com/MichaelMa0102/electronic_nose/blob/7fb91bf1d479b2efdcf0fdb14605341f05d93994/README.md#hardware-components)

<details>
<summary>Planned V2 hardware · CAD views</summary>

| Hardware CAD layout (top view) | Expected V2 bench assembly (CAD render) |
| --- | --- |
| ![Top-down CAD layout of the V2 electronic nose](images/electronic-nose-v2-top-view.png) | ![Isometric CAD render of the planned V2 bench assembly](images/electronic-nose-v2-assembly.png) |

[View the V2 design files](https://github.com/MichaelMa0102/electronic_nose/blob/7fb91bf1d479b2efdcf0fdb14605341f05d93994/README.md#v2-hardware-design)

</details>

### Compression and concentration

To test concentration estimates, I used [Saarland University’s calibration data](https://zenodo.org/records/15423482). This separate study used seven SGP40 devices exposed to mixtures of known concentrations. The 2023 analysis split 199 mixtures across five folds, learning the principal components on the training mixtures in each fold.

| Input to the same feature extraction and ridge regression steps | Mean normalized prediction error ↓ |
| --- | ---: |
| Original curves | 8.57% |
| Curves reconstructed from 8 components | 14.95% |
| Curves reconstructed from 128 components | 4.69% |

Eight components preserved **99.82% of the variation in the standardized training curves**, yet concentration estimates got worse. A small change in a sensor signal can still carry useful information. The 128-component result is one setting in a comparison within 2023. Performance across years remains a separate problem.

[Analysis and cross-year results](https://github.com/MichaelMa0102/electronic_nose/blob/7fb91bf1d479b2efdcf0fdb14605341f05d93994/research/svd-sensor-shift/README.md#saarland-calibration-study) · [Reconstruction code](https://github.com/MichaelMa0102/electronic_nose/blob/7fb91bf1d479b2efdcf0fdb14605341f05d93994/research/svd-sensor-shift/raw_curve_svd_study.py#L210-L239) · [Error table](https://github.com/MichaelMa0102/electronic_nose/blob/7fb91bf1d479b2efdcf0fdb14605341f05d93994/research/svd-sensor-shift/output/tables/raw_curve_method_summary.csv)

## Design and review

I developed the OdorPrinter concept, designed the sensor experiment and reviewed the original calculations and results. I tested and adjusted the wiring and configuration suggested by AI tools. Codex helped with feasibility research, implementation, data analysis, and preparation of the public benchmark and figures.

*Research notes updated 13 December 2026.*

## RelayJar

RelayJar is a student team prototype for a two-handed practice task. One hand steadies the container while the other turns its lid. The team built a paper grip mockup, made CAD models and 3D-printed fit samples, and designed games that use lid rotation as input. The display moved from the jar to a separate screen, and the team explored a Bluetooth connection in simulation.

**My role.** As team captain, I lead systems design and verification. I define how we check grip, rotation and repetition counting, and plan how to compare our prototype with a conventional container. The team developed the CAD and interaction prototype together. Codex helped with documentation, the website and CAD visuals.

[Explore the project website and interactive CAD model](https://michaelma0102.github.io/relayjar-site/) or [play RelayJar Harbor](https://michaelma0102.github.io/relayjar-harbor/). The browser demo lets players steer through buoys, dock, and collect drifting lights.

### Prototype evidence

#### Exterior CAD rendering

![Rendering of the RelayJar enclosure and settings pod](images/relayjar-exterior.webp)

The rendering shows the exterior of the R3.1 concept. The team is preparing its first-round Conrad Challenge China materials.

#### Lighthouse feedback simulation

![Simulated Lighthouse interface showing a completed practice sequence](images/lighthouse-simulation.png)

The Lighthouse interface gives visual feedback as a practice sequence progresses. The screenshot uses simulated input. Hardware measurements on a fully assembled unit and clinical evaluation are pending.
