import pygame
import math
from config import *
from enemy import NoiseEnemy, SurgeEnemy
from tower import Capacitor, Inductor, Compensator

class UI:
    def __init__(self, screen, game):
        self.screen = screen
        self.game = game
        
        self.font_title = get_chinese_font(26)
        self.font_large = get_chinese_font(20)
        self.font_medium = get_chinese_font(16)
        self.font_small = get_chinese_font(14)
        
        self.selected_tower_type = None
        self.hovered_grid_pos = None
        self.selected_tower = None
        
        self.tower_buttons = []
        self._create_tower_buttons()
        
        self.animation_time = 0
        self.waveform_samples = []
        self._init_waveform_display()
        
        self.sell_message = None
        self.sell_message_timer = 0
    
    def _create_tower_buttons(self):
        button_y = 615
        button_height = 65
        button_width = 130
        
        self.tower_buttons = [
            {
                "type": "capacitor",
                "rect": pygame.Rect(20, button_y, button_width, button_height),
                "name": "电容",
                "full_name": CAPACITOR_NAME,
                "cost": CAPACITOR_COST,
                "color": BLUE,
                "light_color": LIGHT_BLUE,
                "bg_color": VERY_LIGHT_BLUE,
                "shortcut": "1"
            },
            {
                "type": "inductor",
                "rect": pygame.Rect(170, button_y, button_width, button_height),
                "name": "电感",
                "full_name": INDUCTOR_NAME,
                "cost": INDUCTOR_COST,
                "color": DARK_YELLOW,
                "light_color": LIGHT_YELLOW,
                "bg_color": (255, 250, 230),
                "shortcut": "2"
            },
            {
                "type": "compensator",
                "rect": pygame.Rect(320, button_y, button_width, button_height),
                "name": "补偿器",
                "full_name": COMPENSATOR_NAME,
                "cost": COMPENSATOR_COST,
                "color": GREEN,
                "light_color": LIGHT_GREEN,
                "bg_color": VERY_LIGHT_GREEN,
                "shortcut": "3"
            }
        ]
    
    def _init_waveform_display(self):
        self.waveform_samples = []
        for i in range(60):
            self.waveform_samples.append(0)
    
    def handle_event(self, event):
        if self.game.game_state == "game_over":
            if event.type == pygame.MOUSEBUTTONDOWN:
                if event.button == 1:
                    self.game.reset_game()
                    self.selected_tower_type = None
                    self.selected_tower = None
            return
        
        if event.type == pygame.MOUSEBUTTONDOWN:
            if event.button == 1:
                pos = pygame.mouse.get_pos()
                self._handle_left_click(pos)
            elif event.button == 3:
                pos = pygame.mouse.get_pos()
                self._handle_right_click(pos)
        
        if event.type == pygame.MOUSEMOTION:
            pos = pygame.mouse.get_pos()
            self._handle_motion(pos)
        
        if event.type == pygame.KEYDOWN:
            if event.key == pygame.K_1:
                self.selected_tower_type = "capacitor" if self.selected_tower_type != "capacitor" else None
                self.selected_tower = None
            elif event.key == pygame.K_2:
                self.selected_tower_type = "inductor" if self.selected_tower_type != "inductor" else None
                self.selected_tower = None
            elif event.key == pygame.K_3:
                self.selected_tower_type = "compensator" if self.selected_tower_type != "compensator" else None
                self.selected_tower = None
            elif event.key == pygame.K_ESCAPE:
                self.selected_tower_type = None
                self.selected_tower = None
    
    def _handle_left_click(self, pos):
        for btn in self.tower_buttons:
            if btn["rect"].collidepoint(pos):
                if self.selected_tower_type == btn["type"]:
                    self.selected_tower_type = None
                else:
                    self.selected_tower_type = btn["type"]
                self.selected_tower = None
                return
        
        if pos[1] < 600:
            grid_pos = self.game.map.get_grid_pos(pos)
            
            if self.selected_tower_type:
                if self.game.place_tower(grid_pos, self.selected_tower_type):
                    pass
            else:
                tower = self.game.get_tower_at(grid_pos)
                if tower:
                    self.selected_tower = tower
                else:
                    self.selected_tower = None
    
    def _handle_right_click(self, pos):
        if pos[1] >= 600:
            return
        
        grid_pos = self.game.map.get_grid_pos(pos)
        tower = self.game.get_tower_at(grid_pos)
        
        if tower:
            result = self.game.sell_tower(grid_pos)
            if result:
                success, refund = result
                self.sell_message = f"已拆除，返还 {refund} 能量"
                self.sell_message_timer = 90
                self.selected_tower = None
        
        self.selected_tower_type = None
    
    def _handle_motion(self, pos):
        if pos[1] < 600:
            self.hovered_grid_pos = self.game.map.get_grid_pos(pos)
        else:
            self.hovered_grid_pos = None
    
    def update(self):
        self.animation_time += 1.0 / FPS
        
        self.waveform_samples.pop(0)
        noise = 0
        
        for enemy in self.game.enemies:
            if enemy.frequency > 0:
                noise += math.sin(self.animation_time * enemy.frequency * 0.01) * 5
        
        self.waveform_samples.append(noise)
        
        if self.sell_message_timer > 0:
            self.sell_message_timer -= 1
            if self.sell_message_timer <= 0:
                self.sell_message = None
    
    def draw(self):
        self._draw_grid()
        self._draw_path()
        self._draw_core()
        self._draw_towers()
        self._draw_enemies()
        self._draw_projectiles()
        self._draw_placement_preview()
        self._draw_selected_tower_info()
        self._draw_bottom_panel()
        self._draw_tower_buttons()
        self._draw_status_panel()
        self._draw_waveform_display()
        self._draw_sell_message()
        
        if self.game.game_state == "game_over":
            self._draw_game_over()
    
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
        
        pygame.draw.lines(self.screen, CABLE_BORDER, False, points, 12)
        pygame.draw.lines(self.screen, CABLE_COLOR, False, points, 8)
        pygame.draw.lines(self.screen, CABLE_LIGHT, False, points, 3)
        
        for x, y in path:
            rect = pygame.Rect(x * GRID_SIZE + 10, y * GRID_SIZE + 10, GRID_SIZE - 20, GRID_SIZE - 20)
            pygame.draw.rect(self.screen, (210, 225, 240), rect)
    
    def _draw_core(self):
        core_x, core_y = self.game.map.get_core_position()
        
        pulse = math.sin(self.animation_time * 2) * 0.12 + 1.0
        
        for i in range(20, 0, -4):
            alpha = max(0, 50 - i * 2)
            s = pygame.Surface((100, 100), pygame.SRCALPHA)
            pygame.draw.circle(s, (*CORE_GLOW[:3], alpha), (50, 50), 20 + i)
            self.screen.blit(s, (core_x - 50, core_y - 50))
        
        pygame.draw.circle(self.screen, CORE_LIGHT, (core_x, core_y), int(24 * pulse))
        pygame.draw.circle(self.screen, CORE_COLOR, (core_x, core_y), 18)
        pygame.draw.circle(self.screen, WHITE, (core_x, core_y), 10)
        
        text = self.font_small.render("核心", True, TEXT_COLOR)
        text_rect = text.get_rect(center=(core_x, core_y + 40))
        self.screen.blit(text, text_rect)
    
    def _draw_towers(self):
        for tower in self.game.towers:
            x, y = int(tower.x), int(tower.y)
            
            is_selected = (self.selected_tower is tower)
            is_hovered = (self.hovered_grid_pos and hasattr(tower, 'grid_pos') and tower.grid_pos == self.hovered_grid_pos)
            
            if is_selected or is_hovered:
                range_surface = pygame.Surface((tower.range * 2, tower.range * 2), pygame.SRCALPHA)
                if is_selected:
                    alpha_fill = 40
                    alpha_border = 120
                else:
                    alpha_fill = 25
                    alpha_border = 80
                pygame.draw.circle(range_surface, (*tower.color, alpha_fill), (tower.range, tower.range), tower.range)
                pygame.draw.circle(range_surface, (*tower.color, alpha_border), (tower.range, tower.range), tower.range, 2)
                self.screen.blit(range_surface, (x - tower.range, y - tower.range))
            
            if isinstance(tower, Capacitor):
                self._draw_capacitor(x, y, tower, is_selected)
            elif isinstance(tower, Inductor):
                self._draw_inductor(x, y, tower, is_selected)
            elif isinstance(tower, Compensator):
                self._draw_compensator(x, y, tower, is_selected)
    
    def _draw_capacitor(self, x, y, tower, selected):
        pulse = math.sin(self.animation_time * 2.5) * 1.5
        
        pygame.draw.rect(self.screen, DARK_BLUE, (x - 14, y - 18, 28, 36), border_radius=4)
        pygame.draw.rect(self.screen, BLUE, (x - 12, y - 16, 24, 32), border_radius=3)
        pygame.draw.rect(self.screen, LIGHT_BLUE, (x - 8, y - 12, 16, 24), border_radius=2)
        
        pygame.draw.line(self.screen, DARK_GRAY, (x - 4, y - 8), (x - 4, y + 8), 2)
        pygame.draw.line(self.screen, DARK_GRAY, (x + 4, y - 8), (x + 4, y + 8), 2)
        
        pygame.draw.line(self.screen, GRAY, (x, y - 18), (x, y - 23), 2)
        pygame.draw.line(self.screen, GRAY, (x, y + 18), (x, y + 23), 2)
        
        glow = int(90 + math.sin(self.animation_time * 3) * 25)
        pygame.draw.circle(self.screen, (glow, glow, min(255, glow + 100)), (x, y), 5 + pulse)
        
        if selected:
            pygame.draw.rect(self.screen, WHITE, (x - 16, y - 20, 32, 40), 2, border_radius=5)
    
    def _draw_inductor(self, x, y, tower, selected):
        pygame.draw.circle(self.screen, (160, 120, 0), (x, y), 17)
        pygame.draw.circle(self.screen, DARK_YELLOW, (x, y), 14)
        
        for i in range(4):
            angle = self.animation_time * 1.5 + i * math.pi / 2
            px = x + int(math.cos(angle) * 9)
            py = y + int(math.sin(angle) * 9)
            pygame.draw.circle(self.screen, YELLOW, (px, py), 4)
        
        pygame.draw.circle(self.screen, LIGHT_YELLOW, (x, y), 6)
        pygame.draw.circle(self.screen, WHITE, (x, y), 3)
        
        pygame.draw.line(self.screen, GRAY, (x - 17, y), (x - 22, y), 2)
        pygame.draw.line(self.screen, GRAY, (x + 17, y), (x + 22, y), 2)
        
        if selected:
            pygame.draw.circle(self.screen, WHITE, (x, y), 19, 2)
    
    def _draw_compensator(self, x, y, tower, selected):
        pulse = math.sin(self.animation_time * 1.5) * 2
        
        points = []
        for i in range(8):
            angle = self.animation_time * 0.3 + i * math.pi / 4
            px = x + int(math.cos(angle) * (18 + pulse))
            py = y + int(math.sin(angle) * (18 + pulse))
            points.append((px, py))
        
        pygame.draw.polygon(self.screen, (170, 220, 190), points)
        pygame.draw.polygon(self.screen, GREEN, points, 2)
        
        pygame.draw.circle(self.screen, LIGHT_GREEN, (x, y), 10)
        pygame.draw.circle(self.screen, GREEN, (x, y), 6)
        pygame.draw.circle(self.screen, WHITE, (x, y), 3)
        
        pygame.draw.rect(self.screen, BLUE, (x - 8, y - 11, 6, 5), border_radius=1)
        pygame.draw.rect(self.screen, DARK_YELLOW, (x + 2, y - 11, 6, 5), border_radius=1)
        
        if selected:
            pygame.draw.polygon(self.screen, WHITE, points, 2)
    
    def _draw_enemies(self):
        for enemy in self.game.enemies:
            x, y = int(enemy.x), int(enemy.y)
            
            if isinstance(enemy, NoiseEnemy):
                self._draw_noise_enemy(x, y, enemy)
            elif isinstance(enemy, SurgeEnemy):
                self._draw_surge_enemy(x, y, enemy)
            
            health_width = 28
            health_height = 4
            health_x = x - health_width // 2
            health_y = y - enemy.size - 8
            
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
        pulse = math.sin(self.animation_time * 5) * 0.12 + 1.0
        size = int(enemy.size * pulse)
        
        for i in range(2):
            offset = i * 3
            pygame.draw.circle(self.screen, (170 - i * 35, 90 - i * 25, 210 - i * 25), 
                             (x + offset // 2, y + offset // 2), size - offset)
        
        pygame.draw.circle(self.screen, PURPLE, (x, y), 7)
        pygame.draw.circle(self.screen, LIGHT_PURPLE, (x, y), 4)
        
        self._draw_enemy_waveform(x, y + enemy.size + 6, enemy)
    
    def _draw_surge_enemy(self, x, y, enemy):
        pulse = math.sin(enemy.pulse_time) * 0.2 + 1.0
        size = int(enemy.size * pulse)
        
        points = []
        for i in range(6):
            angle = i * math.pi / 3 + self.animation_time * 1.2
            px = x + int(math.cos(angle) * size)
            py = y + int(math.sin(angle) * size)
            points.append((px, py))
        
        pygame.draw.polygon(self.screen, (170, 90, 20), points)
        pygame.draw.polygon(self.screen, ORANGE, points, 2)
        
        inner_points = []
        for i in range(6):
            angle = i * math.pi / 3 - self.animation_time * 1.8
            px = x + int(math.cos(angle) * 8)
            py = y + int(math.sin(angle) * 8)
            inner_points.append((px, py))
        pygame.draw.polygon(self.screen, LIGHT_ORANGE, inner_points)
        
        for _ in range(2):
            angle1 = self.animation_time * 3 + _ * 2.5
            angle2 = angle1 + 0.35
            lx1 = x + int(math.cos(angle1) * 22)
            ly1 = y + int(math.sin(angle1) * 22)
            lx2 = x + int(math.cos(angle2) * 22)
            ly2 = y + int(math.sin(angle2) * 22)
            pygame.draw.line(self.screen, YELLOW, (x, y), (lx1, ly1), 1)
            pygame.draw.line(self.screen, YELLOW, (x, y), (lx2, ly2), 1)
        
        self._draw_enemy_waveform(x, y + enemy.size + 8, enemy)
    
    def _draw_enemy_waveform(self, center_x, base_y, enemy):
        points = []
        for i in range(-10, 11):
            t = self.animation_time * 3.5 + i * 0.12
            if enemy.frequency >= FREQUENCY_HIGH:
                amplitude = 3
                freq_scale = 2.2
            elif enemy.frequency >= FREQUENCY_MEDIUM:
                amplitude = 4
                freq_scale = 1.6
            else:
                amplitude = 5
                freq_scale = 1.0
            
            y = base_y + int(amplitude * math.sin(t * freq_scale))
            points.append((center_x + i, y))
        
        if len(points) >= 2:
            pygame.draw.lines(self.screen, enemy.color, False, points, 2)
    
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
            range_alpha = 50
            fill_alpha = 70
        else:
            range_alpha = 25
            fill_alpha = 40
        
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
    
    def _draw_selected_tower_info(self):
        if not self.selected_tower:
            return
        
        x, y = int(self.selected_tower.x), int(self.selected_tower.y)
        tower_name = self.selected_tower.name
        tower_cost = getattr(self.selected_tower, 'cost', 0)
        refund = int(tower_cost * SELL_REFUND_RATIO)
        
        info_surface = pygame.Surface((160, 50), pygame.SRCALPHA)
        info_surface.fill((255, 255, 255, 230))
        pygame.draw.rect(info_surface, PANEL_BORDER, (0, 0, 160, 50), 2, border_radius=6)
        
        name_text = self.font_small.render(tower_name, True, TEXT_COLOR)
        info_surface.blit(name_text, (10, 8))
        
        sell_text = self.font_small.render(f"右键拆除 (返还 {refund})", True, DARK_RED)
        info_surface.blit(sell_text, (10, 28))
        
        info_x = x - 80
        info_y = y - 70
        
        if info_x < 10:
            info_x = 10
        if info_x + 160 > SCREEN_WIDTH - 10:
            info_x = SCREEN_WIDTH - 170
        if info_y < 10:
            info_y = y + 35
        
        self.screen.blit(info_surface, (info_x, info_y))
    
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
            
            pygame.draw.rect(self.screen, bg_color, btn["rect"], border_radius=6)
            pygame.draw.rect(self.screen, border_color, btn["rect"], border_width, border_radius=6)
            
            name_text = self.font_medium.render(btn["name"], True, TEXT_COLOR)
            name_rect = name_text.get_rect(center=(btn["rect"].centerx, btn["rect"].top + 16))
            self.screen.blit(name_text, name_rect)
            
            cost_text = self.font_small.render(f"{btn['cost']}", True, 
                                                 TEXT_COLOR if can_afford else DARK_GRAY)
            cost_rect = cost_text.get_rect(center=(btn["rect"].centerx, btn["rect"].top + 38))
            self.screen.blit(cost_text, cost_rect)
            
            shortcut_text = self.font_small.render(f"[{btn['shortcut']}]", True, TEXT_LIGHT)
            shortcut_rect = shortcut_text.get_rect(topright=(btn["rect"].right - 6, btn["rect"].top + 4))
            self.screen.blit(shortcut_text, shortcut_rect)
    
    def _draw_status_panel(self):
        x, y = 540, 610
        
        health_text = self.font_medium.render(f"♥ {self.game.health}", True, RED)
        self.screen.blit(health_text, (x, y))
        
        energy_text = self.font_medium.render(f"⚡ {self.game.energy}", True, DARK_YELLOW)
        self.screen.blit(energy_text, (x + 100, y))
        
        wave_text = self.font_medium.render(f"第{self.game.wave}波", True, GREEN)
        self.screen.blit(wave_text, (x + 200, y))
        
        score_text = self.font_medium.render(f"{self.game.score}", True, BLUE)
        self.screen.blit(score_text, (x + 290, y))
        
        if self.selected_tower_type:
            for btn in self.tower_buttons:
                if btn["type"] == self.selected_tower_type:
                    hint_text = self.font_small.render(f"点击地图放置 | ESC取消", True, btn["color"])
                    self.screen.blit(hint_text, (x, y + 30))
                    break
    
    def _draw_waveform_display(self):
        display_rect = pygame.Rect(5, 5, 150, 45)
        pygame.draw.rect(self.screen, WHITE, display_rect, border_radius=5)
        pygame.draw.rect(self.screen, PANEL_BORDER, display_rect, 2, border_radius=5)
        
        center_y = display_rect.centery
        pygame.draw.line(self.screen, LIGHT_GRAY, (display_rect.left + 5, center_y), 
                        (display_rect.right - 5, center_y), 1)
        
        points = []
        for i, sample in enumerate(self.waveform_samples):
            x = display_rect.left + 8 + i * 2
            y = center_y + int(sample * 1.2)
            y = max(display_rect.top + 8, min(display_rect.bottom - 8, y))
            points.append((x, y))
        
        if len(points) >= 2:
            pygame.draw.lines(self.screen, CYAN, False, points, 2)
        
        noise_level = len(self.game.enemies)
        if noise_level > 0:
            status_color = YELLOW if noise_level < 4 else RED
            status_text = self.font_small.render(f"噪声: {noise_level}", True, status_color)
        else:
            status_text = self.font_small.render("稳定", True, GREEN)
        
        text_rect = status_text.get_rect(topleft=(display_rect.left + 8, display_rect.top + 2))
        self.screen.blit(status_text, text_rect)
    
    def _draw_sell_message(self):
        if self.sell_message and self.sell_message_timer > 0:
            alpha = min(255, self.sell_message_timer * 3)
            msg_surface = self.font_medium.render(self.sell_message, True, GREEN)
            
            msg_x = SCREEN_WIDTH // 2 - msg_surface.get_width() // 2
            msg_y = 580 - msg_surface.get_height()
            
            bg_surface = pygame.Surface((msg_surface.get_width() + 20, msg_surface.get_height() + 10), pygame.SRCALPHA)
            bg_surface.fill((255, 255, 255, alpha))
            pygame.draw.rect(bg_surface, (*GREEN[:3], alpha), (0, 0, msg_surface.get_width() + 20, msg_surface.get_height() + 10), 2, border_radius=4)
            
            self.screen.blit(bg_surface, (msg_x - 10, msg_y - 5))
            self.screen.blit(msg_surface, (msg_x, msg_y))
    
    def _draw_game_over(self):
        overlay = pygame.Surface((1000, 700), pygame.SRCALPHA)
        overlay.fill((0, 0, 0, 140))
        self.screen.blit(overlay, (0, 0))
        
        box_rect = pygame.Rect(280, 220, 440, 240)
        pygame.draw.rect(self.screen, WHITE, box_rect, border_radius=10)
        pygame.draw.rect(self.screen, PANEL_BORDER, box_rect, 3, border_radius=10)
        
        game_over_text = self.font_title.render("游戏结束", True, RED)
        text_rect = game_over_text.get_rect(center=(500, 270))
        self.screen.blit(game_over_text, text_rect)
        
        sub_text = self.font_medium.render("变电站核心已损坏", True, TEXT_LIGHT)
        sub_rect = sub_text.get_rect(center=(500, 305))
        self.screen.blit(sub_text, sub_rect)
        
        score_text = self.font_large.render(f"分数: {self.game.score}", True, TEXT_COLOR)
        score_rect = score_text.get_rect(center=(500, 350))
        self.screen.blit(score_text, score_rect)
        
        wave_text = self.font_large.render(f"波次: {self.game.wave}", True, TEXT_COLOR)
        wave_rect = wave_text.get_rect(center=(500, 380))
        self.screen.blit(wave_text, wave_rect)
        
        restart_text = self.font_medium.render("点击任意位置重新开始", True, BLUE)
        restart_rect = restart_text.get_rect(center=(500, 430))
        self.screen.blit(restart_text, restart_rect)
