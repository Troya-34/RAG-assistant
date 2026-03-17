"""
Start and Help Command Handlers.
Handles /start and /help commands using pyTelegramBotAPI.
"""

from telebot import types
from bot import bot
from services.coordinator import notify_urgent_help_request
from utils.logging import logger
from utils.helpers import user_sessions
from config import DEFAULT_MODE
from prompts import (
    WELCOME_TEXT_TEMPLATE,
    HELP_TEXT,
    RESET_HISTORY_TEXT,
    STATS_ERROR_TEXT,
    STATS_ERROR_TEMPLATE,
    STATS_TEXT_TEMPLATE,
    KB_READY_TEXT,
    KB_EMPTY_TEXT,
    COORDINATOR_NO_COORDINATOR_TEXT,
)


@bot.message_handler(commands=['start'])
async def cmd_start(message: types.Message):
    """Handle /start command."""
    user_id = message.from_user.id
    user_name = message.from_user.first_name
    
    logger.info(f"User {user_id} started the bot")
    
    # Initialize user session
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
        
        stats = get_knowledge_base_stats()
        
        if "error" in stats:
            await bot.send_message(
                message.chat.id,
                STATS_ERROR_TEMPLATE.format(error=stats["error"])
            )
            return
        
        total_docs = stats.get("total_documents", 0)
        persist_dir = stats.get("persist_directory", "N/A")
        
        status_text = KB_READY_TEXT if total_docs > 0 else KB_EMPTY_TEXT
        stats_text = STATS_TEXT_TEMPLATE.format(
            total_docs=total_docs,
            persist_dir=persist_dir,
            status_text=status_text,
        )
        
        await bot.send_message(message.chat.id, stats_text)
        
    except Exception as e:
        logger.error(f"Error getting stats: {e}")
        await bot.send_message(
            message.chat.id,
            STATS_ERROR_TEXT
        )
