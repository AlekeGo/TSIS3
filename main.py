import pygame

from persistence import load_settings, save_settings, load_leaderboard
from racer import RacerGame, WIDTH, HEIGHT
from ui import Button, draw_text, name_input_screen

pygame.init()
pygame.mixer.init()

screen = pygame.display.set_mode((WIDTH, HEIGHT))
pygame.display.set_caption("TSIS 3 Racer")
clock = pygame.time.Clock()

WHITE = (255, 255, 255)
BLACK = (20, 20, 20)
LIGHT_GRAY = (180, 180, 180)
BLUE = (45, 120, 255)
GREEN = (40, 180, 90)
RED = (230, 70, 70)

font = pygame.font.SysFont("Verdana", 22)
big_font = pygame.font.SysFont("Verdana", 38)
small_font = pygame.font.SysFont("Verdana", 16)

settings = load_settings()


def apply_music():
    if settings["sound"]:
        try:
            if not pygame.mixer.music.get_busy():
                pygame.mixer.music.load("assets/music.mp3")
                pygame.mixer.music.play(-1)
        except Exception:
            pass
    else:
        pygame.mixer.music.stop()


def main_menu():
    apply_music()

    buttons = [
        Button(100, 180, 200, 45, "Play", font, BLUE),
        Button(100, 240, 200, 45, "Leaderboard", font, GREEN),
        Button(100, 300, 200, 45, "Settings", font, BLUE),
        Button(100, 360, 200, 45, "Quit", font, RED)
    ]

    while True:
        screen.fill(BLACK)
        draw_text(screen, "TSIS 3 RACER", big_font, WHITE, WIDTH // 2, 90)
        draw_text(screen, "Sprite-based Practice 10-11 extension", small_font, LIGHT_GRAY, WIDTH // 2, 130)

        for button in buttons:
            button.draw(screen)

        for event in pygame.event.get():
            if event.type == pygame.QUIT:
                return "quit"
            if buttons[0].clicked(event):
                return "play"
            if buttons[1].clicked(event):
                return "leaderboard"
            if buttons[2].clicked(event):
                return "settings"
            if buttons[3].clicked(event):
                return "quit"

        pygame.display.flip()
        clock.tick(60)


def leaderboard_screen():
    back = Button(100, 520, 200, 45, "Back", font, RED)

    while True:
        screen.fill(BLACK)
        draw_text(screen, "LEADERBOARD", big_font, WHITE, WIDTH // 2, 60)

        data = load_leaderboard()

        if not data:
            draw_text(screen, "No scores yet", font, LIGHT_GRAY, WIDTH // 2, 180)
        else:
            y = 120
            for i, item in enumerate(data[:10], start=1):
                line = f"{i}. {item['name']} | Score: {item['score']} | {item['distance']}m"
                draw_text(screen, line, small_font, WHITE, WIDTH // 2, y)
                y += 35

        back.draw(screen)

        for event in pygame.event.get():
            if event.type == pygame.QUIT:
                return "quit"
            if back.clicked(event):
                return "menu"

        pygame.display.flip()
        clock.tick(60)


def settings_screen():
    colors = ["blue", "red", "green"]
    difficulties = ["easy", "normal", "hard"]

    sound_btn = Button(70, 180, 260, 45, "", font, BLUE)
    color_btn = Button(70, 250, 260, 45, "", font, GREEN)
    diff_btn = Button(70, 320, 260, 45, "", font, BLUE)
    back_btn = Button(100, 460, 200, 45, "Back", font, RED)

    while True:
        sound_btn.text = f"Sound: {'ON' if settings['sound'] else 'OFF'}"
        color_btn.text = f"Car: {settings['car_color']}"
        diff_btn.text = f"Difficulty: {settings['difficulty']}"

        screen.fill(BLACK)
        draw_text(screen, "SETTINGS", big_font, WHITE, WIDTH // 2, 90)

        sound_btn.draw(screen)
        color_btn.draw(screen)
        diff_btn.draw(screen)
        back_btn.draw(screen)

        for event in pygame.event.get():
            if event.type == pygame.QUIT:
                return "quit"

            if sound_btn.clicked(event):
                settings["sound"] = not settings["sound"]
                save_settings(settings)
                apply_music()

            if color_btn.clicked(event):
                index = colors.index(settings["car_color"])
                settings["car_color"] = colors[(index + 1) % len(colors)]
                save_settings(settings)

            if diff_btn.clicked(event):
                index = difficulties.index(settings["difficulty"])
                settings["difficulty"] = difficulties[(index + 1) % len(difficulties)]
                save_settings(settings)

            if back_btn.clicked(event):
                return "menu"

        pygame.display.flip()
        clock.tick(60)


def play_game():
    username = name_input_screen(screen, clock)

    if username is None:
        return "quit"

    while True:
        game = RacerGame(screen, clock, settings, username)
        result = game.run()

        if result == "retry":
            continue

        return result


def main():
    while True:
        action = main_menu()

        if action == "play":
            result = play_game()
            if result == "quit":
                break

        elif action == "leaderboard":
            result = leaderboard_screen()
            if result == "quit":
                break

        elif action == "settings":
            result = settings_screen()
            if result == "quit":
                break

        elif action == "quit":
            break

    pygame.quit()


if __name__ == "__main__":
    main()