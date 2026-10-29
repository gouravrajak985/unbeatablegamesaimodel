# Complete Code Walkthrough

This document provides a file-by-file explanation of every piece of code in the project.

---

## Project Structure Overview

```
unbeatablechessaimodel/
│
├── build-your-own-chess-playing-cpu-only-model/
│   ├── chess_model.py        # Neural network architecture
│   ├── generate_dataset.py   # Dataset creation with Stockfish
│   ├── train_model.py        # Model training pipeline
│   ├── chess_engine.py       # Chess engine wrapper
│   ├── tictactoe_ai.py       # Minimax AI for Tic-Tac-Toe
│   ├── web_suggester.py      # Flask backend server
│   ├── chesscom_overlay.js   # Browser overlay script
│   └── model/                # Trained models (generated)
│       ├── chess_model.onnx
│       └── chess_model_best.pt
│
├── frontend/
│   ├── src/
│   │   ├── app/
│   │   │   ├── layout.tsx
│   │   │   ├── page.tsx
│   │   │   ├── globals.css
│   │   │   ├── chess/page.tsx
│   │   │   ├── tictactoe/page.tsx
│   │   │   └── chesscom/page.tsx
│   │   └── components/
│   ├── package.json
│   ├── tailwind.config.ts
│   └── tsconfig.json
│
└── docs/                     # This documentation
```

---

## Backend Files

---

### File 1: `chess_model.py`

**Purpose:** Define the neural network architecture.

#### Imports
```python
import torch
import torch.nn as nn
import torch.nn.functional as F
import numpy as np
import chess
from typing import Tuple
```

| Import | Purpose |
|--------|---------|
| `torch` | PyTorch deep learning framework |
| `torch.nn` | Neural network layers |
| `torch.nn.functional` | Activation functions (ReLU, etc.) |
| `numpy` | Numerical operations |
| `chess` | Chess board representation |

#### Function: `board_to_tensor`
```python
def board_to_tensor(board: chess.Board) -> torch.Tensor:
    """Convert chess.Board to 12×8×8 tensor."""
    
    # Create empty tensor for 12 piece types
    tensor = np.zeros((12, 8, 8), dtype=np.float32)
    
    # Map piece types to channel indices
    piece_to_channel = {
        (chess.PAWN, chess.WHITE): 0,
        (chess.KNIGHT, chess.WHITE): 1,
        # ... (all 12 piece types)
    }
    
    # Fill tensor with piece positions
    for square in chess.SQUARES:
        piece = board.piece_at(square)
        if piece:
            channel = piece_to_channel[(piece.piece_type, piece.color)]
            row = 7 - (square // 8)  # Flip vertically
            col = square % 8
            tensor[channel, row, col] = 1.0
    
    return torch.from_numpy(tensor).unsqueeze(0)  # Add batch dim
```

**Visual:**
```
Input: chess.Board        Output: Tensor [1, 12, 8, 8]
                          
  r n b q k b n r         Channel 0: White Pawns (8×8)
  p p p p p p p p         Channel 1: White Knights (8×8)
  . . . . . . . .    →    ...
  . . . . . . . .         Channel 11: Black King (8×8)
  . . . . P . . .    
  . . . . . . . .         Each channel is binary:
  P P P P . P P P         1 = piece present
  R N B Q K B N R         0 = empty
```

#### Class: `ResidualBlock`
```python
class ResidualBlock(nn.Module):
    """Single residual block with skip connection."""
    
    def __init__(self, channels: int):
        super().__init__()
        self.conv1 = nn.Conv2d(channels, channels, kernel_size=3, padding=1)
        self.bn1 = nn.BatchNorm2d(channels)
        self.conv2 = nn.Conv2d(channels, channels, kernel_size=3, padding=1)
        self.bn2 = nn.BatchNorm2d(channels)
    
    def forward(self, x: torch.Tensor) -> torch.Tensor:
        residual = x                           # Save input
        x = F.relu(self.bn1(self.conv1(x)))   # First conv + activation
        x = self.bn2(self.conv2(x))           # Second conv (no activation yet)
        x = F.relu(x + residual)               # Add skip connection + activate
        return x
```

**Why skip connections?**
```
Without skip:               With skip:
  x → Conv → Conv → y        x → Conv → Conv → (+) → y
                                              ↑
                             x ────────────────┘
                             
If Conv layers learn "identity", gradient still flows through skip.
Enables training deeper networks.
```

#### Class: `ChessNet`
```python
class ChessNet(nn.Module):
    """Full chess network with dual heads."""
    
    def __init__(self, num_blocks: int = 8, channels: int = 128):
        super().__init__()
        
        # Initial convolution
        self.conv_input = nn.Conv2d(12, channels, kernel_size=3, padding=1)
        self.bn_input = nn.BatchNorm2d(channels)
        
        # Residual tower
        self.residual_blocks = nn.ModuleList([
            ResidualBlock(channels) for _ in range(num_blocks)
        ])
        
        # VALUE HEAD: Predicts who's winning
        self.value_conv = nn.Conv2d(channels, 1, kernel_size=1)
        self.value_bn = nn.BatchNorm2d(1)
        self.value_fc1 = nn.Linear(64, 256)
        self.value_fc2 = nn.Linear(256, 1)
        
        # POLICY HEAD: Predicts best moves
        self.policy_conv = nn.Conv2d(channels, 32, kernel_size=1)
        self.policy_bn = nn.BatchNorm2d(32)
        self.policy_fc = nn.Linear(32 * 64, 64 * 64)  # 4096 outputs
    
    def forward(self, x: torch.Tensor) -> Tuple[torch.Tensor, torch.Tensor]:
        # Initial convolution
        x = F.relu(self.bn_input(self.conv_input(x)))
        
        # Residual tower
        for block in self.residual_blocks:
            x = block(x)
        
        # VALUE HEAD
        v = F.relu(self.value_bn(self.value_conv(x)))
        v = v.view(v.size(0), -1)  # Flatten
        v = F.relu(self.value_fc1(v))
        v = torch.tanh(self.value_fc2(v))  # Output in [-1, +1]
        
        # POLICY HEAD
        p = F.relu(self.policy_bn(self.policy_conv(x)))
        p = p.view(p.size(0), -1)  # Flatten
        p = self.policy_fc(p)  # 4096 outputs (raw logits)
        
        return v, p
```

---

### File 2: `generate_dataset.py`

**Purpose:** Generate training data using Stockfish.

#### Main Function
```python
def generate_dataset(
    num_positions: int = 50000,
    output_file: str = "chess_dataset.csv",
    stockfish_time: float = 0.1
) -> pd.DataFrame:
    """Generate chess dataset with Stockfish evaluations."""
    
    # Initialize Stockfish
    stockfish_path = shutil.which("stockfish")
    engine = chess.engine.SimpleEngine.popen_uci(stockfish_path)
    engine.configure({"Threads": os.cpu_count(), "Hash": 256})
    
    # Generate random positions
    positions = generate_random_positions(num_positions)
    
    # Evaluate each position
    data = []
    for fen in tqdm(positions, desc="Evaluating"):
        board = chess.Board(fen)
        
        # Get Stockfish evaluation
        result = engine.analyse(board, chess.engine.Limit(time=stockfish_time))
        
        # Extract score
        score = result["score"].white()
        if score.is_mate():
            eval_cp = 10000 if score.mate() > 0 else -10000
        else:
            eval_cp = max(-1500, min(1500, score.score()))
        
        # Get best move
        best_move = result.get("pv", [None])[0]
        
        if best_move:
            data.append({
                "fen": fen,
                "evaluation": eval_cp / 1500.0,  # Normalize to [-1, +1]
                "best_move": best_move.uci(),
                "move_from": best_move.from_square,
                "move_to": best_move.to_square
            })
    
    engine.quit()
    
    # Save to CSV
    df = pd.DataFrame(data)
    df.to_csv(output_file, index=False)
    return df
```

---

### File 3: `train_model.py`

**Purpose:** Train the neural network on generated data.

#### Dataset Class
```python
class ChessDataset(Dataset):
    """PyTorch Dataset for chess positions."""
    
    def __init__(self, csv_path: str):
        self.df = pd.read_csv(csv_path)
        self._preprocess()
    
    def _preprocess(self):
        """Convert all FENs to tensors once."""
        self.tensors = []
        self.values = []
        self.policies = []
        
        for idx in range(len(self.df)):
            row = self.df.iloc[idx]
            
            # FEN → Tensor
            board = chess.Board(row["fen"])
            tensor = board_to_tensor(board).squeeze(0)
            
            # Store data
            self.tensors.append(tensor)
            self.values.append(float(row["evaluation"]))
            self.policies.append(row["move_from"] * 64 + row["move_to"])
    
    def __len__(self):
        return len(self.tensors)
    
    def __getitem__(self, idx):
        return (
            self.tensors[idx],
            torch.tensor([self.values[idx]], dtype=torch.float32),
            torch.tensor(self.policies[idx], dtype=torch.long)
        )
```

#### Training Loop
```python
def train_epoch(model, dataloader, optimizer, value_loss_fn, policy_loss_fn, device):
    """Train for one epoch."""
    model.train()
    total_loss = 0
    
    for boards, values, policies in dataloader:
        boards = boards.to(device)
        values = values.to(device)
        policies = policies.to(device)
        
        optimizer.zero_grad()
        
        # Forward pass
        pred_values, pred_policies = model(boards)
        
        # Calculate losses
        v_loss = value_loss_fn(pred_values, values)
        p_loss = policy_loss_fn(pred_policies, policies)
        loss = v_loss + p_loss
        
        # Backward pass
        loss.backward()
        optimizer.step()
        
        total_loss += loss.item()
    
    return total_loss / len(dataloader)
```

---

### File 4: `chess_engine.py`

**Purpose:** Unified interface for Stockfish + ONNX model.

```python
class ChessEngine:
    def __init__(self):
        self.stockfish = None
        self.onnx_session = None
        self._init_engines()
    
    def get_best_move(self, fen: str) -> Optional[str]:
        """Get best move, preferring Stockfish."""
        
        # Try Stockfish first
        if self.stockfish:
            try:
                board = chess.Board(fen)
                result = self.stockfish.play(
                    board, 
                    chess.engine.Limit(time=0.5)
                )
                return result.move.uci()
            except:
                pass
        
        # Fallback to ONNX
        if self.onnx_session:
            return self._get_onnx_move(fen)
        
        return None
```

---

### File 5: `tictactoe_ai.py`

**Purpose:** Unbeatable Tic-Tac-Toe using Minimax.

```python
def minimax(board, depth, is_maximizing, ai_player):
    """Minimax algorithm with alpha-beta pruning."""
    human = "O" if ai_player == "X" else "X"
    
    # Check terminal states
    winner = check_winner(board)
    if winner == ai_player:
        return 10 - depth
    if winner == human:
        return depth - 10
    if "" not in board:
        return 0
    
    if is_maximizing:
        best = float("-inf")
        for i in range(9):
            if board[i] == "":
                board[i] = ai_player
                best = max(best, minimax(board, depth + 1, False, ai_player))
                board[i] = ""
        return best
    else:
        best = float("inf")
        for i in range(9):
            if board[i] == "":
                board[i] = human
                best = min(best, minimax(board, depth + 1, True, ai_player))
                board[i] = ""
        return best


def get_best_move(board, ai_player="O"):
    """Find optimal move."""
    best_score = float("-inf")
    best_move = None
    
    for i in range(9):
        if board[i] == "":
            board[i] = ai_player
            score = minimax(board, 0, False, ai_player)
            board[i] = ""
            if score > best_score:
                best_score = score
                best_move = i
    
    return best_move
```

---

### File 6: `web_suggester.py`

**Purpose:** Flask API server.

```python
from flask import Flask, request, jsonify
from flask_cors import CORS
from chess_engine import ChessEngine
from tictactoe_ai import get_best_move as ttt_best_move

app = Flask(__name__)
CORS(app)

chess_engine = ChessEngine()

@app.route("/status", methods=["GET"])
def status():
    return jsonify({
        "status": "ok",
        "stockfish": chess_engine.stockfish_available,
        "onnx": chess_engine.onnx_available
    })

@app.route("/suggest", methods=["POST"])
def suggest():
    data = request.get_json()
    fen = data.get("fen")
    
    if not fen:
        return jsonify({"error": "Missing FEN"}), 400
    
    move = chess_engine.get_best_move(fen)
    
    if move:
        return jsonify({"success": True, "move": move})
    return jsonify({"error": "No move found"})

@app.route("/tictactoe/move", methods=["POST"])
def tictactoe_move():
    data = request.get_json()
    board = data.get("board")
    player = data.get("player", "O")
    
    move = ttt_best_move(board, player)
    
    if move is not None:
        return jsonify({"success": True, "move": move})
    return jsonify({"error": "No valid move"})

if __name__ == "__main__":
    app.run(host="0.0.0.0", port=5050, debug=True)
```

---

## Frontend Files

---

### File 7: `frontend/src/app/chess/page.tsx`

**Purpose:** Chess game interface.

```tsx
"use client"

import { useState, useCallback, useRef } from "react"
import { Chess } from "chess.js"
import { Chessboard } from "react-chessboard"

export default function ChessPage() {
    const gameRef = useRef(new Chess())
    const [fen, setFen] = useState(gameRef.current.fen())
    const [isThinking, setIsThinking] = useState(false)
    
    const onDrop = useCallback((from: string, to: string) => {
        const game = gameRef.current
        
        try {
            const move = game.move({ from, to, promotion: "q" })
            if (!move) return false
            
            setFen(game.fen())
            
            if (!game.isGameOver()) {
                getAiMove()
            }
            
            return true
        } catch {
            return false
        }
    }, [])
    
    const getAiMove = useCallback(async () => {
        setIsThinking(true)
        
        try {
            const res = await fetch("http://localhost:5050/suggest", {
                method: "POST",
                headers: { "Content-Type": "application/json" },
                body: JSON.stringify({ fen: gameRef.current.fen() })
            })
            
            const data = await res.json()
            
            if (data.success) {
                const game = gameRef.current
                game.move({
                    from: data.move.slice(0, 2),
                    to: data.move.slice(2, 4),
                    promotion: data.move[4]
                })
                setFen(game.fen())
            }
        } finally {
            setIsThinking(false)
        }
    }, [])
    
    return (
        <div className="minecraft-container">
            <h1>Chess vs AI</h1>
            <Chessboard options={{ position: fen, onPieceDrop: onDrop }} />
            {isThinking && <div>AI thinking...</div>}
        </div>
    )
}
```

---

### File 8: `frontend/src/app/tictactoe/page.tsx`

**Purpose:** Tic-Tac-Toe game interface.

```tsx
"use client"

import { useState } from "react"

export default function TicTacToePage() {
    const [board, setBoard] = useState<string[]>(Array(9).fill(""))
    const [gameOver, setGameOver] = useState(false)
    const [winner, setWinner] = useState<string | null>(null)
    
    const handleClick = async (index: number) => {
        if (board[index] || gameOver) return
        
        // Human move
        const newBoard = [...board]
        newBoard[index] = "X"
        setBoard(newBoard)
        
        if (checkWinner(newBoard, "X")) {
            setWinner("X")
            setGameOver(true)
            return
        }
        
        if (!newBoard.includes("")) {
            setGameOver(true)
            return
        }
        
        // AI move
        const res = await fetch("http://localhost:5050/tictactoe/move", {
            method: "POST",
            headers: { "Content-Type": "application/json" },
            body: JSON.stringify({ board: newBoard, player: "O" })
        })
        
        const data = await res.json()
        
        if (data.success) {
            newBoard[data.move] = "O"
            setBoard([...newBoard])
            
            if (checkWinner(newBoard, "O")) {
                setWinner("O")
                setGameOver(true)
            }
        }
    }
    
    return (
        <div className="minecraft-container">
            <h1>Tic-Tac-Toe vs AI</h1>
            <div className="grid grid-cols-3 gap-2">
                {board.map((cell, i) => (
                    <button key={i} onClick={() => handleClick(i)}>
                        {cell}
                    </button>
                ))}
            </div>
        </div>
    )
}
```

---

## Summary

| File | Lines | Purpose |
|------|-------|---------|
| `chess_model.py` | ~150 | Neural network architecture |
| `generate_dataset.py` | ~120 | Stockfish data generation |
| `train_model.py` | ~200 | Training pipeline |
| `chess_engine.py` | ~100 | Engine wrapper |
| `tictactoe_ai.py` | ~80 | Minimax algorithm |
| `web_suggester.py` | ~100 | Flask API |
| `chesscom_overlay.js` | ~150 | Browser overlay |
| `chess/page.tsx` | ~100 | Chess UI |
| `tictactoe/page.tsx` | ~80 | Tic-Tac-Toe UI |

**Total:** ~1,080 lines of code

---

## Next: [Running the Project](./11-RUNNING-THE-PROJECT.md)
