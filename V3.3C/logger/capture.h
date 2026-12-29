// Single-owner cooperative capture. Only the main loop accesses these objects.
#pragma once
#include <stdbool.h>
#include <stdint.h>
#include <string.h>
#include "../../firmware/trigger.h"
enum {FRAMES=720, PRE=192, SLOT=20480, MAXSLOTS=409, MAGIC=0x43334753, VERSION=0x330c0001};
typedef struct {uint32_t tick; uint8_t cnt,limits; int16_t raw[9];} Frame;
typedef struct {
 uint32_t magic,version,id0,id1,slot;
 int32_t fine;
 uint32_t frames,manual,triggerIndex,overrun,badTag,broken,gap,missEstimate,backlog,peak,partial,clipped;
} Header;
_Static_assert(sizeof(Frame)==24 && sizeof(Header)==72,"wire format");
enum {BYTES=FRAMES*24, PACKETS=(72+BYTES)/18};
typedef struct {uint32_t overrun,badTag,broken,gap,miss,backlog,peak,partial;} Counters;
typedef struct {
 Frame bank[2][FRAMES],word;
 Counters d;
 uint32_t last;
 unsigned head,seen,post,bankId,start,mask;
 bool active,manual,writing,synced;
 uint8_t prev;
 Header saved;
} Capture;
static Capture cap;
static uint32_t id0,id1,next;
static int32_t fine;
static void invalidate(void){
 if(cap.post||cap.manual)cap.d.partial++;
 cap.mask=cap.seen=cap.post=0;
 cap.synced=false;
}
static void start_capture(bool manual){
 invalidate();
 cap.manual=manual;cap.active=true;
}
static void halt_capture(void){
 invalidate();cap.manual=cap.active=false;
}
static const Frame *frozen(unsigned i){
 return &cap.bank[cap.bankId^1][(cap.start+i)%FRAMES];
}
static void freeze_bank(void){
 if(cap.writing||next>=MAXSLOTS){
  cap.d.backlog++;cap.seen=0;
  if(next>=MAXSLOTS)cap.active=false;
  return;
 }
 cap.start=cap.head;cap.head=cap.seen=0;
 cap.bankId^=1;cap.writing=true;
 Counters d=cap.d;
 cap.saved=(Header){MAGIC,VERSION,id0,id1,next,fine,FRAMES,cap.manual,cap.manual?UINT32_MAX:PRE-1,
  d.overrun,d.badTag,d.broken,d.gap,d.miss,d.backlog,d.peak,d.partial,0};
 if(cap.manual)cap.active=cap.manual=false;
}
static void push_frame(Frame f){
 for(unsigned i=0;i<9;i++){
  int x=f.raw[i],threshold=i<3?28000:i<6?32131:30105;
  if(x>=threshold||x<=-threshold)f.limits|=1u<<(i/3);
 }
 cap.bank[cap.bankId][cap.head]=f;
 cap.head=(cap.head+1)%FRAMES;
 if(cap.seen<FRAMES)cap.seen++;
 if(cap.manual){if(cap.seen==FRAMES)freeze_bank();return;}
 if(cap.post){if(--cap.post==0)freeze_bank();return;}
 if(cap.seen>=PRE&&motion_trigger(f.raw))cap.post=FRAMES-PRE;
}
static void fifo_word(const uint8_t p[7]){
 if(!cap.active)return;
 unsigned kind=p[0]>>3,c=(p[0]>>1)&3;
 unsigned bit=kind==1?1:kind==2?2:kind==29?4:kind==4?8:0;
 if(!bit){cap.d.badTag++;invalidate();return;}
 if(cap.mask&&(c!=cap.word.cnt||(cap.mask&bit))){
  cap.d.broken++;invalidate();
  // Do not salvage a duplicate within one slot.
  if(c==cap.word.cnt)return;
 }
 if(!cap.mask)cap.word=(Frame){.cnt=c};
 if(bit==8)memcpy(&cap.word.tick,p+1,4);
 else memcpy(&cap.word.raw[bit==1?0:bit==2?3:6],p+1,6);
 cap.mask|=bit;
 if(cap.mask!=15)return;
 cap.mask=0;
 uint32_t dt=cap.word.tick-cap.last;
 if(cap.synced&&(c!=((cap.prev+1)&3)||dt<94||dt>98)){
  cap.d.gap++;
  if(dt>144&&dt<0x80000000u)cap.d.miss+=(dt+48)/96-1;
  invalidate();
 }
 cap.prev=c;cap.last=cap.word.tick;cap.synced=true;push_frame(cap.word);
}
static bool depth_ok(unsigned depth,uint8_t status){
 if(depth>cap.d.peak)cap.d.peak=depth;
 if(status&0x48){cap.d.overrun++;invalidate();return false;}
 return true;
}
