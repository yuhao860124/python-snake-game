# Python 貪食蛇

使用 Python 與 Pygame 製作的繁體中文桌面貪食蛇。蛇會穿越場地邊界並從另一側出現；吃到食物會成長、得分並逐步加速，撞到自己則遊戲結束。

## 操作方式

- `Enter`：開始遊戲
- 方向鍵或 `WASD`：移動
- `Space`：暫停／繼續
- `R`：遊戲結束或勝利後重新開始
- `Esc`：離開遊戲

## 下載 Windows 版本

不想安裝 Python 的玩家，可以前往 [Releases](https://github.com/yuhao860124/python-snake-game/releases) 下載最新的 `python-snake-game.exe`。第一個 Release 會在 `v1.0.0` 發布時提供。

## 從原始碼執行

需要 Python 3.11 以上版本，建議使用 Python 3.12。由於電腦可能安裝多個 Python 版本，以下指令明確選擇 3.12：

```powershell
py -3.12 -m venv .venv
.\.venv\Scripts\Activate.ps1
python -m pip install -e .
python -m snake_game
```

## 開發與測試

```powershell
python -m pip install -e ".[dev]"
python -m pytest
ruff check .
```

本機建立單一 Windows 執行檔：

```powershell
pyinstaller --onefile --windowed --name python-snake-game src/snake_game/app.py
```

核心遊戲規則與 Pygame 顯示層分離。領域詞彙請參考 [CONTEXT.md](CONTEXT.md)，完整 MVP 規格請參考 [GitHub issue #1](https://github.com/yuhao860124/python-snake-game/issues/1)。

## 授權

[MIT License](LICENSE)

