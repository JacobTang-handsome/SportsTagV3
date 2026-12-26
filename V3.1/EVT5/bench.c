// Factory diagnostic only. S132 application address. No advertising, no Flash writes.
#include <stdint.h>
#include <stdbool.h>
#include <stddef.h>
#include "nrf.h"
extern uint32_t __StackTop,__data_start__,__data_end__,__etext,__bss_start__,__bss_end__;
typedef struct {
 uint32_t version,id0,id1,state,error,overflows,words,max_depth;
 int32_t fine;
 uint32_t imu,jedec;
 uint8_t raw[3000][7];
} Trace;
_Static_assert(sizeof(Trace)==21044,"trace layout");
volatile Trace trace;
static void stop(uint32_t code){trace.error=code;trace.state=code?3:2;for(;;)__NOP();}
static void panic(void){stop(1);}
void Reset_Handler(void);
__attribute__((section(".isr_vector"),used))
const uintptr_t table[64]={(uintptr_t)&__StackTop,(uintptr_t)Reset_Handler,[2 ... 63]=(uintptr_t)panic};
static void cs(int pin,int active){
 if(active) NRF_P0->OUTCLR=1u<<pin;else NRF_P0->OUTSET=1u<<pin;
}
static void bus(NRF_SPI_Type *s,int clk,int mo,int mi,int sel){
 cs(sel,0);NRF_P0->OUTCLR=1u<<clk;
 NRF_P0->DIRSET=(1u<<clk)|(1u<<mo)|(1u<<sel);
 NRF_P0->PIN_CNF[mi]=0;s->PSEL.SCK=clk;s->PSEL.MOSI=mo;s->PSEL.MISO=mi;
 s->FREQUENCY=SPI_FREQUENCY_FREQUENCY_M4;s->ENABLE=1;
}
static uint8_t tx(NRF_SPI_Type *s,int v){
 s->EVENTS_READY=0;s->TXD=v;
 for(unsigned n=0;!s->EVENTS_READY;n++)if(n>50000)stop(2);
 return s->RXD;
}
static uint8_t readn(int a,volatile uint8_t *p,int n){
 cs(17,1);tx(NRF_SPI0,a|128);uint8_t x;
 do{x=tx(NRF_SPI0,0);if(p)*p++=x;}while(--n);
 cs(17,0);return x;
}
static int rd(int a){return readn(a,NULL,1);}
static void wr(int a,int v){
 cs(17,1);tx(NRF_SPI0,a);tx(NRF_SPI0,v);cs(17,0);
 if(rd(a)!=v)stop(0x600+a);
}
void Reset_Handler(void){
 uint32_t *s=&__etext;
 for(uint32_t *p=&__data_start__;p<&__data_end__;) *p++=*s++;
 for(uint32_t *p=&__bss_start__;p<&__bss_end__;) *p++=0;
 SystemInit();
 trace.version=0x45563501;trace.state=1;
 trace.id0=NRF_FICR->DEVICEID[0];trace.id1=NRF_FICR->DEVICEID[1];
 bus(NRF_SPI0,15,14,13,17);bus(NRF_SPI1,28,27,26,25);
 for(volatile int i=0;i<400000;i++)__NOP();
 trace.imu=rd(15);
 cs(25,1);tx(NRF_SPI1,0x9f);
 for(int i=0;i<3;i++)trace.jedec=trace.jedec*256+tx(NRF_SPI1,0);
 cs(25,0);
 if(trace.imu!=0x73)stop(0x500);
 if(trace.jedec!=0xef4017)stop(0x504);
 wr(0x0a,0);wr(0x4e,0);wr(0x11,0);wr(0x10,0);
 wr(0x12,0x44);wr(0x15,5);wr(0x17,3);
 wr(0x50,rd(0x50)|0x40);trace.fine=(int8_t)rd(0x4f);
 wr(0x10,8);wr(0x11,8);wr(0x4e,0x9c);
 for(volatile int i=0;i<2000000;i++)__NOP();
 wr(9,0x88);wr(11,8);wr(10,0x46);
 unsigned idle=0;
 while(trace.words<3000){
  uint8_t st[2];readn(0x1b,st,2);
  unsigned depth=st[0]+256*(st[1]&1);
  if(depth>trace.max_depth)trace.max_depth=depth;
  if(st[1]&0x48){trace.overflows++;stop(0x505);}
  if(depth<16){if(++idle>200000)stop(0x506);continue;}
  idle=0;
  for(unsigned j=0;j<depth&&trace.words<3000;j++){
   readn(0x78,trace.raw[trace.words],7);trace.words++;
  }
 }
 if(rd(0x1c)&0x48){trace.overflows++;stop(0x505);}
 wr(10,0);wr(0x4e,0);wr(0x11,0);wr(0x10,0);stop(0);
}
