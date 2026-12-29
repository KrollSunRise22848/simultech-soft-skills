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
Первый каркас проекта. Зависимости не установлены, приложение ещё не запускалось.
Резервный режим получает настоящие данные Spring API и явно помечает ответ:
«Резервный режим, без ИИ». Пока поддерживается профессия product_manager.
Облачный Groq Free (openai/gpt-oss-20b) запланирован, но ещё не подключён.
Локальные модели и платные услуги не используются.

## Предварительные команды запуска
Нужны Python 3.11+, Java 17+ и Maven. Наличие рабочих версий ещё предстоит проверить.
Команды выполнять позднее, на этапе запуска, в двух окнах PowerShell.

Spring API:
```powershell
cd D:\PM06\Simultech\spring-api
mvn spring-boot:run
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
