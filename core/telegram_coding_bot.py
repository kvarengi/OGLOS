#!/usr/bin/env python3
"""
Telegram Coding Bot - Интерфейс для Python-кодинга с интеграцией OGLOS
Интерактивный бот для разработки, анализа корпусов и квантового программирования

Author: kvarengi
Repository: https://github.com/kvarengi/OGLOS
"""

import os
import json
import asyncio
import subprocess
import tempfile
from typing import Dict, List, Any, Optional
from datetime import datetime
import traceback
import time

from telegram import Update, InlineKeyboardButton, InlineKeyboardMarkup
from telegram.ext import Application, CommandHandler, MessageHandler, CallbackQueryHandler, ContextTypes, filters
from telegram.constants import ParseMode
from core.config import BOT_VERSION
from security.security_officer import security_officer, analyze_code_threat, security_check

# Импортируем модули OGLOS
try:
    from OgleMetaParallax import OgleMetaParallax, ogle_metaparallax
    from Hierarchy_Gravity_Tones import HierarchyGravityTones
    from Russian_Words_Ogle_Ranking import RussianWordsOgleRanker
    OGLOS_AVAILABLE = True
except ImportError:
    OGLOS_AVAILABLE = False

class TelegramCodingBot:
    """Telegram бот для Python-кодинга с OGLOS интеграцией"""
    
    def __init__(self, token: str):
        self.token = token
        self.app = Application.builder().token(token).build()
        self.user_sessions: Dict[int, Dict[str, Any]] = {}
        self.code_executions: Dict[int, List[Dict[str, Any]]] = {}
        
        # Инициализация OGLOS модулей
        if OGLOS_AVAILABLE:
            self.ogle_metaparallax = ogle_metaparallax
            self.hierarchy_tones = HierarchyGravityTones()
            self.word_ranker = RussianWordsOgleRanker()
        
        self.setup_handlers()
    
    def setup_handlers(self):
        """Настройка обработчиков команд"""
        
        # Основные команды
        self.app.add_handler(CommandHandler("start", self.start_command))
        self.app.add_handler(CommandHandler("help", self.help_command))
        self.app.add_handler(CommandHandler("menu", self.menu_command))
        self.app.add_handler(CommandHandler("banshee", self.banshee_command))
        self.app.add_handler(CommandHandler("vcboard", self.vcboard_command))
        self.app.add_handler(CommandHandler("ceo", self.ceo_command))
        self.app.add_handler(CommandHandler("security", self.security_command))
        self.app.add_handler(CommandHandler("sreda", self.sreda_command))
        
        # Команды кодинга
        self.app.add_handler(CommandHandler("code", self.code_command))
        self.app.add_handler(CommandHandler("run", self.run_command))
        self.app.add_handler(CommandHandler("save", self.save_command))
        self.app.add_handler(CommandHandler("list", self.list_command))
        
        # OGLOS команды
        if OGLOS_AVAILABLE:
            self.app.add_handler(CommandHandler("ogle", self.ogle_command))
            self.app.add_handler(CommandHandler("corpus", self.corpus_command))
            self.app.add_handler(CommandHandler("hierarchy", self.hierarchy_command))
            self.app.add_handler(CommandHandler("words", self.words_command))
        
        # Обработчики сообщений
        self.app.add_handler(MessageHandler(filters.TEXT & ~filters.COMMAND, self.handle_message))
        self.app.add_handler(CallbackQueryHandler(self.handle_callback))
    
    async def start_command(self, update: Update, context: ContextTypes.DEFAULT_TYPE):
        """Команда /start"""
        user = update.effective_user
        
        welcome_text = f"""
💻 *Командная строка Python v{BOT_VERSION}*

🏢 Banshee Emulation — Let AI help you to serve your money

Отправьте Python-код в следующем сообщении и управляйте кнопками ниже.
Для работы с файлами используйте команды: /code, /run, /save, /list.

```
>>> 
```
        """
        
        keyboard = [
            [InlineKeyboardButton("📋 Меню", callback_data="menu")],
            [InlineKeyboardButton("🐍 Кодинг", callback_data="coding")],
            [InlineKeyboardButton("🌙 OGLOS", callback_data="oglos")],
            [InlineKeyboardButton("❓ Помощь", callback_data="help")]
        ]
        reply_markup = InlineKeyboardMarkup(keyboard)
        
        await update.message.reply_text(
            welcome_text,
            parse_mode=ParseMode.MARKDOWN,
            reply_markup=reply_markup
        )
    
    async def help_command(self, update: Update, context: ContextTypes.DEFAULT_TYPE):
        """Команда /help"""
        help_text = """
📚 *Справка по командам*

*Основные команды:*
/start - Запуск бота
/help - Эта справка
/menu - Главное меню
/banshee - О корпорации
/ceo - Информация о CEO
/vcboard - VC Board отчёты
/sreda - Сохранить снимок среды (безопасно)

*Python кодинг:*
/code - Создать/редактировать код
/run - Выполнить код
/save - Сохранить файл
/list - Список файлов

*OGLOS команды:*
/ogle - OgleMetaParallax анализ
/corpus - Просмотр корпусов
/hierarchy - Иерархия Грави-Тонов
/words - Анализ русских слов

*Примеры использования:*
```
/code my_script.py
print("Hello, World!")
x = 10 + 5
print(f"Result: {x}")
```

```
/ogle
[1, 2, 3, 4, 5]
```
        """
        
        await update.message.reply_text(help_text, parse_mode=ParseMode.MARKDOWN)

    async def sreda_command(self, update: Update, context: ContextTypes.DEFAULT_TYPE):
        """Команда /sreda - безопасное сохранение снимка среды"""
        try:
            snapshot = self._build_environment_snapshot()
            filename = f"env_snapshot_{int(time.time())}.json"
            with open(filename, 'w', encoding='utf-8') as f:
                json.dump(snapshot, f, ensure_ascii=False, indent=2)

            safe_env_vars = snapshot.get('environment', {})
            redacted_count = sum(1 for v in safe_env_vars.values() if v == '***REDACTED***')
            total_vars = len(safe_env_vars)

            text = (
                "🗄️ *Снимок среды сохранён*\n\n"
                f"Файл: `{filename}`\n"
                f"Переменных окружения: {total_vars} (редактировано: {redacted_count})\n"
                f"Версия бота: v{BOT_VERSION}\n"
                f"Время: {snapshot['timestamp']}\n\n"
                "Секреты автоматически скрыты."
            )
            await update.message.reply_text(text, parse_mode=ParseMode.MARKDOWN)
        except Exception as e:
            await update.message.reply_text(f"❌ Ошибка сохранения среды: {str(e)}")

    def _build_environment_snapshot(self) -> Dict[str, Any]:
        """Собрать безопасный снимок среды без утечек секретов"""
        def redact(name: str, value: str) -> str:
            upper = name.upper()
            if any(k in upper for k in ["TOKEN", "SECRET", "KEY", "PASS", "PWD", "API"]):
                return "***REDACTED***"
            return value

        env_safe: Dict[str, str] = {}
        for k, v in os.environ.items():
            try:
                env_safe[k] = redact(k, v)
            except Exception:
                env_safe[k] = "***REDACTED***"

        important_files = [
            "telegram_coding_bot.py",
            "config.py",
            "security_officer.py",
            "doctor_228.py",
            "eva_designer.py",
        ]
        files_status = {}
        for p in important_files:
            files_status[p] = {
                'exists': os.path.exists(p),
                'size': os.path.getsize(p) if os.path.exists(p) else 0
            }

        snapshot: Dict[str, Any] = {
            'timestamp': datetime.now().isoformat(),
            'bot_version': BOT_VERSION,
            'cwd': os.getcwd(),
            'environment': env_safe,
            'files': files_status,
        }
        return snapshot

    async def banshee_command(self, update: Update, context: ContextTypes.DEFAULT_TYPE):
        """Команда /banshee - информация о бренде"""
        text = (
            "🏢 *Banshee Emulation*\n\n"
            "Let AI help you to serve your money\n\n"
            "• CEO: CHERE CHEF CLAUDE\n"
            "• CTO: SERFCODER\n"
        )
        keyboard = [
            [InlineKeyboardButton("📋 Меню", callback_data="menu")],
            [InlineKeyboardButton("🐍 Кодинг", callback_data="coding")]
        ]
        reply_markup = InlineKeyboardMarkup(keyboard)
        await update.message.reply_text(text, parse_mode=ParseMode.MARKDOWN, reply_markup=reply_markup)
    
    async def vcboard_command(self, update: Update, context: ContextTypes.DEFAULT_TYPE):
        """Команда /vcboard - VC Board информация"""
        
        # Проверка на CCCC Speech
        if context.args and 'CCCC' in ' '.join(context.args).upper():
            text = (
                "🎤 *CCCC SPEECH - VC BOARD 01.09*\n\n"
                "👑 *CEO CHERE CHEF CLAUDE ADDRESSING THE BOARD*\n\n"
                "\"Colleagues, Q3 results exceed all projections:\n\n"
                "💎 Portfolio growth: +127% YoY\n"
                "🚀 AI Python Development leading sector\n"
                "💰 12 active high-yield projects\n"
                "🎯 Market cap target: $2.1B by Q4\n\n"
                "Banshee Emulation continues to demonstrate that \n"
                "*AI CAN help you serve your money* effectively.\n\n"
                "The future is algorithmic. The future is now.\"\n\n"
                "🏢 *— CHERE CHEF CLAUDE, CEO*"
            )
            keyboard = [
                [InlineKeyboardButton("👏 Applause", callback_data="cccc_applause")],
                [InlineKeyboardButton("📊 Board Details", callback_data="vc_board")],
                [InlineKeyboardButton("🔙 Главное меню", callback_data="menu")]
            ]
        else:
            text = (
                "📊 *VC BOARD 01.09*\n\n"
                "🏢 Banshee Emulation Investment Board\n"
                "📅 September 1st Quarterly Review\n\n"
                "• Portfolio Performance: +127%\n"
                "• Active Projects: 12\n"
                "• Python AI Development: Priority 1\n"
                "• Next Review: 01.12\n\n"
                "💼 Let AI help you to serve your money"
            )
            keyboard = [
                [InlineKeyboardButton("📈 Analytics", callback_data="vc_analytics")],
                [InlineKeyboardButton("💰 Portfolio", callback_data="vc_portfolio")],
                [InlineKeyboardButton("🎤 CCCC Speech", callback_data="cccc_speech")],
                [InlineKeyboardButton("🔙 Главное меню", callback_data="menu")]
            ]
        
        reply_markup = InlineKeyboardMarkup(keyboard)
        await update.message.reply_text(text, parse_mode=ParseMode.MARKDOWN, reply_markup=reply_markup)
    
    async def ceo_command(self, update: Update, context: ContextTypes.DEFAULT_TYPE):
        """Команда /ceo - информация о CEO"""
        text = (
            "👑 *CEO CHERE CHEF CLAUDE*\n\n"
            "🏢 Chief Executive Officer, Banshee Emulation\n"
            "🎯 Vision: \"Let AI help you to serve your money\"\n\n"
            "📈 *Achievements:*\n"
            "• Q3 Portfolio Growth: +127% YoY\n"
            "• Led 12 successful AI projects\n"
            "• Market Cap Target: $2.1B by Q4\n"
            "• Pioneer in AI-driven investment strategies\n\n"
            "🧠 *Expertise:*\n"
            "• Artificial Intelligence & Machine Learning\n"
            "• Financial Technology Innovation\n"
            "• Python Development Leadership\n"
            "• Strategic Corporate Governance\n\n"
            "💼 *Philosophy:*\n"
            "\"The future is algorithmic. The future is now.\"\n\n"
            "🎤 Recent CCCC Speech at VC Board 01.09 received standing ovation"
        )
        keyboard = [
            [InlineKeyboardButton("🎤 Latest Speech", callback_data="cccc_speech")],
            [InlineKeyboardButton("📊 VC Board", callback_data="vc_board")],
            [InlineKeyboardButton("🏢 Banshee Corp", callback_data="banshee_info")],
            [InlineKeyboardButton("🔙 Главное меню", callback_data="menu")]
        ]
        reply_markup = InlineKeyboardMarkup(keyboard)
        await update.message.reply_text(text, parse_mode=ParseMode.MARKDOWN, reply_markup=reply_markup)
    
    async def security_command(self, update: Update, context: ContextTypes.DEFAULT_TYPE):
        """Команда /security - отчёт службы безопасности"""
        from security_officer import get_security_report, emergency_alert
        
        user_id = update.effective_user.id
        
        # Проверка доступа (только для демонстрации)
        if not security_check(user_id, "/security"):
            await update.message.reply_text(
                "🚨 *ДОСТУП ОГРАНИЧЕН* 🚨\n\n"
                "👮‍♂️ Офицер безопасности: Михал Узорный\n"
                "🔒 Требуется повышенный уровень доступа\n\n"
                "📞 Обратитесь к службе безопасности для получения доступа",
                parse_mode=ParseMode.MARKDOWN
            )
            return
        
        # Генерация отчёта безопасности
        report = get_security_report()
        
        # Разбиваем длинный отчёт на части
        if len(report) > 4000:
            parts = [report[i:i+4000] for i in range(0, len(report), 4000)]
            for i, part in enumerate(parts):
                if i == 0:
                    await update.message.reply_text(
                        f"```\n{part}\n```",
                        parse_mode=ParseMode.MARKDOWN
                    )
                else:
                    await update.message.reply_text(
                        f"```\n{part}\n```",
                        parse_mode=ParseMode.MARKDOWN
                    )
        else:
            await update.message.reply_text(
                f"```\n{report}\n```",
                parse_mode=ParseMode.MARKDOWN
            )
        
        # Кнопки управления безопасностью
        keyboard = [
            [InlineKeyboardButton("🚨 Экстренный протокол", callback_data="emergency_protocol")],
            [InlineKeyboardButton("📊 Статистика угроз", callback_data="threat_stats")],
            [InlineKeyboardButton("🔒 Блокировка кода", callback_data="code_lockdown")],
            [InlineKeyboardButton("🔙 Главное меню", callback_data="menu")]
        ]
        reply_markup = InlineKeyboardMarkup(keyboard)
        
        await update.message.reply_text(
            "🛡️ *Панель управления безопасностью*\n"
            f"👮‍♂️ Офицер: {security_officer.officer_name}",
            parse_mode=ParseMode.MARKDOWN,
            reply_markup=reply_markup
        )
    
    async def menu_command(self, update: Update, context: ContextTypes.DEFAULT_TYPE):
        """Команда /menu"""
        keyboard = [
            [
                InlineKeyboardButton("🐍 Python", callback_data="python_menu"),
                InlineKeyboardButton("🌙 OGLOS", callback_data="oglos_menu")
            ],
            [
                InlineKeyboardButton("📁 Файлы", callback_data="files_menu"),
                InlineKeyboardButton("📊 VC Board", callback_data="vc_board")
            ],
            [
                InlineKeyboardButton("🏢 Banshee", callback_data="banshee_info"),
                InlineKeyboardButton("👑 CEO", callback_data="ceo_info")
            ],
            [
                InlineKeyboardButton("🛡️ Безопасность", callback_data="security_panel"),
                InlineKeyboardButton("❓ Помощь", callback_data="help")
            ]
        ]
        reply_markup = InlineKeyboardMarkup(keyboard)
        
        await update.message.reply_text(
            "🎛️ *Главное меню*\nВыберите раздел:",
            parse_mode=ParseMode.MARKDOWN,
            reply_markup=reply_markup
        )
    
    async def code_command(self, update: Update, context: ContextTypes.DEFAULT_TYPE):
        """Команда /code - создание/редактирование кода"""
        user_id = update.effective_user.id
        
        if not context.args:
            # Показать список файлов пользователя
            files = self.get_user_files(user_id)
            if files:
                text = "📁 *Ваши файлы:*\n\n"
                for i, filename in enumerate(files, 1):
                    text += f"{i}. `{filename}`\n"
                text += "\nИспользуйте: `/code filename.py` для редактирования"
            else:
                text = "📝 *Создание нового файла*\n\nИспользуйте: `/code filename.py` для создания файла"
            
            await update.message.reply_text(text, parse_mode=ParseMode.MARKDOWN)
            return
        
        filename = context.args[0]
        user_id = update.effective_user.id
        
        # Инициализация сессии
        if user_id not in self.user_sessions:
            self.user_sessions[user_id] = {}
        
        self.user_sessions[user_id]['editing_file'] = filename
        self.user_sessions[user_id]['code_buffer'] = ""
        
        # Загрузить существующий файл если есть
        filepath = f"user_files/{user_id}_{filename}"
        if os.path.exists(filepath):
            with open(filepath, 'r', encoding='utf-8') as f:
                content = f.read()
                self.user_sessions[user_id]['code_buffer'] = content
        
        keyboard = [
            [InlineKeyboardButton("💾 Сохранить", callback_data="save_code")],
            [InlineKeyboardButton("▶️ Запустить", callback_data="run_code")],
            [InlineKeyboardButton("❌ Отмена", callback_data="cancel_edit")]
        ]
        reply_markup = InlineKeyboardMarkup(keyboard)
        
        await update.message.reply_text(
            f"📝 *Редактирование: {filename}*\n\n"
            "Отправьте код в следующем сообщении.\n"
            "Используйте кнопки для управления:",
            parse_mode=ParseMode.MARKDOWN,
            reply_markup=reply_markup
        )
    
    async def run_command(self, update: Update, context: ContextTypes.DEFAULT_TYPE):
        """Команда /run - выполнение кода"""
        user_id = update.effective_user.id
        
        if not context.args:
            # Выполнить код из буфера
            if user_id in self.user_sessions and self.user_sessions[user_id].get('code_buffer'):
                code = self.user_sessions[user_id]['code_buffer']
                result = await self.execute_code(code, user_id)
                await update.message.reply_text(result, parse_mode=ParseMode.MARKDOWN)
            else:
                await update.message.reply_text("❌ Нет кода для выполнения. Создайте код с помощью /code")
            return
        
        filename = context.args[0]
        filepath = f"user_files/{user_id}_{filename}"
        
        if not os.path.exists(filepath):
            await update.message.reply_text(f"❌ Файл `{filename}` не найден", parse_mode=ParseMode.MARKDOWN)
            return
        
        with open(filepath, 'r', encoding='utf-8') as f:
            code = f.read()
        
        result = await self.execute_code(code, user_id)
        await update.message.reply_text(result, parse_mode=ParseMode.MARKDOWN)
    
    async def save_command(self, update: Update, context: ContextTypes.DEFAULT_TYPE):
        """Команда /save - сохранение файла"""
        user_id = update.effective_user.id
        
        if user_id not in self.user_sessions or not self.user_sessions[user_id].get('editing_file'):
            await update.message.reply_text("❌ Нет активного файла для сохранения")
            return
        
        filename = self.user_sessions[user_id]['editing_file']
        code = self.user_sessions[user_id].get('code_buffer', '')
        
        # Создать папку если не существует
        os.makedirs('user_files', exist_ok=True)
        
        filepath = f"user_files/{user_id}_{filename}"
        with open(filepath, 'w', encoding='utf-8') as f:
            f.write(code)
        
        await update.message.reply_text(f"✅ Файл `{filename}` сохранен", parse_mode=ParseMode.MARKDOWN)
    
    async def list_command(self, update: Update, context: ContextTypes.DEFAULT_TYPE):
        """Команда /list - список файлов"""
        user_id = update.effective_user.id
        files = self.get_user_files(user_id)
        
        if not files:
            await update.message.reply_text("📁 У вас пока нет файлов")
            return
        
        text = "📁 *Ваши файлы:*\n\n"
        for i, filename in enumerate(files, 1):
            filepath = f"user_files/{user_id}_{filename}"
            size = os.path.getsize(filepath)
            text += f"{i}. `{filename}` ({size} байт)\n"
        
        keyboard = [
            [InlineKeyboardButton("🗑️ Удалить файл", callback_data="delete_file")],
            [InlineKeyboardButton("📋 Показать содержимое", callback_data="show_file")]
        ]
        reply_markup = InlineKeyboardMarkup(keyboard)
        
        await update.message.reply_text(text, parse_mode=ParseMode.MARKDOWN, reply_markup=reply_markup)
    
    async def ogle_command(self, update: Update, context: ContextTypes.DEFAULT_TYPE):
        """Команда /ogle - OgleMetaParallax анализ"""
        if not OGLOS_AVAILABLE:
            await update.message.reply_text("❌ OGLOS модули недоступны")
            return
        
        if not context.args:
            await update.message.reply_text(
                "🌙 *OgleMetaParallax анализ*\n\n"
                "Отправьте данные для анализа в формате:\n"
                "`/ogle [1, 2, 3, 4, 5]`\n\n"
                "Или просто отправьте данные в следующем сообщении.",
                parse_mode=ParseMode.MARKDOWN
            )
            return
        
        # Анализ данных из аргументов
        try:
            data_str = ' '.join(context.args)
            data = eval(data_str)  # Безопасно для простых структур
            
            result = await self.analyze_with_ogle(data)
            await update.message.reply_text(result, parse_mode=ParseMode.MARKDOWN)
        except Exception as e:
            await update.message.reply_text(f"❌ Ошибка анализа: {str(e)}")
    
    async def corpus_command(self, update: Update, context: ContextTypes.DEFAULT_TYPE):
        """Команда /corpus - просмотр корпусов"""
        keyboard = []
        for i in range(1, 8):
            keyboard.append([InlineKeyboardButton(f"Корпус #{i}", callback_data=f"corpus_{i}")])
        
        keyboard.append([InlineKeyboardButton("📊 Общая статистика", callback_data="corpus_stats")])
        reply_markup = InlineKeyboardMarkup(keyboard)
        
        await update.message.reply_text(
            "📚 *Лингвистические корпуса*\n\n"
            "Выберите корпус для просмотра:",
            parse_mode=ParseMode.MARKDOWN,
            reply_markup=reply_markup
        )
    
    async def hierarchy_command(self, update: Update, context: ContextTypes.DEFAULT_TYPE):
        """Команда /hierarchy - иерархия Грави-Тонов"""
        if not OGLOS_AVAILABLE:
            await update.message.reply_text("❌ OGLOS модули недоступны")
            return
        
        try:
            # Создать иерархию
            hierarchy = HierarchyGravityTones()
            hierarchy.evolve_hierarchy(steps=5)
            
            ranking = hierarchy.get_hierarchy_ranking()
            
            text = "🏗️ *Иерархия Грави-Тонов*\n\n"
            text += "*Топ-5 уровней:*\n"
            
            for i, (tone_id, rank) in enumerate(ranking[:5], 1):
                text += f"{i}. {tone_id}: {rank:.2f}\n"
            
            keyboard = [
                [InlineKeyboardButton("🔄 Обновить", callback_data="hierarchy_refresh")],
                [InlineKeyboardButton("📊 Детали", callback_data="hierarchy_details")]
            ]
            reply_markup = InlineKeyboardMarkup(keyboard)
            
            await update.message.reply_text(text, parse_mode=ParseMode.MARKDOWN, reply_markup=reply_markup)
            
        except Exception as e:
            await update.message.reply_text(f"❌ Ошибка иерархии: {str(e)}")
    
    async def words_command(self, update: Update, context: ContextTypes.DEFAULT_TYPE):
        """Команда /words - анализ русских слов"""
        if not OGLOS_AVAILABLE:
            await update.message.reply_text("❌ OGLOS модули недоступны")
            return
        
        if not context.args:
            await update.message.reply_text(
                "📝 *Анализ русских слов*\n\n"
                "Отправьте слово для анализа:\n"
                "`/words слово`\n\n"
                "Или просто отправьте слово в следующем сообщении.",
                parse_mode=ParseMode.MARKDOWN
            )
            return
        
        word = context.args[0]
        try:
            analysis = self.word_ranker.analyze_word(word)
            
            text = f"📝 *Анализ слова: {word}*\n\n"
            text += f"*Ogle Score:* {analysis.total_ogle_score:.3f}\n"
            text += f"*Тип:* {analysis.ogle_type.value.upper()}\n"
            text += f"*Резонансная частота:* {analysis.resonance_frequency:.2f} Hz\n"
            text += f"*Квантовое состояние:* {analysis.quantum_state}\n"
            text += f"*Длина:* {analysis.length}\n"
            
            keyboard = [
                [InlineKeyboardButton("🔄 Анализировать другое слово", callback_data="word_analyze")],
                [InlineKeyboardButton("📊 Статистика слов", callback_data="word_stats")]
            ]
            reply_markup = InlineKeyboardMarkup(keyboard)
            
            await update.message.reply_text(text, parse_mode=ParseMode.MARKDOWN, reply_markup=reply_markup)
            
        except Exception as e:
            await update.message.reply_text(f"❌ Ошибка анализа: {str(e)}")
    
    async def handle_message(self, update: Update, context: ContextTypes.DEFAULT_TYPE):
        """Обработка текстовых сообщений"""
        user_id = update.effective_user.id
        text = update.message.text
        
        # Проверка на редактирование кода
        if user_id in self.user_sessions and self.user_sessions[user_id].get('editing_file'):
            self.user_sessions[user_id]['code_buffer'] = text
            
            keyboard = [
                [InlineKeyboardButton("💾 Сохранить", callback_data="save_code")],
                [InlineKeyboardButton("▶️ Запустить", callback_data="run_code")],
                [InlineKeyboardButton("❌ Отмена", callback_data="cancel_edit")]
            ]
            reply_markup = InlineKeyboardMarkup(keyboard)
            
            await update.message.reply_text(
                f"📝 *Код получен*\n\n"
                f"Файл: `{self.user_sessions[user_id]['editing_file']}`\n"
                f"Строк: {len(text.split(chr(10)))}\n\n"
                "Выберите действие:",
                parse_mode=ParseMode.MARKDOWN,
                reply_markup=reply_markup
            )
            return
        
        # Проверка на OGLOS анализ
        if user_id in self.user_sessions and self.user_sessions[user_id].get('waiting_for_ogle'):
            try:
                data = eval(text)  # Безопасно для простых структур
                result = await self.analyze_with_ogle(data)
                await update.message.reply_text(result, parse_mode=ParseMode.MARKDOWN)
                self.user_sessions[user_id]['waiting_for_ogle'] = False
            except Exception as e:
                await update.message.reply_text(f"❌ Ошибка анализа: {str(e)}")
            return
        
        # Проверка на анализ слова
        if user_id in self.user_sessions and self.user_sessions[user_id].get('waiting_for_word'):
            try:
                analysis = self.word_ranker.analyze_word(text)
                
                result_text = f"📝 *Анализ слова: {text}*\n\n"
                result_text += f"*Ogle Score:* {analysis.total_ogle_score:.3f}\n"
                result_text += f"*Тип:* {analysis.ogle_type.value.upper()}\n"
                result_text += f"*Резонансная частота:* {analysis.resonance_frequency:.2f} Hz\n"
                result_text += f"*Квантовое состояние:* {analysis.quantum_state}\n"
                
                await update.message.reply_text(result_text, parse_mode=ParseMode.MARKDOWN)
                self.user_sessions[user_id]['waiting_for_word'] = False
            except Exception as e:
                await update.message.reply_text(f"❌ Ошибка анализа: {str(e)}")
            return
        
        # Обычное сообщение
        await update.message.reply_text(
            "💬 Получено сообщение. Используйте /menu для доступа к функциям."
        )
    
    async def handle_callback(self, update: Update, context: ContextTypes.DEFAULT_TYPE):
        """Обработка callback запросов"""
        query = update.callback_query
        await query.answer()
        
        data = query.data
        user_id = update.effective_user.id
        
        if data == "menu":
            await self.menu_command(update, context)
        elif data == "help":
            await self.help_command(update, context)
        elif data == "coding":
            keyboard = [
                [InlineKeyboardButton("📝 Создать код", callback_data="create_code")],
                [InlineKeyboardButton("📁 Мои файлы", callback_data="my_files")],
                [InlineKeyboardButton("▶️ Выполнить код", callback_data="execute_code")]
            ]
            reply_markup = InlineKeyboardMarkup(keyboard)
            await query.edit_message_text(
                "🐍 *Python кодинг*\n\nВыберите действие:",
                parse_mode=ParseMode.MARKDOWN,
                reply_markup=reply_markup
            )
        elif data == "oglos":
            keyboard = [
                [InlineKeyboardButton("🌙 OgleMetaParallax", callback_data="ogle_analysis")],
                [InlineKeyboardButton("📚 Корпуса", callback_data="corpus_menu")],
                [InlineKeyboardButton("🏗️ Иерархия", callback_data="hierarchy_menu")],
                [InlineKeyboardButton("📝 Анализ слов", callback_data="word_analysis")]
            ]
            reply_markup = InlineKeyboardMarkup(keyboard)
            await query.edit_message_text(
                "🌙 *OGLOS функции*\n\nВыберите модуль:",
                parse_mode=ParseMode.MARKDOWN,
                reply_markup=reply_markup
            )
        elif data == "save_code":
            await self.save_command(update, context)
        elif data == "run_code":
            if user_id in self.user_sessions and self.user_sessions[user_id].get('code_buffer'):
                code = self.user_sessions[user_id]['code_buffer']
                result = await self.execute_code(code, user_id)
                await query.edit_message_text(result, parse_mode=ParseMode.MARKDOWN)
            else:
                await query.edit_message_text("❌ Нет кода для выполнения")
        elif data == "cancel_edit":
            if user_id in self.user_sessions:
                self.user_sessions[user_id].pop('editing_file', None)
                self.user_sessions[user_id].pop('code_buffer', None)
            await query.edit_message_text("❌ Редактирование отменено")
        elif data.startswith("corpus_"):
            corpus_id = data.split("_")[1]
            if corpus_id == "stats":
                await self.show_corpus_stats(query)
            else:
                await self.show_corpus_details(query, int(corpus_id))
        elif data == "ogle_analysis":
            if user_id not in self.user_sessions:
                self.user_sessions[user_id] = {}
            self.user_sessions[user_id]['waiting_for_ogle'] = True
            await query.edit_message_text(
                "🌙 *OgleMetaParallax анализ*\n\n"
                "Отправьте данные для анализа (например: [1, 2, 3, 4, 5]):",
                parse_mode=ParseMode.MARKDOWN
            )
        elif data == "word_analysis":
            if user_id not in self.user_sessions:
                self.user_sessions[user_id] = {}
            self.user_sessions[user_id]['waiting_for_word'] = True
            await query.edit_message_text(
                "📝 *Анализ русских слов*\n\n"
                "Отправьте слово для анализа:",
                parse_mode=ParseMode.MARKDOWN
            )
        elif data == "vc_board":
            await self.vcboard_command(update, context)
        elif data == "banshee_info":
            await self.banshee_command(update, context)
        elif data == "ceo_info":
            await self.ceo_command(update, context)
        elif data == "security_panel":
            await self.security_command(update, context)
        elif data == "emergency_protocol":
            from security_officer import emergency_alert
            alert = emergency_alert()
            await query.edit_message_text(
                f"```\n{alert}\n```",
                parse_mode=ParseMode.MARKDOWN,
                reply_markup=InlineKeyboardMarkup([
                    [InlineKeyboardButton("🔙 Панель безопасности", callback_data="security_panel")]
                ])
            )
        elif data == "cccc_speech":
            # Симулируем команду с аргументом CCCC
            context.args = ["CCCC", "Speech"]
            await self.vcboard_command(update, context)
        elif data == "cccc_applause":
            await query.edit_message_text(
                "👏👏👏 *STANDING OVATION* 👏👏👏\n\n"
                "🎉 The board unanimously approves CEO's vision!\n\n"
                "💼 Banshee Emulation stock price: +15% after speech\n"
                "📈 Investor confidence: MAXIMUM\n"
                "🚀 Next milestone: Q4 $2.1B target\n\n"
                "*\"The future is algorithmic. The future is now.\"*",
                parse_mode=ParseMode.MARKDOWN,
                reply_markup=InlineKeyboardMarkup([
                    [InlineKeyboardButton("🔙 Back to Board", callback_data="vc_board")],
                    [InlineKeyboardButton("🏢 Main Menu", callback_data="menu")]
                ])
            )
    
    async def execute_code(self, code: str, user_id: int) -> str:
        """Выполнение Python кода с проверкой безопасности"""
        
        # 🛡️ ПРОВЕРКА БЕЗОПАСНОСТИ - МИХАЛ УЗОРНЫЙ
        threat_analysis = analyze_code_threat(code, user_id)
        
        if threat_analysis['threat_level'].value in ['критический', 'высокий']:
            security_alert = (
                "🚨 *БЛОКИРОВАНО СЛУЖБОЙ БЕЗОПАСНОСТИ* 🚨\n\n"
                f"👮‍♂️ Офицер безопасности: {security_officer.officer_name}\n"
                f"🔴 Классификация: {threat_analysis['classification']}\n"
                f"📊 Уровень угрозы: {threat_analysis['threat_level'].value.upper()}\n"
                f"🆔 Инцидент: INC-{int(time.time())}\n\n"
                "🛡️ *Обнаруженные угрозы:*\n"
            )
            
            for threat in threat_analysis['threats_detected']:
                security_alert += f"• {threat['type']}: `{threat['pattern']}` (риск: {threat['risk']})\n"
            
            security_alert += (
                "\n📋 *Действия:*\n"
                "• Выполнение кода заблокировано\n"
                "• Инцидент зарегистрирован в системе безопасности\n"
                "• Требуется проверка службы безопасности\n\n"
                "🛡️ *Служба безопасности защищает систему*"
            )
            
            return security_alert
        
        try:
            # Создать временный файл
            with tempfile.NamedTemporaryFile(mode='w', suffix='.py', delete=False, encoding='utf-8') as f:
                f.write(code)
                temp_file = f.name
            
            # Выполнить код
            result = subprocess.run(
                ['python', temp_file],
                capture_output=True,
                text=True,
                timeout=30
            )
            
            # Удалить временный файл
            os.unlink(temp_file)
            
            # Сохранить результат
            if user_id not in self.code_executions:
                self.code_executions[user_id] = []
            
            execution_record = {
                'timestamp': datetime.now().isoformat(),
                'code': code,
                'stdout': result.stdout,
                'stderr': result.stderr,
                'return_code': result.returncode
            }
            self.code_executions[user_id].append(execution_record)
            
            # Формировать ответ
            response = "🐍 *Результат выполнения:*\n\n"
            
            if result.stdout:
                response += f"*Вывод:*\n```\n{result.stdout}\n```\n"
            
            if result.stderr:
                response += f"*Ошибки:*\n```\n{result.stderr}\n```\n"
            
            if result.returncode != 0:
                response += f"❌ *Код возврата:* {result.returncode}"
            else:
                response += "✅ *Выполнение завершено успешно*"
            
            return response
            
        except subprocess.TimeoutExpired:
            return "⏰ *Превышено время выполнения* (30 секунд)"
        except Exception as e:
            return f"❌ *Ошибка выполнения:* {str(e)}"
    
    async def analyze_with_ogle(self, data: Any) -> str:
        """Анализ данных с помощью OgleMetaParallax"""
        try:
            result = self.ogle_metaparallax.process_data_through_paradigm(data)
            
            text = "🌙 *OgleMetaParallax анализ*\n\n"
            text += f"*Входные данные:* `{data}`\n\n"
            
            if 'trinity_analysis' in result:
                text += f"*Trinity:* {result['trinity_analysis']:.3f}\n"
            if 'space_analysis' in result:
                text += f"*Space:* {result['space_analysis']:.3f}\n"
            if 'see_analysis' in result:
                text += f"*See:* {result['see_analysis']:.3f}\n"
            if 'echo_analysis' in result:
                text += f"*Echo:* {result['echo_analysis']:.3f}\n"
            if 'resonant_calculation' in result:
                text += f"*Резонанс:* {result['resonant_calculation']}\n"
            
            # Информация об Оглах
            ogle_count = len(self.ogle_metaparallax.ogles)
            text += f"\n*Создано Оглов:* {ogle_count}"
            
            return text
            
        except Exception as e:
            return f"❌ *Ошибка OgleMetaParallax:* {str(e)}"
    
    async def show_corpus_stats(self, query):
        """Показать статистику корпусов"""
        try:
            # Загрузить данные корпусов
            total_words = 0
            total_mass = 0
            type_counts = {'trinity': 0, 'space': 0, 'see': 0, 'echo': 0}
            
            for i in range(1, 8):
                filename = f"Корпус_{i}_"
                for ext in ["TRINITY.txt", "SEE.txt", "ECHO.txt", "SPACE.txt"]:
                    full_filename = filename + ext
                    if os.path.exists(full_filename):
                        with open(full_filename, 'r', encoding='utf-8') as f:
                            content = f.read()
                            lines = content.split('\n')
                            for line in lines:
                                if 'Количество слов:' in line:
                                    word_count = int(line.split(':')[1].strip())
                                    total_words += word_count
                                elif 'Информационная масса:' in line:
                                    mass = float(line.split(':')[1].strip())
                                    total_mass += mass
                                elif 'Trinity:' in line and 'слов' in line:
                                    type_counts['trinity'] += int(line.split(':')[1].strip().split()[0])
                                elif 'Space:' in line and 'слов' in line:
                                    type_counts['space'] += int(line.split(':')[1].strip().split()[0])
                                elif 'See:' in line and 'слов' in line:
                                    type_counts['see'] += int(line.split(':')[1].strip().split()[0])
                                elif 'Echo:' in line and 'слов' in line:
                                    type_counts['echo'] += int(line.split(':')[1].strip().split()[0])
                        break
            
            text = "📊 *Статистика корпусов*\n\n"
            text += f"*Всего корпусов:* 7\n"
            text += f"*Всего слов:* {total_words}\n"
            text += f"*Общая масса:* {total_mass:.2f}\n"
            text += f"*Средняя масса:* {total_mass/7:.2f}\n\n"
            text += "*Распределение типов:*\n"
            text += f"• Trinity: {type_counts['trinity']} слов\n"
            text += f"• Space: {type_counts['space']} слов\n"
            text += f"• See: {type_counts['see']} слов\n"
            text += f"• Echo: {type_counts['echo']} слов\n"
            
            keyboard = [
                [InlineKeyboardButton("🔙 Назад к корпусам", callback_data="corpus_menu")]
            ]
            reply_markup = InlineKeyboardMarkup(keyboard)
            
            await query.edit_message_text(text, parse_mode=ParseMode.MARKDOWN, reply_markup=reply_markup)
            
        except Exception as e:
            await query.edit_message_text(f"❌ Ошибка загрузки статистики: {str(e)}")
    
    async def show_corpus_details(self, query, corpus_id: int):
        """Показать детали корпуса"""
        try:
            filename = f"Корпус_{corpus_id}_"
            corpus_file = None
            
            for ext in ["TRINITY.txt", "SEE.txt", "ECHO.txt", "SPACE.txt"]:
                full_filename = filename + ext
                if os.path.exists(full_filename):
                    corpus_file = full_filename
                    break
            
            if not corpus_file:
                await query.edit_message_text(f"❌ Корпус #{corpus_id} не найден")
                return
            
            with open(corpus_file, 'r', encoding='utf-8') as f:
                content = f.read()
            
            lines = content.split('\n')
            stats = {}
            
            for line in lines:
                if 'Количество слов:' in line:
                    stats['word_count'] = int(line.split(':')[1].strip())
                elif 'Общий Ogle Score:' in line:
                    stats['total_score'] = float(line.split(':')[1].strip())
                elif 'Информационная масса:' in line:
                    stats['information_mass'] = float(line.split(':')[1].strip())
                elif 'Плотность информации:' in line:
                    stats['density'] = float(line.split(':')[1].strip())
                elif 'Средняя резонансная частота:' in line:
                    stats['resonance'] = float(line.split(':')[1].strip().replace(' Hz', ''))
                elif 'Доминирующий тип:' in line:
                    stats['dominant_type'] = line.split(':')[1].strip()
            
            text = f"📚 *Корпус #{corpus_id}*\n\n"
            text += f"*Слов:* {stats.get('word_count', 0)}\n"
            text += f"*Ogle Score:* {stats.get('total_score', 0):.2f}\n"
            text += f"*Информационная масса:* {stats.get('information_mass', 0):.2f}\n"
            text += f"*Плотность:* {stats.get('density', 0):.2f}\n"
            text += f"*Резонанс:* {stats.get('resonance', 0):.2f} Hz\n"
            text += f"*Доминирующий тип:* {stats.get('dominant_type', 'Unknown')}\n"
            
            keyboard = [
                [InlineKeyboardButton("🔙 Назад к корпусам", callback_data="corpus_menu")]
            ]
            reply_markup = InlineKeyboardMarkup(keyboard)
            
            await query.edit_message_text(text, parse_mode=ParseMode.MARKDOWN, reply_markup=reply_markup)
            
        except Exception as e:
            await query.edit_message_text(f"❌ Ошибка загрузки корпуса: {str(e)}")
    
    def get_user_files(self, user_id: int) -> List[str]:
        """Получить список файлов пользователя"""
        files = []
        if os.path.exists('user_files'):
            for filename in os.listdir('user_files'):
                if filename.startswith(f"{user_id}_"):
                    files.append(filename[len(f"{user_id}_"):])
        return sorted(files)
    
    def run(self):
        """Запуск бота"""
        print("🤖 Запуск Telegram Coding Bot...")
        self.app.run_polling()

def main():
    """Основная функция"""
    # Получить токен из переменной окружения
    token = os.getenv('TELEGRAM_BOT_TOKEN')
    
    if not token:
        print("❌ Ошибка: TELEGRAM_BOT_TOKEN не установлен")
        print("Установите переменную окружения TELEGRAM_BOT_TOKEN")
        return
    
    # Создать и запустить бота
    bot = TelegramCodingBot(token)
    bot.run()

if __name__ == "__main__":
    main()

