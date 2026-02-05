"""A simple *visual* Tic-Tac-Toe game using Jupyter/Colab widgets.

Usage (in a Colab/Jupyter cell):

    from game_tictactoe_widget import launch
    launch()

Notes:
- This is meant for notebook environments (it uses ipywidgets).
- In Colab, widgets are supported; if not, install/enable widgets.
"""

from __future__ import annotations

from dataclasses import dataclass
from typing import List, Optional


@dataclass
class State:
    board: List[str]
    turn: str
    winner: Optional[str] = None


def _check_winner(b: List[str]) -> Optional[str]:
    lines = [
        (0, 1, 2), (3, 4, 5), (6, 7, 8),
        (0, 3, 6), (1, 4, 7), (2, 5, 8),
        (0, 4, 8), (2, 4, 6),
    ]
    for i, j, k in lines:
        if b[i] != " " and b[i] == b[j] == b[k]:
            return b[i]
    if all(x != " " for x in b):
        return "DRAW"
    return None


def launch() -> None:
    try:
        import ipywidgets as W
        from IPython.display import display
    except Exception as e:
        raise RuntimeError(
            "ipywidgets/IPython not available. Run in Colab/Jupyter and/or install ipywidgets."
        ) from e

    state = State(board=[" "] * 9, turn="X")

    header = W.HTML("<b>Tic-Tac-Toe</b>")
    status = W.HTML("Turn: <b>X</b>")

    buttons: List[W.Button] = []

    def render() -> None:
        w = _check_winner(state.board)
        state.winner = w

        # Update buttons
        for idx, btn in enumerate(buttons):
            btn.description = state.board[idx]
            btn.disabled = w is not None or state.board[idx] != " "

        # Update status
        if w is None:
            status.value = f"Turn: <b>{state.turn}</b>"
        elif w == "DRAW":
            status.value = "<b>Draw.</b>"
        else:
            status.value = f"<b>{w} wins!</b>"

    def on_click(idx: int):
        def _handler(_):
            if state.winner is not None:
                return
            if state.board[idx] != " ":
                return
            state.board[idx] = state.turn
            state.turn = "O" if state.turn == "X" else "X"
            render()
        return _handler

    for i in range(9):
        btn = W.Button(
            description=" ",
            layout=W.Layout(width="64px", height="64px"),
            button_style="",
        )
        btn.on_click(on_click(i))
        buttons.append(btn)

    grid = W.GridBox(
        children=buttons,
        layout=W.Layout(
            grid_template_columns="repeat(3, 64px)",
            grid_template_rows="repeat(3, 64px)",
            grid_gap="6px 6px",
        ),
    )

    reset = W.Button(description="Reset", button_style="warning")

    def reset_game(_):
        state.board[:] = [" "] * 9
        state.turn = "X"
        state.winner = None
        render()

    reset.on_click(reset_game)

    ui = W.VBox([header, status, grid, reset])
    display(ui)
    render()
