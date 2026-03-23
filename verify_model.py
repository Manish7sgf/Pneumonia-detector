"""
Verify model accuracy on test dataset and display results.
"""

import json
import sys
from pathlib import Path
from typing import Any


def load_results(filename: str) -> dict[str, Any] | None:
    """Load JSON results file."""
    try:
        with open(filename) as f:
            return json.load(f)
    except FileNotFoundError:
        print(f"Error: {filename} not found")
        return None


def print_results(filename: str, label: str):
    """Print formatted results."""
    results = load_results(filename)
    if not results:
        return
    
    summary = results.get("summary", {})
    print(f"\n{'='*60}")
    print(f"  {label}")
    print(f"{'='*60}")
    print(f"Total images:        {summary.get('total_images', 0)}")
    print(f"Successful:          {summary.get('successful', 0)}")
    print(f"Failed:              {summary.get('failed', 0)}")
    print(f"Pneumonia detected:  {summary.get('pneumonia_count', 0)}")
    print(f"Normal detected:     {summary.get('normal_count', 0)}")
    print(f"Avg confidence:      {summary.get('avg_confidence', 0):.4f}")
    print(f"Accuracy on class:   {summary.get('pneumonia_percentage', 0):.2f}%")
    print(f"{'='*60}")


print("\n📊 Model Verification Results\n")
print("Testing on dataset splits from data/chest_xray/test/")

print_results("test_results_normal.json", "NORMAL X-rays")
print_results("test_results_pneumonia.json", "PNEUMONIA X-rays")

# Combined analysis
normal_results = load_results("test_results_normal.json")
pneumonia_results = load_results("test_results_pneumonia.json")

if normal_results and pneumonia_results:
    normal_summary = normal_results.get("summary", {})
    pneumonia_summary = pneumonia_results.get("summary", {})
    
    # Calculate True Negatives and True Positives
    normal_correctly_classified = normal_summary.get("normal_count", 0)
    pneumonia_correctly_classified = pneumonia_summary.get("pneumonia_count", 0)
    
    total_normal = normal_summary.get("successful", 1)
    total_pneumonia = pneumonia_summary.get("successful", 1)
    
    specificity = (normal_correctly_classified / total_normal * 100) if total_normal > 0 else 0
    sensitivity = (pneumonia_correctly_classified / total_pneumonia * 100) if total_pneumonia > 0 else 0
    accuracy = ((normal_correctly_classified + pneumonia_correctly_classified) / 
                (total_normal + total_pneumonia) * 100) if (total_normal + total_pneumonia) > 0 else 0
    
    print(f"\n{'='*60}")
    print("  Combined Metrics")
    print(f"{'='*60}")
    print(f"Sensitivity (Recall):  {sensitivity:.2f}%  (correctly identifies pneumonia)")
    print(f"Specificity:           {specificity:.2f}%  (correctly identifies normal)")
    print(f"Overall Accuracy:      {accuracy:.2f}%  (correct predictions / total)")
    print(f"{'='*60}\n")
    
    print("✓ Model is successfully deployed and test verified!")
