// V3.3C, nRF52832 xxAA with Nordic S132 v6.1.1. Bench access only.
#include <stdint.h>
#include <stdbool.h>
#include <string.h>
#include "capture.h"
#include "nrf.h"
#include "nrf_sdm.h"
#include "ble.h"
extern uint32_t __StackTop,__data_start__,__data_end__,__etext,__bss_start__,__bss_end__;
volatile uint32_t failure;
static void panic(void){for(;;)__NOP();}
static void check(uint32_t rc){if(rc){failure=rc;panic();}}
static void fault(uint32_t id,uint32_t pc,uint32_t info){(void)pc;(void)info;check(id);panic();}
void Reset_Handler(void);
__attribute__((section(".isr_vector"),used))
const uintptr_t table[64]={(uintptr_t)&__StackTop,(uintptr_t)Reset_Handler,[2 ... 63]=(uintptr_t)panic};
static void out(int pin,bool high){
 if(high)NRF_P0->OUTSET=1u<<pin;else NRF_P0->OUTCLR=1u<<pin;
}
static void bus(NRF_SPI_Type *s,int clk,int mo,int mi,int cs){
 out(cs,true);out(clk,false);
 NRF_P0->DIRSET=(1u<<cs)|(1u<<clk)|(1u<<mo);
 NRF_P0->PIN_CNF[mi]=0;
 s->PSEL.SCK=clk;s->PSEL.MOSI=mo;s->PSEL.MISO=mi;
 s->FREQUENCY=SPI_FREQUENCY_FREQUENCY_M4;s->ENABLE=1;
}
static uint8_t tx(NRF_SPI_Type *s,uint8_t v){
 s->EVENTS_READY=0;s->TXD=v;
 for(int i=0;!s->EVENTS_READY;i++)if(i>50000)check(0x501);
 return s->RXD;
}
static uint8_t reg(int a,int val,uint8_t *p,int len){
 out(17,false);tx(NRF_SPI0,a|(val<0?128:0));
 uint8_t r=0;
 do{r=tx(NRF_SPI0,val<0?0:val);if(p)*p++=r;}while(--len);
 out(17,true);return r;
}
static uint8_t rd(int a){return reg(a,-1,NULL,1);}
static void wr(int a,int v){reg(a,v,NULL,1);if(rd(a)!=v)check(0x600+a);}
static uint8_t f(uint8_t x){return tx(NRF_SPI1,x);}
static void cmd(int op,int a){
 out(25,false);f(op);
 if(a>=0){f(a>>16);f(a>>8);f(a);}
}
static void done(void){out(25,true);}
static void fetch(int a,void *ptr,int n){
 uint8_t *p=ptr;cmd(3,a);while(n--)*p++=f(0);done();
}
static void program(int a,const void *ptr,int n){
 const uint8_t *p=ptr;
 while(n){
  int len=256-(a&255);if(len>n)len=n;
  cmd(6,-1);done();cmd(2,a);
  for(int i=0;i<len;i++)f(p[i]);
  done();
  for(int i=0;;i++){
   cmd(5,-1);int busy=f(0)&1;done();
   if(!busy)break;
   if(i>20000)check(0x502);
  }
  cmd(3,a);for(int i=0;i<len;i++)if(f(0)!=p[i])check(0x503);
  done();p+=len;a+=len;n-=len;
 }
}
#include "storage.h"
static uint16_t conn=BLE_CONN_HANDLE_INVALID,send_i=PACKETS,slot;
static bool subscribed;
static uint8_t adv=BLE_GAP_ADV_SET_HANDLE_NOT_SET;
static ble_gatts_char_handles_t ch;
static void drain(void){
 if(!cap.active)return;
 uint8_t st[2],p[7];
 reg(0x1b,-1,st,2);
 unsigned n=st[0]+256*(st[1]&1);
 if(!depth_ok(n,st[1])){wr(10,0);wr(10,0x46);return;}
 // Never wait for a watermark. Poll the FIFO, not individual sensor data registers.
 while(n--&&cap.active){reg(0x78,-1,p,7);fifo_word(p);}
}
static void radio(void){
 nrf_clock_lf_cfg_t lf={.source=NRF_CLOCK_LF_SRC_RC,.rc_ctiv=16,.rc_temp_ctiv=2,.accuracy=NRF_CLOCK_LF_ACCURACY_500_PPM};
 check(sd_softdevice_enable(&lf,fault));
 uint32_t ram=0x20003600;check(sd_ble_enable(&ram));
 ble_uuid128_t base={{0xcf,0x41,0x8e,0xab,0x33,0xdb,0xa1,0xb2,0x26,0x47,0x21,0x62,0,0,0x53,0x54}};
 ble_uuid_t id={.uuid=0x3000};check(sd_ble_uuid_vs_add(&base,&id.type));
 uint16_t service;check(sd_ble_gatts_service_add(BLE_GATTS_SRVC_TYPE_PRIMARY,&id,&service));id.uuid++;
 ble_gatts_attr_md_t md={0},cc={0};
 BLE_GAP_CONN_SEC_MODE_SET_OPEN(&md.write_perm);
 BLE_GAP_CONN_SEC_MODE_SET_OPEN(&cc.read_perm);BLE_GAP_CONN_SEC_MODE_SET_OPEN(&cc.write_perm);
 md.vloc=cc.vloc=BLE_GATTS_VLOC_STACK;md.vlen=1;
 ble_gatts_char_md_t meta={0};meta.char_props.write=meta.char_props.notify=1;meta.p_cccd_md=&cc;
 ble_gatts_attr_t attr={.p_uuid=&id,.p_attr_md=&md,.max_len=20};
 check(sd_ble_gatts_characteristic_add(service,&meta,&attr,&ch));
 static uint8_t packet[]={2,1,6,10,9,'S','p','o','r','t','T','a','g','C'};
 ble_gap_adv_data_t ad={.adv_data={.p_data=packet,.len=sizeof packet}};
 ble_gap_adv_params_t params={0};
 params.properties.type=BLE_GAP_ADV_TYPE_CONNECTABLE_SCANNABLE_UNDIRECTED;
 params.primary_phy=BLE_GAP_PHY_1MBPS;params.interval=160;
 check(sd_ble_gap_adv_set_configure(&adv,&ad,&params));check(sd_ble_gap_adv_start(adv,BLE_CONN_CFG_TAG_DEFAULT));
}
static bool notify(void *p,uint16_t n){
 ble_gatts_hvx_params_t h={.handle=ch.value_handle,.type=BLE_GATT_HVX_NOTIFICATION,.p_len=&n,.p_data=p};
 return sd_ble_gatts_hvx(conn,&h)==0;
}
static void events(void){
 static uint32_t buffer[128];uint16_t size=sizeof buffer;
 ble_evt_t *e=(void*)buffer;
 if(sd_ble_evt_get((void*)buffer,&size)==0){
  switch(e->header.evt_id){
   case BLE_GAP_EVT_CONNECTED:conn=e->evt.gap_evt.conn_handle;check(sd_ble_gatts_sys_attr_set(conn,NULL,0,0));break;
   case BLE_GAP_EVT_DISCONNECTED:subscribed=false;send_i=PACKETS;conn=BLE_CONN_HANDLE_INVALID;check(sd_ble_gap_adv_start(adv,BLE_CONN_CFG_TAG_DEFAULT));break;
   case BLE_GATTS_EVT_EXCHANGE_MTU_REQUEST:check(sd_ble_gatts_exchange_mtu_reply(conn,23));break;
   case BLE_GATTS_EVT_WRITE:{
    ble_gatts_evt_write_t *w=&e->evt.gatts_evt.params.write;
    if(w->handle==ch.cccd_handle&&w->len==2)subscribed=w->data[0]&1;
    if(w->handle!=ch.value_handle||!w->len||!subscribed)break;
    uint8_t op=w->data[0];send_i=PACKETS;
    if((op=='A'||op=='C')&&!cap.active&&!cap.writing&&next<MAXSLOTS){
     wr(10,0);start_capture(op=='C');wr(10,0x46);
    }
    if(op=='S'){halt_capture();wr(10,0);}
    uint32_t reply[]={0xffffffff,next,cap.active|(cap.writing<<1)|(cap.manual<<2),0,0};
    if(op=='D'){
     reply[1]=cap.d.overrun;reply[2]=cap.d.badTag;reply[3]=cap.d.broken;reply[4]=cap.d.gap;
    }else if(op=='E'){
     reply[1]=cap.d.miss;reply[2]=cap.d.backlog;reply[3]=cap.d.peak;reply[4]=cap.d.partial;
    }else if(op=='R'&&w->len==3){
     slot=w->data[1]+256*w->data[2];
     if(available(slot,&reply[3])){reply[4]=PACKETS;send_i=0;}
    }
    if(!notify(reply,sizeof reply))send_i=PACKETS;
    break;
   }
  }
 }
 if(subscribed&&send_i<PACKETS){
  uint8_t p[20];packet(slot,send_i,p);
  if(notify(p,20))send_i++;
 }
}
void Reset_Handler(void){
 uint32_t *s=&__etext;
 for(uint32_t *p=&__data_start__;p<&__data_end__;) *p++=*s++;
 for(uint32_t *p=&__bss_start__;p<&__bss_end__;) *p++=0;
 SystemInit();
 out(4,false);NRF_P0->DIRSET=1u<<4; // CHG_EN stays off. Never pulse to test TS.
 id0=NRF_FICR->DEVICEID[0];id1=NRF_FICR->DEVICEID[1];
 bus(NRF_SPI0,15,14,13,17);bus(NRF_SPI1,28,27,26,25);
 for(volatile int i=0;i<200000;i++)__NOP();
 if(rd(15)!=0x73)check(0x500);
 wr(10,0);wr(0x4e,0);wr(0x10,0);wr(0x11,0);
 wr(0x12,0x44);wr(0x15,5);wr(0x17,3);
 wr(0x50,rd(0x50)|0x40);fine=(int8_t)rd(0x4f);
 wr(0x10,8);wr(0x11,8);wr(0x4e,0x9c);
 wr(9,0x88);wr(11,8);
 cmd(0x9f,-1);if(f(0)!=0xef||f(0)!=0x40||f(0)!=0x17)check(0x504);done();
 scan();radio();
 for(;;){drain();events();drain();writer_step();}
}
