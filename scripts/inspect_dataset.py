"""
FoodLens AI — Phase 1: Dataset Inspection
Dataset: SohlHealth/enhanced-indian-food-classification on Hugging Face
"""

import sys
from collections import Counter
from datasets import DatasetDict, load_dataset

DATASET_NAME = "SohlHealth/enhanced-indian-food-classification"


def print_banner(title: str, char: str = "=", width: int = 70):
    print(f"\n{char * width}")
    print(f" {title}")
    print(f"{char * width}")


def inspect_dataset():
    print_banner(f"FoodLens AI — Dataset Inspection: {DATASET_NAME}")
    print("Loading dataset from Hugging Face Hub (this may take a moment to download/verify)...")

    # 1. Load dataset with robust error handling
    try:
        dataset = load_dataset(DATASET_NAME)
    except ConnectionError as ce:
        print("\n[ERROR] Network Connection Error while accessing Hugging Face Hub.", file=sys.stderr)
        print(f"Details: {ce}", file=sys.stderr)
        print("Please check your internet connection and try again.", file=sys.stderr)
        sys.exit(1)
    except Exception as exc:
        print("\n[ERROR] Failed to load dataset from Hugging Face Hub.", file=sys.stderr)
        print(f"Details: {exc}", file=sys.stderr)
        print("\nTroubleshooting tips:", file=sys.stderr)
        print("  1. Verify the dataset exists: https://huggingface.co/datasets/SohlHealth/enhanced-indian-food-classification", file=sys.stderr)
        print("  2. If encountering rate limits, authenticate with 'huggingface-cli login' or set HF_TOKEN.", file=sys.stderr)
        print("  3. Check that your active environment has 'datasets' and 'pyarrow' installed.", file=sys.stderr)
        sys.exit(1)

    # 2. Inspect splits and row counts
    print_banner("1. Dataset Splits & Row Counts", "-")
    if isinstance(dataset, DatasetDict):
        splits = list(dataset.keys())
        print(f"Discovered splits: {splits}")
        total_examples = sum(len(dataset[s]) for s in splits)
        for s in splits:
            print(f"  - Split '{s}': {len(dataset[s]):,} examples")
        print(f"  Total examples across all splits: {total_examples:,}")
    else:
        splits = ["default"]
        dataset = DatasetDict({"default": dataset})
        total_examples = len(dataset["default"])
        print(f"Single split loaded: {total_examples:,} examples")

    # 3. Inspect real schema before processing
    print_banner("2. Schema & Features Inspection", "-")
    first_split = splits[0]
    features = dataset[first_split].features
    print(f"Columns in '{first_split}' split: {list(features.keys())}")
    print("Feature definitions:")
    for col_name, feature_type in features.items():
        print(f"  - '{col_name}': {feature_type}")

    # Check for image column
    image_cols = [c for c in features if "image" in c.lower() or "img" in c.lower()]
    if image_cols:
        print(f"\nImage column: '{image_cols[0]}' ({features[image_cols[0]]})")
    else:
        print("\n[WARNING] No column with 'image' in its name was found. Inspecting schema carefully.")

    # Check for label column
    label_cols = [c for c in features if "label" in c.lower() or "class" in c.lower() or "category" in c.lower()]
    if not label_cols:
        print("\n[ERROR] Unexpected Schema: No label column identified in dataset features.", file=sys.stderr)
        print(f"Available columns: {list(features.keys())}", file=sys.stderr)
        sys.exit(1)

    label_col = label_cols[0]
    label_feature = features[label_col]
    print(f"Label column: '{label_col}' (type: {label_feature})")

    class_names_from_feature = getattr(label_feature, "names", None)
    if class_names_from_feature:
        print(f"Predefined ClassLabel names detected ({len(class_names_from_feature)} classes).")
    else:
        print("Label feature stores raw values (e.g. strings or unmapped IDs). Extracting dynamically.")

    # 4. Extract labels without decoding image bytes
    print_banner("3. Label Extraction & Per-Class Counts", "-")

    split_counts = {}
    all_labels_collector = []
    unique_classes = set()

    for s in splits:
        print(f"Extracting labels from '{s}' split...")
        try:
            # Querying only the label column avoids decoding image pixels into memory
            raw_labels = dataset[s][label_col]
        except Exception as e:
            print(f"\n[ERROR] Failed to extract column '{label_col}' from split '{s}': {e}", file=sys.stderr)
            sys.exit(1)

        # Convert to string names if mapped to ClassLabel integers
        if class_names_from_feature:
            formatted_labels = [
                class_names_from_feature[lbl]
                if isinstance(lbl, int) and 0 <= lbl < len(class_names_from_feature)
                else str(lbl)
                for lbl in raw_labels
            ]
        else:
            formatted_labels = [str(lbl).strip() for lbl in raw_labels]

        counts = Counter(formatted_labels)
        split_counts[s] = counts
        unique_classes.update(counts.keys())
        all_labels_collector.extend(formatted_labels)

    sorted_classes = sorted(unique_classes)
    total_classes = len(sorted_classes)
    overall_counts = Counter(all_labels_collector)

    print(f"\nTotal unique classes discovered: {total_classes}")
    print("\nClass Labels:")
    for idx, name in enumerate(sorted_classes, 1):
        print(f"  {idx:2d}. {name}")

    # 5. Format per-class count table across splits
    print_banner("4. Per-Class Distribution Table", "-")

    col_w_class = max(len(c) for c in sorted_classes) + 4
    col_w_class = max(col_w_class, 22)

    header = f"{'Class Name':<{col_w_class}}"
    for s in splits:
        header += f"{s.capitalize():>12}"
    header += f"{'Total':>12}"
    print(header)
    print("-" * len(header))

    for c in sorted_classes:
        row = f"{c:<{col_w_class}}"
        for s in splits:
            row += f"{split_counts[s].get(c, 0):>12,}"
        row += f"{overall_counts[c]:>12,}"
        print(row)

    print("-" * len(header))
    summary_row = f"{'TOTAL':<{col_w_class}}"
    for s in splits:
        summary_row += f"{sum(split_counts[s].values()):>12,}"
    summary_row += f"{sum(overall_counts.values()):>12,}"
    print(summary_row)
    print("-" * len(header))

    # 6. Class balance analysis
    counts_list = list(overall_counts.values())
    if counts_list:
        min_count = min(counts_list)
        max_count = max(counts_list)
        avg_count = sum(counts_list) / len(counts_list)
        ratio = max_count / max(1, min_count)

        print("\nDistribution Insights:")
        print(f"  - Minimum images per class: {min_count}")
        print(f"  - Maximum images per class: {max_count}")
        print(f"  - Average images per class: {avg_count:.1f}")
        print(f"  - Imbalance ratio (Max / Min): {ratio:.2f}")

    print_banner("Dataset Inspection Complete!")


if __name__ == "__main__":
    inspect_dataset()
