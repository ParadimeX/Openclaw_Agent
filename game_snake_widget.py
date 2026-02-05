"""Snake ("지렁이") game for Colab/Jupyter using ipywidgets.

Usage (in a notebook cell):

    from game_snake_widget import launch
    launch(rows=15, cols=15, speed_ms=180)

Controls:
- Use the on-screen direction buttons (⬆️⬇️⬅️➡️)
- Start/Pause/Reset buttons

Notes:
- Designed to be dependency-light: only ipywidgets + IPython.
- Keyboard control is implemented with a small Colab JS hook when available.
  If it doesn’t work in your environment, use the on-screen buttons.
"""

from __future__ import annotations

import asyncio
import random
from dataclasses import dataclass, field
from typing import List, Tuple, Optional


Pos = Tuple[int, int]


@dataclass
class SnakeState:
    rows: int
    cols: int
    speed_ms: int
    snake: List[Pos] = field(default_factory=list)
    direction: Pos = (0, 1)  # (dr, dc)
    pending_dir: Optional[Pos] = None
    food: Pos = (0, 0)
    running: bool = False
    score: int = 0
    game_over: bool = False
    task: Optional[asyncio.Task] = None


def _rand_empty_cell(rows: int, cols: int, occupied: set[Pos]) -> Pos:
    empties = [(r, c) for r in range(rows) for c in range(cols) if (r, c) not in occupied]
    if not empties:
        return (0, 0)
    return random.choice(empties)


def _add(p: Pos, d: Pos, rows: int, cols: int) -> Pos:
    r = (p[0] + d[0]) % rows
    c = (p[1] + d[1]) % cols
    return (r, c)


def launch(rows: int = 15, cols: int = 15, speed_ms: int = 180, keyboard: bool = True) -> None:
    try:
        import ipywidgets as W
        from IPython.display import display
    except Exception as e:
        raise RuntimeError("ipywidgets/IPython not available. Run in Colab/Jupyter and/or install ipywidgets.") from e

    state = SnakeState(rows=rows, cols=cols, speed_ms=speed_ms)

    # UI elements
    title = W.HTML("<b>Snake (지렁이)</b>")
    status = W.HTML("Score: 0")

    # Cells are HTML widgets for speed
    cell_widgets: List[W.HTML] = [W.HTML("&nbsp;") for _ in range(rows * cols)]

    grid = W.GridBox(
        children=cell_widgets,
        layout=W.Layout(
            grid_template_columns=f"repeat({cols}, 18px)",
            grid_template_rows=f"repeat({rows}, 18px)",
            grid_gap="1px 1px",
        ),
    )

    def idx(r: int, c: int) -> int:
        return r * cols + c

    def cell_style(kind: str) -> str:
        # kind: empty|snake_head|snake|food
        if kind == "empty":
            return "background:#ffffff;border:1px solid #eee;width:18px;height:18px;display:inline-block;"
        if kind == "snake_head":
            return "background:#1f77b4;border:1px solid #e0e0e0;width:18px;height:18px;display:inline-block;"
        if kind == "snake":
            return "background:#4fa3e3;border:1px solid #e0e0e0;width:18px;height:18px;display:inline-block;"
        if kind == "food":
            return "background:#d62728;border:1px solid #e0e0e0;width:18px;height:18px;display:inline-block;"
        return "background:#ffffff;border:1px solid #eee;width:18px;height:18px;display:inline-block;"

    def draw() -> None:
        # reset all
        for w in cell_widgets:
            w.value = f"<div style='{cell_style('empty')}'></div>"

        # food
        fr, fc = state.food
        cell_widgets[idx(fr, fc)].value = f"<div style='{cell_style('food')}'></div>"

        # snake
        if state.snake:
            hr, hc = state.snake[0]
            cell_widgets[idx(hr, hc)].value = f"<div style='{cell_style('snake_head')}'></div>"
            for r, c in state.snake[1:]:
                cell_widgets[idx(r, c)].value = f"<div style='{cell_style('snake')}'></div>"

        if state.game_over:
            status.value = f"<b>Game Over</b> · Score: {state.score}"
        else:
            status.value = f"Score: {state.score}" + (" · Running" if state.running else " · Paused")

    def reset_game(*_):
        if state.task and not state.task.done():
            state.task.cancel()
        state.task = None
        state.running = False
        state.game_over = False
        state.score = 0
        state.direction = (0, 1)
        state.pending_dir = None

        # start centered
        r0, c0 = rows // 2, cols // 2
        state.snake = [(r0, c0), (r0, (c0 - 1) % cols), (r0, (c0 - 2) % cols)]
        occ = set(state.snake)
        state.food = _rand_empty_cell(rows, cols, occ)
        draw()

    def set_dir(new_dir: Pos):
        # prevent 180-degree turn
        dr, dc = new_dir
        cdr, cdc = state.direction
        if (dr, dc) == (-cdr, -cdc):
            return
        state.pending_dir = (dr, dc)

    # Controls
    btn_up = W.Button(description="⬆️", layout=W.Layout(width="48px"))
    btn_down = W.Button(description="⬇️", layout=W.Layout(width="48px"))
    btn_left = W.Button(description="⬅️", layout=W.Layout(width="48px"))
    btn_right = W.Button(description="➡️", layout=W.Layout(width="48px"))

    btn_start = W.Button(description="Start", button_style="success")
    btn_pause = W.Button(description="Pause")
    btn_reset = W.Button(description="Reset", button_style="warning")

    btn_up.on_click(lambda _: set_dir((-1, 0)))
    btn_down.on_click(lambda _: set_dir((1, 0)))
    btn_left.on_click(lambda _: set_dir((0, -1)))
    btn_right.on_click(lambda _: set_dir((0, 1)))

    async def tick_loop():
        try:
            while state.running and not state.game_over:
                await asyncio.sleep(state.speed_ms / 1000)

                if state.pending_dir is not None:
                    state.direction = state.pending_dir
                    state.pending_dir = None

                head = state.snake[0]
                new_head = _add(head, state.direction, rows, cols)

                # collision (allow moving into tail if tail is moving away, handled by checking after possible pop)
                will_grow = new_head == state.food

                new_snake = [new_head] + state.snake
                if not will_grow:
                    tail = new_snake.pop()  # move forward

                # now collision check
                body = set(new_snake[1:])
                if new_head in body:
                    state.game_over = True
                    state.running = False
                    draw()
                    return

                state.snake = new_snake

                if will_grow:
                    state.score += 1
                    occ = set(state.snake)
                    state.food = _rand_empty_cell(rows, cols, occ)

                draw()
        except asyncio.CancelledError:
            return

    def start_game(*_):
        if state.game_over:
            reset_game()
        state.running = True
        draw()
        # start loop
        if state.task is None or state.task.done():
            state.task = asyncio.create_task(tick_loop())

    def pause_game(*_):
        state.running = False
        draw()
        if state.task and not state.task.done():
            state.task.cancel()

    btn_start.on_click(start_game)
    btn_pause.on_click(pause_game)
    btn_reset.on_click(reset_game)

    controls = W.VBox(
        [
            W.HBox([btn_up]),
            W.HBox([btn_left, btn_down, btn_right]),
            W.HBox([btn_start, btn_pause, btn_reset]),
        ]
    )

    # Optional keyboard hook (Colab)
    if keyboard:
        try:
            from google.colab import output  # type: ignore
            from IPython.display import Javascript, display as ipy_display

            cb_name = f"snake_key_{id(state)}"

            def _on_key(key: str):
                k = (key or "").lower()
                if k in {"arrowup", "w"}:
                    set_dir((-1, 0))
                elif k in {"arrowdown", "s"}:
                    set_dir((1, 0))
                elif k in {"arrowleft", "a"}:
                    set_dir((0, -1))
                elif k in {"arrowright", "d"}:
                    set_dir((0, 1))

            output.register_callback(cb_name, _on_key)

            # Attach key listener once per cell output
            js = f"""
            (function() {{
              const cb = "{cb_name}";
              // avoid duplicate listeners
              if (window.__snakeKeyListenerInstalled && window.__snakeKeyListenerInstalled[cb]) return;
              window.__snakeKeyListenerInstalled = window.__snakeKeyListenerInstalled || {{}};
              window.__snakeKeyListenerInstalled[cb] = true;

              // Make sure the output area can be focused
              // Best-effort: focus body on click
              document.addEventListener('click', () => {{ try {{ document.body.focus(); }} catch(e) {{}} }}, true);

              document.addEventListener('keydown', (e) => {{
                const key = e.key;
                const code = e.code;
                // Send Arrow keys and WASD
                const k = (key || code || "");
                if (["ArrowUp","ArrowDown","ArrowLeft","ArrowRight","w","a","s","d","W","A","S","D"].includes(k)) {{
                  e.preventDefault();
                  google.colab.kernel.invokeFunction(cb, [k], {{}});
                }}
              }}, true);
            }})();
            """
            ipy_display(Javascript(js))
            status.value += " · <i>Keyboard: arrows or WASD</i>"
        except Exception:
            # Not in Colab (or no JS bridge). Ignore.
            pass

    ui = W.VBox([title, status, W.HBox([grid, controls])])
    display(ui)
    reset_game()
