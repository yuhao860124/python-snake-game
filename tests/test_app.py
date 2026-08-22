import os

os.environ.setdefault("SDL_VIDEODRIVER", "dummy")


def test_application_starts_and_exits() -> None:
    from snake_game.app import main

    assert main(max_frames=1) == 0
