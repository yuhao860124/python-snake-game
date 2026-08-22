# Python 貪食蛇 MVP

## Problem Statement

使用者熟悉 Python，但沒有遊戲開發經驗，希望透過一個範圍清楚的貪食蛇專案學會遊戲迴圈、輸入、狀態更新、碰撞與畫面呈現。完成品必須能在 Windows 上直接遊玩，也要以可理解、可測試、可重複打包的原始碼公開到 GitHub，避免玩家必須先安裝 Python。

## Solution

建立一款以 Python 與 Pygame 製作的繁體中文 Windows 桌面貪食蛇遊戲。玩家使用方向鍵或 WASD 操作蛇，在 30×20 格的環繞場地收集食物、增加長度與分數，並避免自撞。遊戲包含開始、進行、暫停、結束與勝利狀態，永久保存本機最高分。專案公開原始碼、開發說明與 MIT License，並由 GitHub Actions 自動測試；版本標籤觸發單一 Windows `.exe` 的 GitHub Release。

## User Stories

1. As a Python developer new to games, I want the game rules separated from rendering, so that I can understand the game loop without mixing every concern together.
2. As a player, I want a start screen, so that the snake does not move before I am ready.
3. As a player, I want the start screen to show controls, so that I can begin without reading external instructions.
4. As a player, I want to press Enter to start a game, so that starting is quick and keyboard-only.
5. As a player, I want to press Esc to exit from applicable screens, so that leaving the game is predictable.
6. As a player, I want to control the snake with arrow keys, so that the controls match classic snake games.
7. As a player, I want to control the snake with WASD, so that I can use my preferred keyboard layout.
8. As a player, I want opposite-direction input to be rejected, so that an accidental direct reversal does not cause an unfair self-collision.
9. As a player, I want up to two valid turns buffered, so that rapid input remains reliable at high speed.
10. As a player, I want the snake to begin three cells long in the arena center moving right, so that each game starts consistently and fairly.
11. As a player, I want the snake to move on a visible 30×20 grid, so that positions and turns are easy to read.
12. As a player, I want crossing one edge to continue at the corresponding position on the opposite edge, so that the arena uses an 環繞邊界.
13. As a player, I want a 自撞 to end the current 遊戲局, so that growing longer creates increasing risk.
14. As a player, I want food never to appear on the snake, so that every food placement is reachable and valid.
15. As a player, I want eating a 食物 to add one cell to the snake, so that progress is visually meaningful.
16. As a player, I want eating a 食物 to add one point, so that my performance is measurable.
17. As a player, I want the next 食物 to appear after one is eaten, so that play continues without interruption.
18. As a player, I want the initial speed to be eight moves per second, so that a new game is controllable.
19. As a player, I want the 速度等級 to rise by two moves per second for every five points, so that difficulty increases with progress.
20. As a player, I want speed capped at eighteen moves per second, so that the game remains physically playable.
21. As a player, I want the current score visible while playing, so that I can track progress.
22. As a player, I want my 最高分 visible, so that I have a target to beat.
23. As a returning player, I want the 最高分 preserved after closing the game, so that progress survives across launches.
24. As a player, I want missing or corrupt score data to fall back to zero, so that local data problems do not prevent play.
25. As a player, I want to pause and resume with Space, so that I can temporarily stop safely.
26. As a player, I want movement and game time frozen while paused, so that pausing cannot change the outcome.
27. As a player, I want a clear paused indicator, so that I know the current state.
28. As a player, I want the final score and 最高分 displayed after a 自撞, so that I can review the result.
29. As a player, I want to press R after a finished game to start over, so that retrying is immediate.
30. As a player, I want filling all 600 cells to produce a 勝利, so that the finite arena has a valid terminal result.
31. As a player, I want a victory message and final score, so that the exceptional achievement is recognized.
32. As a Traditional Chinese reader, I want all in-game labels and messages in Traditional Chinese, so that the interface is natural to me.
33. As a player, I want a clear dark arcade presentation, so that the green snake, red food, grid, and white text remain readable.
34. As a player, I want the game to run in a fixed 800×600 window, so that layout and movement are consistent.
35. As a Windows player without Python, I want to download a single `.exe`, so that I can play without setting up a development environment.
36. As a source user, I want documented virtual-environment and install commands, so that I can run the game from source.
37. As a contributor, I want automated tests on pushes and pull requests, so that rule regressions are found early.
38. As a maintainer, I want tagged versions built automatically, so that releases are repeatable.
39. As a GitHub visitor, I want clear controls, setup, testing, and download instructions, so that I can understand and use the project.
40. As an open-source user, I want an explicit MIT License, so that reuse terms are unambiguous.

## Implementation Decisions

- Use Python 3.11 or newer. Develop and package primarily with Python 3.12; CI tests Python 3.11, 3.12, and 3.13.
- Use Pygame for the Windows desktop application.
- Use a fixed 800×600 window. The arena is 30×20 cells with 25-pixel cells, 25-pixel horizontal margins, and a 75-pixel status area above it.
- Represent all rule positions in grid coordinates rather than pixels.
- Keep the game-domain model independent of Pygame. Pygame adapts keyboard events, timing, drawing, and application shutdown to the model.
- Expose one high-level game-session interface for starting, accepting direction commands, advancing a movement step, pausing or resuming, and restarting. Expose an observable snapshot containing state, snake, food, direction, score, 最高分, and 速度等級.
- Model explicit start, playing, paused, game-over, and victory states. Only the playing state advances movement.
- Initialize each 遊戲局 with a three-cell snake centered in the arena and moving right.
- Apply 環繞邊界 independently on both axes.
- Reject direct opposite-direction changes and buffer at most two 有效轉向 inputs. Consume at most one buffered turn per movement step.
- A 自撞 terminates the 遊戲局. Moving into the cell vacated by the tail on a non-growth step is valid because that cell is no longer occupied after movement.
- Eating 食物 grows the snake by exactly one cell, increments score by one, and places the next 食物 uniformly among currently unoccupied cells.
- Treat the absence of an unoccupied cell after growth as 勝利 rather than attempting to generate another 食物.
- Start at eight movement steps per second. Add two steps per second at scores 5, 10, 15, 20, and 25, capped at eighteen.
- Decouple rendering frequency from discrete movement frequency so keyboard and window events remain responsive.
- Persist only the 最高分 in a local JSON file. Missing, malformed, inaccessible, or invalid data falls back safely to zero. Failure to save must not terminate gameplay.
- Use arrow keys and WASD for movement, Space for pause/resume, Enter to start, R to restart after game over or victory, and Esc to exit.
- Render all graphics with Pygame primitives: dark background, green snake, visually distinct snake head, red food, subtle grid, and high-contrast light text.
- Use Traditional Chinese UI text and a suitable Windows system font with a safe fallback; do not redistribute a font asset.
- Do not include audio assets or sound behavior in the MVP.
- Manage metadata and dependencies with `pyproject.toml`; use `venv` and `pip` in contributor instructions. Runtime dependency is Pygame; development dependencies include pytest, Ruff, and PyInstaller.
- Publish under the MIT License with `Copyright (c) 2026 yuhao860124`.
- Keep generated build output, virtual environments, caches, local score data, and packaged executables out of source control.
- Use GitHub Actions to run linting and tests on pushes and pull requests.
- On a version tag such as `v1.0.0`, use a Windows runner and Python 3.12 to create a windowed single-file executable with PyInstaller and attach it to a GitHub Release.
- Publish the project as the public GitHub repository `yuhao860124/python-snake-game`.

## Testing Decisions

- Test externally observable behavior through the single game-session seam, not private helpers, container choices, draw-call counts, or pixel output.
- Make randomness controllable through the game-session boundary so tests can assert food placement without depending on chance.
- Test the complete state progression from start through play, pause, game over, restart, and victory.
- Test all four edge crossings and corner wrapping for 環繞邊界.
- Test accepted perpendicular turns, rejected direct reversals, two-input buffering, queue capacity, and one-turn-per-step consumption.
- Test ordinary movement, growth by one cell, score increments, 食物 placement outside the snake, and the 600-cell 勝利 edge case.
- Test 自撞, including the valid case of entering a tail cell that is vacated during the same non-growth step.
- Test speed thresholds immediately below, at, and above each five-point boundary and verify the eighteen-step cap.
- Test pause freezes all gameplay state and resume continues from the same state.
- Test 最高分 updates only when exceeded and survives a save/load boundary. Test missing, corrupt, invalid, and unwritable storage behavior.
- Add one headless application smoke test that initializes and exits without asserting graphical appearance.
- Treat the GitHub workflow as the packaging verification: it must run the test suite before producing the executable, and the release job must fail if packaging fails.
- There is no prior test code in the empty repository. The game-session behavioral seam established here is the project precedent.

## Out of Scope

- Browser, macOS, Linux, and mobile distributions.
- Multiplayer, online accounts, cloud saves, global leaderboards, achievements, or telemetry.
- Multiple difficulty selections, levels, obstacles, special food, poison, power-ups, skins, or themes.
- Mouse or touch controls and controller support.
- Sound effects, music, volume controls, external images, animation assets, or bundled fonts.
- Adjustable window size, fullscreen mode, accessibility settings, localization beyond Traditional Chinese, or configurable key bindings.
- An installer, code signing, automatic updates, and Microsoft Store distribution.
- Committing generated `.exe` files or local score data to the repository.

## Further Notes

- The source repository and README are public; the single-file executable belongs in GitHub Releases rather than Git history.
- PyInstaller single-file executables can start more slowly and may occasionally trigger antivirus heuristics. Code signing is intentionally outside MVP scope.
- The local Python launcher currently defaults to Python 3.14, while `python` resolves to Python 3.12.7. Development instructions must explicitly activate the project virtual environment or select Python 3.12 to avoid installing dependencies into the wrong interpreter.
- Domain vocabulary is defined in `CONTEXT.md` and should remain consistent in future issues and implementation discussions.
