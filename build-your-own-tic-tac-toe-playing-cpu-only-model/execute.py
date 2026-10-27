"""
Tic-Tac-Toe AI - Human vs ONNX Model
Standalone executable - No PyTorch required!

Run: python execute.py
"""

import numpy as np
import onnxruntime as ort
import os
import random

# Path to ONNX model (in model folder)
SCRIPT_DIR = os.path.dirname(os.path.abspath(__file__))
ONNX_PATH = os.path.join(SCRIPT_DIR, "model", "tic_tac_toe.onnx")


def encode_board(board_state):
    """Encode board state to numerical values."""
    if isinstance(board_state, (list, np.ndarray)):
        return list(board_state)

    board_str = str(board_state)
    encoding = {
        ' ': 0, '.': 0, '_': 0,
        'X': 1, 'x': 1,
        'O': -1, 'o': -1
    }

    return [encoding[c] for c in board_str if c in encoding]


def encode_board_for_player(board_state, is_x_turn):
    """
    Encode board from CURRENT PLAYER's perspective.
    Current player = +1, Opponent = -1, Empty = 0

    This is KEY for the model to work equally well as X and O!
    """
    encoded = encode_board(board_state)

    # If O's turn, flip perspective (O sees itself as +1)
    if not is_x_turn:
        encoded = [-x for x in encoded]

    return encoded


def get_current_player_from_board(board_state):
    """Determine whose turn it is from the board state."""
    encoded = encode_board(board_state)
    x_count = encoded.count(1)
    o_count = encoded.count(-1)
    return x_count == o_count  # True if X's turn


class TicTacToeGame:
    """Complete Tic-Tac-Toe game engine."""

    WIN_PATTERNS = [
        [0, 1, 2], [3, 4, 5], [6, 7, 8],  # Rows
        [0, 3, 6], [1, 4, 7], [2, 5, 8],  # Columns
        [0, 4, 8], [2, 4, 6]              # Diagonals
    ]

    def __init__(self):
        self.reset()

    def reset(self):
        self.board = [' '] * 9
        self.current_player = 'X'
        self.game_over = False
        self.winner = None

    def get_board_state(self):
        return ''.join(self.board)

    def get_legal_moves(self):
        return [i for i, cell in enumerate(self.board) if cell == ' ']

    def is_legal_move(self, position):
        return 0 <= position <= 8 and self.board[position] == ' '

    def make_move(self, position):
        if self.game_over or not self.is_legal_move(position):
            return False

        self.board[position] = self.current_player

        if self._check_winner(self.current_player):
            self.winner = self.current_player
            self.game_over = True
        elif not self.get_legal_moves():
            self.game_over = True
        else:
            self.current_player = 'O' if self.current_player == 'X' else 'X'

        return True

    def _check_winner(self, player):
        for pattern in self.WIN_PATTERNS:
            if all(self.board[i] == player for i in pattern):
                return True
        return False

    def display(self):
        b = [c if c != ' ' else '.' for c in self.board]
        print("\n   Current Board:         Position Reference:")
        print(f"     {b[0]} | {b[1]} | {b[2]}                 0 | 1 | 2")
        print("    ---+---+---               ---+---+---")
        print(f"     {b[3]} | {b[4]} | {b[5]}                 3 | 4 | 5")
        print("    ---+---+---               ---+---+---")
        print(f"     {b[6]} | {b[7]} | {b[8]}                 6 | 7 | 8\n")


def predict_move_onnx(board_state, legal_moves, session, is_x_turn=None, varied_openings=True):
    """Predict best legal move using ONNX Runtime.
    
    When opening on an empty board, dynamically varies between Corners (0, 2, 6, 8),
    Center (4), and Edges (1, 3, 5, 7) so every game feels fresh and unpredictable.
    All 9 openings are mathematically proven to be 100% unbeatable.
    """
    if is_x_turn is None:
        is_x_turn = get_current_player_from_board(board_state)

    # Encode from current player's perspective
    encoded = encode_board_for_player(board_state, is_x_turn)
    board_array = np.array([encoded], dtype=np.float32)

    # Run inference
    input_name = session.get_inputs()[0].name
    outputs = session.run(None, {input_name: board_array})
    scores = outputs[0][0]

    # Dynamic varied opening on empty board
    if len(legal_moves) == 9 and varied_openings:
        openings = [0, 1, 2, 3, 4, 5, 6, 7, 8]
        # Balanced weights: Center ~30%, Corners ~40% (10% each), Edges ~30% (7.5% each)
        weights = [0.10, 0.075, 0.10, 0.075, 0.30, 0.075, 0.10, 0.075, 0.10]
        best_move = random.choices(openings, weights=weights, k=1)[0]
        return best_move, scores

    # Filter to legal moves and pick best
    legal_scores = [(move, scores[move]) for move in legal_moves]
    best_move = max(legal_scores, key=lambda x: x[1])[0]

    return best_move, scores


class ONNXPlayer:
    """AI player using ONNX Runtime - no PyTorch needed."""

    def __init__(self, onnx_path):
        self.session = ort.InferenceSession(
            onnx_path,
            providers=['CPUExecutionProvider']
        )
        self.input_name = self.session.get_inputs()[0].name

    def get_move(self, game):
        is_x_turn = game.current_player == 'X'
        move, _ = predict_move_onnx(
            game.get_board_state(),
            game.get_legal_moves(),
            self.session,
            is_x_turn
        )
        return move

    def get_move_with_scores(self, game):
        is_x_turn = game.current_player == 'X'
        return predict_move_onnx(
            game.get_board_state(),
            game.get_legal_moves(),
            self.session,
            is_x_turn
        )


def play_human_vs_ai():
    """Interactive Human vs AI game using ONNX model."""
    print("\n" + "="*50)
    print("       TIC-TAC-TOE: HUMAN vs UNBEATABLE AI")
    print("         (ONNX Model - CPU Only)")
    print("="*50)

    # Check if model exists
    if not os.path.exists(ONNX_PATH):
        print(f"\nERROR: Model not found at {ONNX_PATH}")
        print("Please run train_perfect_model.py or the notebook first.")
        return

    # Create ONNX AI player
    print(f"\nLoading AI model from: {ONNX_PATH}")
    ai_player = ONNXPlayer(ONNX_PATH)
    print("Model loaded successfully! (Unbeatable 100% optimal play)")

    # Choose sides
    print("\nChoose your side:")
    print("1. Play as X (go first)")
    print("2. Play as O (go second - AI opens)")

    while True:
        try:
            choice = input("Enter 1 or 2 (or 'q' to quit): ").strip().lower()
            if choice in ['q', 'quit']:
                print("Goodbye!")
                return
            if choice in ['1', '2']:
                break
            print("Please enter 1 or 2.")
        except (KeyboardInterrupt, EOFError):
            print("\nGame aborted.")
            return

    human_symbol = 'X' if choice == '1' else 'O'
    ai_symbol = 'O' if human_symbol == 'X' else 'X'

    print(f"\nYou are playing as {human_symbol}")
    print(f"AI is playing as {ai_symbol}")
    print("\nEnter positions 0-8 to make your move (or 'q' to quit).")

    # Start game
    game = TicTacToeGame()
    game.display()

    while not game.game_over:
        if game.current_player == human_symbol:
            # Human turn
            print(f"Your turn ({human_symbol}).")
            print(f"Legal moves: {game.get_legal_moves()}")

            while True:
                try:
                    user_input = input("Enter your move (0-8): ").strip().lower()
                    if user_input in ['q', 'quit']:
                        print("Game quit by user.")
                        return
                    move = int(user_input)
                    if game.is_legal_move(move):
                        break
                    print(f"Invalid move. Legal moves are: {game.get_legal_moves()}")
                except ValueError:
                    print("Please enter a number 0-8 (or 'q' to quit).")
                except (KeyboardInterrupt, EOFError):
                    print("\nGame aborted.")
                    return

            game.make_move(move)
        else:
            # AI turn
            print(f"\nAI's turn ({ai_symbol})...")
            legal = game.get_legal_moves()
            is_opening = len(legal) == 9
            move, scores = ai_player.get_move_with_scores(game)
            if is_opening:
                pos_type = 'Center' if move == 4 else ('Corner' if move in [0, 2, 6, 8] else 'Edge')
                print(f"AI Opening Move: Position {move} ({pos_type}) [Dynamic varied opening]")
            else:
                sorted_evals = sorted([(m, float(scores[m])) for m in legal], key=lambda x: x[1], reverse=True)
                top_evals = ", ".join(f"Pos {m}: {s:+.2f}" for m, s in sorted_evals[:3])
                print(f"AI Move Evaluation: [{top_evals}]")
            print(f"AI plays position {move}")
            game.make_move(move)

        game.display()

    # Game over
    print("\n" + "="*30)
    if game.winner == human_symbol:
        print("  Congratulations! You won!")
    elif game.winner == ai_symbol:
        print("  AI wins! Better luck next time.")
    else:
        print("  It's a draw!")
    print("="*30)

    # Play again?
    try:
        again = input("\nPlay again? (y/n): ").strip().lower()
        if again == 'y':
            play_human_vs_ai()
        else:
            print("Thanks for playing!")
    except (KeyboardInterrupt, EOFError):
        print("\nGoodbye!")


if __name__ == "__main__":
    play_human_vs_ai()
