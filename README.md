# Telegram-мудрец

RAG-приложение по закрытому Telegram-каналу. Userbot на Telethon читает посты вашего аккаунта, транскрибирует медиа, строит индекс и отвечает цитатами.

Фронтенд: https://mnikonov068-code.github.io/telegram-sage-mvp/

Бэкенд работает локально: GitHub Pages не может хранить сессию Telegram и ключи.

## Локальный запуск

```bash
cd backend
python -m venv .venv
.venv\Scripts\activate
pip install -r requirements.txt
python -m uvicorn app.main:app --app-dir . --host 127.0.0.1 --port 8787
```

В другом окне:

```bash
npm install
npm run dev
```

Откройте http://localhost:3002/telegram-sage-mvp/

1. В «Настройках» укажите `api_id` и `api_hash` с https://my.telegram.org
2. Войдите по телефону и коду.
3. Во вкладке «Канал» укажите `@канал` или id и нажмите «Читать канал».
4. Запустите транскрибацию и индексацию.
5. Задайте вопрос во вкладке «Чат».

Без Telegram можно нажать «Демо без Telegram», затем «Пересобрать индекс» и задать вопрос.

Ключ LLM и эмбеддингов необязателен: без него поиск идёт по локальным векторам, а ответ собирается из цитат.

Транскрибация: укажите Whisper API или установите `faster-whisper`.

## Проверки

```bash
npm run build
npx tsc --noEmit
python -m pytest backend/tests -q
```
