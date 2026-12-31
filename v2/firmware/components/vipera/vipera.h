#pragma once
#include <array>
#include <string>
#include <cstdint>
#include "esphome/core/component.h"
#include "esphome/core/hal.h"
#include "esphome/core/preferences.h"
#include "esphome/components/i2c/i2c.h"
#include "esphome/components/binary_sensor/binary_sensor.h"
#include "esphome/components/sensor/sensor.h"
#include "esphome/components/json/json_util.h"
#include "MLX90640_API.h"
#include "detector.h"

namespace esphome::vipera {
class Vipera : public Component, public i2c::I2CDevice {
 public:
  void setup() override;
  void loop() override;
  void dump_config() override;
  float get_setup_priority() const override { return setup_priority::DATA; }
  void set_presence(binary_sensor::BinarySensor *s) { presence_=s; }
  void set_valid(binary_sensor::BinarySensor *s) { valid_=s; }
  void set_zone_sensor(int n,binary_sensor::BinarySensor *s){if(n>=0 && n<ZONES) zone_sensor_[n]=s;}
  void set_ambient(sensor::Sensor *s){ambient_=s;}
  void set_blobs(sensor::Sensor *s){blobs_=s;}
  void set_threshold(float t){det_.delta=t;}
  void set_min_blob(int n){det_.min_blob=n;}
  void set_emissivity(float e){emissivity_=e;}
  void set_on_delay(uint32_t v){on_delay_=v;}
  void set_off_delay(uint32_t v){off_delay_=v;}
  void set_refresh(uint8_t v){refresh_=v;}
  bool set_zone(int slot,int x,int y,int w,int h,bool enabled,const std::string &name);
  bool calibrate_empty();
  void frame_json(JsonObject root) const;
  bool frame_valid() const {return have_frame_ && (millis()-last_frame_)<3000;}
 protected:
  bool init_();
  bool read_subpage_(uint16_t status);
  bool correct_pixels_();
  void process_frame_();
  void invalidate_();
  void defaults_();
  paramsMLX90640 params_{};
  uint16_t words_[834]{};
  float pixels_[N]{};
  float snapshot_[N]{};
  float calibration_[N]{};
  float emissivity_=0.95f,ta_=NAN;
  uint8_t refresh_=3; // MLX refresh code 3 = 4 Hz subpages, ~2 complete frames/s
  int last_page_=-1;
  bool have_frame_=false,ready_=false,invalidated_=false,coll_cal_=false;
  uint8_t cal_samples_=0;
  uint32_t last_poll_=0,last_frame_=0,next_init_=0,seq_=0,on_delay_=300,off_delay_=4000;
  ZoneConfig config_{};
  ESPPreferenceObject zone_pref_{},background_pref_{};
  struct Background { uint32_t version=0x56504202; int16_t px[N]{}; } background_{};
  Detector det_{};
  Hold hold_[ZONES]{},global_hold_{};
  binary_sensor::BinarySensor *presence_=nullptr,*valid_=nullptr,*zone_sensor_[ZONES]{};
  sensor::Sensor *ambient_=nullptr,*blobs_=nullptr;
};
} // namespace esphome::vipera
