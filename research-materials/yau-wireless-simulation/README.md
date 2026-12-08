# Yau Science Awards 2026 — short-frame receiver simulation

This code package accompanies the physics competition manuscript 《窄带干扰下短帧AI接收机的失效机制与检测门限迁移》. It covers the computer simulation of short-frame detection and decoding under narrowband interference. The archive contains Python source, configuration files and the frozen receiver models. It uses simulated input for the demo. Pluto hardware capture and archived IQ recordings are outside the scope of this package.

[Download the simulation archive](./Yau-2026-short-frame-receiver-simulation.zip)

Extract the archive and open the extracted folder. From that folder, run:

    python -m pip install -r requirements.txt
    python main.py check
    python main.py demo

The check verifies the frozen files, 32 simulation conditions and five pairs of receiver models. The demo generates and decodes a single simulated IQ record.
