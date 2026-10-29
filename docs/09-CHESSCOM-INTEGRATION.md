# Chess.com Integration

This document explains the browser overlay that provides move suggestions on Chess.com.

---

## Overview

```
┌─────────────────────────────────────────────────────────────────────────┐
│                   CHESS.COM OVERLAY SYSTEM                               │
│                                                                          │
│  ┌───────────────────────────────────────────────────────────────────┐  │
│  │                      CHESS.COM (Browser)                          │  │
│  │  ┌─────────────────────────────────────────────────────────────┐  │  │
│  │  │  ┌─────────────────────┐                                    │  │  │
│  │  │  │                     │    ┌────────────────────────────┐  │  │  │
│  │  │  │    CHESS BOARD      │    │    OVERLAY PANEL           │  │  │  │
│  │  │  │    (DOM Elements)   │    │                            │  │  │  │
│  │  │  │                     │    │  Best Move: e2e4           │  │  │  │
│  │  │  │    ♜ ♞ ♝ ♛ ♚ ♝ ♞ ♜ │    │  [Get Suggestion]          │  │  │  │
│  │  │  │    ♟ ♟ ♟ ♟ ♟ ♟ ♟ ♟ │    │                            │  │  │  │
│  │  │  │                     │    │  Status: Ready              │  │  │  │
│  │  │  │    ♙ ♙ ♙ ♙ ♙ ♙ ♙ ♙ │    │                            │  │  │  │
│  │  │  │    ♖ ♘ ♗ ♕ ♔ ♗ ♘ ♖ │    └────────────────────────────┘  │  │  │
│  │  │  └─────────────────────┘                                    │  │  │
│  │  │            │                              ▲                  │  │  │
│  │  │            │                              │                  │  │  │
│  │  │            ▼                              │                  │  │  │
│  │  │    ┌─────────────────────────────────────────────────────┐  │  │  │
│  │  │    │              INJECTED JAVASCRIPT                    │  │  │  │
│  │  │    │  • Reads board state from DOM                       │  │  │  │
│  │  │    │  • Converts to FEN                                  │  │  │  │
│  │  │    │  • Calls backend API                                │  │  │  │
│  │  │    │  • Displays suggestion                              │  │  │  │
│  │  │    └─────────────────────────────────────────────────────┘  │  │  │
│  │  │                           │                                  │  │  │
│  │  └───────────────────────────┼──────────────────────────────────┘  │  │
│  │                              │                                      │  │
│  └──────────────────────────────┼──────────────────────────────────────┘  │
│                                 │                                         │
│                                 ▼                                         │
│                    ┌────────────────────────┐                            │
│                    │   FLASK SERVER         │                            │
│                    │   localhost:5050       │                            │
│                    │   POST /suggest        │                            │
│                    └────────────────────────┘                            │
└─────────────────────────────────────────────────────────────────────────┘
```

---

## How It Works

### 1. Reading the Board

Chess.com renders the board as HTML elements with CSS classes:

```html
<!-- Chess.com DOM structure -->
<div class="board">
  <div class="piece wr square-11"></div>  <!-- White Rook on a1 -->
  <div class="piece wn square-21"></div>  <!-- White Knight on b1 -->
  <div class="piece bp square-17"></div>  <!-- Black Pawn on a7 -->
  <!-- ... more pieces ... -->
</div>
```

**Class breakdown:**
- `wr` = White Rook
- `bn` = Black Knight  
- `wp` = White Pawn
- `square-XY` = File X, Rank Y (1-indexed)

### 2. Converting to FEN

```javascript
function getBoardFEN() {
    var pieces = document.querySelectorAll('.piece');
    var board = [];
    
    // Initialize 8x8 empty board
    for (var i = 0; i < 8; i++) {
        board[i] = ['', '', '', '', '', '', '', ''];
    }
    
    // Place each piece
    pieces.forEach(function(piece) {
        var classes = piece.className;
        
        // Extract piece type (e.g., 'wr', 'bp')
        var pieceMatch = classes.match(/\b([wb][prnbqk])\b/);
        if (!pieceMatch) return;
        
        // Extract square (e.g., 'square-11')
        var squareMatch = classes.match(/square-(\d)(\d)/);
        if (!squareMatch) return;
        
        var file = parseInt(squareMatch[1]) - 1;  // 0-7
        var rank = parseInt(squareMatch[2]) - 1;  // 0-7
        
        // Map piece code to FEN character
        var pieceCode = pieceMatch[1];
        var fenChar = pieceToFEN(pieceCode);
        
        board[7 - rank][file] = fenChar;
    });
    
    // Convert to FEN string
    return boardToFEN(board);
}
```

### 3. Calling the API

```javascript
function getSuggestion() {
    var fen = getBoardFEN();
    
    fetch('http://localhost:5050/suggest', {
        method: 'POST',
        headers: { 'Content-Type': 'application/json' },
        body: JSON.stringify({ fen: fen })
    })
    .then(function(response) { return response.json(); })
    .then(function(data) {
        if (data.success) {
            showMove(data.move);
        } else {
            showError(data.error);
        }
    })
    .catch(function(error) {
        showError('Server not running');
    });
}
```

---

## The Overlay Script

### File: `chesscom_overlay.js`

**Important:** Uses ES5 syntax (no template literals) for browser console compatibility.

### Complete Code

```javascript
(function() {
    // Piece mapping: Chess.com class → FEN character
    var PIECE_MAP = {
        'wp': 'P', 'wn': 'N', 'wb': 'B', 'wr': 'R', 'wq': 'Q', 'wk': 'K',
        'bp': 'p', 'bn': 'n', 'bb': 'b', 'br': 'r', 'bq': 'q', 'bk': 'k'
    };
    
    // Create overlay panel
    function createOverlay() {
        var panel = document.createElement('div');
        panel.id = 'chess-ai-overlay';
        panel.style.cssText = [
            'position: fixed',
            'top: 10px',
            'right: 10px',
            'background: #1a1a2e',
            'color: #00ff88',
            'padding: 15px',
            'border-radius: 8px',
            'font-family: monospace',
            'font-size: 14px',
            'z-index: 99999',
            'box-shadow: 0 4px 20px rgba(0,0,0,0.5)'
        ].join(';');
        
        panel.innerHTML = [
            '<div style="font-weight: bold; margin-bottom: 10px;">',
            '  Chess AI Assistant',
            '</div>',
            '<div id="ai-move" style="font-size: 18px; margin: 10px 0;">',
            '  Ready',
            '</div>',
            '<button id="ai-btn" style="',
            '  background: #00ff88;',
            '  color: #1a1a2e;',
            '  border: none;',
            '  padding: 8px 16px;',
            '  cursor: pointer;',
            '  border-radius: 4px;',
            '  font-weight: bold;',
            '">Get Move</button>',
            '<div id="ai-status" style="margin-top: 10px; font-size: 12px; opacity: 0.7;">',
            '</div>'
        ].join('');
        
        document.body.appendChild(panel);
        
        document.getElementById('ai-btn').addEventListener('click', getSuggestion);
    }
    
    // Read board from DOM
    function getBoardFEN() {
        var pieces = document.querySelectorAll('.piece');
        var board = [];
        
        for (var i = 0; i < 8; i++) {
            board[i] = ['', '', '', '', '', '', '', ''];
        }
        
        pieces.forEach(function(piece) {
            var classes = piece.className;
            
            var pieceMatch = classes.match(/\b([wb][prnbqk])\b/);
            var squareMatch = classes.match(/square-(\d)(\d)/);
            
            if (pieceMatch && squareMatch) {
                var file = parseInt(squareMatch[1]) - 1;
                var rank = parseInt(squareMatch[2]) - 1;
                var fenChar = PIECE_MAP[pieceMatch[1]];
                
                if (fenChar) {
                    board[7 - rank][file] = fenChar;
                }
            }
        });
        
        // Convert board array to FEN
        var fenRows = [];
        for (var r = 0; r < 8; r++) {
            var row = '';
            var empty = 0;
            
            for (var c = 0; c < 8; c++) {
                if (board[r][c] === '') {
                    empty++;
                } else {
                    if (empty > 0) {
                        row += empty;
                        empty = 0;
                    }
                    row += board[r][c];
                }
            }
            
            if (empty > 0) {
                row += empty;
            }
            
            fenRows.push(row);
        }
        
        // Add turn and castling (simplified)
        return fenRows.join('/') + ' w KQkq - 0 1';
    }
    
    // Get suggestion from server
    function getSuggestion() {
        var moveDiv = document.getElementById('ai-move');
        var statusDiv = document.getElementById('ai-status');
        
        moveDiv.textContent = 'Thinking...';
        statusDiv.textContent = '';
        
        var fen = getBoardFEN();
        
        fetch('http://localhost:5050/suggest', {
            method: 'POST',
            headers: { 'Content-Type': 'application/json' },
            body: JSON.stringify({ fen: fen })
        })
        .then(function(response) {
            return response.json();
        })
        .then(function(data) {
            if (data.success) {
                var move = data.move;
                var from = move.substring(0, 2);
                var to = move.substring(2, 4);
                moveDiv.textContent = from.toUpperCase() + ' -> ' + to.toUpperCase();
                statusDiv.textContent = 'Stockfish suggestion';
            } else {
                moveDiv.textContent = 'No move';
                statusDiv.textContent = data.error || 'Error';
            }
        })
        .catch(function(error) {
            moveDiv.textContent = 'Error';
            statusDiv.textContent = 'Is server running on :5050?';
        });
    }
    
    // Initialize
    createOverlay();
    console.log('Chess AI Overlay loaded!');
})();
```

---

## Usage Instructions

### Step 1: Start the Backend Server
```bash
cd build-your-own-chess-playing-cpu-only-model
python3 web_suggester.py
```

### Step 2: Open Chess.com Game
1. Go to https://www.chess.com
2. Start a game (vs computer or analysis board)

### Step 3: Inject the Script
1. Open browser Developer Tools (F12 or Cmd+Opt+I)
2. Go to Console tab
3. Paste the entire script and press Enter

### Step 4: Use the Overlay
- Click "Get Move" button
- Move suggestion appears
- Make the suggested move on the board

---

## Limitations

### What the Overlay Cannot Know

| Information | Status | Workaround |
|-------------|--------|------------|
| Whose turn | Guessed as White | Manual check |
| Castling rights | Assumed all | May suggest illegal castle |
| En passant | Not detected | Manual check |
| Move history | Not available | N/A |

### Why These Limitations?

Chess.com doesn't expose game state in an easily accessible way. The overlay reads only visual piece positions, not the full game state.

---

## Alternative: Our Frontend

For full accuracy, use our Next.js frontend:
- Complete game state tracking
- Proper move validation
- No limitations

```
http://localhost:3000/chess
```

---

## Security Notes

### For Educational Use Only

This overlay is for:
- ✅ Learning and practice
- ✅ Post-game analysis
- ✅ Understanding engine suggestions

**Not for:**
- ❌ Cheating in rated games
- ❌ Tournaments
- ❌ Prize money games

Chess.com's fair play system can detect unusual play patterns.

---

## Troubleshooting

### "Server not running"
- Ensure `python3 web_suggester.py` is running
- Check it's on port 5050

### "No pieces found"
- Make sure you're on a game page
- Board must be visible on screen

### Script doesn't paste
- Use ES5 syntax (no backticks)
- Copy entire script including `(function() {` and `})();`

### CORS errors
- Backend must have CORS enabled
- Our server includes `CORS(app)` by default

---

## Next: [Code Walkthrough](./10-CODE-WALKTHROUGH.md)
