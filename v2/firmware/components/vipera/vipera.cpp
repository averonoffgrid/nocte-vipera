#include "vipera.h"
#include "MLX90640_I2C_Driver.h"
#include "esphome/core/log.h"
#include "esphome/core/hal.h"
#include <cstdio>
#include <cmath>
#include <cstring>
namespace esphome::vipera {
extern Vipera *active_device;
static const char *const TAG="vipera";
void Vipera::defaults_() {
  config_=ZoneConfig{};
  for(int z=0;z<ZONES;z++){
    auto &v=config_.zone[z];
    v.x=(z%2)*16;v.y=((z/2)%2)*12;v.w=16;v.h=12;v.enabled=z<4;
    snprintf(v.name,sizeof(v.name),"Zone %02d",z+1);
  }
}
void Vipera::setup() {
  if(active_device && active_device!=this){ESP_LOGE(TAG,"Only one MLX90640 supported per ESP");mark_failed();return;}
  active_device=this;
  defaults_();
  zone_pref_=global_preferences->make_preference<ZoneConfig>(0x56505202);
  ZoneConfig loaded{};
  if(zone_pref_.load(&loaded)&&loaded.version==config_.version){
    bool good=true;for(const auto &z:loaded.zone)good &= z.valid();
    if(good)config_=loaded;
  }
  background_pref_=global_preferences->make_preference<Background>(0x56504202);
  if(background_pref_.load(&background_) && background_.version==0x56504202){
    bool good=true;
    for(int i=0;i<N;i++){good &= background_.px[i]>=-400 && background_.px[i]<=1250;det_.bg[i]=background_.px[i]*0.1f;}
    det_.initialized=good;
  }
  if(valid_)valid_->publish_state(false);
  invalidate_();
  next_init_=millis()+200;
}
bool Vipera::init_() {
  const uint8_t addr=get_i2c_address();
  if(MLX90640_DumpEE(addr,words_)!=0 || MLX90640_ExtractParameters(words_,&params_)!=0 ||
     MLX90640_SetChessMode(addr)!=0 || MLX90640_SetRefreshRate(addr,refresh_)!=0){
    ESP_LOGW(TAG,"MLX initialization failed; retry in 5 s");return false;
  }
  std::fill(pixels_,pixels_+N,NAN);
  last_page_=-1;last_frame_=millis();have_frame_=false;
  ESP_LOGI(TAG,"MLX90640 ready, address 0x%02X / refresh code %u",addr,refresh_);
  return true;
}
void Vipera::loop() {
  uint32_t now=millis();
  if(!ready_){
    if(int32_t(now-next_init_)>=0){ready_=init_();next_init_=millis()+5000;}
    return;
  }
  if(now-last_frame_>=3000){
    invalidate_();ready_=false;next_init_=now+1000;return;
  }
  if(now-last_poll_<30)return;
  last_poll_=now;
  uint16_t status;
  if(MLX90640_I2CRead(get_i2c_address(),0x8000,1,&status)!=0){last_page_=-1;return;}
  if(!(status&8))return;
  if(!read_subpage_(status))last_page_=-1;
}
bool Vipera::read_subpage_(uint16_t status) {
  uint8_t addr=get_i2c_address();
  uint16_t after,control;
  if(MLX90640_I2CWrite(addr,0x8000,0x0030)!=0 ||
     MLX90640_I2CRead(addr,0x0400,832,words_)!=0 ||
     MLX90640_I2CRead(addr,0x8000,1,&after)!=0 ||
     (after&8) ||
     MLX90640_I2CRead(addr,0x800D,1,&control)!=0)return false;
  if((status&1)!=(after&1))return false;
  int page=status&1;
  words_[832]=control;words_[833]=page;
  ta_=MLX90640_GetTa(words_,&params_);
  if(!std::isfinite(ta_)||ta_<-40||ta_>85)return false;
  MLX90640_CalculateTo(words_,&params_,emissivity_,ta_-8.0f,pixels_);
  if(last_page_>=0 && last_page_!=page){
    if(correct_pixels_())process_frame_();
    last_page_=-1; // require a new pair, not a stale interleaved image
  }else last_page_=page;
  return true;
}
bool Vipera::correct_pixels_() {
  // Vendor calibration declares up to four defective or outlier pixels.
  bool bad[N]={};
  for(int i=0;i<5;i++){
    if(params_.brokenPixels[i]<N)bad[params_.brokenPixels[i]]=true;
    if(params_.outlierPixels[i]<N)bad[params_.outlierPixels[i]]=true;
  }
  for(int i=0;i<N;i++){
    if(!bad[i] && std::isfinite(pixels_[i]) && pixels_[i]>=-40 && pixels_[i]<=125)continue;
    if(!bad[i])return false; // no fabricating valid pixels for unexpected bad data
    float values[8];int n=0,x=i%W,y=i/W;
    for(int dy=-1;dy<=1;dy++)for(int dx=-1;dx<=1;dx++){
      int xx=x+dx,yy=y+dy,j=yy*W+xx;
      if(xx>=0&&xx<W&&yy>=0&&yy<H&&!bad[j]&&std::isfinite(pixels_[j])&&pixels_[j]>=-40&&pixels_[j]<=125)values[n++]=pixels_[j];
    }
    if(n<2)return false;
    for(int a=1;a<n;a++){float vv=values[a];int b=a;while(b>0&&values[b-1]>vv){values[b]=values[b-1];--b;}values[b]=vv;}
    pixels_[i]=values[n/2];
  }
  return true;
}
void Vipera::process_frame_(){
  uint32_t now=millis();
  last_frame_=now;have_frame_=true;invalidated_=false;++seq_;
  std::copy(pixels_,pixels_+N,snapshot_);
  if(valid_)valid_->publish_state(true);
  if(coll_cal_){
    for(int i=0;i<N;i++)calibration_[i]+=pixels_[i];
    if(++cal_samples_>=12){
      for(int i=0;i<N;i++){calibration_[i]/=cal_samples_;background_.px[i]=int16_t(std::lround(calibration_[i]*10));}
      det_.reset(calibration_,true);background_.version=0x56504202;
      if(!background_pref_.save(&background_)||!global_preferences->sync())ESP_LOGW(TAG,"Background persistence failed");
      coll_cal_=false;
      ESP_LOGI(TAG,"Empty-room calibration finished");
    } else {
      if(presence_)presence_->invalidate_state();
      for(auto *s:zone_sensor_)if(s)s->invalidate_state();
      return;
    }
  }
  const Result r=det_.evaluate(pixels_,config_);
  if(presence_)presence_->publish_state(global_hold_.update(r.any,now,on_delay_,off_delay_));
  for(int i=0;i<ZONES;i++){
    if(!zone_sensor_[i])continue;
    zone_sensor_[i]->publish_state(config_.zone[i].enabled?hold_[i].update(r.occupied[i],now,on_delay_,off_delay_):false);
  }
  if(ambient_ && seq_%4==1)ambient_->publish_state(ta_);
  if(blobs_ && seq_%4==1)blobs_->publish_state(r.blobs);
}
void Vipera::invalidate_(){
  have_frame_=false;last_page_=-1;coll_cal_=false;
  if(invalidated_)return;
  invalidated_=true;
  if(valid_)valid_->publish_state(false);
  if(presence_)presence_->invalidate_state();
  if(ambient_)ambient_->publish_state(NAN);
  if(blobs_)blobs_->publish_state(NAN);
  for(auto *s:zone_sensor_)if(s)s->invalidate_state();
  global_hold_.clear();for(auto &h:hold_)h.clear();
}
bool Vipera::set_zone(int slot,int x,int y,int w,int h,bool enabled,const std::string &name) {
  if(slot<1||slot>ZONES||x<0||y<0||w<1||h<1||x>=W||y>=H||w>W-x||h>H-y||name.empty()||name.size()>31)return false;
  Zone v{};v.x=x;v.y=y;v.w=w;v.h=h;v.enabled=enabled;
  memcpy(v.name,name.data(),name.size());
  Zone old=config_.zone[slot-1];config_.zone[slot-1]=v;
  if(!zone_pref_.save(&config_)||!global_preferences->sync()){
    config_.zone[slot-1]=old;
    zone_pref_.save(&config_);
    return false;
  }
  hold_[slot-1].clear();
  if(zone_sensor_[slot-1]){
    if(enabled)zone_sensor_[slot-1]->invalidate_state();
    else zone_sensor_[slot-1]->publish_state(false);
  }
  return true;
}
bool Vipera::calibrate_empty() {
  if(!frame_valid()||coll_cal_)return false;
  std::fill(calibration_,calibration_+N,0.0f);cal_samples_=0;coll_cal_=true;
  global_hold_.clear();for(auto &h:hold_)h.clear();
  return true;
}
void Vipera::frame_json(JsonObject root) const {
  root["valid"]=frame_valid();root["calibrating"]=coll_cal_;root["width"]=W;root["height"]=H;
  root["seq"]=seq_;root["scale"]=10;
  auto zs=root["zones"].to<JsonArray>();
  for(int i=0;i<ZONES;i++){
    auto z=zs.add<JsonObject>();const Zone &v=config_.zone[i];z["slot"]=i+1;z["x"]=v.x;z["y"]=v.y;z["w"]=v.w;z["h"]=v.h;
    z["name"]=v.name;z["enabled"]=bool(v.enabled);z["occupied"]=frame_valid()&&!coll_cal_&&v.enabled&&hold_[i].state;
  }
  // Response to an authenticated, on-demand API action only. No HA state/recorder upload.
  auto px=root["pixels"].to<JsonArray>();
  if(frame_valid())for(int i=0;i<N;i++)px.add(int(std::lround(snapshot_[i]*10.0f)));
}
void Vipera::dump_config(){
  ESP_LOGCONFIG(TAG,"Nocte Vipera: MLX90640 32x24, I2C 0x%02X, threshold %.1f C, min cluster %d",get_i2c_address(),det_.delta,det_.min_blob);
}
} // namespace esphome::vipera
