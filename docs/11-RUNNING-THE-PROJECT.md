# Running the Project

Complete guide to setting up and running all components.

---

## Quick Start

```
┌─────────────────────────────────────────────────────────────────────────┐
│                        QUICK START SUMMARY                               │
│                                                                          │
│  1. Install dependencies                                                │
│     pip3 install torch onnxruntime flask flask-cors python-chess       │
│                 pandas numpy tqdm                                       │
│     cd frontend && npm install                                          │
│                                                                          │
│  2. Generate dataset (optional - for training)                          │
│     cd build-your-own-chess-playing-cpu-only-model                      │
│     python3 generate_dataset.py -n 5000                                 │
│                                                                          │
│  3. Train model (optional - for training)                               │
│     python3 train_model.py --lite --epochs 10                           │
│                                                                          │
│  4. Start backend server                                                │
│     python3 web_suggester.py                                            │
│                                                                          │
│  5. Start frontend (new terminal)                                       │
│     cd frontend && npm run dev                                          │
│                                                                          │
│  6. Open http://localhost:3000                                          │
└─────────────────────────────────────────────────────────────────────────┘
```

---

## Step-by-Step Setup

### 1. Clone/Navigate to Project

```bash
cd /path/to/unbeatablechessaimodel
```

### 2. Install Python Dependencies

```bash
# Create virtual environment (recommended)
python3 -m venv venv
source venv/bin/activate  # macOS/Linux
# or: venv\Scripts\activate  # Windows

# Install packages
pip3 install torch onnxruntime flask flask-cors python-chess pandas numpy tqdm
```

### 3. Install Node.js Dependencies

```bash
cd frontend
npm install
cd ..
```

### 4. Install Stockfish

**macOS:**
```bash
brew install stockfish
```

**Ubuntu/Linux:**
```bash
sudo apt install stockfish
```

**Windows:**
Download from https://stockfishchess.org/download/

---

## Running Components

### Backend Server (Required)

```bash
cd build-your-own-chess-playing-cpu-only-model
python3 web_suggester.py
```

**Expected output:**
```
============================================================
  CHESS AI WEB SERVER
============================================================
Initializing engines...
  ✓ Stockfish 19 loaded
  ✓ ONNX model loaded (or: ONNX not found, using Stockfish only)
  
Server running on http://localhost:5050
Press Ctrl+C to stop
============================================================
```

**Keep this running in its own terminal!**

### Frontend (Required)

Open a **new terminal**:

```bash
cd frontend
npm run dev
```

**Expected output:**
```
   ▲ Next.js 14.x.x
   - Local:        http://localhost:3000
   - Environments: .env.local

 ✓ Ready in 2.3s
```

### Access the Games

| URL | Game |
|-----|------|
| http://localhost:3000 | Home page |
| http://localhost:3000/chess | Play Chess vs AI |
| http://localhost:3000/tictactoe | Play Tic-Tac-Toe vs AI |
| http://localhost:3000/chesscom | Chess.com helper |

---

## Optional: Training Your Own Model

### Step 1: Generate Dataset

```bash
cd build-your-own-chess-playing-cpu-only-model

# Small dataset for testing (5,000 positions, ~4 min)
python3 generate_dataset.py -n 5000 -t 0.05

# Medium dataset (50,000 positions, ~1.5 hours)
python3 generate_dataset.py -n 50000 -t 0.1

# Large dataset (100,000 positions, ~3 hours)
python3 generate_dataset.py -n 100000 -t 0.1
```

### Step 2: Train Model

```bash
# Quick training with lite model (10 epochs, ~5 min)
python3 train_model.py --dataset chess_dataset.csv --lite --epochs 10

# Full training (50 epochs, ~30 min)
python3 train_model.py --dataset chess_dataset.csv --epochs 50 --batch-size 128
```

### Step 3: Verify Output

```bash
ls -la model/
# Should show:
# chess_model_best.pt   (~30-40 MB)
# chess_model.onnx      (~30-40 MB)
```

---

## Terminal Layout

Recommended terminal setup:

```
┌────────────────────────┬────────────────────────┐
│                        │                        │
│     TERMINAL 1         │     TERMINAL 2         │
│                        │                        │
│   Backend Server       │   Frontend Dev         │
│   python3 web_         │   npm run dev          │
│   suggester.py         │                        │
│                        │                        │
│   Shows API requests   │   Shows Next.js logs   │
│                        │                        │
└────────────────────────┴────────────────────────┘
```

---

## Verification Checklist

### Backend Health Check

```bash
curl http://localhost:5050/status
```

**Expected:**
```json
{
  "status": "ok",
  "stockfish": true,
  "onnx": true,
  "version": "1.0.0"
}
```

### Test Chess API

```bash
curl -X POST http://localhost:5050/suggest \
  -H "Content-Type: application/json" \
  -d '{"fen": "rnbqkbnr/pppppppp/8/8/8/8/PPPPPPPP/RNBQKBNR w KQkq - 0 1"}'
```

**Expected:**
```json
{
  "success": true,
  "move": "e2e4",
  "fen": "rnbqkbnr/pppppppp/8/8/8/8/PPPPPPPP/RNBQKBNR w KQkq - 0 1"
}
```

### Test Tic-Tac-Toe API

```bash
curl -X POST http://localhost:5050/tictactoe/move \
  -H "Content-Type: application/json" \
  -d '{"board": ["","","","","","","","",""], "player": "O"}'
```

**Expected:**
```json
{
  "success": true,
  "move": 4,
  "board": ["","","","","","","","",""]
}
```

---

## Common Issues & Solutions

### Port 5000 in Use (macOS)

**Problem:** `Address already in use: 5000`

**Solution:** We use port 5050, not 5000. If you edited the code, change back to 5050:
```python
app.run(host="0.0.0.0", port=5050)
```

### CORS Errors in Browser

**Problem:** `Access-Control-Allow-Origin` errors

**Solution:** Ensure Flask has CORS enabled:
```python
from flask_cors import CORS
CORS(app)
```

### "Module not found" Errors

**Problem:** `ModuleNotFoundError: No module named 'torch'`

**Solution:** 
```bash
# Make sure you're in the virtual environment
source venv/bin/activate

# Install missing package
pip3 install torch
```

### Stockfish Not Found

**Problem:** `FileNotFoundError: stockfish`

**Solution:**
```bash
# Check if installed
which stockfish

# Install if missing
brew install stockfish  # macOS
sudo apt install stockfish  # Ubuntu
```

### Frontend Won't Start

**Problem:** `npm ERR!` or dependencies missing

**Solution:**
```bash
cd frontend
rm -rf node_modules package-lock.json
npm install
```

### Board Flickering in React

**Problem:** Chess pieces flicker when moving

**Solution:** Use `useRef` instead of `useState` for Chess.js instance:
```tsx
// Bad
const [game, setGame] = useState(new Chess())

// Good
const gameRef = useRef(new Chess())
```

---

## Stopping Everything

### Stop Backend
Press `Ctrl+C` in the backend terminal

### Stop Frontend
Press `Ctrl+C` in the frontend terminal

### Deactivate Virtual Environment
```bash
deactivate
```

---

## Production Deployment

For deploying beyond localhost:

### Backend (Gunicorn)
```bash
pip install gunicorn
gunicorn -w 4 -b 0.0.0.0:5050 web_suggester:app
```

### Frontend (Next.js Build)
```bash
cd frontend
npm run build
npm start
```

---

## Performance Tips

### 1. Use GPU for Training (if available)
```python
device = "cuda" if torch.cuda.is_available() else "cpu"
```

### 2. Increase Stockfish Threads
```python
engine.configure({"Threads": 8, "Hash": 512})
```

### 3. Use Larger Dataset
More training data = better model accuracy

### 4. Pre-generate ONNX Model
ONNX inference is faster than PyTorch

---

## Next: [Glossary](./GLOSSARY.md)
