"use client";

import { useState, useEffect } from "react";

const API_URL = process.env.NEXT_PUBLIC_API_URL || "http://localhost:5050";

// Script uses string concatenation to avoid backtick escaping issues when copied
const OVERLAY_SCRIPT = `(function() {
    'use strict';
    var CONFIG = {
        serverUrl: 'http://localhost:5050',
        pollInterval: 500,
        autoPlayEnabled: false,
        randomDelayEnabled: true,
        minDelay: 1500,
        maxDelay: 25000
    };

    var state = { lastFen: null, lastMove: null, autoPlayTimeout: null, overlay: null, highlights: [] };

    function createOverlay() {
        if (state.overlay) return;
        var existing = document.getElementById('chess-ai-overlay');
        if (existing) existing.remove();

        var overlay = document.createElement('div');
        overlay.id = 'chess-ai-overlay';
        overlay.innerHTML = '<style>' +
            '#chess-ai-overlay { position: fixed; bottom: 20px; right: 20px; background: linear-gradient(180deg, #4a4a4a 0%, #3a3a3a 50%, #2a2a2a 100%); border: 4px solid #1a1a1a; box-shadow: inset 2px 2px 0 #6a6a6a, inset -2px -2px 0 #2a2a2a, 4px 4px 0 #000; padding: 15px 20px; color: #fff; font-family: Courier New, monospace; font-size: 14px; z-index: 999999; min-width: 260px; user-select: none; }' +
            '#chess-ai-overlay .title { font-weight: bold; color: #5cb85c; font-size: 16px; text-shadow: 2px 2px 0 #000; }' +
            '#chess-ai-overlay .best-move { font-size: 28px; font-weight: bold; color: #fcdb03; margin: 8px 0; text-shadow: 2px 2px 0 #000; letter-spacing: 2px; }' +
            '#chess-ai-overlay .controls { display: flex; gap: 8px; margin-top: 12px; flex-wrap: wrap; }' +
            '#chess-ai-overlay button { flex: 1; min-width: 90px; padding: 10px 12px; border: 4px solid #1a1a1a; cursor: pointer; font-family: Courier New, monospace; font-weight: bold; font-size: 12px; background: linear-gradient(180deg, #7f7f7f 0%, #5f5f5f 50%, #3f3f3f 100%); box-shadow: inset 2px 2px 0 #afafaf, inset -2px -2px 0 #2f2f2f, 2px 2px 0 #000; color: #fff; text-shadow: 1px 1px 0 #000; transition: all 0.1s; }' +
            '#chess-ai-overlay button:hover { background: linear-gradient(180deg, #9f9f9f 0%, #7f7f7f 50%, #5f5f5f 100%); transform: translateY(-1px); }' +
            '#chess-ai-overlay .btn-green { background: linear-gradient(180deg, #5cb85c 0%, #4a9a4a 50%, #3a7a3a 100%); box-shadow: inset 2px 2px 0 #7cd87c, inset -2px -2px 0 #2a5a2a, 2px 2px 0 #000; }' +
            '#chess-ai-overlay .btn-auto.active { background: linear-gradient(180deg, #ff6b6b 0%, #dd4444 50%, #bb2222 100%); }' +
            '.mc-chess-highlight { position: absolute; pointer-events: none; z-index: 100; box-sizing: border-box; }' +
            '.mc-chess-highlight-from { background: rgba(252, 219, 3, 0.6) !important; box-shadow: inset 0 0 0 4px #a89000, 0 0 15px rgba(252, 219, 3, 0.8) !important; }' +
            '.mc-chess-highlight-to { background: rgba(92, 184, 92, 0.6) !important; box-shadow: inset 0 0 0 4px #3d7a3d, 0 0 15px rgba(92, 184, 92, 0.8) !important; }' +
            '@keyframes pulse{0%,100%{opacity:1}50%{opacity:0.5}}' +
            '</style>' +
            '<div style="display:flex;justify-content:space-between;align-items:center;margin-bottom:10px;padding-bottom:8px;border-bottom:2px solid #1a1a1a;">' +
            '<span class="title">NEURALPLAY AI</span>' +
            '<div style="width:12px;height:12px;background:#5cb85c;border:2px solid #3d7a3d;animation:pulse 1s infinite;"></div>' +
            '</div>' +
            '<div style="color:#888;font-size:12px;">BEST MOVE</div>' +
            '<div class="best-move" id="ai-best-move">Mining...</div>' +
            '<div style="display:flex;align-items:center;gap:8px;margin:8px 0;">' +
            '<span>EVAL</span>' +
            '<div style="flex:1;height:10px;background:#2a2a2a;border:2px solid #1a1a1a;overflow:hidden;">' +
            '<div id="ai-eval-bar" style="height:100%;width:50%;background:linear-gradient(90deg,#ff6b6b,#fcdb03,#5cb85c);transition:width 0.3s;"></div>' +
            '</div>' +
            '<span id="ai-eval-value" style="font-weight:bold;color:#fcdb03;min-width:50px;text-align:right;">0.00</span>' +
            '</div>' +
            '<div class="controls">' +
            '<button class="btn-green" id="ai-suggest-btn">SUGGEST</button>' +
            '<button class="btn-auto" id="ai-auto-btn">AUTO: OFF</button>' +
            '</div>' +
            '<div id="ai-source" style="font-size:11px;color:#666;margin-top:8px;">Ready...</div>';
        document.body.appendChild(overlay);
        state.overlay = overlay;
        document.getElementById('ai-suggest-btn').addEventListener('click', function() { state.lastFen = null; suggestMove(); });
        document.getElementById('ai-auto-btn').addEventListener('click', toggleAutoPlay);
        console.log('NeuralPlay Chess AI loaded!');
    }

    function toggleAutoPlay() {
        CONFIG.autoPlayEnabled = !CONFIG.autoPlayEnabled;
        var btn = document.getElementById('ai-auto-btn');
        btn.textContent = 'AUTO: ' + (CONFIG.autoPlayEnabled ? 'ON' : 'OFF');
        btn.classList.toggle('active', CONFIG.autoPlayEnabled);
        if (CONFIG.autoPlayEnabled) { state.lastFen = null; suggestMove(); }
        else if (state.autoPlayTimeout) { clearTimeout(state.autoPlayTimeout); state.autoPlayTimeout = null; }
    }

    function getBoardElement() { return document.querySelector('wc-chess-board') || document.querySelector('.board'); }

    function isFlipped() {
        var board = getBoardElement();
        if (!board) return false;
        return board.classList.contains('flipped');
    }

    function getFenFromBoard() {
        var board = getBoardElement();
        if (!board) return null;
        var pieces = board.querySelectorAll('.piece');
        if (!pieces.length) return null;
        var boardArray = [];
        for (var i = 0; i < 8; i++) { boardArray.push(['','','','','','','','']); }

        pieces.forEach(function(piece) {
            var classList = Array.from(piece.classList);
            var squareClass = classList.find(function(c) { return c.startsWith('square-'); });
            var pieceClass = classList.find(function(c) { return /^[wb][pnbrqk]$/.test(c); });
            if (squareClass && pieceClass) {
                var coords = squareClass.replace('square-', '');
                var file = parseInt(coords[0]) - 1;
                var rank = parseInt(coords[1]) - 1;
                var pieceChar = pieceClass[1].toUpperCase();
                var color = pieceClass[0];
                var fenPiece = color === 'w' ? pieceChar : pieceChar.toLowerCase();
                if (file >= 0 && file < 8 && rank >= 0 && rank < 8) boardArray[7 - rank][file] = fenPiece;
            }
        });

        var fen = '';
        for (var rank = 0; rank < 8; rank++) {
            var empty = 0;
            for (var file = 0; file < 8; file++) {
                if (boardArray[rank][file] === '') empty++;
                else { if (empty > 0) { fen += empty; empty = 0; } fen += boardArray[rank][file]; }
            }
            if (empty > 0) fen += empty;
            if (rank < 7) fen += '/';
        }
        var moveList = document.querySelector('.move-list');
        var turn = 'w';
        if (moveList) { var moves = moveList.querySelectorAll('.move, [data-ply]'); turn = moves.length % 2 === 0 ? 'w' : 'b'; }
        fen += ' ' + turn + ' KQkq - 0 1';
        return fen;
    }

    function clearHighlights() { document.querySelectorAll('.mc-chess-highlight').forEach(function(el) { el.remove(); }); state.highlights = []; }

    function highlightSquare(square, type) {
        var board = getBoardElement();
        if (!board) return null;
        var boardRect = board.getBoundingClientRect();
        var squareSize = boardRect.width / 8;
        var file = square.charCodeAt(0) - 97;
        var rank = parseInt(square[1]) - 1;
        var flipped = isFlipped();
        var x, y;
        if (flipped) { x = (7 - file) * squareSize; y = rank * squareSize; }
        else { x = file * squareSize; y = (7 - rank) * squareSize; }

        var highlight = document.createElement('div');
        highlight.className = 'mc-chess-highlight mc-chess-highlight-' + type;
        highlight.style.cssText = 'position:absolute;left:' + x + 'px;top:' + y + 'px;width:' + squareSize + 'px;height:' + squareSize + 'px;pointer-events:none;z-index:100;';
        var parent = board.parentElement || board;
        if (window.getComputedStyle(parent).position === 'static') parent.style.position = 'relative';
        parent.appendChild(highlight);
        state.highlights.push(highlight);
        return highlight;
    }

    function showMove(fromSquare, toSquare, evaluation, source) {
        clearHighlights();
        highlightSquare(fromSquare, 'from');
        highlightSquare(toSquare, 'to');
        var moveDisplay = document.getElementById('ai-best-move');
        if (moveDisplay) moveDisplay.textContent = fromSquare.toUpperCase() + ' -> ' + toSquare.toUpperCase();
        var evalValue = document.getElementById('ai-eval-value');
        var evalBar = document.getElementById('ai-eval-bar');
        if (evalValue && evalBar) {
            var evalNum = parseFloat(evaluation) || 0;
            evalValue.textContent = typeof evaluation === 'string' ? evaluation : (evalNum >= 0 ? '+' : '') + evalNum.toFixed(2);
            var barWidth = Math.min(100, Math.max(0, 50 + evalNum * 10));
            evalBar.style.width = barWidth + '%';
            evalValue.style.color = evalNum > 1 ? '#5cb85c' : evalNum < -1 ? '#ff6b6b' : '#fcdb03';
        }
        var sourceEl = document.getElementById('ai-source');
        if (sourceEl) sourceEl.textContent = 'From: ' + source;
    }

    function suggestMove() {
        var fen = getFenFromBoard();
        if (!fen) { document.getElementById('ai-source').textContent = 'Cannot read board'; return; }
        if (fen === state.lastFen && state.lastMove) return;
        state.lastFen = fen;

        fetch(CONFIG.serverUrl + '/suggest', {
            method: 'POST', headers: { 'Content-Type': 'application/json' }, body: JSON.stringify({ fen: fen })
        }).then(function(response) {
            if (!response.ok) throw new Error('Server error');
            return response.json();
        }).then(function(data) {
            if (data.success && data.from_square && data.to_square) {
                state.lastMove = data;
                showMove(data.from_square, data.to_square, data.evaluation_str || data.evaluation, data.source);
                if (CONFIG.autoPlayEnabled) {
                    if (state.autoPlayTimeout) clearTimeout(state.autoPlayTimeout);
                    var delay = CONFIG.randomDelayEnabled ? CONFIG.minDelay + Math.random() * (CONFIG.maxDelay - CONFIG.minDelay) : CONFIG.minDelay;
                    state.autoPlayTimeout = setTimeout(function() { executeMove(data.from_square, data.to_square); }, delay);
                }
            } else if (data.game_over) {
                document.getElementById('ai-best-move').textContent = 'GAME OVER';
                clearHighlights();
            }
        }).catch(function() { document.getElementById('ai-source').textContent = 'Server offline!'; });
    }

    function executeMove(fromSquare, toSquare) {
        var board = getBoardElement();
        if (!board) return;
        var fromFile = fromSquare.charCodeAt(0) - 97;
        var fromRank = parseInt(fromSquare[1]) - 1;
        var toFile = toSquare.charCodeAt(0) - 97;
        var toRank = parseInt(toSquare[1]) - 1;
        var piece = board.querySelector('.piece.square-' + (fromFile + 1) + (fromRank + 1));
        if (!piece) { console.log('Piece not found'); return; }

        var boardRect = board.getBoundingClientRect();
        var squareSize = boardRect.width / 8;
        var flipped = isFlipped();
        var fromX, fromY, toX, toY;
        if (flipped) {
            fromX = boardRect.left + (7 - fromFile + 0.5) * squareSize;
            fromY = boardRect.top + (fromRank + 0.5) * squareSize;
            toX = boardRect.left + (7 - toFile + 0.5) * squareSize;
            toY = boardRect.top + (toRank + 0.5) * squareSize;
        } else {
            fromX = boardRect.left + (fromFile + 0.5) * squareSize;
            fromY = boardRect.top + (7 - fromRank + 0.5) * squareSize;
            toX = boardRect.left + (toFile + 0.5) * squareSize;
            toY = boardRect.top + (7 - toRank + 0.5) * squareSize;
        }

        piece.dispatchEvent(new MouseEvent('mousedown', { bubbles: true, cancelable: true, view: window, clientX: fromX, clientY: fromY, button: 0 }));
        setTimeout(function() {
            document.dispatchEvent(new MouseEvent('mousemove', { bubbles: true, cancelable: true, view: window, clientX: toX, clientY: toY }));
            setTimeout(function() {
                var targetEl = document.elementFromPoint(toX, toY);
                (targetEl || document).dispatchEvent(new MouseEvent('mouseup', { bubbles: true, cancelable: true, view: window, clientX: toX, clientY: toY, button: 0 }));
                setTimeout(function() { clearHighlights(); state.lastFen = null; state.lastMove = null; }, 100);
            }, 50);
        }, 50);
    }

    createOverlay();
    setInterval(function() { var fen = getFenFromBoard(); if (fen && fen !== state.lastFen) suggestMove(); }, CONFIG.pollInterval);
    setTimeout(function() { suggestMove(); }, 500);
    console.log('NeuralPlay Chess AI active! Server:', CONFIG.serverUrl);
})();`;

export default function ChessComPage() {
  const [serverStatus, setServerStatus] = useState<"checking" | "online" | "offline">("checking");
  const [copied, setCopied] = useState(false);

  useEffect(() => {
    const checkServer = async () => {
      try {
        const response = await fetch(`${API_URL}/status`);
        if (response.ok) setServerStatus("online");
        else setServerStatus("offline");
      } catch {
        setServerStatus("offline");
      }
    };
    checkServer();
    const interval = setInterval(checkServer, 5000);
    return () => clearInterval(interval);
  }, []);

  const copyScript = () => {
    navigator.clipboard.writeText(OVERLAY_SCRIPT);
    setCopied(true);
    setTimeout(() => setCopied(false), 2000);
  };

  return (
    <div className="min-h-screen px-4 py-8">
      <div className="max-w-4xl mx-auto">
        <div className="text-center mb-12">
          <h1 className="mc-title text-2xl md:text-4xl mb-4 text-[#4aedd9]">
            NEURALPLAY
            <br />
            <span className="text-white">CHESS.COM HELPER</span>
          </h1>
          <p className="text-xl text-gray-300 font-minecraft-alt">
            Get Stockfish-powered move suggestions on Chess.com!
          </p>
        </div>

        <div className="mc-card rounded-none p-6 mb-8">
          <div className="flex items-center justify-between mb-4">
            <h2 className="font-minecraft text-sm text-white mc-text-shadow">SERVER STATUS</h2>
            <div className={`flex items-center gap-2 px-4 py-2 ${
              serverStatus === "online"
                ? "bg-[#5cb85c]/20 border-4 border-[#3d7a3d]"
                : serverStatus === "offline"
                ? "bg-[#ff6b6b]/20 border-4 border-[#cc4444]"
                : "bg-[#fcdb03]/20 border-4 border-[#a89000]"
            }`}>
              <div className={`w-3 h-3 ${
                serverStatus === "online"
                  ? "bg-[#5cb85c] border-2 border-[#3d7a3d]"
                  : serverStatus === "offline"
                  ? "bg-[#ff6b6b] border-2 border-[#cc4444]"
                  : "bg-[#fcdb03] border-2 border-[#a89000] animate-pulse"
              }`}></div>
              <span className={`font-minecraft text-xs ${
                serverStatus === "online" ? "text-[#5cb85c]" :
                serverStatus === "offline" ? "text-[#ff6b6b]" : "text-[#fcdb03]"
              }`}>
                {serverStatus === "online" ? "ONLINE" : serverStatus === "offline" ? "OFFLINE" : "CHECKING..."}
              </span>
            </div>
          </div>

          {serverStatus === "offline" && (
            <div className="p-4 mc-card-dirt rounded-none mb-4">
              <div className="font-minecraft text-xs text-[#ff6b6b] mb-2">SERVER NOT RUNNING</div>
              <p className="text-sm text-gray-300 font-minecraft-alt mb-3">
                Start the Python server:
              </p>
              <code className="block p-3 mc-input rounded-none text-sm">
                cd build-your-own-chess-playing-cpu-only-model<br />
                python web_suggester.py
              </code>
            </div>
          )}

          {serverStatus === "online" && (
            <div className="p-4 mc-card-grass rounded-none">
              <div className="font-minecraft text-xs text-[#5cb85c] mb-2">READY TO USE</div>
              <p className="text-sm text-gray-200 font-minecraft-alt">
                The AI server is ready for suggestions!
              </p>
            </div>
          )}
        </div>

        <div className="mc-card rounded-none p-6 mb-8">
          <h2 className="font-minecraft text-sm mb-6 text-white mc-text-shadow">HOW TO USE</h2>
          <div className="space-y-6">
            {[
              { step: 1, title: "Start the AI Server", desc: "Run python web_suggester.py" },
              { step: 2, title: "Open Chess.com", desc: "Go to chess.com and start a game" },
              { step: 3, title: "Open Console", desc: "Press F12, click Console tab" },
              { step: 4, title: "Paste Script", desc: "Copy and paste the script below" },
            ].map(({ step, title, desc }) => (
              <div key={step} className="flex gap-4">
                <div className="flex-shrink-0 w-10 h-10 bg-[#5cb85c] border-4 border-[#3d7a3d] shadow-[inset_2px_2px_0_#7cd87c,inset_-2px_-2px_0_#2a5a2a] flex items-center justify-center">
                  <span className="font-minecraft text-xs text-white mc-text-shadow">{step}</span>
                </div>
                <div>
                  <div className="font-minecraft text-xs text-white mc-text-shadow mb-1">{title}</div>
                  <p className="text-sm text-gray-400 font-minecraft-alt">{desc}</p>
                </div>
              </div>
            ))}
          </div>
        </div>

        <div className="mc-card rounded-none p-6 mb-8">
          <div className="flex items-center justify-between mb-4">
            <h2 className="font-minecraft text-sm text-white mc-text-shadow">OVERLAY SCRIPT</h2>
            <button
              onClick={copyScript}
              className={`mc-btn text-sm ${copied ? "mc-btn-green" : ""}`}
            >
              {copied ? "COPIED!" : "COPY"}
            </button>
          </div>
          <div className="relative">
            <pre className="p-4 mc-input rounded-none text-xs text-gray-300 overflow-x-auto max-h-48 overflow-y-auto font-minecraft-alt">
              {OVERLAY_SCRIPT.slice(0, 600)}...
            </pre>
            <div className="absolute bottom-0 left-0 right-0 h-12 bg-gradient-to-t from-[#1a1a2e] to-transparent pointer-events-none"></div>
          </div>
        </div>

        <div className="mc-card rounded-none p-6">
          <h2 className="font-minecraft text-sm mb-6 text-white mc-text-shadow text-center">FEATURES</h2>
          <div className="grid md:grid-cols-2 gap-4">
            {[
              { icon: "[Y]", title: "GOLD HIGHLIGHT", desc: "FROM square (piece to move)" },
              { icon: "[G]", title: "GREEN HIGHLIGHT", desc: "TO square (destination)" },
              { icon: "[A]", title: "AUTO-PLAY", desc: "Let AI play automatically" },
              { icon: "[R]", title: "RANDOM DELAY", desc: "Human-like timing (1.5-25s)" },
            ].map(({ icon, title, desc }) => (
              <div key={title} className="p-4 mc-card-dirt rounded-none">
                <div className="text-2xl mb-2 font-minecraft text-[#fcdb03]">{icon}</div>
                <div className="font-minecraft text-xs text-white mc-text-shadow mb-1">{title}</div>
                <p className="text-sm text-gray-400 font-minecraft-alt">{desc}</p>
              </div>
            ))}
          </div>
        </div>
      </div>
    </div>
  );
}
