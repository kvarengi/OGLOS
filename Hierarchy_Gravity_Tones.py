"""
Hierarchy Gravity Tones Module
Модуль Иерархии с ранжированием по Грави-Тонам

Основан на:
- Масны (Mass Units)
- Кватернионы (Quaternions)
- Гравитация (Gravity)
- Инерция Информации в движении (Information Inertia)

Author: kvarengi
Repository: https://github.com/kvarengi/OGLOS
License: GPL-3.0
"""

import math
import numpy as np
import time
from typing import Dict, List, Optional, Tuple, Any, Union
from dataclasses import dataclass, field
from enum import Enum
from collections import defaultdict
# Собственная реализация кватернионов (без внешних зависимостей)

class GravityToneLevel(Enum):
    """Уровни Грави-Тонов в иерархии"""
    VOID = "void"           # Пустота - базовый уровень
    MASNA = "masna"         # Масна - единица массы
    QUATERNION = "quaternion"  # Кватернион - вращение
    GRAVITY = "gravity"     # Гравитация - притяжение
    INERTIA = "inertia"     # Инерция - сопротивление изменению
    INFORMATION = "information"  # Информация - структура
    MOTION = "motion"       # Движение - динамика
    RESONANCE = "resonance" # Резонанс - синхронизация
    QUANTUM = "quantum"     # Квант - дискретность
    UNITY = "unity"         # Единство - целостность

@dataclass
class Masna:
    """Масна - единица массы в системе Грави-Тонов"""
    value: float
    unit: str = "masna"
    frequency: float = 1.0
    coherence: float = 1.0
    
    def __post_init__(self):
        if self.value <= 0:
            raise ValueError("Масна должна быть положительной")
    
    def to_gravity_force(self, distance: float = 1.0) -> float:
        """Преобразование Масны в гравитационную силу"""
        G = 6.67430e-11  # Гравитационная постоянная
        return G * self.value / (distance ** 2)
    
    def to_inertia(self) -> float:
        """Преобразование Масны в инерцию"""
        return self.value * self.frequency ** 2
    
    def __mul__(self, other: 'Masna') -> 'Masna':
        """Умножение Масн"""
        return Masna(
            value=self.value * other.value,
            frequency=self.frequency * other.frequency,
            coherence=min(self.coherence, other.coherence)
        )
    
    def __add__(self, other: 'Masna') -> 'Masna':
        """Сложение Масн"""
        return Masna(
            value=self.value + other.value,
            frequency=(self.frequency + other.frequency) / 2,
            coherence=(self.coherence + other.coherence) / 2
        )

@dataclass
class QuaternionField:
    """Кватернионное поле для описания вращения и ориентации"""
    w: float = 1.0
    x: float = 0.0
    y: float = 0.0
    z: float = 0.0
    
    def __post_init__(self):
        self.normalize()
    
    def normalize(self):
        """Нормализация кватерниона"""
        norm = math.sqrt(self.w**2 + self.x**2 + self.y**2 + self.z**2)
        if norm > 0:
            self.w /= norm
            self.x /= norm
            self.y /= norm
            self.z /= norm
    
    def conjugate(self) -> 'QuaternionField':
        """Сопряженный кватернион"""
        return QuaternionField(self.w, -self.x, -self.y, -self.z)
    
    def __mul__(self, other: 'QuaternionField') -> 'QuaternionField':
        """Умножение кватернионов"""
        return QuaternionField(
            w=self.w*other.w - self.x*other.x - self.y*other.y - self.z*other.z,
            x=self.w*other.x + self.x*other.w + self.y*other.z - self.z*other.y,
            y=self.w*other.y - self.x*other.z + self.y*other.w + self.z*other.x,
            z=self.w*other.z + self.x*other.y - self.y*other.x + self.z*other.w
        )
    
    def rotate_vector(self, vector: Tuple[float, float, float]) -> Tuple[float, float, float]:
        """Вращение вектора кватернионом"""
        v_quat = QuaternionField(0, vector[0], vector[1], vector[2])
        rotated = self * v_quat * self.conjugate()
        return (rotated.x, rotated.y, rotated.z)
    
    def to_euler_angles(self) -> Tuple[float, float, float]:
        """Преобразование в углы Эйлера (roll, pitch, yaw)"""
        # Roll (x-axis rotation)
        sinr_cosp = 2 * (self.w * self.x + self.y * self.z)
        cosr_cosp = 1 - 2 * (self.x * self.x + self.y * self.y)
        roll = math.atan2(sinr_cosp, cosr_cosp)
        
        # Pitch (y-axis rotation)
        sinp = 2 * (self.w * self.y - self.z * self.x)
        if abs(sinp) >= 1:
            pitch = math.copysign(math.pi / 2, sinp)
        else:
            pitch = math.asin(sinp)
        
        # Yaw (z-axis rotation)
        siny_cosp = 2 * (self.w * self.z + self.x * self.y)
        cosy_cosp = 1 - 2 * (self.y * self.y + self.z * self.z)
        yaw = math.atan2(siny_cosp, cosy_cosp)
        
        return (roll, pitch, yaw)

@dataclass
class GravityField:
    """Гравитационное поле"""
    strength: float = 1.0
    direction: Tuple[float, float, float] = (0.0, 0.0, -1.0)
    range: float = float('inf')
    curvature: float = 0.0
    
    def calculate_force(self, position: Tuple[float, float, float], 
                       mass: float = 1.0) -> Tuple[float, float, float]:
        """Расчет гравитационной силы в точке"""
        # Базовое направление силы
        force_magnitude = self.strength * mass
        
        # Применяем направление
        force_x = force_magnitude * self.direction[0]
        force_y = force_magnitude * self.direction[1]
        force_z = force_magnitude * self.direction[2]
        
        # Применяем кривизну пространства
        if self.curvature != 0:
            distance = math.sqrt(sum(p**2 for p in position))
            curvature_factor = 1 + self.curvature * distance
            force_x *= curvature_factor
            force_y *= curvature_factor
            force_z *= curvature_factor
        
        return (force_x, force_y, force_z)
    
    def create_spacetime_curvature(self, position: Tuple[float, float, float]) -> float:
        """Создание кривизны пространства-времени"""
        distance = math.sqrt(sum(p**2 for p in position))
        if distance == 0:
            return self.curvature
        
        return self.curvature / (distance ** 2)

@dataclass
class InformationInertia:
    """Инерция Информации в движении"""
    data_mass: float = 1.0
    velocity: Tuple[float, float, float] = (0.0, 0.0, 0.0)
    resistance: float = 1.0
    entropy: float = 0.0
    
    def calculate_momentum(self) -> Tuple[float, float, float]:
        """Расчет импульса информации"""
        return (
            self.data_mass * self.velocity[0],
            self.data_mass * self.velocity[1],
            self.data_mass * self.velocity[2]
        )
    
    def apply_force(self, force: Tuple[float, float, float], dt: float = 1.0):
        """Применение силы к информации"""
        # F = ma -> a = F/m
        acceleration = (
            force[0] / self.data_mass,
            force[1] / self.data_mass,
            force[2] / self.data_mass
        )
        
        # Учитываем сопротивление
        resistance_factor = 1.0 / (1.0 + self.resistance * dt)
        
        # Обновляем скорость
        self.velocity = (
            (self.velocity[0] + acceleration[0] * dt) * resistance_factor,
            (self.velocity[1] + acceleration[1] * dt) * resistance_factor,
            (self.velocity[2] + acceleration[2] * dt) * resistance_factor
        )
        
        # Увеличиваем энтропию
        self.entropy += abs(sum(acceleration)) * dt * 0.1
    
    def get_information_energy(self) -> float:
        """Расчет энергии информации"""
        kinetic_energy = 0.5 * self.data_mass * sum(v**2 for v in self.velocity)
        entropy_energy = self.entropy * 0.1  # Энергия энтропии
        return kinetic_energy + entropy_energy

@dataclass
class GravityTone:
    """Грави-Тон - базовая единица иерархии"""
    level: GravityToneLevel
    masna: Masna
    quaternion: QuaternionField
    gravity_field: GravityField
    information_inertia: InformationInertia
    position: Tuple[float, float, float] = (0.0, 0.0, 0.0)
    timestamp: float = field(default_factory=time.time)
    
    def __post_init__(self):
        self.id = f"gravity_tone_{self.level.value}_{int(self.timestamp * 1000)}"
    
    def calculate_hierarchy_rank(self) -> float:
        """Расчет ранга в иерархии"""
        # Базовый ранг по уровню
        level_ranks = {
            GravityToneLevel.VOID: 0.0,
            GravityToneLevel.MASNA: 1.0,
            GravityToneLevel.QUATERNION: 2.0,
            GravityToneLevel.GRAVITY: 3.0,
            GravityToneLevel.INERTIA: 4.0,
            GravityToneLevel.INFORMATION: 5.0,
            GravityToneLevel.MOTION: 6.0,
            GravityToneLevel.RESONANCE: 7.0,
            GravityToneLevel.QUANTUM: 8.0,
            GravityToneLevel.UNITY: 9.0
        }
        
        base_rank = level_ranks.get(self.level, 0.0)
        
        # Модификаторы
        masna_factor = self.masna.value * self.masna.coherence
        quaternion_factor = abs(self.quaternion.w)  # Стабильность ориентации
        gravity_factor = self.gravity_field.strength
        inertia_factor = self.information_inertia.data_mass
        
        # Итоговый ранг
        total_rank = base_rank + masna_factor + quaternion_factor + gravity_factor + inertia_factor
        
        return total_rank
    
    def interact_with(self, other: 'GravityTone') -> Dict[str, Any]:
        """Взаимодействие с другим Грави-Тоном"""
        # Расстояние между тонами
        distance = math.sqrt(sum((a - b)**2 for a, b in zip(self.position, other.position)))
        
        # Гравитационное взаимодействие
        gravity_force = self.gravity_field.calculate_force(other.position, other.masna.value)
        
        # Кватернионное взаимодействие
        combined_quaternion = self.quaternion * other.quaternion
        
        # Инерционное взаимодействие
        momentum_self = self.information_inertia.calculate_momentum()
        momentum_other = other.information_inertia.calculate_momentum()
        
        # Результирующий импульс
        total_momentum = (
            momentum_self[0] + momentum_other[0],
            momentum_self[1] + momentum_other[1],
            momentum_self[2] + momentum_other[2]
        )
        
        return {
            "distance": distance,
            "gravity_force": gravity_force,
            "combined_quaternion": combined_quaternion,
            "total_momentum": total_momentum,
            "interaction_energy": self.masna.value * other.masna.value / distance if distance > 0 else 0
        }

class HierarchyGravityTones:
    """
    Система иерархии на основе Грави-Тонов
    """
    
    def __init__(self):
        self.gravity_tones: Dict[str, GravityTone] = {}
        self.hierarchy_levels: Dict[GravityToneLevel, List[str]] = defaultdict(list)
        self.interaction_history: List[Dict[str, Any]] = []
        
        # Инициализация базовых Грави-Тонов
        self._init_base_gravity_tones()
    
    def _init_base_gravity_tones(self):
        """Инициализация базовых Грави-Тонов"""
        # Создаем базовые тоны для каждого уровня
        for level in GravityToneLevel:
            gravity_tone = self.create_gravity_tone(
                level=level,
                masna_value=1.0 + level.value.count('a') * 0.5,  # Простая формула для разнообразия
                position=(level.value.count('a'), level.value.count('i'), level.value.count('o'))
            )
            self.hierarchy_levels[level].append(gravity_tone.id)
    
    def create_gravity_tone(self, level: GravityToneLevel, masna_value: float = 1.0,
                          position: Tuple[float, float, float] = (0.0, 0.0, 0.0),
                          quaternion: Optional[QuaternionField] = None,
                          gravity_strength: float = 1.0,
                          data_mass: float = 1.0) -> GravityTone:
        """
        Создание нового Грави-Тона
        
        Args:
            level: Уровень в иерархии
            masna_value: Значение Масны
            position: Позиция в пространстве
            quaternion: Кватернион ориентации
            gravity_strength: Сила гравитации
            data_mass: Масса информации
            
        Returns:
            GravityTone: Созданный Грави-Тон
        """
        # Создаем компоненты
        masna = Masna(value=masna_value)
        
        if quaternion is None:
            quaternion = QuaternionField()
        
        gravity_field = GravityField(strength=gravity_strength)
        
        information_inertia = InformationInertia(data_mass=data_mass)
        
        # Создаем Грави-Тон
        gravity_tone = GravityTone(
            level=level,
            masna=masna,
            quaternion=quaternion,
            gravity_field=gravity_field,
            information_inertia=information_inertia,
            position=position
        )
        
        # Добавляем в систему
        self.gravity_tones[gravity_tone.id] = gravity_tone
        self.hierarchy_levels[level].append(gravity_tone.id)
        
        return gravity_tone
    
    def get_hierarchy_ranking(self) -> List[Tuple[str, float]]:
        """Получение ранжирования всех Грави-Тонов"""
        rankings = []
        
        for tone_id, tone in self.gravity_tones.items():
            rank = tone.calculate_hierarchy_rank()
            rankings.append((tone_id, rank))
        
        # Сортируем по рангу (убывание)
        rankings.sort(key=lambda x: x[1], reverse=True)
        
        return rankings
    
    def get_level_hierarchy(self, level: GravityToneLevel) -> List[Tuple[str, float]]:
        """Получение иерархии для конкретного уровня"""
        tone_ids = self.hierarchy_levels[level]
        rankings = []
        
        for tone_id in tone_ids:
            if tone_id in self.gravity_tones:
                tone = self.gravity_tones[tone_id]
                rank = tone.calculate_hierarchy_rank()
                rankings.append((tone_id, rank))
        
        rankings.sort(key=lambda x: x[1], reverse=True)
        return rankings
    
    def process_gravity_interactions(self, dt: float = 1.0):
        """Обработка гравитационных взаимодействий между всеми тонами"""
        tone_ids = list(self.gravity_tones.keys())
        
        for i, tone_id_1 in enumerate(tone_ids):
            for tone_id_2 in tone_ids[i+1:]:
                tone_1 = self.gravity_tones[tone_id_1]
                tone_2 = self.gravity_tones[tone_id_2]
                
                # Взаимодействие
                interaction = tone_1.interact_with(tone_2)
                
                # Применяем силы к информации
                force_1 = interaction["gravity_force"]
                force_2 = (-force_1[0], -force_1[1], -force_1[2])  # Противоположная сила
                
                tone_1.information_inertia.apply_force(force_1, dt)
                tone_2.information_inertia.apply_force(force_2, dt)
                
                # Записываем в историю
                interaction_record = {
                    "timestamp": time.time(),
                    "tone_1": tone_id_1,
                    "tone_2": tone_id_2,
                    "interaction": interaction
                }
                self.interaction_history.append(interaction_record)
    
    def evolve_hierarchy(self, steps: int = 10, dt: float = 0.1):
        """Эволюция иерархии во времени"""
        print(f"🔄 Эволюция иерархии Грави-Тонов ({steps} шагов)")
        
        for step in range(steps):
            # Обрабатываем взаимодействия
            self.process_gravity_interactions(dt)
            
            # Обновляем позиции на основе скорости
            for tone in self.gravity_tones.values():
                new_position = (
                    tone.position[0] + tone.information_inertia.velocity[0] * dt,
                    tone.position[1] + tone.information_inertia.velocity[1] * dt,
                    tone.position[2] + tone.information_inertia.velocity[2] * dt
                )
                tone.position = new_position
            
            # Выводим статус каждые 5 шагов
            if (step + 1) % 5 == 0:
                print(f"  Шаг {step + 1}: Обработано {len(self.gravity_tones)} тонов")
    
    def get_system_statistics(self) -> Dict[str, Any]:
        """Получение статистики системы"""
        total_energy = 0.0
        total_momentum = [0.0, 0.0, 0.0]
        level_counts = {}
        
        for tone in self.gravity_tones.values():
            # Энергия
            energy = tone.information_inertia.get_information_energy()
            total_energy += energy
            
            # Импульс
            momentum = tone.information_inertia.calculate_momentum()
            total_momentum[0] += momentum[0]
            total_momentum[1] += momentum[1]
            total_momentum[2] += momentum[2]
            
            # Подсчет по уровням
            level = tone.level.value
            level_counts[level] = level_counts.get(level, 0) + 1
        
        return {
            "total_gravity_tones": len(self.gravity_tones),
            "total_energy": total_energy,
            "total_momentum": total_momentum,
            "level_distribution": level_counts,
            "interaction_count": len(self.interaction_history),
            "average_rank": sum(tone.calculate_hierarchy_rank() for tone in self.gravity_tones.values()) / len(self.gravity_tones) if self.gravity_tones else 0
        }
    
    def create_quantum_superposition(self, tone_ids: List[str]) -> GravityTone:
        """Создание квантовой суперпозиции Грави-Тонов"""
        if len(tone_ids) < 2:
            raise ValueError("Нужно минимум 2 тона для суперпозиции")
        
        tones = [self.gravity_tones[tid] for tid in tone_ids if tid in self.gravity_tones]
        
        if len(tones) < 2:
            raise ValueError("Не все тоны найдены")
        
        # Средние значения для суперпозиции
        avg_masna_value = sum(t.masna.value for t in tones) / len(tones)
        avg_position = (
            sum(t.position[0] for t in tones) / len(tones),
            sum(t.position[1] for t in tones) / len(tones),
            sum(t.position[2] for t in tones) / len(tones)
        )
        
        # Комбинированный кватернион
        combined_quaternion = tones[0].quaternion
        for tone in tones[1:]:
            combined_quaternion = combined_quaternion * tone.quaternion
        
        # Создаем квантовый тон
        quantum_tone = self.create_gravity_tone(
            level=GravityToneLevel.QUANTUM,
            masna_value=avg_masna_value * 1.5,  # Усиленная суперпозиция
            position=avg_position,
            quaternion=combined_quaternion,
            gravity_strength=sum(t.gravity_field.strength for t in tones) / len(tones),
            data_mass=sum(t.information_inertia.data_mass for t in tones) / len(tones)
        )
        
        return quantum_tone

# Глобальный экземпляр системы иерархии
hierarchy_gravity_tones = HierarchyGravityTones()

if __name__ == "__main__":
    print("Hierarchy Gravity Tones Module")
    print("=" * 50)
    
    # Создаем дополнительные Грави-Тоны
    print("🔧 Создание дополнительных Грави-Тонов...")
    
    # Тон движения
    motion_tone = hierarchy_gravity_tones.create_gravity_tone(
        level=GravityToneLevel.MOTION,
        masna_value=2.5,
        position=(5.0, 3.0, 1.0),
        gravity_strength=1.5,
        data_mass=2.0
    )
    
    # Тон резонанса
    resonance_tone = hierarchy_gravity_tones.create_gravity_tone(
        level=GravityToneLevel.RESONANCE,
        masna_value=3.0,
        position=(-2.0, 4.0, 0.0),
        gravity_strength=2.0,
        data_mass=1.5
    )
    
    # Тон единства
    unity_tone = hierarchy_gravity_tones.create_gravity_tone(
        level=GravityToneLevel.UNITY,
        masna_value=5.0,
        position=(0.0, 0.0, 10.0),
        gravity_strength=3.0,
        data_mass=3.0
    )
    
    print(f"✅ Создано {len(hierarchy_gravity_tones.gravity_tones)} Грави-Тонов")
    
    # Эволюция системы
    hierarchy_gravity_tones.evolve_hierarchy(steps=20, dt=0.1)
    
    # Ранжирование
    print("\n🏆 Ранжирование Грави-Тонов:")
    rankings = hierarchy_gravity_tones.get_hierarchy_ranking()
    for i, (tone_id, rank) in enumerate(rankings[:10]):  # Топ-10
        tone = hierarchy_gravity_tones.gravity_tones[tone_id]
        print(f"  {i+1}. {tone.level.value}: {rank:.2f} (Масна: {tone.masna.value:.2f})")
    
    # Статистика
    print("\n📊 Статистика системы:")
    stats = hierarchy_gravity_tones.get_system_statistics()
    for key, value in stats.items():
        if isinstance(value, list):
            print(f"  {key}: {[f'{v:.2f}' for v in value]}")
        else:
            print(f"  {key}: {value:.2f}" if isinstance(value, float) else f"  {key}: {value}")
    
    # Квантовая суперпозиция
    print("\n⚛️ Создание квантовой суперпозиции...")
    tone_ids = list(hierarchy_gravity_tones.gravity_tones.keys())[:3]
    quantum_tone = hierarchy_gravity_tones.create_quantum_superposition(tone_ids)
    print(f"✅ Создан квантовый тон: {quantum_tone.id}")
    print(f"   Ранг: {quantum_tone.calculate_hierarchy_rank():.2f}")
    print(f"   Позиция: {quantum_tone.position}")
    
    print("\n🎉 Модуль Иерархии Грави-Тонов готов к работе!")
