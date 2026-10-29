import type { Metadata } from "next";
import { Geist, Geist_Mono } from "next/font/google";
import Link from "next/link";
import "./globals.css";

const geistSans = Geist({
  variable: "--font-geist-sans",
  subsets: ["latin"],
});

const geistMono = Geist_Mono({
  variable: "--font-geist-mono",
  subsets: ["latin"],
});

export const metadata: Metadata = {
  title: "NeuralPlay: Intelligent Gaming with AI",
  description: "Play Tic-Tac-Toe and Chess against unbeatable AI powered by Neural Networks & Stockfish",
};

function Navigation() {
  return (
    <nav className="fixed top-0 left-0 right-0 z-50 mc-card">
      <div className="max-w-7xl mx-auto px-4 sm:px-6 lg:px-8">
        <div className="flex items-center justify-between h-16">
          <Link href="/" className="flex items-center gap-3">
            <div className="w-10 h-10 bg-[#7cbd6b] border-4 border-[#3d5a2d] shadow-[inset_2px_2px_0_#9ddd8b,inset_-2px_-2px_0_#4a7a3a]"></div>
            <span className="font-minecraft text-sm text-[#5cb85c] mc-text-shadow">NEURALPLAY</span>
          </Link>
          <div className="flex items-center gap-2">
            <Link
              href="/tictactoe"
              className="mc-btn text-sm px-4 py-2 flex items-center gap-2"
            >
              <span className="text-xl">❌</span>
              <span className="hidden sm:inline">Tic-Tac-Toe</span>
            </Link>
            <Link
              href="/chess"
              className="mc-btn text-sm px-4 py-2 flex items-center gap-2"
            >
              <span className="text-xl">♟️</span>
              <span className="hidden sm:inline">Chess</span>
            </Link>
            <Link
              href="/chesscom"
              className="mc-btn-gold mc-btn text-sm px-4 py-2 flex items-center gap-2"
            >
              <span className="text-xl">🌐</span>
              <span className="hidden sm:inline">Chess.com</span>
            </Link>
          </div>
        </div>
      </div>
    </nav>
  );
}

export default function RootLayout({ children }: LayoutProps<"/">) {
  return (
    <html
      lang="en"
      className={`${geistSans.variable} ${geistMono.variable} h-full antialiased`}
    >
      <body className="min-h-full flex flex-col">
        <Navigation />
        <main className="flex-1 pt-20">{children}</main>
      </body>
    </html>
  );
}
