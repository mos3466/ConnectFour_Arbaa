import math
import random
from game import YELLOW, RED, get_valid_moves, drop_piece, check_winner, check_draw


class MCTSNode:
    def __init__(self, board, player_just_moved, parent=None, move=None):
        self.board = board
        self.player_just_moved = player_just_moved  
        self.parent = parent
        self.move = move  
        self.children = []
        self.wins = 0.0
        self.visits = 0
       
        self.untried_moves = get_valid_moves(board)

    def is_terminal(self):
        return (
            check_winner(self.board, YELLOW)
            or check_winner(self.board, RED)
            or check_draw(self.board)
        )

    def is_fully_expanded(self):
        return len(self.untried_moves) == 0

    def best_child(self, c_param=1.414):
        
        best_score = -float("inf")
        best_nodes = []

        for child in self.children:
            exploit = child.wins / child.visits
            explore = c_param * math.sqrt(math.log(self.visits) / child.visits)
            score = exploit + explore

            if score > best_score:
                best_score = score
                best_nodes = [child]
            elif score == best_score:
                best_nodes.append(child)

        return random.choice(best_nodes)


def clone_board(board):
    return [row[:] for row in board]


def simulate_random_playout(board, next_player):
  
    temp_board = clone_board(board)
    current_player = next_player

    while True:
        if check_winner(temp_board, YELLOW):
            return YELLOW
        if check_winner(temp_board, RED):
            return RED
        if check_draw(temp_board):
            return 0 

        valid_moves = get_valid_moves(temp_board)
        move = random.choice(valid_moves)
        drop_piece(temp_board, move, current_player)
        current_player = -current_player


def get_best_move(board, simulations, player):

    valid_moves = get_valid_moves(board)
    if not valid_moves:
        return None
    if check_winner(board, YELLOW) or check_winner(board, RED):
        return None

    
    root = MCTSNode(clone_board(board), player_just_moved=-player)

    for _ in range(simulations):
        node = root

        
        while not node.is_terminal() and node.is_fully_expanded():
            node = node.best_child()

       
        if not node.is_terminal() and not node.is_fully_expanded():
            move = random.choice(node.untried_moves)
            node.untried_moves.remove(move)

            next_board = clone_board(node.board)
            next_player = -node.player_just_moved
            drop_piece(next_board, move, next_player)

            child_node = MCTSNode(
                next_board,
                player_just_moved=next_player,
                parent=node,
                move=move,
            )
            node.children.append(child_node)
            node = child_node

       
        winner = simulate_random_playout(node.board, -node.player_just_moved)

        
        while node is not None:
            node.visits += 1
            if winner == node.player_just_moved:
                node.wins += 1.0
            elif winner == 0: 
                node.wins += 0.5
            node = node.parent

  
    if not root.children:
        return random.choice(valid_moves)

    best_move_node = max(root.children, key=lambda c: c.visits)
    return best_move_node.move
