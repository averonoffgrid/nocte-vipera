#pragma once
#include <algorithm>
#include <array>
#include <cmath>
#include <cstdint>
#include <cstring>

namespace esphome::vipera {
constexpr int W=32,H=24,N=W*H,ZONES=16;
struct Zone {
  uint8_t x=0,y=0,w=1,h=1,enabled=0;
  char name[32]{};
  bool valid() const { return w>0 && h>0 && x<W && y<H && int(x)+w<=W && int(y)+h<=H && enabled<=1 && name[31]==0; }
  bool contains(int px,int py) const { return enabled && px>=x && px<int(x)+w && py>=y && py<int(y)+h; }
};
struct ZoneConfig {
  uint32_t version=0x56505202;
  Zone zone[ZONES];
};
struct Result {
  std::array<bool,ZONES> occupied{};
  bool any=false;
  int blobs=0;
};
class Detector {
 public:
  std::array<float,N> bg{};
  bool initialized=false;
  float delta=2.5f;
  int min_blob=4;
  void reset(const float *frame,bool empty) {
    if (empty) std::copy(frame,frame+N,bg.begin());
    else {
      std::copy(frame,frame+N,work_.begin());
      std::nth_element(work_.begin(),work_.begin()+N/2,work_.end());
      bg.fill(work_[N/2]);
    }
    initialized=true;
  }
  Result evaluate(const float *frame,const ZoneConfig &cfg) {
    if (!initialized) reset(frame,false);
    Result res;
    mark_.fill(0);
    for(int i=0;i<N;i++) {
      if (!std::isfinite(frame[i])) continue;
      const float diff=frame[i]-bg[i];
      if (diff>=delta) mark_[i]=1;
      // Do not learn occupied/hot pixels into background.
      else if (diff < delta*0.5f) bg[i]+=std::clamp(diff,-0.5f,0.5f)*0.025f;
    }
    for (int i=0;i<N;i++) {
      if (mark_[i]!=1) continue;
      int head=0,tail=0; queue_[tail++]=uint16_t(i);mark_[i]=2;
      std::array<int,ZONES> support{};
      while(head<tail) {
        const int idx=queue_[head++],x=idx%W,y=idx/W;
        for(int z=0;z<ZONES;z++) if(cfg.zone[z].contains(x,y)) support[z]++;
        for(int dy=-1;dy<=1;dy++) for(int dx=-1;dx<=1;dx++) {
          const int xx=x+dx,yy=y+dy;
          if(xx<0||xx>=W||yy<0||yy>=H)continue;
          const int j=yy*W+xx;
          if(mark_[j]==1) {mark_[j]=2;queue_[tail++]=uint16_t(j);}
        }
      }
      if(tail>=min_blob) {
        res.any=true; res.blobs++;
        for(int z=0;z<ZONES;z++) if(support[z]>=2)res.occupied[z]=true;
      }
    }
    return res;
  }
 private:
  std::array<float,N> work_{};
  std::array<uint8_t,N> mark_{};
  std::array<uint16_t,N> queue_{};
};
struct Hold {
  bool state=false, pending=false, candidate=false;
  uint32_t since=0;
  bool update(bool raw,uint32_t now,uint32_t on_ms,uint32_t off_ms) {
    if(raw==state) {pending=false;return state;}
    if(!pending || raw!=candidate){pending=true;candidate=raw;since=now;}
    if(uint32_t(now-since)>=(raw?on_ms:off_ms)){state=raw;pending=false;}
    return state;
  }
  void clear(){state=false;pending=false;}
};
}  // namespace esphome::vipera
