"""
Voice Message Handler.
Handles voice messages with STT and text reply using pyTelegramBotAPI.
"""

import time

from telebot import types
from bot import bot
from db_logger import get_database_logger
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
    username = (
        message.from_user.username
        or message.from_user.first_name
        or ""
    )
    db_logger = get_database_logger()
    
    logger.info(f"Voice message from user {user_id}")
    
    # Показываем индикатор набора текста
    await bot.send_chat_action(message.chat.id, 'typing')
    
    voice_file_path = None
    try:
        # Скачиваем голосовое сообщение
        file_info = await bot.get_file(message.voice.file_id)
        voice_bytes = await bot.download_file(file_info.file_path)
        
        # Сохраняем во временный файл
        voice_file_path = await save_file_async(voice_bytes, "ogg")
        
        logger.debug(f"Voice file saved: {voice_file_path}")
        
        # Обрабатываем голосовой запрос
        start_time = time.time()
        response = await route_voice_request(user_id, voice_file_path, chat_id=message.chat.id)
        response_time_ms = int((time.time() - start_time) * 1000)

        # Если маршрутизация не удалась, возвращаем безопасное сообщение об ошибке
        if response.get("error"):
            await bot.send_message(
                message.chat.id,
                response.get(
                    "text",
                    "❌ Произошла ошибка при обработке голосового сообщения."
                ),
                parse_mode=None
            )
            db_logger.log_interaction(
                query=response.get("transcription", "[voice]"),
                response=response.get("text", ""),
                source="voice_error",
                user_id=user_id,
                username=username,
                from_cache=False,
                response_time_ms=response_time_ms
            )
            return
        
        # Отправляем расшифровку, если она есть
        transcription = response.get("transcription")
        if transcription:
            await bot.send_message(
                message.chat.id,
                VOICE_TRANSCRIBED_TEMPLATE.format(transcription=transcription),
                parse_mode=None
            )
        
        # Отправляем текстовый ответ
        source = response.get("source")
        text_to_send = response.get("text", "")
        if source:
            text_to_send = f"{source}\n\n{text_to_send}"
        await bot.send_message(message.chat.id, text_to_send, parse_mode=None)
        source_text = source or "unknown"
        from_cache = "кеш" in source_text.lower()
        db_logger.log_interaction(
            query=response.get("transcription", "[voice]"),
            response=response.get("text", ""),
            source=source_text,
            user_id=user_id,
            username=username,
            from_cache=from_cache,
            response_time_ms=response_time_ms
        )
    
    except Exception as e:
        logger.error(f"Error handling voice message: {e}", exc_info=True)
        await bot.send_message(
            message.chat.id,
            VOICE_HANDLER_ERROR,
            parse_mode=None
        )
    
    finally:
        # Удаляем временные файлы
        cleanup_files(voice_file_path)


@bot.message_handler(content_types=['audio'])
async def handle_audio_message(message: types.Message):
    """Handle audio files (similar to voice)."""
    await bot.send_message(
        message.chat.id,
        AUDIO_NOT_SUPPORTED
    )
