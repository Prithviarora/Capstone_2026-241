#include <Arduino.h>
#include "driver/gpio.h"
#include "esp_timer.h"

#define PIN_A 25
#define PIN_B 26
#define BUF_SIZE 2048

struct Event {
  int64_t ts;     
  uint8_t ch;     
  uint8_t state;   
};

volatile Event buf[BUF_SIZE];
volatile uint16_t head = 0, tail = 0;
volatile uint32_t overflowCount = 0;
portMUX_TYPE mux = portMUX_INITIALIZER_UNLOCKED;

void IRAM_ATTR pushEvent(uint8_t ch, uint8_t pin) {
  int64_t t = esp_timer_get_time();
  uint8_t s = gpio_get_level((gpio_num_t)pin);
  portENTER_CRITICAL_ISR(&mux);
  uint16_t next = (head + 1) % BUF_SIZE;
  if (next == tail) {
    overflowCount++;            
  } else {
    buf[head].ts = t;
    buf[head].ch = ch;
    buf[head].state = s;
    head = next;
  }
  portEXIT_CRITICAL_ISR(&mux);
}

void IRAM_ATTR isrA() { pushEvent('A', PIN_A); }
void IRAM_ATTR isrB() { pushEvent('B', PIN_B); }

void setup() {
  Serial.begin(115200);
  pinMode(PIN_A, INPUT);
  pinMode(PIN_B, INPUT);
  attachInterrupt(digitalPinToInterrupt(PIN_A), isrA, CHANGE);
  attachInterrupt(digitalPinToInterrupt(PIN_B), isrB, CHANGE);
  Serial.println("S,READY");
}

uint32_t lastReport = 0;

void loop() {
  
  while (true) {
    Event e;
    bool have = false;
    portENTER_CRITICAL(&mux);
    if (tail != head) {
      e.ts = buf[tail].ts;
      e.ch = buf[tail].ch;
      e.state = buf[tail].state;
      tail = (tail + 1) % BUF_SIZE;
      have = true;
    }
    portEXIT_CRITICAL(&mux);
    if (!have) break;
    Serial.printf("E,%c,%lld,%u\n", e.ch, (long long)e.ts, e.state);
  }

   
  if (millis() - lastReport > 1000) {
    lastReport = millis();
    Serial.printf("O,%lu\n", (unsigned long)overflowCount);
  }
}