#!/usr/bin/env python3
"""
chess_model.py - Dual-Head Chess Neural Network

This module defines the neural network architecture for our Chess AI.
The model has two heads:

1. VALUE HEAD ("Who is winning?")
   - Outputs a score between -1.0 (losing) and +1.0 (winning)
   - Evaluates positions instantly without searching

2. POLICY HEAD ("Which moves are best?")
   - Outputs probabilities for all 64x64 possible move transitions
   - Guides move selection by prioritizing promising moves

The network takes a board position encoded as a 12x8x8 tensor:
- 12 channels for each piece type (6 white + 6 black)
- 8x8 spatial dimensions for the chess board
"""

import torch
import torch.nn as nn
import torch.nn.functional as F
import chess
import numpy as np
from typing import Tuple, Optional


class ResidualBlock(nn.Module):
    """Residual block with skip connections for deeper learning."""

    def __init__(self, channels: int):
        super().__init__()
        self.conv1 = nn.Conv2d(channels, channels, kernel_size=3, padding=1)
        self.bn1 = nn.BatchNorm2d(channels)
        self.conv2 = nn.Conv2d(channels, channels, kernel_size=3, padding=1)
        self.bn2 = nn.BatchNorm2d(channels)

    def forward(self, x: torch.Tensor) -> torch.Tensor:
        residual = x
        x = F.relu(self.bn1(self.conv1(x)))
        x = self.bn2(self.conv2(x))
        x = F.relu(x + residual)
        return x


class ChessNet(nn.Module):
    """
    Dual-Head Chess Neural Network

    Architecture inspired by AlphaZero:
    - Input: 12-channel board representation (one channel per piece type)
    - Residual tower: 8 residual blocks with 128 channels
    - Value head: Predicts position evaluation [-1, +1]
    - Policy head: Predicts move probabilities (64 from squares x 64 to squares)
    """

    def __init__(
        self,
        input_channels: int = 12,
        num_residual_blocks: int = 8,
        num_filters: int = 128,
        value_hidden: int = 256,
        policy_channels: int = 32
    ):
        super().__init__()

        self.conv_input = nn.Conv2d(input_channels, num_filters, kernel_size=3, padding=1)
        self.bn_input = nn.BatchNorm2d(num_filters)

        self.residual_tower = nn.Sequential(
            *[ResidualBlock(num_filters) for _ in range(num_residual_blocks)]
        )

        self.value_conv = nn.Conv2d(num_filters, 1, kernel_size=1)
        self.value_bn = nn.BatchNorm2d(1)
        self.value_fc1 = nn.Linear(64, value_hidden)
        self.value_fc2 = nn.Linear(value_hidden, 1)

        self.policy_conv = nn.Conv2d(num_filters, policy_channels, kernel_size=1)
        self.policy_bn = nn.BatchNorm2d(policy_channels)
        self.policy_fc = nn.Linear(policy_channels * 64, 64 * 64)

    def forward(self, x: torch.Tensor) -> Tuple[torch.Tensor, torch.Tensor]:
        """
        Forward pass through the network.

        Args:
            x: Board tensor of shape (batch, 12, 8, 8)

        Returns:
            value: Position evaluation of shape (batch, 1) in range [-1, +1]
            policy: Move logits of shape (batch, 4096) for all from-to pairs
        """
        x = F.relu(self.bn_input(self.conv_input(x)))

        x = self.residual_tower(x)

        v = F.relu(self.value_bn(self.value_conv(x)))
        v = v.view(v.size(0), -1)
        v = F.relu(self.value_fc1(v))
        v = torch.tanh(self.value_fc2(v))

        p = F.relu(self.policy_bn(self.policy_conv(x)))
        p = p.view(p.size(0), -1)
        p = self.policy_fc(p)

        return v, p

    def predict(self, board_tensor: torch.Tensor) -> Tuple[float, np.ndarray]:
        """
        Get predictions for a single board position.

        Args:
            board_tensor: Board tensor of shape (1, 12, 8, 8)

        Returns:
            value: Position evaluation as float
            policy: Move probabilities as numpy array of shape (64, 64)
        """
        self.eval()
        with torch.no_grad():
            value, policy_logits = self(board_tensor)
            policy_probs = F.softmax(policy_logits, dim=1)

        return value.item(), policy_probs.numpy().reshape(64, 64)


def board_to_tensor(board: chess.Board) -> torch.Tensor:
    """
    Convert a chess.Board to a tensor representation.

    The board is encoded as a 12x8x8 tensor:
    - Channels 0-5: White pieces (P, N, B, R, Q, K)
    - Channels 6-11: Black pieces (p, n, b, r, q, k)

    Each channel is a binary 8x8 grid indicating piece locations.

    Args:
        board: A python-chess Board object

    Returns:
        Tensor of shape (1, 12, 8, 8) ready for the neural network
    """
    tensor = np.zeros((12, 8, 8), dtype=np.float32)

    piece_to_channel = {
        (chess.PAWN, chess.WHITE): 0,
        (chess.KNIGHT, chess.WHITE): 1,
        (chess.BISHOP, chess.WHITE): 2,
        (chess.ROOK, chess.WHITE): 3,
        (chess.QUEEN, chess.WHITE): 4,
        (chess.KING, chess.WHITE): 5,
        (chess.PAWN, chess.BLACK): 6,
        (chess.KNIGHT, chess.BLACK): 7,
        (chess.BISHOP, chess.BLACK): 8,
        (chess.ROOK, chess.BLACK): 9,
        (chess.QUEEN, chess.BLACK): 10,
        (chess.KING, chess.BLACK): 11,
    }

    for square in chess.SQUARES:
        piece = board.piece_at(square)
        if piece is not None:
            channel = piece_to_channel[(piece.piece_type, piece.color)]
            row = 7 - (square // 8)
            col = square % 8
            tensor[channel, row, col] = 1.0

    return torch.from_numpy(tensor).unsqueeze(0)


def fen_to_tensor(fen: str) -> torch.Tensor:
    """Convert FEN string to tensor representation."""
    board = chess.Board(fen)
    return board_to_tensor(board)


def get_legal_move_mask(board: chess.Board) -> np.ndarray:
    """
    Create a mask of legal moves for a given board position.

    Returns:
        Binary mask of shape (64, 64) where mask[from_sq, to_sq] = 1 for legal moves
    """
    mask = np.zeros((64, 64), dtype=np.float32)

    for move in board.legal_moves:
        from_sq = move.from_square
        to_sq = move.to_square
        mask[from_sq, to_sq] = 1.0

    return mask


class ChessNetLite(nn.Module):
    """
    Lighter version of ChessNet for faster inference.
    Uses fewer residual blocks but maintains the dual-head architecture.
    """

    def __init__(self):
        super().__init__()

        self.conv1 = nn.Conv2d(12, 64, kernel_size=3, padding=1)
        self.bn1 = nn.BatchNorm2d(64)
        self.conv2 = nn.Conv2d(64, 128, kernel_size=3, padding=1)
        self.bn2 = nn.BatchNorm2d(128)
        self.conv3 = nn.Conv2d(128, 128, kernel_size=3, padding=1)
        self.bn3 = nn.BatchNorm2d(128)
        self.conv4 = nn.Conv2d(128, 128, kernel_size=3, padding=1)
        self.bn4 = nn.BatchNorm2d(128)

        self.value_fc1 = nn.Linear(128 * 64, 256)
        self.value_fc2 = nn.Linear(256, 1)

        self.policy_fc1 = nn.Linear(128 * 64, 512)
        self.policy_fc2 = nn.Linear(512, 64 * 64)

    def forward(self, x: torch.Tensor) -> Tuple[torch.Tensor, torch.Tensor]:
        x = F.relu(self.bn1(self.conv1(x)))
        x = F.relu(self.bn2(self.conv2(x)))
        x = F.relu(self.bn3(self.conv3(x)))
        x = F.relu(self.bn4(self.conv4(x)))

        flat = x.view(x.size(0), -1)

        v = F.relu(self.value_fc1(flat))
        v = torch.tanh(self.value_fc2(v))

        p = F.relu(self.policy_fc1(flat))
        p = self.policy_fc2(p)

        return v, p


if __name__ == "__main__":
    print("Testing ChessNet architecture...")

    model = ChessNet()
    total_params = sum(p.numel() for p in model.parameters())
    print(f"Total parameters: {total_params:,}")

    board = chess.Board()
    tensor = board_to_tensor(board)
    print(f"Input shape: {tensor.shape}")

    value, policy = model(tensor)
    print(f"Value output shape: {value.shape}")
    print(f"Policy output shape: {policy.shape}")
    print(f"Initial position evaluation: {value.item():.4f}")

    print("\nTesting ChessNetLite...")
    lite_model = ChessNetLite()
    lite_params = sum(p.numel() for p in lite_model.parameters())
    print(f"Lite model parameters: {lite_params:,}")

    v, p = lite_model(tensor)
    print(f"Lite value: {v.item():.4f}")

    print("\nAll tests passed!")
