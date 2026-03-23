"""
Batch inference script for pneumonia detection model.
Process multiple chest X-ray images in bulk and generate a report.
"""

import os
import sys
import json
import argparse
from pathlib import Path
from typing import Any

import numpy as np
from PIL import Image


def load_model():
    """Load the trained pneumonia detection model."""
    try:
        import tensorflow as tf

        base_dir = Path(__file__).resolve().parent
        model_candidates = [
            base_dir / "backend" / "models" / "pneumonia_resnet50_final.h5",
            base_dir / "models" / "pneumonia_resnet50_final.h5",
        ]

        model_path = next((str(p) for p in model_candidates if p.exists()), None)
        if model_path is None:
            raise FileNotFoundError(
                "Model not found. Checked: "
                + ", ".join(str(p) for p in model_candidates)
            )

        # Force CPU inference to avoid DirectML duplicate OpKernel registration issues.
        try:
            tf.config.set_visible_devices([], "GPU")
        except Exception:
            pass

        with tf.device("/CPU:0"):
            model = tf.keras.models.load_model(model_path, compile=False)
        return model
    except ImportError:
        print("ERROR: TensorFlow not installed. Install with: pip install tensorflow")
        sys.exit(1)


def preprocess_image(image_path: str, img_size: tuple = (224, 224)) -> np.ndarray:
    """Load and preprocess an image for model inference."""
    try:
        img = Image.open(image_path).convert("RGB")
        img = img.resize(img_size)
        img_array = np.array(img, dtype=np.float32) / 255.0
        img_array = np.expand_dims(img_array, axis=0)
        return img_array
    except Exception as e:
        raise ValueError(f"Failed to process image {image_path}: {str(e)}")


def predict_batch(model, image_paths: list[str]) -> list[dict]:
    """Run batch predictions on multiple images."""
    results = []
    total = len(image_paths)
    
    for idx, image_path in enumerate(image_paths, 1):
        print(f"  [{idx}/{total}] Processing {os.path.basename(image_path)}...", end=" ", flush=True)
        try:
            img_array = preprocess_image(image_path)
            predictions = model.predict(img_array, verbose=0)
            
            normal_prob = float(predictions[0][0])
            pneumonia_prob = float(predictions[0][1])
            
            label = "PNEUMONIA" if pneumonia_prob > normal_prob else "NORMAL"
            confidence = float(max(normal_prob, pneumonia_prob))
            
            results.append({
                "filename": os.path.basename(image_path),
                "filepath": image_path,
                "label": label,
                "confidence": round(confidence, 4),
                "normal_prob": round(normal_prob, 4),
                "pneumonia_prob": round(pneumonia_prob, 4),
            })
            print("✓")
        except Exception as e:
            results.append({
                "filename": os.path.basename(image_path),
                "filepath": image_path,
                "error": str(e),
            })
            print("✗")
    
    return results


def generate_report(results: list[dict], output_file: str = "inference_report.json"):
    """Generate a detailed inference report."""
    total = len(results)
    successful = [r for r in results if "error" not in r]
    failed = [r for r in results if "error" in r]
    
    pneumonia_count = sum(1 for r in successful if r["label"] == "PNEUMONIA")
    normal_count = sum(1 for r in successful if r["label"] == "NORMAL")
    avg_confidence = (
        np.mean([r["confidence"] for r in successful]) if successful else 0.0
    )
    
    report = {
        "summary": {
            "total_images": total,
            "successful": len(successful),
            "failed": len(failed),
            "pneumonia_count": pneumonia_count,
            "normal_count": normal_count,
            "avg_confidence": round(avg_confidence, 4),
            "pneumonia_percentage": round((pneumonia_count / len(successful) * 100) if successful else 0, 2),
        },
        "predictions": successful,
        "errors": failed,
    }
    
    with open(output_file, "w") as f:
        json.dump(report, f, indent=2)
    
    print(f"\n✓ Report saved to {output_file}")
    print(f"\nSummary:")
    print(f"  Total images: {total}")
    print(f"  Successful: {len(successful)}")
    print(f"  Failed: {len(failed)}")
    print(f"  Pneumonia: {pneumonia_count} ({report['summary']['pneumonia_percentage']}%)")
    print(f"  Normal: {normal_count}")
    print(f"  Average confidence: {report['summary']['avg_confidence']}")
    
    return report


def main():
    parser = argparse.ArgumentParser(
        description="Batch inference for pneumonia detection model",
        formatter_class=argparse.RawDescriptionHelpFormatter,
        epilog="""
Examples:
  # Process all images in a directory
  python batch_inference.py --input ./chest_xrays
  
  # Process test dataset
  python batch_inference.py --input ./data/chest_xray/test
  
  # Save report with custom name
  python batch_inference.py --input ./images --output results.json
        """,
    )
    parser.add_argument(
        "--input",
        "-i",
        type=str,
        required=True,
        help="Input directory containing chest X-ray images (JPEG/PNG)",
    )
    parser.add_argument(
        "--output",
        "-o",
        type=str,
        default="inference_report.json",
        help="Output report filename (default: inference_report.json)",
    )
    parser.add_argument(
        "--recursive",
        "-r",
        action="store_true",
        help="Process images recursively from subdirectories",
    )
    
    args = parser.parse_args()
    
    # Validate input directory
    if not os.path.isdir(args.input):
        print(f"ERROR: Input directory not found: {args.input}")
        sys.exit(1)
    
    # Find all image files
    print(f"Scanning for images in {args.input}...")
    image_extensions = {".jpg", ".jpeg", ".png", ".JPG", ".JPEG", ".PNG"}
    
    if args.recursive:
        image_files = [
            str(f)
            for f in Path(args.input).rglob("*")
            if f.suffix in image_extensions
        ]
    else:
        image_files = [
            str(f)
            for f in Path(args.input).glob("*")
            if f.is_file() and f.suffix in image_extensions
        ]
    
    if not image_files:
        print(f"ERROR: No images found in {args.input}")
        sys.exit(1)
    
    print(f"Found {len(image_files)} images. Loading model...")
    
    # Load model and run inference
    try:
        model = load_model()
        print("✓ Model loaded successfully\n")
        results = predict_batch(model, image_files)
        generate_report(results, args.output)
    except Exception as e:
        print(f"ERROR: {str(e)}")
        sys.exit(1)


if __name__ == "__main__":
    main()
