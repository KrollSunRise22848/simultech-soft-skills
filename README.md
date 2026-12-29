# Simultech: рекомендации Soft Skills

Дополнительный проект для ПМ.06 и ПМ.07. Вариант 15.
Отдельный проект, не связанный со старым стендом Synergy.

## Состав
- frontend: чат на HTML, CSS и JavaScript.
- fastapi-app: HTTP API и обращение к Spring.
- spring-api: Java Spring Boot, REST API и отдельная БД H2.
- Схема БД: spring-api/src/main/resources/schema.sql.
- Начальные данные: spring-api/src/main/resources/data.sql.

## Текущее состояние
Spring API собран и запущен на Java 17.0.12 и Maven 3.9.11. Проверен HTTP 200: пять навыков для product_manager из H2. FastAPI запущен в отдельном окружении Python 3.14.3. POST /api/chat проверен: HTTP 200, mode=fallback, пять навыков из Spring. Интерфейс чата в браузере ещё не проверялся.
Резервный режим получает настоящие данные Spring API и явно помечает ответ:
«Резервный режим, без ИИ». Пока поддерживается профессия product_manager.
Облачный Groq Free (openai/gpt-oss-20b) запланирован, но ещё не подключён.
Локальные модели и платные услуги не используются.

## Предварительные команды запуска
Java 17 и Maven найдены на этом компьютере. Скрипт start-spring.ps1 использует их и хранит зависимости в .cache/maven. Python 3.14.3 найден; зависимости FastAPI установлены в fastapi-app/.venv.
Команды выполнять позднее, на этапе запуска, в двух окнах PowerShell.

Spring API:
```powershell
cd D:\PM06\Simultech
powershell -NoProfile -ExecutionPolicy Bypass -File .\start-spring.ps1
```

FastAPI и страница чата:
```powershell
cd D:\PM06\Simultech\fastapi-app
python -m venv .venv
.\.venv\Scripts\python.exe -m pip install -r requirements.txt
.\.venv\Scripts\python.exe -m uvicorn main:app --host 127.0.0.1 --port 8000
```

Чат: http://127.0.0.1:8000
Spring API: http://127.0.0.1:8080/api/soft-skills/recommend?profession=product_manager

## Данные и ключи
H2 хранит данные в spring-api/data и использует отдельную схему SIMULTECH.
Таблицы: soft_skills, profession_soft_skills (важность), training_methods.
Ключ Groq в дальнейшем вводится локально в переменную среды GROQ_API_KEY.
Не добавлять ключ в код, Git, переписку или скриншоты.

## FastAPI-мост
Запуск из корня проекта: powershell -NoProfile -ExecutionPolicy Bypass -File .\start-fastapi.ps1
Swagger: http://127.0.0.1:8000/docs
Реестр инструмента: GET /api/tools. Обработчик recommend_soft_skills вызывает Spring API.
В резервном режиме инструмент выбирает программа, а не ИИ. Groq ещё не подключён.
