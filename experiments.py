import csv
import time
from game import YELLOW, RED, create_board, drop_piece, check_winner, check_draw
from minimax import get_best_move as minimax_move
from mcts import get_best_move as mcts_move


def play_ai_game(yellow_agent, red_agent):
   
    board = create_board()
    current_player = YELLOW
    moves_count = 0

    yellow_times = []
    red_times = []

    game_start = time.perf_counter()

    while True:
        move_start = time.perf_counter()
        if current_player == YELLOW:
            col = yellow_agent(board, YELLOW)
            yellow_times.append(time.perf_counter() - move_start)
        else:
            col = red_agent(board, RED)
            red_times.append(time.perf_counter() - move_start)

        if col is None:
            winner = "Draw"
            break

        drop_piece(board, col, current_player)
        moves_count += 1

        if check_winner(board, current_player):
            winner = "Yellow" if current_player == YELLOW else "Red"
            break
        if check_draw(board):
            winner = "Draw"
            break

        current_player = -current_player

    total_time = time.perf_counter() - game_start
    avg_yellow_time = sum(yellow_times) / len(yellow_times) if yellow_times else 0
    avg_red_time = sum(red_times) / len(red_times) if red_times else 0

    return {
        "winner": winner,
        "moves": moves_count,
        "total_time_sec": round(total_time, 4),
        "avg_yellow_move_sec": round(avg_yellow_time, 4),
        "avg_red_move_sec": round(avg_red_time, 4),
    }


def run_all_experiments(games_per_matchup=5):
    results = []

    ab_configs = [
        ("AlphaBeta_k2", lambda b, p: minimax_move(b, 2, p)),
        ("AlphaBeta_k6", lambda b, p: minimax_move(b, 6, p)),
        ("AlphaBeta_k10", lambda b, p: minimax_move(b, 10, p)),
    ]

    mcts_configs = [
        ("MCTS_s100", lambda b, p: mcts_move(b, 100, p)),
        ("MCTS_s1000", lambda b, p: mcts_move(b, 1000, p)),
        ("MCTS_s2000", lambda b, p: mcts_move(b, 2000, p)),
    ]

    
    print("Running Experiment A: Alpha-Beta vs Alpha-Beta...")
    for name_y, agent_y in ab_configs:
        for name_r, agent_r in ab_configs:
            for g in range(1, games_per_matchup + 1):
                res = play_ai_game(agent_y, agent_r)
                results.append(["Exp_A_AB_vs_AB", name_y, name_r, g, *res.values()])
                print(f"  {name_y} vs {name_r} (Game {g}): Winner={res['winner']}, Time={res['total_time_sec']}s")

    
    print("\nRunning Experiment B: MCTS vs MCTS...")
    for name_y, agent_y in mcts_configs:
        for name_r, agent_r in mcts_configs:
            for g in range(1, games_per_matchup + 1):
                res = play_ai_game(agent_y, agent_r)
                results.append(["Exp_B_MCTS_vs_MCTS", name_y, name_r, g, *res.values()])
                print(f"  {name_y} vs {name_r} (Game {g}): Winner={res['winner']}, Time={res['total_time_sec']}s")

   
    print("\nRunning Experiment C: Best Alpha-Beta vs Best MCTS...")
    best_ab = ("AlphaBeta_k6", lambda b, p: minimax_move(b, 6, p))
    best_mcts = ("MCTS_s2000", lambda b, p: mcts_move(b, 2000, p))

    for (name_y, agent_y), (name_r, agent_r) in [(best_ab, best_mcts), (best_mcts, best_ab)]:
        for g in range(1, games_per_matchup + 1):
            res = play_ai_game(agent_y, agent_r)
            results.append(["Exp_C_Best_vs_Best", name_y, name_r, g, *res.values()])
            print(f"  {name_y} vs {name_r} (Game {g}): Winner={res['winner']}, Time={res['total_time_sec']}s")


    with open("results.csv", mode="w", newline="", encoding="utf-8") as file:
        writer = csv.writer(file)
        writer.writerow([
            "Experiment",
            "Yellow_Player",
            "Red_Player",
            "Game_Num",
            "Winner",
            "Total_Moves",
            "Total_Time_Sec",
            "Avg_Yellow_Move_Sec",
            "Avg_Red_Move_Sec",
        ])
        writer.writerows(results)

    print("\nDone! Results saved to results.csv")


if __name__ == "__main__":
    run_all_experiments(games_per_matchup=3)
