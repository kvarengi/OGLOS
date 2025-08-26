#!/usr/bin/env python3
"""
OGLE Code Evaluation - Оценка кода по ОГЛ-Когерентности
Система оценки Python кода через OGLOS resonance и выплата наличными
"""

import os
import re
import hashlib
from datetime import datetime
from decimal import Decimal, ROUND_HALF_UP
from typing import Dict, List, Any, Optional

try:
    from OgleMetaParallax import OgleMetaParallax, ogle_metaparallax
    OGLOS_AVAILABLE = True
except ImportError:
    OGLOS_AVAILABLE = False

class OGLECodeEvaluator:
    """Оценщик кода по ОГЛ-резонансу"""

    def __init__(self):
        self.evaluator_name = "OGLE:CODE"
        self.base_reward_usdt = Decimal('100')  # базовая награда в US4DT
        self.max_multiplier = Decimal('5.0')    # максимальный множитель
        self.cash_pool = Decimal('50000')       # пул наличных US4DT

    def _code_complexity_score(self, code: str) -> Decimal:
        """Оценка сложности кода"""
        lines = len([l for l in code.split('\n') if l.strip()])
        functions = len(re.findall(r'def\s+\w+', code))
        classes = len(re.findall(r'class\s+\w+', code))
        imports = len(re.findall(r'(?:import|from)\s+\w+', code))

        complexity = Decimal(str(lines * 0.1 + functions * 2 + classes * 3 + imports * 1))
        return min(complexity, Decimal('100'))

    def _code_quality_score(self, code: str) -> Decimal:
        """Оценка качества кода"""
        quality = Decimal('50')  # базовое качество

        # Бонусы за хорошие практики
        if '"""' in code: quality += Decimal('10')  # документация
        if re.search(r'\w+\s*:\s*\w+', code): quality += Decimal('5')  # типизация
        if 'try:' in code and 'except' in code: quality += Decimal('10')  # обработка ошибок
        if len(re.findall(r'^\s*#', code, re.MULTILINE)) > 0: quality += Decimal('5')  # комментарии

        # Штрафы за плохие практики
        if re.search(r'print\(.*\)', code): quality -= Decimal('5')  # debug prints
        if 'pass' in code: quality -= Decimal('3')  # пустые блоки

        return max(min(quality, Decimal('100')), Decimal('0'))

    def _ogle_resonance_analysis(self, code: str) -> Decimal:
        """Анализ ОГЛ-резонанса кода"""
        if not OGLOS_AVAILABLE:
            return Decimal('0.5')  # базовый резонанс без OGLOS

        try:
            # Преобразование кода в данные для анализа
            code_data = {
                'lines': code.split('\n'),
                'functions': re.findall(r'def\s+(\w+)', code),
                'classes': re.findall(r'class\s+(\w+)', code),
                'imports': re.findall(r'(?:import|from)\s+([\w.]+)', code),
                'hash': hashlib.sha256(code.encode()).hexdigest()
            }

            # Анализ через OGLOS
            resonance = ogle_metaparallax.process_data_through_paradigm(code_data)
            resonance_score = Decimal('0')

            if 'trinity_analysis' in resonance:
                resonance_score += Decimal(str(resonance['trinity_analysis']))
            if 'space_analysis' in resonance:
                resonance_score += Decimal(str(resonance['space_analysis']))
            if 'see_analysis' in resonance:
                resonance_score += Decimal(str(resonance['see_analysis']))
            if 'echo_analysis' in resonance:
                resonance_score += Decimal(str(resonance['echo_analysis']))

            # Нормализация к 0-1
            return max(min(resonance_score / Decimal('4'), Decimal('1')), Decimal('0'))

        except Exception as e:
            print(f"OGLOS analysis error: {e}")
            return Decimal('0.5')  # fallback

    def evaluate_code_resonance(self, code: str, author: str = "Anonymous") -> Dict[str, Any]:
        """Полная оценка кода по ОГЛ-резонансу"""

        complexity = self._code_complexity_score(code)
        quality = self._code_quality_score(code)
        resonance = self._ogle_resonance_analysis(code)

        # Итоговый скор ОГЛ-Когерентности
        coherence = (complexity * Decimal('0.3') + quality * Decimal('0.3') + resonance * Decimal('0.4')) / Decimal('100')

        # Расчёт награды
        multiplier = Decimal('1') + (coherence * (self.max_multiplier - Decimal('1')))
        reward_usdt = (self.base_reward_usdt * multiplier).quantize(Decimal('0.01'), rounding=ROUND_HALF_UP)

        evaluation = {
            'evaluation_id': f"OGLE-{int(datetime.now().timestamp())}",
            'timestamp': datetime.now().isoformat(),
            'author': author,
            'code_hash': hashlib.sha256(code.encode()).hexdigest(),
            'scores': {
                'complexity': float(complexity),
                'quality': float(quality),
                'ogle_resonance': float(resonance),
                'ogle_coherence': float(coherence)
            },
            'reward': {
                'base_usdt': float(self.base_reward_usdt),
                'multiplier': float(multiplier),
                'final_usdt': float(reward_usdt),
                'currency': 'US4DT'
            },
            'grade': self._get_grade(coherence),
            'recommendations': self._get_recommendations(complexity, quality, resonance)
        }

        return evaluation

    def _get_grade(self, coherence: Decimal) -> str:
        """Определение оценки по когерентности"""
        if coherence >= Decimal('0.9'):
            return 'A+ (Превосходная ОГЛ-Когерентность)'
        elif coherence >= Decimal('0.8'):
            return 'A (Высокая ОГЛ-Когерентность)'
        elif coherence >= Decimal('0.7'):
            return 'B+ (Хорошая ОГЛ-Когерентность)'
        elif coherence >= Decimal('0.6'):
            return 'B (Приемлемая ОГЛ-Когерентность)'
        elif coherence >= Decimal('0.5'):
            return 'C (Средняя ОГЛ-Когерентность)'
        elif coherence >= Decimal('0.4'):
            return 'D (Низкая ОГЛ-Когерентность)'
        else:
            return 'F (Очень низкая ОГЛ-Когерентность)'

    def _get_recommendations(self, complexity: Decimal, quality: Decimal, resonance: Decimal) -> List[str]:
        """Рекомендации по улучшению кода"""
        recs = []

        if complexity < Decimal('20'):
            recs.append("Увеличьте сложность кода - добавьте больше функций и классов")
        elif complexity > Decimal('80'):
            recs.append("Упростите код - разбейте на меньшие модули")

        if quality < Decimal('60'):
            recs.append("Улучшите качество - добавьте документацию и обработку ошибок")

        if resonance < Decimal('0.6'):
            recs.append("Повысьте ОГЛ-резонанс - используйте больше мета-символов Trinity, Space, See, Echo")

        if len(recs) == 0:
            recs.append("Код демонстрирует отличную ОГЛ-Когерентность!")

        return recs

    def payout_reward(self, evaluation: Dict[str, Any], recipient_wallet: str) -> Dict[str, Any]:
        """Выплата награды"""
        reward_amount = Decimal(str(evaluation['reward']['final_usdt']))

        if reward_amount > self.cash_pool:
            return {
                'status': 'INSUFFICIENT_FUNDS',
                'message': f'Недостаточно средств в пуле. Доступно: {self.cash_pool} US4DT'
            }

        # Симуляция транзакции
        transaction = {
            'tx_id': f"TX-{int(datetime.now().timestamp())}",
            'evaluation_id': evaluation['evaluation_id'],
            'recipient': recipient_wallet,
            'amount': float(reward_amount),
            'currency': 'US4DT',
            'timestamp': datetime.now().isoformat(),
            'blockchain': 'US4DT Treasury',
            'status': 'COMPLETED'
        }

        # Уменьшение пула
        self.cash_pool -= reward_amount

        return {
            'status': 'SUCCESS',
            'transaction': transaction,
            'remaining_pool': float(self.cash_pool)
        }

    def generate_evaluation_report(self, evaluation: Dict[str, Any], payout_result: Optional[Dict[str, Any]] = None) -> str:
        """Генерация отчёта об оценке"""

        report = f"""
═══════════════════════════════════════════════════════════════
🎯 ОТЧЁТ ОГЛ-ОЦЕНКИ КОДА - {self.evaluator_name}
═══════════════════════════════════════════════════════════════
📄 Evaluation ID: {evaluation['evaluation_id']}
👤 Author: {evaluation['author']}
⏰ Timestamp: {datetime.fromisoformat(evaluation['timestamp']).strftime('%Y-%m-%d %H:%M:%S')}

📊 СКОРЫ ОГЛ-КОГЕРЕНТНОСТИ:
╭─────────────────────────────────────────────────────────────╮
│ Сложность кода:     {evaluation['scores']['complexity']:.1f}/100     │
│ Качество кода:      {evaluation['scores']['quality']:.1f}/100        │
│ ОГЛ-Резонанс:       {evaluation['scores']['ogle_resonance']:.3f}     │
│ ОГЛ-Когерентность:  {evaluation['scores']['ogle_coherence']:.3f}     │
╰─────────────────────────────────────────────────────────────╯

🏆 ОЦЕНКА: {evaluation['grade']}

💰 НАГРАДА:
╭─────────────────────────────────────────────────────────────╮
│ Базовая награда:    {evaluation['reward']['base_usdt']:.2f} US4DT     │
│ Множитель:          {evaluation['reward']['multiplier']:.2f}x         │
│ Финальная награда:  {evaluation['reward']['final_usdt']:.2f} US4DT     │
╰─────────────────────────────────────────────────────────────╯
"""

        if payout_result and payout_result['status'] == 'SUCCESS':
            report += f"""
💸 ВЫПЛАТА:
╭─────────────────────────────────────────────────────────────╮
│ Статус:               ✅ ВЫПЛАЧЕНО                          │
│ Транзакция:           {payout_result['transaction']['tx_id']} │
│ Получатель:           {payout_result['transaction']['recipient']} │
│ Сумма:                {payout_result['transaction']['amount']:.2f} US4DT │
│ Остаток в пуле:      {payout_result['remaining_pool']:.2f} US4DT │
╰─────────────────────────────────────────────────────────────╯
"""

        report += f"""
💡 РЕКОМЕНДАЦИИ:
{chr(10).join(f"• {rec}" for rec in evaluation['recommendations'])}

🏢 Banshee Emulation Corporation
🎯 "Let AI help you to serve your money"
═══════════════════════════════════════════════════════════════
        """

        return report

def demo_evaluate_sample_code():
    """Демонстрация оценки образца кода"""
    evaluator = OGLECodeEvaluator()

    # Образец кода с хорошей ОГЛ-Когерентностью
    sample_code = '''
"""
Trinity Space See Echo - ОГЛ Когерентный код
Демонстрация мета-символов в действии
"""

def trinity_analysis(data: dict) -> float:
    """Анализ данных через Trinity мета-символ"""
    try:
        space_dimension = len(data.keys())
        see_depth = sum(len(str(v)) for v in data.values())
        echo_resonance = space_dimension * see_depth * 0.01
        return echo_resonance
    except Exception as e:
        print(f"Error in trinity analysis: {e}")
        return 0.0

class OGLEMetaParallax:
    """Класс для работы с мета-параллаксом"""

    def __init__(self):
        self.trinity = []
        self.space = {}
        self.see = set()
        self.echo = []

    def process_data_through_paradigm(self, data: dict) -> dict:
        """Обработка данных через ОГЛ парадигму"""
        result = {
            'trinity_analysis': trinity_analysis(data),
            'space_analysis': len(data),
            'see_analysis': sum(len(str(v)) for v in data.values()),
            'echo_analysis': trinity_analysis(data) * 0.1
        }
        return result

# Создание экземпляра
ogle = OGLEMetaParallax()

# Пример использования
test_data = {
    'trinity': 'space',
    'space': 'see',
    'see': 'echo',
    'echo': 'trinity'
}

result = ogle.process_data_through_paradigm(test_data)
print(f"ОГЛ-Когерентность: {result}")
'''

    # Оценка кода
    evaluation = evaluator.evaluate_code_resonance(sample_code, "SerfCoder")

    # Выплата награды
    payout = evaluator.payout_reward(evaluation, "US4DT:BANSHEE_CORP")

    # Генерация отчёта
    report = evaluator.generate_evaluation_report(evaluation, payout)

    print(report)

    # Сохранение отчёта
    filename = f"ogle_evaluation_{evaluation['evaluation_id']}.txt"
    with open(filename, 'w', encoding='utf-8') as f:
        f.write(report)

    print(f"\n📄 Отчёт сохранён: {filename}")

if __name__ == "__main__":
    demo_evaluate_sample_code()
