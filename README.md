# Hands-on Project Portfolio

- **[Electronic Nose](https://github.com/MichaelMa0102/electronic_nose)** — ESP32-S3 and BME688 sensor prototype with wiring, serial-data capture and recorded orange-peel trials.
- **[OdorPrinter](#odorprinter)** — computational prototype for fitting odor recipes from a limited set of sources.
- **[RelayJar](#relayjar)** — two-handed practice prototype with exterior CAD and a simulated Lighthouse feedback interface.

## OdorPrinter

After studying PCA and singular value decomposition at Penn ESAP, Jinchao Ma proposed using a fixed set of ingredients to approximate many target scents. He asked which parts of that idea could be tested computationally before a lab experiment. The offline prototype encodes odor profiles and calculates mixture recipes. Codex assisted with the feasibility research, implementation and benchmark analysis.

The benchmark used 1,293 profiles to set the sources, then tested 976 held-out profiles from entire food and drink categories. Any training profile that shared a source DOI with a held-out profile was excluded. The 203 premixed sources and the 203 corresponding single-compound sources both met the error threshold on the same 736 profiles.

![At the same 203-channel limit, both inventories met the composition error threshold on the same 736 of 976 held-out profiles](images/odorprinter-holdout.png)

The benchmark evaluates modeled composition against reported chemical profiles. Measuring concentrations at a physical outlet and testing perceived similarity are future steps. [KFO-Atlas v2 source data](https://zenodo.org/records/22291472)

## RelayJar

RelayJar is a student team prototype for a two-handed practice task. One hand steadies the container while the other turns its lid. The team built a paper grip mockup and small fit samples and used a browser simulation to explore feedback for a practice session.

**Jinchao Ma's role.** Jinchao is the team's captain and leads the systems and verification work. This includes defining how to check grip, rotation and repetition counting and planning a comparison against a conventional container. The CAD and interaction prototype are team work. Codex assisted with development documentation, web presentation and CAD visuals.

### Prototype evidence

#### Exterior CAD rendering

![Rendering of the RelayJar enclosure and settings pod](images/relayjar-exterior.webp)

The rendering shows the exterior of the R3.1 concept. The team is preparing its first-round Conrad Challenge China materials.

#### Lighthouse feedback simulation

![Simulated Lighthouse interface showing a completed practice sequence](images/lighthouse-simulation.png)

The Lighthouse interface gives visual feedback as a practice sequence progresses. The screenshot uses simulated input. Hardware measurements on a fully assembled unit and clinical evaluation are pending.
