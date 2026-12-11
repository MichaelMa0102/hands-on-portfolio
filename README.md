# Hands-on Project Portfolio

- **[Electronic Nose](#electronic-nose)** — ESP32-S3 and BME688 sensor prototype with wiring, serial-data capture and recorded orange-peel trials.
- **[OdorPrinter](#odorprinter)** — computational prototype for fitting odor recipes from a limited set of sources.
- **[RelayJar](#relayjar)** — two-handed practice prototype with interactive CAD and a playable lid-turning game.

## Electronic Nose

Jinchao Ma built an experimental electronic nose using an ESP32-S3 and a Bosch BME688. He wired and programmed the prototype to record gas resistance, humidity, temperature, and pressure during orange-peel exposure. An AI-assisted retrospective analysis found that gas resistance decreased in all ten recorded orange-peel trials, with a median drop of 65.6%.

| Hardware CAD layout (top view) | Expected V2 bench assembly (CAD render) |
| --- | --- |
| ![Top-down CAD layout of the V2 electronic nose](images/electronic-nose-v2-top-view.png) | ![Isometric CAD render of the planned V2 bench assembly](images/electronic-nose-v2-assembly.png) |

[Hardware documentation and source records](https://github.com/MichaelMa0102/electronic_nose#v2-hardware-design) · [Orange-peel trial results](https://github.com/MichaelMa0102/electronic_nose#orange-peel-trials)

## OdorPrinter

After studying PCA and singular value decomposition at Penn ESAP, Jinchao Ma proposed using a fixed set of ingredients to approximate many target scents. He asked which parts of that idea could be tested computationally before a lab experiment. The offline prototype encodes odor profiles and calculates mixture recipes. Codex assisted with the feasibility research, implementation and benchmark analysis.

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
