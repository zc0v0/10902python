import pygame
import math
from config import *
from enemy import NoiseEnemy, SurgeEnemy
from tower import Capacitor, Inductor, Compensator

class UI:
    def __init__(self, screen, game):
        self.screen = screen
        self.game = game
        self.font_large = pygame.font.Font(None, 36)
        self.font_medium = pygame.font.Font(None, 28)
        self.font_small = pygame.font.Font(None, 22)
        
        self.selected_tower_type = None
        self.hovered_grid_pos = None
        
        self.tower_buttons = []
        self._create_tower_buttons()
        
        self.animation_time = 0
        self.waveform_samples = []
        self._init_waveform_display()
    
    def _create_tower_buttons(self):
        button_y = 620
        button_height = 60
        
        self.tower_buttons = [
            {
                "type": "capacitor",
                "rect": pygame.Rect(50, button_y, 180, button_height),
                "name": CAPACITOR_NAME,
                "cost": CAPACITOR_COST,
                "color": BLUE,
                "desc": CAPACITOR_DESC
            },
            {
                "type": "inductor",
                "rect": pygame.Rect(280, button_y, 180, button_height),
                "name": INDUCTOR_NAME,
                "cost": INDUCTOR_COST,
                "color": YELLOW,
                "desc": INDUCTOR_DESC
            },
            {
                "type": "compensator",
                "rect": pygame.Rect(510, button_y, 180, button_height),
                "name": COMPENSATOR_NAME,
                "cost": COMPENSATOR_COST,
                "color": GREEN,
                "desc": COMPENSATOR_DESC
            }
        ]
    
    def _init_waveform_display(self):
        self.waveform_samples = []
        for i in range(100):
            self.waveform_samples.append(0)
    
    def handle_event(self, event):
        if self.game.game_state == "game_over":
            if event.type == pygame.MOUSEBUTTONDOWN:
                if event.button == 1:
                    self.game.reset_game()
            return
        
        if event.type == pygame.MOUSEBUTTONDOWN:
            if event.button == 1:
                pos = pygame.mouse.get_pos()
                self._handle_click(pos)
        
        if event.type == pygame.MOUSEMOTION:
            pos = pygame.mouse.get_pos()
            self._handle_motion(pos)
        
        if event.type == pygame.KEYDOWN:
            if event.key == pygame.K_1:
                self.selected_tower_type = "capacitor" if self.selected_tower_type != "capacitor" else None
            elif event.key == pygame.K_2:
                self.selected_tower_type = "inductor" if self.selected_tower_type != "inductor" else None
            elif event.key == pygame.K_3:
                self.selected_tower_type = "compensator" if self.selected_tower_type != "compensator" else None
            elif event.key == pygame.K_ESCAPE:
                self.selected_tower_type = None
    
    def _handle_click(self, pos):
        for btn in self.tower_buttons:
            if btn["rect"].collidepoint(pos):
                if self.selected_tower_type == btn["type"]:
                    self.selected_tower_type = None
                else:
                    self.selected_tower_type = btn["type"]
                return
        
        if self.selected_tower_type:
            grid_pos = self.game.map.get_grid_pos(pos)
            if grid_pos[1] < 12:
                if self.game.place_tower(grid_pos, self.selected_tower_type):
                    pass
    
    def _handle_motion(self, pos):
        if pos[1] < 600:
            self.hovered_grid_pos = self.game.map.get_grid_pos(pos)
        else:
            self.hovered_grid_pos = None
    
    def update(self):
        self.animation_time += 0.016
        
        self.waveform_samples.pop(0)
        noise = 0
        
        for enemy in self.game.enemies:
            if enemy.frequency > 0:
                noise += math.sin(self.animation_time * enemy.frequency * 0.01) * 5
        
        self.waveform_samples.append(noise)
    
    def draw(self):
        self._draw_grid()
        self._draw_path()
        self._draw_core()
        self._draw_towers()
        self._draw_enemies()
        self._draw_projectiles()
        self._draw_placement_preview()
        self._draw_ui_panel()
        self._draw_tower_buttons()
        self._draw_waveform_display()
        
        if self.game.game_state == "game_over":
            self._draw_game_over()
    
    def _draw_grid(self):
        for x in range(16):
            for y in range(12):
                rect = pygame.Rect(x * GRID_SIZE, y * GRID_SIZE, GRID_SIZE - 1, GRID_SIZE - 1)
                pygame.draw.rect(self.screen, (40, 40, 50), rect)
    
    def _draw_path(self):
        path = self.game.map.path
        if len(path) < 2:
            return
        
        points = []
        for x, y in path:
            px = x * GRID_SIZE + GRID_SIZE // 2
            py = y * GRID_SIZE + GRID_SIZE // 2
            points.append((px, py))
        
        pygame.draw.lines(self.screen, DARK_YELLOW, False, points, 8)
        pygame.draw.lines(self.screen, YELLOW, False, points, 4)
        
        for x, y in path:
            rect = pygame.Rect(x * GRID_SIZE + 5, y * GRID_SIZE + 5, GRID_SIZE - 10, GRID_SIZE - 10)
            pygame.draw.rect(self.screen, (60, 60, 30), rect)
    
    def _draw_core(self):
        core_x, core_y = self.game.map.get_core_position()
        
        pulse = math.sin(self.animation_time * 3) * 0.2 + 1.0
        
        pygame.draw.circle(self.screen, (0, 100, 200), (core_x, core_y), int(30 * pulse))
        pygame.draw.circle(self.screen, (0, 150, 255), (core_x, core_y), 20)
        pygame.draw.circle(self.screen, LIGHT_BLUE, (core_x, core_y), 12)
        
        text = self.font_small.render("核心", True, WHITE)
        text_rect = text.get_rect(center=(core_x, core_y + 40))
        self.screen.blit(text, text_rect)
    
    def _draw_towers(self):
        for tower in self.game.towers:
            x, y = int(tower.x), int(tower.y)
            
            if self.hovered_grid_pos:
                hx, hy = self.hovered_grid_pos
                tx = x // GRID_SIZE
                ty = y // GRID_SIZE
                if hx == tx and hy == ty:
                    pygame.draw.circle(self.screen, (100, 100, 150), (x, y), tower.range, 2)
            
            if isinstance(tower, Capacitor):
                self._draw_capacitor(x, y, tower)
            elif isinstance(tower, Inductor):
                self._draw_inductor(x, y, tower)
            elif isinstance(tower, Compensator):
                self._draw_compensator(x, y, tower)
    
    def _draw_capacitor(self, x, y, tower):
        rect = pygame.Rect(x - 15, y - 20, 30, 40)
        pygame.draw.rect(self.screen, DARK_BLUE, rect)
        pygame.draw.rect(self.screen, BLUE, rect, 3)
        
        pygame.draw.line(self.screen, LIGHT_GRAY, (x - 8, y - 10), (x - 8, y + 10), 3)
        pygame.draw.line(self.screen, LIGHT_GRAY, (x + 8, y - 10), (x + 8, y + 10), 3)
        
        pygame.draw.line(self.screen, GRAY, (x, y - 20), (x, y - 25), 2)
        pygame.draw.line(self.screen, GRAY, (x, y + 20), (x, y + 25), 2)
        
        glow = int(50 + math.sin(self.animation_time * 4) * 20)
        pygame.draw.circle(self.screen, (glow, glow, min(255, glow + 100)), (x, y), 8)
    
    def _draw_inductor(self, x, y, tower):
        pygame.draw.circle(self.screen, DARK_YELLOW, (x, y), 18)
        
        for i in range(4):
            angle = self.animation_time * 2 + i * math.pi / 2
            px = x + int(math.cos(angle) * 12)
            py = y + int(math.sin(angle) * 12)
            pygame.draw.circle(self.screen, YELLOW, (px, py), 5)
        
        pygame.draw.circle(self.screen, (255, 255, 200), (x, y), 6)
        
        pygame.draw.line(self.screen, GRAY, (x - 18, y), (x - 25, y), 2)
        pygame.draw.line(self.screen, GRAY, (x + 18, y), (x + 25, y), 2)
    
    def _draw_compensator(self, x, y, tower):
        points = []
        for i in range(8):
            angle = self.animation_time + i * math.pi / 4
            px = x + int(math.cos(angle) * 22)
            py = y + int(math.sin(angle) * 22)
            points.append((px, py))
        pygame.draw.polygon(self.screen, DARK_GREEN, points)
        pygame.draw.polygon(self.screen, GREEN, points, 3)
        
        pygame.draw.circle(self.screen, (150, 255, 150), (x, y), 10)
        
        pulse = math.sin(self.animation_time * 5) * 0.3 + 1.0
        pygame.draw.circle(self.screen, (100, 255, 100), (x, y), int(5 * pulse))
        
        rect = pygame.Rect(x - 8, y - 12, 16, 8)
        pygame.draw.rect(self.screen, (100, 150, 255), rect, 2)
        
        for i in range(3):
            angle = self.animation_time * 3 + i * math.pi * 2 / 3
            ix = x + int(math.cos(angle) * 8)
            iy = y + int(math.sin(angle) * 8)
            pygame.draw.circle(self.screen, (255, 255, 150), (ix, iy), 3)
    
    def _draw_enemies(self):
        for enemy in self.game.enemies:
            x, y = int(enemy.x), int(enemy.y)
            
            if isinstance(enemy, NoiseEnemy):
                self._draw_noise_enemy(x, y, enemy)
            elif isinstance(enemy, SurgeEnemy):
                self._draw_surge_enemy(x, y, enemy)
            
            health_width = 30
            health_height = 4
            health_x = x - health_width // 2
            health_y = y - enemy.size - 8
            
            pygame.draw.rect(self.screen, DARK_GRAY, (health_x, health_y, health_width, health_height))
            
            health_percent = enemy.get_health_percent()
            health_color = GREEN if health_percent > 0.5 else YELLOW if health_percent > 0.25 else RED
            pygame.draw.rect(self.screen, health_color, 
                           (health_x, health_y, int(health_width * health_percent), health_height))
    
    def _draw_noise_enemy(self, x, y, enemy):
        pulse = math.sin(self.animation_time * 8) * 0.2 + 1.0
        size = int(enemy.size * pulse)
        
        for i in range(3):
            offset = i * 3
            pygame.draw.circle(self.screen, (150 - i * 30, 50 - i * 10, 200 - i * 40), 
                             (x + offset, y + offset), size - offset)
        
        pygame.draw.circle(self.screen, PURPLE, (x, y), 8)
        pygame.draw.circle(self.screen, (200, 150, 255), (x, y), 4)
        
        enemy.draw_waveform(self.screen, offset_y=enemy.size + 5)
    
    def _draw_surge_enemy(self, x, y, enemy):
        pulse = math.sin(enemy.pulse_time) * 0.3 + 1.0
        size = int(enemy.size * pulse)
        
        points = []
        for i in range(6):
            angle = i * math.pi / 3 + self.animation_time * 2
            px = x + int(math.cos(angle) * size)
            py = y + int(math.sin(angle) * size)
            points.append((px, py))
        
        pygame.draw.polygon(self.screen, (100, 60, 0), points)
        pygame.draw.polygon(self.screen, ORANGE, points, 3)
        
        inner_points = []
        for i in range(6):
            angle = i * math.pi / 3 - self.animation_time * 3
            px = x + int(math.cos(angle) * 10)
            py = y + int(math.sin(angle) * 10)
            inner_points.append((px, py))
        pygame.draw.polygon(self.screen, (255, 220, 100), inner_points)
        
        for _ in range(3):
            angle1 = self.animation_time * 5 + _ * 2.5
            angle2 = angle1 + 0.3
            lx1 = x + int(math.cos(angle1) * 30)
            ly1 = y + int(math.sin(angle1) * 30)
            lx2 = x + int(math.cos(angle2) * 30)
            ly2 = y + int(math.sin(angle2) * 30)
            pygame.draw.line(self.screen, YELLOW, (x, y), (lx1, ly1), 1)
            pygame.draw.line(self.screen, YELLOW, (x, y), (lx2, ly2), 1)
        
        enemy.draw_waveform(self.screen, offset_y=enemy.size + 8)
    
    def _draw_projectiles(self):
        for proj in self.game.projectiles:
            x, y = int(proj.x), int(proj.y)
            
            if len(proj.trail) > 1:
                for i in range(1, len(proj.trail)):
                    alpha = i / len(proj.trail)
                    color = tuple(min(255, int(c * alpha)) for c in proj.color)
                    pygame.draw.line(self.screen, color, 
                                   (int(proj.trail[i-1][0]), int(proj.trail[i-1][1])),
                                   (int(proj.trail[i][0]), int(proj.trail[i][1])), 2)
            
            pygame.draw.circle(self.screen, proj.color, (x, y), 5)
            pygame.draw.circle(self.screen, WHITE, (x, y), 2)
    
    def _draw_placement_preview(self):
        if not self.selected_tower_type or not self.hovered_grid_pos:
            return
        
        if self.hovered_grid_pos[1] >= 12:
            return
        
        gx, gy = self.hovered_grid_pos
        can_place = self.game.map.can_place_tower(self.hovered_grid_pos)
        can_afford = self.game.can_afford_tower(self.selected_tower_type)
        
        x = gx * GRID_SIZE + GRID_SIZE // 2
        y = gy * GRID_SIZE + GRID_SIZE // 2
        
        if can_place and can_afford:
            color = (0, 255, 0, 100)
            range_color = (0, 255, 0)
        else:
            color = (255, 0, 0, 100)
            range_color = (255, 0, 0)
        
        if self.selected_tower_type == "capacitor":
            tower_range = 110
        elif self.selected_tower_type == "inductor":
            tower_range = 100
        else:
            tower_range = 150
        
        pygame.draw.circle(self.screen, range_color, (x, y), tower_range, 2)
        
        rect = pygame.Rect(gx * GRID_SIZE, gy * GRID_SIZE, GRID_SIZE, GRID_SIZE)
        
        s = pygame.Surface((GRID_SIZE, GRID_SIZE), pygame.SRCALPHA)
        s.fill((0, 255, 0, 80) if (can_place and can_afford) else (255, 0, 0, 80))
        self.screen.blit(s, (gx * GRID_SIZE, gy * GRID_SIZE))
    
    def _draw_ui_panel(self):
        panel_rect = pygame.Rect(0, 600, 1000, 100)
        pygame.draw.rect(self.screen, (50, 50, 60), panel_rect)
        pygame.draw.line(self.screen, (100, 100, 120), (0, 600), (1000, 600), 2)
        
        health_text = self.font_medium.render(f"生命值: {max(0, self.game.health)}", True, RED)
        self.screen.blit(health_text, (750, 610))
        
        energy_text = self.font_medium.render(f"能量: {self.game.energy}", True, YELLOW)
        self.screen.blit(energy_text, (750, 640))
        
        wave_text = self.font_medium.render(f"波次: {self.game.wave}", True, GREEN)
        self.screen.blit(wave_text, (880, 610))
        
        score_text = self.font_medium.render(f"分数: {self.game.score}", True, CYAN)
        self.screen.blit(score_text, (880, 640))
        
        if self.selected_tower_type:
            for btn in self.tower_buttons:
                if btn["type"] == self.selected_tower_type:
                    hint_text = self.font_small.render(f"已选择: {btn['name']}", True, btn["color"])
                    self.screen.blit(hint_text, (750, 670))
                    break
    
    def _draw_tower_buttons(self):
        for btn in self.tower_buttons:
            is_selected = self.selected_tower_type == btn["type"]
            can_afford = self.game.can_afford_tower(btn["type"])
            
            if is_selected:
                border_color = WHITE
                bg_color = tuple(min(255, c + 50) for c in btn["color"])
            elif not can_afford:
                border_color = DARK_GRAY
                bg_color = (60, 60, 60)
            else:
                border_color = btn["color"]
                bg_color = (40, 40, 50)
            
            pygame.draw.rect(self.screen, bg_color, btn["rect"])
            pygame.draw.rect(self.screen, border_color, btn["rect"], 3)
            
            name_text = self.font_small.render(btn["name"], True, WHITE)
            name_rect = name_text.get_rect(center=(btn["rect"].centerx, btn["rect"].top + 15))
            self.screen.blit(name_text, name_rect)
            
            cost_text = self.font_small.render(f"费用: {btn['cost']}", True, YELLOW if can_afford else DARK_GRAY)
            cost_rect = cost_text.get_rect(center=(btn["rect"].centerx, btn["rect"].top + 35))
            self.screen.blit(cost_text, cost_rect)
    
    def _draw_waveform_display(self):
        display_rect = pygame.Rect(5, 5, 200, 80)
        pygame.draw.rect(self.screen, (20, 20, 30), display_rect)
        pygame.draw.rect(self.screen, (80, 80, 100), display_rect, 2)
        
        center_y = display_rect.centery
        pygame.draw.line(self.screen, (50, 50, 70), (display_rect.left, center_y), 
                        (display_rect.right, center_y), 1)
        
        points = []
        for i, sample in enumerate(self.waveform_samples):
            x = display_rect.left + 2 + i * 2
            y = center_y + int(sample * 2)
            y = max(display_rect.top + 5, min(display_rect.bottom - 5, y))
            points.append((x, y))
        
        if len(points) >= 2:
            pygame.draw.lines(self.screen, GREEN, False, points, 2)
        
        noise_level = len(self.game.enemies)
        if noise_level > 0:
            status_text = self.font_small.render(f"噪声等级: {noise_level}", True, 
                                                 YELLOW if noise_level < 5 else RED)
        else:
            status_text = self.font_small.render("波形: 稳定", True, GREEN)
        
        text_rect = status_text.get_rect(topleft=(display_rect.left + 5, display_rect.top + 2))
        self.screen.blit(status_text, text_rect)
    
    def _draw_game_over(self):
        overlay = pygame.Surface((1000, 700), pygame.SRCALPHA)
        overlay.fill((0, 0, 0, 180))
        self.screen.blit(overlay, (0, 0))
        
        game_over_text = self.font_large.render("游戏结束 - 变电站核心已损坏!", True, RED)
        text_rect = game_over_text.get_rect(center=(500, 280))
        self.screen.blit(game_over_text, text_rect)
        
        score_text = self.font_medium.render(f"最终分数: {self.game.score}", True, WHITE)
        score_rect = score_text.get_rect(center=(500, 330))
        self.screen.blit(score_text, score_rect)
        
        wave_text = self.font_medium.render(f"到达波次: {self.game.wave}", True, WHITE)
        wave_rect = wave_text.get_rect(center=(500, 370))
        self.screen.blit(wave_text, wave_rect)
        
        restart_text = self.font_medium.render("点击任意位置重新开始", True, YELLOW)
        restart_rect = restart_text.get_rect(center=(500, 430))
        self.screen.blit(restart_text, restart_rect)
