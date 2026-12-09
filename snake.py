import asyncio
import math
import random
import sys

import pygame

pygame.init()

WIDTH = 720
HEIGHT = 720
CELL = 24
COLS = ROWS = 24
FPS = 60
MOVE_DELAY = 105

clock = pygame.time.Clock()

screen = pygame.display.set_mode((WIDTH, HEIGHT))
pygame.display.set_caption("Neon Snake")

font = pygame.font.Font(None, 42)
small_font = pygame.font.Font(None, 28)

BG = (7, 12, 28)
GRID = (18, 27, 55)
WHITE = (240, 245, 255)
CYAN = (64, 224, 208)
GREEN = (76, 255, 166)
PINK = (255, 87, 151)
GOLD = (255, 210, 92)

particles = []


def random_food(snake):
    while True:
        position = (
            random.randint(0, COLS - 1),
            random.randint(0, ROWS - 1),
        )
        if position not in snake:
            return position


def reset_game():
    snake = [(COLS // 2, ROWS // 2)]
    direction = (1, 0)
    food = random_food(snake)
    return snake, direction, food, 0, 0, MOVE_DELAY


def spawn_particles(x, y, color):
    for _ in range(18):
        angle = random.uniform(0, 2 * math.pi)
        speed = random.uniform(2, 6)

        particles.append({
            "x": x,
            "y": y,
            "vx": math.cos(angle) * speed,
            "vy": math.sin(angle) * speed,
            "life": random.randint(20, 40),
            "color": color,
        })


def update_particles():
    for particle in particles[:]:
        particle["x"] += particle["vx"]
        particle["y"] += particle["vy"]
        particle["vx"] *= 0.96
        particle["vy"] *= 0.96
        particle["life"] -= 1

        if particle["life"] <= 0:
            particles.remove(particle)


def draw_particles():
    for particle in particles:
        alpha = max(
            0,
            min(255, int(255 * particle["life"] / 40)),
        )

        surface = pygame.Surface((6, 6), pygame.SRCALPHA)
        pygame.draw.circle(
            surface,
            (*particle["color"], alpha),
            (3, 3),
            3,
        )
        screen.blit(
            surface,
            (int(particle["x"]) - 3, int(particle["y"]) - 3),
        )


def rounded_rect(rect, color, radius=8, glow=0):
    if glow:
        glow_surface = pygame.Surface(
            (rect[2] + glow * 2, rect[3] + glow * 2),
            pygame.SRCALPHA,
        )

        pygame.draw.rect(
            glow_surface,
            (*color, 70),
            (
                0,
                0,
                glow_surface.get_width(),
                glow_surface.get_height(),
            ),
            border_radius=radius + glow,
        )

        screen.blit(
            glow_surface,
            (rect[0] - glow, rect[1] - glow),
            special_flags=pygame.BLEND_RGBA_ADD,
        )

    pygame.draw.rect(
        screen,
        color,
        rect,
        border_radius=radius,
    )


def draw_background(time):
    screen.fill(BG)

    for x in range(COLS):
        for y in range(ROWS):
            pulse = int(
                4 * math.sin(time * 0.002 + x * 0.3 + y * 0.2)
            )
            color = (
                GRID[0] + pulse,
                GRID[1] + pulse,
                GRID[2] + pulse,
            )
            pygame.draw.rect(
                screen,
                color,
                pygame.Rect(
                    x * CELL,
                    y * CELL,
                    CELL,
                    CELL,
                ),
                1,
            )


def draw_snake(snake):
    for index in range(len(snake) - 1, -1, -1):
        x, y = snake[index]
        rect = (
            x * CELL + 2,
            y * CELL + 2,
            CELL - 4,
            CELL - 4,
        )

        ratio = index / max(1, len(snake) - 1)
        color = (
            int(GREEN[0] * (1 - ratio) + CYAN[0] * ratio),
            int(GREEN[1] * (1 - ratio) + CYAN[1] * ratio),
            int(GREEN[2] * (1 - ratio) + CYAN[2] * ratio),
        )

        rounded_rect(
            rect,
            color,
            radius=9,
            glow=10 if index == 0 else 4,
        )

        if index == 0:
            head_x = rect[0]
            head_y = rect[1]

            pygame.draw.ellipse(
                screen,
                (255, 255, 255),
                pygame.Rect(head_x + 4, head_y + 4, 6, 6),
            )

            pygame.draw.circle(
                screen,
                BG,
                (head_x + 13, head_y + 7),
                3,
            )
            pygame.draw.circle(
                screen,
                BG,
                (head_x + 13, head_y + 17),
                3,
            )

            pygame.draw.circle(
                screen,
                WHITE,
                (head_x + 14, head_y + 7),
                1,
            )
            pygame.draw.circle(
                screen,
                WHITE,
                (head_x + 14, head_y + 17),
                1,
            )


def draw_food(food, time):
    x, y = food
    center_x = x * CELL + CELL // 2
    center_y = y * CELL + CELL // 2
    pulse = 4 + int(3 * math.sin(time * 0.008))

    glow = pygame.Surface(
        (CELL * 3, CELL * 3),
        pygame.SRCALPHA,
    )

    pygame.draw.circle(
        glow,
        (*PINK, 45),
        (int(CELL * 1.5), int(CELL * 1.5)),
        CELL + pulse,
    )

    screen.blit(
        glow,
        (
            int(center_x - CELL * 1.5),
            int(center_y - CELL * 1.5),
        ),
    )

    pygame.draw.circle(
        screen,
        PINK,
        (center_x, center_y),
        8 + pulse // 2,
    )
    pygame.draw.circle(
        screen,
        (255, 180, 210),
        (center_x - 3, center_y - 3),
        3,
    )


def draw_score(score):
    label = small_font.render(
        "SCORE",
        True,
        (160, 174, 205),
    )
    value = font.render(str(score), True, WHITE)

    screen.blit(label, (WIDTH - 95, 12))
    screen.blit(value, (WIDTH - 90, 38))


def draw_game_over(score):
    overlay = pygame.Surface(
        (WIDTH, HEIGHT),
        pygame.SRCALPHA,
    )
    overlay.fill((4, 8, 20, 205))
    screen.blit(overlay, (0, 0))

    title = font.render("GAME OVER", True, PINK)
    score_text = small_font.render(
        f"Score: {score}",
        True,
        WHITE,
    )
    hint = small_font.render(
        "Press R or ENTER to restart",
        True,
        (170, 185, 220),
    )

    screen.blit(
        title,
        title.get_rect(
            center=(WIDTH // 2, HEIGHT // 2 - 45),
        ),
    )
    screen.blit(
        score_text,
        score_text.get_rect(
            center=(WIDTH // 2, HEIGHT // 2),
        ),
    )
    screen.blit(
        hint,
        hint.get_rect(
            center=(WIDTH // 2, HEIGHT // 2 + 40),
        ),
    )


async def main():
    snake, direction, food, score, move_timer, move_delay = reset_game()

    running = True
    game_active = True
    elapsed_time = 0

    while running:
        dt = clock.tick(FPS)
        elapsed_time += dt
        move_timer += dt

        for event in pygame.event.get():
            if event.type == pygame.QUIT:
                running = False

            if event.type == pygame.KEYDOWN:
                if not game_active:
                    if event.key in (
                        pygame.K_r,
                        pygame.K_RETURN,
                    ):
                        (
                            snake,
                            direction,
                            food,
                            score,
                            move_timer,
                            move_delay,
                        ) = reset_game()
                        game_active = True
                    continue

                if (
                    event.key == pygame.K_UP
                    and direction != (0, 1)
                ):
                    direction = (0, -1)
                elif (
                    event.key == pygame.K_DOWN
                    and direction != (0, -1)
                ):
                    direction = (0, 1)
                elif (
                    event.key == pygame.K_LEFT
                    and direction != (1, 0)
                ):
                    direction = (-1, 0)
                elif (
                    event.key == pygame.K_RIGHT
                    and direction != (-1, 0)
                ):
                    direction = (1, 0)

        if game_active and move_timer >= move_delay:
            move_timer = 0

            head_x, head_y = snake[0]
            dx, dy = direction
            new_head = (head_x + dx, head_y + dy)

            wall_hit = (
                new_head[0] < 0
                or new_head[0] >= COLS
                or new_head[1] < 0
                or new_head[1] >= ROWS
            )

            self_hit = new_head in snake

            if wall_hit or self_hit:
                game_active = False
                spawn_particles(
                    snake[0][0] * CELL + CELL // 2,
                    snake[0][1] * CELL + CELL // 2,
                    PINK,
                )
            else:
                snake.insert(0, new_head)

                if new_head == food:
                    score += 1
                    center_x = (
                        food[0] * CELL + CELL // 2
                    )
                    center_y = (
                        food[1] * CELL + CELL // 2
                    )

                    spawn_particles(
                        center_x,
                        center_y,
                        GOLD,
                    )

                    food = random_food(snake)
                    move_delay = max(65, move_delay - 2)
                else:
                    snake.pop()

        draw_background(elapsed_time)
        draw_food(food, elapsed_time)
        draw_snake(snake)
        update_particles()
        draw_particles()
        draw_score(score)

        if not game_active:
            draw_game_over(score)

        pygame.display.flip()
        await asyncio.sleep(1 / FPS)

    pygame.quit()


asyncio.run(main())