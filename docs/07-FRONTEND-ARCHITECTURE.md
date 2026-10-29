# Frontend Architecture

This document explains the Next.js frontend with Minecraft-themed UI.

---

## Technology Stack

```
┌─────────────────────────────────────────────────────────────────────────┐
│                      FRONTEND STACK                                      │
│                                                                          │
│  ┌───────────────────────────────────────────────────────────────────┐  │
│  │                         Next.js 14+                                │  │
│  │              (React Framework with App Router)                     │  │
│  └───────────────────────────────────────────────────────────────────┘  │
│                                                                          │
│  ┌─────────────────────┐  ┌─────────────────────┐  ┌─────────────────┐  │
│  │     React 18        │  │    TypeScript       │  │  Tailwind CSS   │  │
│  │  (UI Components)    │  │  (Type Safety)      │  │   (Styling)     │  │
│  └─────────────────────┘  └─────────────────────┘  └─────────────────┘  │
│                                                                          │
│  ┌─────────────────────┐  ┌─────────────────────┐                       │
│  │    chess.js         │  │  react-chessboard   │                       │
│  │  (Chess Logic)      │  │  (Board UI)         │                       │
│  └─────────────────────┘  └─────────────────────┘                       │
│                                                                          │
│  ┌───────────────────────────────────────────────────────────────────┐  │
│  │                    Minecraft Theme                                 │  │
│  │  Custom fonts, pixelated styling, block-style components          │  │
│  └───────────────────────────────────────────────────────────────────┘  │
└─────────────────────────────────────────────────────────────────────────┘
```

---

## Project Structure

```
frontend/
├── src/
│   ├── app/
│   │   ├── layout.tsx       # Root layout (shared across all pages)
│   │   ├── page.tsx         # Home page (/)
│   │   ├── globals.css      # Global styles + Minecraft theme
│   │   ├── chess/
│   │   │   └── page.tsx     # Chess game (/chess)
│   │   ├── tictactoe/
│   │   │   └── page.tsx     # Tic-Tac-Toe game (/tictactoe)
│   │   └── chesscom/
│   │       └── page.tsx     # Chess.com helper (/chesscom)
│   └── components/          # Reusable components (if any)
├── public/
│   └── fonts/               # Minecraft font files
├── package.json
├── tailwind.config.ts
├── tsconfig.json
└── next.config.js
```

---

## Key Concepts

### Next.js App Router

**What is App Router?**
New routing system in Next.js 13+. Each folder in `app/` becomes a route.

```
app/
├── page.tsx          → /
├── chess/
│   └── page.tsx      → /chess
├── tictactoe/
│   └── page.tsx      → /tictactoe
└── chesscom/
    └── page.tsx      → /chesscom
```

### Server vs Client Components

```tsx
// SERVER COMPONENT (default)
// Runs on server, no interactivity
export default function Page() {
  return <div>Static content</div>
}

// CLIENT COMPONENT
// Runs in browser, has state/effects
"use client"  // <-- This directive is required!

import { useState } from "react"

export default function Page() {
  const [count, setCount] = useState(0)
  return <button onClick={() => setCount(c => c + 1)}>{count}</button>
}
```

Our game pages use `"use client"` because they need:
- State management (useState)
- Side effects (useEffect)
- Event handlers (onClick)
- Browser APIs (fetch)

---

## Chess Game Page

### File: `src/app/chess/page.tsx`

### Component Structure

```tsx
"use client"

import { useState, useCallback, useRef } from "react"
import { Chess } from "chess.js"
import { Chessboard } from "react-chessboard"

export default function ChessPage() {
  // State
  const [fen, setFen] = useState(new Chess().fen())
  const [isThinking, setIsThinking] = useState(false)
  const [gameStatus, setGameStatus] = useState("")
  
  // Ref to prevent re-renders
  const gameRef = useRef(new Chess())
  
  // Event handlers
  const onDrop = useCallback(/* ... */)
  const getAiMove = useCallback(/* ... */)
  const resetGame = useCallback(/* ... */)
  
  return (
    <div className="minecraft-container">
      {/* Game board */}
      <Chessboard options={{ position: fen, onPieceDrop: onDrop }} />
      
      {/* Controls */}
      <button onClick={resetGame}>New Game</button>
      
      {/* Status */}
      <div>{gameStatus}</div>
    </div>
  )
}
```

### Managing Chess State

**Problem:** React re-renders when state changes. Chessboard re-renders can cause flickering.

**Solution:** Use `useRef` for the Chess.js game object.

```tsx
// BAD: Creates new game on every render
const [game, setGame] = useState(new Chess())

// GOOD: Ref persists across renders without triggering re-render
const gameRef = useRef(new Chess())

// Access the game
const game = gameRef.current

// Update FEN separately to trigger UI update
const [fen, setFen] = useState(game.fen())
```

### Handling Piece Drops

```tsx
const onDrop = useCallback((sourceSquare: string, targetSquare: string) => {
  const game = gameRef.current
  
  try {
    // Attempt the move
    const move = game.move({
      from: sourceSquare,
      to: targetSquare,
      promotion: "q"  // Auto-promote to queen
    })
    
    if (move === null) {
      return false  // Illegal move
    }
    
    // Update FEN to re-render board
    setFen(game.fen())
    
    // Check game status
    if (game.isGameOver()) {
      updateGameStatus()
    } else {
      // Get AI response
      getAiMove()
    }
    
    return true
  } catch {
    return false
  }
}, [getAiMove])
```

### Fetching AI Move

```tsx
const getAiMove = useCallback(async () => {
  setIsThinking(true)
  
  try {
    const response = await fetch("http://localhost:5050/suggest", {
      method: "POST",
      headers: { "Content-Type": "application/json" },
      body: JSON.stringify({ fen: gameRef.current.fen() })
    })
    
    const data = await response.json()
    
    if (data.success) {
      const game = gameRef.current
      const move = data.move
      
      // Make AI's move
      game.move({
        from: move.slice(0, 2),
        to: move.slice(2, 4),
        promotion: move.length > 4 ? move[4] : undefined
      })
      
      setFen(game.fen())
      
      if (game.isGameOver()) {
        updateGameStatus()
      }
    }
  } catch (error) {
    console.error("AI error:", error)
  } finally {
    setIsThinking(false)
  }
}, [])
```

---

## Tic-Tac-Toe Page

### File: `src/app/tictactoe/page.tsx`

### Board Representation

```tsx
// Board is array of 9 cells
// Index: 0 1 2
//        3 4 5
//        6 7 8

const [board, setBoard] = useState<string[]>(Array(9).fill(""))

// Example: X in center, O in top-left
// board = ["O", "", "", "", "X", "", "", "", ""]
```

### Rendering the Grid

```tsx
<div className="grid grid-cols-3 gap-2">
  {board.map((cell, index) => (
    <button
      key={index}
      onClick={() => handleClick(index)}
      className="w-24 h-24 text-4xl font-bold"
      disabled={cell !== "" || gameOver}
    >
      {cell}
    </button>
  ))}
</div>
```

### Getting AI Move

```tsx
const getAiMove = async (currentBoard: string[]) => {
  try {
    const response = await fetch("http://localhost:5050/tictactoe/move", {
      method: "POST",
      headers: { "Content-Type": "application/json" },
      body: JSON.stringify({ board: currentBoard, player: "O" })
    })
    
    const data = await response.json()
    
    if (data.success) {
      const newBoard = [...currentBoard]
      newBoard[data.move] = "O"
      setBoard(newBoard)
      
      checkWinner(newBoard)
    }
  } catch (error) {
    console.error("AI error:", error)
  }
}
```

---

## Minecraft Theme

### File: `src/app/globals.css`

### Custom Fonts

```css
@font-face {
  font-family: 'Minecraft';
  src: url('/fonts/minecraft.woff2') format('woff2');
  font-weight: normal;
  font-style: normal;
}

body {
  font-family: 'Minecraft', monospace;
}
```

### Block-Style Cards

```css
.minecraft-card {
  background: linear-gradient(180deg, #8b8b8b 0%, #6d6d6d 50%, #4a4a4a 100%);
  border: 4px solid #3d3d3d;
  box-shadow: 
    inset 2px 2px 0 #a0a0a0,
    inset -2px -2px 0 #3d3d3d,
    4px 4px 0 #1a1a1a;
  image-rendering: pixelated;
}
```

### Button Styles

```css
.minecraft-btn {
  background: linear-gradient(180deg, #7cb342 0%, #558b2f 100%);
  border: 3px solid #33691e;
  box-shadow: 
    inset 1px 1px 0 #9ccc65,
    inset -1px -1px 0 #33691e;
  transition: all 0.1s;
}

.minecraft-btn:hover {
  background: linear-gradient(180deg, #9ccc65 0%, #7cb342 100%);
  transform: translateY(-2px);
}

.minecraft-btn:active {
  transform: translateY(1px);
  box-shadow: inset 2px 2px 0 #33691e;
}
```

### Color Palette

```css
:root {
  --mc-grass: #7cb342;
  --mc-dirt: #795548;
  --mc-stone: #9e9e9e;
  --mc-wood: #8d6e63;
  --mc-gold: #ffc107;
  --mc-diamond: #00bcd4;
  --mc-redstone: #f44336;
  --mc-lapis: #3f51b5;
}
```

---

## React-Chessboard Configuration

### Version 5 API

React-chessboard v5 uses the `options` prop:

```tsx
// Correct v5 syntax
<Chessboard
  options={{
    position: fen,
    onPieceDrop: handleDrop,
    boardWidth: 500,
    arePiecesDraggable: true,
    customBoardStyle: {
      borderRadius: "4px",
      boxShadow: "0 5px 15px rgba(0, 0, 0, 0.5)"
    },
    customDarkSquareStyle: { backgroundColor: "#769656" },
    customLightSquareStyle: { backgroundColor: "#eeeed2" }
  }}
/>
```

### Common Props

| Prop | Type | Description |
|------|------|-------------|
| `position` | string | FEN string |
| `onPieceDrop` | function | Called when piece is dropped |
| `boardWidth` | number | Width in pixels |
| `boardOrientation` | "white" \| "black" | Which side faces player |
| `arePiecesDraggable` | boolean | Allow drag and drop |

---

## Running the Frontend

### Development
```bash
cd frontend

npm run dev
```
Opens at http://localhost:3000

### Production Build
```bash
npm run build
npm start
```

---

## Component Communication

```
┌─────────────────────────────────────────────────────────────────────────┐
│                    PAGE COMPONENT STATE FLOW                             │
│                                                                          │
│   ┌──────────────────────────────────────────────────────────────────┐  │
│   │                    useState / useRef                              │  │
│   │  ┌─────────────┐  ┌─────────────┐  ┌─────────────┐               │  │
│   │  │ fen: string │  │ isThinking  │  │ gameRef     │               │  │
│   │  │             │  │   boolean   │  │  (Chess.js) │               │  │
│   │  └──────┬──────┘  └──────┬──────┘  └──────┬──────┘               │  │
│   └─────────┼────────────────┼────────────────┼─────────────────────┘  │
│             │                │                │                         │
│             ▼                ▼                ▼                         │
│   ┌─────────────────────────────────────────────────────────────────┐  │
│   │                      RENDER                                      │  │
│   │                                                                  │  │
│   │  ┌──────────────────┐  ┌──────────────┐  ┌──────────────────┐   │  │
│   │  │   Chessboard     │  │   Controls   │  │    Status        │   │  │
│   │  │   (position={    │  │   (onClick=  │  │    (thinking,    │   │  │
│   │  │     fen})        │  │   reset/undo)│  │     game over)   │   │  │
│   │  └────────┬─────────┘  └──────────────┘  └──────────────────┘   │  │
│   │           │                                                      │  │
│   └───────────┼──────────────────────────────────────────────────────┘  │
│               │                                                          │
│               ▼                                                          │
│   ┌─────────────────────────────────────────────────────────────────┐   │
│   │                     EVENT HANDLERS                               │   │
│   │                                                                  │   │
│   │  onPieceDrop(from, to)                                          │   │
│   │    → gameRef.current.move({from, to})                           │   │
│   │    → setFen(gameRef.current.fen())                              │   │
│   │    → fetch("/suggest") → AI moves                                │   │
│   │    → setFen(newFen)                                              │   │
│   │                                                                  │   │
│   └─────────────────────────────────────────────────────────────────┘   │
└─────────────────────────────────────────────────────────────────────────┘
```

---

## Next: [Tic-Tac-Toe Minimax](./08-TICTACTOE-MINIMAX.md)
