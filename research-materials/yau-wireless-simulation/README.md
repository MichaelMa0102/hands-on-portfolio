# Yau Science Awards 2026 — short-frame receiver simulation

This code package accompanies the physics competition manuscript *Failure Mechanisms and Detection Threshold Transfer for Short-Frame AI Receivers under Narrowband Interference*. It covers the computer simulation of short-frame detection and decoding under narrowband interference. The archive contains Python source, configuration files, and frozen receiver models. Its demo uses simulated input. Pluto hardware capture and archived IQ recordings are outside the scope of this package.

[Download the simulation archive](./Yau-2026-short-frame-receiver-simulation.zip)

Extract the archive and open the extracted folder. From that folder, run:

    python -m pip install -r requirements.txt
    python main.py check
    python main.py demo

The check verifies the frozen files, 32 simulation conditions and five pairs of receiver models. The demo generates and decodes a single simulated IQ record.
