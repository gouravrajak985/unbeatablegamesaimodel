"use client";

import { useState, useCallback, useEffect } from "react";

type Player = "X" | "O" | null;
type Board = Player[];

const API_URL = process.env.NEXT_PUBLIC_API_URL || "http://localhost:5050";

const WINNING_COMBINATIONS = [
  [0, 1, 2], [3, 4, 5], [6, 7, 8],
  [0, 3, 6], [1, 4, 7], [2, 5, 8],
  [0, 4, 8], [2, 4, 6],
];

function checkWinner(board: Board): { winner: Player; line: number[] | null } {
  for (const combo of WINNING_COMBINATIONS) {
    const [a, b, c] = combo;
    if (board[a] && board[a] === board[b] && board[a] === board[c]) {
      return { winner: board[a], line: combo };
    }
  }
  return { winner: null, line: null };
}

function isDraw(board: Board): boolean {
  return board.every((cell) => cell !== null) && !checkWinner(board).winner;
}

export default function TicTacToePage() {
  const [board, setBoard] = useState<Board>(Array(9).fill(null));
  const [playerSymbol, setPlayerSymbol] = useState<"X" | "O">("X");
  const [isPlayerTurn, setIsPlayerTurn] = useState(true);
  const [gameStarted, setGameStarted] = useState(false);
  const [isThinking, setIsThinking] = useState(false);
  const [gameOver, setGameOver] = useState(false);
  const [winningLine, setWinningLine] = useState<number[] | null>(null);
  const [message, setMessage] = useState("");
  const [stats, setStats] = useState({ wins: 0, losses: 0, draws: 0 });

  const aiSymbol = playerSymbol === "X" ? "O" : "X";

  const resetGame = useCallback(() => {
    setBoard(Array(9).fill(null));
    setGameOver(false);
    setWinningLine(null);
    setMessage("");
    setIsPlayerTurn(playerSymbol === "X");
    setGameStarted(true);
  }, [playerSymbol]);

  const getAIMove = useCallback(async (currentBoard: Board) => {
    setIsThinking(true);
    try {
      const response = await fetch(`${API_URL}/tictactoe/move`, {
        method: "POST",
        headers: { "Content-Type": "application/json" },
        body: JSON.stringify({
          board: currentBoard.map((cell) => (cell === "X" ? 1 : cell === "O" ? -1 : 0)),
          ai_symbol: aiSymbol === "X" ? 1 : -1,
        }),
      });

      if (!response.ok) throw new Error("AI server not available");

      const data = await response.json();
      return data.move;
    } catch {
      const emptySquares = currentBoard
        .map((cell, idx) => (cell === null ? idx : -1))
        .filter((idx) => idx !== -1);
      return emptySquares[Math.floor(Math.random() * emptySquares.length)];
    } finally {
      setIsThinking(false);
    }
  }, [aiSymbol]);

  const makeMove = useCallback((index: number, symbol: "X" | "O") => {
    setBoard((prev) => {
      const newBoard = [...prev];
      newBoard[index] = symbol;
      return newBoard;
    });
  }, []);

  const handleCellClick = useCallback(
    async (index: number) => {
      if (!gameStarted || gameOver || board[index] || !isPlayerTurn || isThinking) {
        return;
      }

      makeMove(index, playerSymbol);
      setIsPlayerTurn(false);
    },
    [gameStarted, gameOver, board, isPlayerTurn, isThinking, playerSymbol, makeMove]
  );

  useEffect(() => {
    const { winner, line } = checkWinner(board);

    if (winner) {
      setGameOver(true);
      setWinningLine(line);
      if (winner === playerSymbol) {
        setMessage("VICTORY! (How did you do that?!)");
        setStats((s) => ({ ...s, wins: s.wins + 1 }));
      } else {
        setMessage("GAME OVER - AI Wins!");
        setStats((s) => ({ ...s, losses: s.losses + 1 }));
      }
      return;
    }

    if (isDraw(board)) {
      setGameOver(true);
      setMessage("DRAW - Perfect Play!");
      setStats((s) => ({ ...s, draws: s.draws + 1 }));
      return;
    }

    if (gameStarted && !isPlayerTurn && !gameOver) {
      const makeAIMove = async () => {
        const move = await getAIMove(board);
        if (move !== undefined && move !== null && board[move] === null) {
          makeMove(move, aiSymbol);
          setIsPlayerTurn(true);
        }
      };
      const timeout = setTimeout(makeAIMove, 500);
      return () => clearTimeout(timeout);
    }
  }, [board, isPlayerTurn, gameStarted, gameOver, playerSymbol, aiSymbol, getAIMove, makeMove]);

  useEffect(() => {
    if (gameStarted && playerSymbol === "O" && board.every((cell) => cell === null)) {
      setIsPlayerTurn(false);
    }
  }, [gameStarted, playerSymbol, board]);

  const startGame = (symbol: "X" | "O") => {
    setPlayerSymbol(symbol);
    setBoard(Array(9).fill(null));
    setGameOver(false);
    setWinningLine(null);
    setMessage("");
    setIsPlayerTurn(symbol === "X");
    setGameStarted(true);
  };

  if (!gameStarted) {
    return (
      <div className="min-h-screen flex flex-col items-center justify-center px-4">
        <div className="text-center mb-12">
          <h1 className="mc-title text-2xl md:text-4xl mb-4 text-white">
            NEURALPLAY
            <br />
            <span className="text-[#5cb85c]">TIC-TAC-TOE</span>
          </h1>
          <p className="text-xl text-gray-300 font-minecraft-alt">
            Play against the unbeatable Minimax AI
          </p>
        </div>

        <div className="mc-card rounded-none p-8 max-w-md w-full">
          <h2 className="font-minecraft text-sm mb-6 text-center text-white mc-text-shadow">
            SELECT YOUR SIDE
          </h2>
          <div className="grid grid-cols-2 gap-4">
            <button
              onClick={() => startGame("X")}
              className="mc-btn-green mc-btn p-6 flex flex-col items-center gap-2"
            >
              <div className="text-5xl">❌</div>
              <div className="font-minecraft text-xs">PLAY AS X</div>
              <div className="text-sm text-gray-200 font-minecraft-alt">You go first</div>
            </button>
            <button
              onClick={() => startGame("O")}
              className="mc-btn-gold mc-btn p-6 flex flex-col items-center gap-2"
            >
              <div className="text-5xl">⭕</div>
              <div className="font-minecraft text-xs text-[#3a2a00]">PLAY AS O</div>
              <div className="text-sm text-[#5a4a00] font-minecraft-alt">AI goes first</div>
            </button>
          </div>
        </div>
      </div>
    );
  }

  return (
    <div className="min-h-screen flex flex-col items-center justify-center px-4 py-8">
      <div className="text-center mb-8">
        <h1 className="mc-title text-xl md:text-2xl mb-2 text-white">
          TIC-TAC-TOE
        </h1>
        <p className="text-gray-300 font-minecraft-alt text-lg">
          You are{" "}
          <span className={playerSymbol === "X" ? "text-[#5cb85c]" : "text-[#fcdb03]"}>
            {playerSymbol === "X" ? "❌ X" : "⭕ O"}
          </span>
        </p>
      </div>

      <div className="mc-card rounded-none p-4 mb-6">
        <div className="grid grid-cols-3 gap-1 bg-[#1a1a1a] p-1">
          {board.map((cell, index) => (
            <button
              key={index}
              onClick={() => handleCellClick(index)}
              disabled={!!cell || gameOver || !isPlayerTurn || isThinking}
              className={`w-20 h-20 md:w-24 md:h-24 text-4xl md:text-5xl font-bold transition-all duration-100
                ${!cell && !gameOver && isPlayerTurn ? "hover:bg-[#5a5a5a] cursor-pointer" : "cursor-default"}
                ${winningLine?.includes(index)
                  ? "bg-[#5cb85c] shadow-[inset_0_0_20px_rgba(92,184,92,0.8)]"
                  : "bg-[#4a4a4a]"}
                border-2 border-[#2a2a2a]
                shadow-[inset_2px_2px_0_#6a6a6a,inset_-2px_-2px_0_#3a3a3a]
              `}
            >
              {cell === "X" && <span className="text-[#ff6b6b] mc-text-shadow">❌</span>}
              {cell === "O" && <span className="text-[#4aedd9] mc-text-shadow">⭕</span>}
            </button>
          ))}
        </div>
      </div>

      <div className="text-center mb-6 h-16">
        {isThinking && (
          <div className="flex items-center justify-center gap-3">
            <div className="w-4 h-4 bg-[#fcdb03] border-2 border-[#a89000] animate-bounce"></div>
            <div className="w-4 h-4 bg-[#fcdb03] border-2 border-[#a89000] animate-bounce" style={{ animationDelay: "0.1s" }}></div>
            <div className="w-4 h-4 bg-[#fcdb03] border-2 border-[#a89000] animate-bounce" style={{ animationDelay: "0.2s" }}></div>
            <span className="ml-2 font-minecraft-alt text-lg text-[#fcdb03]">AI is mining...</span>
          </div>
        )}
        {message && (
          <div className={`font-minecraft text-sm mc-text-shadow ${
            message.includes("VICTORY") ? "text-[#5cb85c]" :
            message.includes("OVER") ? "text-[#ff6b6b]" : "text-[#fcdb03]"
          }`}>
            {message}
          </div>
        )}
        {!isThinking && !message && (
          <div className="text-gray-400 font-minecraft-alt text-lg">
            {isPlayerTurn ? "[ Your turn ]" : "[ AI's turn ]"}
          </div>
        )}
      </div>

      <div className="flex gap-4 mb-8">
        <button onClick={resetGame} className="mc-btn-green mc-btn">
          🔄 NEW GAME
        </button>
        <button onClick={() => setGameStarted(false)} className="mc-btn">
          ← CHANGE SIDE
        </button>
      </div>

      <div className="mc-card rounded-none p-4 flex gap-8">
        <div className="text-center">
          <div className="text-2xl font-minecraft text-[#5cb85c]">{stats.wins}</div>
          <div className="text-gray-400 font-minecraft-alt">Wins</div>
        </div>
        <div className="text-center">
          <div className="text-2xl font-minecraft text-gray-400">{stats.draws}</div>
          <div className="text-gray-400 font-minecraft-alt">Draws</div>
        </div>
        <div className="text-center">
          <div className="text-2xl font-minecraft text-[#ff6b6b]">{stats.losses}</div>
          <div className="text-gray-400 font-minecraft-alt">Losses</div>
        </div>
      </div>
    </div>
  );
}
