"""
Coordinator escalation workflow for low-confidence RAG answers.
"""

from pathlib import Path
from typing import Optional, Dict
import uuid

from bot import bot
from telebot import types
from config import COORDINATOR_TELEGRAM_ID, DOCUMENTS_DIR
from rag.loader import document_loader
from rag.index import vector_index
from cache.response_cache import response_cache
from utils.logging import logger
from prompts import (
    COORDINATOR_ESCALATION_TEMPLATE,
    COORDINATOR_EMPTY_ANSWER,
    COORDINATOR_EMPLOYEE_ANSWER_TEMPLATE,
    COORDINATOR_REJECTED_EMPLOYEE_TEMPLATE,
    COORDINATOR_HELP_REQUEST_TEMPLATE,
    SOURCE_COORDINATOR_LABEL,
)


PENDING_QUESTIONS: Dict[str, dict] = {}
COORDINATOR_MESSAGE_TO_QUESTION: Dict[int, str] = {}


def _dynamic_faq_path() -> Path:
    return DOCUMENTS_DIR / "FAQ_dynamic.txt"


async def escalate_question_to_coordinator(
    employee_chat_id: int,
    employee_user_id: int,
    question: str
) -> Optional[str]:
    """
    Send low-confidence RAG question to coordinator and return question_id.
    """
    if not COORDINATOR_TELEGRAM_ID:
        logger.warning("COORDINATOR_TELEGRAM_ID is not set; escalation skipped")
        return None

    question_id = uuid.uuid4().hex[:8].upper()
    message_text = COORDINATOR_ESCALATION_TEMPLATE.format(
        question_id=question_id,
        question=question,
    )

    keyboard = types.InlineKeyboardMarkup()
    keyboard.add(
        types.InlineKeyboardButton(text="Ответить", callback_data=f"coord_answer:{question_id}"),
        types.InlineKeyboardButton(text="Отклонить", callback_data=f"coord_reject:{question_id}"),
    )

    sent = await bot.send_message(COORDINATOR_TELEGRAM_ID, message_text, reply_markup=keyboard)
    PENDING_QUESTIONS[question_id] = {
        "employee_chat_id": employee_chat_id,
        "employee_user_id": employee_user_id,
        "question": question,
    }
    COORDINATOR_MESSAGE_TO_QUESTION[sent.message_id] = question_id
    logger.info(f"Escalated question {question_id} to coordinator")
    return question_id


async def notify_urgent_help_request(
    employee_chat_id: int,
    employee_user_id: int,
    user_name: str = "",
) -> bool:
    """Send urgent help request to coordinator from /help command."""
    if not COORDINATOR_TELEGRAM_ID:
        logger.warning("COORDINATOR_TELEGRAM_ID is not set; urgent help request skipped")
        return False

    text = COORDINATOR_HELP_REQUEST_TEMPLATE.format(
        employee_user_id=employee_user_id,
        employee_chat_id=employee_chat_id,
        user_name=user_name or "unknown",
    )
    await bot.send_message(COORDINATOR_TELEGRAM_ID, text, parse_mode=None)
    return True


def get_question_id_from_reply(reply_message_id: Optional[int]) -> Optional[str]:
    if not reply_message_id:
        return None
    return COORDINATOR_MESSAGE_TO_QUESTION.get(reply_message_id)


def get_latest_pending_question_id() -> Optional[str]:
    if not PENDING_QUESTIONS:
        return None
    return next(reversed(PENDING_QUESTIONS))


def has_pending_questions() -> bool:
    return bool(PENDING_QUESTIONS)


def parse_question_id_from_text(text: str) -> Optional[str]:
    marker = "[QID:"
    if marker not in text:
        return None
    try:
        start = text.index(marker) + len(marker)
        end = text.index("]", start)
        return text[start:end].strip()
    except ValueError:
        return None


async def resolve_question(question_id: str, coordinator_answer: str) -> bool:
    """
    Send coordinator answer to employee and add Q/A to dynamic FAQ + vector index.
    """
    item = PENDING_QUESTIONS.get(question_id)
    if not item:
        return False

    question = item["question"]
    employee_chat_id = item["employee_chat_id"]

    answer_text = coordinator_answer.strip()
    if not answer_text:
        answer_text = COORDINATOR_EMPTY_ANSWER

    try:
        response_cache.set(question, answer_text, mode="rag")
        await bot.send_message(
            employee_chat_id,
            COORDINATOR_EMPLOYEE_ANSWER_TEMPLATE.format(
                source=SOURCE_COORDINATOR_LABEL,
                answer_text=answer_text
            ),
            parse_mode=None
        )

        entry = f"Вопрос: {question}\nОтвет: {answer_text}\n\n"
        faq_path = _dynamic_faq_path()
        faq_path.parent.mkdir(parents=True, exist_ok=True)
        with open(faq_path, "a", encoding="utf-8") as f:
            f.write(entry)

        # Сразу добавляем новую пару вопрос/ответ в векторный индекс.
        chunks = document_loader.load_text(entry, source=faq_path.name)
        vector_index.add_documents(chunks)
    except Exception as e:
        logger.error(f"Failed to resolve escalated question {question_id}: {e}", exc_info=True)
        return False

    # Помечаем как решённый только после успешного выполнения всех побочных действий
    PENDING_QUESTIONS.pop(question_id, None)
    stale_message_ids = [
        message_id
        for message_id, qid in COORDINATOR_MESSAGE_TO_QUESTION.items()
        if qid == question_id
    ]
    for message_id in stale_message_ids:
        COORDINATOR_MESSAGE_TO_QUESTION.pop(message_id, None)

    logger.info(f"Resolved escalated question {question_id} and updated KB")
    return True


async def reject_question(question_id: str) -> bool:
    """
    Reject escalated question and notify employee.
    """
    item = PENDING_QUESTIONS.get(question_id)
    if not item:
        return False

    employee_chat_id = item["employee_chat_id"]
    try:
        await bot.send_message(
            employee_chat_id,
            COORDINATOR_REJECTED_EMPLOYEE_TEMPLATE.format(source=SOURCE_COORDINATOR_LABEL),
            parse_mode=None
        )
    except Exception as e:
        logger.error(f"Failed to notify rejected question {question_id}: {e}", exc_info=True)
        return False

    PENDING_QUESTIONS.pop(question_id, None)
    stale_message_ids = [
        message_id
        for message_id, qid in COORDINATOR_MESSAGE_TO_QUESTION.items()
        if qid == question_id
    ]
    for message_id in stale_message_ids:
        COORDINATOR_MESSAGE_TO_QUESTION.pop(message_id, None)

    return True
