// Скетч для PySerial (2 канала: A0, A1)

void setup() {
  // Инициализируем Serial порт.
  // Скорость (Baudrate) должна совпадать с выбором в GUI (по умолчанию 115200)
  Serial.begin(115200);
}

void loop() {
  // 1. Считываем значения с аналоговых пинов
  int valA0 = analogRead(A0);
  int valA1 = analogRead(A1);

  // 2. Отправляем данные в формате "val1,val2"
  Serial.print(valA0);
  Serial.print(",");
  Serial.println(valA1); // println добавляет перевод строки (\r\n),
                          // который ожидает ReaderWorker

  // 3. Задержка для контроля частоты дискретизации
  // delay(2) ~ 500 Гц (1000мс / 2мс)
  // delay(4) ~ 250 Гц
  // delay(10) ~ 100 Гц
  // Для ЭЭГ сенсоров Bitronics (альфа/бета ритмы < 100 Гц)
  // частоты 250 Гц (delay(4)) более чем достаточно.
  delay(4);
}