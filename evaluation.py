from game import ROWS, COLS, YELLOW, RED, EMPTY


def evaluate_window(window, player):
    """Give a score to a group of four cells."""
    score = 0
    opponent = RED if player == YELLOW else YELLOW

    if window.count(player) == 4:
        score += 100
    elif window.count(player) == 3 and window.count(EMPTY) == 1:
        score += 5
    elif window.count(player) == 2 and window.count(EMPTY) == 2:
        score += 2

    # Reduce the score if the opponent is close to winning.
    if window.count(opponent) == 3 and window.count(EMPTY) == 1:
        score -= 4

    return score


def evaluate_board(board, player):
    """Evaluate the board from the given player's point of view."""
    score = 0

    # Prefer pieces in the center column.
    center_column = [board[row][COLS // 2] for row in range(ROWS)]
    score += center_column.count(player) * 3

    # Horizontal groups of four.
    for row in range(ROWS):
        for col in range(COLS - 3):
            window = board[row][col:col + 4]
            score += evaluate_window(window, player)

    # Vertical groups of four.
    for row in range(ROWS - 3):
        for col in range(COLS):
            window = [board[row + i][col] for i in range(4)]
            score += evaluate_window(window, player)

    # Diagonal groups (bottom-left to top-right).
    for row in range(ROWS - 3):
        for col in range(COLS - 3):
            window = [board[row + i][col + i] for i in range(4)]
            score += evaluate_window(window, player)

    # Diagonal groups (top-left to bottom-right).
    for row in range(ROWS - 3):
        for col in range(COLS - 3):
            window = [board[row + 3 - i][col + i] for i in range(4)]
            score += evaluate_window(window, player)

    return score