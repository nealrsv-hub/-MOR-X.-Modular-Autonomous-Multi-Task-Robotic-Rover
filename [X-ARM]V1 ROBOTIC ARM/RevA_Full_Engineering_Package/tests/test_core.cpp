#include "../firmware/mor_arm/arm_core.h"
#include <assert.h>
#include <stdio.h>
#include <string>
using namespace morarm;
static const char* send(Controller&c,const char*s,uint32_t t){char b[100];strncpy(b,s,99);b[99]=0;return c.command(b,t);}
int main(){
  Controller c;assert(!c.enabled);
  assert(strstr(send(c,"ARM",0),"ERR"));
  c.calibrated=true;send(c,"PING",0);send(c,"ROVER_STATIONARY 1",0);send(c,"CLEAR",0);
  assert(!strcmp(send(c,"ARM",0),"OK ARMED"));
  assert(strstr(send(c,"MOVE_JOINT 0 nan 1000",0),"ERR NUMBER"));
  assert(strstr(send(c,"MOVE_JOINT 9 10 1000",0),"ERR RANGE"));
  assert(strstr(send(c,"MOVE_JOINT 0 10 -100",0),"ERR RANGE"));
  assert(strstr(send(c,"MOVE_TO 999 0 100 0 1000",0),"ERR IK"));
  assert(strstr(send(c,"MOVE_JOINT 0 90 1000",0),"ERR"));
  assert(!strcmp(send(c,"MOVE_JOINT 0 10 1000",0),"OK MOVING"));
  c.tick(400,0);float frozen=c.q[0];send(c,"STOP",400);c.tick(600,0);assert(c.q[0]==frozen&&!c.moving);
  send(c,"CLEAR",600);send(c,"GRIP_CLOSE",600);c.tick(700,700);assert(!c.moving&&c.contact);
  send(c,"PING",700);send(c,"ROVER_STATIONARY 1",700);c.tick(1801,0);assert(c.fault&&!c.moving);
  send(c,"PING",1802);send(c,"ROVER_STATIONARY 1",1802);send(c,"CLEAR",1802);
  send(c,"TEACH_SAVE",1802);assert(c.taughtCount==1);send(c,"REPEAT",1802);c.tick(1803,0);assert(c.moving);
  send(c,"ROVER_STATIONARY 0",1804);assert(!c.moving&&c.fault);
  send(c,"DISABLE",1805);assert(!c.enabled);
  for(int s=25;s<=110;s+=17)for(int e=-120;e<=-15;e+=21){
    float q[5]={12.f,(float)s,(float)e,0,0},x[4],r[5]={0};fk(q,x);
    if(x[0]>1&&ik(x[0],x[1],x[2],x[3],r))for(int i=0;i<4;i++)assert(fabsf(q[i]-r[i])<.02f);
  }
  float horizontal[5]={0,5,0,0,0};assert(!screened(horizontal));
  Controller wrap;wrap.enabled=true;wrap.stationary=true;wrap.fault=0;wrap.lastBeat=UINT32_MAX-50;wrap.lastStationary=UINT32_MAX-50;
  wrap.tick(10,0);assert(!wrap.fault);wrap.tick(1100,0);assert(wrap.fault);
  puts("PASS native firmware: boot lock, parser, limits, IK, STOP, FSR, timeout, teach/repeat, rover interlock, wraparound, torque rejection");
}

