# Dataset Generation

This document explains how we create training data using Stockfish.

---

## Why We Need a Dataset

Neural networks learn from examples. For chess:
- **Input**: Board position (FEN notation)
- **Output 1**: Position evaluation (who's winning?)
- **Output 2**: Best move (what should we play?)

We use **Stockfish 19** (3600+ Elo) as our "teacher" to generate these examples.

---

## The Process

```
┌─────────────────────────────────────────────────────────────────┐
│                  DATASET GENERATION PIPELINE                     │
│                                                                  │
│  Step 1: Generate Random Positions                              │
│  ┌──────────────────────────────────────────────────────────┐   │
│  │  Start with empty board                                   │   │
│  │  Play random moves (1-80 moves)                          │   │
│  │  Save unique FEN positions                                │   │
│  │  Repeat until we have 50,000+ positions                  │   │
│  └──────────────────────────────────────────────────────────┘   │
│                            │                                     │
│                            ▼                                     │
│  Step 2: Evaluate with Stockfish                                │
│  ┌──────────────────────────────────────────────────────────┐   │
│  │  For each position:                                       │   │
│  │    → Send to Stockfish                                    │   │
│  │    → Get evaluation (centipawns)                         │   │
│  │    → Get best move (UCI format)                          │   │
│  │    → Save to dataset                                      │   │
│  └──────────────────────────────────────────────────────────┘   │
│                            │                                     │
│                            ▼                                     │
│  Step 3: Save as CSV                                            │
│  ┌──────────────────────────────────────────────────────────┐   │
│  │  chess_dataset.csv:                                       │   │
│  │  fen, evaluation, best_move, move_from, move_to          │   │
│  └──────────────────────────────────────────────────────────┘   │
└─────────────────────────────────────────────────────────────────┘
```

---

## Code Walkthrough

### File: `generate_dataset.py`

### Step 1: Generate Random Positions

```python
def generate_random_positions(num_positions: int, max_moves: int = 80) -> List[str]:
    """Generate diverse random chess positions by playing random games."""
    positions = set()  # Use set to avoid duplicates
    positions.add(chess.STARTING_FEN)  # Always include starting position
    
    while len(positions) < num_positions:
        board = chess.Board()  # New game
        num_moves = random.randint(1, max_moves)  # Random game length
        
        for _ in range(num_moves):
            legal_moves = list(board.legal_moves)
            if not legal_moves or board.is_game_over():
                break
            
            # 70% random moves, 30% interesting moves (captures/checks)
            if random.random() < 0.7:
                move = random.choice(legal_moves)
            else:
                captures = [m for m in legal_moves if board.is_capture(m)]
                checks = [m for m in legal_moves if board.gives_check(m)]
                interesting = captures + checks
                move = random.choice(interesting) if interesting else random.choice(legal_moves)
            
            board.push(move)
            
            # Save position if it's unique and game isn't over
            if not board.is_game_over() and board.fen() not in positions:
                positions.add(board.fen())
    
    return list(positions)[:num_positions]
```

**Why random moves?**
- Creates diverse positions (opening, middlegame, endgame)
- Captures and checks create tactical positions
- Avoids bias toward any particular opening

### Step 2: Evaluate with Stockfish

```python
def evaluate_position(
    engine: chess.engine.SimpleEngine,
    board: chess.Board,
    time_limit: float = 0.1  # 100ms per position
) -> Tuple[Optional[int], Optional[chess.Move]]:
    """Get Stockfish evaluation and best move."""
    
    # Analyze the position
    result = engine.analyse(board, chess.engine.Limit(time=time_limit))
    
    # Extract evaluation
    score = result["score"].white()  # From white's perspective
    
    if score.is_mate():
        # Checkmate scenarios
        mate_in = score.mate()
        eval_cp = 10000 if mate_in > 0 else -10000
    else:
        # Normal evaluation in centipawns
        eval_cp = score.score()
        eval_cp = max(-1500, min(1500, eval_cp))  # Clamp to [-1500, 1500]
    
    # Get the best move (first move of principal variation)
    best_move = result.get("pv", [None])[0]
    
    return eval_cp, best_move
```

**Understanding Centipawns:**
- 100 centipawns = 1 pawn advantage
- +300 = 3 pawn advantage (roughly a minor piece)
- +500 = Winning a rook
- +900 = Winning a queen
- +10000 = Checkmate coming

### Step 3: Create the Dataset

```python
def generate_dataset(
    num_positions: int = 50000,
    output_file: str = "chess_dataset.csv",
    stockfish_time: float = 0.1
) -> pd.DataFrame:
    """Generate the complete chess dataset."""
    
    # Find Stockfish
    stockfish_path = get_stockfish_path()
    engine = chess.engine.SimpleEngine.popen_uci(stockfish_path)
    
    # Configure Stockfish for speed
    engine.configure({
        "Threads": os.cpu_count() or 4,  # Use all CPU cores
        "Hash": 256  # 256 MB hash table
    })
    
    # Generate positions
    positions = generate_random_positions(num_positions)
    
    # Evaluate each position
    data = []
    for fen in tqdm(positions, desc="Evaluating positions"):
        board = chess.Board(fen)
        
        if board.is_game_over():
            continue
        
        eval_cp, best_move = evaluate_position(engine, board, stockfish_time)
        
        if eval_cp is not None and best_move is not None:
            # Normalize evaluation to [-1, +1]
            eval_normalized = eval_cp / 1500.0
            eval_normalized = max(-1.0, min(1.0, eval_normalized))
            
            data.append({
                "fen": fen,
                "evaluation": eval_normalized,
                "evaluation_cp": eval_cp,
                "best_move": best_move.uci(),
                "move_from": best_move.from_square,  # 0-63
                "move_to": best_move.to_square,      # 0-63
                "turn": "white" if board.turn else "black"
            })
    
    engine.quit()
    
    # Save to CSV
    df = pd.DataFrame(data)
    df.to_csv(output_file, index=False)
    
    return df
```

---

## Dataset Format

### CSV Columns

| Column | Type | Description | Example |
|--------|------|-------------|---------|
| `fen` | string | Board position | `rnbqkbnr/pppppppp/8/8/4P3/8/PPPP1PPP/RNBQKBNR b KQkq e3 0 1` |
| `evaluation` | float | Normalized score [-1, +1] | `0.35` |
| `evaluation_cp` | int | Centipawns [-1500, +1500] | `525` |
| `best_move` | string | UCI move notation | `e7e5` |
| `move_from` | int | Source square index [0-63] | `52` |
| `move_to` | int | Target square index [0-63] | `36` |
| `turn` | string | Who to move | `black` |

### Example Rows

```csv
fen,evaluation,evaluation_cp,best_move,move_from,move_to,turn
rnbqkbnr/pppppppp/8/8/8/8/PPPPPPPP/RNBQKBNR w KQkq - 0 1,0.2,30,e2e4,12,28,white
rnbqkbnr/pppppppp/8/8/4P3/8/PPPP1PPP/RNBQKBNR b KQkq e3 0 1,0.15,22,e7e5,52,36,black
r1bqkb1r/pppp1ppp/2n2n2/4p2Q/2B1P3/8/PPPP1PPP/RNB1K1NR w KQkq - 4 4,6.67,1000,h5f7,39,53,white
```

---

## Running Dataset Generation

### Basic Usage
```bash
cd build-your-own-chess-playing-cpu-only-model

python3 generate_dataset.py
```

### With Options
```bash
# Generate 100,000 positions with 0.2s analysis each
python3 generate_dataset.py \
    --num-positions 100000 \
    --time 0.2 \
    --output my_dataset.csv
```

### Command Line Arguments

| Argument | Short | Default | Description |
|----------|-------|---------|-------------|
| `--num-positions` | `-n` | 50000 | Number of positions |
| `--output` | `-o` | chess_dataset.csv | Output file |
| `--time` | `-t` | 0.1 | Seconds per position |

---

## Time Estimates

| Positions | Time/pos | Total Time |
|-----------|----------|------------|
| 5,000 | 0.05s | ~4 minutes |
| 10,000 | 0.1s | ~17 minutes |
| 50,000 | 0.1s | ~1.5 hours |
| 100,000 | 0.1s | ~3 hours |
| 100,000 | 0.2s | ~6 hours |

**Tip:** More analysis time = better quality data, but diminishing returns after 0.2s.

---

## Quality Considerations

### Position Diversity
- Random move selection creates variety
- Captures/checks bias toward tactical positions
- Mix of opening, middlegame, endgame

### Evaluation Quality
- Stockfish 19 is extremely accurate
- 0.1s analysis is sufficient for most positions
- Complex positions may need more time

### Dataset Size
- Minimum: 10,000 positions
- Recommended: 50,000-100,000 positions
- More data = better generalization

---

## Troubleshooting

### "Stockfish not found"
```bash
# Check if installed
which stockfish

# Install on macOS
brew install stockfish

# Install on Ubuntu
sudo apt install stockfish
```

### "No module named chess"
```bash
pip3 install python-chess
```

### Process seems stuck
- Stockfish may be slow on complex positions
- Press Ctrl+C to cancel and restart
- Try shorter analysis time (0.05s)

---

## Next: [Model Training](./05-MODEL-TRAINING.md)
