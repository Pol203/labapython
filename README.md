2 вариант
Сервис бронирования двух переговорных (A, B) на один день. Отклоняет пересечения,
освобождает интервалы после отмены.

Установка:
bash
python -m venv .venv
source .venv/bin/activate      

Windows: .venv\Scripts\activate
pip install -r requirements-dev.txt

Запуск:
bash
python -m uvicorn app:app
По умолчанию читает `examples/config.json`. 

Демонстрация:
bash
1 Бронь A [10,12) под b1
curl -s -w "\n%{http_code}\n" -X POST http://127.0.0.1:8000/bookings \
  -H "Content-Type: application/json" \
  -d '{"id":"b1","room":"A","start":10,"end":12}'
201 {"id":"b1"}

2 Пересечение: A [11,12)
curl -s -w "\n%{http_code}\n" -X POST http://127.0.0.1:8000/bookings \
  -H "Content-Type: application/json" \
  -d '{"id":"b2","room":"A","start":11,"end":12}'
409 {"detail":"overlap"}

3 Соседний интервал: A [12,13) — допустимо (полуоткрытый [12,13))
curl -s -w "\n%{http_code}\n" -X POST http://127.0.0.1:8000/bookings \
  -H "Content-Type: application/json" \
  -d '{"id":"b3","room":"A","start":12,"end":13}'
201 {"id":"b3"}

4 Комната B [10,12)
curl -s -w "\n%{http_code}\n" -X POST http://127.0.0.1:8000/bookings \
  -H "Content-Type: application/json" \
  -d '{"id":"b4","room":"B","start":10,"end":12}'
201 {"id":"b4"}

6 Состояние
curl -s http://127.0.0.1:8000/state
 {"active_ids":["b1","b3","b4"]}

6 Отмена b1
curl -s -w "%{http_code}\n" -X DELETE http://127.0.0.1:8000/bookings/b1
 204

7 A [10,12) снова свободна, новый ID
curl -s -w "\n%{http_code}\n" -X POST http://127.0.0.1:8000/bookings \
  -H "Content-Type: application/json" \
  -d '{"id":"b5","room":"A","start":10,"end":12}'
201 {"id":"b5"}

curl -s http://127.0.0.1:8000/state
 {"active_ids":["b3","b4","b5"]}


Коды ошибок:
Условие \ HTTP \ текст ошибки 
 
ID уже использовался в успешной брони  409  duplicate_id
Комнаты нет в начальных данных  404  unknown_room
Не 0 <= start < end <= 24 422  invalid_interval
Пересечение с активной бронью  409  overlap
Отмена несуществующей активной брони 404 not_active
Нет обязательного поля / плохой JSON / плохой ID  422  стандартное тело FastAPI 

 Тесты 
bash
python -m pytest -q
ruff check 

