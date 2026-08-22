from __future__ import annotations

import os
import random
from pathlib import Path

import pygame

from snake_game.game import Direction, GameSession, GameSnapshot, GameState
from snake_game.storage import JsonHighScoreStore

WINDOW_SIZE = (800, 600)
CELL_SIZE = 25
ARENA_LEFT = 25
ARENA_TOP = 75
ARENA_WIDTH = 750
ARENA_HEIGHT = 500
FPS = 60

BACKGROUND = (13, 17, 23)
ARENA_COLOR = (18, 25, 32)
GRID_COLOR = (32, 43, 52)
SNAKE_COLOR = (70, 200, 105)
HEAD_COLOR = (120, 245, 145)
FOOD_COLOR = (240, 75, 75)
TEXT_COLOR = (235, 241, 245)
MUTED_COLOR = (155, 170, 180)

DIRECTION_KEYS = {
    pygame.K_UP: Direction.UP,
    pygame.K_w: Direction.UP,
    pygame.K_DOWN: Direction.DOWN,
    pygame.K_s: Direction.DOWN,
    pygame.K_LEFT: Direction.LEFT,
    pygame.K_a: Direction.LEFT,
    pygame.K_RIGHT: Direction.RIGHT,
    pygame.K_d: Direction.RIGHT,
}


def _score_path() -> Path:
    base = Path(os.environ.get("LOCALAPPDATA", Path.home()))
    return base / "PythonSnakeGame" / "high-score.json"


def _font(size: int) -> pygame.font.Font:
    name = pygame.font.match_font("microsoftjhenghei,notosanstc,arialunicode,arial")
    return pygame.font.Font(name, size)


def _draw_centered(
    surface: pygame.Surface,
    font: pygame.font.Font,
    text: str,
    y: int,
    color: tuple[int, int, int] = TEXT_COLOR,
) -> None:
    rendered = font.render(text, True, color)
    surface.blit(rendered, rendered.get_rect(center=(WINDOW_SIZE[0] // 2, y)))


def _draw_game(surface: pygame.Surface, snapshot: GameSnapshot) -> None:
    surface.fill(BACKGROUND)
    pygame.draw.rect(surface, ARENA_COLOR, (ARENA_LEFT, ARENA_TOP, ARENA_WIDTH, ARENA_HEIGHT))
    for x in range(31):
        px = ARENA_LEFT + x * CELL_SIZE
        pygame.draw.line(surface, GRID_COLOR, (px, ARENA_TOP), (px, ARENA_TOP + ARENA_HEIGHT))
    for y in range(21):
        py = ARENA_TOP + y * CELL_SIZE
        pygame.draw.line(surface, GRID_COLOR, (ARENA_LEFT, py), (ARENA_LEFT + ARENA_WIDTH, py))

    if snapshot.food is not None:
        x, y = snapshot.food
        center = (
            ARENA_LEFT + x * CELL_SIZE + CELL_SIZE // 2,
            ARENA_TOP + y * CELL_SIZE + CELL_SIZE // 2,
        )
        pygame.draw.circle(surface, FOOD_COLOR, center, CELL_SIZE // 3)

    for index, (x, y) in enumerate(reversed(snapshot.snake)):
        color = HEAD_COLOR if index == len(snapshot.snake) - 1 else SNAKE_COLOR
        rect = pygame.Rect(
            ARENA_LEFT + x * CELL_SIZE + 2,
            ARENA_TOP + y * CELL_SIZE + 2,
            CELL_SIZE - 4,
            CELL_SIZE - 4,
        )
        pygame.draw.rect(surface, color, rect, border_radius=5)

    status_font = _font(25)
    score = status_font.render(f"分數：{snapshot.score}", True, TEXT_COLOR)
    high = status_font.render(f"最高分：{snapshot.high_score}", True, TEXT_COLOR)
    speed = status_font.render(f"速度：{snapshot.speed}", True, MUTED_COLOR)
    surface.blit(score, (25, 22))
    surface.blit(high, (300, 22))
    surface.blit(speed, (650, 22))


def _draw_overlay(surface: pygame.Surface, snapshot: GameSnapshot) -> None:
    title_font = _font(46)
    body_font = _font(24)
    if snapshot.state is GameState.START:
        surface.fill(BACKGROUND)
        _draw_centered(surface, title_font, "貪食蛇", 190, HEAD_COLOR)
        _draw_centered(surface, body_font, "方向鍵 / WASD：移動", 285)
        _draw_centered(surface, body_font, "空白鍵：暫停　Esc：離開", 330)
        _draw_centered(surface, body_font, f"最高分：{snapshot.high_score}", 385, MUTED_COLOR)
        _draw_centered(surface, body_font, "按 Enter 開始", 455, FOOD_COLOR)
        return

    if snapshot.state not in {GameState.PAUSED, GameState.GAME_OVER, GameState.VICTORY}:
        return
    shade = pygame.Surface(WINDOW_SIZE, pygame.SRCALPHA)
    shade.fill((0, 0, 0, 175))
    surface.blit(shade, (0, 0))
    if snapshot.state is GameState.PAUSED:
        _draw_centered(surface, title_font, "已暫停", 265)
        _draw_centered(surface, body_font, "按空白鍵繼續", 330, MUTED_COLOR)
    else:
        title = "你贏了！" if snapshot.state is GameState.VICTORY else "遊戲結束"
        _draw_centered(surface, title_font, title, 230, HEAD_COLOR)
        _draw_centered(surface, body_font, f"本局分數：{snapshot.score}", 300)
        _draw_centered(surface, body_font, f"最高分：{snapshot.high_score}", 340)
        _draw_centered(surface, body_font, "按 R 再玩一次　Esc 離開", 410, MUTED_COLOR)


def _handle_key(game: GameSession, key: int) -> bool:
    state = game.snapshot().state
    if key == pygame.K_ESCAPE:
        return False
    if state is GameState.START and key == pygame.K_RETURN:
        game.start()
    elif key == pygame.K_SPACE:
        game.toggle_pause()
    elif state in {GameState.GAME_OVER, GameState.VICTORY} and key == pygame.K_r:
        game.restart()
    elif key in DIRECTION_KEYS:
        game.turn(DIRECTION_KEYS[key])
    return True


def main(max_frames: int | None = None) -> int:
    pygame.init()
    surface = pygame.display.set_mode(WINDOW_SIZE)
    pygame.display.set_caption("Python 貪食蛇")
    clock = pygame.time.Clock()
    game = GameSession(
        food_picker=random.choice,
        high_score_store=JsonHighScoreStore(_score_path()),
    )
    running = True
    elapsed = 0.0
    frames = 0
    while running and (max_frames is None or frames < max_frames):
        elapsed += clock.tick(FPS) / 1000
        for event in pygame.event.get():
            if event.type == pygame.QUIT:
                running = False
            elif event.type == pygame.KEYDOWN:
                running = _handle_key(game, event.key)

        snapshot = game.snapshot()
        if snapshot.state is GameState.PLAYING:
            step_time = 1 / snapshot.speed
            while elapsed >= step_time:
                game.step()
                elapsed -= step_time
                snapshot = game.snapshot()
                if snapshot.state is not GameState.PLAYING:
                    break
        else:
            elapsed = 0.0

        snapshot = game.snapshot()
        _draw_game(surface, snapshot)
        _draw_overlay(surface, snapshot)
        pygame.display.flip()
        frames += 1

    pygame.quit()
    return 0


if __name__ == "__main__":
    raise SystemExit(main())

