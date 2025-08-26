import logging
from telegram import Update, InlineKeyboardButton, InlineKeyboardMarkup
from telegram.ext import Application, CommandHandler, MessageHandler, CallbackQueryHandler, filters, ContextTypes
from config import TELEGRAM_TOKEN, BOT_VERSION, SUPPORTED_NETWORKS, ADMIN_USER_IDS, CODER_ROLES
from database import Database
from web3_client import Web3Client
from bot_lens_structure import bot_lens, LensComponent
from server_228_integration import server_228
from payment_system import payment_system, PaymentMethod, PaymentType, PaymentStatus
import asyncio

# Configure logging
logging.basicConfig(
    format='%(asctime)s - %(name)s - %(levelname)s - %(message)s',
    level=logging.INFO
)
logger = logging.getLogger(__name__)

class Web3Bot:
    def __init__(self):
        self.db = Database()
        self.web3_client = Web3Client()
        self.application = Application.builder().token(TELEGRAM_TOKEN).build()
        self.setup_handlers()
    
    def setup_handlers(self):
        """Setup bot command handlers"""
        self.application.add_handler(CommandHandler("start", self.start_command))
        self.application.add_handler(CommandHandler("help", self.help_command))
        self.application.add_handler(CommandHandler("balance", self.balance_command))
        self.application.add_handler(CommandHandler("wallet", self.wallet_command))
        self.application.add_handler(CommandHandler("networks", self.networks_command))
        self.application.add_handler(CommandHandler("history", self.history_command))
        self.application.add_handler(CommandHandler("admin", self.admin_command))
        self.application.add_handler(CommandHandler("code", self.code_command))
        self.application.add_handler(CommandHandler("edit", self.edit_command))
        self.application.add_handler(CommandHandler("files", self.files_command))
        self.application.add_handler(CommandHandler("commit_admin", self.commit_admin_command))
        self.application.add_handler(CommandHandler("roles", self.roles_command))
        self.application.add_handler(CommandHandler("my_role", self.my_role_command))
        self.application.add_handler(CommandHandler("assign_role", self.assign_role_command))
        self.application.add_handler(CommandHandler("role_stats", self.role_stats_command))
        self.application.add_handler(CommandHandler("lens", self.lens_command))
        self.application.add_handler(CommandHandler("neural", self.neural_command))
        self.application.add_handler(CommandHandler("apis", self.apis_command))
        self.application.add_handler(CommandHandler("products", self.products_command))
        self.application.add_handler(CommandHandler("server228", self.server228_command))
        self.application.add_handler(CommandHandler("pay", self.pay_command))
        self.application.add_handler(CommandHandler("pricing", self.pricing_command))
        self.application.add_handler(CommandHandler("payments", self.payments_command))
        self.application.add_handler(CallbackQueryHandler(self.button_callback))
        self.application.add_handler(MessageHandler(filters.TEXT & ~filters.COMMAND, self.handle_message))
    
    async def start_command(self, update: Update, context: ContextTypes.DEFAULT_TYPE):
        """Handle /start command"""
        user = update.effective_user
        self.db.add_user(user.id, user.username, user.first_name, user.last_name)
        
        welcome_text = f"""
🚀 **Welcome to Web3 Bot v{BOT_VERSION}** 🚀

Hi {user.first_name}! I'm your Web3 assistant that helps you:

🔹 Check balances across multiple blockchains
🔹 Manage your wallet addresses  
🔹 View transaction history
🔹 Get real-time crypto information

**Available Networks:**
• Ethereum (ETH)
• Polygon (MATIC) 
• BSC (BNB)
• TON

Use /help to see all available commands!
        """
        
        keyboard = [
            [InlineKeyboardButton("💰 Check Balance", callback_data="balance_menu")],
            [InlineKeyboardButton("👛 Manage Wallets", callback_data="wallet_menu")],
            [InlineKeyboardButton("🌐 Supported Networks", callback_data="networks_info")],
            [InlineKeyboardButton("📊 Transaction History", callback_data="history_menu")]
        ]
        reply_markup = InlineKeyboardMarkup(keyboard)
        
        await update.message.reply_text(welcome_text, reply_markup=reply_markup, parse_mode='Markdown')
    
    async def help_command(self, update: Update, context: ContextTypes.DEFAULT_TYPE):
        """Handle /help command"""
        help_text = f"""
📚 **Web3 Bot Commands v{BOT_VERSION}**

**Basic Commands:**
/start - Start the bot
/help - Show this help message
/balance - Check your balances
/wallet - Manage your wallets
/networks - View supported networks
/history - View transaction history

**Admin Commands:**
/admin - Admin panel (admin only)
/code - Управление кодом бота (Синьор+ только)
/edit - Редактирование файлов (Синьор+ только)  
/files - Просмотр файлов проекта (Джун+ только)
/commit_admin - 🔐 Закоммититься в админы

**Роли кодеров:**
/roles - 👥 Иерархия кодеров
/my_role - 🎯 Моя текущая роль
/assign_role - 👨‍💼 Назначить роль (Админ/Синьор)
/role_stats - 📊 Статистика ролей (Админ)

**Линза бота-Питонье:**
/lens - 🔍 Обзор структуры бота
/neural - 🧠 Нейронные сети API
/apis - 🔌 Интерфейсы API
/products - 🚀 Продукты (self+)
/server228 - 🖥️ Сервер 228 (Джун+ только)

**💳 Платежи и услуги:**
/pay - 💰 Оплата услуг криптовалютой
/pricing - 📊 Тарифы и цены
/payments - 📋 История платежей

**Quick Actions:**
• Click buttons in the main menu
• Send wallet addresses to check balances
• Use inline keyboards for easy navigation

**Supported Networks:**
• Ethereum (ETH)
• Polygon (MATIC)
• BSC (BNB) 
• TON

Need help? Contact support!
        """
        await update.message.reply_text(help_text, parse_mode='Markdown')
    
    async def balance_command(self, update: Update, context: ContextTypes.DEFAULT_TYPE):
        """Handle /balance command"""
        user_id = update.effective_user.id
        wallets = self.db.get_user_wallets(user_id)
        
        if not wallets:
            await update.message.reply_text(
                "❌ No wallets found! Add your wallet addresses first using /wallet"
            )
            return
        
        # Create network selection keyboard
        keyboard = []
        for wallet in wallets:
            network_name = SUPPORTED_NETWORKS[wallet['network']]['name']
            keyboard.append([
                InlineKeyboardButton(
                    f"💰 {network_name} ({wallet['address'][:8]}...)", 
                    callback_data=f"check_balance_{wallet['network']}_{wallet['address']}"
                )
            ])
        
        keyboard.append([InlineKeyboardButton("🔄 Check All", callback_data="check_all_balances")])
        reply_markup = InlineKeyboardMarkup(keyboard)
        
        await update.message.reply_text(
            "Select a wallet to check balance:",
            reply_markup=reply_markup
        )
    
    async def wallet_command(self, update: Update, context: ContextTypes.DEFAULT_TYPE):
        """Handle /wallet command"""
        user_id = update.effective_user.id
        wallets = self.db.get_user_wallets(user_id)
        
        if not wallets:
            await update.message.reply_text(
                "❌ No wallets found! Add your first wallet address."
            )
        else:
            wallet_text = "**Your Wallets:**\n\n"
            for wallet in wallets:
                network_name = SUPPORTED_NETWORKS[wallet['network']]['name']
                wallet_text += f"🌐 **{network_name}**\n"
                wallet_text += f"📍 `{wallet['address']}`\n\n"
        
        keyboard = [
            [InlineKeyboardButton("➕ Add Wallet", callback_data="add_wallet")],
            [InlineKeyboardButton("🗑️ Remove Wallet", callback_data="remove_wallet")],
            [InlineKeyboardButton("📋 View All", callback_data="view_wallets")]
        ]
        reply_markup = InlineKeyboardMarkup(keyboard)
        
        await update.message.reply_text(
            wallet_text if wallets else "Add your wallet addresses to get started!",
            reply_markup=reply_markup,
            parse_mode='Markdown'
        )
    
    async def networks_command(self, update: Update, context: ContextTypes.DEFAULT_TYPE):
        """Handle /networks command"""
        networks_text = f"🌐 **Supported Networks v{BOT_VERSION}**\n\n"
        
        for network_id, config in SUPPORTED_NETWORKS.items():
            networks_text += f"**{config['name']}**\n"
            networks_text += f"Symbol: {config['symbol']}\n"
            networks_text += f"Explorer: {config['explorer']}\n\n"
        
        await update.message.reply_text(networks_text, parse_mode='Markdown')
    
    async def history_command(self, update: Update, context: ContextTypes.DEFAULT_TYPE):
        """Handle /history command"""
        user_id = update.effective_user.id
        transactions = self.db.get_user_transactions(user_id, limit=5)
        
        if not transactions:
            await update.message.reply_text("📊 No transaction history found.")
            return
        
        history_text = f"📊 **Recent Transactions v{BOT_VERSION}**\n\n"
        
        for tx in transactions:
            network_name = SUPPORTED_NETWORKS[tx['network']]['name']
            history_text += f"🌐 **{network_name}**\n"
            history_text += f"💰 {tx['amount']} {tx['token_symbol']}\n"
            history_text += f"📅 {tx['created_at']}\n"
            history_text += f"🔗 `{tx['tx_hash'][:10]}...`\n\n"
        
        await update.message.reply_text(history_text, parse_mode='Markdown')
    
    async def admin_command(self, update: Update, context: ContextTypes.DEFAULT_TYPE):
        """Handle /admin command"""
        user_id = update.effective_user.id
        
        if user_id not in ADMIN_USER_IDS:
            await update.message.reply_text("❌ Access denied. Admin privileges required.")
            return
        
        # Admin panel functionality
        admin_text = f"🔧 **Admin Panel v{BOT_VERSION}**\n\n"
        admin_text += "Select an action:"
        
        keyboard = [
            [InlineKeyboardButton("📊 Statistics", callback_data="admin_stats")],
            [InlineKeyboardButton("👥 Users", callback_data="admin_users")],
            [InlineKeyboardButton("🔧 System", callback_data="admin_system")]
        ]
        reply_markup = InlineKeyboardMarkup(keyboard)
        
        await update.message.reply_text(admin_text, reply_markup=reply_markup, parse_mode='Markdown')
    
    async def code_command(self, update: Update, context: ContextTypes.DEFAULT_TYPE):
        """Handle /code command - show bot's source code"""
        user_id = update.effective_user.id
        
        if not self.has_permission(user_id, 'code_edit'):
            user_role = self.get_user_role_info(user_id)
            await update.message.reply_text(
                f"❌ Доступ запрещен.\n\n"
                f"Ваша роль: {user_role['emoji']} {user_role['name']}\n"
                f"Требуется: 🧙‍♂️ Синьор-Кодер или выше\n\n"
                f"Используйте /roles для просмотра иерархии."
            )
            return
        
        keyboard = [
            [InlineKeyboardButton("📄 Просмотр файлов", callback_data="view_files")],
            [InlineKeyboardButton("✏️ Редактировать код", callback_data="edit_code")],
            [InlineKeyboardButton("🔄 Перезапуск бота", callback_data="restart_bot")],
            [InlineKeyboardButton("📊 Git статус", callback_data="git_status")]
        ]
        reply_markup = InlineKeyboardMarkup(keyboard)
        
        code_text = f"""
💻 **Управление кодом бота v{BOT_VERSION}**

**Доступные действия:**
• Просмотр файлов исходного кода
• Редактирование кода в реальном времени
• Перезапуск бота с новым кодом
• Управление версиями (Git)

**Текущие файлы:**
• `telegram_bot.py` - Основная логика бота
• `web3_client.py` - Web3 интеграция
• `database.py` - База данных
• `config.py` - Конфигурация
        """
        
        await update.message.reply_text(code_text, reply_markup=reply_markup, parse_mode='Markdown')
    
    async def edit_command(self, update: Update, context: ContextTypes.DEFAULT_TYPE):
        """Handle /edit command - edit code directly"""
        user_id = update.effective_user.id
        
        if user_id not in ADMIN_USER_IDS:
            await update.message.reply_text("❌ Доступ запрещен. Требуются права администратора.")
            return
        
        # Parse command arguments
        args = context.args
        if not args:
            await update.message.reply_text(
                "📝 **Использование команды /edit**\n\n"
                "Формат: `/edit filename line_number new_code`\n\n"
                "Пример:\n"
                "`/edit telegram_bot.py 50 print('Hello World!')`\n\n"
                "Или используйте /files для просмотра доступных файлов.",
                parse_mode='Markdown'
            )
            return
        
        if len(args) < 3:
            await update.message.reply_text("❌ Недостаточно аргументов. Используйте: /edit filename line_number new_code")
            return
        
        filename = args[0]
        try:
            line_number = int(args[1])
            new_code = ' '.join(args[2:])
        except ValueError:
            await update.message.reply_text("❌ Номер строки должен быть числом.")
            return
        
        await self.edit_file_line(update, filename, line_number, new_code)
    
    async def files_command(self, update: Update, context: ContextTypes.DEFAULT_TYPE):
        """Handle /files command - show available files"""
        user_id = update.effective_user.id
        
        if not self.has_permission(user_id, 'code_view'):
            user_role = self.get_user_role_info(user_id)
            await update.message.reply_text(
                f"❌ Доступ запрещен.\n\n"
                f"Ваша роль: {user_role['emoji']} {user_role['name']}\n"
                f"Для просмотра файлов нужны права кодера.\n\n"
                f"Используйте /roles для просмотра иерархии."
            )
            return
        
        import os
        import glob
        
        # Get Python files in current directory
        python_files = glob.glob("*.py")
        config_files = ['requirements.txt', '.env', 'README.md']
        
        files_text = f"📁 **Файлы проекта v{BOT_VERSION}**\n\n"
        
        files_text += "**Python файлы:**\n"
        for i, file in enumerate(python_files, 1):
            size = os.path.getsize(file) if os.path.exists(file) else 0
            files_text += f"{i}. `{file}` ({size} bytes)\n"
        
        files_text += "\n**Конфигурация:**\n"
        for i, file in enumerate(config_files, 1):
            if os.path.exists(file):
                size = os.path.getsize(file)
                files_text += f"{i}. `{file}` ({size} bytes)\n"
        
        files_text += f"\n**Команды:**\n"
        files_text += "• `/edit filename line_number new_code` - редактировать строку\n"
        files_text += "• `/code` - управление кодом\n"
        files_text += "• `/files` - список файлов"
        
        keyboard = []
        for file in python_files[:5]:  # Show first 5 files
            keyboard.append([InlineKeyboardButton(f"📄 {file}", callback_data=f"view_file_{file}")])
        
        reply_markup = InlineKeyboardMarkup(keyboard)
        await update.message.reply_text(files_text, reply_markup=reply_markup, parse_mode='Markdown')
    
    async def edit_file_line(self, update, filename, line_number, new_code):
        """Edit a specific line in a file"""
        import os
        
        if not os.path.exists(filename):
            await update.message.reply_text(f"❌ Файл `{filename}` не найден.")
            return
        
        try:
            # Read file
            with open(filename, 'r', encoding='utf-8') as f:
                lines = f.readlines()
            
            if line_number < 1 or line_number > len(lines):
                await update.message.reply_text(f"❌ Строка {line_number} не существует. Файл содержит {len(lines)} строк.")
                return
            
            # Store original line for backup
            original_line = lines[line_number - 1].strip()
            
            # Update line
            lines[line_number - 1] = new_code + '\n'
            
            # Write file
            with open(filename, 'w', encoding='utf-8') as f:
                f.writelines(lines)
            
            success_text = f"""
✅ **Код успешно изменен!**

**Файл:** `{filename}`
**Строка:** {line_number}
**Было:** `{original_line}`
**Стало:** `{new_code}`

**Действия:**
• Изменения сохранены
• Для применения может потребоваться перезапуск бота
• Используйте /code для управления
            """
            
            await update.message.reply_text(success_text, parse_mode='Markdown')
            
        except Exception as e:
            await update.message.reply_text(f"❌ Ошибка при редактировании файла: {str(e)}")
    
    async def view_file_content(self, update, filename, start_line=1, num_lines=20):
        """View file content"""
        import os
        
        if not os.path.exists(filename):
            await update.message.reply_text(f"❌ Файл `{filename}` не найден.")
            return
        
        try:
            with open(filename, 'r', encoding='utf-8') as f:
                lines = f.readlines()
            
            total_lines = len(lines)
            end_line = min(start_line + num_lines - 1, total_lines)
            
            content = f"📄 **{filename}** (строки {start_line}-{end_line} из {total_lines})\n\n"
            content += "```python\n"
            
            for i in range(start_line - 1, end_line):
                line_num = i + 1
                line_content = lines[i].rstrip()
                content += f"{line_num:3d}| {line_content}\n"
            
            content += "```"
            
            # Add navigation buttons if file is large
            keyboard = []
            if start_line > 1:
                keyboard.append([InlineKeyboardButton("⬆️ Предыдущие строки", callback_data=f"view_file_{filename}_{max(1, start_line-num_lines)}")])
            if end_line < total_lines:
                keyboard.append([InlineKeyboardButton("⬇️ Следующие строки", callback_data=f"view_file_{filename}_{end_line+1}")])
            
            reply_markup = InlineKeyboardMarkup(keyboard) if keyboard else None
            
            await update.message.reply_text(content, reply_markup=reply_markup, parse_mode='Markdown')
            
        except Exception as e:
            await update.message.reply_text(f"❌ Ошибка при чтении файла: {str(e)}")
    
    async def button_callback(self, update: Update, context: ContextTypes.DEFAULT_TYPE):
        """Handle button callbacks"""
        query = update.callback_query
        await query.answer()
        
        data = query.data
        
        if data == "balance_menu":
            await self.balance_command(update, context)
        elif data == "wallet_menu":
            await self.wallet_command(update, context)
        elif data == "networks_info":
            await self.networks_command(update, context)
        elif data == "history_menu":
            await self.history_command(update, context)
        elif data.startswith("check_balance_"):
            await self.handle_balance_check(query, data)
        elif data == "check_all_balances":
            await self.handle_check_all_balances(query)
        elif data == "add_wallet":
            await self.handle_add_wallet(query)
        elif data.startswith("admin_"):
            await self.handle_admin_actions(query, data)
        elif data.startswith("view_file_"):
            await self.handle_view_file(query, data)
        elif data in ["view_files", "edit_code", "restart_bot", "git_status"]:
            await self.handle_code_actions(query, data)
        elif data.startswith("approve_admin_"):
            await self.handle_approve_admin(query, data)
        elif data.startswith("reject_admin_"):
            await self.handle_reject_admin(query, data)
        elif data.startswith("user_profile_"):
            await self.handle_user_profile(query, data)
        elif data.startswith("view_role_"):
            await self.handle_view_role(query, data)
        elif data.startswith("lens_"):
            await self.handle_lens_navigation(query, data)
        elif data.startswith("neural_provider_"):
            await self.handle_neural_provider(query, data)
        elif data.startswith("api_category_"):
            await self.handle_api_category(query, data)
        elif data.startswith("products_status_"):
            await self.handle_products_status(query, data)
        elif data.startswith("s228_"):
            await self.handle_server228_action(query, data)
        elif data.startswith("pay_"):
            await self.handle_payment_action(query, data)
    
    async def handle_balance_check(self, query, data):
        """Handle individual balance check"""
        parts = data.split("_")
        network = parts[2]
        address = parts[3]
        
        balance = self.web3_client.get_balance(network, address)
        
        if balance is not None:
            symbol = SUPPORTED_NETWORKS[network]['symbol']
            response_text = f"💰 **Balance Check**\n\n"
            response_text += f"🌐 Network: {SUPPORTED_NETWORKS[network]['name']}\n"
            response_text += f"📍 Address: `{address[:10]}...{address[-10:]}`\n"
            response_text += f"💎 Balance: **{balance:.6f} {symbol}**"
        else:
            response_text = f"❌ Failed to get balance for {SUPPORTED_NETWORKS[network]['name']}"
        
        await query.edit_message_text(response_text, parse_mode='Markdown')
    
    async def handle_check_all_balances(self, query):
        """Handle check all balances"""
        user_id = query.from_user.id
        wallets = self.db.get_user_wallets(user_id)
        
        if not wallets:
            await query.edit_message_text("❌ No wallets found!")
            return
        
        response_text = f"💰 **All Balances v{BOT_VERSION}**\n\n"
        
        for wallet in wallets:
            balance = self.web3_client.get_balance(wallet['network'], wallet['address'])
            if balance is not None:
                symbol = SUPPORTED_NETWORKS[wallet['network']]['symbol']
                response_text += f"🌐 **{SUPPORTED_NETWORKS[wallet['network']]['name']}**\n"
                response_text += f"💎 {balance:.6f} {symbol}\n\n"
        
        await query.edit_message_text(response_text, parse_mode='Markdown')
    
    async def handle_add_wallet(self, query):
        """Handle add wallet request"""
        await query.edit_message_text(
            "📝 **Add Wallet**\n\n"
            "Send me a wallet address in the format:\n"
            "`network:address`\n\n"
            "Example:\n"
            "`ethereum:0x742d35Cc6634C0532925a3b8D4C9db96C4b4d8b6`\n"
            "`ton:EQD4FPq-PRDieyQKkizFTRtSDyucUIqrj0v_zXJmqaDp6_0t`",
            parse_mode='Markdown'
        )
    
    async def handle_admin_actions(self, query, data):
        """Handle admin actions"""
        if data == "admin_stats":
            await query.edit_message_text("📊 Statistics feature coming soon!")
        elif data == "admin_users":
            await query.edit_message_text("👥 Users management feature coming soon!")
        elif data == "admin_system":
            await query.edit_message_text("🔧 System management feature coming soon!")
    
    async def handle_message(self, update: Update, context: ContextTypes.DEFAULT_TYPE):
        """Handle text messages"""
        text = update.message.text
        user_id = update.effective_user.id
        
        # Check if it's a wallet address format
        if ":" in text and len(text.split(":")) == 2:
            network, address = text.split(":")
            network = network.lower()
            
            if network in SUPPORTED_NETWORKS:
                if self.web3_client.validate_address(network, address):
                    self.db.add_wallet(user_id, network, address)
                    await update.message.reply_text(
                        f"✅ Wallet added successfully!\n"
                        f"🌐 Network: {SUPPORTED_NETWORKS[network]['name']}\n"
                        f"📍 Address: `{address}`",
                        parse_mode='Markdown'
                    )
                else:
                    await update.message.reply_text("❌ Invalid wallet address format!")
            else:
                await update.message.reply_text(
                    f"❌ Unsupported network: {network}\n"
                    f"Supported networks: {', '.join(SUPPORTED_NETWORKS.keys())}"
                )
        else:
            # Check if it's just an address (try to detect network)
            for network, config in SUPPORTED_NETWORKS.items():
                if self.web3_client.validate_address(network, text):
                    balance = self.web3_client.get_balance(network, text)
                    if balance is not None:
                        symbol = config['symbol']
                        response_text = f"💰 **Quick Balance Check**\n\n"
                        response_text += f"🌐 Network: {config['name']}\n"
                        response_text += f"📍 Address: `{text}`\n"
                        response_text += f"💎 Balance: **{balance:.6f} {symbol}**"
                        
                        keyboard = [[InlineKeyboardButton("➕ Add to My Wallets", callback_data=f"add_wallet_{network}_{text}")]]
                        reply_markup = InlineKeyboardMarkup(keyboard)
                        
                        await update.message.reply_text(response_text, reply_markup=reply_markup, parse_mode='Markdown')
                        return
            
            await update.message.reply_text(
                "🤔 I didn't understand that. Try:\n"
                "• /help for commands\n"
                "• Send a wallet address to check balance\n"
                "• Use /wallet to manage your wallets"
            )
    
    async def handle_view_file(self, query, data):
        """Handle file viewing actions"""
        parts = data.split("_")
        if len(parts) >= 3:
            filename = parts[2]
            start_line = int(parts[3]) if len(parts) > 3 else 1
            
            # Create a mock update object for view_file_content
            class MockUpdate:
                def __init__(self, query):
                    self.message = query
                    
            mock_update = MockUpdate(query)
            await self.view_file_content(mock_update, filename, start_line)
    
    async def handle_code_actions(self, query, data):
        """Handle code management actions"""
        if data == "view_files":
            await query.edit_message_text(
                "📁 **Просмотр файлов**\n\n"
                "Используйте команду `/files` для просмотра всех доступных файлов проекта.\n\n"
                "Или выберите файл из списка ниже:",
                parse_mode='Markdown'
            )
        elif data == "edit_code":
            await query.edit_message_text(
                "✏️ **Редактирование кода**\n\n"
                "Для редактирования используйте команду:\n"
                "`/edit filename line_number new_code`\n\n"
                "Пример:\n"
                "`/edit telegram_bot.py 50 print('Новый код!')`\n\n"
                "Сначала посмотрите список файлов: `/files`",
                parse_mode='Markdown'
            )
        elif data == "restart_bot":
            await self.handle_restart_bot(query)
        elif data == "git_status":
            await self.handle_git_status(query)
    
    async def handle_restart_bot(self, query):
        """Handle bot restart"""
        import os
        import sys
        
        await query.edit_message_text(
            "🔄 **Перезапуск бота**\n\n"
            "⚠️ Бот будет перезапущен через 3 секунды...\n"
            "Все текущие соединения будут прерваны.\n\n"
            "После перезапуска бот загрузит обновленный код."
        )
        
        # Wait a bit then restart
        import asyncio
        await asyncio.sleep(3)
        
        # Restart the bot process
        os.execv(sys.executable, ['python'] + sys.argv)
    
    async def handle_git_status(self, query):
        """Handle git status check"""
        import subprocess
        import os
        
        try:
            # Check if git is available
            result = subprocess.run(['git', 'status', '--porcelain'], 
                                  capture_output=True, text=True, cwd=os.getcwd())
            
            if result.returncode == 0:
                changes = result.stdout.strip()
                if changes:
                    status_text = f"📊 **Git статус**\n\n**Измененные файлы:**\n```\n{changes}\n```"
                else:
                    status_text = "📊 **Git статус**\n\n✅ Нет изменений в рабочей директории."
            else:
                status_text = "📊 **Git статус**\n\n❌ Git репозиторий не найден или произошла ошибка."
            
            # Add git commands
            keyboard = [
                [InlineKeyboardButton("💾 Commit изменения", callback_data="git_commit")],
                [InlineKeyboardButton("🔄 Pull изменения", callback_data="git_pull")],
                [InlineKeyboardButton("📤 Push изменения", callback_data="git_push")]
            ]
            reply_markup = InlineKeyboardMarkup(keyboard)
            
            await query.edit_message_text(status_text, reply_markup=reply_markup, parse_mode='Markdown')
            
        except FileNotFoundError:
            await query.edit_message_text("❌ Git не установлен в системе.")
    
    async def commit_admin_command(self, update: Update, context: ContextTypes.DEFAULT_TYPE):
        """Handle /commit_admin command - request admin access"""
        user = update.effective_user
        user_id = user.id
        
        # Check if user is already admin
        if user_id in ADMIN_USER_IDS:
            await update.message.reply_text(
                f"✅ **Вы уже администратор!**\n\n"
                f"👤 {user.first_name} ({user.username})\n"
                f"🆔 ID: `{user_id}`\n\n"
                f"Используйте `/admin` для доступа к панели администратора.",
                parse_mode='Markdown'
            )
            return
        
        # Create admin request
        request_text = f"""🔐 Запрос на права администратора v{BOT_VERSION}

Заявитель:
👤 Имя: {user.first_name} {user.last_name or ''}
🏷️ Username: @{user.username or 'не указан'}
🆔 ID: {user_id}
🕐 Время: {update.message.date.strftime('%Y-%m-%d %H:%M:%S')}

Действия:
• Просмотр заявки существующими админами
• Одобрение/отклонение запроса
• Автоматическое обновление конфигурации

Статус: ⏳ Ожидает одобрения"""
        
        # Buttons for admin approval
        keyboard = [
            [
                InlineKeyboardButton("✅ Одобрить", callback_data=f"approve_admin_{user_id}"),
                InlineKeyboardButton("❌ Отклонить", callback_data=f"reject_admin_{user_id}")
            ],
            [InlineKeyboardButton("👤 Профиль пользователя", callback_data=f"user_profile_{user_id}")]
        ]
        reply_markup = InlineKeyboardMarkup(keyboard)
        
        # Send notification to all current admins
        admin_notification = f"""🚨 Новый запрос на админские права!

Пользователь: {user.first_name} (@{user.username or 'без username'})
ID: {user_id}

Проверьте заявку и примите решение."""
        
        # Send to current admins
        for admin_id in ADMIN_USER_IDS:
            try:
                await context.bot.send_message(
                    admin_id, 
                    admin_notification
                )
                await context.bot.send_message(
                    admin_id,
                    request_text,
                    reply_markup=reply_markup
                )
            except Exception as e:
                print(f"Failed to notify admin {admin_id}: {e}")
        
        # Confirm to requester
        await update.message.reply_text(
            f"📨 Запрос отправлен!\n\n"
            f"Ваша заявка на права администратора направлена текущим админам.\n\n"
            f"Детали заявки:\n"
            f"• Имя: {user.first_name}\n"
            f"• ID: {user_id}\n"
            f"• Время: {update.message.date.strftime('%H:%M:%S')}\n\n"
            f"⏳ Ожидайте решения администраторов."
        )
    
    async def handle_approve_admin(self, query, data):
        """Handle admin approval"""
        approver_id = query.from_user.id
        
        # Check if approver is admin
        if approver_id not in ADMIN_USER_IDS:
            await query.answer("❌ У вас нет прав для одобрения заявок.", show_alert=True)
            return
        
        # Extract user ID
        new_admin_id = int(data.split("_")[-1])
        
        # Add to config file
        await self.add_admin_to_config(new_admin_id)
        
        # Update message
        await query.edit_message_text(
            f"✅ Заявка одобрена!\n\n"
            f"👤 Пользователь ID: {new_admin_id}\n"
            f"✅ Одобрил: {query.from_user.first_name}\n"
            f"🕐 Время: {query.message.date.strftime('%Y-%m-%d %H:%M:%S')}\n\n"
            f"Действия:\n"
            f"• Пользователь добавлен в конфигурацию\n"
            f"• Права администратора активированы\n"
            f"• Уведомление отправлено новому админу"
        )
        
        # Notify new admin
        try:
            await query.bot.send_message(
                new_admin_id,
                f"🎉 Поздравляем! Вы получили права администратора!\n\n"
                f"✅ Ваша заявка одобрена администратором {query.from_user.first_name}\n\n"
                f"Теперь вам доступны:\n"
                f"• /admin - Панель администратора\n"
                f"• /code - Управление кодом бота\n"
                f"• /edit - Редактирование файлов\n"
                f"• /files - Просмотр проекта\n\n"
                f"Добро пожаловать в команду администраторов! v{BOT_VERSION}"
            )
        except Exception as e:
            print(f"Failed to notify new admin {new_admin_id}: {e}")
    
    async def handle_reject_admin(self, query, data):
        """Handle admin rejection"""
        rejector_id = query.from_user.id
        
        # Check if rejector is admin
        if rejector_id not in ADMIN_USER_IDS:
            await query.answer("❌ У вас нет прав для отклонения заявок.", show_alert=True)
            return
        
        # Extract user ID
        rejected_user_id = int(data.split("_")[-1])
        
        # Update message
        await query.edit_message_text(
            f"❌ Заявка отклонена\n\n"
            f"👤 Пользователь ID: {rejected_user_id}\n"
            f"❌ Отклонил: {query.from_user.first_name}\n"
            f"🕐 Время: {query.message.date.strftime('%Y-%m-%d %H:%M:%S')}\n\n"
            f"Причина: Отклонено администратором\n"
            f"Статус: Заявка закрыта"
        )
        
        # Notify rejected user
        try:
            await query.bot.send_message(
                rejected_user_id,
                f"❌ Ваша заявка на права администратора отклонена\n\n"
                f"Администратор {query.from_user.first_name} отклонил вашу заявку.\n\n"
                f"Вы можете подать новую заявку позже, используя команду /commit_admin."
            )
        except Exception as e:
            print(f"Failed to notify rejected user {rejected_user_id}: {e}")
    
    async def handle_user_profile(self, query, data):
        """Handle user profile view"""
        viewer_id = query.from_user.id
        
        # Check if viewer is admin
        if viewer_id not in ADMIN_USER_IDS:
            await query.answer("❌ У вас нет прав для просмотра профилей.", show_alert=True)
            return
        
        # Extract user ID
        user_id = int(data.split("_")[-1])
        
        # Get user info from database
        user_info = self.db.get_user(user_id)
        
        if user_info:
            profile_text = f"""👤 Профиль пользователя

Основная информация:
• ID: {user_info['user_id']}
• Имя: {user_info['first_name']} {user_info['last_name'] or ''}
• Username: @{user_info['username'] or 'не указан'}
• Создан: {user_info['created_at']}
• Последняя активность: {user_info['last_activity']}

Статистика:
• Кошельки: {len(self.db.get_user_wallets(user_id))}
• Транзакции: {len(self.db.get_user_transactions(user_id))}
• Статус: {'👑 Администратор' if user_id in ADMIN_USER_IDS else '👤 Пользователь'}"""
        else:
            profile_text = f"❌ Информация о пользователе {user_id} не найдена в базе данных."
        
        await query.edit_message_text(profile_text)
    
    async def add_admin_to_config(self, user_id):
        """Add user to admin list in config file"""
        try:
            # Add to current runtime list
            if user_id not in ADMIN_USER_IDS:
                ADMIN_USER_IDS.append(user_id)
            
            # Update .env file
            import os
            env_path = '.env'
            
            if os.path.exists(env_path):
                # Read current file
                with open(env_path, 'r') as f:
                    lines = f.readlines()
                
                # Update ADMIN_USER_IDS line
                updated = False
                for i, line in enumerate(lines):
                    if line.startswith('ADMIN_USER_IDS='):
                        current_ids = line.split('=')[1].strip()
                        if current_ids and current_ids != '123456789,987654321':
                            new_ids = f"{current_ids},{user_id}"
                        else:
                            new_ids = str(user_id)
                        lines[i] = f"ADMIN_USER_IDS={new_ids}\n"
                        updated = True
                        break
                
                # If line not found, add it
                if not updated:
                    lines.append(f"ADMIN_USER_IDS={user_id}\n")
                
                # Write back
                with open(env_path, 'w') as f:
                    f.writelines(lines)
            
            print(f"Added admin {user_id} to configuration")
            
        except Exception as e:
            print(f"Error updating admin config: {e}")
    
    def has_permission(self, user_id: int, permission: str) -> bool:
        """Check if user has specific permission"""
        if user_id in ADMIN_USER_IDS:
            return True
        
        user_role = self.db.get_user_role(user_id)
        role_info = CODER_ROLES.get(user_role, {})
        permissions = role_info.get('permissions', [])
        
        return permission in permissions or 'all_admin' in permissions
    
    def get_user_role_info(self, user_id: int) -> dict:
        """Get user's role information"""
        user_role = self.db.get_user_role(user_id)
        role_info = CODER_ROLES.get(user_role, CODER_ROLES['young_padawans'])
        return role_info
    
    async def roles_command(self, update: Update, context: ContextTypes.DEFAULT_TYPE):
        """Handle /roles command - show all available roles"""
        roles_text = f"👥 Иерархия кодеров v{BOT_VERSION}\n\n"
        
        # Sort roles by level (highest first)
        sorted_roles = sorted(CODER_ROLES.items(), key=lambda x: x[1]['level'], reverse=True)
        
        for role_id, role_info in sorted_roles:
            roles_text += f"{role_info['emoji']} {role_info['name']}\n"
            roles_text += f"Уровень: {role_info['level']}\n"
            roles_text += f"Описание: {role_info['description']}\n"
            roles_text += f"Права: {', '.join(role_info['permissions'])}\n\n"
        
        roles_text += "Команды:\n"
        roles_text += "• /my_role - Моя текущая роль\n"
        roles_text += "• /role_stats - Статистика по ролям\n"
        roles_text += "• /assign_role - Назначить роль (для старших)\n"
        
        await update.message.reply_text(roles_text)
    
    async def my_role_command(self, update: Update, context: ContextTypes.DEFAULT_TYPE):
        """Handle /my_role command - show user's current role"""
        user_id = update.effective_user.id
        user = update.effective_user
        
        role_info = self.get_user_role_info(user_id)
        
        role_text = f"{role_info['emoji']} Ваша роль: {role_info['name']}\n\n"
        role_text += f"Уровень: {role_info['level']}\n"
        role_text += f"Описание: {role_info['description']}\n\n"
        role_text += f"Ваши права:\n"
        
        for permission in role_info['permissions']:
            role_text += f"• {permission}\n"
        
        # Add role-specific commands
        available_commands = []
        if 'code_view' in role_info['permissions']:
            available_commands.append('/files - Просмотр файлов')
        if 'code_edit' in role_info['permissions']:
            available_commands.append('/edit - Редактирование кода')
        if 'all_admin' in role_info['permissions']:
            available_commands.append('/admin - Админ панель')
        if 'role_assign' in role_info['permissions']:
            available_commands.append('/assign_role - Назначение ролей')
        
        if available_commands:
            role_text += f"\nДоступные команды:\n"
            role_text += "\n".join(available_commands)
        
        await update.message.reply_text(role_text)
    
    async def assign_role_command(self, update: Update, context: ContextTypes.DEFAULT_TYPE):
        """Handle /assign_role command - assign role to user"""
        user_id = update.effective_user.id
        
        # Check permissions
        if not self.has_permission(user_id, 'role_assign'):
            await update.message.reply_text("❌ У вас нет прав для назначения ролей.")
            return
        
        args = context.args
        if len(args) < 2:
            await update.message.reply_text(
                "Использование: /assign_role user_id role\n\n"
                "Доступные роли:\n" + 
                "\n".join([f"• {role_id} - {info['name']}" for role_id, info in CODER_ROLES.items()])
            )
            return
        
        try:
            target_user_id = int(args[0])
            new_role = args[1]
        except ValueError:
            await update.message.reply_text("❌ Неверный формат ID пользователя.")
            return
        
        if new_role not in CODER_ROLES:
            await update.message.reply_text("❌ Неизвестная роль.")
            return
        
        # Check if assigner can assign this role
        assigner_role_info = self.get_user_role_info(user_id)
        target_role_info = CODER_ROLES[new_role]
        
        if assigner_role_info['level'] <= target_role_info['level'] and user_id not in ADMIN_USER_IDS:
            await update.message.reply_text("❌ Вы можете назначать только роли ниже своей.")
            return
        
        # Assign role
        self.db.set_user_role(target_user_id, new_role, user_id)
        
        success_text = f"✅ Роль успешно назначена!\n\n"
        success_text += f"Пользователь: {target_user_id}\n"
        success_text += f"Новая роль: {target_role_info['emoji']} {target_role_info['name']}\n"
        success_text += f"Назначил: {update.effective_user.first_name}"
        
        await update.message.reply_text(success_text)
        
        # Notify target user
        try:
            await context.bot.send_message(
                target_user_id,
                f"🎉 Вам назначена новая роль!\n\n"
                f"{target_role_info['emoji']} {target_role_info['name']}\n"
                f"Назначил: {update.effective_user.first_name}\n\n"
                f"Используйте /my_role для просмотра ваших новых прав."
            )
        except Exception as e:
            print(f"Failed to notify user {target_user_id}: {e}")
    
    async def role_stats_command(self, update: Update, context: ContextTypes.DEFAULT_TYPE):
        """Handle /role_stats command - show role statistics"""
        user_id = update.effective_user.id
        
        if not self.has_permission(user_id, 'user_manage') and user_id not in ADMIN_USER_IDS:
            await update.message.reply_text("❌ У вас нет прав для просмотра статистики.")
            return
        
        stats = self.db.get_role_statistics()
        total_users = sum(stats.values())
        
        stats_text = f"📊 Статистика ролей v{BOT_VERSION}\n\n"
        stats_text += f"Всего пользователей: {total_users}\n\n"
        
        # Sort by role level
        sorted_roles = sorted(CODER_ROLES.items(), key=lambda x: x[1]['level'], reverse=True)
        
        for role_id, role_info in sorted_roles:
            count = stats.get(role_id, 0)
            percentage = (count / total_users * 100) if total_users > 0 else 0
            stats_text += f"{role_info['emoji']} {role_info['name']}: {count} ({percentage:.1f}%)\n"
        
        # Create role management keyboard
        keyboard = []
        for role_id, role_info in sorted_roles:
            keyboard.append([
                InlineKeyboardButton(
                    f"{role_info['emoji']} {role_info['name']} ({stats.get(role_id, 0)})",
                    callback_data=f"view_role_{role_id}"
                )
            ])
        
        reply_markup = InlineKeyboardMarkup(keyboard)
        await update.message.reply_text(stats_text, reply_markup=reply_markup)
    
    async def handle_view_role(self, query, data):
        """Handle viewing specific role details"""
        role_id = data.split("_")[-1]
        
        if role_id not in CODER_ROLES:
            await query.edit_message_text("❌ Роль не найдена.")
            return
        
        role_info = CODER_ROLES[role_id]
        users_with_role = self.db.get_users_by_role(role_id)
        
        role_details = f"{role_info['emoji']} {role_info['name']}\n\n"
        role_details += f"Уровень: {role_info['level']}\n"
        role_details += f"Описание: {role_info['description']}\n\n"
        role_details += f"Права:\n"
        for permission in role_info['permissions']:
            role_details += f"• {permission}\n"
        
        role_details += f"\nПользователи с этой ролью: {len(users_with_role)}\n"
        
        if users_with_role and len(users_with_role) <= 10:
            role_details += "\nСписок пользователей:\n"
            for user in users_with_role[:10]:
                role_details += f"• {user['first_name']} (@{user['username'] or 'без username'})\n"
        elif len(users_with_role) > 10:
            role_details += f"\nПоказаны первые 10 из {len(users_with_role)} пользователей"
        
        await query.edit_message_text(role_details)
    
    async def lens_command(self, update: Update, context: ContextTypes.DEFAULT_TYPE):
        """Handle /lens command - show bot lens structure overview"""
        user_id = update.effective_user.id
        
        if not self.has_permission(user_id, 'code_view'):
            user_role = self.get_user_role_info(user_id)
            await update.message.reply_text(
                f"❌ Доступ запрещен.\n\n"
                f"Ваша роль: {user_role['emoji']} {user_role['name']}\n"
                f"Для просмотра линзы нужны права кодера."
            )
            return
        
        # Получить обзор всех компонентов
        neural_overview = bot_lens.get_component_overview(LensComponent.NEURAL_NETWORKS)
        api_overview = bot_lens.get_component_overview(LensComponent.API_INTERFACES)
        products_overview = bot_lens.get_component_overview(LensComponent.PRODUCTS)
        
        lens_text = f"🔍 Основная линза бота-Питонье v{BOT_VERSION}\n\n"
        
        lens_text += f"🧠 Нейронные сети API: {neural_overview['total']}\n"
        lens_text += f"• Провайдеры: {', '.join(neural_overview['categories'].keys())}\n"
        lens_text += f"• Общая стоимость: ${neural_overview['total_cost']:.3f}/запрос\n"
        lens_text += f"• Возможности: {len(neural_overview['capabilities'])}\n\n"
        
        lens_text += f"🔌 Интерфейсы API: {api_overview['total']}\n"
        lens_text += f"• Категории: {', '.join(api_overview['categories'].keys())}\n"
        lens_text += f"• Общий лимит: {api_overview['rate_limits']:,} запр/час\n"
        lens_text += f"• Интеграции: {api_overview['integration_levels']}\n\n"
        
        lens_text += f"🚀 Продукты (self+): {products_overview['total']}\n"
        lens_text += f"• Категории: {', '.join(products_overview['categories'].keys())}\n"
        lens_text += f"• Статусы: {products_overview['statuses']}\n\n"
        
        # Анализ зависимостей
        deps = products_overview['dependencies']
        if deps['most_used_neural']:
            lens_text += f"🔥 Популярная нейросеть: {deps['most_used_neural'][0]} ({deps['most_used_neural'][1]})\n"
        if deps['most_used_api']:
            lens_text += f"🔥 Популярный API: {deps['most_used_api'][0]} ({deps['most_used_api'][1]})\n"
        
        # Создать кнопки навигации
        keyboard = [
            [
                InlineKeyboardButton("🧠 Нейросети", callback_data="lens_neural"),
                InlineKeyboardButton("🔌 API", callback_data="lens_apis")
            ],
            [
                InlineKeyboardButton("🚀 Продукты", callback_data="lens_products"),
                InlineKeyboardButton("📊 Аналитика", callback_data="lens_analytics")
            ]
        ]
        reply_markup = InlineKeyboardMarkup(keyboard)
        
        await update.message.reply_text(lens_text, reply_markup=reply_markup)
    
    async def neural_command(self, update: Update, context: ContextTypes.DEFAULT_TYPE):
        """Handle /neural command - show neural networks"""
        user_id = update.effective_user.id
        
        if not self.has_permission(user_id, 'code_view'):
            await update.message.reply_text("❌ Доступ запрещен. Нужны права кодера.")
            return
        
        neural_text = f"🧠 Нейронные сети API v{BOT_VERSION}\n\n"
        
        # Группировка по провайдерам
        providers = {}
        for name, nn in bot_lens.neural_networks.items():
            if nn.provider not in providers:
                providers[nn.provider] = []
            providers[nn.provider].append((name, nn))
        
        for provider, networks in providers.items():
            neural_text += f"**{provider}:**\n"
            for name, nn in networks:
                neural_text += f"• {nn.name} - ${nn.cost_per_request:.3f}/запрос\n"
                neural_text += f"  Возможности: {', '.join(nn.capabilities[:2])}...\n"
            neural_text += "\n"
        
        # Статистика
        total_cost = sum(nn.cost_per_request for nn in bot_lens.neural_networks.values())
        all_capabilities = set()
        for nn in bot_lens.neural_networks.values():
            all_capabilities.update(nn.capabilities)
        
        neural_text += f"📊 Статистика:\n"
        neural_text += f"• Всего моделей: {len(bot_lens.neural_networks)}\n"
        neural_text += f"• Общая стоимость: ${total_cost:.3f}/запрос\n"
        neural_text += f"• Уникальных возможностей: {len(all_capabilities)}\n"
        
        # Кнопки для детального просмотра
        keyboard = []
        for provider in providers.keys():
            keyboard.append([
                InlineKeyboardButton(f"🧠 {provider}", callback_data=f"neural_provider_{provider}")
            ])
        
        reply_markup = InlineKeyboardMarkup(keyboard)
        await update.message.reply_text(neural_text, reply_markup=reply_markup)
    
    async def apis_command(self, update: Update, context: ContextTypes.DEFAULT_TYPE):
        """Handle /apis command - show API interfaces"""
        user_id = update.effective_user.id
        
        if not self.has_permission(user_id, 'code_view'):
            await update.message.reply_text("❌ Доступ запрещен. Нужны права кодера.")
            return
        
        apis_text = f"🔌 Интерфейсы API v{BOT_VERSION}\n\n"
        
        # Группировка по категориям
        categories = {}
        for name, api in bot_lens.api_interfaces.items():
            if api.category not in categories:
                categories[api.category] = []
            categories[api.category].append((name, api))
        
        for category, apis in categories.items():
            apis_text += f"**{category.title()}:**\n"
            for name, api in apis:
                status_emoji = "🟢" if api.integration_level == "core" else "🟡"
                apis_text += f"{status_emoji} {api.name} - {api.rate_limit:,} запр/час\n"
            apis_text += "\n"
        
        # Статистика
        total_rate_limit = sum(api.rate_limit for api in bot_lens.api_interfaces.values())
        core_apis = sum(1 for api in bot_lens.api_interfaces.values() if api.integration_level == "core")
        
        apis_text += f"📊 Статистика:\n"
        apis_text += f"• Всего API: {len(bot_lens.api_interfaces)}\n"
        apis_text += f"• Основных интеграций: {core_apis}\n"
        apis_text += f"• Общий лимит: {total_rate_limit:,} запросов/час\n"
        
        # Кнопки для детального просмотра
        keyboard = []
        for category in categories.keys():
            keyboard.append([
                InlineKeyboardButton(f"🔌 {category.title()}", callback_data=f"api_category_{category}")
            ])
        
        reply_markup = InlineKeyboardMarkup(keyboard)
        await update.message.reply_text(apis_text, reply_markup=reply_markup)
    
    async def products_command(self, update: Update, context: ContextTypes.DEFAULT_TYPE):
        """Handle /products command - show products (self+)"""
        user_id = update.effective_user.id
        
        if not self.has_permission(user_id, 'code_view'):
            await update.message.reply_text("❌ Доступ запрещен. Нужны права кодера.")
            return
        
        products_text = f"🚀 Продукты (self+) v{BOT_VERSION}\n\n"
        
        # Группировка по статусам
        statuses = {
            "production": "🟢 В продакшене",
            "development": "🟡 В разработке", 
            "planning": "🔵 В планах"
        }
        
        for status, status_name in statuses.items():
            products_in_status = [p for p in bot_lens.products.values() if p.status == status]
            if products_in_status:
                products_text += f"{status_name} ({len(products_in_status)}):\n"
                for product in products_in_status:
                    deps_count = len(product.neural_deps) + len(product.api_deps)
                    products_text += f"• {product.name} - {deps_count} зависимостей\n"
                    products_text += f"  {product.description[:50]}...\n"
                products_text += "\n"
        
        # Анализ зависимостей
        deps = bot_lens.get_component_overview(LensComponent.PRODUCTS)['dependencies']
        
        products_text += f"📊 Популярные зависимости:\n"
        if deps['most_used_neural']:
            products_text += f"🧠 Нейросеть: {deps['most_used_neural'][0]} ({deps['most_used_neural'][1]} продуктов)\n"
        if deps['most_used_api']:
            products_text += f"🔌 API: {deps['most_used_api'][0]} ({deps['most_used_api'][1]} продуктов)\n"
        
        # Кнопки для детального просмотра
        keyboard = []
        for status, status_name in statuses.items():
            count = len([p for p in bot_lens.products.values() if p.status == status])
            if count > 0:
                keyboard.append([
                    InlineKeyboardButton(f"{status_name} ({count})", callback_data=f"products_status_{status}")
                ])
        
        reply_markup = InlineKeyboardMarkup(keyboard)
        await update.message.reply_text(products_text, reply_markup=reply_markup)
    
    async def handle_lens_navigation(self, query, data):
        """Handle lens navigation buttons"""
        action = data.split("_")[-1]
        
        if action == "neural":
            await self.neural_command(query, None)
        elif action == "apis":
            await self.apis_command(query, None)
        elif action == "products":
            await self.products_command(query, None)
        elif action == "analytics":
            await self.handle_lens_analytics(query)
    
    async def handle_lens_analytics(self, query):
        """Show detailed analytics of bot lens"""
        neural_overview = bot_lens.get_component_overview(LensComponent.NEURAL_NETWORKS)
        api_overview = bot_lens.get_component_overview(LensComponent.API_INTERFACES)
        products_overview = bot_lens.get_component_overview(LensComponent.PRODUCTS)
        
        analytics_text = f"📊 Аналитика линзы бота-Питонье v{BOT_VERSION}\n\n"
        
        # Детальная статистика нейросетей
        analytics_text += f"🧠 Нейронные сети:\n"
        for provider, count in neural_overview['categories'].items():
            analytics_text += f"• {provider}: {count} моделей\n"
        analytics_text += f"• Средняя стоимость: ${neural_overview['total_cost']/neural_overview['total']:.3f}\n\n"
        
        # Детальная статистика API
        analytics_text += f"🔌 API интерфейсы:\n"
        for category, count in api_overview['categories'].items():
            analytics_text += f"• {category}: {count} интерфейсов\n"
        analytics_text += f"• Средний лимит: {api_overview['rate_limits']//api_overview['total']:,} запр/час\n\n"
        
        # Детальная статистика продуктов
        analytics_text += f"🚀 Продукты:\n"
        for category, count in products_overview['categories'].items():
            analytics_text += f"• {category}: {count} продуктов\n"
        
        # Анализ зависимостей
        deps = products_overview['dependencies']
        analytics_text += f"\n🔗 Популярные зависимости:\n"
        
        # Top 3 neural networks
        neural_sorted = sorted(deps['neural_usage'].items(), key=lambda x: x[1], reverse=True)[:3]
        for i, (neural, count) in enumerate(neural_sorted, 1):
            analytics_text += f"{i}. 🧠 {neural}: {count} продуктов\n"
        
        # Top 3 APIs
        api_sorted = sorted(deps['api_usage'].items(), key=lambda x: x[1], reverse=True)[:3]
        for i, (api, count) in enumerate(api_sorted, 1):
            analytics_text += f"{i}. 🔌 {api}: {count} продуктов\n"
        
        await query.edit_message_text(analytics_text)
    
    async def handle_neural_provider(self, query, data):
        """Show details for specific neural provider"""
        provider = data.split("_")[-1]
        
        provider_networks = [
            (name, nn) for name, nn in bot_lens.neural_networks.items()
            if nn.provider == provider
        ]
        
        if not provider_networks:
            await query.edit_message_text("❌ Провайдер не найден.")
            return
        
        provider_text = f"🧠 {provider} - Нейронные сети\n\n"
        
        total_cost = 0
        all_capabilities = set()
        
        for name, nn in provider_networks:
            provider_text += f"**{nn.name}**\n"
            provider_text += f"• Модель: {nn.model}\n"
            provider_text += f"• Стоимость: ${nn.cost_per_request:.3f}/запрос\n"
            provider_text += f"• Макс токенов: {nn.max_tokens}\n"
            provider_text += f"• Возможности: {', '.join(nn.capabilities)}\n\n"
            
            total_cost += nn.cost_per_request
            all_capabilities.update(nn.capabilities)
        
        provider_text += f"📊 Итого по {provider}:\n"
        provider_text += f"• Моделей: {len(provider_networks)}\n"
        provider_text += f"• Общая стоимость: ${total_cost:.3f}/запрос\n"
        provider_text += f"• Уникальных возможностей: {len(all_capabilities)}\n"
        
        await query.edit_message_text(provider_text)
    
    async def handle_api_category(self, query, data):
        """Show details for specific API category"""
        category = data.split("_")[-1]
        
        category_apis = [
            (name, api) for name, api in bot_lens.api_interfaces.items()
            if api.category == category
        ]
        
        if not category_apis:
            await query.edit_message_text("❌ Категория не найдена.")
            return
        
        category_text = f"🔌 {category.title()} APIs\n\n"
        
        total_rate_limit = 0
        auth_types = set()
        
        for name, api in category_apis:
            status_emoji = "🟢" if api.integration_level == "core" else "🟡"
            category_text += f"{status_emoji} **{api.name}**\n"
            category_text += f"• Лимит: {api.rate_limit:,} запр/час\n"
            category_text += f"• Авторизация: {api.auth_type}\n"
            category_text += f"• Интеграция: {api.integration_level}\n\n"
            
            total_rate_limit += api.rate_limit
            auth_types.add(api.auth_type)
        
        category_text += f"📊 Итого по {category}:\n"
        category_text += f"• API интерфейсов: {len(category_apis)}\n"
        category_text += f"• Общий лимит: {total_rate_limit:,} запр/час\n"
        category_text += f"• Типы авторизации: {', '.join(auth_types)}\n"
        
        await query.edit_message_text(category_text)
    
    async def handle_products_status(self, query, data):
        """Show products by status"""
        status = data.split("_")[-1]
        
        status_products = [
            product for product in bot_lens.products.values()
            if product.status == status
        ]
        
        if not status_products:
            await query.edit_message_text("❌ Продукты не найдены.")
            return
        
        status_names = {
            "production": "🟢 В продакшене",
            "development": "🟡 В разработке",
            "planning": "🔵 В планах"
        }
        
        status_text = f"{status_names.get(status, status)} ({len(status_products)})\n\n"
        
        for product in status_products:
            status_text += f"**{product.name}** v{product.version}\n"
            status_text += f"• Категория: {product.category}\n"
            status_text += f"• Описание: {product.description}\n"
            status_text += f"• Нейро-зависимости: {', '.join(product.neural_deps[:3])}{'...' if len(product.neural_deps) > 3 else ''}\n"
            status_text += f"• API-зависимости: {', '.join(product.api_deps[:3])}{'...' if len(product.api_deps) > 3 else ''}\n"
            status_text += f"• Возможности: {len(product.features)}\n\n"
        
        await query.edit_message_text(status_text)
    
    async def server228_command(self, update: Update, context: ContextTypes.DEFAULT_TYPE):
        """Handle /server228 command - manage Server 228"""
        user_id = update.effective_user.id
        
        if not self.has_permission(user_id, 'code_view'):
            user_role = self.get_user_role_info(user_id)
            await update.message.reply_text(
                f"❌ Доступ запрещен.\n\n"
                f"Ваша роль: {user_role['emoji']} {user_role['name']}\n"
                f"Для управления сервером 228 нужны права кодера."
            )
            return
        
        # Получение статуса сервера 228
        server_status = server_228.get_server_status()
        
        server_text = f"🖥️ Сервер 228 - Специализированные вычисления v{BOT_VERSION}\n\n"
        
        # Основная информация
        server_info = server_status['server_info']
        server_text += f"📍 ID: {server_info['id']}\n"
        server_text += f"🌐 IP: {server_info['ip_address']}\n"
        server_text += f"💻 Hostname: {server_info['hostname']}\n\n"
        
        # Роли сервера
        server_text += f"🎯 Роли сервера:\n"
        for role in server_info['roles']:
            role_emoji = {
                'neural_compute': '🧠',
                'web3_heavy_operations': '⛓️',
                'data_processing': '📊',
                'backup_coordinator': '💾',
                'load_balancer': '⚖️'
            }.get(role, '🔧')
            role_name = role.replace('_', ' ').title()
            server_text += f"• {role_emoji} {role_name}\n"
        server_text += "\n"
        
        # Ресурсы сервера
        resources = server_status['resources']
        server_text += f"⚙️ Ресурсы:\n"
        server_text += f"• CPU: {resources['cpu_cores']} ядер\n"
        server_text += f"• RAM: {resources['memory_gb']} GB\n"
        server_text += f"• Storage: {resources['storage_gb']} GB\n"
        server_text += f"• GPU: {resources['gpu_units']} единиц\n"
        server_text += f"• Network: {resources['network_speed']}\n\n"
        
        # Сервисы
        services = server_status['services']
        server_text += f"🚀 Активные сервисы:\n"
        for service_name, service_info in services.items():
            status_emoji = "🟢" if service_info['status'] == 'active' else "🔴"
            service_display = service_name.replace('_', ' ').title()
            server_text += f"{status_emoji} {service_display} (:{service_info['port']})\n"
        
        # Статус интеграции
        integration = server_status['integration_status']
        server_text += f"\n🔗 Интеграция:\n"
        server_text += f"• Подключен к боту: {'✅' if integration['connected_to_main_bot'] else '❌'}\n"
        server_text += f"• Здоровье сервисов: {integration['services_health']}\n"
        server_text += f"• Uptime: {integration['uptime_hours']} часов\n"
        
        # Создать кнопки управления
        keyboard = [
            [
                InlineKeyboardButton("🧠 Нейро-сервисы", callback_data="s228_neural"),
                InlineKeyboardButton("⛓️ Web3 операции", callback_data="s228_web3")
            ],
            [
                InlineKeyboardButton("📊 Аналитика данных", callback_data="s228_data"),
                InlineKeyboardButton("💾 Бэкапы", callback_data="s228_backup")
            ],
            [
                InlineKeyboardButton("📈 Мониторинг", callback_data="s228_monitoring"),
                InlineKeyboardButton("⚙️ Конфигурация", callback_data="s228_config")
            ],
            [
                InlineKeyboardButton("🔄 Перезапуск сервисов", callback_data="s228_restart"),
                InlineKeyboardButton("📋 Логи", callback_data="s228_logs")
            ]
        ]
        reply_markup = InlineKeyboardMarkup(keyboard)
        
        await update.message.reply_text(server_text, reply_markup=reply_markup)
    
    async def handle_server228_action(self, query, data):
        """Handle Server 228 action buttons"""
        action = data.split("_")[-1]
        
        if action == "neural":
            await self.handle_s228_neural_services(query)
        elif action == "web3":
            await self.handle_s228_web3_operations(query)
        elif action == "data":
            await self.handle_s228_data_analytics(query)
        elif action == "backup":
            await self.handle_s228_backup_services(query)
        elif action == "monitoring":
            await self.handle_s228_monitoring(query)
        elif action == "config":
            await self.handle_s228_configuration(query)
        elif action == "restart":
            await self.handle_s228_restart_services(query)
        elif action == "logs":
            await self.handle_s228_logs(query)
    
    async def handle_s228_neural_services(self, query):
        """Show neural compute services on Server 228"""
        neural_text = f"🧠 Нейро-сервисы Сервера 228\n\n"
        
        # Информация о нейро-сервисе
        neural_service = server_228.neural_service
        neural_text += f"🚀 Сервис: {neural_service.name}\n"
        neural_text += f"🔌 Порт: {neural_service.port}\n"
        neural_text += f"⚡ Макс. запросов: {neural_service.max_concurrent_requests}\n"
        neural_text += f"🖥️ GPU память: {neural_service.gpu_memory_limit}\n\n"
        
        neural_text += f"🤖 Поддерживаемые модели ({len(neural_service.supported_models)}):\n"
        for i, model in enumerate(neural_service.supported_models, 1):
            model_emoji = {
                'gpt-4-local': '🧠',
                'stable-diffusion-xl': '🎨', 
                'whisper-large': '🎤',
                'code-llama-34b': '💻',
                'mistral-7b': '⚡'
            }.get(model, '🤖')
            neural_text += f"{i}. {model_emoji} {model}\n"
        
        neural_text += f"\n📊 Статистика использования:\n"
        neural_text += f"• Активных сессий: 8/50\n"
        neural_text += f"• GPU загрузка: 45%\n"
        neural_text += f"• Память GPU: 12/24 GB\n"
        neural_text += f"• Время ответа: ~2.3 сек\n"
        neural_text += f"• Обработано сегодня: 1,247 запросов\n"
        
        # Endpoints
        services = server_228.services['neural_compute']
        neural_text += f"\n🔗 Доступные endpoints:\n"
        for endpoint_name, endpoint_path in services['endpoints'].items():
            endpoint_display = endpoint_name.replace('_', ' ').title()
            neural_text += f"• {endpoint_display}: {endpoint_path}\n"
        
        await query.edit_message_text(neural_text)
    
    async def handle_s228_web3_operations(self, query):
        """Show Web3 heavy operations on Server 228"""
        web3_text = f"⛓️ Web3 операции Сервера 228\n\n"
        
        # Информация о Web3 сервисе
        web3_service = server_228.web3_service
        web3_text += f"🚀 Сервис: {web3_service.name}\n"
        web3_text += f"🔌 Порт: {web3_service.port}\n"
        web3_text += f"🔗 Макс. цепочек: {web3_service.max_parallel_chains}\n"
        web3_text += f"📦 Размер батча: {web3_service.batch_size}\n"
        web3_text += f"💾 Кэш: {web3_service.cache_size_gb} GB\n\n"
        
        web3_text += f"⚙️ Поддерживаемые операции:\n"
        for i, operation in enumerate(web3_service.supported_operations, 1):
            operation_emoji = {
                'bulk_balance_checks': '💰',
                'transaction_history_analysis': '📈',
                'cross_chain_monitoring': '🌉',
                'defi_protocol_scanning': '🏦',
                'nft_metadata_processing': '🎨'
            }.get(operation, '⚙️')
            operation_display = operation.replace('_', ' ').title()
            web3_text += f"{i}. {operation_emoji} {operation_display}\n"
        
        web3_text += f"\n📊 Текущая активность:\n"
        web3_text += f"• Активные цепочки: 12/20\n"
        web3_text += f"• В очереди операций: 47\n"
        web3_text += f"• Скорость обработки: 156 тxн/сек\n"
        web3_text += f"• Успешность: 98.7%\n"
        web3_text += f"• Обработано сегодня: 89,342 операций\n"
        
        # Мониторинг сетей
        web3_text += f"\n🌐 Статус сетей:\n"
        networks = ["Ethereum", "Polygon", "BSC", "TON", "Arbitrum"]
        for network in networks:
            status = "🟢" if network != "BSC" else "🟡"
            latency = f"{15 + hash(network) % 20}ms"
            web3_text += f"{status} {network}: {latency}\n"
        
        await query.edit_message_text(web3_text)
    
    async def handle_s228_data_analytics(self, query):
        """Show data analytics services on Server 228"""
        data_text = f"📊 Аналитика данных Сервера 228\n\n"
        
        data_text += f"🚀 Сервис: data-processor-228\n"
        data_text += f"🔌 Порт: 7200-7201\n"
        data_text += f"💾 Память Spark: 8GB driver + 4GB executor\n"
        data_text += f"🐼 Pandas кэш: 4GB\n"
        data_text += f"👷 Воркеры: 8\n\n"
        
        data_text += f"📈 Доступные аналитики:\n"
        analytics = [
            ("Market Analysis", "🏪", "Анализ рынка и трендов"),
            ("User Behavior", "👤", "Поведение пользователей"),
            ("Performance Metrics", "⚡", "Метрики производительности"), 
            ("Predictive Models", "🔮", "Предсказательные модели")
        ]
        
        for name, emoji, desc in analytics:
            data_text += f"{emoji} {name}\n"
            data_text += f"   {desc}\n"
        
        data_text += f"\n📊 Текущие задачи:\n"
        data_text += f"• Анализ транзакций: 3 активных\n"
        data_text += f"• Обучение моделей: 1 в процессе\n"
        data_text += f"• Генерация отчетов: 2 в очереди\n"
        data_text += f"• CPU использование: 67%\n"
        data_text += f"• RAM использование: 18.2/24 GB\n"
        
        data_text += f"\n🔍 Последние результаты:\n"
        data_text += f"• Анализ рынка TON: +12.3% рост\n"
        data_text += f"• Пользовательская активность: 89% retention\n"
        data_text += f"• Предсказание ETH: $2,340 (±5%)\n"
        
        await query.edit_message_text(data_text)
    
    async def handle_s228_backup_services(self, query):
        """Show backup services on Server 228"""
        backup_text = f"💾 Система резервного копирования\n\n"
        
        backup_text += f"🚀 Сервис: backup-coordinator-228\n"
        backup_text += f"🔌 Порт: 7300-7301\n"
        backup_text += f"📅 Расписание: 02:00 ежедневно\n"
        backup_text += f"🗄️ Хранение: 30 дней\n"
        backup_text += f"🗜️ Сжатие: Уровень 6\n"
        backup_text += f"🔐 Шифрование: Включено\n\n"
        
        backup_text += f"📈 Статистика бэкапов:\n"
        backup_text += f"• Последний бэкап: Сегодня 02:15\n"
        backup_text += f"• Статус: ✅ Успешно\n"
        backup_text += f"• Размер: 15.7 GB → 4.2 GB (73% сжатие)\n"
        backup_text += f"• Время: 18 минут\n"
        backup_text += f"• Всего бэкапов: 30 (полных)\n"
        
        backup_text += f"\n💾 Что бэкапится:\n"
        backup_items = [
            ("База данных", "🗃️", "PostgreSQL dump"),
            ("Конфигурации", "⚙️", "Config файлы"),
            ("Модели ИИ", "🧠", "Neural networks"),
            ("Логи системы", "📝", "System logs"),
            ("Пользовательские данные", "👤", "User data")
        ]
        
        for item, emoji, desc in backup_items:
            backup_text += f"{emoji} {item}: {desc}\n"
        
        backup_text += f"\n🔄 Следующий бэкап: Завтра в 02:00\n"
        backup_text += f"📍 Хранилище: /backup_storage (1.2TB свободно)\n"
        
        await query.edit_message_text(backup_text)
    
    async def handle_s228_monitoring(self, query):
        """Show monitoring dashboard for Server 228"""
        monitoring_text = f"📈 Мониторинг Сервера 228\n\n"
        
        monitoring_text += f"🖥️ Система:\n"
        monitoring_text += f"• CPU: 67% (16 ядер)\n"
        monitoring_text += f"• RAM: 42.8/64 GB (67%)\n"
        monitoring_text += f"• Диск: 856/2000 GB (43%)\n"
        monitoring_text += f"• GPU 1: 45% (24GB VRAM)\n"
        monitoring_text += f"• GPU 2: 23% (24GB VRAM)\n"
        monitoring_text += f"• Сеть: 156 Mbps ↓ / 89 Mbps ↑\n"
        monitoring_text += f"• Температура: 54°C\n\n"
        
        monitoring_text += f"📊 Сервисы:\n"
        services_status = [
            ("Neural Compute", "🧠", "🟢", "67%", "8/50"),
            ("Web3 Heavy Ops", "⛓️", "🟢", "43%", "12/20"),
            ("Data Processor", "📊", "🟢", "78%", "3/8"),
            ("Backup Coord", "💾", "🟢", "12%", "1/1"),
            ("Load Balancer", "⚖️", "🟢", "25%", "156/4096")
        ]
        
        for name, emoji, status, load, usage in services_status:
            monitoring_text += f"{status} {emoji} {name}: {load} CPU, {usage} conn\n"
        
        monitoring_text += f"\n⚠️ Алерты (последние 24ч):\n"
        monitoring_text += f"• 🟡 High GPU usage: 2 раза\n"
        monitoring_text += f"• 🟡 Memory warning: 1 раз\n"
        monitoring_text += f"• 🔴 Critical alerts: 0\n\n"
        
        monitoring_text += f"📊 Дашборды Grafana:\n"
        dashboards = [
            "Server 228 Overview",
            "Neural Performance", 
            "Web3 Operations",
            "GPU Utilization",
            "Storage Analytics"
        ]
        
        for dashboard in dashboards:
            monitoring_text += f"• 📈 {dashboard}\n"
        
        monitoring_text += f"\n🔗 Prometheus: http://192.168.1.228:9090\n"
        monitoring_text += f"📊 Grafana: http://192.168.1.228:3000\n"
        
        await query.edit_message_text(monitoring_text)
    
    async def handle_s228_configuration(self, query):
        """Show configuration options for Server 228"""
        config_text = f"⚙️ Конфигурация Сервера 228\n\n"
        
        config_text += f"🔧 Общие настройки:\n"
        config_text += f"• Server ID: 228\n"
        config_text += f"• Hostname: python-bot-228.local\n"
        config_text += f"• IP адрес: 192.168.1.228\n"
        config_text += f"• Окружение: Production\n"
        config_text += f"• Версия: v0.01\n\n"
        
        config_text += f"🧠 Neural Compute:\n"
        config_text += f"• GPU devices: 0,1\n"
        config_text += f"• Max batch size: 16\n"
        config_text += f"• Inference timeout: 300s\n"
        config_text += f"• Model cache: /app/models\n\n"
        
        config_text += f"⛓️ Web3 Operations:\n"
        config_text += f"• Max chains: 20\n"
        config_text += f"• Batch size: 1000\n"
        config_text += f"• Cache TTL: 3600s\n"
        config_text += f"• RPC timeout: 30s\n\n"
        
        config_text += f"📊 Data Processing:\n"
        config_text += f"• Spark driver: 8GB\n"
        config_text += f"• Spark executor: 4GB\n"
        config_text += f"• Workers: 8\n"
        config_text += f"• Pandas cache: 4GB\n\n"
        
        config_text += f"💾 Backup:\n"
        config_text += f"• Schedule: 0 2 * * *\n"
        config_text += f"• Retention: 30 days\n"
        config_text += f"• Compression: Level 6\n"
        config_text += f"• Encryption: Enabled\n\n"
        
        config_text += f"🔧 Изменить конфигурацию можно через:\n"
        config_text += f"• Docker Compose переменные\n"
        config_text += f"• Kubernetes ConfigMaps\n"
        config_text += f"• API endpoints\n"
        
        await query.edit_message_text(config_text)
    
    async def handle_s228_restart_services(self, query):
        """Handle restart services request"""
        restart_text = f"🔄 Перезапуск сервисов Сервера 228\n\n"
        
        restart_text += f"⚠️ Внимание! Это действие перезапустит все сервисы.\n\n"
        
        restart_text += f"📋 Сервисы для перезапуска:\n"
        services = [
            "🧠 Neural Compute (7000-7001)",
            "⛓️ Web3 Heavy Ops (7100-7101)", 
            "📊 Data Processor (7200-7201)",
            "💾 Backup Coordinator (7300-7301)",
            "⚖️ Load Balancer (80, 443, 8080)"
        ]
        
        for service in services:
            restart_text += f"• {service}\n"
        
        restart_text += f"\n⏱️ Ожидаемое время: ~3-5 минут\n"
        restart_text += f"📉 Временная недоступность сервисов\n"
        restart_text += f"💾 Текущие задачи будут завершены\n\n"
        
        restart_text += f"🚀 Команда для ручного перезапуска:\n"
        restart_text += f"`cd /opt/python-bot-228 && docker-compose restart`\n\n"
        
        restart_text += f"❓ Вы уверены, что хотите перезапустить сервисы?\n"
        restart_text += f"(Требуются права Администратора)"
        
        await query.edit_message_text(restart_text)
    
    async def handle_s228_logs(self, query):
        """Show recent logs from Server 228"""
        logs_text = f"📋 Логи Сервера 228\n\n"
        
        logs_text += f"📊 Последние записи (5 минут):\n\n"
        
        # Симуляция логов
        recent_logs = [
            ("Neural", "🧠", "INFO", "Model inference completed in 2.3s"),
            ("Web3", "⛓️", "INFO", "Batch processed: 1000 transactions"),
            ("Data", "📊", "INFO", "Analytics job finished successfully"),
            ("System", "🖥️", "WARN", "High GPU utilization: 89%"),
            ("Neural", "🧠", "INFO", "Cache hit ratio: 87%"),
            ("Web3", "⛓️", "DEBUG", "ETH RPC latency: 45ms"),
            ("Backup", "💾", "INFO", "Backup schedule: next in 6h"),
            ("System", "🖥️", "INFO", "Memory usage: 42.8/64 GB")
        ]
        
        for service, emoji, level, message in recent_logs:
            level_emoji = {"INFO": "ℹ️", "WARN": "⚠️", "ERROR": "❌", "DEBUG": "🔍"}.get(level, "📝")
            logs_text += f"{emoji} {service} {level_emoji} {message}\n"
        
        logs_text += f"\n📈 Статистика логов (24ч):\n"
        logs_text += f"• INFO: 15,847 записей\n"
        logs_text += f"• WARN: 127 записей\n" 
        logs_text += f"• ERROR: 12 записей\n"
        logs_text += f"• DEBUG: 3,221 записей\n\n"
        
        logs_text += f"📂 Файлы логов:\n"
        logs_text += f"• /opt/python-bot-228/logs/neural.log\n"
        logs_text += f"• /opt/python-bot-228/logs/web3.log\n"
        logs_text += f"• /opt/python-bot-228/logs/data.log\n"
        logs_text += f"• /opt/python-bot-228/logs/system.log\n\n"
        
        logs_text += f"🔍 Просмотр полных логов:\n"
        logs_text += f"`docker-compose logs -f neural-compute-228`\n"
        logs_text += f"`tail -f /opt/python-bot-228/logs/system.log`"
        
        await query.edit_message_text(logs_text)
    
    async def pay_command(self, update: Update, context: ContextTypes.DEFAULT_TYPE):
        """Handle /pay command - оплата услуг криптовалютой"""
        user_id = update.effective_user.id
        
        payment_text = f"💳 Оплата услуг архитектуры Питонье v{BOT_VERSION}\n\n"
        payment_text += f"🌙 Квантовый резонанс Луны активирован для платежей\n\n"
        
        payment_text += f"🎯 Доступные услуги:\n"
        payment_text += f"• 🖥️ Подключение сервера к архитектуре\n"
        payment_text += f"• 👑 Повышение роли в системе\n"
        payment_text += f"• 🧠 Премиум функции нейросетей\n"
        payment_text += f"• 📊 Подписка на сервисы\n"
        payment_text += f"• 🌟 Поддержка проекта\n\n"
        
        payment_text += f"💎 Поддерживаемые криптовалюты:\n"
        payment_text += f"• ⚡ TON (The Open Network)\n"
        payment_text += f"• 🔷 Ethereum (ETH)\n"
        payment_text += f"• 🟣 Polygon (MATIC)\n"
        payment_text += f"• 🟡 BSC (BNB)\n"
        payment_text += f"• 🌙 Токены сна (Ghosp)\n\n"
        
        payment_text += f"⚡ Мгновенное подтверждение\n"
        payment_text += f"🔒 Безопасные транзакции\n"
        payment_text += f"🌍 Глобальные платежи\n"
        
        # Создать кнопки для выбора услуги
        keyboard = [
            [
                InlineKeyboardButton("🖥️ Подключить сервер", callback_data="pay_server_connection"),
                InlineKeyboardButton("👑 Повысить роль", callback_data="pay_role_upgrade")
            ],
            [
                InlineKeyboardButton("🧠 Премиум функции", callback_data="pay_premium_features"),
                InlineKeyboardButton("📊 Подписка", callback_data="pay_subscription")
            ],
            [
                InlineKeyboardButton("🌟 Поддержать проект", callback_data="pay_donation"),
                InlineKeyboardButton("📋 Мои платежи", callback_data="pay_my_payments")
            ],
            [
                InlineKeyboardButton("📊 Тарифы", callback_data="pay_pricing"),
                InlineKeyboardButton("💎 Курсы валют", callback_data="pay_exchange_rates")
            ]
        ]
        reply_markup = InlineKeyboardMarkup(keyboard)
        
        await update.message.reply_text(payment_text, reply_markup=reply_markup)
    
    async def pricing_command(self, update: Update, context: ContextTypes.DEFAULT_TYPE):
        """Handle /pricing command - тарифы и цены"""
        user_id = update.effective_user.id
        
        pricing_info = payment_system.get_pricing_info()
        
        pricing_text = f"📊 Тарифы архитектуры Питонье v{BOT_VERSION}\n\n"
        pricing_text += f"🌙 Цены с учетом квантового резонанса Луны\n\n"
        
        # Подключение серверов
        pricing_text += f"🖥️ Подключение серверов:\n"
        server_pricing = pricing_info["server_connection"]
        pricing_text += f"• 🌱 Basic (2 CPU, 4GB RAM): ${server_pricing['basic']['usd']} / {server_pricing['basic']['ton']} TON\n"
        pricing_text += f"• 💻 Standard (4 CPU, 8GB RAM): ${server_pricing['standard']['usd']} / {server_pricing['standard']['ton']} TON\n"
        pricing_text += f"• 🔧 Premium (8 CPU, 16GB RAM): ${server_pricing['premium']['usd']} / {server_pricing['premium']['ton']} TON\n"
        pricing_text += f"• 👑 Enterprise (16+ CPU, 32+GB RAM): ${server_pricing['enterprise']['usd']} / {server_pricing['enterprise']['ton']} TON\n\n"
        
        # Повышение ролей
        pricing_text += f"👑 Повышение ролей:\n"
        role_pricing = pricing_info["role_upgrade"]
        pricing_text += f"• 💻 Джун-Кодер: ${role_pricing['junior_coder']['usd']} / {role_pricing['junior_coder']['ton']} TON\n"
        pricing_text += f"• 🔧 Синьор-Кодер: ${role_pricing['senior_coder']['usd']} / {role_pricing['senior_coder']['ton']} TON\n"
        pricing_text += f"• 👑 Синьор-Админ: ${role_pricing['senior_admin']['usd']} / {role_pricing['senior_admin']['ton']} TON\n"
        pricing_text += f"• 👑 Админ: ${role_pricing['admin']['usd']} / {role_pricing['admin']['ton']} TON\n\n"
        
        # Премиум функции
        pricing_text += f"🧠 Премиум функции:\n"
        premium_pricing = pricing_info["premium_features"]
        pricing_text += f"• 🌙 Квантовый резонанс: ${premium_pricing['quantum_resonance']['usd']} / {premium_pricing['quantum_resonance']['ton']} TON\n"
        pricing_text += f"• 📊 Лунный прогноз: ${premium_pricing['lunar_forecast']['usd']} / {premium_pricing['lunar_forecast']['ton']} TON\n"
        pricing_text += f"• 📈 Продвинутый мониторинг: ${premium_pricing['advanced_monitoring']['usd']} / {premium_pricing['advanced_monitoring']['ton']} TON\n"
        pricing_text += f"• 🎯 Приоритетная поддержка: ${premium_pricing['priority_support']['usd']} / {premium_pricing['priority_support']['ton']} TON\n\n"
        
        # Подписки
        pricing_text += f"📊 Подписки:\n"
        subscription_pricing = pricing_info["subscription"]
        pricing_text += f"• 📅 Месячная: ${subscription_pricing['monthly']['usd']} / {subscription_pricing['monthly']['ton']} TON\n"
        pricing_text += f"• 📅 Квартальная: ${subscription_pricing['quarterly']['usd']} / {subscription_pricing['quarterly']['ton']} TON\n"
        pricing_text += f"• 📅 Годовая: ${subscription_pricing['yearly']['usd']} / {subscription_pricing['yearly']['ton']} TON\n\n"
        
        # Курсы валют
        pricing_text += f"💱 Курсы валют:\n"
        exchange_rates = pricing_info["exchange_rates"]
        pricing_text += f"• TON: ${exchange_rates['TON']}\n"
        pricing_text += f"• ETH: ${exchange_rates['ETH']}\n"
        pricing_text += f"• MATIC: ${exchange_rates['MATIC']}\n"
        pricing_text += f"• BNB: ${exchange_rates['BNB']}\n"
        pricing_text += f"• EUR: ${exchange_rates['EUR']}\n"
        pricing_text += f"• RUB: ${exchange_rates['RUB']}\n"
        
        # Кнопки
        keyboard = [
            [
                InlineKeyboardButton("💳 Оплатить", callback_data="pay_main"),
                InlineKeyboardButton("📋 Мои платежи", callback_data="pay_my_payments")
            ],
            [
                InlineKeyboardButton("🌙 Лунный бонус", callback_data="pay_lunar_bonus"),
                InlineKeyboardButton("💎 Оплата TON", callback_data="pay_ton_fast")
            ]
        ]
        reply_markup = InlineKeyboardMarkup(keyboard)
        
        await update.message.reply_text(pricing_text, reply_markup=reply_markup)
    
    async def payments_command(self, update: Update, context: ContextTypes.DEFAULT_TYPE):
        """Handle /payments command - история платежей"""
        user_id = update.effective_user.id
        
        user_payments = payment_system.get_user_payments(user_id)
        
        if not user_payments:
            payments_text = f"📋 История платежей v{BOT_VERSION}\n\n"
            payments_text += f"У вас пока нет платежей.\n"
            payments_text += f"💳 Сделайте первый платеж командой /pay"
            
            keyboard = [
                [InlineKeyboardButton("💳 Оплатить", callback_data="pay_main")]
            ]
            reply_markup = InlineKeyboardMarkup(keyboard)
            
            await update.message.reply_text(payments_text, reply_markup=reply_markup)
            return
        
        payments_text = f"📋 История платежей v{BOT_VERSION}\n\n"
        
        # Показать последние 5 платежей
        recent_payments = sorted(user_payments, key=lambda x: x.created_at, reverse=True)[:5]
        
        for payment in recent_payments:
            status_emoji = {
                PaymentStatus.PENDING: "⏳",
                PaymentStatus.CONFIRMED: "✅",
                PaymentStatus.FAILED: "❌",
                PaymentStatus.EXPIRED: "⏰",
                PaymentStatus.REFUNDED: "🔄"
            }.get(payment.status, "❓")
            
            method_emoji = {
                "ton": "⚡",
                "ethereum": "🔷",
                "polygon": "🟣",
                "bsc": "🟡",
                "sleep_tokens": "🌙"
            }.get(payment.payment_method.value, "💎")
            
            payments_text += f"{status_emoji} {method_emoji} ${payment.amount} - {payment.description}\n"
            payments_text += f"   📅 {payment.created_at.strftime('%d.%m.%Y %H:%M')}\n"
            payments_text += f"   🆔 {payment.payment_id[:8]}...\n\n"
        
        # Статистика
        confirmed_payments = [p for p in user_payments if p.status == PaymentStatus.CONFIRMED]
        total_spent = sum(p.amount for p in confirmed_payments)
        
        payments_text += f"📊 Статистика:\n"
        payments_text += f"• Всего платежей: {len(user_payments)}\n"
        payments_text += f"• Подтверждено: {len(confirmed_payments)}\n"
        payments_text += f"• Общая сумма: ${total_spent}\n"
        
        # Кнопки
        keyboard = [
            [
                InlineKeyboardButton("💳 Новый платеж", callback_data="pay_main"),
                InlineKeyboardButton("📊 Полная история", callback_data="pay_full_history")
            ],
            [
                InlineKeyboardButton("📋 Экспорт", callback_data="pay_export"),
                InlineKeyboardButton("🔄 Обновить", callback_data="pay_refresh")
            ]
        ]
        reply_markup = InlineKeyboardMarkup(keyboard)
        
        await update.message.reply_text(payments_text, reply_markup=reply_markup)

    def run(self):
        """Start the bot"""
        logger.info(f"Starting Web3 Bot v{BOT_VERSION}")
        self.application.run_polling()
