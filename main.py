#!/usr/bin/env python3
"""
Python Coding Bot - Russian-first, Python code execution (voice-friendly)
A Telegram bot focused on Python coding in Russian, with inline controls
"""

import sys
import os
import logging
from core.telegram_coding_bot import TelegramCodingBot
from core.config import BOT_VERSION, TELEGRAM_TOKEN

def check_dependencies():
    """Check if all required dependencies are installed"""
    required_packages = [
        'telegram',
        'requests',
        'dotenv'
    ]
    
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
        print("\nInstall them with: pip install -r requirements.txt")
        return False
    
    return True

def check_environment():
    """Check if required environment variables are set"""
    required_vars = ['TELEGRAM_TOKEN']
    missing_vars = []
    
    for var in required_vars:
        if not os.getenv(var):
            missing_vars.append(var)
    
    if missing_vars:
        print("❌ Missing required environment variables:")
        for var in missing_vars:
            print(f"   - {var}")
        print("\nCreate a .env file with these variables.")
        return False
    
    return True

def main():
    """Main entry point"""
    print(f"🚀 Starting Python Coding Bot v{BOT_VERSION}")
    print("=" * 50)
    
    # Check dependencies
    print("📦 Checking dependencies...")
    if not check_dependencies():
        sys.exit(1)
    print("✅ All dependencies found")
    
    # Check environment
    print("🔧 Checking environment...")
    if not check_environment():
        sys.exit(1)
    print("✅ Environment configured")
    
    # Initialize and start bot
    try:
        print("🤖 Initializing Python Coding Bot (RU, code-first)...")
        token = TELEGRAM_TOKEN
        if not token:
            raise RuntimeError("TELEGRAM_TOKEN is empty")
        bot = TelegramCodingBot(token)
        print("✅ Bot initialized successfully")
        print("🔄 Starting bot...")
        print("=" * 50)
        bot.run()
    except KeyboardInterrupt:
        print("\n🛑 Bot stopped by user")
    except Exception as e:
        print(f"❌ Error starting bot: {e}")
        logging.error(f"Bot startup error: {e}")
        sys.exit(1)

if __name__ == "__main__":
    main()
