import Link from "next/link";

export default function Home() {
  return (
    <div className="min-h-screen flex flex-col items-center justify-center px-4 py-20">
      <div className="text-center mb-16">
        <div className="flex items-center justify-center gap-4 mb-6">
          <div className="w-16 h-16 bg-[#7cbd6b] border-4 border-[#3d5a2d] shadow-[inset_4px_4px_0_#9ddd8b,inset_-4px_-4px_0_#4a7a3a,4px_4px_0_#000] animate-float-block"></div>
          <div className="w-16 h-16 bg-[#866043] border-4 border-[#3d2817] shadow-[inset_4px_4px_0_#a07050,inset_-4px_-4px_0_#4a3020,4px_4px_0_#000] animate-float-block" style={{ animationDelay: "0.5s" }}></div>
          <div className="w-16 h-16 bg-[#7f7f7f] border-4 border-[#4a4a4a] shadow-[inset_4px_4px_0_#afafaf,inset_-4px_-4px_0_#5a5a5a,4px_4px_0_#000] animate-float-block" style={{ animationDelay: "1s" }}></div>
        </div>
        <h1 className="mc-title text-3xl md:text-5xl mb-6 text-white">
          NEURALPLAY
          <br />
          <span className="text-[#5cb85c]">INTELLIGENT GAMING WITH AI</span>
        </h1>
        <p className="text-xl text-gray-300 max-w-2xl mx-auto font-minecraft-alt">
          Challenge unbeatable AI opponents in classic games!
          <br />
          Powered by Neural Networks, Minimax & Stockfish 19
        </p>
      </div>

      <div className="grid md:grid-cols-2 lg:grid-cols-3 gap-8 max-w-6xl mx-auto">
        <Link href="/tictactoe" className="group">
          <div className="mc-card-grass rounded-none p-8 transition-all duration-200 group-hover:translate-y-[-4px] group-hover:shadow-[inset_2px_2px_0_#90dd80,inset_-2px_-2px_0_#4a3020,8px_8px_0_#000]">
            <div className="text-6xl mb-6 animate-float-block text-center">❌⭕</div>
            <h2 className="font-minecraft text-lg mb-3 text-white mc-text-shadow text-center">
              TIC-TAC-TOE
            </h2>
            <p className="text-gray-200 mb-4 text-center font-minecraft-alt text-lg">
              Play against a mathematically unbeatable AI. It has never lost!
            </p>
            <div className="flex items-center justify-center gap-2 text-sm">
              <div className="w-3 h-3 bg-[#5cb85c] border-2 border-[#3d7a3d] animate-pulse"></div>
              <span className="text-[#5cb85c] font-minecraft-alt text-lg">100% UNBEATABLE</span>
            </div>
          </div>
        </Link>

        <Link href="/chess" className="group">
          <div className="mc-card rounded-none p-8 transition-all duration-200 group-hover:translate-y-[-4px] group-hover:shadow-[inset_2px_2px_0_#8a8a8a,inset_-2px_-2px_0_#2a2a2a,8px_8px_0_#000]">
            <div className="text-6xl mb-6 animate-float-block text-center" style={{ animationDelay: "0.3s" }}>♟️👑</div>
            <h2 className="font-minecraft text-lg mb-3 text-[#fcdb03] mc-text-shadow text-center">
              CHESS
            </h2>
            <p className="text-gray-200 mb-4 text-center font-minecraft-alt text-lg">
              Face the Grandmaster AI powered by Stockfish 19!
            </p>
            <div className="flex items-center justify-center gap-2 text-sm">
              <div className="w-3 h-3 bg-[#fcdb03] border-2 border-[#a89000] animate-pulse"></div>
              <span className="text-[#fcdb03] font-minecraft-alt text-lg">3600+ ELO</span>
            </div>
          </div>
        </Link>

        <Link href="/chesscom" className="group md:col-span-2 lg:col-span-1">
          <div className="mc-card-dirt rounded-none p-8 transition-all duration-200 group-hover:translate-y-[-4px] group-hover:shadow-[inset_2px_2px_0_#a07050,inset_-2px_-2px_0_#4a3020,8px_8px_0_#000]">
            <div className="text-6xl mb-6 animate-float-block text-center" style={{ animationDelay: "0.6s" }}>🌐</div>
            <h2 className="font-minecraft text-lg mb-3 text-[#4aedd9] mc-text-shadow text-center">
              CHESS.COM
            </h2>
            <p className="text-gray-200 mb-4 text-center font-minecraft-alt text-lg">
              Get AI assistance while playing on Chess.com!
            </p>
            <div className="flex items-center justify-center gap-2 text-sm">
              <div className="w-3 h-3 bg-[#4aedd9] border-2 border-[#2a9d8f] animate-pulse"></div>
              <span className="text-[#4aedd9] font-minecraft-alt text-lg">LIVE ANALYSIS</span>
            </div>
          </div>
        </Link>
      </div>

      <div className="mt-16 mc-card rounded-none p-6 max-w-2xl mx-auto">
        <h3 className="font-minecraft text-sm mb-6 text-center text-white mc-text-shadow">HOW IT WORKS</h3>
        <div className="grid grid-cols-3 gap-6 text-center">
          <div>
            <div className="w-12 h-12 mx-auto mb-3 bg-[#4aedd9] border-4 border-[#2a9d8f] shadow-[inset_2px_2px_0_#6affff,inset_-2px_-2px_0_#2a8d7f,2px_2px_0_#000]"></div>
            <div className="text-gray-300 font-minecraft-alt text-lg">Neural Network</div>
          </div>
          <div>
            <div className="w-12 h-12 mx-auto mb-3 bg-[#fcdb03] border-4 border-[#a89000] shadow-[inset_2px_2px_0_#ffff60,inset_-2px_-2px_0_#8a7000,2px_2px_0_#000]"></div>
            <div className="text-gray-300 font-minecraft-alt text-lg">CPU-Only ONNX</div>
          </div>
          <div>
            <div className="w-12 h-12 mx-auto mb-3 bg-[#ff6b6b] border-4 border-[#cc4444] shadow-[inset_2px_2px_0_#ff9b9b,inset_-2px_-2px_0_#aa3333,2px_2px_0_#000]"></div>
            <div className="text-gray-300 font-minecraft-alt text-lg">Stockfish 19</div>
          </div>
        </div>
      </div>

      <div className="mt-8 text-center">
        <p className="text-gray-500 font-minecraft-alt text-lg">
          [ Press any game block to start ]
        </p>
      </div>
    </div>
  );
}
