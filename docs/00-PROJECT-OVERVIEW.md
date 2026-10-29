# Project Overview: Unbeatable AI Games

## What We Built

This is a **Minor Project** that demonstrates the creation of AI-powered games using:
1. **Neural Networks** - Deep learning for chess position evaluation
2. **Classical Algorithms** - Minimax with alpha-beta pruning for Tic-Tac-Toe
3. **Professional Chess Engine** - Stockfish 19 integration
4. **Modern Web Technologies** - Next.js frontend with Flask backend

---

## Project Structure

```
unbeatablechessaimodel/
│
├── frontend/                          # Next.js Web Application
│   ├── src/app/
│   │   ├── page.tsx                  # Home page with game selection
│   │   ├── chess/page.tsx            # Chess game UI
│   │   ├── tictactoe/page.tsx        # Tic-Tac-Toe game UI
│   │   ├── chesscom/page.tsx         # Chess.com helper page
│   │   ├── globals.css               # Minecraft theme styling
│   │   └── layout.tsx                # Root layout
│   ├── package.json                  # Node.js dependencies
│   └── next.config.ts                # Next.js configuration
│
├── build-your-own-chess-playing-cpu-only-model/    # Chess AI Backend
│   ├── chess_model.py                # Neural network architecture
│   ├── chess_engine.py               # Stockfish + ONNX engine
│   ├── generate_dataset.py           # Dataset generator using Stockfish
│   ├── train_model.py                # Neural network training
│   ├── tictactoe_ai.py              # Minimax algorithm
│   ├── web_suggester.py             # Flask REST API server
│   ├── chesscom_overlay.js          # Chess.com browser script
│   └── model/                        # Trained model files
│       ├── chess_model.onnx         # ONNX model for inference
│       └── chess_model_best.pt      # PyTorch checkpoint
│
├── build-your-own-tic-tac-toe-playing-cpu-only-model/  # Tic-Tac-Toe AI
│   ├── generate_dataset.py
│   ├── train_from_csv.py
│   └── execute.py
│
├── docs/                             # Documentation (this folder)
│
└── README.md                         # Project readme
```

---

## Technology Stack

### Backend (Python)
| Technology | Purpose | Version |
|------------|---------|---------|
| **Python** | Main programming language | 3.10+ |
| **Flask** | REST API web framework | 3.0+ |
| **PyTorch** | Neural network training | 2.0+ |
| **ONNX Runtime** | Fast CPU inference | 1.15+ |
| **python-chess** | Chess logic and Stockfish interface | 1.9+ |
| **Stockfish** | World's strongest chess engine | 19 |
| **pandas** | Data manipulation | 2.0+ |
| **numpy** | Numerical computing | 1.24+ |

### Frontend (JavaScript/TypeScript)
| Technology | Purpose | Version |
|------------|---------|---------|
| **Next.js** | React framework | 14+ |
| **React** | UI library | 18+ |
| **TypeScript** | Type-safe JavaScript | 5.0+ |
| **Tailwind CSS** | Utility-first CSS | 3.0+ |
| **chess.js** | Chess logic in browser | 1.0+ |
| **react-chessboard** | Chess board component | 5.0+ |

---

## How It Works (High Level)

```
┌─────────────────────────────────────────────────────────────────────┐
│                         USER'S BROWSER                               │
│  ┌────────────────────────────────────────────────────────────────┐ │
│  │                    Next.js Frontend                             │ │
│  │  ┌──────────────┐  ┌──────────────┐  ┌───────────────────────┐ │ │
│  │  │  Chess UI    │  │ Tic-Tac-Toe │  │  Chess.com Helper    │ │ │
│  │  │ (chess.js)   │  │     UI       │  │                       │ │ │
│  │  └──────┬───────┘  └──────┬───────┘  └───────────────────────┘ │ │
│  └─────────┼─────────────────┼──────────────────────────────────────┘ │
│            │                 │                                        │
│            │   HTTP/REST API │                                        │
│            ▼                 ▼                                        │
└────────────┼─────────────────┼────────────────────────────────────────┘
             │                 │
             ▼                 ▼
┌─────────────────────────────────────────────────────────────────────┐
│                      Flask Backend (Python)                          │
│  ┌──────────────────────────────────────────────────────────────┐   │
│  │                    web_suggester.py                           │   │
│  │  ┌────────────────────┐     ┌────────────────────────────┐   │   │
│  │  │   Chess Engine     │     │   Tic-Tac-Toe AI          │   │   │
│  │  │  ┌──────────────┐  │     │  ┌──────────────────────┐ │   │   │
│  │  │  │  Stockfish   │  │     │  │  Minimax Algorithm   │ │   │   │
│  │  │  │  (Primary)   │  │     │  │  with Alpha-Beta     │ │   │   │
│  │  │  └──────────────┘  │     │  │  Pruning             │ │   │   │
│  │  │  ┌──────────────┐  │     │  └──────────────────────┘ │   │   │
│  │  │  │ ONNX Model   │  │     └────────────────────────────┘   │   │
│  │  │  │ (Fallback)   │  │                                       │   │
│  │  │  └──────────────┘  │                                       │   │
│  │  └────────────────────┘                                       │   │
│  └──────────────────────────────────────────────────────────────┘   │
└─────────────────────────────────────────────────────────────────────┘
```

---

## Key Features

### 1. Chess AI (3600+ Elo)
- Uses **Stockfish 19**, the world's strongest chess engine
- Has a **neural network fallback** when Stockfish is unavailable
- Provides real-time position evaluation
- Can suggest best moves with explanations

### 2. Tic-Tac-Toe AI (Unbeatable)
- Uses **Minimax algorithm** with alpha-beta pruning
- Mathematically proven to never lose
- Instant move calculation
- Evaluates all possible game outcomes

### 3. Chess.com Integration
- Browser overlay for Chess.com
- Shows best moves in real-time
- Auto-play capability with human-like delays
- Visual move highlighting

### 4. Minecraft-Themed UI
- Custom pixel-art styling
- Nostalgic gaming aesthetic
- Responsive design for all devices

---

## Learning Objectives

By studying this project, you will learn:

1. **Neural Network Design** - How to create dual-head networks
2. **Training Pipelines** - Dataset generation, training loops, validation
3. **Model Deployment** - Converting PyTorch to ONNX for production
4. **Game AI Algorithms** - Minimax, alpha-beta pruning, evaluation functions
5. **Full-Stack Development** - React frontend + Flask backend
6. **API Design** - RESTful endpoints, JSON communication
7. **Chess Programming** - FEN notation, UCI protocol, move generation

---

## Next Steps

Continue reading the documentation in order:

1. [Prerequisites](./01-PREREQUISITES.md) - What you need to install
2. [Understanding Chess AI](./02-UNDERSTANDING-CHESS-AI.md) - Theory and concepts
3. [Neural Network Architecture](./03-NEURAL-NETWORK-ARCHITECTURE.md) - Model design
4. [Dataset Generation](./04-DATASET-GENERATION.md) - Creating training data
5. [Model Training](./05-MODEL-TRAINING.md) - Training process
6. [Backend Architecture](./06-BACKEND-ARCHITECTURE.md) - Flask server
7. [Frontend Architecture](./07-FRONTEND-ARCHITECTURE.md) - Next.js app
8. [Tic-Tac-Toe Minimax](./08-TICTACTOE-MINIMAX.md) - Classical AI
9. [Chess.com Integration](./09-CHESSCOM-INTEGRATION.md) - Browser overlay
10. [Code Walkthrough](./10-CODE-WALKTHROUGH.md) - Line-by-line explanation
11. [Running the Project](./11-RUNNING-THE-PROJECT.md) - Execution guide
12. [Glossary](./GLOSSARY.md) - All terms explained
