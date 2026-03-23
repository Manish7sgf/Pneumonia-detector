# pyright: reportMissingImports=false, reportMissingModuleSource=false

import argparse
import json
import os
import shutil
from pathlib import Path

import matplotlib.pyplot as plt
import numpy as np
import tensorflow as tf
from sklearn.model_selection import StratifiedKFold
from sklearn.utils import class_weight
from tensorflow.keras.applications import ResNet50
from tensorflow.keras.callbacks import EarlyStopping, ModelCheckpoint, ReduceLROnPlateau
from tensorflow.keras.layers import Dense, Dropout, GlobalAveragePooling2D
from tensorflow.keras.models import Model
from tensorflow.keras.optimizers import Adam
from tensorflow.keras.preprocessing.image import ImageDataGenerator

# ----------------- Configuration -----------------
BASE_DIR = os.path.dirname(os.path.abspath(__file__))


def resolve_dataset_dir():
    candidates = [
        os.path.join(BASE_DIR, "data", "chest_xray"),
        os.path.join(BASE_DIR, "data", "chest_xray", "chest_xray"),
    ]

    for candidate in candidates:
        if all(os.path.isdir(os.path.join(candidate, split)) for split in ("train", "val", "test")):
            return candidate

    raise FileNotFoundError(
        "Dataset not found. Expected one of: "
        f"{candidates[0]} or {candidates[1]} with train/val/test subfolders."
    )


DATA_DIR = resolve_dataset_dir()
TRAIN_DIR = os.path.join(DATA_DIR, "train")
VAL_DIR = os.path.join(DATA_DIR, "val")
TEST_DIR = os.path.join(DATA_DIR, "test")

MERGED_DATA_DIR = os.path.join(BASE_DIR, "data", "merged_chest_xray")

IMG_SIZE = (224, 224)
BATCH_SIZE = 32
EPOCHS = 20
MODEL_SAVE_PATH = "./backend/models/pneumonia_resnet50_final.h5"
THRESHOLD_SAVE_PATH = "./backend/models/decision_threshold.json"
RANDOM_SEED = 42

# Ensure save directory exists
os.makedirs(os.path.dirname(MODEL_SAVE_PATH), exist_ok=True)
# -------------------------------------------------


def configure_gpu() -> None:
    train_device = os.getenv("TRAIN_DEVICE", "cpu").strip().lower()
    if train_device == "cpu":
        # DirectML on some Windows setups can fail for tf.data shuffle kernels.
        # Force CPU for stable training unless user explicitly opts into GPU.
        try:
            tf.config.set_visible_devices([], "GPU")
        except Exception:
            pass
        print("Training device: CPU (TRAIN_DEVICE=cpu)")
        return

    gpus = tf.config.list_physical_devices("GPU")
    if not gpus:
        print("No GPU detected by TensorFlow. Training will run on CPU.")
        return

    for gpu in gpus:
        try:
            tf.config.experimental.set_memory_growth(gpu, True)
        except RuntimeError:
            # Memory growth must be set before GPUs are initialized.
            pass

    print(f"TensorFlow GPUs available: {len(gpus)}")
    for index, gpu in enumerate(gpus):
        print(f"  GPU {index}: {gpu}")

def build_model():
    print("Building ResNet50 Model...")
    # Load pre-trained ResNet50 without top classification layers
    base_model = ResNet50(weights='imagenet', include_top=False, input_shape=(*IMG_SIZE, 3))
    
    # Freeze base model layers initially
    for layer in base_model.layers:
        layer.trainable = False

    # Add custom classification head
    x = base_model.output
    x = GlobalAveragePooling2D()(x)
    x = Dense(512, activation='relu')(x)
    x = Dropout(0.5)(x)
    predictions = Dense(2, activation='softmax')(x) # 2 classes: NORMAL, PNEUMONIA

    model = Model(inputs=base_model.input, outputs=predictions)
    
    model.compile(
        optimizer=Adam(learning_rate=1e-4),
        loss='categorical_crossentropy',
        metrics=['accuracy', tf.keras.metrics.AUC(name='auc')]
    )
    return base_model, model


def parse_args() -> argparse.Namespace:
    parser = argparse.ArgumentParser(description="Train pneumonia detector with threshold tuning and CV")
    parser.add_argument("--cross-val-folds", type=int, default=0, help="Number of CV folds (0 disables CV)")
    parser.add_argument("--cv-epochs", type=int, default=5, help="Epochs per CV fold")
    parser.add_argument("--epochs", type=int, default=EPOCHS, help="Epochs for phase-1 training")
    parser.add_argument("--finetune-epochs", type=int, default=EPOCHS // 2, help="Epochs for phase-2 fine-tuning")
    parser.add_argument("--batch-size", type=int, default=BATCH_SIZE, help="Batch size for training")
    parser.add_argument(
        "--target-sensitivity",
        type=float,
        default=0.95,
        help="Target minimum sensitivity when tuning threshold to reduce false positives",
    )
    return parser.parse_args()


def _copy_images(src_dir: str, dest_dir: str, prefix: str = "") -> int:
    src_path = Path(src_dir)
    if not src_path.exists():
        return 0

    copied = 0
    for ext in ("*.jpg", "*.jpeg", "*.png"):
        for src_file in src_path.rglob(ext):
            dst_name = f"{prefix}_{src_file.name}" if prefix else src_file.name
            dst_file = Path(dest_dir) / dst_name
            # Ensure unique names when multiple sources contain same file name.
            if dst_file.exists():
                dst_file = Path(dest_dir) / f"{prefix}_{src_file.stem}_{copied}{src_file.suffix}"
            shutil.copy2(src_file, dst_file)
            copied += 1
    return copied


def prepare_dataset_with_external_sources() -> tuple[str, str, str]:
    """
    Build merged train/val/test directories including optional external datasets.

    External dirs can be provided via EXTRA_DATASET_DIRS (comma-separated).
    Supported source layouts:
    1) split layout: <root>/train|val|test/NORMAL|PNEUMONIA
    2) unsplit layout: <root>/NORMAL|PNEUMONIA (auto split 80/10/10)
    """
    extra_dirs_raw = os.getenv("EXTRA_DATASET_DIRS", "").strip()
    if not extra_dirs_raw:
        return TRAIN_DIR, VAL_DIR, TEST_DIR

    np.random.seed(RANDOM_SEED)
    if os.path.isdir(MERGED_DATA_DIR):
        shutil.rmtree(MERGED_DATA_DIR)

    for split in ("train", "val", "test"):
        for cls in ("NORMAL", "PNEUMONIA"):
            os.makedirs(os.path.join(MERGED_DATA_DIR, split, cls), exist_ok=True)

    # Copy base dataset first.
    for split in ("train", "val", "test"):
        for cls in ("NORMAL", "PNEUMONIA"):
            _copy_images(
                os.path.join(DATA_DIR, split, cls),
                os.path.join(MERGED_DATA_DIR, split, cls),
                prefix="base",
            )

    extra_dirs = [d.strip() for d in extra_dirs_raw.split(",") if d.strip()]
    print(f"Including external data sources: {extra_dirs}")

    for source_idx, source_root in enumerate(extra_dirs):
        source_prefix = f"ext{source_idx}"
        split_layout_ok = all(
            os.path.isdir(os.path.join(source_root, split, cls))
            for split in ("train", "val", "test")
            for cls in ("NORMAL", "PNEUMONIA")
        )

        if split_layout_ok:
            for split in ("train", "val", "test"):
                for cls in ("NORMAL", "PNEUMONIA"):
                    copied = _copy_images(
                        os.path.join(source_root, split, cls),
                        os.path.join(MERGED_DATA_DIR, split, cls),
                        prefix=source_prefix,
                    )
                    print(f"  {source_root} -> {split}/{cls}: +{copied} images")
            continue

        # Fallback: unsplit class folders, split into train/val/test.
        for cls in ("NORMAL", "PNEUMONIA"):
            class_dir = Path(source_root) / cls
            if not class_dir.exists():
                print(f"  Skipping {source_root}: missing expected folder {class_dir}")
                continue

            class_files = []
            for ext in ("*.jpg", "*.jpeg", "*.png"):
                class_files.extend(class_dir.rglob(ext))

            if not class_files:
                continue

            np.random.shuffle(class_files)
            n = len(class_files)
            n_train = int(n * 0.8)
            n_val = int(n * 0.1)

            buckets = {
                "train": class_files[:n_train],
                "val": class_files[n_train:n_train + n_val],
                "test": class_files[n_train + n_val:],
            }

            for split, files in buckets.items():
                copied = 0
                for idx, src_file in enumerate(files):
                    dst_name = f"{source_prefix}_{cls.lower()}_{idx}{src_file.suffix}"
                    dst_file = Path(MERGED_DATA_DIR) / split / cls / dst_name
                    shutil.copy2(src_file, dst_file)
                    copied += 1
                print(f"  {source_root} (auto-split) -> {split}/{cls}: +{copied} images")

    return (
        os.path.join(MERGED_DATA_DIR, "train"),
        os.path.join(MERGED_DATA_DIR, "val"),
        os.path.join(MERGED_DATA_DIR, "test"),
    )


def list_labeled_images(directories: list[str]) -> tuple[np.ndarray, np.ndarray]:
    file_paths: list[str] = []
    labels: list[int] = []
    label_map = {"NORMAL": 0, "PNEUMONIA": 1}

    for root_dir in directories:
        for class_name, class_idx in label_map.items():
            class_dir = Path(root_dir) / class_name
            if not class_dir.exists():
                continue
            for ext in ("*.jpg", "*.jpeg", "*.png"):
                for file_path in class_dir.rglob(ext):
                    file_paths.append(str(file_path))
                    labels.append(class_idx)

    return np.array(file_paths), np.array(labels)


def build_tf_dataset(
    file_paths: np.ndarray,
    labels: np.ndarray,
    batch_size: int,
    augment: bool,
    shuffle: bool,
) -> tf.data.Dataset:
    ds = tf.data.Dataset.from_tensor_slices((file_paths, labels))
    if shuffle:
        ds = ds.shuffle(buffer_size=len(file_paths), reshuffle_each_iteration=True)

    augmenter = tf.keras.Sequential(
        [
            tf.keras.layers.RandomFlip("horizontal"),
            tf.keras.layers.RandomRotation(0.08),
            tf.keras.layers.RandomZoom(0.15),
            tf.keras.layers.RandomTranslation(0.1, 0.1),
            tf.keras.layers.RandomContrast(0.15),
        ],
        name="cv_augmentation",
    )

    def _load_image(path: tf.Tensor, label: tf.Tensor) -> tuple[tf.Tensor, tf.Tensor]:
        image_bytes = tf.io.read_file(path)
        image = tf.image.decode_image(image_bytes, channels=3, expand_animations=False)
        image = tf.image.resize(image, IMG_SIZE)
        image = tf.cast(image, tf.float32) / 255.0
        if augment:
            image = augmenter(image, training=True)
        y = tf.one_hot(label, depth=2)
        return image, y

    ds = ds.map(_load_image, num_parallel_calls=tf.data.AUTOTUNE)
    ds = ds.batch(batch_size).prefetch(tf.data.AUTOTUNE)
    return ds


def run_cross_validation(folds: int, cv_epochs: int, batch_size: int) -> None:
    if folds < 2:
        return

    print(f"\n--- Running {folds}-Fold Cross-Validation ---")
    file_paths, labels = list_labeled_images([TRAIN_DIR, VAL_DIR])
    if len(file_paths) == 0:
        print("No files found for cross-validation. Skipping.")
        return

    skf = StratifiedKFold(n_splits=folds, shuffle=True, random_state=RANDOM_SEED)
    fold_scores: list[float] = []

    for fold_idx, (train_idx, val_idx) in enumerate(skf.split(file_paths, labels), start=1):
        print(f"\nFold {fold_idx}/{folds}")
        x_train, y_train = file_paths[train_idx], labels[train_idx]
        x_val, y_val = file_paths[val_idx], labels[val_idx]

        train_ds = build_tf_dataset(x_train, y_train, batch_size, augment=True, shuffle=True)
        val_ds = build_tf_dataset(x_val, y_val, batch_size, augment=False, shuffle=False)

        class_weights = class_weight.compute_class_weight(
            class_weight="balanced",
            classes=np.unique(y_train),
            y=y_train,
        )
        class_weight_dict = dict(enumerate(class_weights))

        _, cv_model = build_model()
        cv_callbacks = [
            EarlyStopping(monitor="val_auc", mode="max", patience=2, restore_best_weights=True, verbose=1),
            ReduceLROnPlateau(monitor="val_loss", factor=0.2, patience=1, min_lr=1e-6, verbose=1),
        ]

        cv_model.fit(
            train_ds,
            validation_data=val_ds,
            epochs=cv_epochs,
            class_weight=class_weight_dict,
            callbacks=cv_callbacks,
            verbose=1,
        )

        eval_result = cv_model.evaluate(val_ds, verbose=0)
        if isinstance(eval_result, list):
            _, acc, auc = eval_result
        else:
            # Fallback for environments returning a scalar metric.
            acc = float(eval_result)
            auc = float(eval_result)
        fold_scores.append(float(auc))
        print(f"Fold {fold_idx} validation accuracy={acc:.4f}, auc={auc:.4f}")

    print(
        "Cross-validation AUC summary: "
        f"mean={np.mean(fold_scores):.4f}, std={np.std(fold_scores):.4f}, folds={fold_scores}"
    )


def tune_decision_threshold(model: tf.keras.Model, val_generator, target_sensitivity: float) -> float:
    """
    Tune threshold to reduce false positives while keeping sensitivity at target level.
    """
    val_generator.reset()
    probs = model.predict(val_generator, verbose=0)
    y_true = val_generator.classes.astype(np.int32)
    pneumonia_probs = probs[:, 1]

    best_threshold = 0.5
    best_specificity = -1.0
    best_f1 = -1.0
    fallback_best_f1 = -1.0
    fallback_threshold = 0.5

    for threshold in np.arange(0.1, 0.95, 0.01):
        y_pred = (pneumonia_probs >= threshold).astype(np.int32)
        tp = int(np.sum((y_true == 1) & (y_pred == 1)))
        tn = int(np.sum((y_true == 0) & (y_pred == 0)))
        fp = int(np.sum((y_true == 0) & (y_pred == 1)))
        fn = int(np.sum((y_true == 1) & (y_pred == 0)))

        sensitivity = tp / max(tp + fn, 1)
        specificity = tn / max(tn + fp, 1)
        precision = tp / max(tp + fp, 1)
        f1 = (2 * precision * sensitivity) / max(precision + sensitivity, 1e-8)

        if f1 > fallback_best_f1:
            fallback_best_f1 = f1
            fallback_threshold = float(threshold)

        if sensitivity >= target_sensitivity:
            if (specificity > best_specificity) or (
                np.isclose(specificity, best_specificity) and f1 > best_f1
            ):
                best_threshold = float(threshold)
                best_specificity = specificity
                best_f1 = f1

    if best_specificity < 0:
        best_threshold = fallback_threshold
        print(
            "No threshold met target sensitivity. "
            f"Using fallback threshold by best F1: {best_threshold:.2f}"
        )

    y_pred_final = (pneumonia_probs >= best_threshold).astype(np.int32)
    tp = int(np.sum((y_true == 1) & (y_pred_final == 1)))
    tn = int(np.sum((y_true == 0) & (y_pred_final == 0)))
    fp = int(np.sum((y_true == 0) & (y_pred_final == 1)))
    fn = int(np.sum((y_true == 1) & (y_pred_final == 0)))
    sensitivity = tp / max(tp + fn, 1)
    specificity = tn / max(tn + fp, 1)

    threshold_payload = {
        "decision_threshold": best_threshold,
        "target_sensitivity": target_sensitivity,
        "validation_metrics": {
            "true_positives": tp,
            "true_negatives": tn,
            "false_positives": fp,
            "false_negatives": fn,
            "sensitivity": sensitivity,
            "specificity": specificity,
        },
    }

    with open(THRESHOLD_SAVE_PATH, "w", encoding="utf-8") as f:
        json.dump(threshold_payload, f, indent=2)

    print(f"Saved tuned decision threshold to {THRESHOLD_SAVE_PATH}: {best_threshold:.2f}")
    print(f"Validation sensitivity={sensitivity:.4f}, specificity={specificity:.4f}")
    return best_threshold


def plot_history(history):
    plt.figure(figsize=(12, 4))
    
    plt.subplot(1, 2, 1)
    plt.plot(history.history['accuracy'], label='Train Accuracy')
    plt.plot(history.history['val_accuracy'], label='Validation Accuracy')
    plt.title('Model Accuracy')
    plt.ylabel('Accuracy')
    plt.xlabel('Epoch')
    plt.legend()
    
    plt.subplot(1, 2, 2)
    plt.plot(history.history['loss'], label='Train Loss')
    plt.plot(history.history['val_loss'], label='Validation Loss')
    plt.title('Model Loss')
    plt.ylabel('Loss')
    plt.xlabel('Epoch')
    plt.legend()
    
    plt.savefig('training_history.png')
    print("Training history plot saved as 'training_history.png'")


def main():
    args = parse_args()
    print(f"Using dataset directory: {DATA_DIR}")
    configure_gpu()

    if not os.path.exists(TRAIN_DIR):
        raise FileNotFoundError(f"Training data not found at {TRAIN_DIR}. Please extract the dataset into the data/ directory.")

    if args.cross_val_folds >= 2:
        run_cross_validation(args.cross_val_folds, args.cv_epochs, args.batch_size)

    train_dir, val_dir, test_dir = prepare_dataset_with_external_sources()
    print(f"Training split: {train_dir}")
    print(f"Validation split: {val_dir}")
    print(f"Test split: {test_dir}")

    # 1. Data Generators with Augmentation for training
    print("Preparing Data Generators...")
    train_datagen = ImageDataGenerator(
        rescale=1./255,
        rotation_range=25,
        zoom_range=0.2,
        width_shift_range=0.15,
        height_shift_range=0.15,
        shear_range=0.15,
        brightness_range=(0.8, 1.2),
        horizontal_flip=True,
        fill_mode='nearest'
    )

    # Only rescaling for validation/test
    val_test_datagen = ImageDataGenerator(rescale=1./255)

    train_generator = train_datagen.flow_from_directory(
        train_dir,
        target_size=IMG_SIZE,
        batch_size=args.batch_size,
        class_mode='categorical'
    )

    val_generator = val_test_datagen.flow_from_directory(
        val_dir,
        target_size=IMG_SIZE,
        batch_size=args.batch_size,
        class_mode='categorical',
        shuffle=False,
    )

    test_generator = val_test_datagen.flow_from_directory(
        test_dir,
        target_size=IMG_SIZE,
        batch_size=args.batch_size,
        class_mode='categorical',
        shuffle=False
    )

    # 2. Handle Class Imbalance
    # Pneumonia dataset usually has many more pneumonia cases than normal ones
    class_weights = class_weight.compute_class_weight(
        class_weight='balanced',
        classes=np.unique(train_generator.classes),
        y=train_generator.classes
    )
    class_weight_dict = dict(enumerate(class_weights))
    print(f"Class weights computed: {class_weight_dict}")

    # 3. Build Model
    base_model, model = build_model()
    model.summary()

    # 4. Callbacks
    callbacks = [
        ModelCheckpoint(MODEL_SAVE_PATH, monitor='val_auc', mode='max', save_best_only=True, verbose=1),
        EarlyStopping(monitor='val_auc', mode='max', patience=5, verbose=1, restore_best_weights=True),
        ReduceLROnPlateau(monitor='val_loss', factor=0.2, patience=3, min_lr=1e-6, verbose=1)
    ]

    # 5. Train Top Layers
    print("\n--- Phase 1: Training Top Layers ---")
    history = model.fit(
        train_generator,
        steps_per_epoch=max(1, train_generator.samples // args.batch_size),
        validation_data=val_generator,
        validation_steps=max(1, val_generator.samples // args.batch_size),
        epochs=args.epochs,
        class_weight=class_weight_dict,
        callbacks=callbacks
    )

    # 6. Fine-Tuning (unfreeze some base layers)
    print("\n--- Phase 2: Fine-Tuning ---")
    # Unfreeze the last few layers of ResNet50
    for layer in base_model.layers[-20:]:
        layer.trainable = True

    model.compile(
        optimizer=Adam(learning_rate=1e-5), # Lower learning rate for fine-tuning
        loss='categorical_crossentropy',
        metrics=['accuracy', tf.keras.metrics.AUC(name='auc')]
    )

    if args.finetune_epochs > 0:
        history_finetune = model.fit(
            train_generator,
            steps_per_epoch=max(1, train_generator.samples // args.batch_size),
            validation_data=val_generator,
            validation_steps=max(1, val_generator.samples // args.batch_size),
            epochs=args.finetune_epochs,
            class_weight=class_weight_dict,
            callbacks=callbacks
        )

    # 7. Evaluate on Test Set
    print("\n--- Evaluating on Test Set ---")
    
    # Load best model saved by checkpoint
    best_model = tf.keras.models.load_model(MODEL_SAVE_PATH)
    
    test_loss, test_acc, test_auc = best_model.evaluate(test_generator)
    print(f"Test Accuracy: {test_acc*100:.2f}%")
    print(f"Test AUC: {test_auc:.4f}")
    
    tune_decision_threshold(best_model, val_generator, args.target_sensitivity)

    print(f"\nModel successfully trained and saved to: {MODEL_SAVE_PATH}")
    plot_history(history)


if __name__ == '__main__':
    main()
