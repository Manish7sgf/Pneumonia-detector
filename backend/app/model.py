import io
import os
import json
import base64
import random
import importlib
from typing import Any

import numpy as np
from PIL import Image, ImageFilter

IMAGE_SIZE: tuple[int, int] = (224, 224)
MODEL_PATH_DEFAULT: str = "./models/pneumonia_resnet50_final.h5"
THRESHOLD_PATH_DEFAULT: str = "./models/decision_threshold.json"
GRAD_CAM_LAYER: str = "conv5_block3_out"
CLASS_NAMES: list[str] = ["NORMAL", "PNEUMONIA"]


class PneumoniaModel:
    """
    Pneumonia detection model wrapper.

    Loads a trained ResNet50 model for pneumonia classification from chest X-rays.
    Falls back to mock mode if the model file is not found, returning realistic
    random predictions for development without the .h5 file.
    """

    def __init__(self) -> None:
        self.model: Any = None
        self.mock_mode: bool = False
        self.model_path: str = os.getenv("MODEL_PATH", MODEL_PATH_DEFAULT)
        self.threshold_path: str = os.getenv("DECISION_THRESHOLD_PATH", THRESHOLD_PATH_DEFAULT)
        self.version: str = "1.0.0"
        self.model_name: str = "PneumoNet ResNet50"
        self.decision_threshold: float = 0.5

    def load(self) -> None:
        """
        Load the TensorFlow model from disk.
        Falls back to mock mode with a yellow warning if model file not found.
        """
        if not os.path.exists(self.model_path):
            self.mock_mode = True
            print("\033[93m" + "=" * 60)
            print("⚠  WARNING: Model file not found!")
            print(f"   Path: {self.model_path}")
            print("   Running in MOCK MODE — predictions are random.")
            print("   Place your trained model file to enable real predictions.")
            print("=" * 60 + "\033[0m")
            return

        try:
            # Default to CPU inference for backend stability on Windows DirectML.
            # Set MODEL_DEVICE=gpu to attempt GPU loading.
            model_device = os.getenv("MODEL_DEVICE", "cpu").strip().lower()

            tf = importlib.import_module("tensorflow")

            if model_device == "cpu":
                try:
                    tf.config.set_visible_devices([], "GPU")
                except Exception:
                    # Safe to continue; CPU context below still enforces inference device.
                    pass

                with tf.device("/CPU:0"):
                    self.model = tf.keras.models.load_model(self.model_path, compile=False)
            else:
                # Inference-only load avoids optimizer/training state restore issues.
                self.model = tf.keras.models.load_model(self.model_path, compile=False)

            self.mock_mode = False
            self._load_decision_threshold()
            print(f"✓ Model loaded successfully from {self.model_path} (device={model_device})")
        except Exception as e:
            self.mock_mode = True
            print("\033[93m" + "=" * 60)
            print(f"⚠  WARNING: Failed to load model: {e}")
            print("   Running in MOCK MODE — predictions are random.")
            print("=" * 60 + "\033[0m")

    def predict(self, image: Image.Image) -> dict:
        """
        Run prediction on a chest X-ray image.

        Args:
            image: PIL Image of the chest X-ray.

        Returns:
            Dictionary containing:
                - label: 'PNEUMONIA' or 'NORMAL'
                - confidence: float (0-1)
                - normal_prob: float (0-1)
                - pneumonia_prob: float (0-1)
                - heatmap_base64: base64-encoded Grad-CAM heatmap PNG
        """
        if self.mock_mode:
            return self._mock_predict(image)
        return self._real_predict(image)

    def _preprocess_image(self, image: Image.Image) -> "np.ndarray":
        """Resize and normalize image for model input (ResNet50 expects RGB 224x224x3)."""
        # Convert grayscale to RGB if needed (duplicate channel 3 times)
        if image.mode != 'RGB':
            image = image.convert('RGB')
        
        img: Image.Image = image.resize(IMAGE_SIZE)
        img_array: np.ndarray = np.array(img, dtype=np.float32) / 255.0
        # img_array shape is now (224, 224, 3)
        
        # Add batch dimension: (1, 224, 224, 3)
        img_array = np.expand_dims(img_array, axis=0)
        return img_array

    def _load_decision_threshold(self) -> None:
        """Load tuned decision threshold if available; fallback to default 0.5."""
        try:
            if not os.path.exists(self.threshold_path):
                self.decision_threshold = 0.5
                print(f"Threshold file not found at {self.threshold_path}. Using default threshold=0.50")
                return

            with open(self.threshold_path, "r", encoding="utf-8") as f:
                payload = json.load(f)

            threshold = float(payload.get("decision_threshold", 0.5))
            # Clamp to valid probability range.
            threshold = max(0.0, min(1.0, threshold))
            self.decision_threshold = threshold
            print(f"Loaded tuned decision threshold: {self.decision_threshold:.2f}")
        except Exception as exc:
            self.decision_threshold = 0.5
            print(f"Failed to load threshold file ({exc}). Using default threshold=0.50")

    def _real_predict(self, image: Image.Image) -> dict:
        """Run actual model prediction with Grad-CAM."""
        if self.model is None:
            raise RuntimeError("Model is not loaded. Call load() before prediction.")

        tf = importlib.import_module("tensorflow")

        img_array: np.ndarray = self._preprocess_image(image)

        # Grad-CAM computation
        grad_model = tf.keras.models.Model(
            inputs=self.model.input,
            outputs=[
                self.model.get_layer(GRAD_CAM_LAYER).output,
                self.model.output
            ]
        )

        with tf.GradientTape() as tape:
            conv_outputs, predictions = grad_model(img_array)
            probs_np = predictions[0].numpy()
            normal_prob: float = float(probs_np[0])
            pneumonia_prob: float = float(probs_np[1]) if len(probs_np) > 1 else float(1 - probs_np[0])

            # Threshold-based decision can reduce false positives compared to fixed argmax.
            predicted_class: int = 1 if pneumonia_prob >= self.decision_threshold else 0
            class_output = predictions[:, predicted_class]

        grads = tape.gradient(class_output, conv_outputs)
        pooled_grads = tf.reduce_mean(grads, axis=(0, 1, 2))

        conv_outputs_val: np.ndarray = conv_outputs[0].numpy()
        pooled_grads_val: np.ndarray = pooled_grads.numpy()

        for i in range(len(pooled_grads_val)):
            conv_outputs_val[:, :, i] *= pooled_grads_val[i]

        heatmap: np.ndarray = np.mean(conv_outputs_val, axis=-1)
        heatmap = np.maximum(heatmap, 0)
        if np.max(heatmap) > 0:
            heatmap /= np.max(heatmap)

        heatmap_base64: str = self._generate_heatmap_overlay(image, heatmap)

        label: str = CLASS_NAMES[predicted_class]
        confidence: float = float(max(normal_prob, pneumonia_prob))

        return {
            "label": label,
            "confidence": confidence,
            "normal_prob": normal_prob,
            "pneumonia_prob": pneumonia_prob,
            "heatmap_base64": heatmap_base64,
        }

    def _mock_predict(self, image: Image.Image) -> dict:
        is_pneumonia: bool = random.random() > 0.45

        if is_pneumonia:
            pneumonia_prob: float = round(random.uniform(0.65, 0.98), 4)
            normal_prob: float = round(1 - pneumonia_prob, 4)
            label: str = "PNEUMONIA"
        else:
            normal_prob = round(random.uniform(0.65, 0.98), 4)
            pneumonia_prob = round(1 - normal_prob, 4)
            label = "NORMAL"

        confidence: float = max(normal_prob, pneumonia_prob)

        # Generate a mock heatmap overlay
        heatmap_base64: str = self._generate_mock_heatmap(image)

        return {
            "label": label,
            "confidence": confidence,
            "normal_prob": normal_prob,
            "pneumonia_prob": pneumonia_prob,
            "heatmap_base64": heatmap_base64,
        }

    def _generate_heatmap_overlay(self, original: Image.Image, heatmap: np.ndarray) -> str:
        """
        Generate a Grad-CAM heatmap overlay on the original image.

        Args:
            original: Original PIL Image.
            heatmap: 2D numpy array of the heatmap values.

        Returns:
            Base64-encoded PNG string of the overlay.
        """
        # Resize heatmap to match original image
        heatmap_resized: np.ndarray = np.array(
            Image.fromarray((heatmap * 255).astype(np.uint8)).resize(
                original.size, Image.Resampling.BILINEAR
            )
        )

        # Create colored heatmap (red channel)
        colored: np.ndarray = np.zeros((*heatmap_resized.shape, 4), dtype=np.uint8)
        colored[:, :, 0] = heatmap_resized  # Red
        colored[:, :, 3] = (heatmap_resized * 0.6).astype(np.uint8)  # Alpha

        # Overlay on original
        base: Image.Image = original.convert("RGBA").resize(original.size)
        overlay: Image.Image = Image.fromarray(colored, "RGBA")
        composite: Image.Image = Image.alpha_composite(base, overlay)

        # Convert to base64
        buffer: io.BytesIO = io.BytesIO()
        composite.convert("RGB").save(buffer, format="PNG")
        buffer.seek(0)
        return base64.b64encode(buffer.getvalue()).decode("utf-8")

    def _generate_mock_heatmap(self, image: Image.Image) -> str:
        """
        Generate a mock heatmap for development mode.
        Creates a gaussian-like red overlay centered on the image.
        """
        width, height = image.size
        heatmap: np.ndarray = np.zeros((height, width), dtype=np.float32)

        # Create a random gaussian-like hotspot
        cx: int = random.randint(width // 4, 3 * width // 4)
        cy: int = random.randint(height // 4, 3 * height // 4)
        radius: int = min(width, height) // 3

        y_grid, x_grid = np.mgrid[0:height, 0:width]
        dist: np.ndarray = np.sqrt((x_grid - cx) ** 2 + (y_grid - cy) ** 2)
        heatmap = np.exp(-(dist ** 2) / (2 * (radius / 2) ** 2))
        heatmap = (heatmap / heatmap.max()).astype(np.float32)

        return self._generate_heatmap_overlay(image, heatmap)
