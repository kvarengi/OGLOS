#!/usr/bin/env python3
"""
Eva Designer - Запросы к ИИ Сбера для генерации изображений
Система создания промптов для визуального контента Banshee Emulation
"""

import json
import time
from datetime import datetime
from typing import Dict, List, Any
from eva_designer import eva_designer

class SberAIImageRequest:
    """Класс для формирования запросов к ИИ Сбера"""
    
    def __init__(self):
        self.designer = "Ева Криэйтив"
        self.company = "Banshee Emulation Corporation"
        self.ai_service = "Сбер ИИ - Kandinsky"
        self.request_batch_id = f"SBER-{int(time.time())}"
        
    def generate_banshee_design_prompts(self) -> List[Dict[str, Any]]:
        """Генерация 5 промптов для дизайнерских изображений"""
        
        prompts = [
            {
                "image_id": "EVA-001",
                "title": "CEO CHERE CHEF CLAUDE - Корпоративный портрет",
                "category": "corporate_portrait",
                "prompt_ru": """
Создай корпоративный портрет CEO технологической компании в стиле премиум бизнеса.
Мужчина в деловом костюме, уверенный взгляд, на фоне современного офиса с AI-технологиями.
Цветовая схема: темно-синий, серебристый, белый.
Стиль: фотореалистичный, профессиональный, премиум качество.
Элементы: голограммы данных, футуристичные экраны, логотип "Banshee Emulation".
Освещение: мягкое студийное освещение, подчеркивающее статус и авторитет.
""",
                "style_keywords": ["corporate", "premium", "CEO", "technology", "professional", "leadership"],
                "color_palette": ["#1a1a2e", "#16213e", "#0f3460", "#e94560", "silver", "white"],
                "resolution": "1024x1024",
                "aspect_ratio": "1:1"
            },
            
            {
                "image_id": "EVA-002", 
                "title": "Banshee Emulation - Логотип и фирменный стиль",
                "category": "branding",
                "prompt_ru": """
Разработай современный логотип для AI-корпорации "Banshee Emulation".
Концепция: сочетание мифической банши с технологичными элементами.
Элементы дизайна: стилизованная банши в цифровом обличии, алгоритмические паттерны, binary код фон.
Типографика: современный, технологичный шрифт, четкий и читаемый.
Цвета: градиент от темно-синего к серебристому, акценты неоновым синим.
Стиль: минималистичный, векторный, масштабируемый, премиум.
Подпись: "Let AI help you to serve your money".
""",
                "style_keywords": ["logo", "branding", "AI", "fintech", "modern", "minimalist"],
                "color_palette": ["#0a0a0a", "#1e3a8a", "#3b82f6", "#60a5fa", "#e5e7eb", "#ffffff"],
                "resolution": "1024x1024",
                "aspect_ratio": "1:1"
            },
            
            {
                "image_id": "EVA-003",
                "title": "Python Bot Interface - UI/UX дизайн",
                "category": "interface_design", 
                "prompt_ru": """
Создай дизайн интерфейса для Telegram бота Python programming.
Экран: чат-интерфейс с inline кнопками, код-блоками, эмодзи иконками.
Элементы: кнопки выполнения кода, меню навигации, статус безопасности, индикаторы.
Цветовая схема: темная тема, зеленые акценты для кода, синие для кнопок.
Стиль: современный мобильный UI, читаемые шрифты, интуитивная навигация.
Детали: Python syntax highlighting, прогресс-бары, уведомления.
Branding: логотип Banshee Emulation в углу.
""",
                "style_keywords": ["UI", "UX", "telegram", "bot", "mobile", "dark_theme", "coding"],
                "color_palette": ["#0d1117", "#21262d", "#30363d", "#58a6ff", "#7c3aed", "#10b981"],
                "resolution": "1024x768",
                "aspect_ratio": "4:3"
            },
            
            {
                "image_id": "EVA-004",
                "title": "CCCC Command Center - Executive Dashboard",
                "category": "dashboard_design",
                "prompt_ru": """
Разработай дизайн executive dashboard для CEO компании.
Экран: большой мониторный интерфейс с виджетами, графиками, метриками.
Данные: финансовые показатели (+127% рост), активные проекты (12), цель $2.1B.
Виджеты: real-time графики, круговые диаграммы, карты, timeline проектов.
Цвета: темная премиум тема, золотые акценты для прибыли, красные для рисков.
Стиль: минималистичный, информативный, профессиональный, high-tech.
Элементы: AI предсказания, market trends, team status, security alerts.
""",
                "style_keywords": ["dashboard", "executive", "analytics", "fintech", "premium", "data_viz"],
                "color_palette": ["#111827", "#1f2937", "#374151", "#fbbf24", "#ef4444", "#06b6d4"],
                "resolution": "1920x1080", 
                "aspect_ratio": "16:9"
            },
            
            {
                "image_id": "EVA-005",
                "title": "Команда Banshee Emulation - Team Visual",
                "category": "team_illustration",
                "prompt_ru": """
Создай стилизованную иллюстрацию команды Banshee Emulation.
Персонажи: CEO Claude (лидер в центре), CTO SERFCODER (с ноутбуком), 
Михал Узорный (офицер безопасности), Доктор 228 (с медицинскими элементами),
Ева (дизайнер с планшетом).
Стиль: современная векторная иллюстрация, изометрия или flat design.
Окружение: современный офис, AI-технологии, мониторы с данными.
Цвета: корпоративная палитра Banshee, каждый персонаж в своем цвете.
Настроение: команда профессионалов, инновации, успех, технологичность.
Детали: каждый с атрибутами профессии, фон с элементами AI и данных.
""",
                "style_keywords": ["team", "illustration", "corporate", "characters", "flat_design", "office"],
                "color_palette": ["#1e3a8a", "#7c3aed", "#059669", "#dc2626", "#f59e0b", "#6b7280"],
                "resolution": "1200x800",
                "aspect_ratio": "3:2"
            }
        ]
        
        return prompts
    
    def format_sber_request(self, prompt_data: Dict[str, Any]) -> Dict[str, Any]:
        """Форматирование запроса для API Сбера"""
        
        request = {
            "method": "POST",
            "endpoint": "https://api.sber.ru/kandinsky/v2/generate",
            "headers": {
                "Authorization": "Bearer YOUR_SBER_TOKEN",
                "Content-Type": "application/json"
            },
            "payload": {
                "prompt": prompt_data["prompt_ru"],
                "style": "realistic" if "фотореалистичный" in prompt_data["prompt_ru"] else "artistic",
                "resolution": prompt_data["resolution"],
                "aspect_ratio": prompt_data["aspect_ratio"],
                "quality": "high",
                "steps": 50,
                "guidance_scale": 7.5,
                "negative_prompt": "размытость, низкое качество, искажения, водяные знаки",
                "seed": None,
                "batch_size": 1
            },
            "metadata": {
                "designer": self.designer,
                "company": self.company,
                "image_id": prompt_data["image_id"],
                "title": prompt_data["title"],
                "category": prompt_data["category"],
                "keywords": prompt_data["style_keywords"],
                "color_palette": prompt_data["color_palette"],
                "created_at": datetime.now().isoformat()
            }
        }
        
        return request
    
    def generate_batch_request(self) -> Dict[str, Any]:
        """Создание пакетного запроса для всех 5 изображений"""
        
        prompts = self.generate_banshee_design_prompts()
        batch_request = {
            "batch_id": self.request_batch_id,
            "designer": self.designer,
            "company": self.company,
            "ai_service": self.ai_service,
            "total_images": len(prompts),
            "created_at": datetime.now().isoformat(),
            "estimated_cost": len(prompts) * 50,  # примерно 50 руб за изображение
            "currency": "RUB",
            "requests": []
        }
        
        for prompt in prompts:
            sber_request = self.format_sber_request(prompt)
            batch_request["requests"].append(sber_request)
        
        return batch_request
    
    def export_prompts_for_manual_use(self) -> List[str]:
        """Экспорт промптов для ручного использования в Сбер ИИ"""
        
        prompts = self.generate_banshee_design_prompts()
        manual_prompts = []
        
        for i, prompt in enumerate(prompts, 1):
            manual_prompt = f"""
=== ИЗОБРАЖЕНИЕ {i}/5 ===
Название: {prompt['title']}
Категория: {prompt['category']}

ПРОМПТ ДЛЯ СБЕР ИИ:
{prompt['prompt_ru']}

Параметры:
- Разрешение: {prompt['resolution']}
- Соотношение: {prompt['aspect_ratio']}
- Ключевые слова: {', '.join(prompt['style_keywords'])}
- Цветовая палитра: {', '.join(prompt['color_palette'])}

"""
            manual_prompts.append(manual_prompt)
        
        return manual_prompts
    
    def save_requests_to_file(self, filename: str = None):
        """Сохранение запросов в файл"""
        
        if not filename:
            filename = f"eva_sber_requests_{self.request_batch_id}.json"
        
        batch_request = self.generate_batch_request()
        
        with open(filename, 'w', encoding='utf-8') as f:
            json.dump(batch_request, f, ensure_ascii=False, indent=2)
        
        return filename
    
    def create_design_brief(self) -> str:
        """Создание дизайн-брифа для проекта"""
        
        brief = f"""
╔══════════════════════════════════════════════════════════════╗
║                    ДИЗАЙН-БРИФ ОТ ЕВЫ                        ║
║              BANSHEE EMULATION CORPORATION                   ║
╚══════════════════════════════════════════════════════════════╝

👩‍🎨 Дизайнер: {self.designer}
🏢 Компания: {self.company}
🤖 ИИ-сервис: {self.ai_service}
📅 Дата создания: {datetime.now().strftime('%Y-%m-%d %H:%M')}
🆔 ID проекта: {self.request_batch_id}

🎯 ЦЕЛЬ ПРОЕКТА:
Создание визуального контента для Banshee Emulation Corporation
- Корпоративная идентичность
- UI/UX материалы
- Executive презентации
- Team branding

🎨 СТИЛЬ И НАПРАВЛЕНИЕ:
• Современный tech/fintech дизайн
• Премиум корпоративный стиль
• AI-ориентированная эстетика
• Минималистичный и функциональный

🌈 ЦВЕТОВАЯ ПАЛИТРА:
Основные: темно-синий (#1e3a8a), серебристый, белый
Акценты: неоновый синий (#3b82f6), золотой (#fbbf24)
Дополнительные: фиолетовый (#7c3aed), зеленый (#059669)

📊 ТЕХНИЧЕСКАЯ ИНФОРМАЦИЯ:
• Разрешения: от 1024x768 до 1920x1080
• Форматы: PNG, JPG (высокое качество)
• Стили: от фотореализма до векторной графики
• Применение: цифровые платформы, презентации

💰 БЮДЖЕТ И СРОКИ:
• Стоимость генерации: ~250 рублей (5 изображений)
• Время генерации: 15-30 минут
• Ревизии: до 2 итераций на изображение
• Финальная обработка: 1-2 часа

🎭 КОНЦЕПЦИЯ "LET AI HELP YOU TO SERVE YOUR MONEY":
Все изображения должны отражать философию компании:
- Доверие к AI технологиям
- Финансовый успех и рост
- Алгоритмическое будущее
- Премиум качество услуг

📋 ТЕХНИЧЕСКОЕ ЗАДАНИЕ НА 5 ИЗОБРАЖЕНИЙ:

1️⃣ CEO CLAUDE - Корпоративный портрет лидера
2️⃣ BRANDING - Логотип и фирменный стиль
3️⃣ BOT UI - Интерфейс Python бота
4️⃣ DASHBOARD - Executive панель управления
5️⃣ TEAM - Иллюстрация команды

🚀 ДАЛЬНЕЙШИЕ ПЛАНЫ:
После получения изображений:
- Интеграция в презентации CEO
- Обновление корпоративного сайта
- Создание маркетинговых материалов
- Развитие visual identity

═══════════════════════════════════════════════════════════════
👩‍🎨 Ева Криэйтив, Senior Designer
🏢 Banshee Emulation Corporation
📧 eva@banshee-emulation.com
═══════════════════════════════════════════════════════════════
        """
        
        return brief

# Глобальный экземпляр генератора запросов
sber_ai_generator = SberAIImageRequest()

def create_sber_requests() -> Dict[str, Any]:
    """Внешний API для создания запросов"""
    return sber_ai_generator.generate_batch_request()

def get_manual_prompts() -> List[str]:
    """Внешний API для получения ручных промптов"""
    return sber_ai_generator.export_prompts_for_manual_use()

def save_design_brief(filename: str = "eva_design_brief.txt") -> str:
    """Внешний API для сохранения брифа"""
    brief = sber_ai_generator.create_design_brief()
    with open(filename, 'w', encoding='utf-8') as f:
        f.write(brief)
    return filename

if __name__ == "__main__":
    # Демонстрация создания запросов к Сбер ИИ
    print("🎨 Генерация запросов к Сбер ИИ от дизайнера Евы...")
    print(f"👩‍🎨 Дизайнер: {sber_ai_generator.designer}")
    print(f"🆔 Проект: {sber_ai_generator.request_batch_id}")
    
    # Создание пакетного запроса
    print("\n📋 Создание пакетного запроса...")
    batch = create_sber_requests()
    print(f"Всего изображений: {batch['total_images']}")
    print(f"Примерная стоимость: {batch['estimated_cost']} {batch['currency']}")
    
    # Сохранение файлов
    print("\n💾 Сохранение файлов...")
    requests_file = sber_ai_generator.save_requests_to_file()
    brief_file = save_design_brief()
    
    print(f"Запросы сохранены: {requests_file}")
    print(f"Дизайн-бриф сохранён: {brief_file}")
    
    # Вывод ручных промптов
    print("\n📝 ПРОМПТЫ ДЛЯ РУЧНОГО ИСПОЛЬЗОВАНИЯ В СБЕР ИИ:")
    print("=" * 60)
    
    manual_prompts = get_manual_prompts()
    for prompt in manual_prompts:
        print(prompt)
        print("-" * 60)
