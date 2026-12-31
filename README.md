# Connect Four AI

A Python implementation of the Connect Four game with a graphical interface built using Tkinter. The project supports playing against an AI or watching two AI players compete.

## Features

- 6-row by 7-column Connect Four board.
- Human vs AI mode.
- AI vs AI mode.
- Two selectable AI approaches:
  - Minimax with Alpha-Beta pruning (search depth is set to 6 in the interface).
  - Monte Carlo Tree Search (MCTS), configured for 1,000 simulations per move in the current interface.
- Restart button and turn/winner messages.
- Interactive board: click a column to drop a piece.

## Technologies

- Python
- Tkinter
- Minimax
- Alpha-Beta pruning
- Monte Carlo Tree Search (MCTS)

## Run Locally

1. Install Python 3.
2. Clone or download this repository.
3. Open a terminal in the project folder.
4. Run:

```bash
python main.py
```

The game window should open. If Tkinter is not included with your Python installation, install the Tk support package for your operating system.

## Project Structure

| File | Purpose |
| --- | --- |
| `main.py` | Starts the graphical application. |
| `gui.py` | Builds the Tkinter interface and manages game interaction. |
| `game.py` | Handles the board, valid moves, turns, and win/draw checks. |
| `minimax.py` | Implements Minimax with Alpha-Beta pruning. |
| `mcts.py` | Implements Monte Carlo Tree Search. |
| `evaluation.py` | Provides the board evaluation function used by Minimax. |

## My Contribution

My contribution focused on the graphical interface and gameplay interaction, including the Tkinter window, board display, controls, and connecting the interface to the game flow.

