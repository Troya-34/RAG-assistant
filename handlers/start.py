"""
Start and Help Command Handlers.
Handles /start and /help commands using pyTelegramBotAPI.
"""

from telebot import types
from bot import bot
from db_logger import get_database_logger
from services.coordinator import notify_urgent_help_request
from utils.logging import logger
from utils.helpers import user_sessions
from config import DEFAULT_MODE, GPT_MODEL
from cache.response_cache import response_cache
from prompts import (
    WELCOME_TEXT_TEMPLATE,
    HELP_TEXT,
    RESET_HISTORY_TEXT,
    STATS_ERROR_TEXT,
    STATS_ERROR_TEMPLATE,
    LOGS_EXPORT_ERROR_TEXT,
    STATS_TEXT_TEMPLATE,
    COORDINATOR_NO_COORDINATOR_TEXT,
)


@bot.message_handler(commands=['start'])
async def cmd_start(message: types.Message):
    """Handle /start command."""
    user_id = message.from_user.id
    user_name = message.from_user.first_name
    
    logger.info(f"User {user_id} started the bot")
    
    # Инициализируем пользовательскую сессию
    user_sessions.set_mode(user_id, DEFAULT_MODE)
    
    welcome_text = WELCOME_TEXT_TEMPLATE.format(user_name=user_name)
    
    await bot.send_message(message.chat.id, welcome_text)


@bot.message_handler(commands=['help'])
async def cmd_help(message: types.Message):
    """Handle /help command."""
    user_id = message.from_user.id
    logger.info(f"User {user_id} requested help")
    user_name = message.from_user.first_name or ""
    sent = await notify_urgent_help_request(
        employee_chat_id=message.chat.id,
        employee_user_id=user_id,
        user_name=user_name,
    )
    await bot.send_message(
        message.chat.id,
        HELP_TEXT if sent else COORDINATOR_NO_COORDINATOR_TEXT,
        parse_mode=None,
    )


@bot.message_handler(commands=['reset'])
async def cmd_reset(message: types.Message):
    """Handle /reset command - clear conversation history."""
    user_id = message.from_user.id
    
    user_sessions.clear_history(user_id)
    logger.info(f"User {user_id} cleared conversation history")
    
    await bot.send_message(
        message.chat.id,
        RESET_HISTORY_TEXT
    )


@bot.message_handler(commands=['stats'])
async def cmd_stats(message: types.Message):
    """Handle /stats command - show knowledge base statistics."""
    user_id = message.from_user.id
    logger.info(f"User {user_id} requested stats")
    
    try:
        from rag.query import get_knowledge_base_stats
        
        kb_stats = get_knowledge_base_stats()
        log_stats = get_database_logger().get_stats()
        
        if "error" in kb_stats:
            await bot.send_message(
                message.chat.id,
                STATS_ERROR_TEMPLATE.format(error=kb_stats["error"])
            )
            return
        
        total_docs = kb_stats.get("total_documents", 0)
        cache_records = len(response_cache._data)
        stats_text = STATS_TEXT_TEMPLATE.format(
            total_docs=total_docs,
            llm_model=GPT_MODEL,
            cache_records=cache_records,
            total_logs=log_stats.get("total_logs", 0),
            cache_hits=log_stats.get("cache_hits", 0),
            unique_users=log_stats.get("unique_users", 0),
            avg_response_time_ms=log_stats.get("avg_response_time_ms", 0),
        )
        
        await bot.send_message(message.chat.id, stats_text)
        
    except Exception as e:
        logger.error(f"Error getting stats: {e}")
        await bot.send_message(
            message.chat.id,
            STATS_ERROR_TEXT
        )


@bot.message_handler(commands=['logs'])
async def cmd_logs(message: types.Message):
    """Handle /logs command - export and send logs CSV."""
    user_id = message.from_user.id
    logger.info(f"User {user_id} requested logs export")

    try:
        csv_path = get_database_logger().export_to_csv("interaction_logs.csv")
        with open(csv_path, "rb") as csv_file:
            await bot.send_document(
                message.chat.id,
                csv_file,
                caption="Логи взаимодействий (CSV)"
            )
    except Exception as e:
        logger.error(f"Error exporting logs: {e}", exc_info=True)
        await bot.send_message(
            message.chat.id,
            LOGS_EXPORT_ERROR_TEXT,
            parse_mode=None
        )
