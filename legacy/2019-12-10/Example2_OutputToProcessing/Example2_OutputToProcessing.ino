/*
  Output the temperature readings to all pixels to be read by a Processing visualizer
  By: Nathan Seidle
  SparkFun Electronics
  Date: May 22nd, 2018
  License: MIT. See license file for more information but you can
  basically do whatever you want with this code.

  Feel like supporting open source hardware?
  Buy a board from SparkFun! https://www.sparkfun.com/products/14769

  This example outputs 768 temperature values as fast as possible. Use this example
  in conjunction with our Processing visualizer.

  This example will work with a Teensy 3.1 and above. The MLX90640 requires some
  hefty calculations and larger arrays. You will need a microcontroller with 20,000
  bytes or more of RAM.

  This relies on the driver written by Melexis and can be found at:
  https://github.com/melexis/mlx90640-library

  Hardware Connections:
  Connect the SparkFun Qwiic Breadboard Jumper (https://www.sparkfun.com/products/14425)
  to the Qwiic board
  Connect the male pins to the Teensy. The pinouts can be found here: https://www.pjrc.com/teensy/pinout.html
  Open the serial monitor at 115200 baud to see the output
*/

#include <Wire.h>

#include "MLX90640_API.h"
#include "MLX90640_I2C_Driver.h"
#include "src/ModbusSlave.h"
#include "src/addresses.h"

/* slave id = 1, control-pin = 8, baud = 9600
*/
#define CTRL_PIN 4
#define BAUDRATE 9600
#define SOFT_DATE  3119


#define PIN_MODE_INPUT 0
#define PIN_MODE_OUTPUT 1

//temp variable
#define DEFAULT_ID 100
volatile uint8_t SLAVE_ID = DEFAULT_ID;

volatile bool presence_zone_1;

const byte MLX90640_address = 0x33; //Default 7-bit unshifted address of the MLX90640

#define TA_SHIFT 8 //Default shift for MLX90640 in open air
#define PRESENCE_PIN 13 //Default shift for MLX90640 in open air
#define PRESENCE_TEMP_DIFFERENCE 4.00 //roznica temperatury przy ktorej ma wystapic detekcja obecnosci
#define PIXEL_COUNT 10 //ilosc pikseli z wyzsza temperatura
float mlx90640To[768];
paramsMLX90640 mlx90640;

Modbus slave(Serial1, SLAVE_ID, CTRL_PIN);


void setup()
{
  Wire.begin();
  Wire.setClock(800000); //Increase I2C clock speed to 400kHz
  pinMode(PRESENCE_PIN, OUTPUT);
  pinMode(CTRL_PIN, OUTPUT);

  digitalWrite(PRESENCE_PIN, LOW);
  Serial.begin(115200); //Fast serial as possible

//  while (!Serial); //Wait for user to open terminal
  //Serial.println("MLX90640 IR Array Example");

  if (isConnected() == false)
  {
    Serial.println("MLX90640 not detected at default I2C address. Please check wiring. Freezing.");
    while (1);
  }

  //Get device parameters - We only have to do this once
  int status;
  uint16_t eeMLX90640[832];
  status = MLX90640_DumpEE(MLX90640_address, eeMLX90640);
  if (status != 0)
    Serial.println("Failed to load system parameters");

  status = MLX90640_ExtractParameters(eeMLX90640, &mlx90640);
  if (status != 0)
    Serial.println("Parameter extraction failed");

  //Once params are extracted, we can release eeMLX90640 array

  //MLX90640_SetRefreshRate(MLX90640_address, 0x02); //Set rate to 2Hz
  // MLX90640_SetRefreshRate(MLX90640_address, 0x03); //Set rate to 4Hz
  MLX90640_SetRefreshRate(MLX90640_address, 0x05); //Set rate to 16Hz
  //  MLX90640_SetRefreshRate(MLX90640_address, 0x06); //Set rate to 32Hz
  //MLX90640_SetRefreshRate(MLX90640_address, 0x07); //Set rate to 64Hz

  slave.cbVector[CB_READ_COILS] = readCoil; //1
  slave.cbVector[CB_READ_HOLDING_REGISTERS] = HoldingRegister;
    
  Serial1.begin(9600);
  slave.begin(9600);


}

void loop()
{

  slave.poll();

  long startTime = millis();
  for (byte x = 0 ; x < 2 ; x++)
  {
    uint16_t mlx90640Frame[834];
    int status = MLX90640_GetFrameData(MLX90640_address, mlx90640Frame);

    float vdd = MLX90640_GetVdd(mlx90640Frame, &mlx90640);
    float Ta = MLX90640_GetTa(mlx90640Frame, &mlx90640);

    float tr = Ta - TA_SHIFT; //Reflected temperature based on the sensor ambient temperature
    float emissivity = 0.95;

    MLX90640_CalculateTo(mlx90640Frame, &mlx90640, emissivity, tr, mlx90640To);
  }
  long stopTime = millis();
  float lowest_temp = 50; //ustaw na nowo zmienne detekcji najmniejszej temperatury
  float highest_temp = 0; //ustaw na nowo zmienne detekcji najmniejszej temperatury
  for (int x = 0 ; x < 768 ; x++)
  {
    if (lowest_temp > mlx90640To[x]) {
      lowest_temp = mlx90640To[x];
    }
    if (highest_temp < mlx90640To[x]) {
      highest_temp = mlx90640To[x];
    }

        Serial.print(mlx90640To[x], 2); //wykomentowana linijka wysylki do obrazowania linijka 1/3
        Serial.print(","); //wykomentowana linijka wysylki do obrazowania linijka 2/3
  }

    Serial.println(""); //wykomentowana linijka wysylki do obrazowania linijka 3/3
  
int count_pixels=0;
  for (int x = 0 ; x < 768 ; x++)
  {
    if (mlx90640To[x]>(PRESENCE_TEMP_DIFFERENCE+lowest_temp)) {
      if(count_pixels++>=PIXEL_COUNT){
        break;
      }
    }
  }
//
  if ( (count_pixels) >= PIXEL_COUNT) {
    digitalWrite(PRESENCE_PIN, HIGH);
    presence_zone_1 = true;
  } else {
    digitalWrite(PRESENCE_PIN, LOW);
    presence_zone_1 = false;
  }


  
//  if ( (highest_temp - lowest_temp) >= PRESENCE_TEMP_DIFFERENCE) {
//    digitalWrite(PRESENCE_PIN, HIGH);
//    presence_zone_1 = true;
//  } else {
//    digitalWrite(PRESENCE_PIN, LOW);
//    presence_zone_1 = false;
//  }

}

//Returns true if the MLX90640 is detected on the I2C bus
boolean isConnected()
{
  Wire.beginTransmission((uint8_t)MLX90640_address);
  if (Wire.endTransmission() != 0)
    return (false); //Sensor did not ACK
  return (true);
}



uint8_t readCoil(uint8_t fc, uint16_t address, uint16_t length) {
  //address++;
  Serial.println("readCoil 1");

  bool read_input;
  bool value;
  //chwilow zwracam zera
  for (int i = 0; i < length; i++) {

    switch (address + i) {
      case PRESENCE_ZONE_1:
        //        EEPROM.get(PIN_TK1_EE * 2, value);
        slave.writeCoilToBuffer(i, presence_zone_1);
        break;
      default:
        break;
    }
  }
  return STATUS_OK;
}


/**
   Handel Read Holding Registers (FC=03)
   write back the values from eeprom (holding registers).
*/
uint8_t HoldingRegister(uint8_t fc, uint16_t address, uint16_t length) {
  uint16_t eepromValue;
  //address++;
  Serial.println("HoldingRegister 3 ");
  Serial.println(address);

  // read program memory.
  for (int i = 0; i < length; i++) {

    if ((address + i) <= LAST_PIXEL_ADDRES) {
          Serial.println(address + i);
                  Serial.println((mlx90640To[address + i]));
//          if ((sensors.getTemp(sensor_address_array[address + i - DS_SENSOR1])) != 0xE480) {
            slave.writeRegisterToBuffer(i, (mlx90640To[address + i]) * 100);
//          } else {
//            slave.writeRegisterToBuffer(i, 0xFFFF);
//          }

          //        Serial.print("DS_SENSOR1_converted: ");
          //        Serial.println(sensors.getTempCByIndex(0));
          //        Serial.print("DS_SENSOR1_raw: ");
          //        Serial.println(sensors.getTemp(tempDeviceAddress));
          //Wyswietlenie informacji
//          break;
    } else {
      switch (address + i) {


        case SLAVE_ID_EVENT:
          slave.writeRegisterToBuffer(i, SLAVE_ID);
          break;

        case SOFT_VERSION:
          //        Serial.println("softdate");
          slave.writeRegisterToBuffer(i, SOFT_DATE);
          break;
        case USART_SPEED:
//          EEPROM.get(UART_SPEED_EE * 2, eepromValue);
//          slave.writeRegisterToBuffer(i, eepromValue * 10);
          break;
        default:
          break;
      }
    }




  }

  return STATUS_OK;
}
