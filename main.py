"""
Main Entry Point.
Starts the Telegram bot using pyTelegramBotAPI.
"""

import asyncio
import sys

from bot import bot
from db_logger import init_database_logger
from utils.logging import logger


async def setup_bot():
    """Setup bot with handlers and initialize RAG if needed."""
    logger.info("Bot starting up...")
    init_database_logger("logs.db")
    logger.info("Database logger initialized: logs.db")
    
    # Импортируем handlers (они регистрируются через декораторы)
    try:
        from handlers import start, coordinator, text, voice
        logger.info("Handlers imported successfully")
    except Exception as e:
        logger.error(f"Error importing handlers: {e}", exc_info=True)
        raise
    
    # Инициализируем RAG-индекс, если есть документы
    try:
        from rag.index import vector_index
        from config import DOCUMENTS_DIR, RAG_FORCE_REINDEX_ON_START
        
        # Проверяем, есть ли файлы в директории документов
        docs = list(DOCUMENTS_DIR.glob('*'))
        docs = [d for d in docs if d.is_file() and d.suffix in ['.pdf', '.txt', '.md']]
        
        if docs:
            logger.info(f"Found {len(docs)} documents, indexing...")
            # На Windows принудительная переиндексация может падать при блокировке SQLite.
            # Оставляем это настраиваемым; по умолчанию безопасная инкрементальная индексация.
            count = vector_index.index_documents_directory(
                force_reindex=RAG_FORCE_REINDEX_ON_START
            )
            logger.info(f"Indexed {count} document chunks")
        else:
            logger.info("No documents found in data/documents/")
    
    except Exception as e:
        logger.warning(f"Could not initialize RAG index: {e}")
    
    try:
        bot_info = await bot.get_me()
        logger.info(f"Bot started: @{bot_info.username}")
    except Exception as e:
        logger.error(f"Could not get bot info: {e}")


async def shutdown_bot():
    """Actions to perform on bot shutdown."""
    logger.info("Bot shutting down...")
    try:
        await bot.close_session()
    except:
        pass
    logger.info("Bot shutdown complete")


async def main():
    """Main function to run the bot."""
    try:
        # Подготавливаем бота
        await setup_bot()
        
        # Запускаем polling
        logger.info("Starting bot polling...")
        await bot.infinity_polling(
            timeout=10,
            skip_pending=True
        )
        
    except KeyboardInterrupt:
        logger.info("Bot stopped by user (Ctrl+C)")
    except Exception as e:
        logger.error(f"Fatal error: {e}", exc_info=True)
        sys.exit(1)
    finally:
        await shutdown_bot()


if __name__ == "__main__":
    try:
        logger.info("="*60)
        logger.info("Personal Assistant Bot - Starting")
        logger.info("="*60)
        asyncio.run(main())
    except KeyboardInterrupt:
        logger.info("Bot stopped")
    except Exception as e:
        logger.error(f"Startup error: {e}", exc_info=True)
