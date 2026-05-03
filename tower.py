import pygame
import math
from config import *
from enemy import Projectile

class Tower:
    def __init__(self, position):
        self.x, self.y = position
        self.level = 1
        
        self.damage = 10
        self.range = 120
        self.attack_speed = 1.0
        self.attack_cooldown = 0
        
        self.target = None
        self.tower_type = "generic"
        self.color = GRAY
        self.name = "Generic Tower"
        
        self.animation_time = 0
        self.rotation = 0
    
    def update(self, dt, enemies):
        self.animation_time += dt
        self.attack_cooldown -= dt
        
        self._find_target(enemies)
        
        if self.target:
            dx = self.target.x - self.x
            dy = self.target.y - self.y
            self.rotation = math.atan2(dy, dx)
    
    def _find_target(self, enemies):
        closest_enemy = None
        closest_distance = float('inf')
        
        for enemy in enemies:
            dx = enemy.x - self.x
            dy = enemy.y - self.y
            distance = math.sqrt(dx * dx + dy * dy)
            
            if distance <= self.range:
                if distance < closest_distance:
                    closest_distance = distance
                    closest_enemy = enemy
        
        self.target = closest_enemy
    
    def attack(self):
        if self.attack_cooldown <= 0 and self.target:
            self.attack_cooldown = 1.0 / self.attack_speed
            projectile = Projectile(
                (self.x, self.y),
                self.target,
                self.damage,
                self.tower_type
            )
            return projectile
        return None
    
    def get_impedance_effect(self, enemy_frequency):
        return 1.0


class Capacitor(Tower):
    def __init__(self, position):
        super().__init__(position)
        
        self.damage = 12
        self.range = 110
        self.attack_speed = 1.2
        
        self.tower_type = "capacitor"
        self.color = BLUE
        self.name = CAPACITOR_NAME
        
        self.impedance_base = 100
        self.effective_frequency_low = FREQUENCY_MEDIUM
    
    def get_impedance_effect(self, enemy_frequency):
        if enemy_frequency >= self.effective_frequency_low:
            return 1.5
        return 1.0
    
    def get_capacitive_reactance(self, frequency):
        if frequency <= 0:
            return float('inf')
        return 1.0 / (2 * math.pi * frequency * 1e-6)


class Inductor(Tower):
    def __init__(self, position):
        super().__init__(position)
        
        self.damage = 15
        self.range = 100
        self.attack_speed = 0.9
        
        self.tower_type = "inductor"
        self.color = YELLOW
        self.name = INDUCTOR_NAME
        
        self.impedance_base = 100
        self.effective_frequency_high = FREQUENCY_MEDIUM
    
    def get_impedance_effect(self, enemy_frequency):
        if enemy_frequency <= self.effective_frequency_high:
            return 1.5
        return 1.0
    
    def get_inductive_reactance(self, frequency):
        return 2 * math.pi * frequency * 1e-3


class Compensator(Tower):
    def __init__(self, position):
        super().__init__(position)
        
        self.damage = 18
        self.range = 150
        self.attack_speed = 1.0
        
        self.tower_type = "compensator"
        self.color = GREEN
        self.name = COMPENSATOR_NAME
        
        self.impedance_base = 100
        
        self.has_capacitor = True
        self.has_inductor = True
    
    def get_impedance_effect(self, enemy_frequency):
        return 1.3
    
    def get_combined_impedance(self, frequency):
        xc = 1.0 / (2 * math.pi * frequency * 1e-6) if frequency > 0 else float('inf')
        xl = 2 * math.pi * frequency * 1e-3
        
        if xc == float('inf'):
            return xl
        
        return (xc * xl) / (xc + xl)
