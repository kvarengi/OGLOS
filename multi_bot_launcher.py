#!/usr/bin/env python3
"""
Multi-Bot Launcher
Launches multiple Telegram bots simultaneously
"""

import asyncio
import logging
import sys
import os
from telegram_bot import Web3Bot
from ghosp_bot import GhospBot
from multi_bot_config import BOTS_CONFIG, BOT_VERSION

# Configure logging
logging.basicConfig(
    format='%(asctime)s - %(name)s - %(levelname)s - %(message)s',
    level=logging.INFO
)
logger = logging.getLogger(__name__)

class MultiBotLauncher:
    def __init__(self):
        self.bots = {}
        self.tasks = []
    
    def setup_bots(self):
        """Setup all configured bots"""
        print(f"🚀 Setting up Multi-Bot System v{BOT_VERSION}")
        print("=" * 60)
        
        # Setup Web3 Bot
        if BOTS_CONFIG['web3_bot']['token']:
            print("🤖 Initializing Web3 Bot...")
            try:
                self.bots['web3'] = Web3Bot()
                print("✅ Web3 Bot initialized")
            except Exception as e:
                print(f"❌ Failed to initialize Web3 Bot: {e}")
        else:
            print("⚠️  Web3 Bot token not configured")
        
        # Setup Ghosp Bot
        if BOTS_CONFIG['ghosp_bot']['token']:
            print("🌙 Initializing Ghosp Bot...")
            try:
                self.bots['ghosp'] = GhospBot(BOTS_CONFIG['ghosp_bot']['token'])
                print("✅ Ghosp Bot initialized")
            except Exception as e:
                print(f"❌ Failed to initialize Ghosp Bot: {e}")
        else:
            print("⚠️  Ghosp Bot token not configured")
        
        # Setup Boat Party Bot (placeholder)
        if BOTS_CONFIG['boat_party_bot']['token']:
            print("🚢 Initializing Boat Party Bot...")
            print("🔄 Boat Party Bot coming soon...")
        else:
            print("⚠️  Boat Party Bot token not configured")
    
    async def run_bot(self, bot_name, bot_instance):
        """Run a single bot"""
        try:
            logger.info(f"Starting {bot_name}...")
            if hasattr(bot_instance, 'run'):
                await bot_instance.run()
            else:
                # For bots that use run_polling()
                bot_instance.run()
        except Exception as e:
            logger.error(f"Error running {bot_name}: {e}")
    
    async def run_all_bots(self):
        """Run all bots concurrently"""
        print("🔄 Starting all bots...")
        print("=" * 60)
        
        tasks = []
        for bot_name, bot_instance in self.bots.items():
            task = asyncio.create_task(self.run_bot(bot_name, bot_instance))
            tasks.append(task)
        
        if tasks:
            await asyncio.gather(*tasks, return_exceptions=True)
        else:
            print("❌ No bots configured to run")
    
    def run(self):
        """Main launcher method"""
        try:
            self.setup_bots()
            
            if not self.bots:
                print("❌ No bots available to run")
                print("Please configure bot tokens in your .env file")
                return
            
            print(f"🎯 Ready to run {len(self.bots)} bot(s)")
            print("Press Ctrl+C to stop all bots")
            print("=" * 60)
            
            # Run all bots
            asyncio.run(self.run_all_bots())
            
        except KeyboardInterrupt:
            print("\n🛑 Stopping all bots...")
        except Exception as e:
            print(f"❌ Error in launcher: {e}")
            logger.error(f"Launcher error: {e}")

def check_environment():
    """Check if required environment variables are set"""
    required_vars = []
    
    # Check for at least one bot token
    if not any([
        BOTS_CONFIG['web3_bot']['token'],
        BOTS_CONFIG['ghosp_bot']['token'],
        BOTS_CONFIG['boat_party_bot']['token']
    ]):
        print("❌ No bot tokens configured!")
        print("Please set at least one of:")
        print("  - WEB3_BOT_TOKEN")
        print("  - GHOSP_BOT_TOKEN") 
        print("  - BOAT_PARTY_BOT_TOKEN")
        return False
    
    return True

def main():
    """Main entry point"""
    print(f"🚀 Multi-Bot Launcher v{BOT_VERSION}")
    print("=" * 60)
    
    # Check environment
    if not check_environment():
        sys.exit(1)
    
    # Show configured bots
    print("📋 Configured bots:")
    for bot_id, config in BOTS_CONFIG.items():
        status = "✅" if config['token'] else "❌"
        print(f"  {status} {config['name']}: {config['description']}")
    
    print("=" * 60)
    
    # Launch bots
    launcher = MultiBotLauncher()
    launcher.run()

if __name__ == "__main__":
    main()

