# Neural Network Architecture

This document explains the neural network we built for chess position evaluation.

---

## Overview

Our network is a **Dual-Head Convolutional Neural Network** inspired by AlphaZero.

```
┌────────────────────────────────────────────────────────────────┐
│                    ChessNet Architecture                        │
├────────────────────────────────────────────────────────────────┤
│                                                                 │
│  INPUT: 12 × 8 × 8 Tensor                                      │
│  (12 piece channels, 8×8 board)                                │
│         │                                                       │
│         ▼                                                       │
│  ┌─────────────────────────────┐                               │
│  │  Conv2d(12 → 128, 3×3)     │  ← Initial convolution        │
│  │  BatchNorm2d + ReLU         │                               │
│  └──────────────┬──────────────┘                               │
│                 │                                               │
│                 ▼                                               │
│  ┌─────────────────────────────┐                               │
│  │     RESIDUAL TOWER          │                               │
│  │  ┌───────────────────────┐  │                               │
│  │  │  Residual Block ×8    │  │  ← 8 blocks (128 channels)   │
│  │  │  Conv → BN → ReLU     │  │                               │
│  │  │  Conv → BN + Skip     │  │                               │
│  │  └───────────────────────┘  │                               │
│  └──────────────┬──────────────┘                               │
│                 │                                               │
│        ┌────────┴────────┐                                     │
│        │                 │                                     │
│        ▼                 ▼                                     │
│  ┌───────────┐     ┌───────────┐                               │
│  │VALUE HEAD │     │POLICY HEAD│                               │
│  │Conv 1×1   │     │Conv 1×1   │                               │
│  │FC 64→256  │     │FC→4096    │                               │
│  │FC 256→1   │     │           │                               │
│  │tanh()     │     │           │                               │
│  └─────┬─────┘     └─────┬─────┘                               │
│        │                 │                                      │
│        ▼                 ▼                                      │
│   VALUE: [-1, +1]   POLICY: [4096]                             │
│   (who's winning)   (move probabilities)                       │
└────────────────────────────────────────────────────────────────┘
```

---

## Input Representation

### Board to Tensor

The chess board is converted to a **12 × 8 × 8** tensor:

```
Channel 0:  White Pawns     ♙
Channel 1:  White Knights   ♘
Channel 2:  White Bishops   ♗
Channel 3:  White Rooks     ♖
Channel 4:  White Queen     ♕
Channel 5:  White King      ♔
Channel 6:  Black Pawns     ♟
Channel 7:  Black Knights   ♞
Channel 8:  Black Bishops   ♝
Channel 9:  Black Rooks     ♜
Channel 10: Black Queen     ♛
Channel 11: Black King      ♚
```

**Example: Starting Position**

Channel 0 (White Pawns):
```
0 0 0 0 0 0 0 0
0 0 0 0 0 0 0 0
0 0 0 0 0 0 0 0
0 0 0 0 0 0 0 0
0 0 0 0 0 0 0 0
0 0 0 0 0 0 0 0
1 1 1 1 1 1 1 1  ← Rank 2 (all white pawns)
0 0 0 0 0 0 0 0
```

Channel 3 (White Rooks):
```
0 0 0 0 0 0 0 0
0 0 0 0 0 0 0 0
0 0 0 0 0 0 0 0
0 0 0 0 0 0 0 0
0 0 0 0 0 0 0 0
0 0 0 0 0 0 0 0
0 0 0 0 0 0 0 0
1 0 0 0 0 0 0 1  ← a1 and h1
```

### Code Implementation

```python
def board_to_tensor(board: chess.Board) -> torch.Tensor:
    """Convert chess.Board to 12×8×8 tensor."""
    tensor = np.zeros((12, 8, 8), dtype=np.float32)
    
    # Mapping piece types to channels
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
    
    # Place each piece
    for square in chess.SQUARES:  # 0 to 63
        piece = board.piece_at(square)
        if piece is not None:
            channel = piece_to_channel[(piece.piece_type, piece.color)]
            row = 7 - (square // 8)  # Flip for visual representation
            col = square % 8
            tensor[channel, row, col] = 1.0
    
    return torch.from_numpy(tensor).unsqueeze(0)  # Add batch dimension
```

---

## Network Components

### 1. Initial Convolution

```python
self.conv_input = nn.Conv2d(12, 128, kernel_size=3, padding=1)
self.bn_input = nn.BatchNorm2d(128)
```

**What it does:**
- Takes 12-channel input
- Outputs 128 feature channels
- 3×3 kernel with padding preserves 8×8 spatial size
- BatchNorm normalizes activations
- ReLU adds non-linearity

### 2. Residual Blocks

```python
class ResidualBlock(nn.Module):
    def __init__(self, channels: int):
        super().__init__()
        self.conv1 = nn.Conv2d(channels, channels, kernel_size=3, padding=1)
        self.bn1 = nn.BatchNorm2d(channels)
        self.conv2 = nn.Conv2d(channels, channels, kernel_size=3, padding=1)
        self.bn2 = nn.BatchNorm2d(channels)

    def forward(self, x: torch.Tensor) -> torch.Tensor:
        residual = x                    # Save input
        x = F.relu(self.bn1(self.conv1(x)))  # Conv → BN → ReLU
        x = self.bn2(self.conv2(x))          # Conv → BN
        x = F.relu(x + residual)             # Add skip connection + ReLU
        return x
```

**Why Residual Connections?**

```
Input ──────────────────────────────► (+) ──► Output
   │                                    ▲
   │    ┌──────────┐    ┌──────────┐   │
   └───►│ Conv+BN  │───►│ Conv+BN  │───┘
        │ + ReLU   │    │          │
        └──────────┘    └──────────┘
```

- Helps gradients flow during training
- Enables training deeper networks
- Network can learn to "do nothing" if needed

### 3. Value Head

```python
# 1×1 convolution to reduce channels
self.value_conv = nn.Conv2d(128, 1, kernel_size=1)
self.value_bn = nn.BatchNorm2d(1)

# Fully connected layers
self.value_fc1 = nn.Linear(64, 256)   # 1×8×8 = 64 inputs
self.value_fc2 = nn.Linear(256, 1)    # Single output

# Forward pass
v = F.relu(self.value_bn(self.value_conv(x)))  # [batch, 1, 8, 8]
v = v.view(v.size(0), -1)                       # Flatten to [batch, 64]
v = F.relu(self.value_fc1(v))                   # [batch, 256]
v = torch.tanh(self.value_fc2(v))               # [batch, 1] in [-1, +1]
```

**Output:** Single value in range **[-1, +1]**
- `-1` = Black winning
- `0` = Equal position
- `+1` = White winning

### 4. Policy Head

```python
# 1×1 convolution
self.policy_conv = nn.Conv2d(128, 32, kernel_size=1)
self.policy_bn = nn.BatchNorm2d(32)

# Fully connected to all possible moves
self.policy_fc = nn.Linear(32 * 64, 64 * 64)  # 4096 outputs

# Forward pass
p = F.relu(self.policy_bn(self.policy_conv(x)))  # [batch, 32, 8, 8]
p = p.view(p.size(0), -1)                         # [batch, 2048]
p = self.policy_fc(p)                             # [batch, 4096]
```

**Output:** 4096 logits (64 from-squares × 64 to-squares)
- Index `i*64 + j` = move from square `i` to square `j`
- Apply softmax to get probabilities

---

## Model Variants

### ChessNet (Full Model)
- 8 residual blocks
- 128 channels
- ~10.8 million parameters
- Higher accuracy, slower inference

### ChessNetLite (Lighter Model)
- 4 convolutional layers (no residual blocks)
- 64→128→128→128 channels
- ~8.8 million parameters
- Faster inference, slightly lower accuracy

```python
class ChessNetLite(nn.Module):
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
        
        # Value head
        self.value_fc1 = nn.Linear(128 * 64, 256)
        self.value_fc2 = nn.Linear(256, 1)
        
        # Policy head
        self.policy_fc1 = nn.Linear(128 * 64, 512)
        self.policy_fc2 = nn.Linear(512, 64 * 64)
```

---

## Key Concepts Explained

### Convolution (Conv2d)
Slides a small filter over the image to detect patterns.

```
Input:           Filter (3×3):      Output:
1 2 3 4 5        1 0 1              
2 3 4 5 6        0 1 0              12 ...
3 4 5 6 7   ×    1 0 1       =      ...
4 5 6 7 8
5 6 7 8 9

Sum = 1*1 + 0*2 + 1*3 + 0*2 + 1*3 + 0*4 + 1*3 + 0*4 + 1*5 = 12
```

### Batch Normalization
Normalizes layer outputs to have mean=0, std=1.
- Speeds up training
- Allows higher learning rates
- Acts as regularization

### ReLU (Rectified Linear Unit)
```
ReLU(x) = max(0, x)

Input:  [-2, -1, 0, 1, 2]
Output: [ 0,  0, 0, 1, 2]
```
- Adds non-linearity
- Simple and fast
- Helps with vanishing gradient

### Tanh (Hyperbolic Tangent)
```
tanh(x) = (e^x - e^(-x)) / (e^x + e^(-x))

Range: [-1, +1]
```
- Squishes output to desired range
- Used for value head output

---

## Parameter Count

```python
# Calculate total parameters
def count_parameters(model):
    return sum(p.numel() for p in model.parameters())

model = ChessNet()
print(f"Total parameters: {count_parameters(model):,}")
# Output: Total parameters: 10,793,572
```

**Breakdown:**
```
Input conv:     12 × 128 × 3 × 3 + 128 bias    =    13,952
BatchNorm:      128 × 2                         =       256
Residual ×8:    8 × (128×128×3×3×2 + 256×2)    = 2,363,392
Value head:     128×1 + 64×256 + 256×1          =    16,897
Policy head:    128×32 + 2048×4096              = 8,392,704
                                        TOTAL:   10,787,201
```

---

## Next: [Dataset Generation](./04-DATASET-GENERATION.md)
