# FoodLens AI — Indian Food Classification Pipeline

FoodLens AI is an end-to-end computer vision system designed to classify Indian food dishes and estimate nutritional information. This project uses transfer learning with **MobileNetV2** pretrained on ImageNet to classify 30 selected Indian food categories from the [`SohlHealth/enhanced-indian-food-classification`](https://huggingface.co/datasets/SohlHealth/enhanced-indian-food-classification) dataset.

---

## 30 Selected Indian Food Classes

The system focuses on an explicit allowlist of 30 common Indian dishes:

1. `aloo_gobi`
2. `aloo_masala`
3. `bhindi_masala`
4. `biryani`
5. `burger`
6. `butter_naan`
7. `chai`
8. `chapati`
9. `chicken_curry`
10. `chole`
11. `chole_bhature`
12. `coconut_chutney`
13. `dal_makhani`
14. `dhokla`
15. `dum_aloo`
16. `fish_curry`
17. `fried_rice`
18. `ghevar`
19. `green_chutney`
20. `gulab_jamun`
21. `idli`
22. `jalebi`
23. `kaathi_rolls`
24. `kadai_paneer`
25. `kebab`
26. `kheer`
27. `kulfi`
28. `lassi`
29. `masala_dosa`
30. `modak`

---

## Architecture & Data Leakage Prevention

1. **Re-Splitting for Complete Coverage**:
   - The original dataset splits have incomplete class coverage (several classes had 0 instances in validation and test).
   - All original splits are combined, filtered to the 30 target classes, deduplicated, and re-split.
2. **Deduplication via SHA-256**:
   - Every image is hashed via SHA-256 content hashing before splitting.
   - Exact duplicates cannot appear across multiple splits.
3. **Stratified 80/10/10 Splitting**:
   - Random seed: `42`.
   - Every class is guaranteed to have representative instances across train, validation, and test splits.
4. **Data Augmentation Exclusively on Train**:
   - Horizontal flips, small rotations ($\pm 10\%$), and moderate zoom ($\pm 10\%$) are applied only to training images via `tf.data`.
   - Validation and test images are never augmented.
5. **Class Imbalance Handling**:
   - Balanced class weights computed solely from training labels.
6. **MobileNetV2 Backbone**:
   - Frozen ImageNet backbone, Global Average Pooling, Dropout (0.3), and 30-class Softmax dense head.
   - Built-in `preprocess_input` layer so the model accepts standard $[0, 255]$ RGB images directly.

---

## Environment Setup

The active environment is `.venv` with TensorFlow (CPU) on macOS.

```zsh
# Activate virtual environment
source .venv/bin/activate

# Verify installed packages
python -c "import tensorflow as tf, datasets, sklearn, PIL; print('All required libraries are functional')"
```

---

## Pipeline Execution

### Step 1: Inspect the Dataset (Phase 1)
Validates the raw Hugging Face schema, image and label features, and raw split counts.
```zsh
python scripts/inspect_dataset.py
```

### Step 2: Prepare, Filter, Deduplicate & Split Dataset (Phase 2)
Filters the 30 classes, hashes images to remove duplicates, performs stratified 80/10/10 splitting, saves images into folder structure, and writes class mappings and manifest.
```zsh
python scripts/prepare_dataset.py
```
**Optional Flags:**
- `--output-dir data/processed`: Target folder (default: `data/processed`)
- `--seed 42`: Random seed for stratified splitting (default: `42`)

### Step 3: Train the MobileNetV2 Classifier
Loads prepared dataset folders, builds transfer learning model, applies data augmentation on train data only, fits with class weighting, early stopping, and checkpointing.
```zsh
python scripts/train_foodlens.py --epochs 15 --batch-size 16
```
**Optional Flags:**
- `--batch-size 16`: Batch size optimized for Mac CPU (default: `16`)
- `--epochs 15`: Max epochs (default: `15`)
- `--learning-rate 0.001`: Initial Adam learning rate (default: `0.001`)
- `--dropout 0.3`: Dropout rate before softmax (default: `0.3`)
- `--patience 5`: Early stopping patience (default: `5`)

### Step 4: Evaluate on Held-Out Test Set
Evaluates the saved best checkpoint strictly on the held-out test split, reporting overall accuracy, macro precision, macro recall, macro F1, per-class breakdown, and confusion matrix.
```zsh
python scripts/evaluate_foodlens.py
```

---

## Output Directory Structure

```
FoodLensAI/
├── data/
│   └── processed/
│       ├── train/
│       │   ├── aloo_gobi/
│       │   └── ... (30 class folders)
│       ├── validation/
│       │   └── ... (30 class folders)
│       ├── test/
│       │   └── ... (30 class folders)
│       ├── class_indices.json      # Class name to integer mapping
│       ├── classes.json            # Deterministic alphabetical class list
│       └── manifest.json           # Full split metadata, hashes, and counts
├── models/
│   ├── foodlens_mobilenetv2_best.keras  # Best checkpoint (val_loss)
│   ├── class_indices.json               # Exported class mapping
│   ├── training_log.csv                 # Per-epoch training metrics
│   ├── training_history.json            # Training and validation history
│   ├── training_history.png             # Loss and accuracy curves
│   ├── evaluation_metrics.json          # Test accuracy, macro & per-class metrics
│   └── confusion_matrix.png             # High-resolution test confusion matrix
└── scripts/
    ├── inspect_dataset.py          # Phase 1 dataset schema inspection
    ├── prepare_dataset.py          # Phase 2 filtering, dedup & stratified split
    ├── train_foodlens.py           # Phase 2 MobileNetV2 transfer learning
    └── evaluate_foodlens.py        # Phase 2 test evaluation & confusion matrix
```

---

## Troubleshooting & Best Practices

1. **Memory Handling on Mac**:
   - `scripts/prepare_dataset.py` streams image bytes directly without decoding the entire dataset into RAM at once.
   - When writing to disk, images are opened one by one in PIL and saved as RGB JPEGs.
2. **Mac CPU Training**:
   - The default batch size is set to `16` to ensure stable memory pressure and efficient throughput on Mac CPU.
   - `tf.data.AUTOTUNE` prefetching is enabled to overlap data loading with CPU tensor computation.
3. **Hugging Face Hub Rate Limits**:
   - If you encounter rate limits downloading the raw dataset, run `huggingface-cli login` or export `HF_TOKEN="your_token"`. Once downloaded, the raw dataset is cached locally in `~/.cache/huggingface/`.
4. **Reproducibility**:
   - Seed `42` is used across NumPy, TensorFlow, Python's hashing, and Scikit-Learn's stratified splitting.
