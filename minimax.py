import math

from game import (
    YELLOW, RED,
    get_valid_moves, drop_piece,
    check_winner, check_draw
)
from evaluation import evaluate_board


def minimax(board, depth, alpha, beta, current_player, root_player):
    """
    Return (best_column, score).
    Scores are always measured from the root player's point of view.
    """
    valid_moves = get_valid_moves(board)

    # Check whether the previous move has already won.
    opponent = RED if current_player == YELLOW else YELLOW
    if check_winner(board, opponent):
        if opponent == root_player:
            return None, 100000 + depth    # a faster win is better
        return None, -100000 - depth       # a slower loss is better

    if check_draw(board):
        return None, 0                     # draw

    if depth == 0:
        return None, evaluate_board(board, root_player)

    maximizing = (current_player == root_player)
    best_col = valid_moves[0]

    # Try center columns first. This often helps alpha-beta pruning.
    center = 3
    valid_moves = sorted(valid_moves, key=lambda col: abs(col - center))

    if maximizing:
        best_score = -math.inf

        for col in valid_moves:
            temp_board = [row[:] for row in board]
            drop_piece(temp_board, col, current_player)

            if check_winner(temp_board, current_player):
                score = 100000 + depth - 1
            else:
                next_player = RED if current_player == YELLOW else YELLOW
                _, score = minimax(
                    temp_board, depth - 1, alpha, beta,
                    next_player, root_player
                )

            if score > best_score:
                best_score = score
                best_col = col

            alpha = max(alpha, best_score)
            if alpha >= beta:
                break

        return best_col, best_score

    else:
        best_score = math.inf

        for col in valid_moves:
            temp_board = [row[:] for row in board]
            drop_piece(temp_board, col, current_player)

            if check_winner(temp_board, current_player):
                score = -100000 - (depth - 1)
            else:
                next_player = RED if current_player == YELLOW else YELLOW
                _, score = minimax(
                    temp_board, depth - 1, alpha, beta,
                    next_player, root_player
                )

            if score < best_score:
                best_score = score
                best_col = col

            beta = min(beta, best_score)
            if alpha >= beta:
                break

        return best_col, best_score


def get_best_move(board, depth, player):
    """Find the best column for YELLOW or RED."""
    valid_moves = get_valid_moves(board)

    if not valid_moves:
        return None

    # If the game is already over, there is no move to make.
    if check_winner(board, YELLOW) or check_winner(board, RED):
        return None

    best_col, _ = minimax(
        board,
        depth,
        -math.inf,
        math.inf,
        player,
        player
    )
    return best_col
