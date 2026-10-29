# Chess AI Project Documentation

Complete documentation for the Unbeatable Chess AI college minor project.

---

## Table of Contents

### Getting Started
1. **[Project Overview](./00-PROJECT-OVERVIEW.md)** - What we built, tech stack, architecture diagram
2. **[Prerequisites](./01-PREREQUISITES.md)** - Installation guide for Python, Node.js, Stockfish

### Understanding the AI
3. **[Understanding Chess AI](./02-UNDERSTANDING-CHESS-AI.md)** - Chess AI concepts, FEN notation, UCI protocol
4. **[Neural Network Architecture](./03-NEURAL-NETWORK-ARCHITECTURE.md)** - Dual-head CNN, residual blocks, input representation

### Building the Model
5. **[Dataset Generation](./04-DATASET-GENERATION.md)** - Creating training data with Stockfish
6. **[Model Training](./05-MODEL-TRAINING.md)** - Training pipeline, loss functions, optimization

### System Architecture
7. **[Backend Architecture](./06-BACKEND-ARCHITECTURE.md)** - Flask API, endpoints, request flow
8. **[Frontend Architecture](./07-FRONTEND-ARCHITECTURE.md)** - Next.js, React, Minecraft theme

### Game AIs
9. **[Tic-Tac-Toe Minimax](./08-TICTACTOE-MINIMAX.md)** - Minimax algorithm, alpha-beta pruning
10. **[Chess.com Integration](./09-CHESSCOM-INTEGRATION.md)** - Browser overlay for Chess.com

### Reference
11. **[Code Walkthrough](./10-CODE-WALKTHROUGH.md)** - File-by-file explanation of all code
12. **[Running the Project](./11-RUNNING-THE-PROJECT.md)** - Complete setup and run guide
13. **[Glossary](./GLOSSARY.md)** - Dictionary of all technical terms

---

## Quick Start

```bash
# 1. Install Python dependencies
pip3 install torch onnxruntime flask flask-cors python-chess pandas numpy tqdm

# 2. Install frontend dependencies
cd frontend && npm install && cd ..

# 3. Start backend server
cd build-your-own-chess-playing-cpu-only-model
python3 web_suggester.py

# 4. Start frontend (new terminal)
cd frontend && npm run dev

# 5. Open http://localhost:3000
```

---

## Project Structure

```
unbeatablechessaimodel/
├── build-your-own-chess-playing-cpu-only-model/
│   ├── chess_model.py        # Neural network (10.8M params)
│   ├── generate_dataset.py   # Stockfish data generation
│   ├── train_model.py        # Training pipeline
│   ├── chess_engine.py       # Stockfish + ONNX wrapper
│   ├── tictactoe_ai.py       # Minimax algorithm
│   ├── web_suggester.py      # Flask API server
│   └── chesscom_overlay.js   # Browser overlay
├── frontend/                  # Next.js Minecraft-themed UI
└── docs/                      # This documentation
```

---

## Key Concepts

| Concept | Description |
|---------|-------------|
| **Dual-Head CNN** | Neural network with value head (who's winning) + policy head (best moves) |
| **Stockfish** | World's strongest chess engine (3600+ Elo), used for training data |
| **Minimax** | Game theory algorithm for optimal play in two-player games |
| **ONNX** | Optimized model format for fast inference |
| **FEN** | Standard chess position notation |
| **UCI** | Communication protocol between chess engines and GUIs |

---

## Documentation Reading Order

### For Understanding How It Works:
1. Project Overview → 2. Understanding Chess AI → 3. Neural Network Architecture → 4. Dataset Generation → 5. Model Training

### For Running the Project:
1. Prerequisites → 11. Running the Project

### For Code Review:
10. Code Walkthrough → Individual architecture docs (6, 7, 8)

### For Reference:
Glossary (keep open while reading other docs)

---

## Author

Built as a college minor project demonstrating:
- Deep learning with PyTorch
- Game AI algorithms (Minimax)
- Full-stack development (Flask + Next.js)
- Chess engine integration (Stockfish)

---

**Total Documentation:** 13 files covering every aspect of the project.
