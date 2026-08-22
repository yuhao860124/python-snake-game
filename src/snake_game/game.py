from __future__ import annotations

from collections import deque
from collections.abc import Callable, Iterable
from dataclasses import dataclass
from enum import Enum, auto
from typing import Protocol

Position = tuple[int, int]
FoodPicker = Callable[[tuple[Position, ...]], Position]


class HighScoreStore(Protocol):
    def load(self) -> int: ...

    def save(self, score: int) -> None: ...


class _MemoryHighScoreStore:
    def load(self) -> int:
        return 0

    def save(self, score: int) -> None:
        pass


class Direction(Enum):
    UP = (0, -1)
    DOWN = (0, 1)
    LEFT = (-1, 0)
    RIGHT = (1, 0)


class GameState(Enum):
    START = auto()
    PLAYING = auto()
    PAUSED = auto()
    GAME_OVER = auto()
    VICTORY = auto()


@dataclass(frozen=True)
class GameSnapshot:
    state: GameState
    snake: tuple[Position, ...]
    food: Position | None
    direction: Direction
    score: int
    high_score: int
    speed: int


class GameSession:
    def __init__(
        self,
        food_picker: FoodPicker,
        arena_size: tuple[int, int] = (30, 20),
        initial_snake: tuple[Position, ...] = ((15, 10), (14, 10), (13, 10)),
        initial_direction: Direction = Direction.RIGHT,
        high_score_store: HighScoreStore | None = None,
    ) -> None:
        self._food_picker = food_picker
        self._width, self._height = arena_size
        self._initial_snake = initial_snake
        self._initial_direction = initial_direction
        self._state = GameState.START
        self._snake: tuple[Position, ...] = ()
        self._food: Position | None = None
        self._direction = Direction.RIGHT
        self._score = 0
        self._high_score_store = high_score_store or _MemoryHighScoreStore()
        try:
            loaded_score = self._high_score_store.load()
            valid_score = isinstance(loaded_score, int) and loaded_score >= 0
            self._high_score = loaded_score if valid_score else 0
        except (OSError, ValueError, TypeError):
            self._high_score = 0
        self._turns: deque[Direction] = deque(maxlen=2)

    def start(self) -> None:
        self._snake = self._initial_snake
        self._direction = self._initial_direction
        self._score = 0
        self._turns.clear()
        self._food = self._food_picker(tuple(self._free_cells()))
        self._state = GameState.PLAYING

    def snapshot(self) -> GameSnapshot:
        return GameSnapshot(
            state=self._state,
            snake=self._snake,
            food=self._food,
            direction=self._direction,
            score=self._score,
            high_score=self._high_score,
            speed=min(8 + (self._score // 5) * 2, 18),
        )

    def step(self) -> None:
        if self._state is not GameState.PLAYING:
            return
        if self._turns:
            self._direction = self._turns.popleft()
        dx, dy = self._direction.value
        head_x, head_y = self._snake[0]
        new_head = ((head_x + dx) % self._width, (head_y + dy) % self._height)
        growing = new_head == self._food
        collision_cells = self._snake if growing else self._snake[:-1]
        if new_head in collision_cells:
            self._state = GameState.GAME_OVER
            return
        if growing:
            self._snake = (new_head, *self._snake)
            self._score += 1
            if self._score > self._high_score:
                self._high_score = self._score
                try:
                    self._high_score_store.save(self._high_score)
                except OSError:
                    pass
            free_cells = tuple(self._free_cells())
            if free_cells:
                self._food = self._food_picker(free_cells)
            else:
                self._food = None
                self._state = GameState.VICTORY
        else:
            self._snake = (new_head, *self._snake[:-1])

    def turn(self, direction: Direction) -> None:
        if self._state is not GameState.PLAYING or len(self._turns) == self._turns.maxlen:
            return
        reference = self._turns[-1] if self._turns else self._direction
        dx, dy = direction.value
        ref_x, ref_y = reference.value
        if (dx, dy) != (-ref_x, -ref_y) and direction is not reference:
            self._turns.append(direction)

    def toggle_pause(self) -> None:
        if self._state is GameState.PLAYING:
            self._state = GameState.PAUSED
        elif self._state is GameState.PAUSED:
            self._state = GameState.PLAYING

    def restart(self) -> None:
        if self._state in {GameState.GAME_OVER, GameState.VICTORY, GameState.PLAYING}:
            self.start()

    def _free_cells(self) -> Iterable[Position]:
        occupied = set(self._snake)
        return (
            (x, y)
            for y in range(self._height)
            for x in range(self._width)
            if (x, y) not in occupied
        )
