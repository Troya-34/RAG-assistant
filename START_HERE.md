# START HERE

Короткая инструкция для запуска бота в текущем состоянии проекта.

## 1) Подготовка окружения

```bash
python -m venv .venv
.\.venv\Scripts\activate
pip install -r requirements.txt
```

Для Linux/macOS:

```bash
python3 -m venv .venv
source .venv/bin/activate
pip install -r requirements.txt
```

## 2) Настройка `.env`

Минимально нужны:

- `TELEGRAM_BOT_TOKEN`
- `OPENAI_API_KEY`

Остальные параметры можно оставить по умолчанию из `.env.example`.

## 3) Проверка зависимостей

```bash
python setup.py
```

## 4) Запуск

```bash
python main.py
```

## 5) Основные команды в боте

- `/start`
- `/help`
- `/adress`
- `/reset`
- `/stats`
- `/logs`

Для координатора (если задан `COORDINATOR_TELEGRAM_ID`):

- `/answer <QID> <текст ответа>`

Что показывают команды:
- `/stats` — сводка по базе знаний, кешу и логам (включая среднее время ответа)
- `/logs` — выгрузка CSV-файла с логами в Telegram

## 6) Документы для RAG

Складывайте документы в:

- `data/documents/`

Поддерживаются форматы:

- `.pdf`
- `.txt`
- `.md`

Бот работает только в режиме RAG. После добавления документов перезапустите `main.py` (индекс будет пересобран на старте).

## 7) Быстрый smoke test

```bash
python test_bot.py
```

Если не распознаются голосовые сообщения, проверьте наличие `ffmpeg` в `PATH`.

## 8) Логи взаимодействий

- Бот сохраняет логи в `logs.db`
- CSV-экспорт формируется как `interaction_logs.csv`
- Локальные файлы логов (`logs.db`, `*.csv`) не коммитьте в GitHub
