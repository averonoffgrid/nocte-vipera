# Legacy Modbus RTU register map

This map is derived directly from the 2019 Beta sketch and the `src/addresses.h` enum. It describes the implemented callbacks, not all placeholder enum values.

## Communication

- Default unit address: **100** (`DEFAULT_ID`).
- UART: **Serial1**, **9600 baud**.
- UART format: not explicitly specified by the sketch; `Serial1.begin(9600)` uses the selected Arduino core's default (commonly 8N1). Confirm the actual board.
- RS-485 direction control: digital pin 4. Physical transceiver connections and polarity are unverified.
- Read callbacks registered: FC01 and FC03 only. No configured write callback.

All addresses below are **zero-based protocol offsets** (not 1-based reference numbers).

| Function | Address | Content | Encoding |
| --- | ---: | --- | --- |
| FC01 | 0 | PRESENCE_ZONE_1 | 0 = absent, 1 = present |
| FC03 | 0–767 | Pixel temperatures | Celsius × 100, unsigned register conversion in legacy code |
| FC03 | 888 | SOFT_VERSION | Constant 3119 (meaning/date unverified) |
| FC03 | 889 | USART_SPEED | Placeholder, callback does not populate |
| FC03 | 890 | SLAVE_ID_EVENT | Current address, defaults to 100 |

Example: a positive temperature of 23.45 °C is intended to be represented by 2345 (subject to truncation of floating-point conversion). Use scale 0.01 for customary positive indoor temperatures. Negative and invalid temperature encoding is undefined for the existing sketch.

Read all 768 pixels in multiple FC03 requests. Under the standard maximum of 125 registers per request, seven requests cover the matrix (0, 125, 250, 375, 500, 625, 750; lengths 125, 125, 125, 125, 125, 125, 18). Actual limits and inter-request timing must be checked on the hardware. There is no frame sequence counter or snapshot lock, so a multi-request acquisition is not guaranteed to be a single thermal frame.

The row/column index convention used by the viewer is `index = row * 32 + column`, with rows 0–23 and columns 0–31. Installation orientation requires calibration.

## Example Home Assistant mapping (proposed, untested)

Use the actual serial adapter and validated UART settings. Start by exposing the presence coil and one positive temperature register; do not publish all raw pixels as ordinary Home Assistant entities. For the next firmware, add explicit signed fixed-point temperature, availability and frame sequence values, plus zone and position registers.

The remaining register enums in the source are not an implemented interface; do not infer support for relays, analog outputs, EEPROM settings or DS18B20 entries simply because their names appear in the header.
