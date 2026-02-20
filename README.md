# Вспышка — заказ продуктов для фестиваля

Интернет-магазин для заказа продуктов командами на фестивале. Стек: **Vue.js**, **FastAPI**, **SQLAlchemy**, **aiogram** (уведомления в Telegram).

## Что есть

- **Главная** — фон (фото леса), надпись «Вспышка», кнопка «Перейти к заказу».
- **Каталог** — список товаров в стиле лавки (сетка по 2 в ряд, картинка + название).
- **Оформление заказа** — сбор имени, команды и телефона; отправка заказа в Telegram-чат.
- **Админка** — по адресу `/admin`: добавление товаров (название, картинка, цена).

## Запуск

### 1. Бэкенд (FastAPI)

```bash
cd backend
python -m venv .venv
source .venv/bin/activate   # Windows: .venv\Scripts\activate
pip install -r requirements.txt
```

Создайте файл `backend/.env` (по образцу `backend/.env.example`):

```
TELEGRAM_BOT_TOKEN=токен_бота_от_@BotFather
TELEGRAM_CHAT_ID=id_чата_куда_шлём_заказы
```

Запуск API:

```bash
uvicorn app.main:app --reload --host 0.0.0.0 --port 8000
```

### 2. Фронтенд (Vue)

```bash
cd frontend
npm install
npm run dev
```

Сайт откроется на http://localhost:5173. Запросы к `/api` проксируются на бэкенд (порт 8000).

### 3. Фото леса

На главной используются две картинки (по одной в зависимости от ширины экрана):
- **frontend/public/forest.jpg** — для ноутбука/десктопа;
- **frontend/public/forest-mobile.jpg** — для телефона (экран ≤768px).

Положите оба файла в `frontend/public/` или только один — тогда вторая ориентация будет использовать ту же картинку, если переименуете путь в `Home.vue`.

### 4. Telegram

- Создайте бота через [@BotFather](https://t.me/BotFather), скопируйте токен в `TELEGRAM_BOT_TOKEN`.
- Узнайте ID чата (куда слать заказы): например, добавьте бота в группу и отправьте сообщение, затем откройте `https://api.telegram.org/bot<TOKEN>/getUpdates` — в ответе будет `chat.id`. Его укажите в `TELEGRAM_CHAT_ID`.

## Админка

Открыть в браузере: **http://localhost:5173/admin** (или ваш домен + `/admin`). Там можно добавлять товары: название, ссылка на картинку, цена.

## Структура проекта

```
backend/
  app/
    main.py          # FastAPI app, CORS, роуты
    config.py        # настройки из .env
    database.py      # SQLAlchemy async, SQLite
    models.py        # Product, Order, OrderItem
    schemas.py       # Pydantic-модели
    telegram_notify.py  # отправка в Telegram через aiogram
    routers/
      products.py    # GET /api/products
      orders.py      # POST /api/orders
      admin.py       # POST /api/admin/products
frontend/
  src/
    views/
      Home.vue       # лендинг с лесом и кнопкой
      Order.vue      # каталог + корзина + форма заказа
      Admin.vue      # форма добавления товара
    router/index.js
  public/
    forest.jpg       # сюда положить фото леса
```

База данных: `backend/festival.db` (SQLite), создаётся при первом запуске.
