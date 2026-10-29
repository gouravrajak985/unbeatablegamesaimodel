# Model Training

This document explains how we train the neural network using the generated dataset.

---

## Training Overview

```
┌─────────────────────────────────────────────────────────────────────┐
│                     TRAINING PIPELINE                                │
│                                                                      │
│  ┌─────────────┐                                                    │
│  │ chess_      │                                                    │
│  │ dataset.csv │                                                    │
│  └──────┬──────┘                                                    │
│         │                                                           │
│         ▼                                                           │
│  ┌─────────────┐     ┌─────────────┐     ┌─────────────┐           │
│  │   Load &    │────►│   Create    │────►│   Split     │           │
│  │   Parse     │     │   Tensors   │     │ Train/Val   │           │
│  └─────────────┘     └─────────────┘     └──────┬──────┘           │
│                                                  │                   │
│                      ┌───────────────────────────┘                   │
│                      │                                               │
│                      ▼                                               │
│  ┌─────────────────────────────────────────────────────────────┐    │
│  │                    TRAINING LOOP                             │    │
│  │  for epoch in 1..50:                                        │    │
│  │    ┌─────────────────────────────────────────────────────┐  │    │
│  │    │  for batch in training_data:                        │  │    │
│  │    │    1. Forward pass (get predictions)                │  │    │
│  │    │    2. Calculate loss (value + policy)               │  │    │
│  │    │    3. Backward pass (compute gradients)             │  │    │
│  │    │    4. Update weights (optimizer.step)               │  │    │
│  │    └─────────────────────────────────────────────────────┘  │    │
│  │    Validate on held-out data                                │    │
│  │    Save best model                                          │    │
│  └─────────────────────────────────────────────────────────────┘    │
│                      │                                               │
│                      ▼                                               │
│  ┌─────────────┐     ┌─────────────┐                                │
│  │ PyTorch     │────►│ ONNX        │                                │
│  │ .pt file    │     │ .onnx file  │                                │
│  └─────────────┘     └─────────────┘                                │
└─────────────────────────────────────────────────────────────────────┘
```

---

## Code Walkthrough

### File: `train_model.py`

### Step 1: Create Dataset Class

```python
class ChessDataset(Dataset):
    """PyTorch Dataset for chess positions and evaluations."""
    
    def __init__(self, csv_path: str, max_samples: Optional[int] = None):
        # Load CSV file
        self.df = pd.read_csv(csv_path)
        
        if max_samples is not None:
            self.df = self.df.head(max_samples)
        
        # Preprocess all data
        self._preprocess()
    
    def _preprocess(self):
        """Convert FEN strings to tensors (done once, cached)."""
        self.tensors = []
        self.values = []
        self.policy_targets = []
        
        for idx in range(len(self.df)):
            row = self.df.iloc[idx]
            
            # Convert FEN to tensor (12×8×8)
            tensor = fen_to_tensor(row["fen"])
            self.tensors.append(tensor.squeeze(0))
            
            # Store normalized evaluation [-1, +1]
            value = float(row["evaluation"])
            self.values.append(value)
            
            # Calculate policy index (from_sq * 64 + to_sq)
            from_sq = int(row["move_from"])
            to_sq = int(row["move_to"])
            policy_idx = from_sq * 64 + to_sq
            self.policy_targets.append(policy_idx)
    
    def __len__(self) -> int:
        return len(self.tensors)
    
    def __getitem__(self, idx: int):
        """Return (board_tensor, value, policy_index)."""
        return (
            self.tensors[idx],                                    # [12, 8, 8]
            torch.tensor([self.values[idx]], dtype=torch.float32), # [1]
            torch.tensor(self.policy_targets[idx], dtype=torch.long) # scalar
        )
```

**Key Points:**
- `__getitem__` is called by DataLoader to get batches
- FEN → Tensor conversion is done once during `__init__`
- Policy target is a single index (0-4095) for the correct move

### Step 2: Define Loss Functions

```python
# Value loss: Mean Squared Error
value_criterion = nn.MSELoss()

# Policy loss: Cross-Entropy (classification)
policy_criterion = nn.CrossEntropyLoss()
```

**Value Loss (MSE):**
```
Loss = (prediction - target)²

Example:
  Prediction: +0.3
  Target: +0.5 (Stockfish evaluation)
  Loss: (0.3 - 0.5)² = 0.04
```

**Policy Loss (Cross-Entropy):**
```
Loss = -log(probability of correct move)

Example:
  Correct move index: 924 (e2e4)
  Model's probability for index 924: 0.15
  Loss: -log(0.15) = 1.90
  
  (If model assigned 0.90 probability:)
  Loss: -log(0.90) = 0.11 (much lower!)
```

### Step 3: Training Loop

```python
def train_epoch(model, dataloader, optimizer, value_criterion, policy_criterion, device):
    """Train for one epoch."""
    
    model.train()  # Set to training mode (enables dropout, batch norm updates)
    
    for boards, values, policies in dataloader:
        # Move data to GPU/CPU
        boards = boards.to(device)    # [batch, 12, 8, 8]
        values = values.to(device)    # [batch, 1]
        policies = policies.to(device) # [batch]
        
        # Clear gradients from previous batch
        optimizer.zero_grad()
        
        # Forward pass: get predictions
        pred_values, pred_policies = model(boards)
        # pred_values: [batch, 1]
        # pred_policies: [batch, 4096]
        
        # Calculate losses
        value_loss = value_criterion(pred_values, values)
        policy_loss = policy_criterion(pred_policies, policies)
        
        # Combine losses
        total_loss = value_loss + policy_loss
        
        # Backward pass: compute gradients
        total_loss.backward()
        
        # Update weights
        optimizer.step()
```

**Understanding the Training Loop:**

```
┌─────────────────────────────────────────────────────────────────┐
│  BATCH: [32 chess positions]                                    │
│                                                                  │
│  Step 1: FORWARD PASS                                           │
│  ┌────────────────────────────────────────────────────────────┐ │
│  │  Input: 32 × 12 × 8 × 8 tensors                           │ │
│  │                    ↓                                       │ │
│  │           [Neural Network]                                 │ │
│  │                    ↓                                       │ │
│  │  Output: values [32, 1], policies [32, 4096]              │ │
│  └────────────────────────────────────────────────────────────┘ │
│                                                                  │
│  Step 2: COMPUTE LOSS                                           │
│  ┌────────────────────────────────────────────────────────────┐ │
│  │  value_loss = MSE(pred_values, true_values)               │ │
│  │  policy_loss = CrossEntropy(pred_policies, true_moves)    │ │
│  │  total_loss = value_loss + policy_loss                    │ │
│  └────────────────────────────────────────────────────────────┘ │
│                                                                  │
│  Step 3: BACKWARD PASS                                          │
│  ┌────────────────────────────────────────────────────────────┐ │
│  │  total_loss.backward()                                    │ │
│  │  → Computes ∂loss/∂weight for ALL weights in network     │ │
│  │  → Gradients stored in weight.grad                        │ │
│  └────────────────────────────────────────────────────────────┘ │
│                                                                  │
│  Step 4: UPDATE WEIGHTS                                         │
│  ┌────────────────────────────────────────────────────────────┐ │
│  │  optimizer.step()                                         │ │
│  │  → weight = weight - learning_rate × gradient             │ │
│  └────────────────────────────────────────────────────────────┘ │
└─────────────────────────────────────────────────────────────────┘
```

### Step 4: Validation

```python
def validate(model, dataloader, value_criterion, policy_criterion, device):
    """Evaluate model on validation set."""
    
    model.eval()  # Set to evaluation mode
    
    with torch.no_grad():  # Don't compute gradients
        for boards, values, policies in dataloader:
            boards = boards.to(device)
            values = values.to(device)
            policies = policies.to(device)
            
            # Get predictions
            pred_values, pred_policies = model(boards)
            
            # Calculate losses
            total_value_loss += value_criterion(pred_values, values).item()
            total_policy_loss += policy_criterion(pred_policies, policies).item()
            
            # Calculate policy accuracy
            _, predicted = pred_policies.max(1)  # Get index of highest probability
            correct += (predicted == policies).sum().item()
    
    return average_loss, policy_accuracy
```

**Why Validation?**
- Checks if model generalizes to unseen data
- Prevents overfitting (memorizing training data)
- We save the model with best validation loss

### Step 5: Export to ONNX

```python
def export_to_onnx(model, output_path, device):
    """Convert PyTorch model to ONNX format."""
    
    model.eval()
    model.to(device)
    
    # Create dummy input matching expected shape
    dummy_input = torch.randn(1, 12, 8, 8).to(device)
    
    # Export
    torch.onnx.export(
        model,
        dummy_input,
        output_path,
        export_params=True,      # Store trained weights
        opset_version=13,        # ONNX version
        input_names=["board"],   # Name for input
        output_names=["value", "policy"],  # Names for outputs
        dynamic_axes={           # Allow variable batch sizes
            "board": {0: "batch_size"},
            "value": {0: "batch_size"},
            "policy": {0: "batch_size"}
        }
    )
```

**Why ONNX?**
- Optimized for inference (faster than PyTorch)
- Works without Python (can be used in C++, JavaScript, etc.)
- Smaller memory footprint
- Cross-platform compatibility

---

## Training Configuration

### Optimizer: AdamW

```python
optimizer = optim.AdamW(
    model.parameters(),
    lr=0.001,           # Learning rate
    weight_decay=1e-4   # L2 regularization
)
```

**Adam** = Adaptive Moment Estimation
- Adapts learning rate for each parameter
- Uses momentum (remembers previous gradients)
- **AdamW** adds weight decay for regularization

### Learning Rate Scheduler

```python
scheduler = optim.lr_scheduler.CosineAnnealingLR(
    optimizer,
    T_max=epochs  # Number of epochs
)
```

**Cosine Annealing:**
```
LR
 │     _____
 │   /       \
 │  /         \
 │ /           \
 │/             \_____
 └─────────────────────► Epoch
   0           50
```
- Starts high, decreases smoothly
- Reaches minimum at end
- Helps fine-tune in later epochs

---

## Running Training

### Basic Usage
```bash
cd build-your-own-chess-playing-cpu-only-model

python3 train_model.py --dataset chess_dataset.csv
```

### With Options
```bash
python3 train_model.py \
    --dataset chess_dataset.csv \
    --epochs 50 \
    --batch-size 128 \
    --lr 0.001 \
    --output model
```

### Use Lite Model (Faster)
```bash
python3 train_model.py --dataset chess_dataset.csv --lite
```

### Command Line Arguments

| Argument | Short | Default | Description |
|----------|-------|---------|-------------|
| `--dataset` | `-d` | chess_dataset.csv | Input CSV |
| `--output` | `-o` | model | Output directory |
| `--epochs` | `-e` | 50 | Training epochs |
| `--batch-size` | `-b` | 128 | Batch size |
| `--lr` | - | 0.001 | Learning rate |
| `--lite` | - | False | Use lighter model |
| `--max-samples` | - | None | Limit training samples |

---

## Understanding Output

### During Training
```
============================================================
  CHESS AI TRAINING - Dual-Head Neural Network
============================================================
Using device: cpu
Dataset loaded: 5,000 positions
Training samples: 4,500
Validation samples: 500
Using ChessNetLite (faster inference)
Total parameters: 8,847,105

============================================================
  STARTING TRAINING
============================================================

--- Epoch 1/10 ---
Training: 100%|██████████| 36/36 [00:03<00:00,  9.50it/s, loss=7.2, v_loss=0.28, p_loss=6.9]
  Train Loss: 7.2145 (V: 0.2801, P: 6.9344)
  Val Loss: 6.8521 (V: 0.2434, P: 6.6087)
  Policy Accuracy: 1.20%
  Learning Rate: 0.000990
  -> New best model saved!

--- Epoch 10/10 ---
Training: 100%|██████████| 36/36 [00:03<00:00,  9.80it/s, loss=4.8, v_loss=0.10, p_loss=4.7]
  Train Loss: 4.8234 (V: 0.1012, P: 4.7222)
  Val Loss: 5.1201 (V: 0.1156, P: 5.0045)
  Policy Accuracy: 4.80%
  Learning Rate: 0.000095
```

### Key Metrics

| Metric | Meaning | Good Values |
|--------|---------|-------------|
| **Train Loss** | Error on training data | Decreasing |
| **Val Loss** | Error on validation data | Lower than train |
| **V Loss** | Value head error | < 0.2 |
| **P Loss** | Policy head error | < 5.0 |
| **Policy Accuracy** | % correct move predictions | 5-15% (hard task!) |

**Note:** Policy accuracy is low because there are many good moves in most positions. The model learns to assign high probability to several good moves, not just one.

---

## Output Files

After training:
```
model/
├── chess_model_best.pt      # Best PyTorch checkpoint
├── chess_model_epoch_10.pt  # Checkpoint at epoch 10
├── chess_model.onnx         # ONNX model (for inference)
└── chess_model.onnx.data    # ONNX weights (separate file)
```

---

## Tips for Better Training

1. **More Data**: 50,000+ positions recommended
2. **Longer Training**: 50+ epochs for full model
3. **Higher Quality Data**: Use longer Stockfish analysis time
4. **GPU Training**: Much faster if available (CUDA)
5. **Hyperparameter Tuning**: Try different learning rates

---

## Next: [Backend Architecture](./06-BACKEND-ARCHITECTURE.md)
