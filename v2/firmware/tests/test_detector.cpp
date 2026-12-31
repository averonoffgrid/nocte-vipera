#include "../components/vipera/detector.h"
#include <cassert>
#include <cstdio>
using namespace esphome::vipera;
int main(){
 Detector d; ZoneConfig c{}; c.zone[0]={0,0,16,12,1,"Entry"};c.zone[1]={16,0,16,12,1,"Sofa"};c.zone[2]={0,12,16,12,1,"Dining"};c.zone[3]={16,12,16,12,1,"Desk"};
 float frame[N];std::fill(frame,frame+N,21.0f);d.reset(frame,true);
 assert(!d.evaluate(frame,c).any);
 frame[2*W+3]=32;assert(!d.evaluate(frame,c).any); // single hot pixel ignored
 for(int y=3;y<6;y++)for(int x=5;x<8;x++)frame[y*W+x]=31;
 for(int y=17;y<20;y++)for(int x=21;x<24;x++)frame[y*W+x]=32;
 auto r=d.evaluate(frame,c);assert(r.any && r.blobs==2 && r.occupied[0] && r.occupied[3] && !r.occupied[1] && !r.occupied[2]);
 for(int i=0;i<1000;i++)assert(d.evaluate(frame,c).occupied[0]); // stationary presence not learned away
 c.zone[0].enabled=0;assert(!d.evaluate(frame,c).occupied[0]);
 assert(!((Zone{31,0,2,1,1,"Invalid"}).valid()));
 Hold hold;assert(!hold.update(true,0,300,4000));assert(hold.update(true,300,300,4000));assert(hold.update(false,500,300,4000));assert(!hold.update(false,4500,300,4000));
 std::puts("PASS: empty, isolated hot pixel, two blobs, local zones, stationary target, disabled zone, validation, hold.");
}
