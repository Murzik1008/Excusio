# Excusio — информационная система учёта и обработки объяснительных записок студентов

## Инструкция по запуску

### 1. Клонировать репозиторий

```bash
git clone <url-репозитория>
cd excusio
```

### 2. Создать `.env` в папке `backend/`

Перед запуском **обязательно** создай файл `backend/.env` и заполни переменные:

```env
# DataBase
DATABASE_URL=

# JWT
JWT_SECRET_KEY=
ACCESS_TOKEN_EXPIRE_DAY=

# GigaChat
GIGACHAT_CREDENTIALS=

# Внешние системы
EXTERNAL_API_KEY=

# Тестирование
USE_MOCKS=
```

**Пояснения:**
- `DATABASE_URL` — строка подключения к PostgreSQL (например, `postgresql+psycopg2://пользователь:пароль@localhost:5432/Excusio`).
- `JWT_SECRET_KEY` — секретный ключ для подписи JWT (длинная случайная строка).
- `ACCESS_TOKEN_EXPIRE_DAY` — срок жизни токена в днях (например, `1`).
- `GIGACHAT_CREDENTIALS` — ключ авторизации GigaChat (для AI-стилизации).
- `EXTERNAL_API_KEY` — ключ для внешних API (Students, Attendance, Schedule).
- `USE_MOCKS` — `true` для работы на заглушках (без внешних API), `false` для реальных запросов.

### 3. Backend

```bash
cd backend
python -m venv ../venv
source ../venv/bin/activate   # Windows: ..\venv\Scripts\activate
pip install -r requirements.txt
uvicorn main:app --reload
```

Backend: `http://127.0.0.1:8000`  
Swagger: `http://127.0.0.1:8000/docs`

### 4. Frontend

```bash
cd frontend
npm install
npm run dev
```

Frontend: `http://localhost:5173`
