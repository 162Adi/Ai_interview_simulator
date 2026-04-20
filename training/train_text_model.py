import json
import os
import torch
from torch.utils.data import DataLoader
from sentence_transformers import SentenceTransformer, InputExample, losses
from sentence_transformers.evaluation import EmbeddingSimilarityEvaluator
import math
import random

def load_data(path):
    if not os.path.exists(path):
        raise FileNotFoundError(f"Dataset not found at {path}")
    with open(path, "r", encoding="utf-8") as f:
        return json.load(f)

def train_model(dataset_path="../data/dataset.json", model_output_path="../models/text_model/"):
    data = load_data(dataset_path)
    if len(data) == 0:
        print("Empty dataset!")
        return

    random.shuffle(data)
    split_idx = int(len(data) * 0.8)
    train_data = data[:split_idx]
    val_data = data[split_idx:]

    train_examples = []
    for item in train_data:
        ideal_ans = item.get("ideal_answer", "")
        for ans in item.get("answers", []):
            score_normalized = float(ans.get("score", 0)) / 10.0
            train_examples.append(InputExample(texts=[ideal_ans, ans.get("text", "")], label=score_normalized))
    
    val_examples = []
    for item in val_data:
        ideal_ans = item.get("ideal_answer", "")
        for ans in item.get("answers", []):
            score_normalized = float(ans.get("score", 0)) / 10.0
            val_examples.append(InputExample(texts=[ideal_ans, ans.get("text", "")], label=score_normalized))

    # Use a small and fast transformer suitable for grading
    # miniLM has great performance/speed trade-off
    model_name = 'all-MiniLM-L6-v2'
    model = SentenceTransformer(model_name)

    train_dataloader = DataLoader(train_examples, shuffle=True, batch_size=8)
    train_loss = losses.CosineSimilarityLoss(model)

    val_evaluator = EmbeddingSimilarityEvaluator.from_input_examples(val_examples, name='val-evaluator')

    # Configure the training
    num_epochs = 3
    warmup_steps = math.ceil(len(train_dataloader) * num_epochs * 0.1) # 10% of train data for warm-up

    print("Starting training...")
    os.makedirs(model_output_path, exist_ok=True)
    
    model.fit(
        train_objectives=[(train_dataloader, train_loss)],
        evaluator=val_evaluator,
        epochs=num_epochs,
        evaluation_steps=50,
        warmup_steps=warmup_steps,
        output_path=model_output_path
    )

    print(f"Training complete. Model saved to {model_output_path}")

if __name__ == "__main__":
    import argparse
    parser = argparse.ArgumentParser()
    parser.add_argument("--dataset", type=str, default="../data/dataset.json")
    parser.add_argument("--output", type=str, default="../models/text_model/")
    args = parser.parse_args()
    
    train_model(args.dataset, args.output)
