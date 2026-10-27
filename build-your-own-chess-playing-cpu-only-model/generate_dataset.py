#!/usr/bin/env python3
"""
generate_dataset.py - Generate Chess Training Dataset from Stockfish 19

This script generates high-quality chess position evaluations using Stockfish 19,
the strongest chess engine in history (3600+ Elo). The dataset is used to train
our dual-head neural network that can instantly evaluate positions and suggest moves.

Dataset Format (chess_dataset.csv):
- fen: The board position in FEN notation
- evaluation: Stockfish's evaluation in centipawns (capped at +/-1500)
- best_move: The best move in UCI format (e.g., "e2e4")
- move_from: Source square index (0-63)
- move_to: Destination square index (0-63)
"""

import chess
import chess.engine
import pandas as pd
import random
import os
from tqdm import tqdm
from typing import List, Tuple, Optional
import argparse


def square_to_index(square: chess.Square) -> int:
    """Convert chess square to 0-63 index."""
    return square


def get_stockfish_path() -> str:
    """Find Stockfish executable path."""
    import shutil

    stockfish_path = shutil.which("stockfish")
    if stockfish_path:
        return stockfish_path

    common_paths = [
        "/usr/local/bin/stockfish",
        "/usr/bin/stockfish",
        "/opt/homebrew/bin/stockfish",
        "stockfish",
        "./stockfish",
        "stockfish.exe",
    ]

    for path in common_paths:
        if os.path.exists(path):
            return path

    raise FileNotFoundError(
        "Stockfish not found! Please install it:\n"
        "  macOS: brew install stockfish\n"
        "  Ubuntu: sudo apt install stockfish\n"
        "  Windows: Download from https://stockfishchess.org/download/"
    )


def generate_random_positions(num_positions: int, max_moves: int = 80) -> List[str]:
    """Generate diverse random chess positions by playing random games."""
    positions = set()
    positions.add(chess.STARTING_FEN)

    pbar = tqdm(total=num_positions, desc="Generating random positions")

    while len(positions) < num_positions:
        board = chess.Board()
        num_moves = random.randint(1, max_moves)

        for _ in range(num_moves):
            legal_moves = list(board.legal_moves)
            if not legal_moves or board.is_game_over():
                break

            if random.random() < 0.7:
                move = random.choice(legal_moves)
            else:
                captures = [m for m in legal_moves if board.is_capture(m)]
                checks = [m for m in legal_moves if board.gives_check(m)]
                interesting = captures + checks
                move = random.choice(interesting) if interesting else random.choice(legal_moves)

            board.push(move)

            if not board.is_game_over() and board.fen() not in positions:
                positions.add(board.fen())
                pbar.update(1)

                if len(positions) >= num_positions:
                    break

    pbar.close()
    return list(positions)[:num_positions]


def evaluate_position(
    engine: chess.engine.SimpleEngine,
    board: chess.Board,
    time_limit: float = 0.1
) -> Tuple[Optional[int], Optional[chess.Move]]:
    """Get Stockfish evaluation and best move for a position."""
    try:
        result = engine.analyse(board, chess.engine.Limit(time=time_limit))

        score = result["score"].white()
        if score.is_mate():
            mate_in = score.mate()
            eval_cp = 10000 if mate_in > 0 else -10000
        else:
            eval_cp = score.score()
            eval_cp = max(-1500, min(1500, eval_cp))

        best_move = result.get("pv", [None])[0]

        return eval_cp, best_move

    except Exception as e:
        print(f"Error evaluating position: {e}")
        return None, None


def generate_dataset(
    num_positions: int = 50000,
    output_file: str = "chess_dataset.csv",
    stockfish_time: float = 0.1
) -> pd.DataFrame:
    """Generate the complete chess dataset."""

    print("=" * 60)
    print("  CHESS DATASET GENERATOR - Powered by Stockfish 19")
    print("=" * 60)

    stockfish_path = get_stockfish_path()
    print(f"Stockfish found at: {stockfish_path}")

    print(f"\nGenerating {num_positions:,} unique positions...")
    positions = generate_random_positions(num_positions)

    print(f"\nEvaluating positions with Stockfish (time per position: {stockfish_time}s)...")

    data = []
    engine = chess.engine.SimpleEngine.popen_uci(stockfish_path)

    engine.configure({"Threads": os.cpu_count() or 4, "Hash": 256})

    try:
        for fen in tqdm(positions, desc="Evaluating positions"):
            board = chess.Board(fen)

            if board.is_game_over():
                continue

            eval_cp, best_move = evaluate_position(engine, board, stockfish_time)

            if eval_cp is not None and best_move is not None:
                eval_normalized = eval_cp / 1500.0
                eval_normalized = max(-1.0, min(1.0, eval_normalized))

                data.append({
                    "fen": fen,
                    "evaluation": eval_normalized,
                    "evaluation_cp": eval_cp,
                    "best_move": best_move.uci(),
                    "move_from": square_to_index(best_move.from_square),
                    "move_to": square_to_index(best_move.to_square),
                    "turn": "white" if board.turn == chess.WHITE else "black"
                })

    finally:
        engine.quit()

    df = pd.DataFrame(data)

    df.to_csv(output_file, index=False)

    print("\n" + "=" * 60)
    print("  DATASET GENERATION COMPLETE!")
    print("=" * 60)
    print(f"  Total positions: {len(df):,}")
    print(f"  Output file: {output_file}")
    print(f"  File size: {os.path.getsize(output_file) / 1024 / 1024:.2f} MB")
    print("=" * 60)

    return df


def main():
    parser = argparse.ArgumentParser(
        description="Generate chess training dataset from Stockfish 19"
    )
    parser.add_argument(
        "--num-positions", "-n",
        type=int,
        default=50000,
        help="Number of positions to generate (default: 50000)"
    )
    parser.add_argument(
        "--output", "-o",
        type=str,
        default="chess_dataset.csv",
        help="Output CSV file (default: chess_dataset.csv)"
    )
    parser.add_argument(
        "--time", "-t",
        type=float,
        default=0.1,
        help="Stockfish analysis time per position in seconds (default: 0.1)"
    )

    args = parser.parse_args()

    generate_dataset(
        num_positions=args.num_positions,
        output_file=args.output,
        stockfish_time=args.time
    )


if __name__ == "__main__":
    main()
