#include "../firmware/mor_arm/arm_core.h"
#include <iostream>
#include <string>
using namespace morarm;
static const char* send(Controller& c,const char* s,uint32_t t){char b[100];strncpy(b,s,99);b[99]=0;return c.command(b,t);}
int main(){
  Controller c;c.calibrated=true;uint32_t now=0;
  send(c,"PING",now);send(c,"ROVER_STATIONARY 1",now);send(c,"CLEAR",now);send(c,"ARM",now);
  std::string line;unsigned commands=0;
  while(std::getline(std::cin,line)){
    const char* reply=send(c,line.c_str(),now);
    std::cout<<now<<" ms | "<<line<<" | "<<reply<<"\n";
    if(strncmp(reply,"OK",2)!=0)return 1;
    unsigned ticks=0;
    while(c.moving){
      now+=10;if(now%250==0){send(c,"PING",now);send(c,"ROVER_STATIONARY 1",now);}
      c.tick(now,0);if(c.fault||++ticks>6000)return 2;
    }
    ++commands;
  }
  if(commands!=8)return 3;
  std::cout<<"PASS mock MOR-X: 8 stored sequence commands completed, heartbeat and stationary refreshed; no hardware or object physics\n";
}
