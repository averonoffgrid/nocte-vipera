# Third-party attribution and licensing

The nine source files in legacy/2019-12-10/Example2_OutputToProcessing are preserved byte-for-byte from the project archives. They include upstream components with distinct licensing terms. The root MIT license covers original project contributions, not a relicense of third-party code.

| Files | Attribution and terms |
| --- | --- |
| Example2_OutputToProcessing.ino | SparkFun Electronics, Nathan Seidle (2018), adapted for Vipera (Modbus and detection); MIT. |
| MLXHeatCam/MLXHeatCam.pde | SparkFun Electronics, Nick Poole (2018); MIT. |
| MLX90640_API.cpp/.h and MLX90640_I2C_Driver.cpp/.h | Melexis N.V. (2017); Apache License 2.0. Bundled driver includes an Arduino Wire adaptation; exact upstream revision not established. |
| src/ModbusSlave.cpp/.h | Modified ArduinoModbusSlave, by Yaacov Zamir, Andrew Voznytsa and Soroush Falahati; ISC. The archived files lack their upstream header; the upstream source notice is reproduced in LICENSES/ArduinoModbusSlave-ISC.txt. Exact fork revision is not confirmed. |
| src/addresses.h and Vipera-specific additions | Original project contributions, MIT. |

Source repositories:

- [SparkFun MLX90640 Arduino Example and license](https://github.com/sparkfun/SparkFun_MLX90640_Arduino_Example/blob/master/LICENSE.md)
- [Melexis MLX90640 library](https://github.com/melexis/mlx90640-library)
- [ArduinoModbusSlave 2019 reference source and license notice](https://github.com/yaacov/ArduinoModbusSlave/blob/be5530159edf6241c1f20e0aef525095fa5a00ec/src/ModbusSlave.cpp)

License texts:
- [SparkFun code MIT](LICENSES/SparkFun-MIT.txt)
- [Apache License 2.0](LICENSES/Apache-2.0.txt)
- [ArduinoModbusSlave ISC](LICENSES/ArduinoModbusSlave-ISC.txt)

The project archive is a modified example and library collection; the original upstream authors do not endorse Vipera. Upstream license notices have been supplemented in this distribution without changing the historical files.
