"""
OpenAI Client for the Personal Assistant Bot.
Provides methods for text generation and STT.
"""

from typing import List, Dict
from openai import AsyncOpenAI
from pathlib import Path

from config import (
    OPENAI_API_KEY,
    OPENAI_BASE_URL,
    GPT_MODEL,
    WHISPER_MODEL,
    TEMPERATURE,
    MAX_TOKENS
)
from utils.logging import logger


class OpenAIClient:
    """Async client for OpenAI API operations."""
    
    def __init__(self):
        """Initialize the OpenAI client."""
        self.client = AsyncOpenAI(
            api_key=OPENAI_API_KEY,
            base_url=OPENAI_BASE_URL
        )
        logger.info(f"OpenAI client initialized: {OPENAI_BASE_URL}")
    
    async def generate_text_response(
        self,
        messages: List[Dict[str, str]],
        model: str = GPT_MODEL,
        temperature: float = TEMPERATURE,
        max_tokens: int = MAX_TOKENS
    ) -> str:
        """
        Generate text response using GPT model.
        
        Args:
            messages: List of message dictionaries with 'role' and 'content'
            model: Model to use
            temperature: Response randomness (0-2)
            max_tokens: Maximum tokens in response
        
        Returns:
            Generated text response
        """
        try:
            logger.debug(f"Generating text response with {model}")
            response = await self.client.chat.completions.create(
                model=model,
                messages=messages,
                temperature=temperature,
                max_tokens=max_tokens
            )
            
            result = response.choices[0].message.content
            logger.info(f"Generated response: {len(result)} characters")
            return result
            
        except Exception as e:
            logger.error(f"Error generating text response: {e}")
            raise
    
    async def transcribe_audio(
        self,
        audio_file_path: Path,
        model: str = WHISPER_MODEL
    ) -> str:
        """
        Transcribe audio file to text using Whisper.
        
        Args:
            audio_file_path: Path to audio file
            model: Whisper model to use
        
        Returns:
            Transcribed text
        """
        try:
            logger.debug(f"Transcribing audio: {audio_file_path}")
            
            with open(audio_file_path, "rb") as audio_file:
                response = await self.client.audio.transcriptions.create(
                    model=model,
                    file=audio_file,
                    response_format="text"
                )
            
            logger.info(f"Audio transcribed: {len(response)} characters")
            return response
            
        except Exception as e:
            logger.error(f"Error transcribing audio: {e}")
            raise
    
# Глобальный экземпляр клиента
openai_client = OpenAIClient()

