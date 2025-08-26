#!/usr/bin/env python3
"""
CCCC Bot Launcher
Запуск специализированного бота для CEO CHERE CHEF CLAUDE
"""

import sys
import os
import logging
from core.cccc_bot import CCCCBot
from config import BOT_VERSION

def check_dependencies():
    """Проверка зависимостей"""
    required_packages = ['telegram', 'requests']
    
    missing_packages = []
    for package in required_packages:
        try:
            __import__(package.replace('-', '_'))
        except ImportError:
            missing_packages.append(package)
    
    if missing_packages:
        print("❌ Missing required packages:")
        for package in missing_packages:
            print(f"   - {package}")
        print("\nInstall them with: pip install python-telegram-bot requests")
        return False
    
    return True

def check_environment():
    """Проверка переменных окружения"""
    token = os.getenv('TELEGRAM_BOT_TOKEN')
    if not token:
        print("❌ Missing TELEGRAM_BOT_TOKEN environment variable")
        print("Set it with: export TELEGRAM_BOT_TOKEN='your_token'")
        return False
    return True

def main():
    """Основная функция запуска"""
    print(f"🎤 Starting CCCC Bot v{BOT_VERSION}")
    print("=" * 50)
    print("👑 CEO CHERE CHEF CLAUDE Command Center")
    print("🏢 Banshee Emulation Corporation")
    print("💼 \"Let AI help you to serve your money\"")
    print("=" * 50)
    
    # Проверка зависимостей
    print("📦 Checking dependencies...")
    if not check_dependencies():
        sys.exit(1)
    print("✅ All dependencies found")
    
    # Проверка окружения
    print("🔧 Checking environment...")
    if not check_environment():
        sys.exit(1)
    print("✅ Environment configured")
    
    # Запуск бота
    try:
        print("🤖 Initializing CCCC Bot...")
        token = os.getenv('TELEGRAM_BOT_TOKEN')
        bot = CCCCBot(token)
        print("✅ Bot initialized successfully")
        print("🎤 Starting CCCC Command Center...")
        print("=" * 50)
        print("🚀 \"The future is algorithmic. The future is now.\"")
        print("=" * 50)
        bot.run()
    except KeyboardInterrupt:
        print("\n🛑 CCCC Bot stopped by user")
    except Exception as e:
        print(f"❌ Error starting CCCC Bot: {e}")
        logging.error(f"CCCC Bot startup error: {e}")
        sys.exit(1)

if __name__ == "__main__":
    main()
