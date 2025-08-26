import logging
import random
from datetime import datetime, time
from telegram import Update, InlineKeyboardButton, InlineKeyboardMarkup
from telegram.ext import Application, CommandHandler, MessageHandler, CallbackQueryHandler, filters, ContextTypes
from multi_bot_config import BOT_VERSION, GHOSP_SLEEP_TOKENS, GHOSP_CONFIG, ADMIN_USER_IDS
from database import Database
import asyncio

# Configure logging
logging.basicConfig(
    format='%(asctime)s - %(name)s - %(levelname)s - %(message)s',
    level=logging.INFO
)
logger = logging.getLogger(__name__)

class GhospBot:
    def __init__(self, token):
        self.token = token
        self.db = Database("ghosp_bot.db")
        self.application = Application.builder().token(token).build()
        self.setup_handlers()
        
        # Market state
        self.current_price = GHOSP_CONFIG['base_price']
        self.market_history = []
    
    def setup_handlers(self):
        """Setup bot command handlers"""
        self.application.add_handler(CommandHandler("start", self.start_command))
        self.application.add_handler(CommandHandler("help", self.help_command))
        self.application.add_handler(CommandHandler("sleep", self.sleep_command))
        self.application.add_handler(CommandHandler("market", self.market_command))
        self.application.add_handler(CommandHandler("booking", self.booking_command))
        self.application.add_handler(CommandHandler("concierge", self.concierge_command))
        self.application.add_handler(CommandHandler("admin", self.admin_command))
        self.application.add_handler(CallbackQueryHandler(self.button_callback))
        self.application.add_handler(MessageHandler(filters.TEXT & ~filters.COMMAND, self.handle_message))
    
    def update_market_price(self):
        """Update market price with natural volatility"""
        volatility = GHOSP_CONFIG['volatility']
        change = random.uniform(-volatility, volatility)
        self.current_price = self.current_price * (1 + change)
        
        # Keep price within reasonable bounds
        self.current_price = max(self.current_price, GHOSP_CONFIG['base_price'] * 0.8)
        self.current_price = min(self.current_price, GHOSP_CONFIG['base_price'] * 1.2)
        
        # Add to history
        self.market_history.append({
            'price': self.current_price,
            'timestamp': datetime.now()
        })
        
        # Keep only last 100 entries
        if len(self.market_history) > 100:
            self.market_history = self.market_history[-100:]
    
    def is_sale_window_open(self):
        """Check if sale window is open (22:00-22:22)"""
        now = datetime.now().time()
        start_time = time(22, 0)  # 22:00
        end_time = time(22, 22)   # 22:22
        return start_time <= now <= end_time
    
    async def start_command(self, update: Update, context: ContextTypes.DEFAULT_TYPE):
        """Handle /start command"""
        user = update.effective_user
        self.db.add_user(user.id, user.username, user.first_name, user.last_name)
        
        welcome_text = f"""
🌙 **Добро пожаловать в Ghosp Bot v{BOT_VERSION}** 🌙

Привет {user.first_name}! Я революционная система токенов сна с биржевым ценообразованием.

**Система токенов сна:**
• 1 Сон = Кров (базовое размещение)
• 2 Сна = Кров с водой  
• 3 Сна = Кров с комфортом
• 4 Сна = Кров Комфорт и еда
• 5 Снов = Кров Основ
• 6 Снов = Кров Госпитальеров (максимум)

**Биржа токенов сна:**
• Цена определяется рынком (~{self.current_price:.0f}₽ за 1🌙)
• Торговая история и рыночная капитализация
• Естественная волатильность ±5%

**Временное окно продаж:**
• Продажи только с 22:00 до 22:22 (22 минуты)
• После 22:22 все цены = себестоимость крова

Используйте /help для просмотра всех команд!
        """
        
        keyboard = [
            [InlineKeyboardButton("🌙 Токены сна", callback_data="sleep_tokens")],
            [InlineKeyboardButton("📈 Биржа", callback_data="market_info")],
            [InlineKeyboardButton("🏨 Бронирование", callback_data="booking_menu")],
            [InlineKeyboardButton("👔 Консьерж", callback_data="concierge_menu")]
        ]
        reply_markup = InlineKeyboardMarkup(keyboard)
        
        await update.message.reply_text(welcome_text, reply_markup=reply_markup, parse_mode='Markdown')
    
    async def help_command(self, update: Update, context: ContextTypes.DEFAULT_TYPE):
        """Handle /help command"""
        help_text = f"""
📚 **Ghosp Bot Команды v{BOT_VERSION}**

**Основные команды:**
/start - Запустить бота
/help - Показать эту справку
/sleep - Информация о токенах сна
/market - Биржевая информация
/booking - Бронирование кроватей
/concierge - Услуги консьержа

**Админ команды:**
/admin - Панель администратора (только для админов)

**Система токенов сна:**
• 1🌙 = Кров (базовое размещение) - {GHOSP_SLEEP_TOKENS[1]['price']}₽
• 2🌙 = Кров с водой - {GHOSP_SLEEP_TOKENS[2]['price']}₽
• 3🌙 = Кров с комфортом - {GHOSP_SLEEP_TOKENS[3]['price']}₽
• 4🌙 = Кров Комфорт и еда - {GHOSP_SLEEP_TOKENS[4]['price']}₽
• 5🌙 = Кров Основ - {GHOSP_SLEEP_TOKENS[5]['price']}₽
• 6🌙 = Кров Госпитальеров - {GHOSP_SLEEP_TOKENS[6]['price']}₽

**Экономика:**
• Подключение консьержа = {GHOSP_CONFIG['concierge_connection']} снов (~{GHOSP_CONFIG['concierge_connection'] * self.current_price:.0f}₽)
• Зарплата консьержа = {GHOSP_CONFIG['concierge_salary']} сон за прием (~{GHOSP_CONFIG['concierge_salary'] * self.current_price:.0f}₽)
        """
        await update.message.reply_text(help_text, parse_mode='Markdown')
    
    async def sleep_command(self, update: Update, context: ContextTypes.DEFAULT_TYPE):
        """Handle /sleep command"""
        sleep_text = f"""
🌙 **Система токенов сна v{BOT_VERSION}**

**Текущие цены:**
"""
        
        for tokens, info in GHOSP_SLEEP_TOKENS.items():
            sleep_text += f"• {tokens}🌙 = {info['name']} - {info['price']}₽\n"
        
        sleep_text += f"""
**Рыночная цена: {self.current_price:.0f}₽ за 1🌙**

**Временное окно продаж:**
• Открыто: {GHOSP_CONFIG['sale_window_start']} - {GHOSP_CONFIG['sale_window_end']}
• Статус: {'🟢 Открыто' if self.is_sale_window_open() else '🔴 Закрыто'}

**Правила:**
• Продажи только в окно 22:00-22:22
• После 22:22 цены = себестоимость
• НЕТ отмен бронирований
        """
        
        keyboard = [
            [InlineKeyboardButton("📈 Купить токены", callback_data="buy_tokens")],
            [InlineKeyboardButton("🏨 Забронировать", callback_data="book_bed")],
            [InlineKeyboardButton("📊 История цен", callback_data="price_history")]
        ]
        reply_markup = InlineKeyboardMarkup(keyboard)
        
        await update.message.reply_text(sleep_text, reply_markup=reply_markup, parse_mode='Markdown')
    
    async def market_command(self, update: Update, context: ContextTypes.DEFAULT_TYPE):
        """Handle /market command"""
        self.update_market_price()
        
        market_text = f"""
📈 **Биржа токенов сна v{BOT_VERSION}**

**Текущая цена: {self.current_price:.0f}₽ за 1🌙**

**Рыночная активность:**
• Волатильность: ±{GHOSP_CONFIG['volatility']*100:.0f}%
• История торгов: {len(self.market_history)} записей
• Капитализация: ~{self.current_price * 1000:.0f}₽

**Временное окно:**
• Статус: {'🟢 Открыто' if self.is_sale_window_open() else '🔴 Закрыто'}
• Время: {GHOSP_CONFIG['sale_window_start']} - {GHOSP_CONFIG['sale_window_end']}

**Последние изменения:**
"""
        
        if len(self.market_history) >= 2:
            prev_price = self.market_history[-2]['price']
            change = self.current_price - prev_price
            change_percent = (change / prev_price) * 100
            market_text += f"• Изменение: {change:+.0f}₽ ({change_percent:+.1f}%)\n"
        
        keyboard = [
            [InlineKeyboardButton("🔄 Обновить", callback_data="refresh_market")],
            [InlineKeyboardButton("📊 График", callback_data="price_chart")],
            [InlineKeyboardButton("💰 Торговать", callback_data="trade_tokens")]
        ]
        reply_markup = InlineKeyboardMarkup(keyboard)
        
        await update.message.reply_text(market_text, reply_markup=reply_markup, parse_mode='Markdown')
    
    async def booking_command(self, update: Update, context: ContextTypes.DEFAULT_TYPE):
        """Handle /booking command"""
        booking_text = f"""
🏨 **Бронирование v{BOT_VERSION}**

**Доступные варианты:**
"""
        
        for tokens, info in GHOSP_SLEEP_TOKENS.items():
            booking_text += f"• {tokens}🌙 = {info['name']}\n"
        
        booking_text += f"""
**Текущая рыночная цена: {self.current_price:.0f}₽ за 1🌙**

**Важно:**
• Бронирование только в окно 22:00-22:22
• После 22:22 цены = себестоимость
• Отмена бронирований НЕ ВОЗМОЖНА
• Статус окна: {'🟢 Открыто' if self.is_sale_window_open() else '🔴 Закрыто'}
        """
        
        keyboard = []
        for tokens, info in GHOSP_SLEEP_TOKENS.items():
            keyboard.append([
                InlineKeyboardButton(
                    f"🏨 {tokens}🌙 - {info['name']}", 
                    callback_data=f"book_{tokens}_tokens"
                )
            ])
        
        reply_markup = InlineKeyboardMarkup(keyboard)
        await update.message.reply_text(booking_text, reply_markup=reply_markup, parse_mode='Markdown')
    
    async def concierge_command(self, update: Update, context: ContextTypes.DEFAULT_TYPE):
        """Handle /concierge command"""
        concierge_text = f"""
👔 **Консьерж сервис v{BOT_VERSION}**

**Услуги консьержа:**
• Подключение: {GHOSP_CONFIG['concierge_connection']} снов (~{GHOSP_CONFIG['concierge_connection'] * self.current_price:.0f}₽)
• Зарплата за прием: {GHOSP_CONFIG['concierge_salary']} сон (~{GHOSP_CONFIG['concierge_salary'] * self.current_price:.0f}₽)

**Привилегии рыцаря:**
• Доступ к 3 консьержам
• Приоритетное обслуживание
• Эксклюзивные услуги

**Текущая рыночная цена: {self.current_price:.0f}₽ за 1🌙**
        """
        
        keyboard = [
            [InlineKeyboardButton("👔 Подключить консьержа", callback_data="connect_concierge")],
            [InlineKeyboardButton("💰 Оплатить прием", callback_data="pay_concierge")],
            [InlineKeyboardButton("⚔️ Рыцарские привилегии", callback_data="knight_privileges")]
        ]
        reply_markup = InlineKeyboardMarkup(keyboard)
        
        await update.message.reply_text(concierge_text, reply_markup=reply_markup, parse_mode='Markdown')
    
    async def admin_command(self, update: Update, context: ContextTypes.DEFAULT_TYPE):
        """Handle /admin command"""
        user_id = update.effective_user.id
        
        if user_id not in ADMIN_USER_IDS:
            await update.message.reply_text("❌ Доступ запрещен. Требуются права администратора.")
            return
        
        admin_text = f"""
🔧 **Панель администратора v{BOT_VERSION}**

**Статистика рынка:**
• Текущая цена: {self.current_price:.0f}₽
• История торгов: {len(self.market_history)} записей
• Волатильность: ±{GHOSP_CONFIG['volatility']*100:.0f}%

**Система:**
• Окно продаж: {'🟢 Открыто' if self.is_sale_window_open() else '🔴 Закрыто'}
• Время: {datetime.now().strftime('%H:%M:%S')}
        """
        
        keyboard = [
            [InlineKeyboardButton("📊 Статистика", callback_data="admin_stats")],
            [InlineKeyboardButton("💰 Управление ценами", callback_data="admin_prices")],
            [InlineKeyboardButton("👥 Пользователи", callback_data="admin_users")]
        ]
        reply_markup = InlineKeyboardMarkup(keyboard)
        
        await update.message.reply_text(admin_text, reply_markup=reply_markup, parse_mode='Markdown')
    
    async def button_callback(self, update: Update, context: ContextTypes.DEFAULT_TYPE):
        """Handle button callbacks"""
        query = update.callback_query
        await query.answer()
        
        data = query.data
        
        if data == "sleep_tokens":
            await self.sleep_command(update, context)
        elif data == "market_info":
            await self.market_command(update, context)
        elif data == "booking_menu":
            await self.booking_command(update, context)
        elif data == "concierge_menu":
            await self.concierge_command(update, context)
        elif data.startswith("book_"):
            await self.handle_booking(query, data)
        elif data == "refresh_market":
            await self.market_command(update, context)
        elif data.startswith("admin_"):
            await self.handle_admin_actions(query, data)
        else:
            await query.edit_message_text("🔄 Функция в разработке...")
    
    async def handle_booking(self, query, data):
        """Handle booking actions"""
        if not self.is_sale_window_open():
            await query.edit_message_text(
                "🔴 **Окно продаж закрыто!**\n\n"
                "Бронирование доступно только с 22:00 до 22:22.\n"
                f"Текущее время: {datetime.now().strftime('%H:%M')}"
            )
            return
        
        parts = data.split("_")
        tokens = int(parts[1])
        info = GHOSP_SLEEP_TOKENS[tokens]
        
        response_text = f"""
🏨 **Бронирование подтверждено v{BOT_VERSION}**

**Выбранный вариант:**
• {tokens}🌙 = {info['name']}
• Стоимость: {info['price']}₽

**Рыночная цена: {self.current_price:.0f}₽ за 1🌙**

✅ Бронирование создано!
❌ Отмена невозможна
        """
        
        await query.edit_message_text(response_text, parse_mode='Markdown')
    
    async def handle_admin_actions(self, query, data):
        """Handle admin actions"""
        if data == "admin_stats":
            await query.edit_message_text("📊 Статистика в разработке...")
        elif data == "admin_prices":
            await query.edit_message_text("💰 Управление ценами в разработке...")
        elif data == "admin_users":
            await query.edit_message_text("👥 Управление пользователями в разработке...")
    
    async def handle_message(self, update: Update, context: ContextTypes.DEFAULT_TYPE):
        """Handle text messages"""
        text = update.message.text.lower()
        
        if "сон" in text or "sleep" in text:
            await self.sleep_command(update, context)
        elif "рынок" in text or "market" in text:
            await self.market_command(update, context)
        elif "бронирование" in text or "booking" in text:
            await self.booking_command(update, context)
        elif "консьерж" in text or "concierge" in text:
            await self.concierge_command(update, context)
        else:
            await update.message.reply_text(
                "🤔 Не понимаю. Попробуйте:\n"
                "• /help для команд\n"
                "• /sleep для токенов сна\n"
                "• /market для биржи"
            )
    
    def run(self):
        """Start the bot"""
        logger.info(f"Starting Ghosp Bot v{BOT_VERSION}")
        self.application.run_polling()

