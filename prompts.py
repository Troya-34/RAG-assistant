"""
Centralized prompts and user-facing templates.
"""

TEXT_HANDLER_ERROR = (
    "❌ Произошла ошибка при обработке сообщения.\n"
    "Попробуйте еще раз или используйте /reset для сброса."
)

WELCOME_TEXT_TEMPLATE = """👋 Привет, {user_name}!

Я - твой личный помощник на проекте АБИ:

Я умею отвечать на голосовые 🎤 и текстовые сообщения 🔤. Для ответов использую только инструкции 📚, которые мне предоставил координатор.
Если я не знаю ответ на твой вопрос, я передаю его координатору.

**🔤 Текстовый режим**
Просто напиши сообщение - я отвечу используя документацию координатора.

**Основные команды:**

/help - связаться с координатором
/adress - просмотр адресной программы в твоем городе
/reset - очистка истории диалога
/stats - статистика базы знаний
/logs - выгрузка логов в CSV

Нужна помощь? Просто спроси! 😊"""

HELP_TEXT = """Ваш срочный запрос координатору отправлен. Ожидайте обратной связи."""

RESET_HISTORY_TEXT = "✅ История диалога очищена!\n\nНачнем с чистого листа. Чем могу помочь?"
STATS_ERROR_TEXT = "⚠️ Ошибка получения статистики базы знаний."
STATS_ERROR_TEMPLATE = "⚠️ Ошибка получения статистики:\n{error}"
LOGS_EXPORT_ERROR_TEXT = "⚠️ Не удалось выгрузить логи в CSV."
STATS_TEXT_TEMPLATE = """БАЗА ЗНАНИЙ
Документов Chroma DB: {total_docs}
Модель LLM: {llm_model}

КЕШ
Записей в кеше: {cache_records}

ЛОГИ
Всего запросов: {total_logs}
Из кеша: {cache_hits}
Уникальных пользователей: {unique_users}
Среднее время ответа: {avg_response_time_ms} мс"""
KB_READY_TEXT = "✅ База знаний готова к использованию!"
KB_EMPTY_TEXT = "⚠️ База знаний пуста. Добавьте документы в data/documents/"

VOICE_TRANSCRIBED_TEMPLATE = "🎤 Распознано:\n{transcription}\n"
VOICE_HANDLER_ERROR = (
    "❌ Произошла ошибка при обработке голосового сообщения.\n"
    "Попробуйте еще раз."
)
AUDIO_NOT_SUPPORTED = (
    "ℹ️ Для обработки аудио используйте голосовые сообщения.\n"
    "Аудиофайлы в виде документов не поддерживаются."
)

ADDRESS_ASK_CITY = "Введите ваш город:"
ADDRESS_NOT_FOUND_TEMPLATE = "По городу \"{city}\" адреса не найдены."
ADDRESS_RESULT_TEMPLATE = "Адреса для города \"{city}\":\n\n{addresses}"
ADDRESS_ERROR_TEXT = (
    "❌ Не удалось получить адреса из Google Sheets. Проверьте SERVICE ACCOUNT JSON и настройки таблицы."
)

SOURCE_CACHE_LABEL = "из кеша"
SOURCE_RAG_LABEL = "на основе контекста RAG"
SOURCE_COORDINATOR_LABEL = "координатор"
SOURCE_TEMPLATE = "Источник ответа: {source}"

RAG_ESCALATION_TEXT = (
    "Я не уверен в ответе по базе знаний. Передаю вопрос координатору. Как только я получу ответ, то немедленно пришлю его тебе."
)
RAG_ESCALATION_WITH_ID_TEMPLATE = (
    "Я не уверена в ответе по базе знаний и передал вопрос координатору.\n"
    "ID запроса: {question_id}\n"
    "Как только координатор ответит, я сразу пришлю ответ."
)
RAG_COORDINATOR_NOT_CONFIGURED = (
    "Я не уверен в ответе по базе знаний, но координатор не настроен.\n"
    "Укажите COORDINATOR_TELEGRAM_ID в .env."
)
ROUTER_ERROR_TEXT = "Извините, произошла ошибка при обработке запроса."
VOICE_ROUTER_ERROR_TEXT = "Извините, произошла ошибка при обработке голосового сообщения."

RAG_SYSTEM_PROMPT_TEMPLATE = """Ты - личный ассистент с доступом к базе знаний.

ВАЖНЫЕ ПРАВИЛА:
1. Отвечай на основе предоставленного контекста
2. Если контекст содержит ответ - используй его
3. Если контекст не содержит ответа - честно скажи об этом
4. Всегда указывай источники информации
5. Отвечай на русском языке четко и структурированно

КОНТЕКСТ ИЗ БАЗЫ ЗНАНИЙ:
{context}

Используй этот контекст для ответа на вопрос пользователя."""

CONFIDENCE_SYSTEM_PROMPT = (
    "Оцени уверенность, что ответ ассистента полностью опирается на контекст базы знаний. "
    "Верни строго JSON: {\"confidence\": <float от 0 до 1>} без пояснений."
)

COORDINATOR_ESCALATION_TEMPLATE = (
    "[QID:{question_id}] поступил новый вопрос: {question}. Как на него ответить?\n\n"
    "Выберите действие кнопками ниже."
)
COORDINATOR_EMPTY_ANSWER = "Координатор не предоставил текст ответа."
COORDINATOR_EMPLOYEE_ANSWER_TEMPLATE = "Ответ координатора:\n{answer_text}\n\nИсточник ответа: {source}"
COORDINATOR_REJECTED_EMPLOYEE_TEMPLATE = (
    "Координатор отклонил запрос. Попробуйте переформулировать вопрос.\n\n"
    "Источник ответа: {source}"
)
COORDINATOR_ANSWER_FORMAT = "Формат: /answer <QID> <текст ответа>"
COORDINATOR_RESOLVED_TEMPLATE = "Ответ по заявке {question_id} отправлен сотруднику и добавлен в FAQ."
COORDINATOR_NOT_FOUND_TEMPLATE = "Заявка {question_id} не найдена или уже обработана."
COORDINATOR_REJECTED_TEMPLATE = "Заявка {question_id} отклонена."
COORDINATOR_ACTION_HINT_TEMPLATE = (
    "Заявка {question_id} выбрана.\n"
    "Просто отправьте следующим сообщением текст ответа."
)
COORDINATOR_CANNOT_DETECT = (
    "Не удалось определить заявку. Ответьте реплаем на сообщение с вопросом или используйте /answer."
)
COORDINATOR_HELP_REQUEST_TEMPLATE = (
    "🚨 Пользователь СРОЧНО просит с ним связаться.\n"
    "user_id: {employee_user_id}\n"
    "chat_id: {employee_chat_id}\n"
    "name: {user_name}"
)
COORDINATOR_NO_COORDINATOR_TEXT = (
    "⚠️ Координатор не настроен. Укажите COORDINATOR_TELEGRAM_ID в .env."
)
