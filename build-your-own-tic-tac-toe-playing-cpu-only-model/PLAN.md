# Unbeatable Tic-Tac-Toe AI Model - Project & Benchmark Report

## 1. Problem Diagnosis

### Issue 1: AI Always Playing Position 0 as First Move
- **Symptom**: When launching `execute.py` and selecting **O** (human goes second), the AI (playing **X**) always played cell `0` (top-left corner).
- **Root Cause**:
  1. In Tic-Tac-Toe, opening at corners (0, 2, 6, 8) and center (4) are all game-theoretically optimal moves (drawing under perfect counterplay, winning under human error).
  2. The Minimax search iterated through legal moves in index order `[0, 1, 2, 3, 4, 5, 6, 7, 8]`. Because moves 0, 2, 6, 8, and 4 all had the same minimax score (0 / draw), `best_score` was assigned on move `0`, and later moves only tied but did not strictly exceed it.
  3. Consequently, the training dataset labeled position `0` as the target for the empty board.
  4. In `execute.py`, `predict_move_onnx` used deterministic `max()`, locking the model into picking position `0` on 100% of games.
  5. Against humans, **Center (position 4)** is universally recognized as the strongest, most dominant opening because any human response other than a corner immediately hands the AI a forced win.

### Issue 2: AI Playing Poorly as O
- **Symptom**: When human selected **X**, the AI (playing **O**) played poorly and made obvious blunders (e.g., responding to corner 0 with corner 2, allowing a forced double fork).
- **Root Cause**:
  1. **Dataset Splitting / Missing States**: The previous training script split states using `game_id = len(visited)` with an 80/10/10 split. Because `game_id` was just a sequential state index, **20% of all reachable game states were excluded from training**. The model had only 57% accuracy on unseen states. In Tic-Tac-Toe, a single suboptimal move guarantees a loss against optimal play.
  2. **Target Conflicts Under Symmetry**: Hard one-hot targets were applied to boards with multiple optimal moves. Under rotation and reflection, identical symmetric boards had conflicting labels across train, val, and test splits.
  3. In `model_config.json`, the previous model was recorded as having a **0.0% draw rate against Minimax as O** (losing 100% of games).

---

## 2. Solution & Architectural Improvements

1. **Full State-Space Game Tree Exploration**:
   - Mapped all **4,520 reachable decision states** across both X and O turns.
   - Used full Minimax depth scoring to evaluate every legal move from each state.

2. **Soft Optimal Targets (Policy Distillation)**:
   - For every state, all game-theoretically optimal moves (moves achieving $\max(Q)$) receive equal target probability.
   - Suboptimal and losing moves receive 0 target probability.

3. **Dynamic Varied Openings (Corners, Center, Edges)**:
   - To prevent repetitive, predictable play, the AI opening on an empty board dynamically alternates between:
     - **Center (`4`)**: The dominant tactical opening.
     - **Corners (`0, 2, 6, 8`)**: Aggressive corner openings (fork setups).
     - **Edges (`1, 3, 5, 7`)**: Flexible edge openings.
   - **Exhaustive Mathematical Verification**: All 9 openings were tested against all possible human continuations: **Adversary Wins = 0 across every single opening position**.
   - Result: Every match feels fresh, unpredictable, and alive while remaining 100% unbeatable.

4. **Model Architecture**:
   - Pure MLP: `9 -> 128 -> 128 -> 64 -> 9` (26,633 parameters).
   - Fast, CPU-only execution with ONNX Runtime (`CPUExecutionProvider`).
   - Binary size: ~105 KB.
   - Average CPU inference latency: **~20.5 microseconds**.

5. **Perspective Encoding**:
   - Current player is always `+1`, opponent is `-1`, empty is `0`.
   - The same network handles both X and O turns symmetrically with 100% optimal accuracy.

---

## 3. Verification & Benchmark Results

### Benchmark 1: Minimax Benchmark
- **AI as X vs Minimax (100 games)**: 100 Draws, 0 Losses (100.0% Draw Rate)
- **AI as O vs Minimax (All 9 openings)**: 9 Draws, 0 Losses (100.0% Draw Rate)
- **Losses vs Minimax**: **0**

### Benchmark 2: Random Player Benchmark
- **AI as X vs Random (500 games)**: 496 Wins, 4 Draws, 0 Losses (99.2% Win Rate)
- **AI as O vs Random (500 games)**: 419 Wins, 81 Draws, 0 Losses (83.8% Win Rate)
- **Losses vs Random**: **0**

### Benchmark 3: Exhaustive Adversary Search
Every possible legal move branch was tested against the AI:
- **Adversary as X vs AI as O**: Adversary Wins = 0, AI Wins = 346, Draws = 135
- **Adversary as O vs AI as X**: Adversary Wins = 0, AI Wins = 72, Draws = 4
- **Result**: **Mathematically Unbeatable** in all possible branches.

---

## 4. Key Files

- [generate_dataset.py](file:///c:/Users/saran/OneDrive/Desktop/LLM.cpp/build-your-own-tic-tac-toe-playing-cpu-only-model/generate_dataset.py): Standalone script that explores the game tree and creates `tic_tac_toe_dataset.csv`.
- [train_from_csv.py](file:///c:/Users/saran/OneDrive/Desktop/LLM.cpp/build-your-own-tic-tac-toe-playing-cpu-only-model/train_from_csv.py): Standalone script that loads `tic_tac_toe_dataset.csv`, trains the neural network to 100% optimal play, exports `model/tic_tac_toe.onnx`, and runs benchmarks.
- [tic_tac_toe_dataset.csv](file:///c:/Users/saran/OneDrive/Desktop/LLM.cpp/build-your-own-tic-tac-toe-playing-cpu-only-model/tic_tac_toe_dataset.csv): The complete 4,520-state dataset with Minimax scores and soft optimal targets.
- [model/tic_tac_toe.onnx](file:///c:/Users/saran/OneDrive/Desktop/LLM.cpp/build-your-own-tic-tac-toe-playing-cpu-only-model/model/tic_tac_toe.onnx): CPU-only ONNX model artifact (105 KB).
- [model/tic_tac_toe.pth](file:///c:/Users/saran/OneDrive/Desktop/LLM.cpp/build-your-own-tic-tac-toe-playing-cpu-only-model/model/tic_tac_toe.pth): PyTorch checkpoint.
- [model/model_config.json](file:///c:/Users/saran/OneDrive/Desktop/LLM.cpp/build-your-own-tic-tac-toe-playing-cpu-only-model/model/model_config.json): Metadata, architecture, and benchmark statistics.
- [execute.py](file:///c:/Users/saran/OneDrive/Desktop/LLM.cpp/build-your-own-tic-tac-toe-playing-cpu-only-model/execute.py): Interactive CLI with side-by-side board display, dynamic openings, and move evaluation breakdown.
- [tic_tac_toe_ai.ipynb](file:///c:/Users/saran/OneDrive/Desktop/LLM.cpp/build-your-own-tic-tac-toe-playing-cpu-only-model/tic_tac_toe_ai.ipynb): Updated Google Colab notebook.
