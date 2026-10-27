# Unbeatable AI Games

A full-stack AI gaming platform featuring:
- **Tic-Tac-Toe**: Mathematically unbeatable AI using Minimax algorithm
- **Chess**: Grandmaster-level AI powered by Stockfish 19 (3600+ Elo)
- **Chess.com Integration**: AI helper overlay for Chess.com

## Project Structure

```
unbeatablechessaimodel/
├── frontend/                    # Next.js frontend
│   └── src/app/
│       ├── page.tsx            # Home page
│       ├── tictactoe/          # Tic-Tac-Toe game
│       ├── chess/              # Chess game
│       └── chesscom/           # Chess.com integration
│
└── build-your-own-chess-playing-cpu-only-model/
    ├── web_suggester.py        # Unified API server
    ├── chess_engine.py         # Chess AI with Stockfish
    ├── chess_model.py          # Neural network architecture
    ├── tictactoe_ai.py         # Tic-Tac-Toe Minimax AI
    ├── generate_dataset.py     # Generate training data
    ├── train_model.py          # Train neural network
    └── chesscom_overlay.js     # Chess.com browser overlay
```

## Quick Start

### 1. Install Dependencies

**Backend (Python):**
```bash
cd build-your-own-chess-playing-cpu-only-model
pip install -r requirements.txt
```

**Frontend (Next.js):**
```bash
cd frontend
npm install
```

**Install Stockfish:**
```bash
# macOS
brew install stockfish

# Ubuntu/Debian
sudo apt install stockfish

# Windows
# Download from https://stockfishchess.org/download/
```

### 2. Start the Backend Server

```bash
cd build-your-own-chess-playing-cpu-only-model
python web_suggester.py
```

The server runs on http://localhost:5050

### 3. Start the Frontend

```bash
cd frontend
npm run dev
```

Open http://localhost:3000 in your browser.

## Features

### Tic-Tac-Toe
- **100% Unbeatable**: Uses Minimax algorithm to explore all possible game states
- **Dynamic Openings**: Varies opening moves for more natural gameplay
- **Instant Moves**: ~20 microseconds per decision

### Chess
- **Stockfish 19**: The strongest chess engine (3600+ Elo)
- **Dual-Head Neural Network**: Value head (who's winning) + Policy head (best moves)
- **ONNX Runtime**: Fast CPU-only inference
- **Move Highlights**: Visual indicators for best moves

### Chess.com Integration
1. Start the backend server
2. Open Chess.com and start a game
3. Press F12, go to Console
4. Paste the overlay script from the /chesscom page
5. Watch AI highlight the best moves!

**Features:**
- 🟡 Golden highlight: FROM square (piece to move)
- 🟢 Green highlight: TO square (destination)
- ⚡ Auto-play mode
- 🎲 Human-like random delay (1.5s - 25s)

## API Endpoints

### Chess
```
POST /suggest
Body: { "fen": "rnbqkbnr/pppppppp/8/8/8/8/PPPPPPPP/RNBQKBNR w KQkq - 0 1" }

POST /analyze
Body: { "fen": "...", "num_moves": 3 }
```

### Tic-Tac-Toe
```
POST /tictactoe/move
Body: { "board": [0,0,0,0,0,0,0,0,0], "ai_symbol": 1 }
// board: 1=AI, -1=opponent, 0=empty

POST /tictactoe/evaluate
Body: { "board": [...], "ai_symbol": 1 }
```

## Training Your Own Model (Optional)

### Generate Dataset
```bash
python generate_dataset.py --num-positions 50000 --output chess_dataset.csv
```

### Train Model
```bash
python train_model.py --dataset chess_dataset.csv --epochs 50 --output model
```

The trained model is automatically exported to ONNX format.

## Tech Stack

- **Frontend**: Next.js 15, React 19, TypeScript, Tailwind CSS
- **Backend**: Python, Flask, Flask-CORS
- **Chess Engine**: Stockfish 19, python-chess
- **Neural Network**: PyTorch, ONNX Runtime
- **Chess UI**: react-chessboard, chess.js

## How the AI Works

### Tic-Tac-Toe (Minimax)
Explores all possible game states to find mathematically optimal moves. Since Tic-Tac-Toe has only ~4,520 reachable positions, we can guarantee perfect play.

### Chess (Neural Network + Stockfish)
Chess has ~10^120 possible games - more than atoms in the universe! Pure Minimax is impossible. Instead:
1. **Stockfish 19**: Uses advanced search + NNUE evaluation
2. **Dual-Head Network**: Trained on Stockfish evaluations for fast inference
3. **Quiescence Search**: Prevents tactical blunders
