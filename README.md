# Secure Password Generator API

REST API для генерации криптографически стойких паролей и проверки их надёжности.
Собран с упором на автоматизацию, контейнеризацию и встроенные проверки безопасности.

## Что умеет

- Генерация паролей длиной от 8 до 128 символов с настраиваемым набором символов
- Криптографически стойкая генерация через `secrets` (не `random`) — пароль нельзя предсказать по предыдущим значениям
- Оценка стойкости через `zxcvbn` от Dropbox: проверка по словарям, паттернам клавиатуры, датам
- Валидация входных данных на границе API через Pydantic — некорректный запрос получает 422 до попадания в бизнес-логику
- Запуск в Docker-контейнере от непривилегированного пользователя (не root)
- Автоматическое сканирование на секреты (Gitleaks) и уязвимости (Trivy) при каждом пуше

## Стек

- Python 3.12, FastAPI
- Pydantic v2 для валидации
- `secrets` для криптографически стойкой генерации
- `zxcvbn` для оценки стойкости
- Docker + Docker Compose
- GitHub Actions (Gitleaks, Trivy)

## Структура проекта

```
secure-password-generator-api/
├── app/
│   ├── __init__.py
│   ├── main.py          # FastAPI-приложение, регистрация эндпоинтов
│   ├── schemas.py       # Pydantic-модели запросов и ответов
│   ├── generator.py     # Генерация пароля + оценка стойкости
│   └── checker.py       # Проверка стойкости переданного пароля
├── .github/workflows/
│   ├── gitleaks.yml     # Поиск секретов в коде и истории Git
│   └── trivy.yml        # Сканирование Docker-образа на CVE
├── docs/screenshots/    
├── .dockerignore
├── .gitignore
├── .env.example
├── Dockerfile
├── docker-compose.yml
├── requirements.txt
└── README.md
```

## Безопасность

### В коде

- `secrets.choice()` вместо `random.choice()` — `random` детерминирован, зная несколько паролей, можно восстановить состояние генератора и предсказать следующие. `secrets` использует криптографически стойкий генератор случайных чисел из ОС (`/dev/urandom` на Linux, `CryptGenRandom` на Windows).
- Pydantic-схемы с ограничениями длины пароля (`ge=8, le=128`) — защита от слабых и аномально длинных паролей.
- `zxcvbn` вместо самодельных регулярных выражений для оценки стойкости — проверяет словари популярных паролей, паттерны клавиатуры, повторяющиеся символы.

### В контейнере

- Базовый образ — Alpine вместо стандартного Python. Итоговый размер ~113 МБ против ~900 МБ: меньше системных пакетов — нечего ломать.
- Контейнер запускается от `appuser`, а не от root. Если в приложении найдут RCE, злоумышленник не получит root в контейнере.
- `.dockerignore` исключает `.env`, `.git`, `docs/` из образа. Секреты не попадают в слой образа.
- `PYTHONUNBUFFERED=1` — логи в `docker logs` приходят в реальном времени, не теряются при падении контейнера.
- `PYTHONDONTWRITEBYTECODE=1` — не создаёт `.pyc` внутри контейнера, где кеш между запусками не сохраняется.

### В CI/CD (Shift Left)

- **Gitleaks** при каждом пуше сканирует код и всю историю Git на утечки секретов. `fetch-depth: 0` в checkout нужен именно для этого — без полной истории Gitleaks пропустит секреты, удалённые из кода, но оставшиеся в коммитах.
- **Trivy** собирает образ и ищет известные CVE. Чтобы сканер реально блокировал плохой код, а не просто отчитывался, добавлен `exit-code: '1'` — пайплайн падает при CRITICAL. Флаг `ignore-unfixed: true` отсеивает уязвимости, для которых разработчики ещё не выпустили фикс.

## Запуск локально

```bash
git clone https://github.com/n-rasskazova/secure-password-generator-api.git
cd secure-password-generator-api

python -m venv venv
venv\Scripts\activate          # Windows
source venv/bin/activate       # Linux/Mac

pip install -r requirements.txt
uvicorn app.main:app --reload
```

Открыть Swagger UI: http://localhost:8000/docs

## Запуск в Docker

Сборка и запуск одной командой:

```bash
docker build -t password-api:latest .
docker run -d -p 8000:8000 --name password-api password-api:latest
```

Или через Docker Compose:

```bash
docker-compose up -d
```

Проверить, что контейнер работает от `appuser`, а не от root:

```bash
docker exec password-api whoami
# appuser
```

Остановить:

```bash
docker-compose down
```

## Скриншоты

Swagger UI:

![Swagger UI](docs/screenshots/01_swagger_ui.png)

Генерация пароля:

![Generate](docs/screenshots/02_generate_password.png)

Проверка слабого пароля:

![Check weak](docs/screenshots/03_check_weak_password.png)

Ошибка валидации (длина 5 при минимуме 8):

![Validation error](docs/screenshots/04_validation_error.png)

Безопасность контейнера — non-root пользователь, размер образа, логи:

![Docker security](docs/screenshots/05_docker_security_checks.png.png)

## CI/CD

Два workflow в `.github/workflows/`, оба запускаются при push и pull_request в `main`.
Результаты проверок: [GitHub Actions](https://github.com/n-rasskazova/secure-password-generator-api/actions)

**Gitleaks Secret Scan** (~13 секунд) — ищет секреты в коде и истории Git. Зелёный, потому что `.env` исключён через `.gitignore` и `.dockerignore`.

**Trivy Vulnerability Scan** (~34 секунды) — собирает образ и сканирует на CVE.

Эволюция пайплайна Trivy:

Первый запуск — 1 CRITICAL в `anyio 3.7.1` и 3 HIGH в `starlette 0.27.0`:

![Initial](docs/screenshots/06_trivy_initial_red.png.png)

Детальный отчёт:

![Vulnerabilities](docs/screenshots/07_trivy_vulnerabilities_found.png.png)

После обновления зависимостей (`fastapi` 0.104.1 → 0.115.6, `uvicorn` 0.24.0 → 0.34.0, `pydantic` 2.5.2 → 2.10.4) CRITICAL закрыт:

![After update](docs/screenshots/08_trivy_after_dependency_update.png.png)

HIGH в starlette остались — для их закрытия нужен мажорный апдейт до 0.49.1, который может сломать совместимость с FastAPI 0.115.6. В учебном проекте без полного набора интеграционных тестов порог снижен до CRITICAL:

![Final](docs/screenshots/09_trivy_final_green.png.png)

## Что я узнала

- На практике поняла, что значит Shift Left. Пока безопасность не вшита в пайплайн, она зависит от того, не забыл ли человек её запустить.
- Запускать контейнер от root — плохая привычка, от которой я избавилась в этом проекте. Если в коде найдут RCE, злоумышленник сразу получает полный контроль.
- Самый полезный опыт — работа с красным пайплайном. Trivy нашёл 4 уязвимости, и пришлось разбираться поштучно: какие критичны, какие можно отложить, какие вообще не исправить без мажорного обновления.
- Раньше думала, что `random` и `secrets` — это просто два модуля для случайных чисел. Теперь знаю: `random` для игр, `secrets` для безопасности. Разница критична, когда генерируешь пароли или токены.
