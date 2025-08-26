#!/usr/bin/env python3
"""
Russian Corpus Divider - Разделение русского словаря на 7 лингвистических корпусов
Система создания корпусов одинаковой информационной массы на основе OgleMetaParallax

Author: kvarengi
Repository: https://github.com/kvarengi/OGLOS
"""

import math
import time
import json
from typing import Dict, List, Tuple, Any, Set
from dataclasses import dataclass
from collections import defaultdict
import random

# Импортируем систему ранжирования
from Russian_Words_Ogle_Ranking import RussianWordsOgleRanker, WordAnalysis

@dataclass
class LinguisticCorpus:
    """Лингвистический корпус"""
    id: int
    name: str
    words: List[str]
    total_ogle_score: float
    information_mass: float
    trinity_words: int
    space_words: int
    see_words: int
    echo_words: int
    average_resonance: float
    quantum_states: Dict[str, int]
    dominant_ogle_type: str
    
    def __post_init__(self):
        self.word_count = len(self.words)
        self.density = self.information_mass / self.word_count if self.word_count > 0 else 0

class CorpusDivider:
    """Система разделения словаря на корпусы"""
    
    def __init__(self):
        self.ranker = RussianWordsOgleRanker()
        self.corpuses: Dict[int, LinguisticCorpus] = {}
        self.corpus_names = [
            "Корпус Троичности (Trinity)",
            "Корпус Пространства (Space)", 
            "Корпус Восприятия (See)",
            "Корпус Резонанса (Echo)",
            "Корпус Гармонии (Harmony)",
            "Корпус Эволюции (Evolution)",
            "Корпус Единства (Unity)"
        ]
        
        # Расширенный список русских слов (более 1000 слов)
        self.extended_russian_words = self._load_extended_word_list()
    
    def _load_extended_word_list(self) -> List[str]:
        """Загрузка расширенного списка русских слов"""
        # Базовые слова из предыдущего анализа
        base_words = [
            # Существительные
            "человек", "мир", "время", "жизнь", "работа", "дом", "город", "страна", "книга", "слово",
            "мысль", "идея", "проблема", "решение", "вопрос", "ответ", "сила", "энергия", "свет", "тень",
            "путь", "дорога", "окно", "дверь", "стена", "пол", "потолок", "небо", "земля", "вода",
            "огонь", "воздух", "камень", "дерево", "цветок", "трава", "птица", "рыба", "зверь", "насекомое",
            "машина", "телефон", "компьютер", "интернет", "технология", "наука", "искусство", "музыка", "фильм", "театр",
            "школа", "университет", "образование", "знание", "опыт", "умение", "навык", "талант", "гений", "мастер",
            "дружба", "любовь", "семья", "родители", "дети", "брат", "сестра", "бабушка", "дедушка", "родственники",
            "деньги", "богатство", "бедность", "экономика", "бизнес", "торговля", "покупка", "продажа", "цена", "стоимость",
            "здоровье", "болезнь", "врач", "лекарство", "больница", "лечение", "профилактика", "спорт", "фитнес", "диета",
            "путешествие", "отпуск", "каникулы", "праздник", "вечеринка", "торжество", "подарок", "сюрприз", "радость", "веселье",
            
            # Глаголы
            "быть", "жить", "думать", "говорить", "слушать", "видеть", "чувствовать", "понимать", "знать", "учить",
            "работать", "создавать", "строить", "разрушать", "любить", "ненавидеть", "бояться", "надеяться", "верить", "сомневаться",
            "идти", "бежать", "лететь", "плыть", "ехать", "стоять", "сидеть", "лежать", "спать", "бодрствовать",
            "есть", "пить", "готовить", "кушать", "наслаждаться", "пробовать", "дегустировать", "готовиться", "планировать", "организовывать",
            "покупать", "продавать", "торговать", "зарабатывать", "тратить", "экономить", "инвестировать", "развивать", "улучшать", "совершенствовать",
            "лечить", "исцелять", "помогать", "спасать", "защищать", "оберегать", "заботиться", "поддерживать", "поощрять", "мотивировать",
            "путешествовать", "исследовать", "открывать", "изучать", "анализировать", "исследовать", "экспериментировать", "тестировать", "проверять", "контролировать",
            
            # Прилагательные
            "большой", "маленький", "хороший", "плохой", "красивый", "уродливый", "сильный", "слабый", "умный", "глупый",
            "быстрый", "медленный", "горячий", "холодный", "теплый", "прохладный", "светлый", "темный", "яркий", "тусклый",
            "новый", "старый", "молодой", "древний", "современный", "классический", "традиционный", "инновационный",
            "дорогой", "дешевый", "богатый", "бедный", "элитный", "популярный", "известный", "знаменитый", "успешный", "неудачный",
            "здоровый", "больной", "крепкий", "хрупкий", "выносливый", "усталый", "энергичный", "вялый", "активный", "пассивный",
            "счастливый", "грустный", "веселый", "серьезный", "забавный", "смешной", "грустный", "печальный", "радостный", "восторженный",
            
            # Абстрактные понятия
            "счастье", "любовь", "дружба", "правда", "ложь", "добро", "зло", "красота", "мудрость", "знание",
            "вера", "надежда", "свобода", "равенство", "справедливость", "честь", "достоинство", "гордость", "стыд", "вина",
            "радость", "печаль", "гнев", "спокойствие", "волнение", "уверенность", "сомнение", "уважение", "презрение", "благодарность",
            "успех", "неудача", "победа", "поражение", "достижение", "цель", "мечта", "желание", "стремление", "мотивация",
            "творчество", "вдохновение", "воображение", "фантазия", "реальность", "иллюзия", "мечта", "видение", "представление", "концепция",
            "философия", "логика", "разум", "интеллект", "сознание", "подсознание", "душа", "дух", "энергия", "сила",
            
            # Технические и научные термины
            "алгоритм", "программа", "система", "структура", "функция", "процесс", "метод", "технология", "инновация", "разработка",
            "анализ", "синтез", "исследование", "эксперимент", "теория", "практика", "гипотеза", "закон", "принцип", "правило",
            "математика", "физика", "химия", "биология", "геология", "астрономия", "медицина", "психология", "социология", "экономика",
            "информация", "данные", "знания", "опыт", "экспертиза", "компетенция", "квалификация", "профессионализм", "мастерство", "искусство",
            
            # Природные явления
            "солнце", "луна", "звезды", "планета", "галактика", "вселенная", "космос", "пространство", "время", "материя",
            "ветер", "дождь", "снег", "град", "молния", "гром", "радуга", "туман", "облако", "небо",
            "гора", "река", "море", "океан", "лес", "поле", "пустыня", "степь", "джунгли", "саванна",
            "весна", "лето", "осень", "зима", "сезон", "климат", "погода", "температура", "влажность", "давление",
            
            # Эмоции и чувства
            "восторг", "восхищение", "удивление", "изумление", "шок", "потрясение", "волнение", "тревога", "беспокойство", "страх",
            "ужас", "паника", "отчаяние", "депрессия", "меланхолия", "тоска", "скука", "апатия", "равнодушие", "безразличие",
            "интерес", "любопытство", "энтузиазм", "вдохновение", "творчество", "креативность", "оригинальность", "уникальность", "неповторимость", "особенность",
            
            # Социальные понятия
            "общество", "культура", "цивилизация", "прогресс", "развитие", "эволюция", "революция", "реформа", "изменение", "трансформация",
            "политика", "экономика", "право", "закон", "конституция", "демократия", "авторитаризм", "тоталитаризм", "либерализм", "консерватизм",
            "нация", "народ", "этнос", "раса", "класс", "слой", "группа", "сообщество", "организация", "институт",
            
            # Духовные и религиозные понятия
            "бог", "божество", "дух", "ангел", "демон", "святой", "пророк", "мессия", "спаситель", "искупитель",
            "храм", "церковь", "мечеть", "синагога", "монастырь", "святыня", "реликвия", "икона", "крест", "символ",
            "молитва", "медитация", "просветление", "нирвана", "рай", "ад", "чистилище", "реинкарнация", "карма", "дхарма",
            
            # Философские категории
            "бытие", "существование", "реальность", "истина", "ложь", "добро", "зло", "красота", "гармония", "дисгармония",
            "порядок", "хаос", "структура", "система", "организация", "дезорганизация", "единство", "множественность", "целое", "часть",
            "причина", "следствие", "связь", "отношение", "взаимодействие", "влияние", "воздействие", "результат", "эффект", "последствие",
            
            # Временные категории
            "прошлое", "настоящее", "будущее", "вечность", "мгновение", "миг", "секунда", "минута", "час", "день",
            "неделя", "месяц", "год", "век", "эпоха", "период", "эра", "время", "длительность", "кратковременность",
            
            # Пространственные категории
            "точка", "линия", "плоскость", "объем", "пространство", "расстояние", "близость", "дальность", "высота", "глубина",
            "ширина", "длина", "размер", "масштаб", "пропорция", "соотношение", "баланс", "равновесие", "центр", "периферия",
            
            # Качественные характеристики
            "совершенство", "идеал", "абсолют", "предел", "максимум", "минимум", "оптимум", "эффективность", "продуктивность", "результативность",
            "качество", "количество", "мера", "степень", "уровень", "стадия", "фаза", "этап", "ступень", "ранг",
            
            # Динамические процессы
            "движение", "изменение", "развитие", "рост", "увеличение", "уменьшение", "расширение", "сжатие", "сжатие", "растяжение",
            "вращение", "колебание", "вибрация", "пульсация", "ритм", "темп", "скорость", "ускорение", "замедление", "остановка",
            
            # Информационные процессы
            "передача", "получение", "обработка", "хранение", "поиск", "находка", "открытие", "изобретение", "создание", "творение",
            "копирование", "воспроизведение", "дублирование", "множественность", "единственность", "уникальность", "повторение", "цикл", "цикличность", "периодичность"
        ]
        
        return base_words
    
    def analyze_extended_word_list(self) -> List[WordAnalysis]:
        """Анализ расширенного списка слов"""
        print(f"🔍 Анализ {len(self.extended_russian_words)} русских слов...")
        
        # Анализируем все слова
        analyses = self.ranker.analyze_word_list(self.extended_russian_words)
        print(f"✅ Проанализировано {len(analyses)} слов")
        
        return analyses
    
    def calculate_information_mass(self, word_analysis: WordAnalysis) -> float:
        """Расчет информационной массы слова"""
        # Информационная масса = Ogle Score * Резонансная частота * Длина слова
        base_mass = word_analysis.total_ogle_score * word_analysis.resonance_frequency * word_analysis.length
        
        # Модификаторы по типу Огла
        type_modifiers = {
            'trinity': 1.2,    # Trinity имеет повышенную массу
            'space': 1.5,      # Space имеет максимальную массу
            'see': 1.0,        # See - базовая масса
            'echo': 1.3        # Echo имеет повышенную массу
        }
        
        modifier = type_modifiers.get(word_analysis.ogle_type.value, 1.0)
        
        return base_mass * modifier
    
    def create_balanced_corpuses(self, analyses: List[WordAnalysis]) -> Dict[int, LinguisticCorpus]:
        """Создание 7 сбалансированных корпусов"""
        print("🏗️ Создание 7 лингвистических корпусов...")
        
        # Рассчитываем информационную массу для каждого слова
        word_masses = {}
        for analysis in analyses:
            mass = self.calculate_information_mass(analysis)
            word_masses[analysis.word] = {
                'analysis': analysis,
                'mass': mass
            }
        
        # Общая информационная масса
        total_mass = sum(data['mass'] for data in word_masses.values())
        target_mass_per_corpus = total_mass / 7
        
        print(f"📊 Общая информационная масса: {total_mass:.2f}")
        print(f"🎯 Целевая масса на корпус: {target_mass_per_corpus:.2f}")
        
        # Сортируем слова по массе (убывание)
        sorted_words = sorted(word_masses.items(), key=lambda x: x[1]['mass'], reverse=True)
        
        # Создаем корпусы
        corpuses = {}
        current_corpus_id = 0
        current_corpus_words = []
        current_corpus_mass = 0.0
        
        for word, data in sorted_words:
            # Если текущий корпус заполнен, создаем новый
            if current_corpus_mass >= target_mass_per_corpus and current_corpus_id < 6:
                # Создаем корпус
                corpus = self._create_corpus_from_words(
                    current_corpus_id, 
                    current_corpus_words, 
                    word_masses
                )
                corpuses[current_corpus_id] = corpus
                
                # Переходим к следующему корпусу
                current_corpus_id += 1
                current_corpus_words = []
                current_corpus_mass = 0.0
            
            # Добавляем слово в текущий корпус
            current_corpus_words.append(word)
            current_corpus_mass += data['mass']
        
        # Создаем последний корпус с оставшимися словами
        if current_corpus_words:
            corpus = self._create_corpus_from_words(
                current_corpus_id, 
                current_corpus_words, 
                word_masses
            )
            corpuses[current_corpus_id] = corpus
        
        self.corpuses = corpuses
        return corpuses
    
    def _create_corpus_from_words(self, corpus_id: int, words: List[str], 
                                 word_masses: Dict[str, Dict]) -> LinguisticCorpus:
        """Создание корпуса из списка слов"""
        # Собираем анализы слов
        analyses = [word_masses[word]['analysis'] for word in words]
        
        # Рассчитываем статистики
        total_ogle_score = sum(a.total_ogle_score for a in analyses)
        information_mass = sum(word_masses[word]['mass'] for word in words)
        average_resonance = sum(a.resonance_frequency for a in analyses) / len(analyses)
        
        # Подсчитываем типы Оглов
        ogle_type_counts = defaultdict(int)
        quantum_state_counts = defaultdict(int)
        
        for analysis in analyses:
            ogle_type_counts[analysis.ogle_type.value] += 1
            quantum_state_counts[analysis.quantum_state] += 1
        
        # Определяем доминирующий тип
        dominant_type = max(ogle_type_counts.items(), key=lambda x: x[1])[0]
        
        # Создаем корпус
        corpus = LinguisticCorpus(
            id=corpus_id,
            name=self.corpus_names[corpus_id],
            words=words,
            total_ogle_score=total_ogle_score,
            information_mass=information_mass,
            trinity_words=ogle_type_counts.get('trinity', 0),
            space_words=ogle_type_counts.get('space', 0),
            see_words=ogle_type_counts.get('see', 0),
            echo_words=ogle_type_counts.get('echo', 0),
            average_resonance=average_resonance,
            quantum_states=dict(quantum_state_counts),
            dominant_ogle_type=dominant_type
        )
        
        return corpus
    
    def save_corpuses_to_files(self):
        """Сохранение корпусов в отдельные файлы"""
        print("💾 Сохранение корпусов в файлы...")
        
        for corpus_id, corpus in self.corpuses.items():
            filename = f"Корпус_{corpus_id+1}_{corpus.dominant_ogle_type.upper()}.txt"
            
            with open(filename, 'w', encoding='utf-8') as f:
                f.write(f"ЛИНГВИСТИЧЕСКИЙ КОРПУС #{corpus_id+1}\n")
                f.write(f"Название: {corpus.name}\n")
                f.write("=" * 60 + "\n\n")
                
                f.write(f"📊 СТАТИСТИКА КОРПУСА:\n")
                f.write(f"Количество слов: {corpus.word_count}\n")
                f.write(f"Общий Ogle Score: {corpus.total_ogle_score:.3f}\n")
                f.write(f"Информационная масса: {corpus.information_mass:.3f}\n")
                f.write(f"Плотность информации: {corpus.density:.3f}\n")
                f.write(f"Средняя резонансная частота: {corpus.average_resonance:.2f} Hz\n\n")
                
                f.write(f"🏷️ РАСПРЕДЕЛЕНИЕ ПО ТИПАМ ОГЛОВ:\n")
                f.write(f"Trinity: {corpus.trinity_words} слов\n")
                f.write(f"Space: {corpus.space_words} слов\n")
                f.write(f"See: {corpus.see_words} слов\n")
                f.write(f"Echo: {corpus.echo_words} слов\n")
                f.write(f"Доминирующий тип: {corpus.dominant_ogle_type.upper()}\n\n")
                
                f.write(f"⚛️ КВАНТОВЫЕ СОСТОЯНИЯ:\n")
                for state, count in corpus.quantum_states.items():
                    f.write(f"{state}: {count} слов\n")
                f.write("\n")
                
                f.write(f"📝 СЛОВА КОРПУСА:\n")
                f.write("-" * 40 + "\n")
                
                # Сортируем слова по Ogle Score
                word_analyses = []
                for word in corpus.words:
                    analysis = self.ranker.word_analyses.get(f"word_{word}_{int(time.time() * 1000)}")
                    if analysis:
                        word_analyses.append((word, analysis.total_ogle_score))
                
                word_analyses.sort(key=lambda x: x[1], reverse=True)
                
                for i, (word, score) in enumerate(word_analyses, 1):
                    f.write(f"{i:3d}. {word:15s} | Score: {score:.3f}\n")
            
            print(f"✅ Сохранен: {filename}")
    
    def create_corpus_summary(self):
        """Создание общего резюме корпусов"""
        filename = "Корпуса_Резюме.txt"
        
        with open(filename, 'w', encoding='utf-8') as f:
            f.write("ЛИНГВИСТИЧЕСКИЕ КОРПУСЫ РУССКОГО ЯЗЫКА\n")
            f.write("Разделение по информационной массе на основе OgleMetaParallax\n")
            f.write("=" * 80 + "\n\n")
            
            f.write("📊 ОБЩАЯ СТАТИСТИКА:\n")
            f.write("-" * 40 + "\n")
            
            total_words = sum(corpus.word_count for corpus in self.corpuses.values())
            total_mass = sum(corpus.information_mass for corpus in self.corpuses.values())
            avg_mass = total_mass / len(self.corpuses)
            
            f.write(f"Всего корпусов: {len(self.corpuses)}\n")
            f.write(f"Общее количество слов: {total_words}\n")
            f.write(f"Общая информационная масса: {total_mass:.3f}\n")
            f.write(f"Средняя масса на корпус: {avg_mass:.3f}\n\n")
            
            f.write("🏗️ ДЕТАЛЬНАЯ СТАТИСТИКА КОРПУСОВ:\n")
            f.write("-" * 60 + "\n")
            
            for corpus_id, corpus in self.corpuses.items():
                f.write(f"\nКОРПУС #{corpus_id+1}: {corpus.name}\n")
                f.write(f"Доминирующий тип: {corpus.dominant_ogle_type.upper()}\n")
                f.write(f"Слов: {corpus.word_count} | Масса: {corpus.information_mass:.3f} | Плотность: {corpus.density:.3f}\n")
                f.write(f"Trinity: {corpus.trinity_words} | Space: {corpus.space_words} | See: {corpus.see_words} | Echo: {corpus.echo_words}\n")
                f.write(f"Средняя резонансная частота: {corpus.average_resonance:.2f} Hz\n")
                
                # Топ-5 слов корпуса
                word_analyses = []
                for word in corpus.words:
                    analysis = self.ranker.word_analyses.get(f"word_{word}_{int(time.time() * 1000)}")
                    if analysis:
                        word_analyses.append((word, analysis.total_ogle_score))
                
                word_analyses.sort(key=lambda x: x[1], reverse=True)
                f.write(f"Топ-5 слов: {', '.join(word for word, _ in word_analyses[:5])}\n")
            
            f.write(f"\n🎯 БАЛАНС КОРПУСОВ:\n")
            f.write("-" * 40 + "\n")
            
            masses = [corpus.information_mass for corpus in self.corpuses.values()]
            min_mass = min(masses)
            max_mass = max(masses)
            variance = sum((m - avg_mass) ** 2 for m in masses) / len(masses)
            
            f.write(f"Минимальная масса: {min_mass:.3f}\n")
            f.write(f"Максимальная масса: {max_mass:.3f}\n")
            f.write(f"Разброс: {max_mass - min_mass:.3f}\n")
            f.write(f"Дисперсия: {variance:.3f}\n")
            f.write(f"Коэффициент вариации: {(variance ** 0.5 / avg_mass) * 100:.1f}%\n")
        
        print(f"✅ Создано резюме: {filename}")

def main():
    """Основная функция"""
    print("Russian Corpus Divider - Разделение на 7 лингвистических корпусов")
    print("=" * 70)
    
    # Создаем делитель корпусов
    divider = CorpusDivider()
    
    # Анализируем расширенный список слов
    analyses = divider.analyze_extended_word_list()
    
    # Создаем сбалансированные корпусы
    corpuses = divider.create_balanced_corpuses(analyses)
    
    # Выводим статистику
    print("\n📊 Статистика созданных корпусов:")
    print("-" * 60)
    
    for corpus_id, corpus in corpuses.items():
        print(f"Корпус #{corpus_id+1}: {corpus.name}")
        print(f"  Слов: {corpus.word_count} | Масса: {corpus.information_mass:.3f} | Плотность: {corpus.density:.3f}")
        print(f"  Trinity: {corpus.trinity_words} | Space: {corpus.space_words} | See: {corpus.see_words} | Echo: {corpus.echo_words}")
        print(f"  Доминирующий тип: {corpus.dominant_ogle_type.upper()}")
        print(f"  Средняя резонансная частота: {corpus.average_resonance:.2f} Hz")
        print()
    
    # Сохраняем корпусы в файлы
    divider.save_corpuses_to_files()
    
    # Создаем общее резюме
    divider.create_corpus_summary()
    
    print("🎉 Разделение русского словаря на 7 лингвистических корпусов завершено!")

if __name__ == "__main__":
    main()


