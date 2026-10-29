# Understanding Chess AI

This document explains the fundamental concepts behind chess-playing AI systems.

---

## The Challenge of Chess

Chess is a **perfect information game** - both players can see the entire board. However, it's computationally intractable to solve completely because:

- **Average 35 legal moves** per position
- **Average game length: 40 moves** each side
- **Total possible games: 10^120** (Shannon number)
- **More than atoms in the observable universe!**

---

## Two Approaches to Chess AI

### 1. Traditional Approach (Stockfish)
**Search + Evaluation**

```
┌─────────────────────────────────────────────────────┐
│                   STOCKFISH APPROACH                 │
│                                                      │
│   Current Position                                   │
│         │                                            │
│         ▼                                            │
│   ┌─────────────┐                                    │
│   │   Generate  │                                    │
│   │ All Legal   │                                    │
│   │   Moves     │                                    │
│   └──────┬──────┘                                    │
│          │                                           │
│          ▼                                           │
│   ┌─────────────┐     ┌─────────────┐               │
│   │   Search    │◄────│ Evaluation  │               │
│   │   Tree      │────►│  Function   │               │
│   │  (Minimax)  │     │ (Heuristic) │               │
│   └──────┬──────┘     └─────────────┘               │
│          │                                           │
│          ▼                                           │
│   ┌─────────────┐                                    │
│   │ Best Move   │                                    │
│   └─────────────┘                                    │
└─────────────────────────────────────────────────────┘
```

**Key Components:**
- **Minimax Algorithm**: Assume opponent plays perfectly
- **Alpha-Beta Pruning**: Skip obviously bad moves
- **Evaluation Function**: Score positions (material, king safety, etc.)
- **Depth Search**: Look ahead 20-30+ moves

### 2. Neural Network Approach (AlphaZero/Our Model)
**Learn from Examples**

```
┌─────────────────────────────────────────────────────┐
│              NEURAL NETWORK APPROACH                 │
│                                                      │
│   Current Position (FEN)                            │
│         │                                            │
│         ▼                                            │
│   ┌─────────────┐                                    │
│   │  Convert to │                                    │
│   │   Tensor    │  12 channels × 8 × 8              │
│   │  (12×8×8)   │                                    │
│   └──────┬──────┘                                    │
│          │                                           │
│          ▼                                           │
│   ┌─────────────────────────────────────┐           │
│   │       NEURAL NETWORK                 │           │
│   │  ┌────────────────────────────────┐ │           │
│   │  │     Convolutional Layers       │ │           │
│   │  │     (Pattern Recognition)      │ │           │
│   │  └─────────────┬──────────────────┘ │           │
│   │                │                     │           │
│   │     ┌──────────┴──────────┐         │           │
│   │     ▼                     ▼         │           │
│   │  ┌────────┐         ┌──────────┐   │           │
│   │  │ VALUE  │         │  POLICY  │   │           │
│   │  │ HEAD   │         │   HEAD   │   │           │
│   │  │ (-1,+1)│         │  (4096)  │   │           │
│   │  └────────┘         └──────────┘   │           │
│   └─────────────────────────────────────┘           │
│          │                     │                     │
│          ▼                     ▼                     │
│   "Position is      "Best moves are               │
│    +0.5 for white"   e2e4, d2d4, g1f3"            │
└─────────────────────────────────────────────────────┘
```

---

## Key Chess AI Concepts

### 1. Position Evaluation

**What is it?**
Assigning a numerical score to a chess position.

**Example:**
- `+1.5` = White is winning by ~1.5 pawns
- `-2.0` = Black is winning by ~2 pawns
- `0.0` = Equal position
- `M5` = Checkmate in 5 moves

**Factors considered:**
- **Material**: Piece values (Q=9, R=5, B=3, N=3, P=1)
- **King Safety**: Is the king protected?
- **Pawn Structure**: Doubled pawns, isolated pawns
- **Piece Activity**: Are pieces on good squares?
- **Control of Center**: d4, d5, e4, e5 squares

### 2. FEN Notation

**What is FEN?**
Forsyth-Edwards Notation - a standard way to describe a chess position.

**Example:**
```
rnbqkbnr/pppppppp/8/8/8/8/PPPPPPPP/RNBQKBNR w KQkq - 0 1
```

**Breaking it down:**
```
rnbqkbnr/pppppppp/8/8/8/8/PPPPPPPP/RNBQKBNR
│                                          │
└──────────────────────────────────────────┘
                    │
              Piece Placement
              (rank 8 to rank 1)
              
Lowercase = Black pieces (r=rook, n=knight, etc.)
Uppercase = White pieces (R=Rook, N=Knight, etc.)
Numbers = Empty squares

w        = White to move (b = Black to move)
KQkq     = Castling rights (K=White kingside, q=Black queenside)
-        = En passant square (- = none)
0        = Halfmove clock (for 50-move rule)
1        = Fullmove number
```

### 3. UCI Protocol

**What is UCI?**
Universal Chess Interface - communication protocol between chess GUIs and engines.

**Example communication:**
```
GUI → Engine:  position fen rnbqkbnr/pppppppp/8/8/8/8/PPPPPPPP/RNBQKBNR w KQkq - 0 1
GUI → Engine:  go depth 20
Engine → GUI:  info depth 20 score cp 35 pv e2e4 e7e5 g1f3
Engine → GUI:  bestmove e2e4
```

**Key commands:**
- `uci` - Initialize engine
- `position fen <fen>` - Set position
- `go depth N` - Search to depth N
- `bestmove <move>` - Engine's best move

### 4. Move Representation

**UCI Format:**
```
e2e4   = Pawn from e2 to e4
g1f3   = Knight from g1 to f3
e7e8q  = Pawn promotion to queen
e1g1   = Kingside castling (King e1 to g1)
```

**Square Indices (0-63):**
```
56 57 58 59 60 61 62 63   ← Rank 8 (a8-h8)
48 49 50 51 52 53 54 55   ← Rank 7
40 41 42 43 44 45 46 47   ← Rank 6
32 33 34 35 36 37 38 39   ← Rank 5
24 25 26 27 28 29 30 31   ← Rank 4
16 17 18 19 20 21 22 23   ← Rank 3
 8  9 10 11 12 13 14 15   ← Rank 2
 0  1  2  3  4  5  6  7   ← Rank 1 (a1-h1)
 a  b  c  d  e  f  g  h
```

---

## Why Two Heads?

Our neural network has **two output heads**:

### Value Head
**Purpose:** "Who is winning?"
- Single number from -1 to +1
- Trained with MSE loss against Stockfish evaluation
- Quick position assessment

### Policy Head  
**Purpose:** "What are the best moves?"
- 4096 outputs (64 from-squares × 64 to-squares)
- Trained with cross-entropy loss against Stockfish's best move
- Guides move selection

```
Input: Board Position (12×8×8)
              │
              ▼
     ┌─────────────────┐
     │  Shared Layers  │  ← Learn chess patterns
     │  (Convolutions) │
     └────────┬────────┘
              │
     ┌────────┴────────┐
     │                 │
     ▼                 ▼
┌─────────┐      ┌──────────┐
│  VALUE  │      │  POLICY  │
│  HEAD   │      │   HEAD   │
│         │      │          │
│ Output: │      │ Output:  │
│ 1 value │      │ 4096     │
│ (-1,+1) │      │ probs    │
└─────────┘      └──────────┘
```

---

## Comparison: Stockfish vs Neural Network

| Aspect | Stockfish | Neural Network |
|--------|-----------|----------------|
| **Strength** | 3600+ Elo | ~2000-2500 Elo |
| **Speed** | Fast search | Instant inference |
| **Requirements** | CPU only | CPU (ONNX) |
| **Explainability** | Evaluation terms | Black box |
| **Training** | Hand-crafted | Learned from data |
| **Size** | ~5MB | ~30MB |

**Our Strategy:**
Use Stockfish as primary engine for maximum strength, with neural network as fallback.

---

## Next: [Neural Network Architecture](./03-NEURAL-NETWORK-ARCHITECTURE.md)
