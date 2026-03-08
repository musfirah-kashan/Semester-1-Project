import pygame
import sys

pygame.init()

SCREEN_WIDTH, SCREEN_HEIGHT = 640, 480
screen = pygame.display.set_mode((SCREEN_WIDTH, SCREEN_HEIGHT))
pygame.display.set_caption("Start Screen Example")


start_bg = pygame.image.load("start_screen.png").convert()
start_button = pygame.image.load("start_button.png").convert_alpha()

button_rect = start_button.get_rect(center=(SCREEN_WIDTH // 2, SCREEN_HEIGHT // 2))


running = True
start_game = False

while running:
    for event in pygame.event.get():
        if event.type == pygame.QUIT:
            running = False
        if event.type == pygame.KEYDOWN:
            if event.key == pygame.K_RETURN:
                start_game = True

    if not start_game:
        screen.blit(start_bg, (0, 0))
        screen.blit(start_button, button_rect)
    else:
        screen.fill((50, 150, 50))

    pygame.display.flip()

pygame.quit()
sys.exit()

