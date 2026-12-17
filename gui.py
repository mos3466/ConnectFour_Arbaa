import tkinter as tk
from minimax import get_best_move
from mcts import get_best_move as mcts_move
from game import create_board, get_valid_moves, drop_piece
from game import check_winner, check_draw
from game import ROWS, COLS, YELLOW, RED


# Create window
window = tk.Tk()
window.title("Connect Four AI")
window.geometry("650x740")
window.config(bg="#0b1220")

# Game settings
board = create_board()
current_player = YELLOW
game_over = False
game_mode = "Human vs AI"
ai_algorithm = "mcts"

CELL = 75


# Title
title = tk.Label(
    window,
    text="CONNECT FOUR",
    font=("Arial", 28, "bold"),
    fg="white",
    bg="#0b1220"
)
title.pack(pady=15)


# Player message
message = tk.Label(
    window,
    text="Yellow Player Turn",
    font=("Arial", 16, "bold"),
    fg="yellow",
    bg="#0b1220"
)
message.pack(pady=10)


# Change game mode
def set_mode(mode):
    global game_mode
    game_mode = mode
    restart_game()


def set_algorithm(algo):
    global ai_algorithm
    ai_algorithm = algo
    restart_game()


# Game mode buttons
mode_frame = tk.Frame(window, bg="#0b1220")
mode_frame.pack(pady=5)

human_button = tk.Button(
    mode_frame,
    text="Human vs AI",
    command=lambda: set_mode("Human vs AI")
)
human_button.grid(row=0, column=0, padx=5)

ai_button = tk.Button(
    mode_frame,
    text="AI vs AI",
    command=lambda: set_mode("AI vs AI")
)
ai_button.grid(row=0, column=1, padx=5)

# AI algorithm buttons
algo_frame = tk.Frame(window, bg="#0b1220")
algo_frame.pack(pady=4)

tk.Button(
    algo_frame,
    text="AI: Alpha-Beta",
    font=("Arial", 10, "bold"),
    bg="#334155",
    fg="white",
    width=15,
    command=lambda: set_algorithm("minimax")
).grid(row=0, column=0, padx=5)

tk.Button(
    algo_frame,
    text="AI: MCTS",
    font=("Arial", 10, "bold"),
    bg="#334155",
    fg="white",
    width=15,
    command=lambda: set_algorithm("mcts")
).grid(row=0, column=1, padx=5)


# Game board
canvas = tk.Canvas(
    window,
    width=COLS * CELL,
    height=ROWS * CELL,
    bg="#1769aa",
    highlightthickness=0
)
canvas.pack(pady=15)


# Draw game board
def draw_board():
    canvas.delete("all")

    for row in range(ROWS):
        for col in range(COLS):
            x1 = col * CELL + 8
            y1 = row * CELL + 8
            x2 = (col + 1) * CELL - 8
            y2 = (row + 1) * CELL - 8

            color = "#101b33"

            if board[row][col] == YELLOW:
                color = "yellow"
            elif board[row][col] == RED:
                color = "red"

            canvas.create_oval(
                x1, y1, x2, y2,
                fill=color,
                outline=color
            )


def play(col):
    global current_player, game_over

    if game_over or game_mode != "Human vs AI" or current_player != YELLOW:
        return

    if col not in get_valid_moves(board):
        return

    drop_piece(board, col, YELLOW)
    draw_board()

    if check_winner(board, YELLOW):
        message.config(text="Yellow Player Wins!", fg="yellow")
        game_over = True
        return

    if check_draw(board):
        message.config(text="It's a Draw!", fg="white")
        game_over = True
        return

    current_player = RED
    message.config(text="AI Thinking...", fg="red")

    window.after(300, ai_turn)


def ai_turn():
    global current_player, game_over

    if game_over:
        return

    if game_mode == "Human vs AI":
        col = mcts_move(board, 1000, RED) if ai_algorithm == "mcts" else get_best_move(board, 6, RED)
    else:
        col = get_best_move(board, 6, YELLOW) if current_player == YELLOW else mcts_move(board, 1000, RED)

    if col is None:
        return

    drop_piece(board, col, current_player)
    draw_board()

    if check_winner(board, current_player):
        winner_name = "Yellow AI" if current_player == YELLOW else "Red AI"
        message.config(
            text=f"{winner_name} Wins!",
            fg="yellow" if current_player == YELLOW else "red"
        )
        game_over = True
        return

    if check_draw(board):
        message.config(text="It's a Draw!", fg="white")
        game_over = True
        return

    if game_mode == "Human vs AI":
        current_player = YELLOW
        message.config(text="Your Turn", fg="yellow")
    else:
        current_player = -current_player
        message.config(text="AI vs AI Running...", fg="cyan")
        window.after(300, ai_turn)


# Click on the board
def click_board(event):
    col = event.x // CELL
    play(col)


# Restart the game
def restart_game():
    global board, current_player, game_over

    board = create_board()
    current_player = YELLOW
    game_over = False

    draw_board()

    if game_mode == "Human vs AI":
        algo_label = "MCTS" if ai_algorithm == "mcts" else "Alpha-Beta"
        message.config(
            text=f"Yellow Player Turn (vs {algo_label})",
            fg="yellow"
        )
    else:
        message.config(text="AI vs AI Running...", fg="cyan")
        window.after(300, ai_turn)


# Connect mouse click to the board
canvas.bind("<Button-1>", click_board)


# Restart button
restart_button = tk.Button(
    window,
    text="RESTART GAME",
    font=("Arial", 12, "bold"),
    bg="#1769aa",
    fg="white",
    command=restart_game,
    padx=20,
    pady=8
)
restart_button.pack(pady=10)


# Start game
draw_board()
window.mainloop()
