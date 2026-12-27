// PC 上で Arduino の端子出力と消灯時間を検査する。実機には書き込まない。
#include <assert.h>
#include <stdio.h>
enum { LOW=0,HIGH=1,OUTPUT=2 };
unsigned pins[40], active, us, lastOff, mask, decimal, expected, strobes, digitsSeen, dotsSeen;
void pinMode(int, int) {}
void delayMicroseconds(unsigned t) {us+=t;}
void digitalWrite(int p, int v);
#include "ND712Mk01/ND712.h"
void digitalWrite(int p, int v) {
  assert(v==0 || v==1);
  pins[p]=v;
  const int a[7]={5,17,16,4,14,12,13};
  for(int i=0;i<7;++i) if(a[i]==p) {
    if(v) {
      assert(!active && us-lastOff>=100); active=p; strobes|=1u<<i;
      unsigned b=pins[32]+2*pins[33]+4*pins[25]+8*pins[26], n=expected;
      for(int j=0;j<i;++j) n/=10;
      unsigned bit=1u<<i;
      if(pins[27]){
        assert(b==15 && (decimal&bit) && !(dotsSeen&bit));
        if(mask&bit)assert(digitsSeen&bit);
        dotsSeen|=bit;
      } else {
        assert(b==n%10 && (mask&bit) && !(digitsSeen&bit));
        digitsSeen|=bit;
      }
    } else {assert(!active || active==(unsigned)p);active=0;lastOff=us;}
    return;
  }
  assert(!active);
}
void send(const char*s) {while(*s)commandND712(*s++);}
int main(){
 beginND712();assert(displayMask==0 && displayDots==0 && !active);
 for(int n=0;n<10;n++)for(mask=0;mask<128;mask++)for(decimal=0;decimal<128;decimal++){
   expected=1111111*n;digitsSeen=dotsSeen=strobes=0;unsigned start=us;
   lightup(expected,mask,decimal);
   assert(digitsSeen==mask && dotsSeen==decimal && strobes==(mask|decimal) && !active && pins[27]==0 && us-start==10010);
 }
 expected=1234567;digitsSeen=dotsSeen=0;mask=127;decimal=65;lightup(expected,decimal);
 send("c1234567a");assert(displayNumber==1234567&&displayMask==127);
 send("12.34v");assert(displayNumber==1234&&displayMask==15&&displayDots==2);
 send(". a");assert(!displayMask&&displayDots==1);
 send("1.2.3a");assert(displayNumber==123&&displayDots==3);
 send("98r007a");assert(displayNumber==7&&displayMask==7&&!displayDots);
 send("12345678a");assert(displayNumber==2345678&&displayMask==127);
 send("h");assert(!displayMask&&!displayDots);send("f");assert(freeRunning&&displayMask==127);
 send("cz");assert(!freeRunning&&!displayMask&&!displayDots);
 puts("PASS: 163840 frames, Mk00 GPIO, one-hot, blank, DP separated, commands");
}
