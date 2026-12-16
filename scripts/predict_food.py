"""
FoodLens AI — Phase 3: Single Image Food Prediction
Script: scripts/predict_food.py

Predicts the Indian food category from a single image file provided via the terminal.
Loads the trained MobileNetV2 checkpoint with custom preprocess_input handling,
preprocesses the input image according to the training pipeline specifications,
and outputs the top predicted food class and top-K ranked confidence scores.
"""

import argparse
import json
import os
import sys
from pathlib import Path
import numpy as np
import tensorflow as tf
from tensorflow.keras.applications.mobilenet_v2 import preprocess_input


def print_banner(title: str, char: str = "=", width: int = 70):
    print(f"\n{char * width}")
    print(f" {title}")
    print(f"{char * width}")


def parse_args():
    parser = argparse.ArgumentParser(
        description="FoodLens AI — Predict Indian food category from an input image."
    )
    parser.add_argument(
        "image_path",
        type=str,
        nargs="?",
        default=None,
        help="Path to image file (JPEG, PNG, WEBP, etc.)",
    )
    parser.add_argument(
        "--image",
        "-i",
        type=str,
        dest="image_flag",
        default=None,
        help="Alternative flag to specify image path",
    )
    parser.add_argument(
        "--model-path",
        type=str,
        default="models/foodlens_mobilenetv2_best.keras",
        help="Path to trained model checkpoint (default: models/foodlens_mobilenetv2_best.keras)",
    )
    parser.add_argument(
        "--class-indices",
        type=str,
        default="",
        help="Path to class_indices.json (default: searches models/ then data/processed/)",
    )
    parser.add_argument(
        "--top-k",
        type=int,
        default=3,
        help="Number of top predictions to display (default: 3)",
    )
    parser.add_argument(
        "--json",
        action="store_true",
        help="Output results in JSON format (useful for API/backend integration)",
    )
    return parser.parse_args()


def load_class_mapping(class_indices_arg: str, model_path: Path) -> tuple[dict[str, int], dict[int, str]]:
    """Loads class mapping and returns both class_to_idx and idx_to_class mappings."""
    class_indices_path = None
    if class_indices_arg:
        class_indices_path = Path(class_indices_arg)
    else:
        # Search relative to model directory or data directory
        candidates = [
            model_path.parent / "class_indices.json",
            Path("models/class_indices.json"),
            Path("data/processed/class_indices.json"),
        ]
        for candidate in candidates:
            if candidate.exists():
                class_indices_path = candidate
                break

    if not class_indices_path or not class_indices_path.exists():
        print(
            f"[ERROR] Could not locate class_indices.json. Please specify with --class-indices.",
            file=sys.stderr,
        )
        sys.exit(1)

    with open(class_indices_path, "r", encoding="utf-8") as f:
        class_to_idx = json.load(f)

    idx_to_class = {int(idx): name for name, idx in class_to_idx.items()}
    return class_to_idx, idx_to_class


def load_foodlens_model(model_path: Path) -> tf.keras.Model:
    """Loads trained MobileNetV2 model with custom_objects."""
    if not model_path.exists():
        print(f"[ERROR] Model file not found at: {model_path}", file=sys.stderr)
        sys.exit(1)

    try:
        model = tf.keras.models.load_model(
            str(model_path),
            custom_objects={"preprocess_input": preprocess_input},
        )
        return model
    except Exception as exc:
        print(f"[ERROR] Failed to load model from {model_path}: {exc}", file=sys.stderr)
        sys.exit(1)


def preprocess_image(image_path: Path, target_size=(224, 224)) -> tuple[np.ndarray, tuple[int, int]]:
    """
    Loads and preprocesses single image matching training pipeline:
      - 224x224 RGB image
      - Values in [0, 255] float32 array
      - Returns batch shape (1, 224, 224, 3) and original dimensions
    """
    if not image_path.exists():
        print(f"[ERROR] Image file not found: {image_path}", file=sys.stderr)
        sys.exit(1)

    try:
        img = tf.keras.utils.load_img(
            str(image_path),
            target_size=target_size,
            color_mode="rgb",
        )
        # Also inspect original image dimensions for metadata
        from PIL import Image
        with Image.open(str(image_path)) as raw_img:
            original_dimensions = raw_img.size  # (width, height)

        img_array = tf.keras.utils.img_to_array(img)  # float32 array [0, 255]
        img_batch = np.expand_dims(img_array, axis=0)  # (1, 224, 224, 3)
        return img_batch, original_dimensions
    except Exception as exc:
        print(f"[ERROR] Failed to load or process image {image_path}: {exc}", file=sys.stderr)
        sys.exit(1)


def predict_food():
    args = parse_args()

    # Determine image path from either positional argument or --image flag
    target_image_str = args.image_flag if args.image_flag else args.image_path
    if not target_image_str:
        print(
            "Usage: python scripts/predict_food.py <path_to_image> [--top-k 3]\n"
            "   or: python scripts/predict_food.py --image <path_to_image>",
            file=sys.stderr,
        )
        sys.exit(1)

    image_path = Path(target_image_str)
    model_path = Path(args.model_path)

    # 1. Load class mapping
    class_to_idx, idx_to_class = load_class_mapping(args.class_indices, model_path)

    # 2. Preprocess image
    img_batch, orig_size = preprocess_image(image_path, target_size=(224, 224))

    # 3. Load model
    model = load_foodlens_model(model_path)

    # 4. Run inference
    probabilities = model.predict(img_batch, verbose=0)[0]

    # 5. Extract top-K rankings
    top_k = max(1, min(args.top_k, len(probabilities)))
    ranked_indices = np.argsort(probabilities)[::-1][:top_k]

    results = []
    for rank, idx in enumerate(ranked_indices, start=1):
        class_name = idx_to_class.get(int(idx), f"class_{idx}")
        confidence = float(probabilities[idx])
        results.append({
            "rank": rank,
            "class_name": class_name,
            "confidence": confidence,
            "confidence_percentage": round(confidence * 100, 2),
        })

    top_prediction = results[0]

    # JSON output mode (if requested)
    if args.json:
        output_payload = {
            "image_path": str(image_path.resolve()),
            "original_dimensions": {"width": orig_size[0], "height": orig_size[1]},
            "top_prediction": top_prediction,
            "top_k_predictions": results,
        }
        print(json.dumps(output_payload, indent=2))
        return

    # Formatted terminal output
    print_banner("FoodLens AI — Single Image Food Prediction")
    print(f"Target Image:      {image_path.resolve()}")
    print(f"Original Size:     {orig_size[0]} x {orig_size[1]} px")
    print(f"Model Checkpoint:  {model_path.resolve()}")
    print(f"Total Categories:  {len(class_to_idx)}")

    print_banner("Prediction Result", "-")
    print(f"  Top Prediction:  {top_prediction['class_name']}")
    print(f"  Confidence:      {top_prediction['confidence_percentage']:.2f}%")

    print_banner(f"Top {top_k} Candidates", "-")
    print(f"  {'Rank':<6}{'Food Category':<25}{'Confidence':>12}")
    print("  " + "-" * 43)
    for res in results:
        bar_len = int(res["confidence"] * 20)
        bar = "■" * bar_len + "·" * (20 - bar_len)
        print(f"  #{res['rank']:<5}{res['class_name']:<25}{res['confidence_percentage']:>7.2f}%  [{bar}]")
    print("  " + "-" * 43)
    print()


if __name__ == "__main__":
    predict_food()

