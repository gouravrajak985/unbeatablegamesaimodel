#!/usr/bin/env python3
"""
web_suggester.py - Unified AI Game Server

This Flask server provides REST APIs for both Chess and Tic-Tac-Toe AI games.
It powers the Next.js frontend and Chess.com overlay integration.

Chess Endpoints:
- GET  /          : Welcome page
- POST /suggest   : Get best chess move for a FEN position
- POST /analyze   : Get detailed analysis with multiple moves
- GET  /status    : Engine status information

Tic-Tac-Toe Endpoints:
- POST /tictactoe/move     : Get best move for a board position
- POST /tictactoe/evaluate : Evaluate all possible moves

The server runs on port 5000 and accepts CORS requests.
"""

from flask import Flask, request, jsonify, render_template_string
from flask_cors import CORS
import chess
import os
import threading
import time

from chess_engine import ChessEngine
from tictactoe_ai import get_best_move as ttt_get_best_move, evaluate_all_moves as ttt_evaluate_all

app = Flask(__name__)
CORS(app)

engine: ChessEngine = None
engine_lock = threading.Lock()


def get_engine() -> ChessEngine:
    """Get or create the chess engine singleton."""
    global engine
    with engine_lock:
        if engine is None:
            model_path = os.path.join(os.path.dirname(__file__), "model", "chess_model.onnx")
            engine = ChessEngine(
                onnx_model_path=model_path if os.path.exists(model_path) else None,
                stockfish_time=0.05
            )
    return engine


WELCOME_HTML = """
<!DOCTYPE html>
<html>
<head>
    <title>Chess AI Move Suggester</title>
    <style>
        body {
            font-family: 'Segoe UI', Arial, sans-serif;
            background: linear-gradient(135deg, #1a1a2e 0%, #16213e 100%);
            color: #e0e0e0;
            max-width: 800px;
            margin: 0 auto;
            padding: 40px 20px;
            min-height: 100vh;
        }
        h1 {
            color: #00ff88;
            text-align: center;
            font-size: 2.5em;
            margin-bottom: 10px;
        }
        .subtitle {
            text-align: center;
            color: #888;
            margin-bottom: 40px;
        }
        .status {
            background: #0f3460;
            border-radius: 12px;
            padding: 20px;
            margin: 20px 0;
            border-left: 4px solid #00ff88;
        }
        .status.online {
            border-left-color: #00ff88;
        }
        .status h2 {
            color: #00ff88;
            margin-top: 0;
        }
        code {
            background: #1a1a2e;
            padding: 4px 8px;
            border-radius: 4px;
            font-family: 'Fira Code', monospace;
        }
        pre {
            background: #1a1a2e;
            padding: 15px;
            border-radius: 8px;
            overflow-x: auto;
        }
        .emoji {
            font-size: 1.5em;
        }
        .instructions {
            background: #1a2744;
            border-radius: 12px;
            padding: 25px;
            margin-top: 30px;
        }
        .instructions h3 {
            color: #ffd700;
            margin-top: 0;
        }
        ol li {
            margin: 10px 0;
            line-height: 1.6;
        }
        a {
            color: #00d4ff;
        }
    </style>
</head>
<body>
    <h1><span class="emoji">♟️</span> Chess AI Move Suggester <span class="emoji">👑</span></h1>
    <p class="subtitle">Powered by Stockfish 19 (3600+ Elo)</p>

    <div class="status online">
        <h2>🟢 Server Online</h2>
        <p><strong>Engine:</strong> {{ engine_status }}</p>
        <p><strong>Port:</strong> 5000</p>
        <p><strong>CORS:</strong> Enabled for Chess.com</p>
    </div>

    <div class="instructions">
        <h3>🚀 How to Use</h3>
        <ol>
            <li>Keep this server running in the background</li>
            <li>Open <a href="https://www.chess.com/play/computer" target="_blank">Chess.com</a> and start a game</li>
            <li>Press <code>F12</code> to open Developer Tools</li>
            <li>Go to the <code>Console</code> tab</li>
            <li>Paste the contents of <code>chesscom_overlay.js</code> and press Enter</li>
            <li>Watch the AI highlight the best moves!</li>
        </ol>
    </div>

    <div class="instructions">
        <h3>📡 API Endpoints</h3>
        <p><strong>POST /suggest</strong> - Get best move</p>
        <pre>curl -X POST http://localhost:5000/suggest \\
     -H "Content-Type: application/json" \\
     -d '{"fen": "rnbqkbnr/pppppppp/8/8/8/8/PPPPPPPP/RNBQKBNR w KQkq - 0 1"}'</pre>

        <p><strong>POST /analyze</strong> - Get multiple best moves</p>
        <pre>curl -X POST http://localhost:5000/analyze \\
     -H "Content-Type: application/json" \\
     -d '{"fen": "...", "num_moves": 3}'</pre>
    </div>
</body>
</html>
"""


@app.route("/")
def index():
    """Welcome page with status information."""
    eng = get_engine()
    if eng.stockfish_engine:
        engine_status = "Stockfish 19 (3600+ Elo) ✓"
    elif eng.onnx_session:
        engine_status = "ONNX Neural Network ✓"
    else:
        engine_status = "Fallback mode (random moves)"

    return render_template_string(WELCOME_HTML, engine_status=engine_status)


@app.route("/status", methods=["GET"])
def status():
    """Get engine status."""
    eng = get_engine()
    return jsonify({
        "status": "online",
        "stockfish": eng.stockfish_engine is not None,
        "onnx": eng.onnx_session is not None,
        "version": "1.0.0"
    })


@app.route("/suggest", methods=["POST"])
def suggest():
    """
    Get the best move for a position.

    Request JSON:
    {
        "fen": "rnbqkbnr/pppppppp/8/8/8/8/PPPPPPPP/RNBQKBNR w KQkq - 0 1"
    }

    Response JSON:
    {
        "success": true,
        "move": "e2e4",
        "move_san": "e4",
        "from_square": "e2",
        "to_square": "e4",
        "from_index": 12,
        "to_index": 28,
        "evaluation": 0.35,
        "evaluation_str": "+0.35",
        "time_ms": 50,
        "source": "stockfish"
    }
    """
    try:
        data = request.get_json()
        if not data or "fen" not in data:
            return jsonify({"success": False, "error": "Missing FEN position"}), 400

        fen = data["fen"]

        try:
            board = chess.Board(fen)
        except ValueError as e:
            return jsonify({"success": False, "error": f"Invalid FEN: {e}"}), 400

        if board.is_game_over():
            result = board.result()
            return jsonify({
                "success": True,
                "game_over": True,
                "result": result,
                "move": None
            })

        eng = get_engine()
        result = eng.get_best_move(board)

        if result["move"] is None:
            return jsonify({
                "success": False,
                "error": "No move available"
            }), 500

        move = result["move"]
        from_sq = chess.square_name(move.from_square)
        to_sq = chess.square_name(move.to_square)

        eval_val = result["evaluation"]
        if isinstance(eval_val, (int, float)):
            if abs(eval_val) > 50:
                eval_str = f"M{int(eval_val/abs(eval_val) * (100-abs(eval_val)))}" if eval_val != 0 else "0.00"
            else:
                eval_str = f"{eval_val:+.2f}"
        else:
            eval_str = str(eval_val)

        return jsonify({
            "success": True,
            "move": result["move_uci"],
            "move_san": result["move_san"],
            "from_square": from_sq,
            "to_square": to_sq,
            "from_index": move.from_square,
            "to_index": move.to_square,
            "evaluation": result["evaluation"],
            "evaluation_str": eval_str,
            "time_ms": int(result["time"] * 1000),
            "source": result["source"],
            "turn": "white" if board.turn else "black"
        })

    except Exception as e:
        return jsonify({"success": False, "error": str(e)}), 500


@app.route("/analyze", methods=["POST"])
def analyze():
    """
    Get multiple best moves for analysis.

    Request JSON:
    {
        "fen": "...",
        "num_moves": 3
    }
    """
    try:
        data = request.get_json()
        if not data or "fen" not in data:
            return jsonify({"success": False, "error": "Missing FEN position"}), 400

        fen = data["fen"]
        num_moves = data.get("num_moves", 3)

        try:
            board = chess.Board(fen)
        except ValueError as e:
            return jsonify({"success": False, "error": f"Invalid FEN: {e}"}), 400

        eng = get_engine()
        top_moves = eng.get_top_moves(board, num_moves)

        return jsonify({
            "success": True,
            "moves": top_moves,
            "turn": "white" if board.turn else "black",
            "in_check": board.is_check(),
            "legal_moves": len(list(board.legal_moves))
        })

    except Exception as e:
        return jsonify({"success": False, "error": str(e)}), 500


@app.route("/health", methods=["GET"])
def health():
    """Simple health check endpoint."""
    return jsonify({"status": "healthy"})


# =============================================================================
# TIC-TAC-TOE ENDPOINTS
# =============================================================================

@app.route("/tictactoe/move", methods=["POST"])
def tictactoe_move():
    """
    Get the best move for a Tic-Tac-Toe position.

    Request JSON:
    {
        "board": [0, 0, 0, 0, 0, 0, 0, 0, 0],  // 9 values: 1=AI, -1=opponent, 0=empty
        "ai_symbol": 1  // 1 or -1
    }

    Response JSON:
    {
        "success": true,
        "move": 4,  // best move index (0-8)
        "score": 0  // minimax score
    }
    """
    try:
        data = request.get_json()
        if not data or "board" not in data:
            return jsonify({"success": False, "error": "Missing board state"}), 400

        board = data["board"]
        if len(board) != 9:
            return jsonify({"success": False, "error": "Board must have 9 squares"}), 400

        ai_symbol = data.get("ai_symbol", 1)

        move, score = ttt_get_best_move(board, ai_symbol)

        return jsonify({
            "success": True,
            "move": move,
            "score": score
        })

    except Exception as e:
        return jsonify({"success": False, "error": str(e)}), 500


@app.route("/tictactoe/evaluate", methods=["POST"])
def tictactoe_evaluate():
    """
    Evaluate all possible moves for a Tic-Tac-Toe position.

    Request JSON:
    {
        "board": [0, 0, 0, 0, 0, 0, 0, 0, 0],
        "ai_symbol": 1
    }

    Response JSON:
    {
        "success": true,
        "moves": [
            {"square": 0, "score": 0, "is_optimal": true},
            ...
        ]
    }
    """
    try:
        data = request.get_json()
        if not data or "board" not in data:
            return jsonify({"success": False, "error": "Missing board state"}), 400

        board = data["board"]
        if len(board) != 9:
            return jsonify({"success": False, "error": "Board must have 9 squares"}), 400

        ai_symbol = data.get("ai_symbol", 1)

        moves = ttt_evaluate_all(board, ai_symbol)

        return jsonify({
            "success": True,
            "moves": moves
        })

    except Exception as e:
        return jsonify({"success": False, "error": str(e)}), 500


def main():
    """Start the web suggester server."""
    print("=" * 65)
    print("  ♟️ Opening Move Suggester Web Companion in Chrome at:")
    print("     http://localhost:5000")
    print("=" * 65)

    get_engine()

    app.run(
        host="127.0.0.1",
        port=5050,
        debug=False,
        threaded=True
    )


if __name__ == "__main__":
    main()
