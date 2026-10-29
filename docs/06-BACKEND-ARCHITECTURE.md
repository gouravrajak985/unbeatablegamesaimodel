# Backend Architecture

This document explains how the Flask backend server connects the neural network and Stockfish to the frontend.

---

## System Architecture

```
┌─────────────────────────────────────────────────────────────────────────────┐
│                           SYSTEM ARCHITECTURE                                │
│                                                                              │
│  ┌──────────────┐        HTTP          ┌──────────────────────────────────┐ │
│  │   FRONTEND   │◄────────────────────►│         FLASK SERVER             │ │
│  │  (Next.js)   │    JSON Requests     │         (Port 5050)              │ │
│  │              │                       │                                  │ │
│  │  localhost   │    GET /status        │  ┌────────────────────────────┐ │ │
│  │     :3000    │    POST /suggest      │  │     CHESS ENGINE           │ │ │
│  │              │    POST /analyze      │  │  ┌────────────────────┐   │ │ │
│  └──────────────┘    POST /tictactoe    │  │  │   Stockfish 19     │   │ │ │
│                                         │  │  │   (Primary)        │   │ │ │
│  ┌──────────────┐                       │  │  └────────────────────┘   │ │ │
│  │  Chess.com   │                       │  │           │               │ │ │
│  │   Overlay    │◄──────────────────────│  │           ▼ fallback      │ │ │
│  │  (Browser)   │    Same API           │  │  ┌────────────────────┐   │ │ │
│  └──────────────┘                       │  │  │   ONNX Model       │   │ │ │
│                                         │  │  │   (Neural Net)     │   │ │ │
│                                         │  │  └────────────────────┘   │ │ │
│                                         │  └────────────────────────────┘ │ │
│                                         │                                  │ │
│                                         │  ┌────────────────────────────┐ │ │
│                                         │  │   TIC-TAC-TOE AI          │ │ │
│                                         │  │   (Minimax Algorithm)     │ │ │
│                                         │  └────────────────────────────┘ │ │
│                                         └──────────────────────────────────┘ │
└─────────────────────────────────────────────────────────────────────────────┘
```

---

## Technology Stack

### Flask Framework

**What is Flask?**
Flask is a lightweight Python web framework for building APIs and web applications.

**Why Flask?**
- Simple and minimalistic
- Easy to integrate with Python ML libraries
- No overhead for our simple API needs
- Great for prototyping and small projects

### CORS (Cross-Origin Resource Sharing)

**What is CORS?**
Security mechanism that controls which websites can call our API.

```python
from flask_cors import CORS

app = Flask(__name__)
CORS(app)  # Allow requests from any origin
```

**Why do we need it?**
- Frontend runs on `localhost:3000`
- Backend runs on `localhost:5050`
- Different ports = different "origins"
- Without CORS, browser blocks requests

---

## API Endpoints

### File: `web_suggester.py`

### 1. Health Check: `GET /status`

```python
@app.route("/status", methods=["GET"])
def status():
    """Check if server is running and engines are ready."""
    return jsonify({
        "status": "ok",
        "stockfish": chess_engine.stockfish_available,
        "onnx": chess_engine.onnx_available,
        "version": "1.0.0"
    })
```

**Request:**
```bash
curl http://localhost:5050/status
```

**Response:**
```json
{
  "status": "ok",
  "stockfish": true,
  "onnx": true,
  "version": "1.0.0"
}
```

### 2. Chess Move Suggestion: `POST /suggest`

```python
@app.route("/suggest", methods=["POST"])
def suggest():
    """Get best move for a chess position."""
    data = request.get_json()
    fen = data.get("fen")
    
    if not fen:
        return jsonify({"error": "Missing FEN"}), 400
    
    try:
        # Validate FEN
        board = chess.Board(fen)
        
        if board.is_game_over():
            return jsonify({"error": "Game is over"})
        
        # Get best move from engine
        best_move = chess_engine.get_best_move(fen)
        
        if best_move:
            return jsonify({
                "success": True,
                "move": best_move,
                "fen": fen
            })
        else:
            return jsonify({"error": "No move found"})
            
    except Exception as e:
        return jsonify({"error": str(e)}), 400
```

**Request:**
```bash
curl -X POST http://localhost:5050/suggest \
  -H "Content-Type: application/json" \
  -d '{"fen": "rnbqkbnr/pppppppp/8/8/8/8/PPPPPPPP/RNBQKBNR w KQkq - 0 1"}'
```

**Response:**
```json
{
  "success": true,
  "move": "e2e4",
  "fen": "rnbqkbnr/pppppppp/8/8/8/8/PPPPPPPP/RNBQKBNR w KQkq - 0 1"
}
```

### 3. Position Analysis: `POST /analyze`

```python
@app.route("/analyze", methods=["POST"])
def analyze():
    """Get detailed analysis of a position."""
    data = request.get_json()
    fen = data.get("fen")
    depth = data.get("depth", 15)
    
    try:
        board = chess.Board(fen)
        
        # Get multiple best moves
        analysis = chess_engine.analyze_position(fen, depth)
        
        return jsonify({
            "success": True,
            "fen": fen,
            "evaluation": analysis["evaluation"],
            "best_moves": analysis["best_moves"],
            "depth": depth
        })
        
    except Exception as e:
        return jsonify({"error": str(e)}), 400
```

**Response:**
```json
{
  "success": true,
  "fen": "rnbqkbnr/pppppppp/8/8/4P3/8/PPPP1PPP/RNBQKBNR b KQkq e3 0 1",
  "evaluation": 0.35,
  "best_moves": ["e7e5", "c7c5", "e7e6"],
  "depth": 15
}
```

### 4. Tic-Tac-Toe Move: `POST /tictactoe/move`

```python
@app.route("/tictactoe/move", methods=["POST"])
def tictactoe_move():
    """Get best move for Tic-Tac-Toe."""
    data = request.get_json()
    board = data.get("board")  # Array of 9: "X", "O", or ""
    player = data.get("player", "O")  # AI plays as "O" by default
    
    if not board or len(board) != 9:
        return jsonify({"error": "Invalid board"}), 400
    
    # Get best move from Minimax
    best_move = tictactoe_ai.get_best_move(board, player)
    
    if best_move is not None:
        return jsonify({
            "success": True,
            "move": best_move,
            "board": board
        })
    else:
        return jsonify({"error": "No valid move"})
```

**Request:**
```bash
curl -X POST http://localhost:5050/tictactoe/move \
  -H "Content-Type: application/json" \
  -d '{"board": ["X","","","","","","","",""], "player": "O"}'
```

**Response:**
```json
{
  "success": true,
  "move": 4,
  "board": ["X","","","","","","","",""]
}
```

---

## Chess Engine Integration

### File: `chess_engine.py`

```python
class ChessEngine:
    """Wrapper for Stockfish and ONNX model."""
    
    def __init__(self):
        self.stockfish_available = False
        self.onnx_available = False
        self.stockfish = None
        self.onnx_session = None
        
        self._init_stockfish()
        self._init_onnx()
    
    def _init_stockfish(self):
        """Initialize Stockfish engine."""
        stockfish_path = shutil.which("stockfish")
        
        if stockfish_path:
            try:
                self.stockfish = chess.engine.SimpleEngine.popen_uci(stockfish_path)
                self.stockfish.configure({
                    "Threads": os.cpu_count() or 4,
                    "Hash": 256
                })
                self.stockfish_available = True
            except Exception as e:
                print(f"Stockfish error: {e}")
    
    def _init_onnx(self):
        """Initialize ONNX model for fallback."""
        model_path = "model/chess_model.onnx"
        
        if os.path.exists(model_path):
            try:
                self.onnx_session = ort.InferenceSession(model_path)
                self.onnx_available = True
            except Exception as e:
                print(f"ONNX error: {e}")
    
    def get_best_move(self, fen: str, time_limit: float = 0.5) -> Optional[str]:
        """Get best move, preferring Stockfish over ONNX."""
        
        # Try Stockfish first (stronger)
        if self.stockfish_available:
            move = self._get_stockfish_move(fen, time_limit)
            if move:
                return move
        
        # Fallback to ONNX model
        if self.onnx_available:
            move = self._get_onnx_move(fen)
            if move:
                return move
        
        return None
    
    def _get_stockfish_move(self, fen: str, time_limit: float) -> Optional[str]:
        """Get best move from Stockfish."""
        try:
            board = chess.Board(fen)
            result = self.stockfish.play(
                board, 
                chess.engine.Limit(time=time_limit)
            )
            return result.move.uci()
        except Exception:
            return None
    
    def _get_onnx_move(self, fen: str) -> Optional[str]:
        """Get best move from ONNX neural network."""
        try:
            board = chess.Board(fen)
            
            # Convert board to tensor
            tensor = self._board_to_tensor(board)
            
            # Run inference
            inputs = {"board": tensor}
            value, policy = self.onnx_session.run(None, inputs)
            
            # Get legal moves and their scores
            legal_moves = list(board.legal_moves)
            move_scores = []
            
            for move in legal_moves:
                idx = move.from_square * 64 + move.to_square
                score = policy[0][idx]
                move_scores.append((move, score))
            
            # Return move with highest score
            best_move = max(move_scores, key=lambda x: x[1])[0]
            return best_move.uci()
            
        except Exception:
            return None
```

---

## Request Flow

### Chess Move Request

```
┌─────────────────────────────────────────────────────────────────────────┐
│  1. Frontend sends POST /suggest with FEN                               │
│                                                                          │
│     fetch("http://localhost:5050/suggest", {                            │
│       method: "POST",                                                    │
│       headers: { "Content-Type": "application/json" },                  │
│       body: JSON.stringify({ fen: currentFen })                         │
│     })                                                                   │
│                                                                          │
├─────────────────────────────────────────────────────────────────────────┤
│  2. Flask receives request, parses JSON                                 │
│                                                                          │
│     data = request.get_json()                                           │
│     fen = data.get("fen")                                               │
│                                                                          │
├─────────────────────────────────────────────────────────────────────────┤
│  3. Validate FEN with python-chess                                      │
│                                                                          │
│     board = chess.Board(fen)  # Throws if invalid                       │
│                                                                          │
├─────────────────────────────────────────────────────────────────────────┤
│  4. Chess engine finds best move                                        │
│                                                                          │
│     ┌─────────────────┐                                                 │
│     │ Try Stockfish   │─── success ───► return move                     │
│     └────────┬────────┘                                                 │
│              │ fail                                                      │
│              ▼                                                           │
│     ┌─────────────────┐                                                 │
│     │ Try ONNX Model  │─── success ───► return move                     │
│     └────────┬────────┘                                                 │
│              │ fail                                                      │
│              ▼                                                           │
│         return None                                                      │
│                                                                          │
├─────────────────────────────────────────────────────────────────────────┤
│  5. Flask returns JSON response                                         │
│                                                                          │
│     return jsonify({                                                     │
│       "success": True,                                                   │
│       "move": "e2e4",                                                    │
│       "fen": fen                                                         │
│     })                                                                   │
│                                                                          │
├─────────────────────────────────────────────────────────────────────────┤
│  6. Frontend receives response, updates board                           │
│                                                                          │
│     const data = await response.json()                                  │
│     if (data.success) {                                                  │
│       game.move({ from: move.slice(0,2), to: move.slice(2,4) })         │
│     }                                                                    │
└─────────────────────────────────────────────────────────────────────────┘
```

---

## Error Handling

### Common Errors

| Error | HTTP Code | Cause | Solution |
|-------|-----------|-------|----------|
| Invalid FEN | 400 | Malformed FEN string | Validate before sending |
| Game Over | 200 | Position is checkmate/stalemate | Show game result |
| No Move | 200 | Engine couldn't find move | Check engine status |
| Server Error | 500 | Internal error | Check server logs |

### Error Response Format

```json
{
  "error": "Description of what went wrong"
}
```

---

## Running the Server

### Development Mode
```bash
cd build-your-own-chess-playing-cpu-only-model

python3 web_suggester.py
```

**Output:**
```
============================================================
  CHESS AI WEB SERVER
============================================================
Initializing engines...
  ✓ Stockfish 19 loaded
  ✓ ONNX model loaded
  
Server running on http://localhost:5050
============================================================
```

### Production Considerations

For production deployment, consider:

1. **Use Gunicorn** (WSGI server)
   ```bash
   pip install gunicorn
   gunicorn -w 4 -b 0.0.0.0:5050 web_suggester:app
   ```

2. **Add Rate Limiting**
   ```python
   from flask_limiter import Limiter
   limiter = Limiter(app, default_limits=["100 per minute"])
   ```

3. **Add Logging**
   ```python
   import logging
   logging.basicConfig(level=logging.INFO)
   ```

---

## Port Configuration

**Why Port 5050?**

Port 5000 is used by macOS AirPlay Receiver service. Using 5050 avoids conflicts.

```python
if __name__ == "__main__":
    app.run(
        host="0.0.0.0",  # Accept connections from any IP
        port=5050,        # Use port 5050
        debug=True        # Enable auto-reload during development
    )
```

---

## Next: [Frontend Architecture](./07-FRONTEND-ARCHITECTURE.md)
