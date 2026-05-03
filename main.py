import pygame
import sys
from game import Game
from ui import UI

def main():
    pygame.init()
    pygame.mixer.init()
    
    screen = pygame.display.set_mode((1000, 700))
    pygame.display.set_caption("守护变电站核心 - 电网净化之战")
    
    clock = pygame.time.Clock()
    
    game = Game()
    ui = UI(screen, game)
    
    running = True
    
    while running:
        dt = clock.tick(60) / 1000.0
        
        for event in pygame.event.get():
            if event.type == pygame.QUIT:
                running = False
            elif event.type == pygame.KEYDOWN:
                if event.key == pygame.K_ESCAPE:
                    running = False
            ui.handle_event(event)
        
        game.update(dt)
        ui.update()
        
        screen.fill((30, 30, 40))
        ui.draw()
        pygame.display.flip()
    
    pygame.quit()
    sys.exit()

if __name__ == "__main__":
    main()
