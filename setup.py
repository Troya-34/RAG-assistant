"""
Setup script for the Personal Assistant Bot.
"""

from pathlib import Path
import os
import sys


def create_env_file():
    """Create .env file from template if it doesn't exist."""
    env_file = Path(".env")
    env_example = Path(".env.example")
    
    if env_file.exists():
        print("✓ Файл .env уже существует")
        return
    
    if not env_example.exists():
        print("⚠ Файл .env.example не найден")
        return
    
    # Копируем шаблон в .env
    content = env_example.read_text()
    env_file.write_text(content)
    print("✓ Файл .env создан из шаблона")
    print("⚠ Не забудьте добавить ваши API-ключи!")


def create_directories():
    """Create necessary directories."""
    directories = [
        "data",
        "data/documents",
        "data/chroma_db"
    ]
    
    for directory in directories:
        path = Path(directory)
        path.mkdir(parents=True, exist_ok=True)
        print(f"✓ Создана директория: {directory}")


def check_dependencies():
    """Check if required dependencies are installed."""
    print("\nПроверка зависимостей...")
    
    required = [
        "telebot",
        "openai",
        "langchain",
        "chromadb",
        "pydub",
        "aiofiles"
    ]
    
    missing = []
    for package in required:
        try:
            __import__(package)
            print(f"✓ {package}")
        except ImportError:
            print(f"✗ {package}")
            missing.append(package)
    
    if missing:
        print(f"\n⚠ Отсутствуют пакеты: {', '.join(missing)}")
        print("Запустите: pip install -r requirements.txt")
        return False
    
    return True


def check_ffmpeg():
    """Check if FFmpeg is installed."""
    print("\nПроверка FFmpeg...")
    import subprocess
    
    try:
        result = subprocess.run(
            ["ffmpeg", "-version"],
            capture_output=True,
            timeout=5
        )
        if result.returncode == 0:
            print("✓ FFmpeg установлен")
            return True
    except (subprocess.TimeoutExpired, FileNotFoundError):
        pass
    
    print("✗ FFmpeg не найден")
    print("Установите FFmpeg для обработки аудио:")
    print("  Windows: https://ffmpeg.org/download.html")
    print("  Linux: sudo apt-get install ffmpeg")
    print("  Mac: brew install ffmpeg")
    return False


def main():
    """Main setup function."""
    print("=" * 60)
    print("Personal Assistant Bot - Настройка")
    print("=" * 60)
    
    # Создаём директории
    print("\n1. Создание директорий...")
    create_directories()
    
    # Создаём .env файл
    print("\n2. Настройка окружения...")
    create_env_file()
    
    # Проверяем зависимости
    print("\n3. Проверка Python-зависимостей...")
    deps_ok = check_dependencies()
    
    # Проверяем FFmpeg
    print("\n4. Проверка FFmpeg...")
    ffmpeg_ok = check_ffmpeg()
    
    # Итог
    print("\n" + "=" * 60)
    print("Итог настройки")
    print("=" * 60)
    
    if deps_ok and ffmpeg_ok:
        print("✓ Настройка завершена!")
        print("\nДальнейшие шаги:")
        print("1. Отредактируйте .env и добавьте API-ключи")
        print("2. Поместите документы в data/documents/ (необязательно)")
        print("3. Запустите: python main.py")
    else:
        print("⚠ Настройка не завершена. Исправьте ошибки выше.")
        sys.exit(1)


if __name__ == "__main__":
    main()

