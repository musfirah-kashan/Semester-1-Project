import pygame
import sys

def show_start_screen_with_music(
    background_image_path="screen.png",
    music_path="audio/music.wav",
    ambience_path="audio/ambience.wav"
):
    """
    Show start screen with an image and play looping music/ambience.
    Press any key or click to continue.
    """
    pygame.init()

    if not pygame.mixer.get_init():
        pygame.mixer.init()

    SCREEN_WIDTH, SCREEN_HEIGHT = 640, 480
    screen = pygame.display.set_mode((SCREEN_WIDTH, SCREEN_HEIGHT))
    pygame.display.set_caption("Retro Shinobi")

    try:
        start_image = pygame.image.load("images/screen.png").convert()
        start_image = pygame.transform.scale(start_image, (SCREEN_WIDTH, SCREEN_HEIGHT))
    except Exception as e:
        print("Failed to load start screen image:", e)
        start_image = pygame.Surface((SCREEN_WIDTH, SCREEN_HEIGHT))
        start_image.fill((0, 0, 0))

    try:
        pygame.mixer.music.load(music_path)
        pygame.mixer.music.set_volume(0.5)
        pygame.mixer.music.play(-1)  
    except Exception as e:
        print("Failed to play music:", e)

    try:
        ambience = pygame.mixer.Sound(ambience_path)
        ambience.set_volume(0.2)
        ambience.play(-1)  
    except Exception as e:
        print("Failed to play ambience:", e)

    start_screen_active = True
    clock = pygame.time.Clock()

    while start_screen_active:
        for event in pygame.event.get():
            if event.type == pygame.QUIT:
                pygame.quit()
                sys.exit()
            if event.type == pygame.KEYDOWN or event.type == pygame.MOUSEBUTTONDOWN:
                start_screen_active = False

        screen.blit(start_image, (0, 0))
        pygame.display.flip()
        clock.tick(60)

if __name__ == "__main__":
    show_start_screen_with_music()
    print("Start screen ended, game can start now.")
