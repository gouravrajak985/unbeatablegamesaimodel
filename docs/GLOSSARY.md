# Glossary

Complete dictionary of terms used in this project.

---

## A

### Activation Function
A mathematical function applied to a neuron's output to introduce non-linearity. Without activation functions, neural networks would only learn linear relationships.
```
Common activations:
- ReLU: max(0, x)
- Tanh: outputs in [-1, +1]
- Sigmoid: outputs in [0, 1]
- Softmax: outputs probabilities summing to 1
```

### Adam / AdamW
Adaptive Moment Estimation - an optimization algorithm that adapts learning rates for each parameter. AdamW adds weight decay for regularization.

### Alpha-Beta Pruning
An optimization technique for the Minimax algorithm that skips branches that cannot affect the final decision, dramatically reducing computation.

### API (Application Programming Interface)
A set of rules for how software components communicate. Our Flask server provides a REST API for the frontend.

---

## B

### Backpropagation
The algorithm for computing gradients in neural networks. It propagates the error backward from the output layer, computing how much each weight contributed to the error.

### Batch
A subset of training data processed together before updating weights. Batch processing is more efficient than processing one sample at a time.
```
batch_size = 128 means 128 chess positions processed together
```

### Batch Normalization (BatchNorm)
A technique that normalizes layer inputs to have mean=0 and std=1. Speeds up training and allows higher learning rates.

---

## C

### Centipawn
A unit of chess evaluation equal to 1/100th of a pawn's value.
```
+100 cp = 1 pawn advantage
+300 cp = ~1 minor piece (bishop/knight)
+500 cp = ~1 rook
+900 cp = ~1 queen
```

### Channel (in CNN)
One layer of a 3D tensor. Our chess representation uses 12 channels (one per piece type).

### Checkpoint
A saved state of a model during training. Allows resuming training or using the best model.

### CNN (Convolutional Neural Network)
A type of neural network that uses convolution operations to detect patterns. Excellent for grid-like data (images, chess boards).

### Convolution
A mathematical operation that slides a small filter over the input to detect local patterns.
```
Input (5×5)     Filter (3×3)     Output (3×3)
  ×     ×     =   
```

### CORS (Cross-Origin Resource Sharing)
A security mechanism that controls which websites can make requests to your API. Required when frontend and backend are on different ports.

### Cross-Entropy Loss
A loss function for classification tasks. Measures the difference between predicted probabilities and actual labels.

---

## D

### Dataset
A collection of input-output pairs used for training. Our chess dataset contains positions with their evaluations and best moves.

### Depth (Search)
How many moves ahead a chess engine looks. Greater depth = stronger play but slower computation.

### Dropout
A regularization technique that randomly sets some neurons to zero during training, preventing overfitting.

### Dual-Head Network
A neural network with two output branches. Our model has a value head (who's winning) and a policy head (best moves).

---

## E

### Elo Rating
A rating system for chess skill. 
```
Beginner: ~800
Club player: ~1400
Strong amateur: ~1800
Master: ~2200
Grandmaster: ~2500
Stockfish: ~3600
```

### Embedding
A learned dense representation of discrete items (like chess positions) in a continuous vector space.

### Epoch
One complete pass through the entire training dataset. Training typically runs for multiple epochs.

### Evaluation (Chess)
A numerical score indicating who is winning a chess position.
```
Positive = White is better
Negative = Black is better
Zero = Equal position
```

---

## F

### Feature Map
The output of a convolutional layer. Each filter produces one feature map detecting a specific pattern.

### FEN (Forsyth-Edwards Notation)
A standard text format for describing a chess position.
```
rnbqkbnr/pppppppp/8/8/8/8/PPPPPPPP/RNBQKBNR w KQkq - 0 1
│                                          │ │    │ │ │
│                                          │ │    │ │ └─ Move number
│                                          │ │    │ └─── Halfmove clock
│                                          │ │    └───── En passant
│                                          │ └────────── Castling rights
│                                          └──────────── Side to move
└─────────────────────────────────────────────────────── Piece placement
```

### Flask
A lightweight Python web framework for building APIs and web applications.

### Forward Pass
The process of computing a neural network's output given an input. Data flows forward through the layers.

### Fully Connected Layer (FC / Linear)
A layer where every input neuron connects to every output neuron. Used in the final classification stages.

---

## G

### Gradient
The partial derivative of the loss with respect to a weight. Indicates how much changing that weight affects the loss.

### Gradient Descent
An optimization algorithm that updates weights in the direction that reduces loss. The foundation of neural network training.
```
weight = weight - learning_rate × gradient
```

### GPU (Graphics Processing Unit)
Hardware designed for parallel computation. Much faster than CPU for neural network training.

---

## H

### Hash Table
A data structure for fast lookups. Stockfish uses hash tables to remember previously evaluated positions.

### Hyperparameter
A setting chosen before training (learning rate, batch size, etc.), as opposed to parameters learned during training (weights).

---

## I

### Inference
Using a trained model to make predictions on new data. Faster than training since no gradient computation is needed.

### Input Layer
The first layer of a neural network that receives raw data.

---

## J

### JSON (JavaScript Object Notation)
A lightweight data format used for API communication.
```json
{
  "fen": "rnbqkbnr/...",
  "move": "e2e4"
}
```

---

## K

### Kernel (Filter)
A small matrix (e.g., 3×3) that slides over the input in a convolution operation to detect patterns.

---

## L

### Layer
A component of a neural network that transforms input to output. Types include convolutional, linear, normalization, etc.

### Learning Rate
How much to adjust weights based on the gradient. Too high = unstable training. Too low = slow training.
```
Typical values: 0.001, 0.0001
```

### Loss Function
A function that measures how wrong the model's predictions are. The goal of training is to minimize loss.

### Loss (Value)
For value head: MSE loss measures squared error between predicted and actual evaluation.

### Loss (Policy)
For policy head: Cross-entropy loss measures error in predicting the correct move.

---

## M

### Mate (Checkmate)
A winning position where the king is in check with no legal moves. Represented as M1, M2, etc. (mate in N moves).

### Minimax
A decision-making algorithm for two-player games. Assumes the opponent plays optimally and chooses the move that maximizes your minimum guaranteed outcome.

### Model
The neural network with its architecture and learned weights. Can be saved and loaded for inference.

### MSE (Mean Squared Error)
A loss function: average of squared differences between predictions and targets.
```
MSE = (1/n) × Σ(prediction - target)²
```

---

## N

### Neural Network
A computational model inspired by biological brains. Consists of layers of interconnected neurons that learn patterns from data.

### Next.js
A React framework for building web applications with server-side rendering and routing.

### Node.js
A JavaScript runtime for running JavaScript outside the browser. Powers our frontend development server.

### Normalization
Scaling values to a standard range (often 0-1 or -1 to +1). Helps neural networks train more effectively.

---

## O

### ONNX (Open Neural Network Exchange)
A format for storing trained neural networks. Optimized for inference across different platforms.

### Optimizer
An algorithm that adjusts network weights to minimize loss. Examples: SGD, Adam, AdamW.

### Overfitting
When a model memorizes training data but fails to generalize to new data. Prevented through regularization, dropout, etc.

### Output Layer
The final layer of a neural network that produces predictions.

---

## P

### Padding
Adding extra values (usually zeros) around input to control output size in convolution.
```
3×3 input + padding=1 → 5×5 padded input → 3×3 output
```

### Parameter
A learnable value in a neural network (weights and biases). Our model has ~10 million parameters.

### Policy Head
The part of our network that predicts move probabilities. Outputs 4096 values (64×64 possible moves).

### Principal Variation (PV)
The sequence of best moves predicted by a chess engine.

### PyTorch
A popular deep learning framework developed by Facebook. Used for building and training our neural network.

---

## R

### React
A JavaScript library for building user interfaces. Powers our frontend application.

### ReLU (Rectified Linear Unit)
An activation function: ReLU(x) = max(0, x). Simple, fast, and effective.

### Residual Block
A neural network module with a skip connection that adds the input to the output. Enables training deeper networks.

### REST API
An architectural style for web APIs using HTTP methods (GET, POST, etc.) and JSON data.

---

## S

### Softmax
An activation function that converts raw scores to probabilities summing to 1.
```
softmax([2, 1, 0.1]) → [0.659, 0.242, 0.099]
```

### Stockfish
The world's strongest open-source chess engine with an Elo rating of 3600+.

### Stochastic Gradient Descent (SGD)
An optimization algorithm that updates weights using randomly sampled batches rather than the entire dataset.

---

## T

### Tanh (Hyperbolic Tangent)
An activation function that outputs values in [-1, +1]. Used for our value head.

### Tensor
A multi-dimensional array. The fundamental data structure in PyTorch.
```
0D tensor: scalar (single number)
1D tensor: vector [a, b, c]
2D tensor: matrix [[a, b], [c, d]]
3D tensor: e.g., our 12×8×8 board representation
```

### Training
The process of adjusting network weights to minimize loss on training data.

### TypeScript
A typed superset of JavaScript used in our frontend code.

---

## U

### UCI (Universal Chess Interface)
A standard protocol for communication between chess GUIs and engines.
```
position fen <fen>
go depth 20
bestmove e2e4
```

---

## V

### Validation
Evaluating model performance on held-out data not used for training. Helps detect overfitting.

### Value Head
The part of our network that predicts position evaluation. Outputs a single number in [-1, +1].

---

## W

### Weight
A learnable parameter in a neural network that determines how strongly neurons connect.

### Weight Decay
A regularization technique that penalizes large weights, encouraging simpler models.

---

## Symbols & Numbers

### 12×8×8
Our board representation: 12 channels (piece types) × 8 rows × 8 columns.

### 4096
Number of policy outputs: 64 from-squares × 64 to-squares = all possible moves.

### 3600+
Stockfish's approximate Elo rating, making it the strongest chess engine.

---

## Quick Reference Card

```
┌─────────────────────────────────────────────────────────────────────┐
│                      QUICK REFERENCE                                 │
├─────────────────────────────────────────────────────────────────────┤
│                                                                      │
│  Board → Tensor:   chess.Board → [12, 8, 8] float tensor            │
│  Tensor → Value:   [12, 8, 8] → ChessNet → [-1, +1] float           │
│  Tensor → Policy:  [12, 8, 8] → ChessNet → [4096] logits            │
│                                                                      │
│  FEN Example:                                                        │
│  rnbqkbnr/pppppppp/8/8/8/8/PPPPPPPP/RNBQKBNR w KQkq - 0 1          │
│                                                                      │
│  UCI Move Format:                                                    │
│  e2e4 = pawn e2 to e4                                               │
│  e7e8q = pawn promotion to queen                                    │
│                                                                      │
│  API Endpoints:                                                      │
│  GET  /status         → server health                               │
│  POST /suggest        → chess best move                             │
│  POST /analyze        → detailed analysis                           │
│  POST /tictactoe/move → tic-tac-toe move                           │
│                                                                      │
│  Ports:                                                              │
│  5050 = Flask backend                                               │
│  3000 = Next.js frontend                                            │
│                                                                      │
└─────────────────────────────────────────────────────────────────────┘
```

---

## Back to: [Project Overview](./00-PROJECT-OVERVIEW.md)
