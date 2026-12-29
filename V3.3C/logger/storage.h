// Requires fetch(), program(), check(). Only use factory-erased NOR.
#pragma once
#include "capture.h"
enum {PAYLOAD=256, FOOT=80};
static uint32_t crc_step(uint32_t c,const void *ptr,unsigned n){
 const uint8_t *p=ptr;
 while(n--){c^=*p++;for(int j=0;j<8;j++)c=(c>>1)^((c&1)?0xedb88320:0);}
 return c;
}
static void scan(void){
 uint32_t mark;
 for(next=0;next<MAXSLOTS;next++){
  fetch(SLOT*next,&mark,4);
  if(mark==UINT32_MAX)break;
  if(mark!=MAGIC)check(0x509); // foreign format or torn magic, no more writes
 }
}
static bool available(unsigned slot,uint32_t *crc){
 if(cap.active||cap.writing||slot>=next)return false;
 Header h; uint32_t foot[2];
 fetch(slot*SLOT,&h,sizeof h);fetch(slot*SLOT+FOOT,foot,8);
 if(h.magic!=MAGIC||h.version!=VERSION||h.slot!=slot||foot[1]!=0)return false;
 *crc=foot[0];return true;
}
static void packet(unsigned slot,unsigned i,uint8_t p[20]){
 p[0]=i;p[1]=i>>8;
 fetch(slot*SLOT+(i<4?18*i:PAYLOAD+18*(i-4)),p+2,18);
}
// One verified page at most per call. Preflight also rejects stale data beyond an empty header.
static void writer_step(void){
 static unsigned phase,off;
 static uint32_t sum;
 static uint8_t buf[256];
 if(!cap.writing)return;
 unsigned base=next*SLOT;
 switch(phase){
 case 0:
  fetch(base+off,buf,256);
  for(unsigned i=0;i<256;i++)if(buf[i]!=255)check(0x50a);
  if((off+=256)==SLOT){off=0;phase++;}
  break;
 case 1:
  for(unsigned i=0;i<FRAMES;i++)cap.saved.clipped+=frozen(i)->limits!=0;
  program(base,&cap.saved,sizeof(Header));
  sum=crc_step(~0u,&cap.saved,sizeof(Header));phase++;break;
 case 2:{
  unsigned n=BYTES-off;if(n>256)n=256;
  unsigned pos=(cap.start*sizeof(Frame)+off)%BYTES;
  const uint8_t *src=(const uint8_t*)cap.bank[cap.bankId^1];
  unsigned first=BYTES-pos;if(first>n)first=n;
  memcpy(buf,src+pos,first);memcpy(buf+first,src,n-first);
  program(base+PAYLOAD+off,buf,n);sum=crc_step(sum,buf,n);
  if((off+=n)==BYTES){off=0;phase++;}
  break;
 }
 case 3:sum=~sum;program(base+FOOT,&sum,4);phase++;break;
 default:{
  uint32_t valid=0;program(base+FOOT+4,&valid,4);
  next++;phase=0;cap.writing=false;
  if(next>=MAXSLOTS)halt_capture();
 }
 }
}
