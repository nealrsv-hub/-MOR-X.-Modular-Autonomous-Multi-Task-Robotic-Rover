#pragma once
#include <math.h>
#include <stdint.h>
#include <stdlib.h>
#include <string.h>

// Portable control state machine shared by AVR firmware and native tests.
// Estimates only: PWM hobby servos do not provide joint feedback.
namespace morarm {
static const float LO[5]={-80,5,-135,-85,0};
static const float HI[5]={80,125,0,85,70};
static const float HOME[5]={0,75,-85,10,0};
static const float STOW[5]={0,110,-130,20,0};
static const float PI_F=3.14159265358979323846f;
inline float rad(float a){return a*PI_F/180.f;}
inline float deg(float a){return a*180.f/PI_F;}
inline bool valid(const float *q){
  for(int i=0;i<5;i++)if(!isfinite(q[i])||q[i]<LO[i]||q[i]>HI[i])return false;
  return true;
}
inline void fk(const float *q,float *out){
  float a=rad(q[1]),b=rad(q[1]+q[2]),c=rad(q[1]+q[2]+q[3]);
  float r=95*cosf(a)+80*cosf(b)+50*cosf(c);
  out[0]=r*cosf(rad(q[0]));out[1]=r*sinf(rad(q[0]));
  out[2]=85+95*sinf(a)+80*sinf(b)+50*sinf(c);out[3]=q[1]+q[2]+q[3];
}
inline bool ik(float x,float y,float z,float pitch,float *q){
  if(!isfinite(x)||!isfinite(y)||!isfinite(z)||!isfinite(pitch))return false;
  float r=hypotf(x,y);if(r<.001f)return false;
  float a=r-50*cosf(rad(pitch)),b=z-85-50*sinf(rad(pitch));
  float c=(a*a+b*b-95*95-80*80)/(2*95*80);
  if(c< -1.00001f||c>1.00001f)return false;
  c=fmaxf(-1,fminf(1,c));float e=-acosf(c),s=atan2f(b,a)-atan2f(80*sinf(e),95+80*cosf(e));
  q[0]=deg(atan2f(y,x));q[1]=deg(s);q[2]=deg(e);q[3]=pitch-deg(s+e);
  if(!valid(q))return false;
  float out[4];fk(q,out);return fabsf(out[0]-x)<.05f&&fabsf(out[1]-y)<.05f&&fabsf(out[2]-z)<.05f;
}
inline bool screened(const float *q){
  if(!valid(q))return false;
  float s=rad(q[1]),e=rad(q[1]+q[2]),w=rad(q[1]+q[2]+q[3]);
  float z1=85+95*sinf(s);
  float z2=z1+80*sinf(e);
  float z3=z2+50*sinf(w);
  if(z1<30||z2<30||z3<30)return false;
  // Conservative 50g payload assumed even when gripper empty. No spring credit.
  float shoulder=9.80665f*(.060f*.075f*cosf(s)+.055f*.095f*cosf(s)
    +.032f*(.095f*cosf(s)+.060f*cosf(e))+.014f*(.095f*cosf(s)+.080f*cosf(e))
    +.040f*(.095f*cosf(s)+.080f*cosf(e)+.035f*cosf(w))
    +.050f*(.095f*cosf(s)+.080f*cosf(e)+.050f*cosf(w)));
  float elbow=9.80665f*(.032f*.060f*cosf(e)+.014f*.08f*cosf(e)
    +.040f*(.08f*cosf(e)+.035f*cosf(w))+.050f*(.08f*cosf(e)+.05f*cosf(w)));
  float wrist=9.80665f*(.040f*.035f+.050f*.05f)*cosf(w);
  return fabsf(shoulder)*1.3f<=.2765f&&fabsf(elbow)*1.3f<=.2765f&&fabsf(wrist)*1.3f<=.0529f;
}

struct Controller {
  float q[5],start[5],target[5],taught[8][5];
  uint32_t began=0,duration=1,lastBeat=0,lastStationary=0;
  uint8_t taughtCount=0,repeatIndex=0;
  bool enabled=false,moving=false,contact=false,closing=false,repeating=false;
  bool calibrated=false,stationary=false;
  const char *fault="BOOT_LOCK";
  Controller(){memcpy(q,HOME,sizeof(q));memcpy(start,q,sizeof(q));memcpy(target,q,sizeof(q));}
  void stop(const char *reason){moving=false;closing=false;repeating=false;memcpy(target,q,sizeof(q));fault=reason;}
  void disable(const char *reason){stop(reason);enabled=false;}
  bool pathSafe(const float *end){
    if(!valid(end))return false;
    for(int n=0;n<=60;n++){
      float v[5];for(int i=0;i<5;i++)v[i]=q[i]+(end[i]-q[i])*n/60.f;
      if(!screened(v))return false;
    }return true;
  }
  bool move(const float *end,uint32_t ms,uint32_t now){
    if(!enabled||!calibrated||!stationary||fault||moving||!pathSafe(end)||ms<100||ms>60000)return false;
    float d=0;for(int i=0;i<5;i++)d=fmaxf(d,fabsf(end[i]-q[i]));
    duration=(uint32_t)ceilf(fmaxf((float)ms,fmaxf(1500*d/20,1000*sqrtf(6*d/40))));
    memcpy(start,q,sizeof(q));memcpy(target,end,sizeof(q));began=now;moving=true;return true;
  }
  void tick(uint32_t now,int fsr){
    if(enabled&&(uint32_t)(now-lastBeat)>1000){stop("LINK_TIMEOUT");}
    if(enabled&&stationary&&(uint32_t)(now-lastStationary)>1000){stationary=false;stop("ROVER_TIMEOUT");}
    contact=fsr>=600;
    if(closing&&contact){moving=false;closing=false;memcpy(target,q,sizeof(q));}
    if(moving){
      float u=fminf(1,(uint32_t)(now-began)/(float)duration);float blend=u*u*(3-2*u);
      for(int i=0;i<5;i++)q[i]=start[i]+blend*(target[i]-start[i]);
      if(u>=1){moving=false;closing=false;}
    }
    if(repeating&&!moving&&!fault){
      if(repeatIndex>=taughtCount)repeating=false;
      else if(!move(taught[repeatIndex++],1500,now)){stop("REPEAT_PATH");}
    }
  }
  const char *command(char *line,uint32_t now){
    char *tok[8];int count=0;char *save=0;
    for(char *p=strtok_r(line," \t\r\n",&save);p;p=strtok_r(0," \t\r\n",&save)){
      if(count==8)return "ERR ARITY";
      tok[count++]=p;
    }
    if(!count)return "ERR EMPTY";
    float v[7]={0};
    for(int i=1;i<count;i++){char *end;v[i-1]=(float)strtod(tok[i],&end);if(*end||!isfinite(v[i-1]))return "ERR NUMBER";}
    if(!strcmp(tok[0],"PING")&&count==1){lastBeat=now;return "OK PONG";}
    if(!strcmp(tok[0],"STATUS")&&count==1)return "OK STATUS";
    if(!strcmp(tok[0],"STOP")&&count==1){stop("STOPPED");return "OK HOLD";}
    if(!strcmp(tok[0],"DISABLE")&&count==1){disable("DISABLED");return "OK DISABLED";}
    if(!strcmp(tok[0],"ROVER_STATIONARY")&&count==2&&(v[0]==0||v[0]==1)){
      stationary=v[0]==1;lastStationary=now;if(!stationary)stop("ROVER_MOVING");return "OK ROVER";
    }
    if(!strcmp(tok[0],"CLEAR")&&count==1){
      if(!stationary||(uint32_t)(now-lastBeat)>1000)return "ERR INTERLOCK";
      fault=0;return "OK CLEAR";
    }
    if(!strcmp(tok[0],"ARM")&&count==1){
      if(!calibrated||!stationary||fault||(uint32_t)(now-lastBeat)>1000)return "ERR INTERLOCK";
      enabled=true;return "OK ARMED";
    }
    if(!strcmp(tok[0],"TEACH_CLEAR")&&count==1){taughtCount=0;repeating=false;return "OK TEACH_CLEAR";}
    if(!strcmp(tok[0],"TEACH_SAVE")&&count==1){
      if(!enabled||moving||fault||taughtCount==8)return "ERR TEACH";
      memcpy(taught[taughtCount++],q,sizeof(q));return "OK SAVED";
    }
    if(!strcmp(tok[0],"REPEAT")&&count==1){
      if(!enabled||moving||fault||!taughtCount)return "ERR REPEAT";
      repeating=true;repeatIndex=0;return "OK REPEAT";
    }
    float dest[5];memcpy(dest,q,sizeof(q));uint32_t ms=1500;bool recognized=false;
    if(!strcmp(tok[0],"HOME")&&count==1){memcpy(dest,HOME,sizeof(q));recognized=true;}
    if(!strcmp(tok[0],"STOW")&&count==1){memcpy(dest,STOW,sizeof(q));recognized=true;}
    if(!strcmp(tok[0],"MOVE_JOINT")&&count==4){
      if(v[0]<0||v[0]>4||v[0]!=floorf(v[0])||v[2]<100||v[2]>60000)return "ERR RANGE";
      dest[(int)v[0]]=v[1];ms=(uint32_t)v[2];recognized=true;
    }
    if(!strcmp(tok[0],"MOVE_TO")&&count==6){
      if(v[4]<100||v[4]>60000||!ik(v[0],v[1],v[2],v[3],dest))return "ERR IK";
      ms=(uint32_t)v[4];recognized=true;
    }
    if((!strcmp(tok[0],"GRIP_OPEN")||!strcmp(tok[0],"PLACE"))&&count==1){dest[4]=0;recognized=true;}
    bool close=(!strcmp(tok[0],"GRIP_CLOSE")||!strcmp(tok[0],"PICK"))&&count==1;
    if(close){dest[4]=70;recognized=true;}
    if(!recognized)return "ERR COMMAND_OR_ARITY";
    if(repeating)return "ERR REPEATING";
    if(!move(dest,ms,now))return "ERR BUSY_INTERLOCK_OR_PATH";
    closing=close;return "OK MOVING";
  }
};
}
