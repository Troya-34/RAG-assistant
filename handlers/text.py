"""
Text Message Handler.
Handles regular text messages from users using pyTelegramBotAPI.
"""

from telebot import types
from bot import bot
from services.router import route_text_request
from tools.google_sheets_addresses import get_addresses_by_city
from utils.logging import logger
from utils.helpers import user_sessions
from config import TELEGRAM_MESSAGE_LIMIT
from prompts import (
    TEXT_HANDLER_ERROR,
    ADDRESS_ASK_CITY,
    ADDRESS_NOT_FOUND_TEMPLATE,
    ADDRESS_ERROR_TEXT,
)


async def _send_addresses_in_chunks(chat_id: int, city: str, addresses: list[str]) -> None:
    """Send address list split into Telegram-safe message chunks."""
    header = f'Адреса для города "{city}":\n\n'
    chunk = header

    for address in addresses:
        line = f"• {address}\n"
        if len(chunk) + len(line) > TELEGRAM_MESSAGE_LIMIT:
            await bot.send_message(chat_id, chunk.rstrip(), parse_mode=None)
            chunk = line
        else:
            chunk += line

    if chunk.strip():
        await bot.send_message(chat_id, chunk.rstrip(), parse_mode=None)


@bot.message_handler(commands=['adress'])
async def cmd_adress(message: types.Message):
    """Ask user for city to find addresses."""
    user_id = message.from_user.id
    user_sessions.set_pending_city_request(user_id)
    await bot.send_message(message.chat.id, ADDRESS_ASK_CITY)


@bot.message_handler(func=lambda message: message.content_type == 'text' and not message.text.startswith('/'))
async def handle_text_message(message: types.Message):
    """Handle regular text messages."""
    user_id = message.from_user.id
    text = message.text
    
    logger.info(f"Text message from user {user_id}: {text[:50]}...")
    
    # Show typing indicator
    await bot.send_chat_action(message.chat.id, 'typing')
    
    try:
        # /adress flow: user should send city in next message
        if user_sessions.has_pending_city_request(user_id):
            city = text.strip()
            user_sessions.clear_pending_city_request(user_id)

            try:
                addresses = await get_addresses_by_city(city)
                if not addresses:
                    await bot.send_message(
                        message.chat.id,
                        ADDRESS_NOT_FOUND_TEMPLATE.format(city=city),
                        parse_mode=None
                    )
                    return

                await _send_addresses_in_chunks(message.chat.id, city, addresses)
                return
            except Exception as e:
                logger.error(f"Error in /adress flow: {e}", exc_info=True)
                await bot.send_message(message.chat.id, ADDRESS_ERROR_TEXT, parse_mode=None)
                return

        # Route request
        response = await route_text_request(user_id, text, chat_id=message.chat.id)
        source = response.get("source")
        text_to_send = response["text"] if not source else f"{source}\n\n{response['text']}"
        await bot.send_message(message.chat.id, text_to_send, parse_mode=None)
    
    except Exception as e:
        logger.error(f"Error handling text message: {e}", exc_info=True)
        await bot.send_message(
            message.chat.id,
            TEXT_HANDLER_ERROR,
            parse_mode=None
        )
