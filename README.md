# Nocte Vipera

**Ceiling-mounted thermal-array presence and position sensor for building automation.**

Vipera is a Nocte Systems project conceived to locate people within a room using a low-resolution infrared thermal array. The goal is to enable lighting and other local automations based on occupied areas, not just motion.

> **Project status — source migration pending.** This repository is the public project home. The historical firmware and original design documentation have not yet been imported or reviewed. The Arduino/Processing example's file listing references the Melexis MLX90640 driver. Hardware revision, exact optics, wiring, original algorithm, protocol, and historical source redistribution permissions are not yet verified.

## Intended features

- Ceiling-facing-down passive thermal sensing; no visible-light camera.
- Detect the presence of a person and estimate their location within the sensor's field of view, including the potential to detect a stationary person.
- Configurable room zones for lighting, HVAC and other automations.
- Local processing and minimal data publication by default: presence, zone and estimated position.
- Future integration with Nocte Network Designer and Home Assistant; the original communication interface is not yet verified.

## How it is intended to work

```mermaid
flowchart TD
    A[Infrared thermal array] --> B[Calibrated temperature matrix]
    B --> C[Background model and thermal segmentation]
    C --> D[Candidate positions and tracking]
    D --> E[Room coordinate mapping and zone logic]
    E --> F[Local Nocte automations]
    E --> G[Home Assistant integration]
```

This diagram is a proposed architecture, not a reconstruction of the original firmware.

## Sensor reference

The Melexis MLX90640 is a 32 × 24-pixel (768-element) thermal array with I²C. It is offered with 55° × 35° and 110° × 75° nominal fields of view. See the [manufacturer datasheet](https://www.melexis.com/-/media/files/documents/datasheets/mlx90640-datasheet-melexis.pdf) and [manufacturer driver](https://github.com/melexis/mlx90640-library). The installed optical variant must be confirmed from the original hardware.

## Development

- [Technical concept and validation plan](docs/concept.md)
- [Source migration checklist](docs/source-migration.md)

Firmware build instructions and pin mappings will be added only after the actual source and hardware have been inspected. This repository does not yet contain a flashable firmware release.

## License

New original project contributions are licensed under [MIT](LICENSE). Historical sources and third-party libraries are subject to their own verified terms; the repository license does not relicense them.

---

## PL — Nocte Vipera

Sufitowy czujnik obecności i położenia oparty na matrycy termicznej IR. Ma umożliwić sterowanie oświetleniem i pozostałą automatyką w zależności od miejsca przebywania człowieka, a nie wyłącznie od wykrycia ruchu. 

Projekt jest na etapie migracji źródeł. Dokumentacja techniczna i firmware z pierwotnego projektu zostaną dodane po weryfikacji; przedstawiona architektura stanowi plan dalszego rozwoju, a nie potwierdzony opis starego oprogramowania.
