// Exercise the exact FIFO grouper, bank switch and cooperative writer on simulated NOR.
#include <assert.h>
#include <stdlib.h>
#include <stdio.h>
#include "capture.h"
static uint8_t flash[SLOT*MAXSLOTS];
static void check(unsigned code){assert(!code);}
static void fetch(int a,void *p,int n){memcpy(p,flash+a,n);}
static void program(int a,const void *p,int n){
 assert(n>0 && a/256==(a+n-1)/256);
 for(int i=0;i<n;i++){assert(flash[a+i]==255);flash[a+i]=((const uint8_t*)p)[i];}
}
#include "storage.h"
static uint32_t tick=UINT32_MAX-900;
static unsigned cnt;
static void frame(int speed,int axis){
 uint8_t tags[]={4,29,2,1};
 for(int i=0;i<4;i++){
  uint8_t p[7]={(tags[i]<<3)|(cnt<<1)};
  int16_t low[3]={0};low[axis]=2049;
  int16_t g[3]={speed,0,0};
  if(i==0)memcpy(p+1,&tick,4);
  if(i==2)memcpy(p+1,low,6);
  if(i==3)memcpy(p+1,g,6);
  fifo_word(p);
 }
 tick+=96;cnt=(cnt+1)&3;
}
static void write_all(void){
 for(int i=0;i<160&&cap.writing;i++)writer_step();
 assert(!cap.writing);
}
int main(int argc,char **argv){
 assert(argc==2);
 memset(flash,255,sizeof flash);id0=123;id1=456;fine=-2;scan();
 for(unsigned i=0;i<3;i++){
  start_capture(true);
  for(unsigned k=0;k<720;k++)frame(0,(i+2)%3);
  assert(cap.writing&&!cap.active);write_all();
 }
 start_capture(false);
 for(int j=0;j<100;j++){
  for(int k=0;k<900;k++){
   frame(k==371?4000:0,2);
   if(k%2==0)writer_step();
  }
  assert(cap.writing&&frozen(191)->raw[0]==4000&&frozen(0)->raw[0]==0);
 }
 halt_capture();write_all();assert(next==103&&!cap.d.backlog);
 FILE *file=fopen(argv[1],"wb");assert(file);
 for(unsigned i=0;i<next;i++){
  uint32_t crc;assert(available(i,&crc));
  fwrite(&crc,4,1,file);
  for(int j=0;j<PACKETS;j++){uint8_t p[20];packet(i,j,p);fwrite(p,20,1,file);}
 }
 fclose(file);
 start_capture(false);frame(0,2);tick+=96;cnt=(cnt+1)&3;frame(0,2);
 assert(cap.d.gap==1&&cap.d.miss==1&&cap.seen==1);
 uint8_t p[7]={8};fifo_word(p);fifo_word(p);assert(cap.d.broken==1&&!cap.seen);
 p[0]=0;fifo_word(p);assert(cap.d.badTag==1);
 frame(0,2);assert(!depth_ok(256,0x48)&&cap.d.overrun==1&&!cap.seen);
 for(int j=0;j<2;j++)for(int k=0;k<720;k++)frame(k==191?4000:0,0);
 assert(cap.d.backlog==1&&cap.writing);
 for(int i=0;i<150;i++)writer_step(); // CRC written, no valid word
 assert(cap.writing&&flash[103*SLOT+84]==255);
 memset(&cap,0,sizeof cap);scan();assert(next==104);
 uint32_t crc;assert(!available(103,&crc)&&available(102,&crc));
 puts("PASS 3 static + 100 overlapping capture/write cycles, wrap, missing/duplicate/unknown, overflow, backlog, interrupted commit");
}
