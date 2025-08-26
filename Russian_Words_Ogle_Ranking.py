#!/usr/bin/env python3
"""
Russian Words OgleMetaParallax Ranking
Ранжирование русских слов по OgleMetaParallax

Система анализа слов через:
- Trinity (троичность)
- Space (пространство)
- See (восприятие)
- Echo (резонанс)

Author: kvarengi
Repository: https://github.com/kvarengi/OGLOS
"""

import math
import time
import re
import numpy as np
from typing import Dict, List, Tuple, Any
from dataclasses import dataclass
from collections import defaultdict
import random

# Импортируем OgleMetaParallax
from OgleMetaParallax import OgleMetaParallax, OgleType, ogle_metaparallax

@dataclass
class WordAnalysis:
    """Анализ слова по OgleMetaParallax"""
    word: str
    length: int
    syllables: int
    consonants: int
    vowels: int
    trinity_score: float
    space_score: float
    see_score: float
    echo_score: float
    total_ogle_score: float
    ogle_type: OgleType
    resonance_frequency: float
    quantum_state: str
    
    def __post_init__(self):
        self.id = f"word_{self.word}_{int(time.time() * 1000)}"

class RussianWordsOgleRanker:
    """Система ранжирования русских слов по OgleMetaParallax"""
    
    def __init__(self):
        self.ogle_metaparallax = ogle_metaparallax
        self.word_analyses: Dict[str, WordAnalysis] = {}
        self.word_rankings: List[Tuple[str, float]] = []
        
        # Русские гласные и согласные
        self.vowels = set('аеёиоуыэюя')
        self.consonants = set('бвгджзйклмнпрстфхцчшщ')
        
        # Частотные характеристики русских букв
        self.letter_frequencies = {
            'а': 8.01, 'б': 1.59, 'в': 4.73, 'г': 1.69, 'д': 2.98,
            'е': 8.45, 'ё': 0.01, 'ж': 0.94, 'з': 1.64, 'и': 7.37,
            'й': 1.21, 'к': 3.49, 'л': 4.40, 'м': 3.21, 'н': 6.70,
            'о': 10.97, 'п': 2.81, 'р': 4.73, 'с': 6.26, 'т': 6.09,
            'у': 2.62, 'ф': 0.26, 'х': 0.97, 'ц': 0.48, 'ч': 1.44,
            'ш': 0.73, 'щ': 0.31, 'ъ': 0.01, 'ы': 1.90, 'ь': 1.74,
            'э': 0.32, 'ю': 0.64, 'я': 2.01
        }
        
        # Семантические веса для разных типов слов
        self.semantic_weights = {
            'существительное': 1.0,
            'глагол': 1.2,
            'прилагательное': 0.9,
            'наречие': 0.8,
            'местоимение': 0.7,
            'предлог': 0.5,
            'союз': 0.6,
            'частица': 0.4,
            'междометие': 1.5
        }
    
    def count_syllables(self, word: str) -> int:
        """Подсчет слогов в слове"""
        word = word.lower()
        syllable_count = 0
        prev_is_vowel = False
        
        for char in word:
            if char in self.vowels:
                if not prev_is_vowel:
                    syllable_count += 1
                prev_is_vowel = True
            else:
                prev_is_vowel = False
        
        return max(1, syllable_count)
    
    def analyze_word_trinity(self, word: str) -> float:
        """Анализ слова через Trinity (троичность)"""
        word = word.lower()
        
        # Троичность по длине
        length_factor = min(3.0, len(word) / 3.0)
        
        # Троичность по слогам
        syllables = self.count_syllables(word)
        syllable_factor = min(3.0, syllables / 3.0)
        
        # Троичность по буквам (частотный анализ)
        frequency_sum = sum(self.letter_frequencies.get(char, 0) for char in word)
        frequency_factor = min(3.0, frequency_sum / 30.0)
        
        # Троичность по симметрии
        symmetry_score = 0
        if len(word) >= 2:
            for i in range(len(word) // 2):
                if word[i] == word[-(i+1)]:
                    symmetry_score += 1
        symmetry_factor = min(3.0, symmetry_score / 3.0)
        
        # Итоговый Trinity score
        trinity_score = (length_factor + syllable_factor + frequency_factor + symmetry_factor) / 4.0
        
        return trinity_score
    
    def analyze_word_space(self, word: str) -> float:
        """Анализ слова через Space (пространство)"""
        word = word.lower()
        
        # Пространство по буквам (геометрическое представление)
        letter_positions = []
        for i, char in enumerate(word):
            # Позиция в алфавите (0-32)
            if char in self.letter_frequencies:
                pos = list(self.letter_frequencies.keys()).index(char)
                letter_positions.append(pos)
        
        if not letter_positions:
            return 0.0
        
        # Пространственное распределение
        spatial_variance = np.var(letter_positions) if len(letter_positions) > 1 else 0
        spatial_factor = min(3.0, spatial_variance / 100.0)
        
        # Пространство по длине слова
        length_space = min(3.0, len(word) / 5.0)
        
        # Пространство по уникальным буквам
        unique_letters = len(set(word))
        uniqueness_factor = min(3.0, unique_letters / 10.0)
        
        # Пространство по повторениям
        repetition_score = 0
        for char in set(word):
            count = word.count(char)
            if count > 1:
                repetition_score += count - 1
        repetition_factor = min(3.0, repetition_score / 5.0)
        
        # Итоговый Space score
        space_score = (spatial_factor + length_space + uniqueness_factor + repetition_factor) / 4.0
        
        return space_score
    
    def analyze_word_see(self, word: str) -> float:
        """Анализ слова через See (восприятие)"""
        word = word.lower()
        
        # Восприятие по гласным/согласным
        vowel_count = sum(1 for char in word if char in self.vowels)
        consonant_count = sum(1 for char in word if char in self.consonants)
        
        vowel_consonant_ratio = vowel_count / max(1, consonant_count)
        ratio_factor = min(3.0, vowel_consonant_ratio * 2.0)
        
        # Восприятие по частотности букв
        avg_frequency = sum(self.letter_frequencies.get(char, 0) for char in word) / len(word)
        frequency_factor = min(3.0, avg_frequency / 5.0)
        
        # Восприятие по слогам
        syllables = self.count_syllables(word)
        syllable_factor = min(3.0, syllables / 4.0)
        
        # Восприятие по сложности (чередование гласных/согласных)
        complexity_score = 0
        prev_is_vowel = None
        for char in word:
            is_vowel = char in self.vowels
            if prev_is_vowel is not None and prev_is_vowel != is_vowel:
                complexity_score += 1
            prev_is_vowel = is_vowel
        complexity_factor = min(3.0, complexity_score / 5.0)
        
        # Итоговый See score
        see_score = (ratio_factor + frequency_factor + syllable_factor + complexity_factor) / 4.0
        
        return see_score
    
    def analyze_word_echo(self, word: str) -> float:
        """Анализ слова через Echo (резонанс)"""
        word = word.lower()
        
        # Резонанс по повторениям букв
        echo_score = 0
        for char in set(word):
            count = word.count(char)
            if count > 1:
                echo_score += count * 0.5
        
        echo_factor = min(3.0, echo_score / 3.0)
        
        # Резонанс по рифмам (окончания)
        rhyme_patterns = ['ать', 'ить', 'еть', 'ать', 'ый', 'ой', 'ая', 'ое']
        rhyme_score = 0
        for pattern in rhyme_patterns:
            if word.endswith(pattern):
                rhyme_score += 1
        
        rhyme_factor = min(3.0, rhyme_score * 2.0)
        
        # Резонанс по звуковым группам
        sound_groups = ['ст', 'тр', 'пр', 'кр', 'бл', 'гл', 'др', 'жр']
        sound_score = 0
        for group in sound_groups:
            if group in word:
                sound_score += 1
        
        sound_factor = min(3.0, sound_score * 1.5)
        
        # Резонанс по длине (эхо в длинных словах)
        length_echo = min(3.0, len(word) / 8.0)
        
        # Итоговый Echo score
        echo_score = (echo_factor + rhyme_factor + sound_factor + length_echo) / 4.0
        
        return echo_score
    
    def determine_ogle_type(self, trinity: float, space: float, see: float, echo: float) -> OgleType:
        """Определение типа Огла на основе анализа"""
        scores = [trinity, space, see, echo]
        max_score = max(scores)
        
        if max_score == trinity:
            return OgleType.TRINITY
        elif max_score == space:
            return OgleType.SPACE
        elif max_score == see:
            return OgleType.SEE
        elif max_score == echo:
            return OgleType.ECHO
        else:
            return OgleType.TRINITY  # По умолчанию
    
    def calculate_resonance_frequency(self, word: str) -> float:
        """Расчет резонансной частоты слова"""
        word = word.lower()
        
        # Базовая частота Шумана
        base_frequency = 7.83
        
        # Модификаторы
        length_modifier = len(word) * 0.1
        vowel_modifier = sum(1 for char in word if char in self.vowels) * 0.5
        consonant_modifier = sum(1 for char in word if char in self.consonants) * 0.3
        
        # Итоговая частота
        frequency = base_frequency + length_modifier + vowel_modifier + consonant_modifier
        
        return frequency
    
    def determine_quantum_state(self, total_score: float) -> str:
        """Определение квантового состояния"""
        if total_score >= 8.0:
            return "Superposition"
        elif total_score >= 6.0:
            return "Entangled"
        elif total_score >= 4.0:
            return "Coherent"
        elif total_score >= 2.0:
            return "Decoherent"
        else:
            return "Void"
    
    def analyze_word(self, word: str) -> WordAnalysis:
        """Полный анализ слова по OgleMetaParallax"""
        # Очищаем слово от лишних символов
        clean_word = re.sub(r'[^а-яё]', '', word.lower())
        
        if not clean_word:
            return None
        
        # Анализ по компонентам
        trinity_score = self.analyze_word_trinity(clean_word)
        space_score = self.analyze_word_space(clean_word)
        see_score = self.analyze_word_see(clean_word)
        echo_score = self.analyze_word_echo(clean_word)
        
        # Общий Ogle score
        total_score = (trinity_score + space_score + see_score + echo_score) / 4.0
        
        # Определяем тип Огла
        ogle_type = self.determine_ogle_type(trinity_score, space_score, see_score, echo_score)
        
        # Резонансная частота
        resonance_frequency = self.calculate_resonance_frequency(clean_word)
        
        # Квантовое состояние
        quantum_state = self.determine_quantum_state(total_score)
        
        # Создаем анализ
        analysis = WordAnalysis(
            word=clean_word,
            length=len(clean_word),
            syllables=self.count_syllables(clean_word),
            consonants=sum(1 for char in clean_word if char in self.consonants),
            vowels=sum(1 for char in clean_word if char in self.vowels),
            trinity_score=trinity_score,
            space_score=space_score,
            see_score=see_score,
            echo_score=echo_score,
            total_ogle_score=total_score,
            ogle_type=ogle_type,
            resonance_frequency=resonance_frequency,
            quantum_state=quantum_state
        )
        
        return analysis
    
    def analyze_word_list(self, words: List[str]) -> List[WordAnalysis]:
        """Анализ списка слов"""
        analyses = []
        
        for word in words:
            analysis = self.analyze_word(word)
            if analysis:
                analyses.append(analysis)
                self.word_analyses[analysis.id] = analysis
        
        return analyses
    
    def rank_words(self) -> List[Tuple[str, float]]:
        """Ранжирование слов по Ogle score"""
        rankings = []
        
        for analysis in self.word_analyses.values():
            rankings.append((analysis.word, analysis.total_ogle_score))
        
        # Сортируем по убыванию score
        rankings.sort(key=lambda x: x[1], reverse=True)
        
        self.word_rankings = rankings
        return rankings
    
    def get_word_statistics(self) -> Dict[str, Any]:
        """Статистика по анализу слов"""
        if not self.word_analyses:
            return {}
        
        total_words = len(self.word_analyses)
        scores = [analysis.total_ogle_score for analysis in self.word_analyses.values()]
        
        # Распределение по типам Оглов
        ogle_type_counts = defaultdict(int)
        quantum_state_counts = defaultdict(int)
        
        for analysis in self.word_analyses.values():
            ogle_type_counts[analysis.ogle_type.value] += 1
            quantum_state_counts[analysis.quantum_state] += 1
        
        return {
            "total_words": total_words,
            "average_score": sum(scores) / len(scores),
            "max_score": max(scores),
            "min_score": min(scores),
            "ogle_type_distribution": dict(ogle_type_counts),
            "quantum_state_distribution": dict(quantum_state_counts),
            "average_resonance_frequency": sum(a.resonance_frequency for a in self.word_analyses.values()) / total_words
        }

# Список русских слов для анализа
RUSSIAN_WORDS = [
    # Существительные
    "человек", "мир", "время", "жизнь", "работа", "дом", "город", "страна", "книга", "слово",
    "мысль", "идея", "проблема", "решение", "вопрос", "ответ", "сила", "энергия", "свет", "тень",
    "путь", "дорога", "окно", "дверь", "стена", "пол", "потолок", "небо", "земля", "вода",
    "огонь", "воздух", "камень", "дерево", "цветок", "трава", "птица", "рыба", "зверь", "насекомое",
    
    # Глаголы
    "быть", "жить", "думать", "говорить", "слушать", "видеть", "чувствовать", "понимать", "знать", "учить",
    "работать", "создавать", "строить", "разрушать", "любить", "ненавидеть", "бояться", "надеяться", "верить", "сомневаться",
    "идти", "бежать", "лететь", "плыть", "ехать", "стоять", "сидеть", "лежать", "спать", "бодрствовать",
    
    # Прилагательные
    "большой", "маленький", "хороший", "плохой", "красивый", "уродливый", "сильный", "слабый", "умный", "глупый",
    "быстрый", "медленный", "горячий", "холодный", "теплый", "прохладный", "светлый", "темный", "яркий", "тусклый",
    "новый", "старый", "молодой", "древний", "современный", "классический", "традиционный", "инновационный",
    
    # Абстрактные понятия
    "счастье", "любовь", "дружба", "правда", "ложь", "добро", "зло", "красота", "мудрость", "знание",
    "вера", "надежда", "свобода", "равенство", "справедливость", "честь", "достоинство", "гордость", "стыд", "вина",
    "радость", "печаль", "гнев", "спокойствие", "волнение", "уверенность", "сомнение", "уважение", "презрение", "благодарность"
]

def main():
    """Основная функция"""
    print("Russian Words OgleMetaParallax Ranking")
    print("=" * 50)
    
    # Создаем анализатор
    ranker = RussianWordsOgleRanker()
    
    # Анализируем слова
    print(f"🔍 Анализ {len(RUSSIAN_WORDS)} русских слов...")
    analyses = ranker.analyze_word_list(RUSSIAN_WORDS)
    print(f"✅ Проанализировано {len(analyses)} слов")
    
    # Ранжируем слова
    print("\n🏆 Ранжирование слов по Ogle score:")
    rankings = ranker.rank_words()
    
    # Выводим топ-20
    print("\nТоп-20 слов по OgleMetaParallax:")
    for i, (word, score) in enumerate(rankings[:20]):
        analysis = next(a for a in analyses if a.word == word)
        print(f"{i+1:2d}. {word:12s} | Score: {score:.3f} | Type: {analysis.ogle_type.value:8s} | State: {analysis.quantum_state}")
    
    # Статистика
    print("\n📊 Статистика анализа:")
    stats = ranker.get_word_statistics()
    for key, value in stats.items():
        if isinstance(value, dict):
            print(f"  {key}:")
            for k, v in value.items():
                print(f"    {k}: {v}")
        else:
            print(f"  {key}: {value:.3f}" if isinstance(value, float) else f"  {key}: {value}")
    
    # Сохраняем в файл
    save_to_file(rankings, analyses)
    
    print("\n🎉 Ранжирование русских слов по OgleMetaParallax завершено!")

def save_to_file(rankings: List[Tuple[str, float]], analyses: List[WordAnalysis]):
    """Сохранение результатов в файл ОГЛ_словарь"""
    filename = "ОГЛ_словарь.txt"
    
    with open(filename, 'w', encoding='utf-8') as f:
        f.write("ОГЛ_СЛОВАРЬ - Ранжирование русских слов по OgleMetaParallax\n")
        f.write("=" * 60 + "\n\n")
        f.write("Автор: kvarengi\n")
        f.write("Система: OgleMetaParallax (Trinity, Space, See, Echo)\n")
        f.write(f"Дата создания: {time.strftime('%Y-%m-%d %H:%M:%S')}\n\n")
        
        # Общая статистика
        total_words = len(rankings)
        f.write(f"Всего слов: {total_words}\n")
        f.write(f"Средний Ogle score: {sum(score for _, score in rankings) / total_words:.3f}\n\n")
        
        # Полный рейтинг
        f.write("ПОЛНЫЙ РЕЙТИНГ СЛОВ:\n")
        f.write("-" * 60 + "\n")
        f.write("Ранг | Слово        | Ogle Score | Тип Огла  | Квантовое состояние | Резонанс\n")
        f.write("-" * 60 + "\n")
        
        for i, (word, score) in enumerate(rankings):
            analysis = next(a for a in analyses if a.word == word)
            f.write(f"{i+1:4d} | {word:12s} | {score:9.3f} | {analysis.ogle_type.value:8s} | {analysis.quantum_state:16s} | {analysis.resonance_frequency:7.2f} Hz\n")
        
        # Детальный анализ топ-10
        f.write("\n\nДЕТАЛЬНЫЙ АНАЛИЗ ТОП-10 СЛОВ:\n")
        f.write("=" * 60 + "\n")
        
        for i, (word, score) in enumerate(rankings[:10]):
            analysis = next(a for a in analyses if a.word == word)
            f.write(f"\n{i+1}. {word.upper()}\n")
            f.write(f"   Ogle Score: {score:.3f}\n")
            f.write(f"   Тип Огла: {analysis.ogle_type.value}\n")
            f.write(f"   Квантовое состояние: {analysis.quantum_state}\n")
            f.write(f"   Резонансная частота: {analysis.resonance_frequency:.2f} Hz\n")
            f.write(f"   Длина: {analysis.length} букв\n")
            f.write(f"   Слоги: {analysis.syllables}\n")
            f.write(f"   Гласные: {analysis.vowels}, Согласные: {analysis.consonants}\n")
            f.write(f"   Trinity: {analysis.trinity_score:.3f}\n")
            f.write(f"   Space: {analysis.space_score:.3f}\n")
            f.write(f"   See: {analysis.see_score:.3f}\n")
            f.write(f"   Echo: {analysis.echo_score:.3f}\n")
        
        # Распределение по типам Оглов
        f.write("\n\nРАСПРЕДЕЛЕНИЕ ПО ТИПАМ ОГЛОВ:\n")
        f.write("-" * 40 + "\n")
        
        ogle_type_counts = defaultdict(int)
        for analysis in analyses:
            ogle_type_counts[analysis.ogle_type.value] += 1
        
        for ogle_type, count in sorted(ogle_type_counts.items()):
            percentage = (count / total_words) * 100
            f.write(f"{ogle_type:12s}: {count:3d} слов ({percentage:5.1f}%)\n")
        
        # Распределение по квантовым состояниям
        f.write("\nРАСПРЕДЕЛЕНИЕ ПО КВАНТОВЫМ СОСТОЯНИЯМ:\n")
        f.write("-" * 40 + "\n")
        
        quantum_state_counts = defaultdict(int)
        for analysis in analyses:
            quantum_state_counts[analysis.quantum_state] += 1
        
        for state, count in sorted(quantum_state_counts.items()):
            percentage = (count / total_words) * 100
            f.write(f"{state:16s}: {count:3d} слов ({percentage:5.1f}%)\n")
    
    print(f"✅ Результаты сохранены в файл: {filename}")

if __name__ == "__main__":
    main()
