"""
FoodLens AI — Phase 2: Model Training
Script: scripts/train_foodlens.py

Trains a MobileNetV2 transfer learning model on 30 Indian food classes.
Uses frozen ImageNet backbone, data augmentation on training split only,
efficient tf.data pipelines with prefetching, class weighting for imbalance,
learning rate reduction, early stopping, and best-model checkpointing.
"""

import argparse
import json
import os
import sys
from pathlib import Path
import matplotlib.pyplot as plt
import numpy as np
from sklearn.utils.class_weight import compute_class_weight
import tensorflow as tf
from tensorflow.keras.applications.mobilenet_v2 import MobileNetV2, preprocess_input


def print_banner(title: str, char: str = "=", width: int = 70):
    print(f"\n{char * width}")
    print(f" {title}")
    print(f"{char * width}")


def parse_args():
    parser = argparse.ArgumentParser(description="Train FoodLens AI MobileNetV2 food classifier.")
    parser.add_argument(
        "--data-dir",
        type=str,
        default="data/processed",
        help="Path to directory containing processed train/validation/test splits (default: data/processed)",
    )
    parser.add_argument(
        "--models-dir",
        type=str,
        default="models",
        help="Directory to save checkpoints, metrics, and trained model (default: models)",
    )
    parser.add_argument(
        "--batch-size",
        type=int,
        default=16,
        help="Batch size for training and validation (default: 16 for Mac CPU efficiency)",
    )
    parser.add_argument(
        "--epochs",
        type=int,
        default=15,
        help="Maximum training epochs (default: 15)",
    )
    parser.add_argument(
        "--learning-rate",
        type=float,
        default=1e-3,
        help="Initial learning rate for Adam optimizer (default: 0.001)",
    )
    parser.add_argument(
        "--dropout",
        type=float,
        default=0.3,
        help="Dropout rate before final softmax layer (default: 0.3)",
    )
    parser.add_argument(
        "--patience",
        type=int,
        default=5,
        help="Early stopping patience in epochs (default: 5)",
    )
    parser.add_argument(
        "--seed",
        type=int,
        default=42,
        help="Random seed for reproducibility (default: 42)",
    )
    return parser.parse_args()


def build_foodlens_model(num_classes: int, input_shape=(224, 224, 3), dropout_rate: float = 0.3) -> tf.keras.Model:
    """
    Constructs the transfer learning architecture:
      1. Raw RGB Image Input (224x224x3)
      2. MobileNetV2 preprocessing layer (scales [0, 255] to [-1, 1])
      3. MobileNetV2 backbone pretrained on ImageNet (frozen initially)
      4. Global Average Pooling 2D
      5. Dropout regularization
      6. Dense softmax output for 30 classes
    """
    inputs = tf.keras.Input(shape=input_shape, name="image_input")

    # MobileNetV2 preprocess_input scales images from [0, 255] to [-1, 1]
    preprocessed = tf.keras.layers.Lambda(preprocess_input, name="mobilenet_v2_preprocess")(inputs)

    base_model = MobileNetV2(
        weights="imagenet",
        include_top=False,
        input_tensor=preprocessed,
    )

    # Freeze base model backbone
    base_model.trainable = False

    x = tf.keras.layers.GlobalAveragePooling2D(name="global_avg_pool")(base_model.output)
    x = tf.keras.layers.Dropout(dropout_rate, name="dropout_layer")(x)
    outputs = tf.keras.layers.Dense(num_classes, activation="softmax", name="food_predictions")(x)

    model = tf.keras.Model(inputs=inputs, outputs=outputs, name="FoodLensAI_MobileNetV2")
    return model


def plot_training_history(history_dict: dict, save_path: Path):
    """Saves plots of loss and accuracy over epochs."""
    epochs_range = range(1, len(history_dict["loss"]) + 1)

    fig, (ax1, ax2) = plt.subplots(1, 2, figsize=(14, 5))

    # Loss plot
    ax1.plot(epochs_range, history_dict["loss"], "b-o", label="Training Loss")
    ax1.plot(epochs_range, history_dict["val_loss"], "r--s", label="Validation Loss")
    ax1.set_title("Training & Validation Loss")
    ax1.set_xlabel("Epochs")
    ax1.set_ylabel("Loss")
    ax1.legend()
    ax1.grid(True, linestyle=":", alpha=0.6)

    # Accuracy plot
    ax2.plot(epochs_range, history_dict["accuracy"], "b-o", label="Training Accuracy")
    ax2.plot(epochs_range, history_dict["val_accuracy"], "r--s", label="Validation Accuracy")
    ax2.set_title("Training & Validation Accuracy")
    ax2.set_xlabel("Epochs")
    ax2.set_ylabel("Accuracy")
    ax2.legend()
    ax2.grid(True, linestyle=":", alpha=0.6)

    plt.tight_layout()
    plt.savefig(save_path, dpi=200)
    plt.close()
    print(f"Saved training history curves -> {save_path}")


def train_foodlens():
    args = parse_args()

    # Set seeds for reproducibility
    tf.random.set_seed(args.seed)
    np.random.seed(args.seed)

    data_dir = Path(args.data_dir)
    models_dir = Path(args.models_dir)
    models_dir.mkdir(parents=True, exist_ok=True)

    train_dir = data_dir / "train"
    val_dir = data_dir / "validation"
    test_dir = data_dir / "test"

    print_banner("FoodLens AI — Model Training (MobileNetV2)")
    print(f"Data directory: {data_dir.resolve()}")
    print(f"Models directory: {models_dir.resolve()}")
    print(f"Batch size: {args.batch_size}")
    print(f"Max epochs: {args.epochs}")
    print(f"Initial Learning rate: {args.learning_rate}")
    print(f"Dropout: {args.dropout}")
    print(f"Early stopping patience: {args.patience}")

    # Verify prepared datasets exist
    if not train_dir.exists() or not val_dir.exists():
        print(
            "\n[ERROR] Prepared dataset directories not found!\n"
            f"Expected: {train_dir}\n"
            "Please run 'python scripts/prepare_dataset.py' first.",
            file=sys.stderr,
        )
        sys.exit(1)

    # Load class indices and ordered list
    class_indices_file = data_dir / "class_indices.json"
    if class_indices_file.exists():
        with open(class_indices_file, "r", encoding="utf-8") as f:
            class_to_idx = json.load(f)
        classes_list = sorted(class_to_idx.keys(), key=lambda c: class_to_idx[c])
    else:
        # Fallback to sorted subdirectory names
        classes_list = sorted([d.name for d in train_dir.iterdir() if d.is_dir() and not d.name.startswith(".")])
        class_to_idx = {cls_name: i for i, cls_name in enumerate(classes_list)}

    num_classes = len(classes_list)
    print(f"\nLoaded {num_classes} target classes with deterministic ordering.")

    # Save class indices to models directory as well
    models_class_indices = models_dir / "class_indices.json"
    with open(models_class_indices, "w", encoding="utf-8") as f:
        json.dump(class_to_idx, f, indent=2)

    # 1. Load datasets via tf.keras.utils.image_dataset_from_directory
    print("\n[1/5] Loading training and validation datasets...")
    image_size = (224, 224)

    raw_train_ds = tf.keras.utils.image_dataset_from_directory(
        train_dir,
        labels="inferred",
        label_mode="int",
        class_names=classes_list,
        image_size=image_size,
        batch_size=args.batch_size,
        shuffle=True,
        seed=args.seed,
    )

    raw_val_ds = tf.keras.utils.image_dataset_from_directory(
        val_dir,
        labels="inferred",
        label_mode="int",
        class_names=classes_list,
        image_size=image_size,
        batch_size=args.batch_size,
        shuffle=False,
    )

    # 2. Data Augmentation: applied ONLY to training images
    print("\n[2/5] Configuring data augmentation (Training only: flip, rotation, zoom)...")
    data_augmentation = tf.keras.Sequential(
        [
            tf.keras.layers.RandomFlip("horizontal", seed=args.seed),
            tf.keras.layers.RandomRotation(0.1, seed=args.seed),
            tf.keras.layers.RandomZoom(0.1, seed=args.seed),
        ],
        name="training_data_augmentation",
    )

    AUTOTUNE = tf.data.AUTOTUNE
    # Augment and prefetch training dataset
    train_ds = raw_train_ds.map(
        lambda images, labels: (data_augmentation(images, training=True), labels),
        num_parallel_calls=AUTOTUNE,
    ).prefetch(buffer_size=AUTOTUNE)

    # Validation dataset NEVER receives data augmentation
    val_ds = raw_val_ds.prefetch(buffer_size=AUTOTUNE)

    # 3. Compute class weights to address remaining imbalance
    print("\n[3/5] Computing class weights from training labels...")
    manifest_path = data_dir / "manifest.json"
    train_labels_array = []

    if manifest_path.exists():
        with open(manifest_path, "r", encoding="utf-8") as f:
            manifest_data = json.load(f)
        for cls_name in classes_list:
            cls_idx = class_to_idx[cls_name]
            count = manifest_data["per_class_counts"][cls_name]["train"]
            train_labels_array.extend([cls_idx] * count)
    else:
        # Fallback to inspecting directory counts directly
        for cls_name in classes_list:
            cls_idx = class_to_idx[cls_name]
            count = len(list((train_dir / cls_name).glob("*.jpg")))
            train_labels_array.extend([cls_idx] * count)

    train_labels_array = np.array(train_labels_array)
    class_weights = compute_class_weight(
        class_weight="balanced",
        classes=np.arange(num_classes),
        y=train_labels_array,
    )
    class_weights_dict = {int(i): float(w) for i, w in enumerate(class_weights)}
    print(f"Class weights range: min={min(class_weights):.2f}, max={max(class_weights):.2f}")

    # 4. Build and compile MobileNetV2 model
    print("\n[4/5] Building MobileNetV2 model architecture...")
    model = build_foodlens_model(num_classes=num_classes, input_shape=(224, 224, 3), dropout_rate=args.dropout)

    optimizer = tf.keras.optimizers.Adam(learning_rate=args.learning_rate)
    model.compile(
        optimizer=optimizer,
        loss="sparse_categorical_crossentropy",
        metrics=["accuracy"],
    )

    model.summary()

    # 5. Callbacks: EarlyStopping, ReduceLROnPlateau, ModelCheckpoint
    best_model_path = models_dir / "foodlens_mobilenetv2_best.keras"
    csv_log_path = models_dir / "training_log.csv"

    callbacks = [
        tf.keras.callbacks.ModelCheckpoint(
            filepath=str(best_model_path),
            monitor="val_loss",
            mode="min",
            save_best_only=True,
            verbose=1,
        ),
        tf.keras.callbacks.EarlyStopping(
            monitor="val_loss",
            mode="min",
            patience=args.patience,
            restore_best_weights=True,
            verbose=1,
        ),
        tf.keras.callbacks.ReduceLROnPlateau(
            monitor="val_loss",
            mode="min",
            factor=0.2,
            patience=2,
            min_lr=1e-6,
            verbose=1,
        ),
        tf.keras.callbacks.CSVLogger(str(csv_log_path)),
    ]

    print("\n[5/5] Commencing model training...")
    print(f"Best model checkpoint destination: {best_model_path}")
    print(f"Training log destination: {csv_log_path}")

    history = model.fit(
        train_ds,
        validation_data=val_ds,
        epochs=args.epochs,
        class_weight=class_weights_dict,
        callbacks=callbacks,
        verbose=1,
    )

    # Save training history JSON
    history_file = models_dir / "training_history.json"
    with open(history_file, "w", encoding="utf-8") as f:
        json.dump(history.history, f, indent=2)
    print(f"Saved training history -> {history_file}")

    # Plot training curves
    plot_training_history(history.history, models_dir / "training_history.png")

    print_banner("Training Complete! Best model checkpoint saved.")
    print(f"To evaluate on the held-out test split, run:\n  python scripts/evaluate_foodlens.py")


if __name__ == "__main__":
    train_foodlens()
