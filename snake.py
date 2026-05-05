import pygame
import sys
import random
import os

# ------------- CONFIG -------------
WINDOW_WIDTH = 480
WINDOW_HEIGHT = 640
GRID_SIZE = 20
GRID_WIDTH = WINDOW_WIDTH // GRID_SIZE
GRID_HEIGHT = (WINDOW_HEIGHT - 80) // GRID_SIZE  # leave space for HUD

SNAKE_COLOR = (0, 255, 0)
FOOD_COLOR = (255, 255, 255)
BG_COLOR = (0, 0, 0)
GRID_COLOR = (40, 40, 40)
TEXT_COLOR = (0, 255, 0)
HUD_BG_COLOR = (0, 0, 0)

HIGHSCORE_FILE = "snake_highscore.txt"

# Speeds (frames per second) for difficulty levels
SPEED_LEVELS = {
    "1: Slow": 8,
    "2: Normal": 12,
    "3: Fast": 18,
    "4: Very Fast": 24
}

# ------------- UTILS -------------
def load_highscore():
    if not os.path.exists(HIGHSCORE_FILE):
        return 0
    try:
        with open(HIGHSCORE_FILE, "r") as f:
            return int(f.read().strip() or 0)
    except Exception:
        return 0

def save_highscore(score):
    try:
        with open(HIGHSCORE_FILE, "w") as f:
            f.write(str(score))
    except Exception:
        pass

def draw_text(surface, text, size, x, y, center=True, color=TEXT_COLOR):
    font = pygame.font.SysFont("monospace", size, bold=True)
    render = font.render(text, True, color)
    rect = render.get_rect()
    if center:
        rect.center = (x, y)
    else:
        rect.topleft = (x, y)
    surface.blit(render, rect)

# ------------- GAME OBJECTS -------------
class Snake:
    def __init__(self):
        self.reset()

    def reset(self):
        self.direction = pygame.Vector2(1, 0)
        self.next_direction = pygame.Vector2(1, 0)
        start_x = GRID_WIDTH // 2
        start_y = GRID_HEIGHT // 2
        self.body = [
            pygame.Vector2(start_x - 2, start_y),
            pygame.Vector2(start_x - 1, start_y),
            pygame.Vector2(start_x, start_y),
        ]
        self.grow_pending = 0

    def set_direction(self, new_dir):
        # Prevent reversing directly
        if new_dir.x == -self.direction.x and new_dir.y == -self.direction.y:
            return
        self.next_direction = new_dir

    def move(self):
        self.direction = self.next_direction
        new_head = self.body[-1] + self.direction
        self.body.append(new_head)
        if self.grow_pending > 0:
            self.grow_pending -= 1
        else:
            self.body.pop(0)

    def grow(self, amount=1):
        self.grow_pending += amount

    def head(self):
        return self.body[-1]

    def hits_self(self):
        head = self.head()
        return head in self.body[:-1]

    def hits_wall(self):
        head = self.head()
        return (
            head.x < 0 or head.x >= GRID_WIDTH or
            head.y < 0 or head.y >= GRID_HEIGHT
        )

    def draw(self, surface):
        for segment in self.body:
            x = int(segment.x * GRID_SIZE)
            y = int(segment.y * GRID_SIZE) + 80  # offset for HUD
            rect = pygame.Rect(x, y, GRID_SIZE, GRID_SIZE)
            pygame.draw.rect(surface, SNAKE_COLOR, rect)

class Food:
    def __init__(self, snake_body):
        self.position = pygame.Vector2(0, 0)
        self.randomize(snake_body)

    def randomize(self, snake_body):
        while True:
            x = random.randint(0, GRID_WIDTH - 1)
            y = random.randint(0, GRID_HEIGHT - 1)
            pos = pygame.Vector2(x, y)
            if pos not in snake_body:
                self.position = pos
                break

    def draw(self, surface):
        x = int(self.position.x * GRID_SIZE)
        y = int(self.position.y * GRID_SIZE) + 80
        rect = pygame.Rect(x, y, GRID_SIZE, GRID_SIZE)
        pygame.draw.rect(surface, FOOD_COLOR, rect)

# ------------- MAIN GAME -------------
def difficulty_menu(screen, clock):
    options = list(SPEED_LEVELS.keys())
    selected = 1  # default to "Normal"

    while True:
        screen.fill(BG_COLOR)
        draw_text(screen, "SNAKE", 48, WINDOW_WIDTH // 2, 120)
        draw_text(screen, "Select Speed", 24, WINDOW_WIDTH // 2, 180)

        for i, opt in enumerate(options):
            color = TEXT_COLOR if i == selected else (0, 120, 0)
            draw_text(
                screen,
                opt,
                24,
                WINDOW_WIDTH // 2,
                240 + i * 40,
                color=color
            )

        draw_text(screen, "Use UP/DOWN, ENTER to confirm", 16,
                  WINDOW_WIDTH // 2, WINDOW_HEIGHT - 80)

        pygame.display.flip()
        clock.tick(30)

        for event in pygame.event.get():
            if event.type == pygame.QUIT:
                pygame.quit()
                sys.exit()
            elif event.type == pygame.KEYDOWN:
                if event.key in (pygame.K_UP, pygame.K_w):
                    selected = (selected - 1) % len(options)
                elif event.key in (pygame.K_DOWN, pygame.K_s):
                    selected = (selected + 1) % len(options)
                elif event.key in (pygame.K_RETURN, pygame.K_SPACE):
                    return SPEED_LEVELS[options[selected]]

def game_over_menu(screen, clock, score, highscore):
    blink = True
    blink_timer = 0

    while True:
        screen.fill(BG_COLOR)
        draw_text(screen, "GAME OVER", 40, WINDOW_WIDTH // 2, 160)
        draw_text(screen, f"Score: {score}", 24, WINDOW_WIDTH // 2, 220)
        draw_text(screen, f"Highscore: {highscore}", 24, WINDOW_WIDTH // 2, 260)

        blink_timer += 1
        if blink_timer > 20:
            blink = not blink
            blink_timer = 0

        if blink:
            draw_text(screen, "Press ENTER to play again", 20,
                      WINDOW_WIDTH // 2, 340)
            draw_text(screen, "Press ESC to quit", 20,
                      WINDOW_WIDTH // 2, 380)

        pygame.display.flip()
        clock.tick(30)

        for event in pygame.event.get():
            if event.type == pygame.QUIT:
                pygame.quit()
                sys.exit()
            elif event.type == pygame.KEYDOWN:
                if event.key == pygame.K_RETURN or event.key == pygame.K_SPACE:
                    return True
                elif event.key == pygame.K_ESCAPE:
                    return False

def draw_grid(surface):
    for x in range(0, WINDOW_WIDTH, GRID_SIZE):
        pygame.draw.line(surface, GRID_COLOR, (x, 80), (x, WINDOW_HEIGHT))
    for y in range(80, WINDOW_HEIGHT, GRID_SIZE):
        pygame.draw.line(surface, GRID_COLOR, (0, y), (WINDOW_WIDTH, y))

def main():
    pygame.init()
    pygame.display.set_caption("Snake - Nokia Style")
    screen = pygame.display.set_mode((WINDOW_WIDTH, WINDOW_HEIGHT))
    clock = pygame.time.Clock()

    highscore = load_highscore()

    while True:
        fps = difficulty_menu(screen, clock)

        snake = Snake()
        food = Food(snake.body)
        score = 0
        paused = False

        while True:
            for event in pygame.event.get():
                if event.type == pygame.QUIT:
                    save_highscore(highscore)
                    pygame.quit()
                    sys.exit()
                elif event.type == pygame.KEYDOWN:
                    if event.key in (pygame.K_UP, pygame.K_w):
                        snake.set_direction(pygame.Vector2(0, -1))
                    elif event.key in (pygame.K_DOWN, pygame.K_s):
                        snake.set_direction(pygame.Vector2(0, 1))
                    elif event.key in (pygame.K_LEFT, pygame.K_a):
                        snake.set_direction(pygame.Vector2(-1, 0))
                    elif event.key in (pygame.K_RIGHT, pygame.K_d):
                        snake.set_direction(pygame.Vector2(1, 0))
                    elif event.key == pygame.K_p:
                        paused = not paused

            if not paused:
                snake.move()

                # Check collisions
                if snake.hits_wall() or snake.hits_self():
                    if score > highscore:
                        highscore = score
                        save_highscore(highscore)
                    again = game_over_menu(screen, clock, score, highscore)
                    if not again:
                        pygame.quit()
                        sys.exit()
                    else:
                        break

                # Food collision
                if snake.head() == food.position:
                    score += 1
                    snake.grow(1)
                    food.randomize(snake.body)

            # DRAW
            screen.fill(BG_COLOR)

            # HUD
            pygame.draw.rect(screen, HUD_BG_COLOR, (0, 0, WINDOW_WIDTH, 80))
            draw_text(screen, f"Score: {score}", 20, 10, 10, center=False)
            draw_text(screen, f"High: {highscore}", 20, 10, 40, center=False)
            draw_text(screen, f"Speed: {fps} FPS", 16, WINDOW_WIDTH - 10, 10,
                      center=False)
            draw_text(screen, "P: Pause", 16, WINDOW_WIDTH - 10, 40,
                      center=False)

            draw_grid(screen)
            food.draw(screen)
            snake.draw(screen)

            if paused:
                draw_text(screen, "PAUSED", 32, WINDOW_WIDTH // 2,
                          WINDOW_HEIGHT // 2)

            pygame.display.flip()
            clock.tick(fps)

if __name__ == "__main__":
    main()
