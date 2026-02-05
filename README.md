# Openclaw_Agent

Minimal scaffold to build and test an “agent” in Google Colab or locally.

## Quickstart (Colab)
In a Colab cell:

```bash
!git clone https://github.com/ParadimeX/Openclaw_Agent.git
%cd Openclaw_Agent
!python -m pip install -U pip
!python -m pip install -r requirements.txt

# quick automated smoke test
!python demo_test.py

# interactive runner
!python run.py
```

## Local
```bash
python -m pip install -r requirements.txt
python run.py
```

## Structure
- `agent.py`: core Agent loop
- `tools.py`: example tools (pure python)
- `run.py`: simple CLI-ish runner for manual tests
- `demo_test.py`: automated smoke test
- `game_guess.py`: tiny terminal game (guess the number)
- `tests/`: minimal tests (pytest)

## Tiny Games

### 1) Guess the Number (terminal)
Run locally:
```bash
python game_guess.py
```
Run in Colab:
```bash
!python game_guess.py
```

### 2) Tic-Tac-Toe (visual, Colab/Jupyter widgets)
In a Colab/Jupyter *cell*:
```python
from game_tictactoe_widget import launch
launch()
```
If widgets are missing:
```bash
!pip -q install ipywidgets
```

### 3) Snake (지렁이) (visual grid, Colab/Jupyter widgets)
In a Colab/Jupyter *cell*:
```python
from game_snake_widget import launch
launch(rows=15, cols=15, speed_ms=180, keyboard=True)
```
Controls:
- Keyboard (in Colab when available): Arrow keys or WASD
- On-screen buttons always work
