#include <Arduino.h>
#include <avr/interrupt.h>
#include <avr/wdt.h>
#include <util/atomic.h>
#include "arm_core.h"

// No external Servo library needed. Timer1 sequential pulses, 20ms frame.
// Ship locked. Set true ONLY after calibration, mechanical and power bench tests.
static constexpr bool CALIBRATION_VERIFIED=false;
static const uint8_t PINS[5]={3,5,6,9,10};
static const int16_t CENTER_US[5]={1500,1500,1500,1500,1200};
static const float CENTER_DEG[5]={0,65,-67.5,0,0};
static const float US_PER_DEG[5]={5.5556,5.5556,5.5556,5.5556,5.5556};
static const int8_t DIR[5]={1,1,1,1,1}; // Measure direction, not inferred from model.
volatile uint16_t pulseUs[5]={1500,1500,1500,1500,1200};
volatile bool pulsesEnabled=false;
morarm::Controller arm;
char line[96];uint8_t used=0;bool overflow=false;

ISR(TIMER1_COMPA_vect){
  static uint8_t phase=0;static uint16_t sum=0;
  // Timer ticks 0.5us; TCNT1 resets at compare (CTC).
  if(phase>0&&phase<=5)digitalWrite(PINS[phase-1],LOW);
  if(phase<5){
    uint16_t p=pulseUs[phase];if(pulsesEnabled)digitalWrite(PINS[phase],HIGH);
    OCR1A=p*2-1;sum+=p;phase++;
  }else{OCR1A=(20000-sum)*2-1;sum=0;phase=0;}
}
void setup(){
  wdt_disable();Serial.begin(115200);
  for(uint8_t p:PINS){pinMode(p,OUTPUT);digitalWrite(p,LOW);}
  pinMode(2,INPUT_PULLUP); // NC auxiliary cutoff contact to GND; open = fault.
  arm.calibrated=CALIBRATION_VERIFIED;
  ATOMIC_BLOCK(ATOMIC_RESTORESTATE){TCCR1A=0;TCCR1B=_BV(WGM12)|_BV(CS11);TCNT1=0;OCR1A=39999;TIMSK1=_BV(OCIE1A);}
  wdt_enable(WDTO_250MS);Serial.println(F("BOOT MOR_ARM REV_A LOCKED"));
}
void printStatus(){
  Serial.print(F("STATE enabled="));Serial.print(arm.enabled);
  Serial.print(F(" moving="));Serial.print(arm.moving);Serial.print(F(" contact="));Serial.print(arm.contact);
  Serial.print(F(" fault="));Serial.print(arm.fault?arm.fault:"NONE");Serial.print(F(" q_est="));
  for(int i=0;i<5;i++){Serial.print(arm.q[i],2);Serial.print(' ');}float xyz[4];morarm::fk(arm.q,xyz);
  Serial.print(F(" xyz_est="));for(int i=0;i<4;i++){Serial.print(xyz[i],2);Serial.print(' ');}Serial.println();
}
void loop(){
  uint32_t now=millis();
  if(digitalRead(2)==HIGH)arm.disable("CUTOFF_OPEN");
  // Bounded parser work allows sensor/watchdog processing during input flood.
  for(uint8_t n=0;n<32&&Serial.available();n++){
    char c=Serial.read();
    if(c=='\n'){
      if(overflow){Serial.println(F("ERR LINE_TOO_LONG"));arm.stop("RX_OVERFLOW");}
      else {line[used]=0;const char *reply=arm.command(line,now);Serial.println(reply);if(!strcmp(reply,"OK STATUS"))printStatus();}
      used=0;overflow=false;
    }else if(c!='\r'){
      if(used<sizeof(line)-1&&!overflow)line[used++]=c;else overflow=true;
    }
  }
  arm.tick(now,analogRead(A0));
  uint16_t next[5];bool range=true;
  for(int i=0;i<5;i++){
    float p=CENTER_US[i]+DIR[i]*(arm.q[i]-CENTER_DEG[i])*US_PER_DEG[i];
    if(p<900||p>2100)range=false;next[i]=(uint16_t)constrain(p,900,2100);
  }
  if(!range)arm.disable("PULSE_RANGE");
  ATOMIC_BLOCK(ATOMIC_RESTORESTATE){for(int i=0;i<5;i++)pulseUs[i]=next[i];pulsesEnabled=arm.enabled;}
  wdt_reset();
}

