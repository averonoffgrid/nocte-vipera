// Adapted transport for ESPHome I2C. Ancillary Melexis API is Apache-2.0.
#include "MLX90640_I2C_Driver.h"
#include "vipera.h"
namespace esphome::vipera { Vipera *active_device=nullptr; }
using esphome::vipera::active_device;
using esphome::i2c::ERROR_OK;
void MLX90640_I2CInit() {}
void MLX90640_I2CFreqSet(int) {} // bus frequency is configured by ESPHome
int MLX90640_I2CRead(uint8_t slave,unsigned int addr,unsigned int count,uint16_t *out) {
  if(!active_device || slave!=active_device->get_i2c_address() || !out) return -1;
  uint8_t buffer[128];
  while(count) {
    unsigned int n=std::min(count,64u);
    if(active_device->read_register16(uint16_t(addr),buffer,2*n)!=ERROR_OK) return -1;
    for(unsigned int i=0;i<n;++i) out[i]=(uint16_t(buffer[2*i])<<8)|buffer[2*i+1];
    out+=n;addr+=n;count-=n;
  }
  return 0;
}
int MLX90640_I2CWrite(uint8_t slave,unsigned int addr,uint16_t value) {
  if(!active_device || slave!=active_device->get_i2c_address())return -1;
  uint8_t buf[2]={uint8_t(value>>8),uint8_t(value)};
  return active_device->write_register16(uint16_t(addr),buf,2)==ERROR_OK?0:-1;
}
