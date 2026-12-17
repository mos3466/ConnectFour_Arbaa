

# Board settings
ROWS = 6
COLS = 7

# Players
EMPTY = 0
YELLOW = 1
RED = -1


def create_board():
    board = []

    for row in range(ROWS):
        board.append([EMPTY] * COLS)

    return board
def get_valid_moves(board):
    valid_moves = []

    for col in range(COLS):
        if board[0][col] == EMPTY:
            valid_moves.append(col)

    return valid_moves


def drop_piece(board, col, player):
    for row in range(ROWS - 1, -1, -1):
        if board[row][col] == EMPTY:
            board[row][col] = player
            return row

    return None
def check_winner(board, player):

    # Check horizontal
    for row in range(ROWS):
        for col in range(COLS - 3):
            if (board[row][col] == player and
                board[row][col + 1] == player and
                board[row][col + 2] == player and
                board[row][col + 3] == player):
                return True

    # Check vertical
    for row in range(ROWS - 3):
        for col in range(COLS):
            if (board[row][col] == player and
                board[row + 1][col] == player and
                board[row + 2][col] == player and
                board[row + 3][col] == player):
                return True

        # Check diagonal (bottom-left to top-right)
    for row in range(ROWS - 3):
        for col in range(COLS - 3):
            if (board[row][col] == player and
                board[row + 1][col + 1] == player and
                board[row + 2][col + 2] == player and
                board[row + 3][col + 3] == player):
                return True

    # Check diagonal (top-left to bottom-right)
    for row in range(3, ROWS):
        for col in range(COLS - 3):
            if (board[row][col] == player and
                board[row - 1][col + 1] == player and
                board[row - 2][col + 2] == player and
                board[row - 3][col + 3] == player):
                return True     

    return False
def check_draw(board):

    for col in range(COLS):
        if board[0][col] == EMPTY:
            return False

    return True