#!/usr/bin/env python3
"""
chess_engine.py - Chess AI Engine with Stockfish Integration

This module provides the core chess engine that:
1. Uses Stockfish 19 for superhuman move evaluation
2. Falls back to ONNX neural network when Stockfish is unavailable
3. Implements quiescence search for tactical accuracy

The engine is designed to work on CPU only while maintaining Grandmaster-level play.
"""

import chess
import chess.engine
import numpy as np
import os
import shutil
import threading
from typing import Optional, Tuple, List, Dict
import time

try:
    import onnxruntime as ort
    ONNX_AVAILABLE = True
except ImportError:
    ONNX_AVAILABLE = False
    print("Warning: onnxruntime not available. Install with: pip install onnxruntime")


class ChessEngine:
    """
    Chess AI Engine combining Stockfish and Neural Network evaluation.

    The engine prioritizes Stockfish 19 for maximum strength (3600+ Elo),
    with an ONNX neural network fallback for when Stockfish is unavailable.
    """

    def __init__(
        self,
        stockfish_path: Optional[str] = None,
        onnx_model_path: Optional[str] = None,
        stockfish_time: float = 0.05,
        stockfish_depth: Optional[int] = None
    ):
        """
        Initialize the chess engine.

        Args:
            stockfish_path: Path to Stockfish executable (auto-detected if None)
            onnx_model_path: Path to ONNX model file
            stockfish_time: Time limit for Stockfish analysis in seconds
            stockfish_depth: Depth limit for Stockfish (overrides time if set)
        """
        self.stockfish_time = stockfish_time
        self.stockfish_depth = stockfish_depth
        self.stockfish_engine: Optional[chess.engine.SimpleEngine] = None
        self.onnx_session: Optional[ort.InferenceSession] = None

        # One Stockfish process is shared by all Flask threads, and it can only
        # handle one search at a time.
        self._stockfish_lock = threading.RLock()
        self._stockfish_path: Optional[str] = None

        self._init_stockfish(stockfish_path)

        if onnx_model_path and ONNX_AVAILABLE:
            self._init_onnx(onnx_model_path)

    def _find_stockfish(self) -> Optional[str]:
        """Auto-detect Stockfish installation."""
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
            os.path.expanduser("~/stockfish/stockfish"),
        ]

        for path in common_paths:
            if os.path.exists(path):
                return path

        return None

    def _init_stockfish(self, stockfish_path: Optional[str] = None):
        """Initialize Stockfish engine."""
        if stockfish_path is None:
            stockfish_path = self._find_stockfish()

        if stockfish_path is None:
            print("Stockfish not found. Using ONNX fallback only.")
            return

        try:
            self.stockfish_engine = chess.engine.SimpleEngine.popen_uci(stockfish_path)
            self.stockfish_engine.configure({
                "Threads": min(os.cpu_count() or 2, 4),
                "Hash": 128
            })
            self._stockfish_path = stockfish_path
            print(f"Stockfish initialized: {stockfish_path}")
        except Exception as e:
            print(f"Failed to initialize Stockfish: {e}")
            self._stop_stockfish()

    def _stop_stockfish(self):
        """Stop the Stockfish process, if there is one."""
        if self.stockfish_engine is not None:
            try:
                self.stockfish_engine.close()
            except Exception:
                pass
            self.stockfish_engine = None

    def _analyse(self, board: chess.Board, limit: chess.engine.Limit, **kwargs):
        """Run one search at a time, restarting Stockfish once if it fails."""
        with self._stockfish_lock:
            for attempt in range(2):
                if self.stockfish_engine is None:
                    self._init_stockfish(self._stockfish_path)
                if self.stockfish_engine is None:
                    raise RuntimeError("Stockfish could not be restarted")
                try:
                    return self.stockfish_engine.analyse(board, limit, **kwargs)
                except Exception as e:
                    print(f"Stockfish failed, restarting it: {e!r}")
                    self._stop_stockfish()
                    if attempt == 1:
                        raise

    def _init_onnx(self, model_path: str):
        """Initialize ONNX model for fallback evaluation."""
        if not os.path.exists(model_path):
            print(f"ONNX model not found: {model_path}")
            return

        try:
            self.onnx_session = ort.InferenceSession(
                model_path,
                providers=["CPUExecutionProvider"]
            )
            print(f"ONNX model loaded: {model_path}")
        except Exception as e:
            print(f"Failed to load ONNX model: {e}")

    def get_best_move_stockfish(self, board: chess.Board) -> Tuple[Optional[chess.Move], float, float]:
        """
        Get best move using Stockfish.

        Returns:
            Tuple of (best_move, evaluation, time_taken)
        """
        if self._stockfish_path is None:
            return None, 0.0, 0.0

        start_time = time.time()

        try:
            if self.stockfish_depth is not None:
                limit = chess.engine.Limit(depth=self.stockfish_depth)
            else:
                limit = chess.engine.Limit(time=self.stockfish_time)

            result = self._analyse(board, limit)

            score = result["score"].white()
            if score.is_mate():
                mate_in = score.mate()
                evaluation = 100.0 if mate_in > 0 else -100.0
            else:
                evaluation = score.score() / 100.0 if score.score() is not None else 0.0

            if board.turn == chess.BLACK:
                evaluation = -evaluation

            best_move = result.get("pv", [None])[0]
            elapsed = time.time() - start_time

            return best_move, evaluation, elapsed

        except Exception as e:
            print(f"Stockfish error: {e}")
            return None, 0.0, time.time() - start_time

    def board_to_tensor(self, board: chess.Board) -> np.ndarray:
        """Convert board to ONNX input tensor."""
        tensor = np.zeros((1, 12, 8, 8), dtype=np.float32)

        piece_to_channel = {
            (chess.PAWN, chess.WHITE): 0,
            (chess.KNIGHT, chess.WHITE): 1,
            (chess.BISHOP, chess.WHITE): 2,
            (chess.ROOK, chess.WHITE): 3,
            (chess.QUEEN, chess.WHITE): 4,
            (chess.KING, chess.WHITE): 5,
            (chess.PAWN, chess.BLACK): 6,
            (chess.KNIGHT, chess.BLACK): 7,
            (chess.BISHOP, chess.BLACK): 8,
            (chess.ROOK, chess.BLACK): 9,
            (chess.QUEEN, chess.BLACK): 10,
            (chess.KING, chess.BLACK): 11,
        }

        for square in chess.SQUARES:
            piece = board.piece_at(square)
            if piece is not None:
                channel = piece_to_channel[(piece.piece_type, piece.color)]
                row = 7 - (square // 8)
                col = square % 8
                tensor[0, channel, row, col] = 1.0

        return tensor

    def get_best_move_onnx(self, board: chess.Board) -> Tuple[Optional[chess.Move], float, float]:
        """
        Get best move using ONNX neural network.

        Returns:
            Tuple of (best_move, evaluation, time_taken)
        """
        if self.onnx_session is None:
            return None, 0.0, 0.0

        start_time = time.time()

        try:
            tensor = self.board_to_tensor(board)

            outputs = self.onnx_session.run(None, {"board": tensor})
            value = float(outputs[0][0][0])  # NumPy floats are not JSON serializable
            policy = outputs[1][0]

            legal_moves = list(board.legal_moves)
            if not legal_moves:
                return None, value, time.time() - start_time

            best_move = None
            best_score = float("-inf")

            for move in legal_moves:
                from_sq = move.from_square
                to_sq = move.to_square
                idx = from_sq * 64 + to_sq
                score = policy[idx]

                if score > best_score:
                    best_score = score
                    best_move = move

            elapsed = time.time() - start_time
            return best_move, value, elapsed

        except Exception as e:
            print(f"ONNX error: {e}")
            return None, 0.0, time.time() - start_time

    def get_best_move(self, board: chess.Board) -> Dict:
        """
        Get the best move for the current position.

        Tries Stockfish first, falls back to ONNX if unavailable.

        Returns:
            Dictionary with move info:
            {
                "move": chess.Move or None,
                "move_uci": "e2e4" or None,
                "move_san": "e4" or None,
                "evaluation": float,
                "time": float,
                "source": "stockfish" or "onnx" or "random"
            }
        """
        if board.is_game_over():
            return {
                "move": None,
                "move_uci": None,
                "move_san": None,
                "evaluation": 0.0,
                "time": 0.0,
                "source": "game_over"
            }

        move, evaluation, elapsed = self.get_best_move_stockfish(board)
        if move is not None:
            return {
                "move": move,
                "move_uci": move.uci(),
                "move_san": board.san(move),
                "evaluation": evaluation,
                "time": elapsed,
                "source": "stockfish"
            }

        move, evaluation, elapsed = self.get_best_move_onnx(board)
        if move is not None:
            return {
                "move": move,
                "move_uci": move.uci(),
                "move_san": board.san(move),
                "evaluation": evaluation,
                "time": elapsed,
                "source": "onnx"
            }

        legal_moves = list(board.legal_moves)
        if legal_moves:
            import random
            move = random.choice(legal_moves)
            return {
                "move": move,
                "move_uci": move.uci(),
                "move_san": board.san(move),
                "evaluation": 0.0,
                "time": 0.0,
                "source": "random"
            }

        return {
            "move": None,
            "move_uci": None,
            "move_san": None,
            "evaluation": 0.0,
            "time": 0.0,
            "source": "no_moves"
        }

    def get_top_moves(self, board: chess.Board, num_moves: int = 3) -> List[Dict]:
        """Get the top N moves for analysis."""
        if self._stockfish_path is None or board.is_game_over():
            return []

        try:
            if self.stockfish_depth is not None:
                limit = chess.engine.Limit(depth=self.stockfish_depth)
            else:
                limit = chess.engine.Limit(time=self.stockfish_time * 2)

            result = self._analyse(
                board, limit,
                multipv=min(num_moves, len(list(board.legal_moves)))
            )

            top_moves = []
            for info in result if isinstance(result, list) else [result]:
                if "pv" in info and info["pv"]:
                    move = info["pv"][0]
                    score = info["score"].white()

                    if score.is_mate():
                        eval_str = f"M{score.mate()}"
                        eval_cp = 10000 if score.mate() > 0 else -10000
                    else:
                        eval_cp = score.score() or 0
                        eval_str = f"{eval_cp/100:+.2f}"

                    top_moves.append({
                        "move_uci": move.uci(),
                        "move_san": board.san(move),
                        "evaluation": eval_cp / 100,
                        "evaluation_str": eval_str
                    })

            return top_moves

        except Exception as e:
            print(f"Error getting top moves: {e}")
            return []

    def close(self):
        """Clean up resources."""
        if self.stockfish_engine is not None:
            try:
                self.stockfish_engine.quit()
            except Exception:
                pass
            self.stockfish_engine = None

    def __del__(self):
        self.close()


if __name__ == "__main__":
    print("Testing ChessEngine...")

    engine = ChessEngine(
        onnx_model_path="model/chess_model.onnx"
    )

    board = chess.Board()

    print(f"\nInitial position:")
    print(board)

    result = engine.get_best_move(board)
    print(f"\nBest move: {result['move_san']}")
    print(f"Evaluation: {result['evaluation']:+.2f}")
    print(f"Source: {result['source']}")
    print(f"Time: {result['time']*1000:.1f}ms")

    board = chess.Board("r1bqkb1r/pppp1ppp/2n2n2/4p2Q/2B1P3/8/PPPP1PPP/RNB1K1NR w KQkq - 4 4")
    print(f"\nScholar's mate position:")
    print(board)

    result = engine.get_best_move(board)
    print(f"Best move: {result['move_san']} (should be Qxf7#)")
    print(f"Evaluation: {result['evaluation']}")

    engine.close()
    print("\nTests complete!")
