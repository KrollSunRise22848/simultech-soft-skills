# Simultech. Вариант 15

## Запуск

Java 17, Maven и Python 3. Из корня проекта, в первом PowerShell:

```powershell
powershell -NoProfile -ExecutionPolicy Bypass -File .\start-spring.ps1
```

Во втором PowerShell:

```powershell
python -m venv fastapi-app/.venv
.\fastapi-app\.venv\Scripts\python.exe -m pip install -r fastapi-app/requirements.txt
$env:GROQ_API_KEY = [System.Net.NetworkCredential]::new('', (Read-Host 'Groq API key' -AsSecureString)).Password.Trim()
powershell -NoProfile -ExecutionPolicy Bypass -File .\start-fastapi.ps1
```

Ключ Groq нужен для ответа ИИ. Без ключа работает резервный режим.

## Проверка

Чат: http://127.0.0.1:8000

API: http://127.0.0.1:8080/api/soft-skills/recommend?profession=product_manager

Swagger: http://127.0.0.1:8000/docs
