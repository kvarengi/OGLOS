#!/usr/bin/env python3
"""
Corpus Viewer - Веб-интерфейс для просмотра лингвистических корпусов
Интерактивный просмотр 7 корпусов русского языка на основе OgleMetaParallax

Author: kvarengi
Repository: https://github.com/kvarengi/OGLOS
"""

from flask import Flask, render_template, jsonify, request
import json
import os
from typing import Dict, List, Any
import time

app = Flask(__name__)

class CorpusViewer:
    """Система просмотра корпусов"""
    
    def __init__(self):
        self.corpus_data = {}
        self.load_corpus_data()
    
    def load_corpus_data(self):
        """Загрузка данных корпусов из файлов"""
        print("📂 Загрузка данных корпусов...")
        
        # Загружаем общее резюме
        if os.path.exists("Корпуса_Резюме.txt"):
            with open("Корпуса_Резюме.txt", 'r', encoding='utf-8') as f:
                self.summary_data = f.read()
        
        # Загружаем данные каждого корпуса
        for i in range(1, 8):
            filename = f"Корпус_{i}_"
            # Ищем файл с правильным расширением
            for ext in ["TRINITY.txt", "SEE.txt", "ECHO.txt", "SPACE.txt"]:
                full_filename = filename + ext
                if os.path.exists(full_filename):
                    with open(full_filename, 'r', encoding='utf-8') as f:
                        content = f.read()
                        self.corpus_data[i] = {
                            'filename': full_filename,
                            'content': content,
                            'id': i,
                            'name': self.get_corpus_name(i),
                            'stats': self.parse_corpus_stats(content)
                        }
                    break
        
        print(f"✅ Загружено {len(self.corpus_data)} корпусов")
    
    def get_corpus_name(self, corpus_id: int) -> str:
        """Получение названия корпуса"""
        names = {
            1: "Корпус Троичности (Trinity)",
            2: "Корпус Пространства (Space)",
            3: "Корпус Восприятия (See)",
            4: "Корпус Резонанса (Echo)",
            5: "Корпус Гармонии (Harmony)",
            6: "Корпус Эволюции (Evolution)",
            7: "Корпус Единства (Unity)"
        }
        return names.get(corpus_id, f"Корпус #{corpus_id}")
    
    def parse_corpus_stats(self, content: str) -> Dict[str, Any]:
        """Парсинг статистики корпуса из контента"""
        stats = {}
        
        lines = content.split('\n')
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
            elif 'Trinity:' in line and 'слов' in line:
                stats['trinity_count'] = int(line.split(':')[1].strip().split()[0])
            elif 'Space:' in line and 'слов' in line:
                stats['space_count'] = int(line.split(':')[1].strip().split()[0])
            elif 'See:' in line and 'слов' in line:
                stats['see_count'] = int(line.split(':')[1].strip().split()[0])
            elif 'Echo:' in line and 'слов' in line:
                stats['echo_count'] = int(line.split(':')[1].strip().split()[0])
            elif 'Доминирующий тип:' in line:
                stats['dominant_type'] = line.split(':')[1].strip()
        
        return stats
    
    def get_corpus_overview(self) -> List[Dict[str, Any]]:
        """Получение обзора всех корпусов"""
        overview = []
        
        for corpus_id, data in self.corpus_data.items():
            stats = data['stats']
            overview.append({
                'id': corpus_id,
                'name': data['name'],
                'word_count': stats.get('word_count', 0),
                'information_mass': stats.get('information_mass', 0),
                'density': stats.get('density', 0),
                'resonance': stats.get('resonance', 0),
                'dominant_type': stats.get('dominant_type', 'Unknown'),
                'trinity_count': stats.get('trinity_count', 0),
                'space_count': stats.get('space_count', 0),
                'see_count': stats.get('see_count', 0),
                'echo_count': stats.get('echo_count', 0)
            })
        
        return overview
    
    def get_corpus_details(self, corpus_id: int) -> Dict[str, Any]:
        """Получение детальной информации о корпусе"""
        if corpus_id not in self.corpus_data:
            return None
        
        data = self.corpus_data[corpus_id]
        return {
            'id': corpus_id,
            'name': data['name'],
            'content': data['content'],
            'stats': data['stats']
        }

# Создаем экземпляр просмотрщика
viewer = CorpusViewer()

@app.route('/')
def index():
    """Главная страница"""
    overview = viewer.get_corpus_overview()
    return render_template('index.html', corpuses=overview)

@app.route('/corpus/<int:corpus_id>')
def corpus_detail(corpus_id):
    """Детальная страница корпуса"""
    corpus_data = viewer.get_corpus_details(corpus_id)
    if not corpus_data:
        return "Корпус не найден", 404
    
    return render_template('corpus_detail.html', corpus=corpus_data)

@app.route('/api/corpuses')
def api_corpuses():
    """API для получения списка корпусов"""
    overview = viewer.get_corpus_overview()
    return jsonify(overview)

@app.route('/api/corpus/<int:corpus_id>')
def api_corpus_detail(corpus_id):
    """API для получения деталей корпуса"""
    corpus_data = viewer.get_corpus_details(corpus_id)
    if not corpus_data:
        return jsonify({'error': 'Корпус не найден'}), 404
    
    return jsonify(corpus_data)

@app.route('/api/stats')
def api_stats():
    """API для получения общей статистики"""
    overview = viewer.get_corpus_overview()
    
    total_words = sum(c['word_count'] for c in overview)
    total_mass = sum(c['information_mass'] for c in overview)
    avg_mass = total_mass / len(overview) if overview else 0
    
    # Распределение по типам
    total_trinity = sum(c['trinity_count'] for c in overview)
    total_space = sum(c['space_count'] for c in overview)
    total_see = sum(c['see_count'] for c in overview)
    total_echo = sum(c['echo_count'] for c in overview)
    
    return jsonify({
        'total_corpuses': len(overview),
        'total_words': total_words,
        'total_information_mass': total_mass,
        'average_mass_per_corpus': avg_mass,
        'type_distribution': {
            'trinity': total_trinity,
            'space': total_space,
            'see': total_see,
            'echo': total_echo
        },
        'corpuses': overview
    })

if __name__ == '__main__':
    print("🌐 Запуск Corpus Viewer на http://localhost:3000")
    app.run(debug=True, host='0.0.0.0', port=3000)
