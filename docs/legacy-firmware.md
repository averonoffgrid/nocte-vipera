# Vipera Beta — 2019-12-10

## Source inventory and scope

The historical Arduino sketch is an adaptation of SparkFun's MLX90640 Example 2. Two delivered ZIPs contained nine identical source files, including the Melexis API, Arduino I²C driver, Processing sketch, ModbusSlave implementation and a large register enumeration. No schematic, PCB file, enclosure model or original technical PDF was included.

The source is preserved at [legacy/2019-12-10/Example2_OutputToProcessing](../legacy/2019-12-10/Example2_OutputToProcessing). This review is static; no hardware target or successful build has been verified.

## Original processing

1. Initialize Wire and set its clock to 800,000 Hz; probe I²C address 0x33.
2. Read 832 EEPROM words and extract factory calibration.
3. Set refresh register to 0x05 (16 Hz).
4. Poll the Modbus server and request two sensor subpages in a loop.
5. For each subpage, calculate temperature using emissivity 0.95 and reflected-temperature estimate Ta − 8 °C.
6. Determine the minimum and maximum of the 768-element temperature array; the minimum accumulator starts at 50 °C, the maximum at 0 °C.
7. Emit temperatures as comma-separated decimal values to Serial (115200).
8. Count pixels strictly above the minimum + 4 °C. Switch presence on if at least 10 pixels meet this criterion. The loop may count an eleventh pixel before breaking, but the effective decision threshold is 10.
9. Set digital pin 13 and Modbus coil 0 to the presence state.

No centroid, position calculation, spatial clustering, person classification, multiple zones, background learning, debounce or stationary-person tracking exists in this beta. Warm stationary objects satisfy the same criterion as people. The algorithm is not a motion detector; a stationary person may remain detectable when sufficiently warmer than the background.

## Potential hardware

| Item | Information from source |
| --- | --- |
| Sensor | MLX90640, address 0x33, 768 pixels |
| Example lineage | SparkFun Qwiic example for Teensy 3.1 or later; Processing comments mention Teensy 3.2 |
| I²C speed | 800 kHz configured (comment says 400 kHz; code takes precedence) |
| Presence pin | D13 active high |
| Modbus UART | Serial1, 9600 baud |
| RS-485 direction pin | D4, initially low |
| Debug/thermal CSV | Serial, 115200 baud |

The exact microcontroller, board wiring, supply, serial transceiver circuitry, optics, and physical terminals are unknown. GPIO numbers above refer to the Arduino board pin numbering, not verified connector positions. The example comments suggest a platform with at least 20 kB of RAM; actual compile memory usage remains unmeasured.

## Reproduction instructions (pending hardware identification)

1. Install Arduino IDE with the correct board support package once the actual board has been confirmed.
2. Open the original sketch from its containing folder. The sensor and Modbus support sources are bundled; Wire is supplied by the board core.
3. Select the matching board and port, compile, then verify wiring before any upload to real hardware. Do not assume a Teensy pinout solely from the upstream example.
4. For diagnosis, use the USB/serial port carrying the CSV, or open the [Processing viewer](../legacy/2019-12-10/Example2_OutputToProcessing/MLXHeatCam/MLXHeatCam.pde) in the Processing IDE with its serial library.
5. The viewer selects `Serial.list()[1]`; use the correct device index for your machine and close other applications accessing the port. It draws 32 × 24 cells, interpolates visually with a blur filter and displays a dynamic temperature legend.
6. Verify Modbus settings using [the register map](modbus-rtu.md).

## Issues found by static inspection

- Sensor frame-read return status is ignored; the driver also returns success on an I²C read NACK and does not check the full received byte count.
- Two subpage reads do not explicitly verify that both distinct subpages arrived; stale/invalid values may be used. The driver has a data-ready busy-wait without a timeout.
- The minimum-based detector is vulnerable to outliers, cold surfaces, hot appliances, radiators, sun and pets; it has no spatial validation, background mask, hysteresis or delayed release.
- The configured 16 Hz sensor rate is not the measured full valid frame rate. Serial CSV and acquisition can limit throughput, and Modbus is polled only once per loop.
- The debug logs from Modbus callbacks share the CSV port, so they can break the viewer's frame parser.
- Temperature registers use an implicit float-to-uint16 conversion. Negative values, non-finite values and range behavior need a defined representation with validation.
- The legacy address list contains many unrelated template enums that are not implemented. Unsupported addresses are not consistently rejected.
- The viewer assumes the second serial port exists and relies on fixed input-availability and string-length conditions; malformed or partial frames can fail parsing. It is not a robust production UI.

## Proposed next version

Keep this original snapshot intact. Build a modern firmware layer with an explicit board target, a robust validated two-subpage reader, adaptive background, connected warm regions, centroid coordinates, zone masks and configurable hold time. Publish states independently of raw frames.
