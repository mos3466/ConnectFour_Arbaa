"""Web server for the existing game logic. Run: python server.py"""
import json, os, time
from http.server import ThreadingHTTPServer, SimpleHTTPRequestHandler
from functools import partial
from pathlib import Path

from game import ROWS, COLS, YELLOW, RED, create_board, get_valid_moves, drop_piece, check_winner, check_draw
from minimax import get_best_move as alphabeta_move
from mcts import get_best_move as mcts_move

# Same values as experiments.py; level 1 matches the original GUI.
AGENTS = {"ab": (alphabeta_move, (2, 6, 10)), "mcts": (mcts_move, (100, 1000, 2000))}

def winning_cells(board, player):
    cells = set()
    for r in range(ROWS):
        for c in range(COLS):
            for dr, dc in ((0, 1), (1, 0), (1, 1), (-1, 1)):
                line = [(r + dr * i, c + dc * i) for i in range(4)]
                if all(0 <= y < ROWS and 0 <= x < COLS and board[y][x] == player for y, x in line):
                    cells.update(line)
    return sorted(cells)

def replay(moves):
    board, player, winner = create_board(), YELLOW, 0
    for col in moves:
        if winner or type(col) is not int or col not in get_valid_moves(board):
            raise ValueError("illegal move")
        drop_piece(board, col, player)
        if check_winner(board, player):
            winner = player
        player = -player
    return board, player, winner

def state(moves):
    board, player, winner = replay(moves)
    return {"moves": moves, "board": board, "turn": player, "winner": winner,
            "draw": not winner and check_draw(board),
            "line": winning_cells(board, winner) if winner else []}

class Handler(SimpleHTTPRequestHandler):
    def do_POST(self):
        try:
            data = json.loads(self.rfile.read(int(self.headers["Content-Length"])))
            moves = list(data["moves"])
            extra = {}
            if self.path == "/api/ai":
                board, player, winner = replay(moves)
                if winner or check_draw(board):
                    raise ValueError("game over")
                agent, levels = AGENTS[data["algo"]]
                level = data["level"]
                if level not in (0, 1, 2):
                    raise ValueError("bad level")
                start = time.perf_counter()
                col = agent(board, levels[level], player)
                extra = {"ms": round((time.perf_counter() - start) * 1000), "col": col}
                moves.append(col)
            elif self.path != "/api/state":
                return self.send_error(404)
            body, code = {**state(moves), **extra}, 200
        except (ValueError, KeyError, TypeError) as error:
            body, code = {"error": str(error)}, 400
        raw = json.dumps(body).encode()
        self.send_response(code)
        self.send_header("Content-Type", "application/json")
        self.send_header("Content-Length", str(len(raw)))
        self.end_headers()
        self.wfile.write(raw)

if __name__ == "__main__":
    web = Path(__file__).parent / "web"
    print("Open http://localhost:8000")
    ThreadingHTTPServer(("0.0.0.0", int(os.environ.get("PORT", 8000))), partial(Handler, directory=str(web))).serve_forever()
