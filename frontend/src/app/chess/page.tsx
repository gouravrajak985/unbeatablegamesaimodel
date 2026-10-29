"use client";

import { useState, useCallback, useEffect, useRef } from "react";
import { Chess } from "chess.js";
import { Chessboard } from "react-chessboard";

const API_URL = process.env.NEXT_PUBLIC_API_URL || "http://localhost:5050";

type PlayerColor = "white" | "black";

export default function ChessPage() {
  const [game, setGame] = useState(() => new Chess());
  const [playerColor, setPlayerColor] = useState<PlayerColor>("white");
  const [gameStarted, setGameStarted] = useState(false);
  const [isThinking, setIsThinking] = useState(false);
  const [gameOver, setGameOver] = useState(false);
  const [message, setMessage] = useState("");
  const [evaluation, setEvaluation] = useState<string | null>(null);
  const [moveHistory, setMoveHistory] = useState<string[]>([]);
  const [highlightSquares, setHighlightSquares] = useState<Record<string, React.CSSProperties>>({});
  const gameRef = useRef(game);

  useEffect(() => {
    gameRef.current = game;
  }, [game]);

  const isPlayerTurn = useCallback(() => {
    const currentGame = gameRef.current;
    return (currentGame.turn() === "w" && playerColor === "white") ||
           (currentGame.turn() === "b" && playerColor === "black");
  }, [playerColor]);

  const getAIMove = useCallback(async (fen: string) => {
    setIsThinking(true);
    try {
      const response = await fetch(`${API_URL}/suggest`, {
        method: "POST",
        headers: { "Content-Type": "application/json" },
        body: JSON.stringify({ fen }),
      });

      if (!response.ok) throw new Error("AI server not available");

      const data = await response.json();
      if (data.success) {
        setEvaluation(data.evaluation_str || `${data.evaluation > 0 ? "+" : ""}${data.evaluation?.toFixed(2)}`);
        return {
          from: data.from_square,
          to: data.to_square,
        };
      }
      return null;
    } catch (error) {
      console.error("AI error:", error);
      setMessage("Server offline! Run web_suggester.py");
      return null;
    } finally {
      setIsThinking(false);
    }
  }, []);

  const makeMove = useCallback(
    (sourceSquare: string, targetSquare: string) => {
      const currentGame = gameRef.current;
      try {
        const gameCopy = new Chess(currentGame.fen());
        const move = gameCopy.move({
          from: sourceSquare,
          to: targetSquare,
          promotion: "q",
        });

        if (move) {
          setGame(gameCopy);
          setMoveHistory((prev) => [...prev, move.san]);

          setHighlightSquares({
            [sourceSquare]: { backgroundColor: "rgba(252, 219, 3, 0.5)" },
            [targetSquare]: { backgroundColor: "rgba(92, 184, 92, 0.5)" },
          });

          if (gameCopy.isGameOver()) {
            setGameOver(true);
            if (gameCopy.isCheckmate()) {
              const winner = gameCopy.turn() === "w" ? "Black" : "White";
              setMessage(`CHECKMATE! ${winner} wins!`);
            } else if (gameCopy.isDraw()) {
              setMessage("DRAW!");
            }
          } else if (gameCopy.isCheck()) {
            setMessage("CHECK!");
          } else {
            setMessage("");
          }

          return true;
        }
      } catch {
        return false;
      }
      return false;
    },
    []
  );

  const handlePieceDrop = useCallback(
    (sourceSquare: string, targetSquare: string) => {
      if (!gameStarted || gameOver || isThinking || !isPlayerTurn()) {
        return false;
      }
      return makeMove(sourceSquare, targetSquare);
    },
    [gameStarted, gameOver, isThinking, isPlayerTurn, makeMove]
  );

  useEffect(() => {
    if (gameStarted && !gameOver && !isPlayerTurn() && !isThinking) {
      const currentFen = gameRef.current.fen();
      const makeAIMove = async () => {
        const aiMove = await getAIMove(currentFen);
        if (aiMove) {
          setTimeout(() => {
            makeMove(aiMove.from, aiMove.to);
          }, 300);
        }
      };
      makeAIMove();
    }
  }, [game.fen(), gameStarted, gameOver, isThinking, getAIMove, makeMove, isPlayerTurn]);

  const startGame = (color: PlayerColor) => {
    const newGame = new Chess();
    setPlayerColor(color);
    setGame(newGame);
    setGameStarted(true);
    setGameOver(false);
    setMessage("");
    setEvaluation(null);
    setMoveHistory([]);
    setHighlightSquares({});
  };

  const resetGame = () => {
    const newGame = new Chess();
    setGame(newGame);
    setGameOver(false);
    setMessage("");
    setEvaluation(null);
    setMoveHistory([]);
    setHighlightSquares({});
  };

  const undoMove = () => {
    const gameCopy = new Chess(game.fen());
    gameCopy.undo();
    gameCopy.undo();
    setGame(gameCopy);
    setMoveHistory((prev) => prev.slice(0, -2));
    setGameOver(false);
    setMessage("");
    setHighlightSquares({});
  };

  if (!gameStarted) {
    return (
      <div className="min-h-screen flex flex-col items-center justify-center px-4">
        <div className="text-center mb-12">
          <h1 className="mc-title text-2xl md:text-4xl mb-4 text-[#fcdb03]">
            NEURALPLAY
            <br />
            CHESS
          </h1>
          <p className="text-xl text-gray-300 font-minecraft-alt">
            Challenge Stockfish 19 (3600+ Elo) - Intelligent Gaming with AI
          </p>
        </div>

        <div className="mc-card rounded-none p-8 max-w-md w-full">
          <h2 className="font-minecraft text-sm mb-6 text-center text-white mc-text-shadow">
            SELECT YOUR COLOR
          </h2>
          <div className="grid grid-cols-2 gap-4">
            <button
              onClick={() => startGame("white")}
              className="mc-btn p-6 flex flex-col items-center gap-2 bg-gradient-to-b from-[#f0f0f0] to-[#c0c0c0] border-4 border-[#808080]"
            >
              <div className="text-5xl">♔</div>
              <div className="font-minecraft text-xs text-[#1a1a1a]">WHITE</div>
              <div className="text-sm text-[#4a4a4a] font-minecraft-alt">You go first</div>
            </button>
            <button
              onClick={() => startGame("black")}
              className="mc-btn p-6 flex flex-col items-center gap-2 bg-gradient-to-b from-[#4a4a4a] to-[#2a2a2a] border-4 border-[#1a1a1a]"
            >
              <div className="text-5xl">♚</div>
              <div className="font-minecraft text-xs text-white">BLACK</div>
              <div className="text-sm text-gray-400 font-minecraft-alt">AI goes first</div>
            </button>
          </div>

          <div className="mt-6 p-4 mc-card-dirt rounded-none">
            <div className="flex items-center gap-2 text-[#fcdb03] font-minecraft text-xs mb-2">
              <span>⚠️</span>
              <span>SERVER REQUIRED</span>
            </div>
            <code className="text-sm text-gray-300 font-minecraft-alt block">
              python web_suggester.py
            </code>
          </div>
        </div>
      </div>
    );
  }

  return (
    <div className="min-h-screen flex flex-col lg:flex-row items-center justify-center gap-8 px-4 py-8">
      <div className="flex flex-col items-center">
        <div className="text-center mb-4">
          <h1 className="mc-title text-lg md:text-xl text-[#fcdb03]">
            CHESS
          </h1>
          <p className="text-sm text-gray-400 font-minecraft-alt">
            Playing as {playerColor === "white" ? "♔ White" : "♚ Black"}
          </p>
        </div>

        <div className="mc-card rounded-none p-2 mb-4">
          <div className="w-[320px] h-[320px] md:w-[440px] md:h-[440px]">
            <Chessboard
              options={{
                position: game.fen(),
                boardOrientation: playerColor,
                boardStyle: {
                  borderRadius: "0",
                  border: "4px solid #1a1a1a",
                  boxShadow: "4px 4px 0 #000",
                },
                squareStyles: highlightSquares,
                darkSquareStyle: { backgroundColor: "#5a4a3a" },
                lightSquareStyle: { backgroundColor: "#8b7355" },
                allowDragging: !gameOver && !isThinking && isPlayerTurn(),
                onPieceDrop: ({ sourceSquare, targetSquare }) => {
                  if (targetSquare) {
                    return handlePieceDrop(sourceSquare, targetSquare);
                  }
                  return false;
                },
              }}
            />
          </div>
        </div>

        <div className="text-center h-12 mb-4">
          {isThinking && (
            <div className="flex items-center justify-center gap-3">
              <div className="w-4 h-4 bg-[#4aedd9] border-2 border-[#2a9d8f] animate-bounce"></div>
              <div className="w-4 h-4 bg-[#4aedd9] border-2 border-[#2a9d8f] animate-bounce" style={{ animationDelay: "0.1s" }}></div>
              <div className="w-4 h-4 bg-[#4aedd9] border-2 border-[#2a9d8f] animate-bounce" style={{ animationDelay: "0.2s" }}></div>
              <span className="ml-2 font-minecraft-alt text-lg text-[#4aedd9]">Stockfish calculating...</span>
            </div>
          )}
          {message && !isThinking && (
            <div className={`font-minecraft text-sm mc-text-shadow ${
              message.includes("CHECKMATE")
                ? message.toLowerCase().includes(playerColor)
                  ? "text-[#5cb85c]"
                  : "text-[#ff6b6b]"
                : "text-[#fcdb03]"
            }`}>
              {message}
            </div>
          )}
          {!isThinking && !message && (
            <div className="text-gray-400 font-minecraft-alt text-lg">
              {isPlayerTurn() ? "[ Your turn ]" : "[ AI's turn ]"}
            </div>
          )}
        </div>

        <div className="flex gap-3 flex-wrap justify-center">
          <button onClick={resetGame} className="mc-btn-green mc-btn text-sm">
            🔄 NEW
          </button>
          <button
            onClick={undoMove}
            disabled={moveHistory.length < 2 || gameOver}
            className="mc-btn text-sm disabled:opacity-50"
          >
            ↩️ UNDO
          </button>
          <button onClick={() => setGameStarted(false)} className="mc-btn text-sm">
            ← MENU
          </button>
        </div>
      </div>

      <div className="mc-card rounded-none p-6 w-full max-w-xs">
        <h3 className="font-minecraft text-xs mb-4 text-center text-white mc-text-shadow">GAME INFO</h3>

        {evaluation && (
          <div className="mb-4 p-3 mc-card-dirt rounded-none">
            <div className="text-sm text-gray-400 font-minecraft-alt mb-1">Evaluation</div>
            <div className={`text-2xl font-minecraft ${
              evaluation.startsWith("+") ? "text-[#5cb85c]" :
              evaluation.startsWith("-") ? "text-[#ff6b6b]" : "text-gray-400"
            }`}>
              {evaluation}
            </div>
          </div>
        )}

        <div className="mb-4">
          <div className="text-sm text-gray-400 font-minecraft-alt mb-2">Move History</div>
          <div className="max-h-48 overflow-y-auto mc-input rounded-none p-2">
            {moveHistory.length === 0 ? (
              <div className="text-gray-500 text-sm text-center py-4 font-minecraft-alt">No moves yet</div>
            ) : (
              <div className="grid grid-cols-2 gap-1 text-sm font-minecraft-alt">
                {moveHistory.map((move, index) => (
                  <div
                    key={index}
                    className={`px-2 py-1 ${
                      index === moveHistory.length - 1 ? "bg-[#5cb85c]/30 text-[#5cb85c]" : "text-gray-300"
                    }`}
                  >
                    {index % 2 === 0 && (
                      <span className="text-gray-500 mr-1">{Math.floor(index / 2) + 1}.</span>
                    )}
                    {move}
                  </div>
                ))}
              </div>
            )}
          </div>
        </div>

        <div className="text-center p-3 mc-card-grass rounded-none">
          <div className="text-sm text-gray-300 font-minecraft-alt">AI Engine</div>
          <div className="font-minecraft text-xs text-[#fcdb03] mt-1">🐟 STOCKFISH 19</div>
          <div className="text-xs text-gray-400 font-minecraft-alt">3600+ Elo</div>
        </div>
      </div>
    </div>
  );
}
