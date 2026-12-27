// ESP32-WROOM-32 / Arduino-ESP32 2.0.17。スケッチ名と同名のフォルダで開く。
#include <Arduino.h>
#define ND712_BLUETOOTH 1   // 0 で USB シリアルのみ
#if ND712_BLUETOOTH
#include <BluetoothSerial.h>
BluetoothSerial SerialBT;
#endif
#include "ND712.h"

void setup() {
  beginND712();
  Serial.begin(921600);
#if ND712_BLUETOOTH
  SerialBT.begin("ND712mk00");  // 既存の操作端末に合わせる
#endif
}

void loop() {
  if (Serial.available()) commandND712(Serial.read());
#if ND712_BLUETOOTH
  if (SerialBT.available()) {
    char c = SerialBT.read();
    commandND712(c);
    SerialBT.print("Received: ");
    SerialBT.println(c);
    if (c == 'c') SerialBT.println("<Controll Start>");
    if (c == 'f') SerialBT.println("<Free Mode>");
  }
#endif
  if (freeRunning) displayNumber = (displayNumber + 1) % 10000000L;
  lightup(displayNumber, displayMask, displayDots);
}
