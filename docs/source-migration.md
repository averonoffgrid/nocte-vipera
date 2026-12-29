# Historical source migration checklist

The public project home exists. The original source bundle has not yet been imported. Do not treat this repository as a validated firmware release.

## Import

- [ ] Obtain the historical beta firmware archive and the complete Arduino/Processing example.
- [ ] Obtain and review original design documentation privately. Do not automatically publish correspondence, personal contact data, credentials, private share links or unpublished material.
- [ ] Inventory file versions, source code, libraries, dependencies, authorship, build environment, firmware binaries and hardware documents.
- [ ] Check the redistribution permission and license of each historical and third-party file. Preserve notices and separate dependencies from original contributions.
- [ ] Inspect archive contents before extracting; exclude generated build artifacts, secrets and unnecessary binaries.
- [ ] Preserve the verified historical source and create a baseline commit independent of later modernization.

## Reproduction and development

- [ ] Identify actual microcontroller, board revision, sensor variant, pin mapping and communication protocol.
- [ ] Rebuild the legacy application with its original toolchain or document reproducible alternatives.
- [ ] Inspect the thermal-processing algorithm, serial output and Processing viewer.
- [ ] Establish a testable portable processing layer and simulated frame fixtures without publishing personal thermal imagery by default.
- [ ] Document updated hardware and software architecture, installation, calibration and integration examples.
- [ ] Validate detection and room zoning using the technical concept's acceptance tests.

The MIT license at the repository root applies to new original work; it does not automatically grant rights to the historical materials.
