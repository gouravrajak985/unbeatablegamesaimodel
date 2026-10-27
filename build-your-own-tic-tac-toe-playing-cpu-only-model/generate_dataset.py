"""
Generate Complete Tic-Tac-Toe Dataset (generate_dataset.py)

This script:
1. Explores the entire game tree of all 4,520 reachable decision states.
2. Uses Minimax to evaluate every legal move from each state.
3. Generates mathematically optimal soft targets with opening balance.
4. Exports the complete dataset to 'tic_tac_toe_dataset.csv'.

Usage:
    python generate_dataset.py
"""

import os
import sys
if hasattr(sys.stdout, 'reconfigure'):
    sys.stdout.reconfigure(encoding='utf-8')
import pandas as pd

SCRIPT_DIR = os.path.dirname(os.path.abspath(__file__))
CSV_OUTPUT_PATH = os.path.join(SCRIPT_DIR, "tic_tac_toe_dataset.csv")

WIN_PATTERNS = [
    [0, 1, 2], [3, 4, 5], [6, 7, 8],  # Rows
    [0, 3, 6], [1, 4, 7], [2, 5, 8],  # Columns
    [0, 4, 8], [2, 4, 6]              # Diagonals
]

def get_winner(board):
    """Check if either player has won the game."""
    for p in WIN_PATTERNS:
        if board[p[0]] != 0 and board[p[0]] == board[p[1]] == board[p[2]]:
            return board[p[0]]
    return None

def minimax(board, is_x, depth=0):
    """
    Minimax search with depth penalty to reward faster wins and delayed losses.
    +100 - depth for X win, -100 + depth for O win, 0 for Draw.
    """
    w = get_winner(board)
    if w == 1:
        return 100 - depth
    if w == -1:
        return -100 + depth
    legal = [i for i, v in enumerate(board) if v == 0]
    if not legal:
        return 0

    if is_x:
        return max(minimax([board[i] if i != m else 1 for i in range(9)], False, depth + 1) for m in legal)
    else:
        return min(minimax([board[i] if i != m else -1 for i in range(9)], True, depth + 1) for m in legal)


def build_full_dataset():
    """Traverse all reachable game states and evaluate optimal moves."""
    print("="*60)
    print("GENERATING TIC-TAC-TOE DATASET VIA GAME TREE EXPLORATION")
    print("="*60)
    print("Exploring all reachable legal decision states...")

    persp_states = {}
    visited = set()

    def explore(board, is_x):
        bt = tuple(board)
        if bt in visited:
            return
        visited.add(bt)

        if get_winner(board) is not None:
            return

        legal = [i for i, v in enumerate(board) if v == 0]
        if not legal:
            return

        # Perspective encoding: Current player = +1, Opponent = -1, Empty = 0
        enc = tuple(board if is_x else [-x for x in board])

        move_scores = {}
        for m in legal:
            nb = list(board)
            nb[m] = 1 if is_x else -1
            s = minimax(nb, not is_x, depth=1)
            # From current player's perspective, higher score is always better
            move_scores[m] = s if is_x else -s

        best_val = max(move_scores.values())
        optimal_moves = [m for m, s in move_scores.items() if s == best_val]
        persp_states[enc] = (move_scores, optimal_moves)

        for m in legal:
            nb = list(board)
            nb[m] = 1 if is_x else -1
            explore(nb, not is_x)

    explore([0] * 9, True)
    print(f"Total reachable decision states found: {len(persp_states)}")

    # Convert to structured dataset rows
    rows = []
    for idx, (enc, (move_scores, opt_moves)) in enumerate(persp_states.items()):
        target = [0.0] * 9

        # On empty board, assign highest probability to Center (4)
        # with secondary probabilities to Corners (0, 2, 6, 8)
        if all(v == 0 for v in enc):
            target[4] = 0.60
            for m in [0, 2, 6, 8]:
                target[m] = 0.40 / 4.0
            primary_move = 4
        else:
            for m in opt_moves:
                target[m] = 1.0 / len(opt_moves)
            primary_move = opt_moves[0]

        # Visual board representation: P = Current Player (+1), O = Opponent (-1), . = Empty (0)
        board_str = "".join("P" if v == 1 else ("O" if v == -1 else ".") for v in enc)
        turn_num = 9 - enc.count(0)

        rows.append({
            'state_id': idx + 1,
            'turn_number': turn_num,
            'board_perspective': board_str,
            'board_encoded': str(list(enc)),
            'legal_moves': str(sorted(list(move_scores.keys()))),
            'optimal_moves': str(opt_moves),
            'primary_target_move': primary_move,
            'minimax_scores': str(move_scores),
            'target_probabilities': str([round(p, 4) for p in target])
        })

    df = pd.DataFrame(rows)
    df.to_csv(CSV_OUTPUT_PATH, index=False)
    print(f"\nSuccessfully generated and saved dataset to:")
    print(f"  --> {CSV_OUTPUT_PATH}")
    print(f"  Total samples: {len(df)}")
    print("\nDataset Preview (First 5 rows):")
    print(df[['state_id', 'turn_number', 'board_perspective', 'optimal_moves', 'primary_target_move']].head())
    print("\n" + "="*60)
    print("READY: Run 'python train_from_csv.py' to train the ONNX model!")
    print("="*60)


if __name__ == "__main__":
    build_full_dataset()
