"""
RAG Query Handler.
Handles queries against the knowledge base with context-aware responses.
"""

import json
from typing import List, Dict, Optional, Any

from rag.index import vector_index
from services.openai_client import openai_client
from utils.logging import logger
from config import RAG_TOP_K
from prompts import (
    RAG_SYSTEM_PROMPT_TEMPLATE,
    CONFIDENCE_SYSTEM_PROMPT,
    RAG_ESCALATION_TEXT,
)


async def query_knowledge_base(
    query: str,
    conversation_history: Optional[List[Dict]] = None
) -> str:
    """
    Query the knowledge base and generate response.
    
    Args:
        query: User's query
        conversation_history: Previous conversation messages
    
    Returns:
        Generated response based on retrieved context
    """
    result = await query_knowledge_base_with_confidence(query, conversation_history)
    return result["text"]


async def query_knowledge_base_with_confidence(
    query: str,
    conversation_history: Optional[List[Dict]] = None,
    threshold: float = 0.85
) -> Dict[str, Any]:
    """
    Query knowledge base and estimate confidence in the final answer.

    Returns:
        {
            "text": str,
            "confidence": float,
            "needs_human": bool
        }
    """
    try:
        logger.debug(f"Searching knowledge base for: {query}")
        results = vector_index.similarity_search_with_score(query, k=RAG_TOP_K)

        if not results:
            logger.warning("No relevant documents found, forcing human handoff")
            return {
                "text": RAG_ESCALATION_TEXT,
                "confidence": 0.0,
                "needs_human": True
            }

        context = _prepare_context(results)
        response = await _generate_rag_response(
            query=query,
            context=context,
            conversation_history=conversation_history
        )
        if _looks_like_no_context_answer(response):
            logger.info("RAG answer indicates missing KB context; forcing human handoff")
            return {
                "text": RAG_ESCALATION_TEXT,
                "confidence": 0.0,
                "needs_human": True
            }

        confidence = await _estimate_confidence(query=query, context=context, answer=response)
        needs_human = confidence < threshold

        if needs_human:
            logger.info(
                f"RAG confidence {confidence:.2f} below threshold {threshold:.2f}; human handoff required"
            )
            return {
                "text": RAG_ESCALATION_TEXT,
                "confidence": confidence,
                "needs_human": True
            }

        return {
            "text": response,
            "confidence": confidence,
            "needs_human": False
        }

    except Exception as e:
        logger.error(f"Error querying knowledge base with confidence: {e}")
        return {
            "text": RAG_ESCALATION_TEXT,
            "confidence": 0.0,
            "needs_human": True
        }


def _prepare_context(results: List[tuple]) -> str:
    """
    Prepare context from search results.
    
    Args:
        results: List of (document, score) tuples
    
    Returns:
        Formatted context string
    """
    context_parts = []
    
    for i, (doc, score) in enumerate(results, 1):
        source = doc.metadata.get('source', 'Unknown')
        content = doc.page_content.strip()
        
        context_parts.append(
            f"[Источник {i}: {source}]\n{content}\n"
        )
    
    return "\n".join(context_parts)


async def _generate_rag_response(
    query: str,
    context: str,
    conversation_history: Optional[List[Dict]] = None
) -> str:
    """
    Generate response using RAG context.
    
    Args:
        query: User's query
        context: Retrieved context from knowledge base
        conversation_history: Previous conversation
    
    Returns:
        Generated response
    """
    # Подготавливаем сообщения
    messages = [
        {
            "role": "system",
            "content": RAG_SYSTEM_PROMPT_TEMPLATE.format(context=context)
        }
    ]
    
    # Добавляем историю диалога, если она есть
    if conversation_history:
        # Ограничиваем историю, чтобы не упереться в лимиты токенов
        recent_history = conversation_history[-6:]  # Last 3 exchanges
        messages.extend(recent_history)
    
    # Добавляем текущий запрос
    messages.append({
        "role": "user",
        "content": query
    })
    
    # Генерируем ответ
    response = await openai_client.generate_text_response(messages)
    
    return response


async def _estimate_confidence(query: str, context: str, answer: str) -> float:
    """
    Ask model to estimate confidence (0..1) for answer grounded in RAG context.
    """
    system_message = {
        "role": "system",
        "content": CONFIDENCE_SYSTEM_PROMPT
    }
    user_message = {
        "role": "user",
        "content": (
            f"Вопрос:\n{query}\n\n"
            f"Контекст:\n{context}\n\n"
            f"Ответ ассистента:\n{answer}"
        )
    }

    try:
        raw = await openai_client.generate_text_response(
            [system_message, user_message],
            temperature=0.0,
            max_tokens=80
        )
        cleaned = raw.strip()
        if cleaned.startswith("```"):
            cleaned = cleaned.strip("`")
            cleaned = cleaned.replace("json", "", 1).strip()
        parsed = json.loads(cleaned)
        confidence = float(parsed.get("confidence", 0.0))
        confidence = max(0.0, min(1.0, confidence))
        return confidence
    except Exception as e:
        logger.warning(f"Could not parse confidence score, defaulting to 0.5: {e}")
        return 0.5


def _looks_like_no_context_answer(answer: str) -> bool:
    """
    Detect answers that explicitly say KB/context has no data.
    """
    text = " ".join((answer or "").lower().split())
    markers = [
        "в предоставленном контексте нет информации",
        "предоставленный контекст не содержит информации",
        "предоставленном контексте не содержит информации",
        "в контексте нет информации",
        "контекст не содержит информации",
        "нет информации в контексте",
        "не найдено в базе знаний",
        "база знаний не содержит",
        "к сожалению, в предоставленном контексте",
        "к сожалению, предоставленный контекст",
        "не могу найти в контексте",
        "нет данных по этому вопросу",
        "рекомендуется обратиться",
    ]
    return any(marker in text for marker in markers)


async def add_document_to_knowledge_base(file_path: str) -> dict:
    """
    Add a document to the knowledge base.
    
    Args:
        file_path: Path to document file
    
    Returns:
        Dictionary with status and details
    """
    try:
        from pathlib import Path
        from rag.loader import document_loader
        
        # Загружаем документ
        file_path = Path(file_path)
        documents = document_loader.load_document(file_path)
        
        # Добавляем в индекс
        vector_index.add_documents(documents)
        
        logger.info(f"Added {file_path.name} to knowledge base")
        
        return {
            "success": True,
            "file": file_path.name,
            "chunks": len(documents),
            "message": f"Документ {file_path.name} успешно добавлен ({len(documents)} фрагментов)"
        }
        
    except Exception as e:
        logger.error(f"Error adding document to knowledge base: {e}")
        return {
            "success": False,
            "error": str(e),
            "message": f"Ошибка при добавлении документа: {e}"
        }


def get_knowledge_base_stats() -> dict:
    """
    Get statistics about the knowledge base.
    
    Returns:
        Dictionary with statistics
    """
    return vector_index.get_stats()

