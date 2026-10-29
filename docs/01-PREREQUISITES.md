# Prerequisites

Before running this project, you need to install several tools and dependencies.

---

## 1. Python Installation

### What is Python?
Python is a high-level programming language. We use it for:
- Neural network training (PyTorch)
- Backend server (Flask)
- Chess engine integration

### Install Python 3.10+

**macOS:**
```bash
brew install python@3.11
```

**Ubuntu/Linux:**
```bash
sudo apt update
sudo apt install python3.11 python3.11-venv python3-pip
```

**Windows:**
Download from https://python.org/downloads/

### Verify Installation
```bash
python3 --version
# Output: Python 3.11.x
```

---

## 2. Node.js Installation

### What is Node.js?
Node.js is a JavaScript runtime. We use it for:
- Running the Next.js frontend
- Package management with npm

### Install Node.js 18+

**macOS:**
```bash
brew install node
```

**Ubuntu/Linux:**
```bash
curl -fsSL https://deb.nodesource.com/setup_20.x | sudo -E bash -
sudo apt install nodejs
```

**Windows:**
Download from https://nodejs.org/

### Verify Installation
```bash
node --version
# Output: v20.x.x

npm --version
# Output: 10.x.x
```

---

## 3. Stockfish Installation

### What is Stockfish?
Stockfish is the world's strongest open-source chess engine with an Elo rating of 3600+. We use it to:
- Generate training data (evaluating chess positions)
- Provide best move suggestions in real-time

### Install Stockfish 19

**macOS:**
```bash
brew install stockfish
```

**Ubuntu/Linux:**
```bash
sudo apt install stockfish
```

**Windows:**
1. Download from https://stockfishchess.org/download/
2. Extract to a folder
3. Add to PATH or specify path in code

### Verify Installation
```bash
stockfish
# Type 'uci' and press Enter
# Should output: id name Stockfish 19
# Type 'quit' to exit
```

---

## 4. Python Dependencies

### What are these packages?

| Package | Purpose |
|---------|---------|
| `torch` | PyTorch - Neural network library |
| `onnxruntime` | ONNX - Fast model inference |
| `flask` | Web server framework |
| `flask-cors` | Enable cross-origin requests |
| `python-chess` | Chess logic and Stockfish interface |
| `pandas` | Data manipulation (CSV files) |
| `numpy` | Numerical computing |
| `tqdm` | Progress bars |

### Install All Dependencies
```bash
cd build-your-own-chess-playing-cpu-only-model

pip3 install torch onnxruntime flask flask-cors python-chess pandas numpy tqdm
```

Or create a virtual environment (recommended):
```bash
python3 -m venv venv
source venv/bin/activate  # macOS/Linux
# or: venv\Scripts\activate  # Windows

pip install torch onnxruntime flask flask-cors python-chess pandas numpy tqdm
```

---

## 5. Node.js Dependencies

### What are these packages?

| Package | Purpose |
|---------|---------|
| `next` | Next.js framework |
| `react` | UI library |
| `typescript` | Type-safe JavaScript |
| `tailwindcss` | Utility CSS framework |
| `chess.js` | Chess logic in browser |
| `react-chessboard` | Chess board component |

### Install All Dependencies
```bash
cd frontend

npm install
```

This reads `package.json` and installs all required packages.

---

## 6. Verify Everything Works

### Test Python Setup
```bash
cd build-your-own-chess-playing-cpu-only-model

python3 -c "
import torch
import chess
import flask
print('PyTorch:', torch.__version__)
print('Chess:', chess.__version__)
print('Flask:', flask.__version__)
print('All Python dependencies OK!')
"
```

### Test Stockfish
```bash
python3 -c "
import chess.engine
import shutil

path = shutil.which('stockfish')
if path:
    engine = chess.engine.SimpleEngine.popen_uci(path)
    print('Stockfish working at:', path)
    engine.quit()
else:
    print('Stockfish not found!')
"
```

### Test Frontend
```bash
cd frontend

npm run dev
# Open http://localhost:3000 in browser
```

---

## Summary Checklist

- [ ] Python 3.10+ installed
- [ ] Node.js 18+ installed
- [ ] Stockfish 19 installed
- [ ] Python packages installed (torch, flask, chess, etc.)
- [ ] Node packages installed (npm install)
- [ ] Stockfish accessible from command line

---

## Troubleshooting

### "command not found: python3"
- Ensure Python is in your PATH
- Try `python` instead of `python3`

### "No module named torch"
- Ensure you activated your virtual environment
- Run `pip3 install torch` again

### "Stockfish not found"
- Install Stockfish using your package manager
- Or specify full path in the code

### "npm ERR! code ENOENT"
- Make sure you're in the `frontend/` directory
- Run `npm install` to download dependencies

---

## Next: [Understanding Chess AI](./02-UNDERSTANDING-CHESS-AI.md)
