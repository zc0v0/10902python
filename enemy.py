import pygame
import math
from config import *

class Enemy:
    def __init__(self, position, path, frequency, wave=1):
        self.x, self.y = position
        self.path = path
        self.path_index = 0
        self.frequency = frequency
        self.wave = wave
        
        self.speed = 50
        self.health = 30
        self.max_health = 30
        self.damage = ENEMY_DAMAGE
        self.reward = 10
        
        self.size = 20
        self.color = RED
        self.name = "Unknown Enemy"
        
        self.animation_time = 0
        self.phase_offset = 0
    
    def update(self, dt):
        self.animation_time += dt
        
        if self.path_index < len(self.path):
            target_x, target_y = self.path[self.path_index]
            
            dx = target_x - self.x
            dy = target_y - self.y
            distance = math.sqrt(dx * dx + dy * dy)
            
            if distance < 5:
                self.path_index += 1
            else:
                move_speed = self.speed * dt
                self.x += (dx / distance) * move_speed
                self.y += (dy / distance) * move_speed
    
    def reached_end(self):
        return self.path_index >= len(self.path)
    
    def take_damage(self, damage):
        self.health -= damage
    
    def get_health_percent(self):
        return self.health / self.max_health if self.max_health > 0 else 0
    
    def draw_waveform(self, surface, offset_y=0):
        center_x = int(self.x)
        base_y = int(self.y + offset_y)
        
        points = []
        for i in range(-15, 16):
            t = self.animation_time * 5 + i * 0.2
            if self.frequency >= FREQUENCY_HIGH:
                amplitude = 5
                freq_scale = 2.0
            elif self.frequency >= FREQUENCY_MEDIUM:
                amplitude = 6
                freq_scale = 1.5
            else:
                amplitude = 8
                freq_scale = 1.0
            
            y = base_y + int(amplitude * math.sin(t * freq_scale))
            points.append((center_x + i, y))
        
        if len(points) >= 2:
            pygame.draw.lines(surface, self.color, False, points, 2)


class NoiseEnemy(Enemy):
    def __init__(self, position, path, frequency, wave=1):
        super().__init__(position, path, frequency, wave)
        
        self.speed = 60 + wave * 2
        self.health = 25 + wave * 5
        self.max_health = self.health
        self.damage = 8 + wave
        self.reward = 12 + wave
        
        self.size = 18
        self.color = PURPLE
        self.name = NOISE_NAME
        
        self.phase_offset = 0.5


class SurgeEnemy(Enemy):
    def __init__(self, position, path, frequency, wave=1):
        super().__init__(position, path, frequency, wave)
        
        self.speed = 40 + wave * 1.5
        self.health = 50 + wave * 8
        self.max_health = self.health
        self.damage = 15 + wave * 2
        self.reward = 15 + wave * 2
        
        self.size = 25
        self.color = ORANGE
        self.name = SURGE_NAME
        
        self.phase_offset = 0.0
        
        self.pulse_time = 0
    
    def update(self, dt):
        super().update(dt)
        self.pulse_time += dt * 3


class Projectile:
    def __init__(self, start_pos, target, damage, tower_type):
        self.x, self.y = start_pos
        self.target = target
        self.damage = damage
        self.tower_type = tower_type
        
        self.speed = 400
        self.hit = False
        self.expired = False
        self.lifetime = 2.0
        
        if tower_type == "capacitor":
            self.color = BLUE
        elif tower_type == "inductor":
            self.color = YELLOW
        else:
            self.color = GREEN
        
        self.trail = []
    
    def update(self, dt):
        self.lifetime -= dt
        if self.lifetime <= 0:
            self.expired = True
            return
        
        if self.target is None:
            self.expired = True
            return
        
        if self.target.health <= 0:
            self.expired = True
            return
        
        self.trail.append((self.x, self.y))
        if len(self.trail) > 10:
            self.trail.pop(0)
        
        target_x, target_y = self.target.x, self.target.y
        
        dx = target_x - self.x
        dy = target_y - self.y
        distance = math.sqrt(dx * dx + dy * dy)
        
        if distance < 15:
            self.hit = True
        else:
            move_amount = self.speed * dt
            self.x += (dx / distance) * move_amount
            self.y += (dy / distance) * move_amount
