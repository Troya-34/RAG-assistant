"""
Request Router.
Routes different types of requests to appropriate handlers.
"""

from typing import Dict, Any, Optional
from pathlib import Path

from services.openai_client import openai_client
from services.stt import transcribe_voice_message
from services.coordinator import escalate_question_to_coordinator
from cache.response_cache import response_cache
from utils.logging import logger
from utils.helpers import user_sessions
from config import BotMode, RAG_CONFIDENCE_THRESHOLD
from prompts import (
    RAG_ESCALATION_WITH_ID_TEMPLATE,
    RAG_COORDINATOR_NOT_CONFIGURED,
    ROUTER_ERROR_TEXT,
    VOICE_ROUTER_ERROR_TEXT,
    SOURCE_CACHE_LABEL,
    SOURCE_RAG_LABEL,
    SOURCE_TEMPLATE,
)


async def route_text_request(
    user_id: int,
    text: str,
    mode: Optional[str] = None,
    chat_id: Optional[int] = None
) -> Dict[str, Any]:
    """
    Route text request to appropriate handler.
    
    Args:
        user_id: User ID
        text: User's text message
        mode: Bot mode (text, rag, etc.)
    
    Returns:
        Response dictionary with 'text' and optional metadata
    """
    try:
        # Бот работает в единственном режиме RAG.
        mode = BotMode.RAG
        
        # Берём снимок истории диалога (не мутируем общий список in-place)
        history = list(user_sessions.get_history(user_id))
        messages = history + [{"role": "user", "content": text}]
        
        # Маршрутизируем по режиму
        if mode == BotMode.RAG:
            cached_answer = response_cache.get(text, mode=BotMode.RAG)
            if cached_answer:
                logger.info(f"RAG cache hit for user {user_id}")
                response_text = cached_answer
                source = SOURCE_CACHE_LABEL
            else:
            # Используем RAG для запросов к базе знаний
                from rag.query import query_knowledge_base_with_confidence
                rag_result = await query_knowledge_base_with_confidence(
                    text,
                    history,
                    threshold=RAG_CONFIDENCE_THRESHOLD
                )

                if rag_result.get("needs_human"):
                    target_chat_id = chat_id if chat_id is not None else user_id
                    question_id = await escalate_question_to_coordinator(
                        employee_chat_id=target_chat_id,
                        employee_user_id=user_id,
                        question=text
                    )
                    if question_id:
                        response_text = RAG_ESCALATION_WITH_ID_TEMPLATE.format(question_id=question_id)
                    else:
                        response_text = RAG_COORDINATOR_NOT_CONFIGURED
                    source = None
                else:
                    response_text = rag_result["text"]
                    response_cache.set(text, response_text, mode=BotMode.RAG)
                    source = SOURCE_RAG_LABEL
        else:
            # Стандартный ответ GPT
            response_text = await openai_client.generate_text_response(messages)
            source = None
        
        # Один раз добавляем сообщение пользователя в историю
        user_sessions.add_message(user_id, "user", text)

        # Добавляем ответ ассистента в историю
        user_sessions.add_message(user_id, "assistant", response_text)
        
        logger.info(f"Text request processed for user {user_id}")
        return {
            "text": response_text,
            "source": SOURCE_TEMPLATE.format(source=source) if source else None,
            "mode": mode
        }
        
    except Exception as e:
        logger.error(f"Error routing text request: {e}")
        return {
            "text": ROUTER_ERROR_TEXT,
            "error": str(e)
        }


async def route_voice_request(
    user_id: int,
    voice_path: Path,
    chat_id: Optional[int] = None
) -> Dict[str, Any]:
    """
    Route voice request: transcribe and process.
    
    Args:
        user_id: User ID
        voice_path: Path to voice message file
    
    Returns:
        Response dictionary with 'text' and 'transcription'
    """
    try:
        # Расшифровываем голос в текст
        logger.debug(f"Transcribing voice for user {user_id}")
        transcription = await transcribe_voice_message(voice_path)
        
        # Обрабатываем как текстовый запрос
        text_response = await route_text_request(user_id, transcription, chat_id=chat_id)
        
        logger.info(f"Voice request processed for user {user_id}")
        return {
            "text": text_response["text"],
            "transcription": transcription,
            "source": text_response.get("source")
        }
        
    except Exception as e:
        logger.error(f"Error routing voice request: {e}")
        return {
            "text": VOICE_ROUTER_ERROR_TEXT,
            "error": str(e)
        }



