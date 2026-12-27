#pragma once
// J9.1 が右端。桁選択も DP も正論理。GPIO 5 と 12 は起動設定にも使われる。
const int CPIN_B0 = 32, CPIN_B1 = 33, CPIN_B2 = 25, CPIN_B3 = 26, CPIN_Dt = 27;
const int APIN_1 = 5, APIN_2 = 17, APIN_3 = 16, APIN_4 = 4;
const int APIN_5 = 14, APIN_6 = 12, APIN_7 = 13;
const int anodes[] = {APIN_1,APIN_2,APIN_3,APIN_4,APIN_5,APIN_6,APIN_7};
const int bcdPins[] = {CPIN_B0, CPIN_B1, CPIN_B2, CPIN_B3};

void cathodeSet(int n, int withDot) {
  for (int i = 0; i < 4; ++i) digitalWrite(bcdPins[i], (n >> i) & 1);
  digitalWrite(CPIN_Dt, withDot ? HIGH : LOW);
}

void beginND712() {
  for (int p : anodes) { pinMode(p, OUTPUT); digitalWrite(p, LOW); }
  for (int p : bcdPins) pinMode(p, OUTPUT);
  pinMode(CPIN_Dt, OUTPUT);
  cathodeSet(15, 0);
  delayMicroseconds(100);
}

// Mk00 Bluetooth 版と同じ 1 フレーム。表示中は繰り返し呼ぶ。
static void scanND712(int i, int code, bool dot, unsigned duration) {
  cathodeSet(code, dot);
  delayMicroseconds(2);
  if (code < 10 || dot) digitalWrite(anodes[i], HIGH);
  delayMicroseconds(duration);
  digitalWrite(anodes[i], LOW);
  delayMicroseconds(100);
}

void lightup(long n, int light, int withDot) {
  if (n < 0) light = withDot = 0;
  for (int i = 0; i < 7; ++i) {
    int bit = 1 << i;
    bool digit = light & bit, dot = withDot & bit;
    // 陽極抵抗を共有する数字と点は別の時間に点灯する。1桁の合計は常に1430 µs。
    // BCD 15 で数字が確実に消灯するかは両デコーダの現物で確認する。
    if (digit && dot) {
      scanND712(i, int(n % 10), false, 800);
      scanND712(i, 15, true, 426);
    } else {
      scanND712(i, digit ? int(n % 10) : 15, dot, 1328);
    }
    n /= 10;
  }
  cathodeSet(15, 0);
}
// Mk00 loopcounter 版の 2 引数呼出し。
void lightup(long n, int withDot) { lightup(n, 0x7f, withDot); }

long displayNumber = 0, pendingNumber = 0;
unsigned displayMask = 0, displayDots = 0, pendingMask = 0, pendingDots = 0;
bool editing = false, freeRunning = false, pendingPoint = false;

void resetEntry() {
  pendingNumber = pendingMask = pendingDots = 0;
  pendingPoint = false;
}

void commandND712(char c) {
  if (c == 'c') { editing = true; freeRunning = false; return; }
  if (c == 'f') {
    resetEntry(); editing = false; freeRunning = true;
    displayNumber = 0; displayMask = 0x7f; displayDots = 0;
    return;
  }
  if (!editing) return;
  if (c == 'a' || c == 'v') {
    displayNumber = pendingNumber; displayMask = pendingMask; displayDots = pendingDots;
    resetEntry(); return;
  }
  if (c == 'h' || c == 'n' || c == 'z') displayNumber = displayMask = displayDots = 0;
  if (c == 'r' || c == 'z') resetEntry();
  bool digit = c >= '0' && c <= '9';
  if (!digit && c != '.' && c != ' ') return;
  // IN-12B の小数点は数字の左。次の数字と同じ桁に置く。
  if (!pendingPoint || c == '.') {
    pendingNumber = (pendingNumber % 1000000L) * 10;
    pendingMask = (pendingMask << 1) & 0x7f;
    pendingDots = (pendingDots << 1) & 0x7f;
  }
  if (digit) { pendingNumber += c - '0'; pendingMask |= 1; }
  pendingPoint = (c == '.');
  if (pendingPoint) pendingDots |= 1;
}
