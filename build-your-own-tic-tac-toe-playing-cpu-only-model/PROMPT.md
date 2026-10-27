Build a complete Tic-Tac-Toe AI model from scratch in Google Colab.

## Dataset

Use this dataset:

Hugging Face:
`prpigitcse/tic-tac-toe-legal-distinct-move`

Dataset URL:
`https://huggingface.co/datasets/prpigitcse/tic-tac-toe-legal-distinct-move`

Use the dataset for training the model.

Use:

* `board_state` as the input
* `next_move` as the target

Use `game_id` to prevent data leakage between training, validation, and test datasets.

## Model

Build the neural network from scratch using PyTorch.

Requirements:

* No pretrained model
* No Transformer
* No LLM
* Small MLP architecture
* Input size: 9
* Output size: 9
* CPU-friendly architecture
* Very small model size
* Fast inference

Use a lightweight architecture such as:

`9 → 32 → 32 → 9`

The 9 outputs represent the 9 Tic-Tac-Toe positions.

## Training

Train the model to predict the next move from the current board state.

Include:

* Dataset preprocessing
* Data validation
* Train/validation/test split
* Model training
* Validation
* Test evaluation
* Accuracy metrics
* Top-3 accuracy
* Top-5 accuracy
* Training/validation loss graphs
* Training/validation accuracy graphs
* Best-model checkpoint

## Tic-Tac-Toe Engine

Create a complete Tic-Tac-Toe game engine.

Include:

* Board creation
* Move validation
* Legal move detection
* Move execution
* Winner detection
* Draw detection
* Game termination
* Board display
* Player turns

Keep the game engine independent from the neural network.

## AI Move Prediction

Create a prediction system:

`Board → Neural Network → 9 Move Scores → Legal Move Filtering → Best Legal Move`

The AI must never make an illegal move.

## Minimax

Implement a separate Minimax Tic-Tac-Toe player.

Do not use Minimax for training.

Use Minimax only for benchmarking the trained neural network.

## Evaluation

Evaluate the trained model against:

1. Random player
2. Minimax player
3. Human player

Run automated evaluation games and report:

* Wins
* Losses
* Draws
* Win rate
* Loss rate
* Draw rate

Evaluate the AI both when playing as X and when playing as O.

## Human vs AI

Create an interactive Tic-Tac-Toe game inside Google Colab.

Allow the user to:

* Choose X or O
* Enter moves
* Play against the trained AI
* See the board after every move
* Finish when there is a win or draw

## ONNX

Export the trained model to:

`tic_tac_toe.onnx`

The ONNX model must:

* Accept a 9-value board input
* Output 9 move scores
* Support batch inference
* Be CPU-compatible
* Be independent of PyTorch during inference

## CPU-Only Inference

The final model MUST run entirely on CPU.

Use:

`ONNX Runtime`

with:

`CPUExecutionProvider`

Do not require:

* CUDA
* GPU
* TensorRT
* PyTorch

for final inference.

Create a pure ONNX inference function:

`predict_move_onnx(board)`

The final Human vs AI game must use the ONNX model rather than the PyTorch model.

## ONNX Verification

Compare predictions between:

* PyTorch CPU model
* ONNX Runtime CPU model

Verify that their predictions are equivalent within an acceptable numerical tolerance.

## CPU Benchmark

Benchmark the ONNX model on CPU.

Measure:

* Model loading time
* First inference latency
* Average inference latency
* Median inference latency
* Model file size

Target extremely fast CPU inference and a very small ONNX model.

## Saved Files

Generate:

`tic_tac_toe.pth`

`tic_tac_toe.onnx`

`model_config.json`

The configuration should contain:

* Model version
* Input size
* Output size
* Board encoding
* Architecture
* Number of parameters

## Final Project

The final Google Colab notebook must contain:

* Dataset
* Dataset preprocessing
* Model
* Training
* Evaluation
* Tic-Tac-Toe engine
* Random-player benchmark
* Minimax benchmark
* Human vs AI
* ONNX export
* ONNX validation
* CPU-only inference
* CPU performance benchmark
* Saved model artifacts

The final deployment target is:

`tic_tac_toe.onnx`

running through:

`ONNX Runtime CPU`

The final model must be small, fast, CPU-only, and independently usable without PyTorch.
