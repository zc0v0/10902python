import pygame
import random
from config import *
from enemy import NoiseEnemy, SurgeEnemy
from tower import Capacitor, Inductor, Compensator
from map import GameMap

class Game:
    def __init__(self):
        self.health = STARTING_HEALTH
        self.energy = STARTING_ENERGY
        self.score = 0
        self.wave = 1
        self.game_state = "playing"
        
        self.map = GameMap()
        self.enemies = []
        self.towers = []
        self.projectiles = []
        
        self.tower_grid = {}
        
        self.wave_timer = 0
        self.spawn_timer = 0
        self.enemies_in_wave = 0
        self.enemies_spawned = 0
        self.total_wave_enemies = 5
        
        self.selected_tower = None
        self.placing_tower = False
        self.tower_type = None
        
        self._generate_wave()
    
    def _generate_wave(self):
        base_enemies = 3 + self.wave * 2
        self.total_wave_enemies = base_enemies
        self.enemies_spawned = 0
        self.wave_timer = WAVE_INTERVAL
    
    def update(self, dt):
        if self.game_state != "playing":
            return
        
        self.wave_timer -= dt * 1000
        self.spawn_timer -= dt * 1000
        
        if self.enemies_spawned < self.total_wave_enemies and self.spawn_timer <= 0:
            self._spawn_enemy()
            self.spawn_timer = ENEMY_SPAWN_INTERVAL
        
        if self.enemies_spawned >= self.total_wave_enemies and len(self.enemies) == 0:
            self.wave += 1
            self.energy += 20 + self.wave * 5
            self._generate_wave()
        
        self._update_enemies(dt)
        self._update_towers(dt)
        self._update_projectiles(dt)
        
        if self.health <= 0:
            self.game_state = "game_over"
    
    def _spawn_enemy(self):
        start_pos = self.map.get_start_position()
        
        enemy_type = random.choice(["noise", "surge"])
        
        if enemy_type == "noise":
            frequency = random.choice([FREQUENCY_MEDIUM, FREQUENCY_HIGH])
            enemy = NoiseEnemy(start_pos, self.map.get_path(), frequency, self.wave)
        else:
            frequency = random.choice([FREQUENCY_LOW, FREQUENCY_MEDIUM])
            enemy = SurgeEnemy(start_pos, self.map.get_path(), frequency, self.wave)
        
        self.enemies.append(enemy)
        self.enemies_spawned += 1
    
    def _update_enemies(self, dt):
        for enemy in self.enemies[:]:
            enemy.update(dt)
            
            if enemy.reached_end():
                self.health -= enemy.damage
                self.enemies.remove(enemy)
            
            if enemy.health <= 0:
                self.energy += enemy.reward
                self.score += enemy.reward * 10
                self.enemies.remove(enemy)
    
    def _update_towers(self, dt):
        for tower in self.towers:
            tower.update(dt, self.enemies)
            
            projectile = tower.attack()
            if projectile:
                self.projectiles.append(projectile)
    
    def _update_projectiles(self, dt):
        for proj in self.projectiles[:]:
            proj.update(dt)
            
            if proj.hit or proj.expired:
                if proj.target in self.enemies:
                    damage = proj.damage
                    
                    if proj.tower_type == "capacitor" and isinstance(proj.target, NoiseEnemy):
                        damage *= 1.5
                    elif proj.tower_type == "inductor" and isinstance(proj.target, SurgeEnemy):
                        damage *= 1.5
                    elif proj.tower_type == "compensator":
                        damage *= 1.3
                    
                    proj.target.take_damage(int(damage))
                self.projectiles.remove(proj)
    
    def place_tower(self, grid_pos, tower_type):
        if not self.map.can_place_tower(grid_pos):
            return False
        
        if tower_type == "capacitor":
            cost = CAPACITOR_COST
            tower_class = Capacitor
        elif tower_type == "inductor":
            cost = INDUCTOR_COST
            tower_class = Inductor
        elif tower_type == "compensator":
            cost = COMPENSATOR_COST
            tower_class = Compensator
        else:
            return False
        
        if self.energy < cost:
            return False
        
        pixel_pos = (
            grid_pos[0] * GRID_SIZE + GRID_SIZE // 2,
            grid_pos[1] * GRID_SIZE + GRID_SIZE // 2
        )
        
        tower = tower_class(pixel_pos)
        tower.cost = cost
        tower.grid_pos = grid_pos
        
        self.towers.append(tower)
        self.tower_grid[grid_pos] = tower
        self.map.place_tower(grid_pos)
        self.energy -= cost
        
        return True
    
    def sell_tower(self, grid_pos):
        if grid_pos not in self.tower_grid:
            return False
        
        tower = self.tower_grid[grid_pos]
        
        refund = int(tower.cost * SELL_REFUND_RATIO)
        self.energy += refund
        
        self.towers.remove(tower)
        del self.tower_grid[grid_pos]
        self.map.remove_tower(grid_pos)
        
        return True, refund
    
    def get_tower_at(self, grid_pos):
        return self.tower_grid.get(grid_pos)
    
    def can_afford_tower(self, tower_type):
        if tower_type == "capacitor":
            return self.energy >= CAPACITOR_COST
        elif tower_type == "inductor":
            return self.energy >= INDUCTOR_COST
        elif tower_type == "compensator":
            return self.energy >= COMPENSATOR_COST
        return False
    
    def reset_game(self):
        self.__init__()
