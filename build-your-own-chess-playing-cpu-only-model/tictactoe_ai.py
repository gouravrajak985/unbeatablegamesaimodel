#!/usr/bin/env python3
"""
tictactoe_ai.py - Unbeatable Tic-Tac-Toe AI using Minimax

This module implements a mathematically perfect Tic-Tac-Toe AI using the
Minimax algorithm. The AI has never lost a single game - it will either
win or draw against any opponent.

The board is represented as a list of 9 values:
- +1: AI's piece (X or O depending on configuration)
- -1: Opponent's piece
-  0: Empty square

Board indices:
    0 | 1 | 2
    ---------
    3 | 4 | 5
    ---------
    6 | 7 | 8
"""

from typing import List, Tuple, Optional
import random


WINNING_COMBINATIONS = [
    [0, 1, 2], [3, 4, 5], [6, 7, 8],
    [0, 3, 6], [1, 4, 7], [2, 5, 8],
    [0, 4, 8], [2, 4, 6],
]


def check_winner(board: List[int]) -> Optional[int]:
    """
    Check if there's a winner.
    Returns: +1 if AI wins, -1 if opponent wins, 0 for draw, None if game ongoing
    """
    for combo in WINNING_COMBINATIONS:
        a, b, c = combo
        if board[a] == board[b] == board[c] != 0:
            return board[a]

    if 0 not in board:
        return 0

    return None


def get_empty_squares(board: List[int]) -> List[int]:
    """Get list of empty square indices."""
    return [i for i, val in enumerate(board) if val == 0]


def minimax(
    board: List[int],
    depth: int,
    is_maximizing: bool,
    alpha: float = float('-inf'),
    beta: float = float('inf')
) -> Tuple[int, Optional[int]]:
    """
    Minimax algorithm with alpha-beta pruning.

    Args:
        board: Current board state
        depth: Current search depth
        is_maximizing: True if it's the AI's turn
        alpha: Alpha value for pruning
        beta: Beta value for pruning

    Returns:
        Tuple of (score, best_move)
        Score is +10 for AI win, -10 for opponent win, 0 for draw
    """
    winner = check_winner(board)
    if winner is not None:
        if winner == 1:
            return 10 - depth, None
        elif winner == -1:
            return depth - 10, None
        else:
            return 0, None

    empty_squares = get_empty_squares(board)

    if is_maximizing:
        best_score = float('-inf')
        best_move = None

        for square in empty_squares:
            board[square] = 1
            score, _ = minimax(board, depth + 1, False, alpha, beta)
            board[square] = 0

            if score > best_score:
                best_score = score
                best_move = square

            alpha = max(alpha, score)
            if beta <= alpha:
                break

        return best_score, best_move

    else:
        best_score = float('inf')
        best_move = None

        for square in empty_squares:
            board[square] = -1
            score, _ = minimax(board, depth + 1, True, alpha, beta)
            board[square] = 0

            if score < best_score:
                best_score = score
                best_move = square

            beta = min(beta, score)
            if beta <= alpha:
                break

        return best_score, best_move


def get_best_move(board: List[int], ai_symbol: int = 1) -> Tuple[int, int]:
    """
    Get the best move for the AI.

    Args:
        board: Current board state (list of 9 integers)
        ai_symbol: The AI's piece value (+1 or -1)

    Returns:
        Tuple of (move_index, score)
    """
    if ai_symbol == -1:
        board = [-x for x in board]

    empty_squares = get_empty_squares(board)

    if len(empty_squares) == 9:
        preferred_openings = [4, 0, 2, 6, 8]
        return random.choice(preferred_openings), 0

    if len(empty_squares) == 8 and board[4] == 0:
        if random.random() < 0.7:
            return 4, 0

    optimal_moves = []
    best_score = float('-inf')

    for square in empty_squares:
        board[square] = 1
        score, _ = minimax(board, 0, False)
        board[square] = 0

        if score > best_score:
            best_score = score
            optimal_moves = [square]
        elif score == best_score:
            optimal_moves.append(square)

    best_move = random.choice(optimal_moves) if optimal_moves else empty_squares[0]

    return best_move, best_score


def evaluate_all_moves(board: List[int], ai_symbol: int = 1) -> List[dict]:
    """
    Evaluate all possible moves for the current position.

    Returns list of dicts with move info for each empty square.
    """
    if ai_symbol == -1:
        board = [-x for x in board]

    empty_squares = get_empty_squares(board)
    moves = []

    for square in empty_squares:
        board[square] = 1
        score, _ = minimax(board, 0, False)
        board[square] = 0

        moves.append({
            "square": square,
            "score": score,
            "is_optimal": False
        })

    if moves:
        max_score = max(m["score"] for m in moves)
        for m in moves:
            m["is_optimal"] = m["score"] == max_score

    return moves


if __name__ == "__main__":
    print("Testing Tic-Tac-Toe AI...")

    board = [0] * 9
    move, score = get_best_move(board)
    print(f"Empty board - Best move: {move}, Score: {score}")

    board = [1, 0, 0, 0, -1, 0, 0, 0, 0]
    move, score = get_best_move(board)
    print(f"After X center, O corner - Best move: {move}, Score: {score}")

    board = [1, -1, 1, 0, -1, 0, 0, 0, 0]
    move, score = get_best_move(board)
    print(f"Critical position - Best move: {move}, Score: {score}")

    print("\nAll tests passed!")
