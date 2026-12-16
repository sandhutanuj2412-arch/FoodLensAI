"""
FoodLens AI — Phase 2: Model Evaluation
Script: scripts/evaluate_foodlens.py

Evaluates the trained MobileNetV2 food classifier on the held-out test split only.
Computes test accuracy, macro precision, macro recall, macro-F1, per-class metrics,
and confusion matrix. Saves confusion matrix plot and metrics JSON.
"""

import argparse
import json
import os
import sys
from pathlib import Path
import matplotlib.pyplot as plt
import numpy as np
from sklearn.metrics import (
    accuracy_score,
    classification_report,
    confusion_matrix,
    f1_score,
    precision_score,
    recall_score,
)
import tensorflow as tf
from tensorflow.keras.applications.mobilenet_v2 import preprocess_input


def print_banner(title: str, char: str = "=", width: int = 70):
    print(f"\n{char * width}")
    print(f" {title}")
    print(f"{char * width}")


def parse_args():
    parser = argparse.ArgumentParser(description="Evaluate FoodLens AI model on held-out test split.")
    parser.add_argument(
        "--model-path",
        type=str,
        default="models/foodlens_mobilenetv2_best.keras",
        help="Path to saved model checkpoint (default: models/foodlens_mobilenetv2_best.keras)",
    )
    parser.add_argument(
        "--test-dir",
        type=str,
        default="data/processed/test",
        help="Path to directory containing test split images (default: data/processed/test)",
    )
    parser.add_argument(
        "--class-indices",
        type=str,
        default="",
        help="Path to class_indices.json (default: searches in models/ then data/processed/)",
    )
    parser.add_argument(
        "--output-dir",
        type=str,
        default="models",
        help="Directory to save evaluation metrics and confusion matrix plot (default: models)",
    )
    parser.add_argument(
        "--batch-size",
        type=int,
        default=16,
        help="Batch size for test evaluation (default: 16)",
    )
    return parser.parse_args()


def plot_confusion_matrix(cm: np.ndarray, class_names: list, save_path: Path):
    """Plots and saves a high-resolution confusion matrix heatmap."""
    fig, ax = plt.subplots(figsize=(16, 14))

    cax = ax.imshow(cm, interpolation="nearest", cmap=plt.cm.Blues)
    ax.set_title("FoodLens AI — Test Confusion Matrix (30 Classes)", fontsize=16, pad=16)
    fig.colorbar(cax, fraction=0.046, pad=0.04)

    tick_marks = np.arange(len(class_names))
    ax.set_xticks(tick_marks)
    ax.set_yticks(tick_marks)
    ax.set_xticklabels(class_names, rotation=90, fontsize=9)
    ax.set_yticklabels(class_names, fontsize=9)

    ax.set_ylabel("True Food Class", fontsize=12, labelpad=10)
    ax.set_xlabel("Predicted Food Class", fontsize=12, labelpad=10)

    # Annotate cells if reasonable size
    thresh = cm.max() / 2.0
    for i in range(cm.shape[0]):
        for j in range(cm.shape[1]):
            val = cm[i, j]
            if val > 0:
                ax.text(
                    j,
                    i,
                    f"{val}",
                    ha="center",
                    va="center",
                    color="white" if val > thresh else "black",
                    fontsize=7,
                )

    plt.tight_layout()
    plt.savefig(save_path, dpi=200)
    plt.close()
    print(f"Saved confusion matrix plot -> {save_path}")


def evaluate_foodlens():
    args = parse_args()
    model_path = Path(args.model_path)
    test_dir = Path(args.test_dir)
    output_dir = Path(args.output_dir)
    output_dir.mkdir(parents=True, exist_ok=True)

    print_banner("FoodLens AI — Model Evaluation (Held-Out Test Set Only)")
    print(f"Model path: {model_path.resolve()}")
    print(f"Test split directory: {test_dir.resolve()}")
    print(f"Output directory: {output_dir.resolve()}")

    # 1. Verify existence of model and test split
    if not model_path.exists():
        print(
            f"\n[ERROR] Model file not found at: {model_path}\n"
            "Please train the model first by running 'python scripts/train_foodlens.py'.",
            file=sys.stderr,
        )
        sys.exit(1)

    if not test_dir.exists():
        print(
            f"\n[ERROR] Test directory not found at: {test_dir}\n"
            "Please run 'python scripts/prepare_dataset.py' to generate test data.",
            file=sys.stderr,
        )
        sys.exit(1)

    # 2. Load class mapping
    class_indices_path = None
    if args.class_indices:
        class_indices_path = Path(args.class_indices)
    elif (output_dir / "class_indices.json").exists():
        class_indices_path = output_dir / "class_indices.json"
    elif (test_dir.parent / "class_indices.json").exists():
        class_indices_path = test_dir.parent / "class_indices.json"

    if class_indices_path and class_indices_path.exists():
        with open(class_indices_path, "r", encoding="utf-8") as f:
            class_to_idx = json.load(f)
        classes_list = sorted(class_to_idx.keys(), key=lambda c: class_to_idx[c])
    else:
        classes_list = sorted([d.name for d in test_dir.iterdir() if d.is_dir() and not d.name.startswith(".")])

    print(f"Loaded {len(classes_list)} classes for evaluation.")

    # 3. Load Model
    print("\n[1/4] Loading trained MobileNetV2 model...")
    try:
        model = tf.keras.models.load_model(
            str(model_path),
            custom_objects={"preprocess_input": preprocess_input},
        )
    except Exception as exc:
        print(f"\n[ERROR] Failed to load model from {model_path}: {exc}", file=sys.stderr)
        sys.exit(1)

    # 4. Load held-out test dataset
    print("\n[2/4] Loading held-out test dataset (NO augmentation)...")
    test_ds = tf.keras.utils.image_dataset_from_directory(
        test_dir,
        labels="inferred",
        label_mode="int",
        class_names=classes_list,
        image_size=(224, 224),
        batch_size=args.batch_size,
        shuffle=False,
    )

    # 5. Extract ground truth labels and run predictions
    print("\n[3/4] Running inference on test split...")
    y_true_list = []
    for _, labels in test_ds:
        y_true_list.extend(labels.numpy())
    y_true = np.array(y_true_list)

    y_probs = model.predict(test_ds, verbose=1)
    y_pred = np.argmax(y_probs, axis=1)

    # 6. Compute classification metrics
    print("\n[4/4] Computing metrics and confusion matrix...")
    test_accuracy = float(accuracy_score(y_true, y_pred))
    macro_precision = float(precision_score(y_true, y_pred, average="macro", zero_division=0))
    macro_recall = float(recall_score(y_true, y_pred, average="macro", zero_division=0))
    macro_f1 = float(f1_score(y_true, y_pred, average="macro", zero_division=0))

    report_dict = classification_report(
        y_true,
        y_pred,
        target_names=classes_list,
        output_dict=True,
        zero_division=0,
    )

    cm = confusion_matrix(y_true, y_pred)

    # Print Summary Table
    print_banner("Test Evaluation Summary", "-")
    print(f"Total Test Samples: {len(y_true):,}")
    print(f"Overall Accuracy:   {test_accuracy * 100:.2f}%")
    print(f"Macro Precision:    {macro_precision:.4f}")
    print(f"Macro Recall:       {macro_recall:.4f}")
    print(f"Macro F1-Score:     {macro_f1:.4f}")

    print_banner("Per-Class Classification Report", "-")
    col_w = max(len(c) for c in classes_list) + 4
    col_w = max(col_w, 22)
    header = f"{'Class Name':<{col_w}}{'Precision':>12}{'Recall':>12}{'F1-Score':>12}{'Support':>12}"
    print(header)
    print("-" * len(header))

    per_class_results = {}
    for cls_name in classes_list:
        metrics = report_dict.get(cls_name, {})
        p = metrics.get("precision", 0.0)
        r = metrics.get("recall", 0.0)
        f = metrics.get("f1-score", 0.0)
        s = int(metrics.get("support", 0))
        per_class_results[cls_name] = {
            "precision": round(p, 4),
            "recall": round(r, 4),
            "f1-score": round(f, 4),
            "support": s,
        }
        print(f"{cls_name:<{col_w}}{p:>12.4f}{r:>12.4f}{f:>12.4f}{s:>12d}")

    print("-" * len(header))

    # Save metrics JSON
    metrics_file = output_dir / "evaluation_metrics.json"
    evaluation_data = {
        "model_path": str(model_path.resolve()),
        "test_dir": str(test_dir.resolve()),
        "num_classes": len(classes_list),
        "total_test_samples": len(y_true),
        "test_accuracy": round(test_accuracy, 4),
        "macro_precision": round(macro_precision, 4),
        "macro_recall": round(macro_recall, 4),
        "macro_f1": round(macro_f1, 4),
        "per_class_metrics": per_class_results,
        "confusion_matrix": cm.tolist(),
        "classes": classes_list,
    }

    with open(metrics_file, "w", encoding="utf-8") as f:
        json.dump(evaluation_data, f, indent=2)
    print(f"\nSaved evaluation metrics JSON -> {metrics_file}")

    # Plot and save confusion matrix
    cm_plot_path = output_dir / "confusion_matrix.png"
    plot_confusion_matrix(cm, classes_list, cm_plot_path)

    print_banner("Evaluation Complete! Results successfully saved.")


if __name__ == "__main__":
    evaluate_foodlens()
