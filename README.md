# Hands-on Project Portfolio

- **[Electronic Nose](#electronic-nose)** — ESP32-S3 and BME688 sensor prototype with wiring, serial-data capture and recorded orange-peel trials.
- **[OdorPrinter](#odorprinter)** — computational prototype for fitting odor recipes from a limited set of sources.
- **[RelayJar](#relayjar)** — two-handed practice prototype with interactive CAD and a playable lid-turning game.

## Electronic Nose

Jinchao Ma designed the orange-peel experiment and built the electronic nose. He chose the ESP32-S3 and Bosch BME688, assembled and debugged the circuit, and wrote the serial logging program. He recorded gas resistance, humidity, temperature, and pressure as he introduced and removed orange peel.

Jinchao used Codex, an AI assistant, to calculate the change in gas resistance for each trial. He reviewed the results alongside the sensor readings. Gas resistance fell in all ten recorded trials, with a median drop of 65.6%.

| Hardware CAD layout (top view) | Expected V2 bench assembly (CAD render) |
| --- | --- |
| ![Top-down CAD layout of the V2 electronic nose](images/electronic-nose-v2-top-view.png) | ![Isometric CAD render of the planned V2 bench assembly](images/electronic-nose-v2-assembly.png) |

[Hardware documentation and source records](https://github.com/MichaelMa0102/electronic_nose#v2-hardware-design) · [Orange-peel trial results](https://github.com/MichaelMa0102/electronic_nose#orange-peel-trials)

## OdorPrinter

After studying PCA and singular value decomposition at Penn ESAP, Jinchao Ma designed OdorPrinter to explore how closely a fixed set of ingredients could approximate many different scents. His design keeps the total flow constant and varies the proportion drawn from each source. The offline prototype calculates a recipe for each target chemical profile.

Codex helped assess feasibility, implement the model, and run the benchmark. Jinchao reviewed the calculations and results.

The benchmark used 1,293 profiles to set the sources, then tested 976 held-out profiles from entire food and drink categories. Any training profile that shared a source DOI with a held-out profile was excluded. The 203 premixed sources and the 203 corresponding single-compound sources both met the error threshold on the same 736 profiles.

![At the same 203-channel limit, both inventories met the composition error threshold on the same 736 of 976 held-out profiles](images/odorprinter-holdout.png)

The benchmark evaluates modeled composition against reported chemical profiles. Measuring concentrations at a physical outlet and testing perceived similarity are future steps. [KFO-Atlas v2 source data](https://zenodo.org/records/22291472)

## RelayJar

RelayJar is a student team prototype for a two-handed practice task. One hand steadies the container while the other turns its lid. The team built a paper grip mockup, made CAD models and 3D-printed fit samples, and designed games that use lid rotation as input. The display moved from the jar to a separate screen, and the team explored a Bluetooth connection in simulation.

**Jinchao Ma's role.** Jinchao is the team's captain and leads the systems and verification work. This includes defining how to check grip, rotation and repetition counting and planning a comparison against a conventional container. The CAD and interaction prototype are team work. Codex assisted with development documentation, web presentation and CAD visuals.

[Explore the project website and interactive CAD model](https://michaelma0102.github.io/relayjar-site/) or [play RelayJar Harbor](https://michaelma0102.github.io/relayjar-harbor/). The browser demo lets players steer through buoys, dock, and collect drifting lights.

### Prototype evidence

#### Exterior CAD rendering

![Rendering of the RelayJar enclosure and settings pod](images/relayjar-exterior.webp)

The rendering shows the exterior of the R3.1 concept. The team is preparing its first-round Conrad Challenge China materials.

#### Lighthouse feedback simulation

![Simulated Lighthouse interface showing a completed practice sequence](images/lighthouse-simulation.png)

The Lighthouse interface gives visual feedback as a practice sequence progresses. The screenshot uses simulated input. Hardware measurements on a fully assembled unit and clinical evaluation are pending.
