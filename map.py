from config import GRID_SIZE, SCREEN_WIDTH, SCREEN_HEIGHT

class GameMap:
    def __init__(self):
        self.grid_width = 16
        self.grid_height = 12
        
        self.grid = [[0 for _ in range(self.grid_height)] for _ in range(self.grid_width)]
        
        self.path = self._create_path()
        self._mark_path_on_grid()
        
        self.core_position = (self.grid_width - 2, self.grid_height // 2)
        self._mark_core_on_grid()
    
    def _create_path(self):
        path = []
        
        x, y = 0, self.grid_height // 2
        path.append((x, y))
        
        while x < self.grid_width - 2:
            path.append((x + 1, y))
            x += 1
            
            if x % 4 == 0 and x < self.grid_width - 4:
                direction = 1 if (x // 4) % 2 == 1 else -1
                for _ in range(2):
                    new_y = y + direction
                    if 1 <= new_y < self.grid_height - 1:
                        path.append((x, new_y))
                        y = new_y
        
        return path
    
    def _mark_path_on_grid(self):
        for x, y in self.path:
            self.grid[x][y] = 1
    
    def _mark_core_on_grid(self):
        x, y = self.core_position
        self.grid[x][y] = 2
    
    def get_path(self):
        pixel_path = []
        for x, y in self.path:
            pixel_x = x * GRID_SIZE + GRID_SIZE // 2
            pixel_y = y * GRID_SIZE + GRID_SIZE // 2
            pixel_path.append((pixel_x, pixel_y))
        return pixel_path
    
    def get_start_position(self):
        if self.path:
            x, y = self.path[0]
            return (x * GRID_SIZE + GRID_SIZE // 2, y * GRID_SIZE + GRID_SIZE // 2)
        return (0, SCREEN_HEIGHT // 2)
    
    def get_core_position(self):
        x, y = self.core_position
        return (x * GRID_SIZE + GRID_SIZE // 2, y * GRID_SIZE + GRID_SIZE // 2)
    
    def can_place_tower(self, grid_pos):
        x, y = grid_pos
        if x < 0 or x >= self.grid_width or y < 0 or y >= self.grid_height:
            return False
        return self.grid[x][y] == 0
    
    def place_tower(self, grid_pos):
        x, y = grid_pos
        if self.can_place_tower(grid_pos):
            self.grid[x][y] = 3
    
    def get_grid_pos(self, pixel_pos):
        x = pixel_pos[0] // GRID_SIZE
        y = pixel_pos[1] // GRID_SIZE
        return (int(x), int(y))
    
    def is_path_cell(self, grid_pos):
        x, y = grid_pos
        if x < 0 or x >= self.grid_width or y < 0 or y >= self.grid_height:
            return False
        return self.grid[x][y] == 1
    
    def is_core_cell(self, grid_pos):
        x, y = grid_pos
        if x < 0 or x >= self.grid_width or y < 0 or y >= self.grid_height:
            return False
        return self.grid[x][y] == 2
    
    def is_tower_cell(self, grid_pos):
        x, y = grid_pos
        if x < 0 or x >= self.grid_width or y < 0 or y >= self.grid_height:
            return False
        return self.grid[x][y] == 3
    
    def remove_tower(self, grid_pos):
        x, y = grid_pos
        if self.is_tower_cell(grid_pos):
            self.grid[x][y] = 0
            return True
        return False
