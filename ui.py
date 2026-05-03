import pygame
import math
from config import *
from enemy import NoiseEnemy, SurgeEnemy
from tower import Capacitor, Inductor, Compensator

class UI:
    def __init__(self, screen, game):
        self.screen = screen
        self.game = game
        
        self.font_title = get_chinese_font(28)
        self.font_large = get_chinese_font(22)
        self.font_medium = get_chinese_font(18)
        self.font_small = get_chinese_font(14)
        
        self.selected_tower_type = None
        self.hovered_grid_pos = None
        
        self.tower_buttons = []
        self._create_tower_buttons()
        
        self.animation_time = 0
        self.waveform_samples = []
        self._init_waveform_display()
    
    def _create_tower_buttons(self):
        button_y = 610
        button_height = 70
        button_width = 190
        
        self.tower_buttons = [
            {
                "type": "capacitor",
                "rect": pygame.Rect(30, button_y, button_width, button_height),
                "name": CAPACITOR_NAME,
                "cost": CAPACITOR_COST,
                "color": BLUE,
                "light_color": LIGHT_BLUE,
                "bg_color": VERY_LIGHT_BLUE,
                "shortcut": "1"
            },
            {
                "type": "inductor",
                "rect": pygame.Rect(250, button_y, button_width, button_height),
                "name": INDUCTOR_NAME,
                "cost": INDUCTOR_COST,
                "color": DARK_YELLOW,
                "light_color": LIGHT_YELLOW,
                "bg_color": (255, 250, 230),
                "shortcut": "2"
            },
            {
                "type": "compensator",
                "rect": pygame.Rect(470, button_y, button_width, button_height),
                "name": COMPENSATOR_NAME,
                "cost": COMPENSATOR_COST,
                "color": GREEN,
                "light_color": LIGHT_GREEN,
                "bg_color": VERY_LIGHT_GREEN,
                "shortcut": "3"
            }
        ]
    
    def _init_waveform_display(self):
        self.waveform_samples = []
        for i in range(80):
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
        self._draw_background()
        self._draw_grid()
        self._draw_path()
        self._draw_core()
        self._draw_towers()
        self._draw_enemies()
        self._draw_projectiles()
        self._draw_placement_preview()
        self._draw_bottom_panel()
        self._draw_tower_buttons()
        self._draw_status_panel()
        self._draw_waveform_display()
        
        if self.game.game_state == "game_over":
            self._draw_game_over()
    
    def _draw_background(self):
        self.screen.fill(BG_COLOR)
    
    def _draw_grid(self):
        for x in range(16):
            for y in range(12):
                rect = pygame.Rect(x * GRID_SIZE, y * GRID_SIZE, GRID_SIZE - 1, GRID_SIZE - 1)
                pygame.draw.rect(self.screen, GRID_COLOR, rect)
                pygame.draw.rect(self.screen, GRID_BORDER_COLOR, rect, 1)
    
    def _draw_path(self):
        path = self.game.map.path
        if len(path) < 2:
            return
        
        points = []
        for x, y in path:
            px = x * GRID_SIZE + GRID_SIZE // 2
            py = y * GRID_SIZE + GRID_SIZE // 2
            points.append((px, py))
        
        pygame.draw.lines(self.screen, CABLE_BORDER, False, points, 14)
        pygame.draw.lines(self.screen, CABLE_COLOR, False, points, 10)
        pygame.draw.lines(self.screen, CABLE_LIGHT, False, points, 4)
        
        for x, y in path:
            rect = pygame.Rect(x * GRID_SIZE + 8, y * GRID_SIZE + 8, GRID_SIZE - 16, GRID_SIZE - 16)
            pygame.draw.rect(self.screen, (200, 220, 240), rect)
    
    def _draw_core(self):
        core_x, core_y = self.game.map.get_core_position()
        
        pulse = math.sin(self.animation_time * 2) * 0.15 + 1.0
        
        glow_surface = pygame.Surface((100, 100), pygame.SRCALPHA)
        for i in range(30, 0, -3):
            alpha = max(0, 60 - i * 2)
            pygame.draw.circle(glow_surface, (*CORE_GLOW[:3], alpha), (50, 50), 25 + i)
        self.screen.blit(glow_surface, (core_x - 50, core_y - 50))
        
        pygame.draw.circle(self.screen, CORE_LIGHT, (core_x, core_y), int(28 * pulse))
        pygame.draw.circle(self.screen, CORE_COLOR, (core_x, core_y), 20)
        pygame.draw.circle(self.screen, WHITE, (core_x, core_y), 12)
        
        text = self.font_medium.render("核心", True, TEXT_COLOR)
        text_rect = text.get_rect(center=(core_x, core_y + 45))
        self.screen.blit(text, text_rect)
    
    def _draw_towers(self):
        for tower in self.game.towers:
            x, y = int(tower.x), int(tower.y)
            
            if self.hovered_grid_pos:
                hx, hy = self.hovered_grid_pos
                tx = x // GRID_SIZE
                ty = y // GRID_SIZE
                if hx == tx and hy == ty:
                    range_surface = pygame.Surface((tower.range * 2, tower.range * 2), pygame.SRCALPHA)
                    pygame.draw.circle(range_surface, (*tower.color, 40), (tower.range, tower.range), tower.range)
                    pygame.draw.circle(range_surface, (*tower.color, 100), (tower.range, tower.range), tower.range, 2)
                    self.screen.blit(range_surface, (x - tower.range, y - tower.range))
            
            if isinstance(tower, Capacitor):
                self._draw_capacitor(x, y, tower)
            elif isinstance(tower, Inductor):
                self._draw_inductor(x, y, tower)
            elif isinstance(tower, Compensator):
                self._draw_compensator(x, y, tower)
    
    def _draw_capacitor(self, x, y, tower):
        pulse = math.sin(self.animation_time * 3) * 2
        
        pygame.draw.rect(self.screen, DARK_BLUE, (x - 16, y - 22, 32, 44), border_radius=4)
        pygame.draw.rect(self.screen, BLUE, (x - 14, y - 20, 28, 40), border_radius=3)
        pygame.draw.rect(self.screen, LIGHT_BLUE, (x - 10, y - 16, 20, 32), border_radius=2)
        
        pygame.draw.line(self.screen, DARK_GRAY, (x - 5, y - 12), (x - 5, y + 12), 3)
        pygame.draw.line(self.screen, DARK_GRAY, (x + 5, y - 12), (x + 5, y + 12), 3)
        
        pygame.draw.line(self.screen, GRAY, (x, y - 22), (x, y - 28), 2)
        pygame.draw.line(self.screen, GRAY, (x, y + 22), (x, y + 28), 2)
        
        glow = int(100 + math.sin(self.animation_time * 4) * 30)
        pygame.draw.circle(self.screen, (glow, glow, min(255, glow + 100)), (x, y), 6 + pulse)
    
    def _draw_inductor(self, x, y, tower):
        pygame.draw.circle(self.screen, (180, 130, 0), (x, y), 20)
        pygame.draw.circle(self.screen, DARK_YELLOW, (x, y), 17)
        
        for i in range(4):
            angle = self.animation_time * 2 + i * math.pi / 2
            px = x + int(math.cos(angle) * 11)
            py = y + int(math.sin(angle) * 11)
            pygame.draw.circle(self.screen, YELLOW, (px, py), 5)
        
        pygame.draw.circle(self.screen, LIGHT_YELLOW, (x, y), 7)
        pygame.draw.circle(self.screen, WHITE, (x, y), 4)
        
        pygame.draw.line(self.screen, GRAY, (x - 20, y), (x - 28, y), 2)
        pygame.draw.line(self.screen, GRAY, (x + 20, y), (x + 28, y), 2)
    
    def _draw_compensator(self, x, y, tower):
        pulse = math.sin(self.animation_time * 2) * 3
        
        points = []
        for i in range(8):
            angle = self.animation_time * 0.5 + i * math.pi / 4
            px = x + int(math.cos(angle) * (22 + pulse))
            py = y + int(math.sin(angle) * (22 + pulse))
            points.append((px, py))
        
        pygame.draw.polygon(self.screen, (180, 230, 200), points)
        pygame.draw.polygon(self.screen, GREEN, points, 3)
        
        pygame.draw.circle(self.screen, LIGHT_GREEN, (x, y), 12)
        pygame.draw.circle(self.screen, GREEN, (x, y), 8)
        pygame.draw.circle(self.screen, WHITE, (x, y), 4)
        
        pygame.draw.rect(self.screen, BLUE, (x - 10, y - 14, 8, 6), border_radius=1)
        pygame.draw.rect(self.screen, DARK_YELLOW, (x + 2, y - 14, 8, 6), border_radius=1)
        
        for i in range(3):
            angle = self.animation_time * 2 + i * math.pi * 2 / 3
            ix = x + int(math.cos(angle) * 6)
            iy = y + int(math.sin(angle) * 6)
            pygame.draw.circle(self.screen, (255, 255, 200), (ix, iy), 2)
    
    def _draw_enemies(self):
        for enemy in self.game.enemies:
            x, y = int(enemy.x), int(enemy.y)
            
            if isinstance(enemy, NoiseEnemy):
                self._draw_noise_enemy(x, y, enemy)
            elif isinstance(enemy, SurgeEnemy):
                self._draw_surge_enemy(x, y, enemy)
            
            health_width = 32
            health_height = 5
            health_x = x - health_width // 2
            health_y = y - enemy.size - 10
            
            pygame.draw.rect(self.screen, GRAY, (health_x, health_y, health_width, health_height), border_radius=2)
            
            health_percent = enemy.get_health_percent()
            if health_percent > 0.6:
                health_color = GREEN
            elif health_percent > 0.3:
                health_color = YELLOW
            else:
                health_color = RED
            pygame.draw.rect(self.screen, health_color, 
                           (health_x, health_y, int(health_width * health_percent), health_height), border_radius=2)
    
    def _draw_noise_enemy(self, x, y, enemy):
        pulse = math.sin(self.animation_time * 6) * 0.15 + 1.0
        size = int(enemy.size * pulse)
        
        for i in range(2):
            offset = i * 4
            pygame.draw.circle(self.screen, (180 - i * 40, 100 - i * 30, 220 - i * 30), 
                             (x + offset // 2, y + offset // 2), size - offset)
        
        pygame.draw.circle(self.screen, PURPLE, (x, y), 8)
        pygame.draw.circle(self.screen, LIGHT_PURPLE, (x, y), 5)
        
        self._draw_enemy_waveform(x, y + enemy.size + 8, enemy)
    
    def _draw_surge_enemy(self, x, y, enemy):
        pulse = math.sin(enemy.pulse_time) * 0.25 + 1.0
        size = int(enemy.size * pulse)
        
        points = []
        for i in range(6):
            angle = i * math.pi / 3 + self.animation_time * 1.5
            px = x + int(math.cos(angle) * size)
            py = y + int(math.sin(angle) * size)
            points.append((px, py))
        
        pygame.draw.polygon(self.screen, (180, 100, 30), points)
        pygame.draw.polygon(self.screen, ORANGE, points, 3)
        
        inner_points = []
        for i in range(6):
            angle = i * math.pi / 3 - self.animation_time * 2
            px = x + int(math.cos(angle) * 10)
            py = y + int(math.sin(angle) * 10)
            inner_points.append((px, py))
        pygame.draw.polygon(self.screen, LIGHT_ORANGE, inner_points)
        
        for _ in range(2):
            angle1 = self.animation_time * 4 + _ * 3
            angle2 = angle1 + 0.4
            lx1 = x + int(math.cos(angle1) * 25)
            ly1 = y + int(math.sin(angle1) * 25)
            lx2 = x + int(math.cos(angle2) * 25)
            ly2 = y + int(math.sin(angle2) * 25)
            pygame.draw.line(self.screen, YELLOW, (x, y), (lx1, ly1), 2)
            pygame.draw.line(self.screen, YELLOW, (x, y), (lx2, ly2), 2)
        
        self._draw_enemy_waveform(x, y + enemy.size + 10, enemy)
    
    def _draw_enemy_waveform(self, center_x, base_y, enemy):
        points = []
        for i in range(-12, 13):
            t = self.animation_time * 4 + i * 0.15
            if enemy.frequency >= FREQUENCY_HIGH:
                amplitude = 4
                freq_scale = 2.5
            elif enemy.frequency >= FREQUENCY_MEDIUM:
                amplitude = 5
                freq_scale = 1.8
            else:
                amplitude = 6
                freq_scale = 1.0
            
            y = base_y + int(amplitude * math.sin(t * freq_scale))
            points.append((center_x + i, y))
        
        if len(points) >= 2:
            pygame.draw.lines(self.screen, enemy.color, False, points, 2)
    
    def _draw_projectiles(self):
        for proj in self.game.projectiles:
            x, y = int(proj.x), int(proj.y)
            
            if len(proj.trail) > 2:
                for i in range(2, len(proj.trail)):
                    alpha = i / len(proj.trail)
                    color = tuple(min(255, int(c * alpha)) for c in proj.color)
                    pygame.draw.line(self.screen, color, 
                                   (int(proj.trail[i-1][0]), int(proj.trail[i-1][1])),
                                   (int(proj.trail[i][0]), int(proj.trail[i][1])), 3)
            
            pygame.draw.circle(self.screen, proj.color, (x, y), 6)
            pygame.draw.circle(self.screen, WHITE, (x, y), 3)
    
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
        
        if self.selected_tower_type == "capacitor":
            tower_range = 110
            tower_color = BLUE
        elif self.selected_tower_type == "inductor":
            tower_range = 100
            tower_color = DARK_YELLOW
        else:
            tower_range = 150
            tower_color = GREEN
        
        if can_place and can_afford:
            range_alpha = 60
            fill_alpha = 80
        else:
            range_alpha = 30
            fill_alpha = 50
        
        range_surface = pygame.Surface((tower_range * 2, tower_range * 2), pygame.SRCALPHA)
        pygame.draw.circle(range_surface, (*tower_color, range_alpha), (tower_range, tower_range), tower_range)
        pygame.draw.circle(range_surface, (*tower_color, range_alpha + 40), (tower_range, tower_range), tower_range, 2)
        self.screen.blit(range_surface, (x - tower_range, y - tower_range))
        
        s = pygame.Surface((GRID_SIZE, GRID_SIZE), pygame.SRCALPHA)
        if can_place and can_afford:
            s.fill((*GREEN, fill_alpha))
            border_color = GREEN
        else:
            s.fill((*RED, fill_alpha))
            border_color = RED
        self.screen.blit(s, (gx * GRID_SIZE, gy * GRID_SIZE))
        pygame.draw.rect(self.screen, border_color, 
                        (gx * GRID_SIZE, gy * GRID_SIZE, GRID_SIZE, GRID_SIZE), 2)
    
    def _draw_bottom_panel(self):
        panel_rect = pygame.Rect(0, 600, 1000, 100)
        pygame.draw.rect(self.screen, PANEL_BG, panel_rect)
        pygame.draw.line(self.screen, PANEL_BORDER, (0, 600), (1000, 600), 2)
    
    def _draw_tower_buttons(self):
        for btn in self.tower_buttons:
            is_selected = self.selected_tower_type == btn["type"]
            can_afford = self.game.can_afford_tower(btn["type"])
            
            if is_selected:
                border_width = 3
                border_color = btn["color"]
                bg_color = btn["light_color"]
            elif not can_afford:
                border_width = 1
                border_color = GRAY
                bg_color = LIGHT_GRAY
            else:
                border_width = 2
                border_color = btn["color"]
                bg_color = btn["bg_color"]
            
            pygame.draw.rect(self.screen, bg_color, btn["rect"], border_radius=8)
            pygame.draw.rect(self.screen, border_color, btn["rect"], border_width, border_radius=8)
            
            name_text = self.font_large.render(btn["name"], True, TEXT_COLOR)
            name_rect = name_text.get_rect(center=(btn["rect"].centerx, btn["rect"].top + 18))
            self.screen.blit(name_text, name_rect)
            
            cost_text = self.font_medium.render(f"费用: {btn['cost']}", True, 
                                                 TEXT_COLOR if can_afford else DARK_GRAY)
            cost_rect = cost_text.get_rect(center=(btn["rect"].centerx, btn["rect"].top + 42))
            self.screen.blit(cost_text, cost_rect)
            
            shortcut_text = self.font_small.render(f"[{btn['shortcut']}]", True, TEXT_LIGHT)
            shortcut_rect = shortcut_text.get_rect(topright=(btn["rect"].right - 8, btn["rect"].top + 5))
            self.screen.blit(shortcut_text, shortcut_rect)
    
    def _draw_status_panel(self):
        x, y = 720, 610
        
        health_text = self.font_large.render(f"♥ 生命值: {max(0, self.game.health)}", True, RED)
        self.screen.blit(health_text, (x, y))
        
        energy_text = self.font_large.render(f"⚡ 能量: {self.game.energy}", True, DARK_YELLOW)
        self.screen.blit(energy_text, (x, y + 28))
        
        wave_text = self.font_medium.render(f"第 {self.game.wave} 波", True, GREEN)
        self.screen.blit(wave_text, (x + 150, y + 2))
        
        score_text = self.font_medium.render(f"分数: {self.game.score}", True, BLUE)
        self.screen.blit(score_text, (x + 150, y + 26))
        
        if self.selected_tower_type:
            for btn in self.tower_buttons:
                if btn["type"] == self.selected_tower_type:
                    hint_text = self.font_small.render(f"已选择: {btn['name']} (点击地图放置，ESC取消)", True, btn["color"])
                    self.screen.blit(hint_text, (x, y + 55))
                    break
    
    def _draw_waveform_display(self):
        display_rect = pygame.Rect(5, 5, 180, 60)
        pygame.draw.rect(self.screen, WHITE, display_rect, border_radius=6)
        pygame.draw.rect(self.screen, PANEL_BORDER, display_rect, 2, border_radius=6)
        
        center_y = display_rect.centery
        pygame.draw.line(self.screen, LIGHT_GRAY, (display_rect.left + 5, center_y), 
                        (display_rect.right - 5, center_y), 1)
        
        points = []
        for i, sample in enumerate(self.waveform_samples):
            x = display_rect.left + 8 + i * 2
            y = center_y + int(sample * 1.5)
            y = max(display_rect.top + 8, min(display_rect.bottom - 8, y))
            points.append((x, y))
        
        if len(points) >= 2:
            pygame.draw.lines(self.screen, CYAN, False, points, 2)
        
        noise_level = len(self.game.enemies)
        if noise_level > 0:
            status_color = YELLOW if noise_level < 5 else RED
            status_text = self.font_small.render(f"噪声: {noise_level}", True, status_color)
        else:
            status_text = self.font_small.render("波形: 稳定", True, GREEN)
        
        text_rect = status_text.get_rect(topleft=(display_rect.left + 8, display_rect.top + 3))
        self.screen.blit(status_text, text_rect)
        
        title_text = self.font_small.render("电网监测", True, TEXT_LIGHT)
        title_rect = title_text.get_rect(topright=(display_rect.right - 8, display_rect.top + 3))
        self.screen.blit(title_text, title_rect)
    
    def _draw_game_over(self):
        overlay = pygame.Surface((1000, 700), pygame.SRCALPHA)
        overlay.fill((0, 0, 0, 150))
        self.screen.blit(overlay, (0, 0))
        
        box_rect = pygame.Rect(250, 200, 500, 280)
        pygame.draw.rect(self.screen, WHITE, box_rect, border_radius=12)
        pygame.draw.rect(self.screen, PANEL_BORDER, box_rect, 3, border_radius=12)
        
        game_over_text = self.font_title.render("游戏结束 - 变电站核心已损坏!", True, RED)
        text_rect = game_over_text.get_rect(center=(500, 260))
        self.screen.blit(game_over_text, text_rect)
        
        score_text = self.font_large.render(f"最终分数: {self.game.score}", True, TEXT_COLOR)
        score_rect = score_text.get_rect(center=(500, 320))
        self.screen.blit(score_text, score_rect)
        
        wave_text = self.font_large.render(f"到达波次: {self.game.wave}", True, TEXT_COLOR)
        wave_rect = wave_text.get_rect(center=(500, 360))
        self.screen.blit(wave_text, wave_rect)
        
        restart_text = self.font_medium.render("点击任意位置重新开始", True, BLUE)
        restart_rect = restart_text.get_rect(center=(500, 430))
        self.screen.blit(restart_text, restart_rect)
