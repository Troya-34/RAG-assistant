"""
Voice Message Handler.
Handles voice messages with STT and text reply using pyTelegramBotAPI.
"""

from telebot import types
from bot import bot
from services.router import route_voice_request
from utils.logging import logger
from utils.helpers import save_file_async, cleanup_files
from prompts import (
    VOICE_TRANSCRIBED_TEMPLATE,
    VOICE_HANDLER_ERROR,
    AUDIO_NOT_SUPPORTED,
)


@bot.message_handler(content_types=['voice'])
async def handle_voice_message(message: types.Message):
    """Handle voice messages."""
    user_id = message.from_user.id
    
    logger.info(f"Voice message from user {user_id}")
    
    # Show typing indicator
    await bot.send_chat_action(message.chat.id, 'typing')
    
    voice_file_path = None
    try:
        # Download voice message
        file_info = await bot.get_file(message.voice.file_id)
        voice_bytes = await bot.download_file(file_info.file_path)
        
        # Save to temporary file
        voice_file_path = await save_file_async(voice_bytes, "ogg")
        
        logger.debug(f"Voice file saved: {voice_file_path}")
        
        # Process voice request
        response = await route_voice_request(user_id, voice_file_path, chat_id=message.chat.id)

        # If routing failed, return a safe error message
        if response.get("error"):
            await bot.send_message(
                message.chat.id,
                response.get(
                    "text",
                    "❌ Произошла ошибка при обработке голосового сообщения."
                ),
                parse_mode=None
            )
            return
        
        # Send transcription if available
        transcription = response.get("transcription")
        if transcription:
            await bot.send_message(
                message.chat.id,
                VOICE_TRANSCRIBED_TEMPLATE.format(transcription=transcription),
                parse_mode=None
            )
        
        # Send text response
        source = response.get("source")
        text_to_send = response.get("text", "")
        if source:
            text_to_send = f"{source}\n\n{text_to_send}"
        await bot.send_message(message.chat.id, text_to_send, parse_mode=None)
    
    except Exception as e:
        logger.error(f"Error handling voice message: {e}", exc_info=True)
        await bot.send_message(
            message.chat.id,
            VOICE_HANDLER_ERROR,
            parse_mode=None
        )
    
    finally:
        # Cleanup temporary files
        cleanup_files(voice_file_path)


@bot.message_handler(content_types=['audio'])
async def handle_audio_message(message: types.Message):
    """Handle audio files (similar to voice)."""
    await bot.send_message(
        message.chat.id,
        AUDIO_NOT_SUPPORTED
    )
