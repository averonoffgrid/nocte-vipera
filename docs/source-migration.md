# Historical source migration status

- [x] Obtain both historical archives and compare extracted files byte-for-byte.
- [x] Import a single baseline snapshot with nine source files, preserving file bytes.
- [x] Identify the original algorithm, viewer, sensor interface and implemented Modbus callbacks through static review.
- [x] Retain attribution and add third-party license notices.
- [x] Document build assumptions, register map and limitations.
- [ ] Obtain original technical PDF, schematic, board pinout and physical controller/optics identification.
- [ ] Confirm exact historical Arduino/Teensy toolchain and reproduce firmware build.
- [ ] Test actual sensor, Modbus and diagnostic viewer.
- [ ] Design adaptive background segmentation, centroid and zone processing.
- [ ] Validate installation geometry and measuring accuracy in real environments.
- [ ] Integrate with Nocte Network Designer and Home Assistant.
- [ ] Publish verified firmware release.

The archived firmware has not been compiled or run on physical hardware. The original source has not been modified. New development should be kept separate from the historical reference.

The root MIT license applies to original project work, with third-party licenses listed in [NOTICE.md](../NOTICE.md). The historical source files include preserved original notices.
