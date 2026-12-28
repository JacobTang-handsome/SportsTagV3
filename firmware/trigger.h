#ifndef SPORTTAG_TRIGGER_H
#define SPORTTAG_TRIGGER_H
#include <stdbool.h>
#include <stdint.h>
// Strict threshold on raw gyro magnitude, in counts. All axes share a scale.
// Each individual square fits int32_t, the sum of three requires uint32_t.
static inline bool motion_trigger(const int16_t gyro[3]){
 uint32_t norm2=0;
 for(unsigned i=0;i<3;i++){
  int32_t v=gyro[i];
  norm2+=(uint32_t)(v*v);
 }
 return norm2>3500u*3500u;
}
#endif
