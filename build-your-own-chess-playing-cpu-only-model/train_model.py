#!/usr/bin/env python3
"""
train_model.py - Train the Dual-Head Chess Neural Network

This script trains our chess neural network using the dataset generated from
Stockfish 19. The network learns two things simultaneously:

1. VALUE PREDICTION: How good is the current position? (-1 to +1)
2. POLICY PREDICTION: What are the best moves to consider?

After training, the model is exported to ONNX format for fast CPU inference.
"""

import torch
import torch.nn as nn
import torch.optim as optim
from torch.utils.data import Dataset, DataLoader
import pandas as pd
import numpy as np
from tqdm import tqdm
import os
import argparse
from typing import Tuple, Optional
import chess

from chess_model import ChessNet, ChessNetLite, fen_to_tensor


class ChessDataset(Dataset):
    """PyTorch Dataset for chess positions and evaluations."""

    def __init__(self, csv_path: str, max_samples: Optional[int] = None):
        print(f"Loading dataset from {csv_path}...")
        self.df = pd.read_csv(csv_path)

        if max_samples is not None:
            self.df = self.df.head(max_samples)

        print(f"Dataset loaded: {len(self.df):,} positions")

        self._preprocess()

    def _preprocess(self):
        """Preprocess and cache tensor conversions."""
        print("Preprocessing board positions...")
        self.tensors = []
        self.values = []
        self.policy_targets = []

        for idx in tqdm(range(len(self.df)), desc="Converting to tensors"):
            row = self.df.iloc[idx]

            try:
                tensor = fen_to_tensor(row["fen"])
                self.tensors.append(tensor.squeeze(0))

                value = float(row["evaluation"])
                self.values.append(value)

                from_sq = int(row["move_from"])
                to_sq = int(row["move_to"])
                policy_idx = from_sq * 64 + to_sq
                self.policy_targets.append(policy_idx)

            except Exception as e:
                print(f"Error processing row {idx}: {e}")
                continue

        print(f"Preprocessed {len(self.tensors):,} positions successfully")

    def __len__(self) -> int:
        return len(self.tensors)

    def __getitem__(self, idx: int) -> Tuple[torch.Tensor, torch.Tensor, torch.Tensor]:
        return (
            self.tensors[idx],
            torch.tensor([self.values[idx]], dtype=torch.float32),
            torch.tensor(self.policy_targets[idx], dtype=torch.long)
        )


def train_epoch(
    model: nn.Module,
    dataloader: DataLoader,
    optimizer: optim.Optimizer,
    value_criterion: nn.Module,
    policy_criterion: nn.Module,
    device: torch.device,
    value_weight: float = 1.0,
    policy_weight: float = 1.0
) -> Tuple[float, float, float]:
    """Train for one epoch."""
    model.train()
    total_loss = 0.0
    total_value_loss = 0.0
    total_policy_loss = 0.0
    num_batches = 0

    pbar = tqdm(dataloader, desc="Training")

    for boards, values, policies in pbar:
        boards = boards.to(device)
        values = values.to(device)
        policies = policies.to(device)

        optimizer.zero_grad()

        pred_values, pred_policies = model(boards)

        value_loss = value_criterion(pred_values, values)
        policy_loss = policy_criterion(pred_policies, policies)

        loss = value_weight * value_loss + policy_weight * policy_loss

        loss.backward()
        optimizer.step()

        total_loss += loss.item()
        total_value_loss += value_loss.item()
        total_policy_loss += policy_loss.item()
        num_batches += 1

        pbar.set_postfix({
            "loss": f"{loss.item():.4f}",
            "v_loss": f"{value_loss.item():.4f}",
            "p_loss": f"{policy_loss.item():.4f}"
        })

    return (
        total_loss / num_batches,
        total_value_loss / num_batches,
        total_policy_loss / num_batches
    )


def validate(
    model: nn.Module,
    dataloader: DataLoader,
    value_criterion: nn.Module,
    policy_criterion: nn.Module,
    device: torch.device
) -> Tuple[float, float, float, float]:
    """Validate the model."""
    model.eval()
    total_value_loss = 0.0
    total_policy_loss = 0.0
    correct_policy = 0
    total = 0

    with torch.no_grad():
        for boards, values, policies in dataloader:
            boards = boards.to(device)
            values = values.to(device)
            policies = policies.to(device)

            pred_values, pred_policies = model(boards)

            total_value_loss += value_criterion(pred_values, values).item()
            total_policy_loss += policy_criterion(pred_policies, policies).item()

            _, predicted = pred_policies.max(1)
            correct_policy += (predicted == policies).sum().item()
            total += policies.size(0)

    num_batches = len(dataloader)
    policy_accuracy = correct_policy / total if total > 0 else 0

    return (
        total_value_loss / num_batches,
        total_policy_loss / num_batches,
        policy_accuracy,
        (total_value_loss + total_policy_loss) / num_batches
    )


def export_to_onnx(
    model: nn.Module,
    output_path: str,
    device: torch.device
):
    """Export the trained model to ONNX format."""
    print(f"\nExporting model to ONNX: {output_path}")

    model.eval()
    model.to(device)

    dummy_input = torch.randn(1, 12, 8, 8).to(device)

    torch.onnx.export(
        model,
        dummy_input,
        output_path,
        export_params=True,
        opset_version=13,
        do_constant_folding=True,
        input_names=["board"],
        output_names=["value", "policy"],
        dynamic_axes={
            "board": {0: "batch_size"},
            "value": {0: "batch_size"},
            "policy": {0: "batch_size"}
        }
    )

    file_size = os.path.getsize(output_path) / 1024
    print(f"ONNX model exported successfully!")
    print(f"  File: {output_path}")
    print(f"  Size: {file_size:.1f} KB")


def train(
    dataset_path: str = "chess_dataset.csv",
    output_dir: str = "model",
    epochs: int = 50,
    batch_size: int = 128,
    learning_rate: float = 0.001,
    use_lite_model: bool = False,
    max_samples: Optional[int] = None,
    validation_split: float = 0.1
):
    """Main training function."""
    print("=" * 60)
    print("  CHESS AI TRAINING - Dual-Head Neural Network")
    print("=" * 60)

    device = torch.device("cuda" if torch.cuda.is_available() else "cpu")
    print(f"Using device: {device}")

    os.makedirs(output_dir, exist_ok=True)

    dataset = ChessDataset(dataset_path, max_samples)

    val_size = int(len(dataset) * validation_split)
    train_size = len(dataset) - val_size
    train_dataset, val_dataset = torch.utils.data.random_split(
        dataset, [train_size, val_size]
    )

    print(f"Training samples: {train_size:,}")
    print(f"Validation samples: {val_size:,}")

    train_loader = DataLoader(
        train_dataset,
        batch_size=batch_size,
        shuffle=True,
        num_workers=0,
        pin_memory=True if device.type == "cuda" else False
    )
    val_loader = DataLoader(
        val_dataset,
        batch_size=batch_size,
        shuffle=False,
        num_workers=0
    )

    if use_lite_model:
        model = ChessNetLite()
        print("Using ChessNetLite (faster inference)")
    else:
        model = ChessNet()
        print("Using ChessNet (full model)")

    model = model.to(device)

    total_params = sum(p.numel() for p in model.parameters())
    print(f"Total parameters: {total_params:,}")

    optimizer = optim.AdamW(model.parameters(), lr=learning_rate, weight_decay=1e-4)
    scheduler = optim.lr_scheduler.CosineAnnealingLR(optimizer, T_max=epochs)

    value_criterion = nn.MSELoss()
    policy_criterion = nn.CrossEntropyLoss()

    best_val_loss = float("inf")
    best_epoch = 0

    print("\n" + "=" * 60)
    print("  STARTING TRAINING")
    print("=" * 60)

    for epoch in range(1, epochs + 1):
        print(f"\n--- Epoch {epoch}/{epochs} ---")

        train_loss, train_v_loss, train_p_loss = train_epoch(
            model, train_loader, optimizer,
            value_criterion, policy_criterion, device
        )

        val_v_loss, val_p_loss, val_acc, val_loss = validate(
            model, val_loader, value_criterion, policy_criterion, device
        )

        scheduler.step()

        print(f"  Train Loss: {train_loss:.4f} (V: {train_v_loss:.4f}, P: {train_p_loss:.4f})")
        print(f"  Val Loss: {val_loss:.4f} (V: {val_v_loss:.4f}, P: {val_p_loss:.4f})")
        print(f"  Policy Accuracy: {val_acc*100:.2f}%")
        print(f"  Learning Rate: {scheduler.get_last_lr()[0]:.6f}")

        if val_loss < best_val_loss:
            best_val_loss = val_loss
            best_epoch = epoch
            torch.save(model.state_dict(), os.path.join(output_dir, "chess_model_best.pt"))
            print("  -> New best model saved!")

        if epoch % 10 == 0:
            torch.save(model.state_dict(), os.path.join(output_dir, f"chess_model_epoch_{epoch}.pt"))

    print("\n" + "=" * 60)
    print("  TRAINING COMPLETE!")
    print("=" * 60)
    print(f"  Best epoch: {best_epoch}")
    print(f"  Best validation loss: {best_val_loss:.4f}")

    model.load_state_dict(torch.load(os.path.join(output_dir, "chess_model_best.pt")))

    onnx_path = os.path.join(output_dir, "chess_model.onnx")
    export_to_onnx(model, onnx_path, torch.device("cpu"))

    print("\n" + "=" * 60)
    print("  MODEL FILES")
    print("=" * 60)
    print(f"  PyTorch: {os.path.join(output_dir, 'chess_model_best.pt')}")
    print(f"  ONNX: {onnx_path}")
    print("=" * 60)


def main():
    parser = argparse.ArgumentParser(
        description="Train the dual-head chess neural network"
    )
    parser.add_argument(
        "--dataset", "-d",
        type=str,
        default="chess_dataset.csv",
        help="Path to the chess dataset CSV"
    )
    parser.add_argument(
        "--output", "-o",
        type=str,
        default="model",
        help="Output directory for model files"
    )
    parser.add_argument(
        "--epochs", "-e",
        type=int,
        default=50,
        help="Number of training epochs"
    )
    parser.add_argument(
        "--batch-size", "-b",
        type=int,
        default=128,
        help="Training batch size"
    )
    parser.add_argument(
        "--lr",
        type=float,
        default=0.001,
        help="Learning rate"
    )
    parser.add_argument(
        "--lite",
        action="store_true",
        help="Use the lighter model architecture"
    )
    parser.add_argument(
        "--max-samples",
        type=int,
        default=None,
        help="Maximum number of samples to use (for testing)"
    )

    args = parser.parse_args()

    train(
        dataset_path=args.dataset,
        output_dir=args.output,
        epochs=args.epochs,
        batch_size=args.batch_size,
        learning_rate=args.lr,
        use_lite_model=args.lite,
        max_samples=args.max_samples
    )


if __name__ == "__main__":
    main()
