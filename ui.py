import pygame

WHITE = (255, 255, 255)
BLACK = (20, 20, 20)
LIGHT_GRAY = (180, 180, 180)
BLUE = (45, 120, 255)


class Button:
    def __init__(self, x, y, w, h, text, font, color=BLUE):
        self.rect = pygame.Rect(x, y, w, h)
        self.text = text
        self.font = font
        self.color = color

    def draw(self, screen):
        mouse = pygame.mouse.get_pos()
        color = LIGHT_GRAY if self.rect.collidepoint(mouse) else self.color

        pygame.draw.rect(screen, color, self.rect, border_radius=10)
        pygame.draw.rect(screen, WHITE, self.rect, 2, border_radius=10)

        text = self.font.render(self.text, True, WHITE)
        screen.blit(text, text.get_rect(center=self.rect.center))

    def clicked(self, event):
        return event.type == pygame.MOUSEBUTTONDOWN and event.button == 1 and self.rect.collidepoint(event.pos)


def draw_text(screen, text, font, color, x, y, center=True):
    image = font.render(text, True, color)
    rect = image.get_rect()

    if center:
        rect.center = (x, y)
    else:
        rect.topleft = (x, y)

    screen.blit(image, rect)


def name_input_screen(screen, clock):
    font = pygame.font.SysFont("Verdana", 28)
    small = pygame.font.SysFont("Verdana", 18)
    name = ""

    while True:
        screen.fill(BLACK)

        draw_text(screen, "Enter your name", font, WHITE, 200, 190)
        pygame.draw.rect(screen, WHITE, (55, 250, 290, 50), 2, border_radius=8)
        draw_text(screen, name if name else "Player", font, WHITE, 200, 275)
        draw_text(screen, "Press ENTER to start", small, LIGHT_GRAY, 200, 340)

        for event in pygame.event.get():
            if event.type == pygame.QUIT:
                return None

            if event.type == pygame.KEYDOWN:
                if event.key == pygame.K_RETURN:
                    return name.strip() or "Player"
                if event.key == pygame.K_BACKSPACE:
                    name = name[:-1]
                elif len(name) < 12 and event.unicode.isprintable():
                    name += event.unicode

        pygame.display.flip()
        clock.tick(60)