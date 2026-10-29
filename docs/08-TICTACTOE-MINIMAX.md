# Tic-Tac-Toe Minimax Algorithm

This document explains the AI behind the unbeatable Tic-Tac-Toe player.

---

## Why Minimax?

Tic-Tac-Toe is a **solved game** - with perfect play, the result is always a draw. The Minimax algorithm finds the perfect move by exploring all possible futures.

```
┌─────────────────────────────────────────────────────────────────────┐
│                 TIC-TAC-TOE COMPLEXITY                               │
│                                                                      │
│  Total possible games:     255,168                                  │
│  Unique positions:         5,478                                    │
│  Max game length:          9 moves                                  │
│                                                                      │
│  ✓ Small enough to solve completely                                │
│  ✓ No heuristics needed - can check every outcome                  │
│  ✓ Minimax finds PERFECT play                                      │
└─────────────────────────────────────────────────────────────────────┘
```

---

## The Minimax Concept

**Core Idea:** 
- Assume your opponent plays perfectly
- Maximize your minimum gain (hence "minimax")

```
┌─────────────────────────────────────────────────────────────────────┐
│                    MINIMAX PRINCIPLE                                 │
│                                                                      │
│  You (Maximizer): Want to get highest score                         │
│  Opponent (Minimizer): Wants to get lowest score                    │
│                                                                      │
│  Score System:                                                       │
│    +10 = You win                                                    │
│    -10 = Opponent wins                                              │
│      0 = Draw                                                       │
│                                                                      │
│  At each level:                                                      │
│    Your turn → Pick move with MAXIMUM score                         │
│    Their turn → Pick move with MINIMUM score (they're trying to win)│
└─────────────────────────────────────────────────────────────────────┘
```

---

## Visual Example

Let's trace through a simple position:

```
Current Board (X's turn):

    X │ O │ X
   ───┼───┼───
      │ O │  
   ───┼───┼───
      │   │  

Available moves: 3, 5, 6, 7, 8 (indices)
```

### Game Tree

```
                         Current Position
                          X│O│X
                           │O│
                           │ │
                              │
        ┌──────────┬──────────┼──────────┬──────────┐
        ▼          ▼          ▼          ▼          ▼
      Move 3     Move 5     Move 6     Move 7     Move 8
      
      X│O│X      X│O│X      X│O│X      X│O│X      X│O│X
      X│O│        │O│X       │O│        │O│        │O│
       │ │        │ │       X│ │        │X│        │ │X
       
       │          │          │          │          │
       ▼          ▼          ▼          ▼          ▼
    (O moves)  (O moves)  (O moves)  (O moves)  (O moves)
       │          │          │          │          │
       ▼          ▼          ▼          ▼          ▼
    ... continues until win/draw ...
```

---

## The Algorithm

### File: `tictactoe_ai.py`

### Step 1: Define Winning Conditions

```python
WINNING_COMBINATIONS = [
    [0, 1, 2],  # Top row
    [3, 4, 5],  # Middle row
    [6, 7, 8],  # Bottom row
    [0, 3, 6],  # Left column
    [1, 4, 7],  # Middle column
    [2, 5, 8],  # Right column
    [0, 4, 8],  # Diagonal \
    [2, 4, 6],  # Diagonal /
]
```

### Step 2: Check for Winner

```python
def check_winner(board: List[str]) -> Optional[str]:
    """Check if there's a winner. Returns 'X', 'O', or None."""
    for combo in WINNING_COMBINATIONS:
        a, b, c = combo
        if board[a] == board[b] == board[c] and board[a] != "":
            return board[a]
    return None
```

### Step 3: Minimax Function

```python
def minimax(
    board: List[str],
    depth: int,
    is_maximizing: bool,
    ai_player: str
) -> int:
    """
    Recursively evaluate the board.
    
    Args:
        board: Current board state
        depth: How deep in the tree (for tie-breaking)
        is_maximizing: True if it's AI's turn
        ai_player: Which symbol AI plays ("X" or "O")
    
    Returns:
        Score: +10 (AI wins), -10 (human wins), 0 (draw)
    """
    human_player = "O" if ai_player == "X" else "X"
    
    # Check terminal states
    winner = check_winner(board)
    
    if winner == ai_player:
        return 10 - depth  # Prefer faster wins
    elif winner == human_player:
        return depth - 10  # Slower losses are "better"
    elif "" not in board:
        return 0  # Draw
    
    # Recursive exploration
    if is_maximizing:
        # AI's turn: maximize score
        best_score = float("-inf")
        
        for i in range(9):
            if board[i] == "":
                board[i] = ai_player  # Try this move
                score = minimax(board, depth + 1, False, ai_player)
                board[i] = ""  # Undo move
                best_score = max(best_score, score)
        
        return best_score
    
    else:
        # Human's turn: minimize score
        best_score = float("inf")
        
        for i in range(9):
            if board[i] == "":
                board[i] = human_player  # Try this move
                score = minimax(board, depth + 1, True, ai_player)
                board[i] = ""  # Undo move
                best_score = min(best_score, score)
        
        return best_score
```

### Step 4: Find Best Move

```python
def get_best_move(board: List[str], ai_player: str = "O") -> Optional[int]:
    """
    Find the optimal move for the AI.
    
    Args:
        board: Current board state (list of 9: "X", "O", or "")
        ai_player: Which symbol AI plays
    
    Returns:
        Index 0-8 of the best move, or None if no moves
    """
    best_score = float("-inf")
    best_move = None
    
    for i in range(9):
        if board[i] == "":
            # Try this move
            board[i] = ai_player
            score = minimax(board, 0, False, ai_player)
            board[i] = ""  # Undo
            
            if score > best_score:
                best_score = score
                best_move = i
    
    return best_move
```

---

## Alpha-Beta Pruning

**Optimization:** Skip branches that can't affect the final decision.

```
┌─────────────────────────────────────────────────────────────────────┐
│                    ALPHA-BETA PRUNING                                │
│                                                                      │
│  Alpha (α): Best score Maximizer can guarantee                     │
│  Beta (β): Best score Minimizer can guarantee                      │
│                                                                      │
│  If α >= β, stop searching (prune remaining branches)              │
│                                                                      │
│  Example:                                                            │
│  ┌───────────────────────────────────────────────────────────────┐  │
│  │                                                               │  │
│  │        MAX (you)                                              │  │
│  │        α=-∞                                                   │  │
│  │       /    \                                                  │  │
│  │      /      \                                                 │  │
│  │   MIN        MIN                                              │  │
│  │   β=+∞       β=+∞                                             │  │
│  │   /\          /\                                              │  │
│  │  3  5        2  ?  ← Don't need to check!                    │  │
│  │                      We know MIN will pick ≤2                 │  │
│  │                      But MAX already has 3                    │  │
│  │                      So MAX won't pick this branch            │  │
│  └───────────────────────────────────────────────────────────────┘  │
└─────────────────────────────────────────────────────────────────────┘
```

### Implementation

```python
def minimax_alpha_beta(
    board: List[str],
    depth: int,
    alpha: float,
    beta: float,
    is_maximizing: bool,
    ai_player: str
) -> int:
    """Minimax with alpha-beta pruning."""
    human_player = "O" if ai_player == "X" else "X"
    
    # Terminal state checks (same as before)
    winner = check_winner(board)
    if winner == ai_player:
        return 10 - depth
    elif winner == human_player:
        return depth - 10
    elif "" not in board:
        return 0
    
    if is_maximizing:
        best_score = float("-inf")
        
        for i in range(9):
            if board[i] == "":
                board[i] = ai_player
                score = minimax_alpha_beta(
                    board, depth + 1, alpha, beta, False, ai_player
                )
                board[i] = ""
                
                best_score = max(best_score, score)
                alpha = max(alpha, score)
                
                if beta <= alpha:
                    break  # Prune!
        
        return best_score
    
    else:
        best_score = float("inf")
        
        for i in range(9):
            if board[i] == "":
                board[i] = human_player
                score = minimax_alpha_beta(
                    board, depth + 1, alpha, beta, True, ai_player
                )
                board[i] = ""
                
                best_score = min(best_score, score)
                beta = min(beta, score)
                
                if beta <= alpha:
                    break  # Prune!
        
        return best_score
```

---

## Traced Example

Let's trace minimax on this position:

```
Board (O's turn, AI is O):

    X │ O │ X
   ───┼───┼───
    X │ O │ O
   ───┼───┼───
      │   │ X

Available: positions 6, 7
```

### Trace:

```
get_best_move(board, "O")
│
├── Try move 6 (bottom-left)
│   board = [X,O,X,X,O,O,O,,X]
│   │
│   └── check_winner() → "O" wins! (0,3,6 column)
│       score = 10 - 0 = 10
│
├── Try move 7 (bottom-middle)
│   board = [X,O,X,X,O,O,,O,X]
│   │
│   └── check_winner() → No winner yet
│       │
│       └── X plays at 6 (only option)
│           board = [X,O,X,X,O,O,X,O,X]
│           │
│           └── check_winner() → No winner, board full
│               score = 0 (draw)
│
│   score from this branch = 0

Results:
  Move 6: score 10 (WIN!)
  Move 7: score 0 (draw)

Best move = 6 (highest score)
```

---

## Why It's Unbeatable

```
┌─────────────────────────────────────────────────────────────────────┐
│                  MINIMAX GUARANTEES                                  │
│                                                                      │
│  1. Explores ALL possible games                                     │
│     → No scenario is missed                                         │
│                                                                      │
│  2. Assumes optimal opponent                                        │
│     → Prepared for best possible defense                            │
│                                                                      │
│  3. Maximizes worst-case outcome                                    │
│     → If win exists, it finds it                                    │
│     → If only draws exist, it draws                                 │
│     → Never loses to suboptimal play                                │
│                                                                      │
│  Result: AI never loses, wins when possible                         │
└─────────────────────────────────────────────────────────────────────┘
```

---

## Performance

### Without Alpha-Beta
```
Empty board: ~549,946 nodes explored
First move: ~59,000+ calls
```

### With Alpha-Beta
```
Empty board: ~18,297 nodes explored (97% reduction!)
First move: ~2,000 calls
```

### Time Complexity

| Optimization | Time | Nodes Explored |
|--------------|------|----------------|
| No pruning | O(b^d) | ~550K |
| Alpha-Beta | O(b^(d/2)) | ~18K |
| + Opening Book | O(1) first moves | ~5K avg |

Where b = branching factor (~5), d = depth (up to 9)

---

## Strategy Insights

### Opening Moves (if X goes first)

```
Best first moves (as X):
1. Center (4) - Most winning paths
2. Corners (0,2,6,8) - Good control
3. Edges (1,3,5,7) - Weakest

   0 │ 1 │ 2
  ───┼───┼───
   3 │ 4 │ 5
  ───┼───┼───
   6 │ 7 │ 8
```

### Responses (if O goes second)

```
If X plays center:
  → O must play corner (draw)

If X plays corner:
  → O must play center (draw)

If X plays edge:
  → O plays center, then can win!
```

---

## Next: [Chess.com Integration](./09-CHESSCOM-INTEGRATION.md)
