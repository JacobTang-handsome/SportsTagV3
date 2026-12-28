// cc -std=c11 -Wall -Wextra -Werror test_trigger.c -lm -o /tmp/test_trigger && /tmp/test_trigger
#include <assert.h>
#include <stdlib.h>
#include <math.h>
#include <stdio.h>
#include "trigger.h"
int main(void){
 assert(!motion_trigger((int16_t[]){0,0,0}));
 assert(!motion_trigger((int16_t[]){-3500,0,0}));
 assert(!motion_trigger((int16_t[]){2100,2800,0}));
 assert(motion_trigger((int16_t[]){2100,2800,-1}));
 assert(motion_trigger((int16_t[]){INT16_MIN,INT16_MIN,INT16_MIN}));
 int legacy_miss=0;
 for(int i=0;i<360;i++){
  double a=i*acos(-1.0)/180;
  int16_t fast[]={lround(4000*cos(a)),lround(4000*sin(a)),0};
  int16_t slow[]={lround(3400*cos(a)),lround(3400*sin(a)),0};
  assert(motion_trigger(fast));
  assert(!motion_trigger(slow));
  legacy_miss+=abs(fast[0])<=3500 && abs(fast[1])<=3500;
 }
 assert(legacy_miss>0);
 printf("360 orientations, old misses %d/360 at 4000 counts, new misses 0, false triggers at 3400 counts 0\n",legacy_miss);
}
