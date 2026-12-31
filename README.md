# Nocte Vipera

> **NEW — Vipera R2.0 EVT (31 December 2026):** [design and firmware](v2/README.md) · [KiCad & manufacturing](v2/hardware/) · [ESPHome](v2/firmware/) · [Home Assistant zone editor](v2/home-assistant/) · [3D printable enclosure](v2/mechanical/). R2 is a compiled, electrically rule-checked engineering prototype; hardware and live Home Assistant validation are pending. The 2019 archive below remains unchanged.

**Ceiling-mounted thermal-array presence and position sensor for local building automation.**

Vipera uses a Melexis MLX90640 thermal array to detect warm objects and estimate room occupancy without a visible-light camera. Its original goal was to control lighting and other automations based on a person's location.

**Status:** The 2019 beta source is now archived and statically reviewed. It implements basic full-frame presence detection, a diagnostic thermal-image viewer, and Modbus RTU reads. Position estimation, multiple zones and person counting are planned improvements, not features of the original firmware. Hardware and toolchain reproduction are pending; no verified flashable release is available.

## What's in this repository

- [Original Arduino beta firmware, 2019-12-10](legacy/2019-12-10/Example2_OutputToProcessing/Example2_OutputToProcessing.ino)
- [Original Processing thermal viewer](legacy/2019-12-10/Example2_OutputToProcessing/MLXHeatCam/MLXHeatCam.pde)
- [Legacy firmware analysis and setup guide](docs/legacy-firmware.md)
- [Modbus RTU register map](docs/modbus-rtu.md)
- [Proposed localization and Nocte integration](docs/concept.md)
- [Migration and validation status](docs/source-migration.md)
- [Third-party notices and licenses](NOTICE.md)

Both imported archives contained precisely the same nine source files. A single historical snapshot preserves their bytes; the original SHA-256 checksums are recorded [here](legacy/2019-12-10/SHA256SUMS).

## What the beta does

| Feature | Legacy implementation |
|---|---|
| Thermal sensor | MLX90640, 32 × 24 = 768 temperature values |
| I²C | 7-bit address 0x33; configured bus 800 kHz |
| Sensor refresh | Configured 16 Hz (not measured complete-frame rate) |
| Presence | True when at least 10 pixels are >4 °C warmer than the frame minimum |
| Presence output | Digital pin 13, active high |
| Modbus RTU | Serial1, unit 100, 9600 baud, direction control pin 4 |
| Temperature registers | FC03, zero-based addresses 0–767, temperature × 100 |
| Presence coil | FC01, zero-based address 0 |
| Visualizer | Serial CSV / Processing, nominal 115200 baud |

The upstream example targets Teensy 3.1 or later; the actual Vipera controller and optics are not established by the archive. Do not assume a board pinout or power topology. 

## Roadmap

```mermaid
flowchart TD
    A[MLX90640 temperature matrix] --> B[Calibrated frames]
    B --> C[Adaptive background and thermal segmentation]
    C --> D[Person candidate centroids and tracking]
    D --> E[Calibrated room coordinates and zones]
    E --> F[Local Nocte Network Designer bindings]
    E --> G[Home Assistant entities]
```

This diagram represents the intended next-generation architecture, not the original beta algorithm.

## License

New original project contributions are MIT-licensed. Historical sources include code from SparkFun (MIT), Melexis (Apache-2.0) and ArduinoModbusSlave (ISC). Their respective notices and licenses apply; see [NOTICE.md](NOTICE.md).

## PL — Nocte Vipera

Sufitowy czujnik obecności i położenia oparty na matrycy termicznej IR. Oryginalny firmware Beta wykrywa obecność w jednym polu, przekazuje temperaturę każdego z 768 pikseli po Modbus RTU i współpracuje z wizualizatorem Processing. Kolejny etap to lokalizacja człowieka, strefy pomieszczenia oraz powiązania z automatyką Nocte i Home Assistant. Kod historyczny zachowano bez zmian funkcjonalnych; nie potwierdzono jeszcze kompilacji ani działania na rzeczywistym sprzęcie.
