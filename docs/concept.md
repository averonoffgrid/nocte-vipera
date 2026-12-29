# Proposed technical concept

This is a development proposal, not a description of the recovered 2019 firmware.

## Sensing and geometry

Use a downward-facing thermal array to observe a room. The MLX90640 has 32 columns and 24 rows. Its two manufacturer's nominal optical variants are 55° × 35° and 110° × 75°; identify the actual variant before configuring geometry.

For a sensor perpendicular to a flat plane, a first-order geometric estimate of its footprint is:

- width = 2 × d × tan(horizontal FOV / 2)
- depth = 2 × d × tan(vertical FOV / 2)

Here d is distance to the plane being observed, not necessarily the ceiling-to-floor height. For an example 2.50 m ceiling and a floor-plane estimate, the 55° × 35° variant gives approximately 2.60 × 1.58 m, and the 110° × 75° variant approximately 7.14 × 3.84 m. A person's head/body is closer to the sensor; these numbers are geometric coverage, not guaranteed detection range or location accuracy. Validate lens distortion, rotation, height, occlusions and individual pixel response against calibration points.

## Proposed data pipeline

1. Read a complete calibrated 32 × 24 frame, reject invalid samples, timestamp the frame.
2. Maintain a slowly adapting per-pixel background baseline; freeze updates where a candidate is present so a stationary person is not immediately absorbed.
3. Segment contiguous warm deviations; filter noise and small unstable regions.
4. Calculate weighted centroids in sensor coordinates; associate candidates in time and estimate confidence. Retain occupancy with configurable hysteresis and release time.
5. Map sensor coordinates to room zones using installation-specific calibration; support exclusion masks for radiators, sunlit patches and other known warm objects.
6. Publish only validated state and diagnostics; on missing frames publish unavailable rather than falsely reporting absence.

Warm objects, pets, direct sunlight, ambient temperature, clothing, occlusions and airflow can produce false positives or missed detections. Person counting and multi-person tracking are research targets, not verified capabilities.

## Proposed interface

Names are provisional, not present in the original protocol:

| Signal | Proposed type | Meaning |
| --- | --- | --- |
| presence | boolean | Occupied sensor area after hysteresis |
| occupied_zones | set of zone IDs | Current occupied configured regions |
| position_x / position_y | normalized float | Estimated centroid relative to configured room map, only when valid |
| confidence | 0–1 | Candidate reliability indicator, not calibrated probability |
| device_status | enum | initializing, ready, degraded, unavailable |

Nocte Network Designer can bind zone state to relay or dimmer functions. Home Assistant can expose presence and zone binary sensors and optional diagnostic attributes. Raw thermal frames should be disabled by default in routine operation; use a development viewer only when enabled.

## Validation before first firmware release

- Inventory controller, exact sensor part, power rails, I²C wiring, optics, enclosure and firmware revision.
- Reproduce the original firmware build and diagnostic data stream before proposing changes.
- Capture consented or synthetic frames for no occupancy, person standing still, person walking, two people, a pet, radiators, solar heating and frame loss.
- Validate room-coordinate orientation at known locations, repeat at several positions and report measured errors.
- Record false activations, missed detections, response latency and occupancy release behavior; test steady-state operation across ambient temperatures.
- Confirm the automation remains local and degraded communication does not falsely switch occupancy to absent.
- Validate installation and applicable electrical safety requirements before deployment.

## Reference

- [Melexis MLX90640 datasheet](https://www.melexis.com/-/media/files/documents/datasheets/mlx90640-datasheet-melexis.pdf)
- [Melexis driver](https://github.com/melexis/mlx90640-library)
