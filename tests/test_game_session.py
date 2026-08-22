from snake_game.game import Direction, GameSession, GameState
from snake_game.storage import JsonHighScoreStore


class MemoryHighScoreStore:
    def __init__(self, value: int = 0) -> None:
        self.value = value

    def load(self) -> int:
        return self.value

    def save(self, score: int) -> None:
        self.value = score


def test_player_can_start_a_game() -> None:
    game = GameSession(food_picker=lambda cells: cells[0])

    assert game.snapshot().state is GameState.START

    game.start()

    snapshot = game.snapshot()
    assert snapshot.state is GameState.PLAYING
    assert snapshot.snake == ((15, 10), (14, 10), (13, 10))
    assert snapshot.direction is Direction.RIGHT
    assert snapshot.score == 0
    assert snapshot.speed == 8
    assert snapshot.food not in snapshot.snake


def test_snake_moves_through_the_wrapping_boundary() -> None:
    game = GameSession(food_picker=lambda cells: cells[0])
    game.start()

    for _ in range(15):
        game.step()

    assert game.snapshot().snake[0] == (0, 10)


def test_player_can_buffer_two_valid_turns_but_not_reverse() -> None:
    game = GameSession(food_picker=lambda cells: cells[0])
    game.start()

    game.turn(Direction.LEFT)
    game.turn(Direction.UP)
    game.turn(Direction.LEFT)
    game.turn(Direction.DOWN)
    game.step()
    assert game.snapshot().snake[0] == (15, 9)

    game.step()
    assert game.snapshot().snake[0] == (14, 9)

    game.step()
    assert game.snapshot().snake[0] == (13, 9)


def test_eating_food_grows_scores_and_increases_speed_at_five_points() -> None:
    foods = iter(((16, 10), (17, 10), (18, 10), (19, 10), (20, 10), (21, 10)))
    game = GameSession(food_picker=lambda cells: next(foods))
    game.start()

    for _ in range(5):
        game.step()

    snapshot = game.snapshot()
    assert snapshot.snake[0] == (20, 10)
    assert len(snapshot.snake) == 8
    assert snapshot.score == 5
    assert snapshot.speed == 10
    assert snapshot.food == (21, 10)


def test_self_collision_ends_the_game() -> None:
    foods = iter(((16, 10), (16, 11), (0, 0)))
    game = GameSession(food_picker=lambda cells: next(foods))
    game.start()
    game.step()
    game.turn(Direction.DOWN)
    game.step()
    game.turn(Direction.LEFT)
    game.step()
    game.turn(Direction.UP)

    game.step()

    assert game.snapshot().state is GameState.GAME_OVER


def test_pause_freezes_play_and_restart_restores_initial_state() -> None:
    game = GameSession(food_picker=lambda cells: cells[0])
    game.start()
    before_pause = game.snapshot()

    game.toggle_pause()
    game.step()
    assert game.snapshot().state is GameState.PAUSED
    assert game.snapshot().snake == before_pause.snake

    game.toggle_pause()
    game.step()
    assert game.snapshot().snake[0] == (16, 10)

    game.restart()
    assert game.snapshot().snake == ((15, 10), (14, 10), (13, 10))
    assert game.snapshot().state is GameState.PLAYING


def test_filling_the_arena_is_a_victory() -> None:
    game = GameSession(
        food_picker=lambda cells: (1, 1),
        arena_size=(2, 2),
        initial_snake=((0, 1), (0, 0), (1, 0)),
        initial_direction=Direction.RIGHT,
    )
    game.start()

    game.step()

    snapshot = game.snapshot()
    assert snapshot.state is GameState.VICTORY
    assert snapshot.score == 1
    assert len(snapshot.snake) == 4
    assert snapshot.food is None


def test_high_score_is_loaded_and_saved_when_beaten() -> None:
    scores = MemoryHighScoreStore(0)
    game = GameSession(
        food_picker=lambda cells: (1, 1),
        arena_size=(2, 2),
        initial_snake=((0, 1), (0, 0), (1, 0)),
        initial_direction=Direction.RIGHT,
        high_score_store=scores,
    )
    game.start()

    game.step()

    assert game.snapshot().high_score == 1
    assert scores.value == 1


def test_high_score_survives_a_json_save_and_load_boundary(tmp_path) -> None:
    score_path = tmp_path / "high-score.json"
    first_game = GameSession(
        food_picker=lambda cells: (1, 1),
        arena_size=(2, 2),
        initial_snake=((0, 1), (0, 0), (1, 0)),
        high_score_store=JsonHighScoreStore(score_path),
    )
    first_game.start()
    first_game.step()

    returning_game = GameSession(
        food_picker=lambda cells: cells[0],
        high_score_store=JsonHighScoreStore(score_path),
    )

    assert returning_game.snapshot().high_score == 1
