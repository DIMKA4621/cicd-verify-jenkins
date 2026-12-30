# Songs: навчальний вебзастосунок

Навчальний застосунок для курсу «CI/CD для вебзастосунків»: каталог пісень з виконавцями та плейлистами.

- **backend** — FastAPI, SQLModel, Alembic, asyncpg, Python 3.12
- **frontend** — Vue 3, Vue Router, Vuex, Vite, Node 22 (статична збірка)
- **db** — PostgreSQL 16

## Структура

```text
backend/
  app/             пакет застосунку (settings, models, database, song_queries, application, seed, seed_data)
  app/routes/      роутери: songs, artists, playlists, system (health, version)
  migrations/      міграції Alembic (1, 2, 3)
  tests/unit/      тести без БД
  tests/integration/  тести проти PostgreSQL
  main.py          точка входу uvicorn
  Dockerfile  alembic.ini  pyproject.toml  requirements*.txt
frontend/
  src/             Vue-застосунок (views, components, store, router)
  Dockerfile       образ для локальної розробки (vite dev server)
compose.yml        db, migrate, backend, frontend
.env.example       змінні середовища для Compose
```

## Сторінки фронтенду

| Адреса | Сторінка |
|---|---|
| `#/` | Songs: сітка карток, пошук, сортування, додавання пісні |
| `#/songs/<id>` | деталі пісні: редагування, видалення, додавання в плейлист |
| `#/playlists` | список плейлистів і форма створення |
| `#/playlists/<id>` | плейлист: редагування, пісні, додавання й видалення пісень |
| `#/about` | опис застосунку та версії фронтенду й бекенду |

Маршрути працюють через `#` в адресі, тому для статичного хостингу окремих налаштувань сервера не потрібно.

## База даних

```text
artist(id, name UNIQUE)
song(id, name, description NULL, artist_id -> artist.id ON DELETE RESTRICT)
playlist(id, name UNIQUE, description NULL)
playlist_song(playlist_id -> playlist.id ON DELETE CASCADE,
              song_id -> song.id ON DELETE CASCADE, PK(playlist_id, song_id))
```

Міграції:

| Ревізія | Що робить |
|---|---|
| `1` | таблиця `song` (`name`, `artist` текстом) |
| `2` | таблиця `artist`; `song.artist` переноситься в `artist_id` зі збереженням даних, додається `song.description`; `downgrade` повертає рядок |
| `3` | таблиці `playlist` і `playlist_song` |

## Запуск через Docker Compose

```powershell
Copy-Item .env.example .env
docker compose up -d --build --wait
```

Сервіс `migrate` одноразово виконує `alembic upgrade head`, потім наповнює БД початковими даними (`python -m app.seed`) і завершується; `backend` стартує після його успіху.

| Адреса | Що |
|---|---|
| http://localhost:8000/docs | Swagger UI бекенду |
| http://localhost:8000/health | перевірка готовності (200 і доступна БД, інакше 503) |
| http://localhost:8000/version | значення `APP_VERSION` |
| http://localhost:5173 | фронтенд (dev-сервер) |

Порт PostgreSQL назовні не публікується. Зупинка з видаленням даних: `docker compose down -v`.

## Початкові дані (seed)

`backend/app/seed_data.py` містить 50 відомих американських пісень з короткими описами та три плейлисти (`Road Trip`, `Late Night Jazz`, `90s Rock`). Сід ідемпотентний: він записує дані лише коли таблиця `song` порожня, інакше нічого не робить і пише про це один рядок. Усе додається в одній транзакції, таблиці створюються міграціями.

Повторний запуск вручну:

```powershell
docker compose run --rm migrate python -m app.seed
```

Локально (з теки `backend`, за наявності `DATABASE_URL`): `python -m app.seed`. Тести сід не викликають, окрім власних тестів сіду на тестовій БД.

## API

| Метод | Шлях | Відповідь |
|---|---|---|
| GET | `/songs?sort=id\|name\|artist&order=asc\|desc&q=` | 200; типово `sort=id`, `order=asc`; `q` шукає по назві й виконавцю без урахування регістру; невалідні `sort`/`order` дають 422 |
| POST | `/songs` | 201; тіло `{name, artist, description?}`, виконавець створюється за іменем, якщо його ще немає |
| GET | `/songs/{id}` | 200 або 404 |
| PATCH | `/songs/{id}` | 200 або 404; `artist` — ім'я виконавця |
| DELETE | `/songs/{id}` | 204 або 404; пісня зникає з плейлистів |
| GET | `/artists` | 200, `[{id, name, songs_count}]` |
| GET | `/playlists` | 200, `[{id, name, description, songs_count}]` |
| POST | `/playlists` | 201; 409, якщо назва вже існує |
| GET | `/playlists/{id}` | 200 з масивом `songs` (за `id`) або 404 |
| PATCH | `/playlists/{id}` | 200, 404 або 409 |
| DELETE | `/playlists/{id}` | 204 або 404 |
| PUT | `/playlists/{id}/songs/{song_id}` | 204 (повторний виклик теж 204); 404, якщо немає плейлиста чи пісні |
| DELETE | `/playlists/{id}/songs/{song_id}` | 204 або 404, якщо пісні немає в плейлисті |
| GET | `/health` | 200 `{"status": "ok"}` або 503 |
| GET | `/version` | 200 `{"version": "..."}` |

Пісня у відповідях: `{id, name, artist, artist_id, description}`.

## Змінні середовища

Бекенд читає їх один раз під час старту:

| Змінна | Призначення | Типове значення |
|---|---|---|
| `DATABASE_URL` | рядок підключення (`postgresql+asyncpg://user:password@host:5432/db`) | обов'язкова |
| `CORS_ORIGINS` | дозволені origin через кому | `http://localhost:5173,http://127.0.0.1:5173` |
| `APP_VERSION` | версія застосунку для `/version` | `dev` |

Compose додатково використовує `POSTGRES_USER`, `POSTGRES_PASSWORD`, `POSTGRES_DB` і складає з них `DATABASE_URL`.

Фронтенд отримує конфігурацію під час збірки:

| Змінна | Призначення | Типове значення |
|---|---|---|
| `VITE_API_URL` | адреса бекенду, обов'язкова | у `frontend/.env.example`: `http://localhost:8000` |
| `VITE_BASE` | базовий шлях статичних файлів (для GitHub Pages: `/<назва-репо>/`) | `/` |
| `VITE_APP_VERSION` | версія фронтенду для сторінки About | `dev` |

## Тести та лінтер локально

Бекенд (PowerShell, з теки `backend`):

```powershell
py -3.12 -m venv .venv
.\.venv\Scripts\Activate.ps1
pip install -r requirements-dev.txt

ruff check .
ruff format --check .
pytest -m unit
```

Інтеграційні тести потребують порожньої БД, назва якої закінчується на `_test` (перед кожним тестом таблиці очищаються, а тести міграцій самі проходять ревізії вгору й вниз):

```powershell
docker run -d --name songs-test-db -p 127.0.0.1:55432:5432 `
  -e POSTGRES_USER=app -e POSTGRES_PASSWORD=app -e POSTGRES_DB=app_test postgres:16

$env:TEST_DATABASE_URL = "postgresql+asyncpg://app:app@127.0.0.1:55432/app_test"
pytest -m integration

docker rm -f songs-test-db
```

Без `TEST_DATABASE_URL` інтеграційні тести падають із поясненням, а не пропускаються. Міграції на тестову БД застосовуються автоматично на початку сесії.

Dockerfile бекенду має три стадії: `base` (Python, залежності застосунку й код), `test` (`base` + dev-залежності й тести) і `prod` (`base` + непривілейований користувач, health check і uvicorn). Збірка без `--target`, зокрема через Compose, дає `prod`. Ті самі тести в образі:

```powershell
docker build --target test -t songs-backend:test backend
docker run --rm songs-backend:test pytest -m unit
```

Фронтенд (з теки `frontend`):

```powershell
npm ci
npm run lint
npx prettier --check src
$env:VITE_API_URL = "http://localhost:8000"
$env:VITE_BASE = "/songs-app/"
$env:VITE_APP_VERSION = "local"
npm run build
```

Результат збірки — тека `dist/`.


