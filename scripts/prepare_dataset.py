"""
FoodLens AI — Phase 2: Dataset Preparation
Script: scripts/prepare_dataset.py

Combines splits, filters to 30 selected Indian food classes, deduplicates images
via SHA-256 hash, performs stratified 80/10/10 splitting with seed 42, saves
RGB images to disk (data/processed/{train,validation,test}/<class>/<hash>.jpg),
and produces a manifest and class index mapping.
"""

import argparse
import hashlib
import io
import json
import os
import sys
from collections import Counter
from pathlib import Path
from PIL import Image
from sklearn.model_selection import train_test_split
from datasets import Image as HFImage, concatenate_datasets, load_dataset

DATASET_NAME = "SohlHealth/enhanced-indian-food-classification"

# Explicit 30-class allowlist required for FoodLens AI
SELECTED_CLASSES = [
    "aloo_gobi",
    "aloo_masala",
    "bhindi_masala",
    "biryani",
    "burger",
    "butter_naan",
    "chai",
    "chapati",
    "chicken_curry",
    "chole",
    "chole_bhature",
    "coconut_chutney",
    "dal_makhani",
    "dhokla",
    "dum_aloo",
    "fish_curry",
    "fried_rice",
    "ghevar",
    "green_chutney",
    "gulab_jamun",
    "idli",
    "jalebi",
    "kaathi_rolls",
    "kadai_paneer",
    "kebab",
    "kheer",
    "kulfi",
    "lassi",
    "masala_dosa",
    "modak",
]


def print_banner(title: str, char: str = "=", width: int = 70):
    print(f"\n{char * width}")
    print(f" {title}")
    print(f"{char * width}")


def verify_classes_exist(dataset_labels: set, target_classes: list):
    """Verifies that all target classes exist in the dataset labels."""
    missing = [cls for cls in target_classes if cls not in dataset_labels]
    if missing:
        print("\n[ERROR] The following requested classes are missing from the dataset:", file=sys.stderr)
        for cls in missing:
            print(f"  - {cls}", file=sys.stderr)
        print(f"Total missing: {len(missing)} of {len(target_classes)}", file=sys.stderr)
        sys.exit(1)


def parse_args():
    parser = argparse.ArgumentParser(description="Prepare, filter, deduplicate, and split FoodLens AI dataset.")
    parser.add_argument(
        "--output-dir",
        type=str,
        default="data/processed",
        help="Target output directory for processed dataset (default: data/processed)",
    )
    parser.add_argument(
        "--seed",
        type=int,
        default=42,
        help="Random seed for stratified train/val/test splitting (default: 42)",
    )
    parser.add_argument(
        "--train-ratio",
        type=float,
        default=0.80,
        help="Train split ratio (default: 0.80)",
    )
    parser.add_argument(
        "--val-ratio",
        type=float,
        default=0.10,
        help="Validation split ratio (default: 0.10)",
    )
    parser.add_argument(
        "--test-ratio",
        type=float,
        default=0.10,
        help="Test split ratio (default: 0.10)",
    )
    return parser.parse_args()


def prepare_dataset():
    args = parse_args()
    seed = args.seed
    output_dir = Path(args.output_dir)

    print_banner(f"FoodLens AI — Phase 2: Dataset Preparation ({len(SELECTED_CLASSES)} Classes)")
    print(f"Dataset: {DATASET_NAME}")
    print(f"Output directory: {output_dir.resolve()}")
    print(f"Random seed: {seed}")
    print(f"Split proportions: {args.train_ratio*100:.0f}% Train / {args.val_ratio*100:.0f}% Val / {args.test_ratio*100:.0f}% Test")

    # 1. Load dataset with error handling
    print("\n[1/6] Loading Hugging Face dataset...")
    try:
        raw_dataset = load_dataset(DATASET_NAME)
    except Exception as exc:
        print(f"\n[ERROR] Failed to load dataset from Hugging Face Hub: {exc}", file=sys.stderr)
        sys.exit(1)

    splits = list(raw_dataset.keys())
    print(f"Discovered splits: {splits} (Total rows: {sum(len(raw_dataset[s]) for s in splits):,})")

    # 2. Inspect real schema before processing
    first_split = splits[0]
    features = raw_dataset[first_split].features
    print(f"Schema columns: {list(features.keys())}")
    for col, ftype in features.items():
        print(f"  - '{col}': {ftype}")

    label_cols = [c for c in features if "label" in c.lower() or "class" in c.lower() or "category" in c.lower()]
    if not label_cols:
        print("\n[ERROR] Unexpected Schema: No label column identified in features.", file=sys.stderr)
        sys.exit(1)
    label_col = label_cols[0]

    image_cols = [c for c in features if "image" in c.lower() or "img" in c.lower()]
    if not image_cols:
        print("\n[ERROR] Unexpected Schema: No image column identified in features.", file=sys.stderr)
        sys.exit(1)
    image_col = image_cols[0]

    # Combine original splits because original validation and test splits have incomplete class coverage
    print("\n[2/6] Combining original splits to ensure complete class coverage...")
    combined_dataset = concatenate_datasets([raw_dataset[s] for s in splits])
    total_combined_rows = len(combined_dataset)
    print(f"Total combined examples: {total_combined_rows:,}")

    # Verify all 30 target classes exist
    all_dataset_labels = set(str(lbl).strip() for lbl in combined_dataset[label_col])
    verify_classes_exist(all_dataset_labels, SELECTED_CLASSES)
    print(f"Validation successful: All {len(SELECTED_CLASSES)} target classes are verified present in dataset.")

    # 3. Filter to 30 classes and deduplicate images via SHA-256 without decoding all images into RAM
    print("\n[3/6] Filtering to 30 target classes and deduplicating via SHA-256 content hash...")
    # Use cast_column with decode=False so we access raw image bytes directly without decoding into PIL in RAM
    combined_nodecode = combined_dataset.cast_column(image_col, HFImage(decode=False))

    target_class_set = set(SELECTED_CLASSES)
    unique_records = []
    seen_hashes = set()
    skipped_not_target = 0
    duplicate_count = 0

    print("Scanning records (streaming raw bytes for hash computation)...")
    for idx, item in enumerate(combined_nodecode):
        raw_label = str(item[label_col]).strip()
        if raw_label not in target_class_set:
            skipped_not_target += 1
            continue

        img_data = item[image_col]
        if isinstance(img_data, dict) and "bytes" in img_data and img_data["bytes"]:
            raw_bytes = img_data["bytes"]
        else:
            # Fallback if bytes aren't directly available
            img_obj = item[image_col]
            buf = io.BytesIO()
            img_obj.save(buf, format="JPEG")
            raw_bytes = buf.getvalue()

        img_hash = hashlib.sha256(raw_bytes).hexdigest()

        if img_hash in seen_hashes:
            duplicate_count += 1
            continue

        seen_hashes.add(img_hash)
        unique_records.append({
            "index": idx,
            "hash": img_hash,
            "label": raw_label,
            "raw_bytes": raw_bytes,
        })

        if (idx + 1) % 2500 == 0:
            print(f"  Processed {idx + 1:,}/{total_combined_rows:,} records... ({len(unique_records):,} unique kept, {duplicate_count:,} duplicates)")

    print(f"\nFiltering and deduplication summary:")
    print(f"  - Total combined input rows: {total_combined_rows:,}")
    print(f"  - Ignored (non-target classes): {skipped_not_target:,}")
    print(f"  - Target class instances: {len(unique_records) + duplicate_count:,}")
    print(f"  - Duplicate images removed: {duplicate_count:,}")
    print(f"  - Unique target images retained: {len(unique_records):,}")

    if not unique_records:
        print("\n[ERROR] No valid images retained after filtering. Exiting.", file=sys.stderr)
        sys.exit(1)

    # 4. Stratified Train / Validation / Test Splitting
    print(f"\n[4/6] Performing stratified 80/10/10 split (seed={seed})...")
    labels = [r["label"] for r in unique_records]

    # Check minimum samples per class
    counts_by_class = Counter(labels)
    insufficient = [cls for cls in SELECTED_CLASSES if counts_by_class[cls] < 10]
    if insufficient:
        print(f"\n[ERROR] Insufficient unique images for classes: {insufficient}", file=sys.stderr)
        print("Each class requires at least 10 unique images for 80/10/10 stratification.", file=sys.stderr)
        sys.exit(1)

    # Step 1: 80% Train, 20% Temp
    train_recs, temp_recs = train_test_split(
        unique_records,
        test_size=0.20,
        random_state=seed,
        stratify=labels,
    )

    # Step 2: Split 20% Temp equally into 10% Validation and 10% Test
    temp_labels = [r["label"] for r in temp_recs]
    val_recs, test_recs = train_test_split(
        temp_recs,
        test_size=0.50,
        random_state=seed,
        stratify=temp_labels,
    )

    # Cross-split leak prevention verification
    train_hashes = set(r["hash"] for r in train_recs)
    val_hashes = set(r["hash"] for r in val_recs)
    test_hashes = set(r["hash"] for r in test_recs)

    assert len(train_hashes.intersection(val_hashes)) == 0, "Leakage detected between train and val!"
    assert len(train_hashes.intersection(test_hashes)) == 0, "Leakage detected between train and test!"
    assert len(val_hashes.intersection(test_hashes)) == 0, "Leakage detected between val and test!"

    # Verify every class appears in all three splits
    train_classes = set(r["label"] for r in train_recs)
    val_classes = set(r["label"] for r in val_recs)
    test_classes = set(r["label"] for r in test_recs)

    for split_name, cls_set in [("train", train_classes), ("validation", val_classes), ("test", test_classes)]:
        missing_in_split = target_class_set - cls_set
        if missing_in_split:
            print(f"\n[ERROR] Split '{split_name}' is missing classes: {missing_in_split}", file=sys.stderr)
            sys.exit(1)

    print(f"Splits verified: All {len(SELECTED_CLASSES)} classes are represented in train, validation, and test.")
    print(f"  - Train: {len(train_recs):,} images ({len(train_recs)/len(unique_records)*100:.1f}%)")
    print(f"  - Validation: {len(val_recs):,} images ({len(val_recs)/len(unique_records)*100:.1f}%)")
    print(f"  - Test: {len(test_recs):,} images ({len(test_recs)/len(unique_records)*100:.1f}%)")

    # 5. Write images to disk: data/processed/{train,validation,test}/<class_name>/<hash>.jpg
    print("\n[5/6] Writing images to disk in RGB JPEG format...")
    split_assignments = [
        ("train", train_recs),
        ("validation", val_recs),
        ("test", test_recs),
    ]

    manifest_entries = []
    class_split_counts = {s: Counter() for s in ["train", "validation", "test"]}

    for split_name, recs in split_assignments:
        print(f"Saving '{split_name}' split ({len(recs):,} images)...")
        for rec in recs:
            cls_name = rec["label"]
            img_hash = rec["hash"]
            target_dir = output_dir / split_name / cls_name
            target_dir.mkdir(parents=True, exist_ok=True)

            img_file_path = target_dir / f"{img_hash}.jpg"

            # Open image from raw bytes, convert to RGB, and save
            try:
                with Image.open(io.BytesIO(rec["raw_bytes"])) as img:
                    rgb_img = img.convert("RGB")
                    rgb_img.save(img_file_path, format="JPEG", quality=95)
            except Exception as write_err:
                print(f"\n[ERROR] Failed to write image {img_file_path}: {write_err}", file=sys.stderr)
                sys.exit(1)

            class_split_counts[split_name][cls_name] += 1
            manifest_entries.append({
                "rel_path": str(img_file_path.relative_to(output_dir)),
                "split": split_name,
                "label": cls_name,
                "hash": img_hash,
            })

            # Free raw bytes reference to keep memory minimal
            del rec["raw_bytes"]

    # 6. Save metadata: class_indices.json, classes.json, manifest.json
    print("\n[6/6] Writing metadata and manifest files...")
    sorted_classes = sorted(SELECTED_CLASSES)
    class_to_idx = {cls_name: idx for idx, cls_name in enumerate(sorted_classes)}
    idx_to_class = {idx: cls_name for idx, cls_name in enumerate(sorted_classes)}

    class_indices_file = output_dir / "class_indices.json"
    with open(class_indices_file, "w", encoding="utf-8") as f:
        json.dump(class_to_idx, f, indent=2)
    print(f"Saved class-to-index mapping -> {class_indices_file}")

    classes_list_file = output_dir / "classes.json"
    with open(classes_list_file, "w", encoding="utf-8") as f:
        json.dump(sorted_classes, f, indent=2)
    print(f"Saved ordered classes list -> {classes_list_file}")

    manifest_file = output_dir / "manifest.json"
    manifest_data = {
        "dataset_name": DATASET_NAME,
        "seed": seed,
        "num_classes": len(sorted_classes),
        "classes": sorted_classes,
        "splits_summary": {
            "train": len(train_recs),
            "validation": len(val_recs),
            "test": len(test_recs),
            "total_unique": len(unique_records),
            "duplicate_count": duplicate_count,
        },
        "per_class_counts": {
            cls: {
                "train": class_split_counts["train"][cls],
                "validation": class_split_counts["validation"][cls],
                "test": class_split_counts["test"][cls],
                "total": (
                    class_split_counts["train"][cls]
                    + class_split_counts["validation"][cls]
                    + class_split_counts["test"][cls]
                ),
            }
            for cls in sorted_classes
        },
        "images": manifest_entries,
    }

    with open(manifest_file, "w", encoding="utf-8") as f:
        json.dump(manifest_data, f, indent=2)
    print(f"Saved dataset manifest -> {manifest_file}")

    # Print summary table
    print_banner("Per-Class and Per-Split Distribution Table", "-")
    col_w_class = max(len(c) for c in sorted_classes) + 4
    col_w_class = max(col_w_class, 22)

    header = f"{'Class Name':<{col_w_class}}{'Train':>12}{'Validation':>12}{'Test':>12}{'Total':>12}"
    print(header)
    print("-" * len(header))

    total_train = 0
    total_val = 0
    total_test = 0

    for cls in sorted_classes:
        tr = class_split_counts["train"][cls]
        va = class_split_counts["validation"][cls]
        te = class_split_counts["test"][cls]
        tot = tr + va + te
        total_train += tr
        total_val += va
        total_test += te
        print(f"{cls:<{col_w_class}}{tr:>12,}{va:>12,}{te:>12,}{tot:>12,}")

    print("-" * len(header))
    print(f"{'TOTAL':<{col_w_class}}{total_train:>12,}{total_val:>12,}{total_test:>12,}{total_train + total_val + total_test:>12,}")
    print("-" * len(header))

    print_banner("Dataset Preparation Finished Successfully!")


if __name__ == "__main__":
    prepare_dataset()
