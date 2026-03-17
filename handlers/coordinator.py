"""
Coordinator message handlers for human-in-the-loop RAG workflow.
"""

from telebot import types

from bot import bot
from config import COORDINATOR_TELEGRAM_ID
from services.coordinator import (
    parse_question_id_from_text,
    get_question_id_from_reply,
    has_pending_questions,
    resolve_question,
    reject_question,
)
from utils.logging import logger
from prompts import (
    COORDINATOR_ANSWER_FORMAT,
    COORDINATOR_RESOLVED_TEMPLATE,
    COORDINATOR_NOT_FOUND_TEMPLATE,
    COORDINATOR_CANNOT_DETECT,
    COORDINATOR_ACTION_HINT_TEMPLATE,
    COORDINATOR_REJECTED_TEMPLATE,
)

COORDINATOR_AWAITING_ANSWER = {}


def _is_coordinator_message(message: types.Message) -> bool:
    if not COORDINATOR_TELEGRAM_ID:
        return False
    return message.from_user and message.from_user.id == COORDINATOR_TELEGRAM_ID


@bot.callback_query_handler(func=lambda call: call.data and call.data.startswith("coord_"))
async def handle_coordinator_buttons(call: types.CallbackQuery):
    """Handle inline buttons in coordinator escalation messages."""
    if not COORDINATOR_TELEGRAM_ID or not call.from_user or call.from_user.id != COORDINATOR_TELEGRAM_ID:
        return

    data = call.data or ""
    action, _, question_id = data.partition(":")
    question_id = question_id.strip()
    if not question_id:
        await bot.answer_callback_query(call.id, "Не удалось определить заявку.")
        return

    if action == "coord_answer":
        COORDINATOR_AWAITING_ANSWER[call.from_user.id] = question_id
        await bot.answer_callback_query(call.id, "Введите ответ координатора")
        await bot.send_message(
            call.message.chat.id,
            COORDINATOR_ACTION_HINT_TEMPLATE.format(question_id=question_id),
            parse_mode=None,
        )
        return

    if action == "coord_reject":
        ok = await reject_question(question_id)
        await bot.answer_callback_query(call.id, "Заявка отклонена" if ok else "Заявка не найдена")
        await bot.send_message(
            call.message.chat.id,
            COORDINATOR_REJECTED_TEMPLATE.format(question_id=question_id)
            if ok
            else COORDINATOR_NOT_FOUND_TEMPLATE.format(question_id=question_id),
            parse_mode=None,
        )
        return


@bot.message_handler(commands=['answer'], func=_is_coordinator_message)
async def cmd_answer(message: types.Message):
    """
    Coordinator command format:
    /answer <QID> <answer text>
    """
    if not COORDINATOR_TELEGRAM_ID:
        return

    args = message.text.split(maxsplit=2)
    if len(args) < 3:
        await bot.send_message(
            message.chat.id,
            COORDINATOR_ANSWER_FORMAT
        )
        return

    question_id = args[1].strip()
    answer_text = args[2].strip()
    ok = await resolve_question(question_id, answer_text)
    if ok:
        await bot.send_message(
            message.chat.id,
            COORDINATOR_RESOLVED_TEMPLATE.format(question_id=question_id)
        )
    else:
        await bot.send_message(
            message.chat.id,
            COORDINATOR_NOT_FOUND_TEMPLATE.format(question_id=question_id)
        )


@bot.message_handler(
    func=lambda message: _is_coordinator_message(message)
    and has_pending_questions()
    and message.content_type == 'text'
    and not message.text.startswith('/')
)
async def handle_coordinator_text(message: types.Message):
    """
    Free-text coordinator replies:
    - preferred: reply to bot escalation message
    - fallback: if only one pending question exists, use it
    """
    question_id = COORDINATOR_AWAITING_ANSWER.pop(message.from_user.id, None)

    if not question_id and message.reply_to_message and message.reply_to_message.text:
        question_id = parse_question_id_from_text(message.reply_to_message.text)
        if not question_id:
            question_id = get_question_id_from_reply(message.reply_to_message.message_id)

    if not question_id:
        await bot.send_message(
            message.chat.id,
            COORDINATOR_CANNOT_DETECT
        )
        return

    ok = await resolve_question(question_id, message.text)
    if ok:
        await bot.send_message(
            message.chat.id,
            COORDINATOR_RESOLVED_TEMPLATE.format(question_id=question_id)
        )
    else:
        await bot.send_message(
            message.chat.id,
            COORDINATOR_NOT_FOUND_TEMPLATE.format(question_id=question_id)
        )
    logger.info(f"Coordinator resolved question {question_id}")
