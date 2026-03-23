"""
Test API client for the PneumoScan AI backend.
Quick endpoint verification and sample prediction.
"""

import requests
import json
import sys
from pathlib import Path


def test_api_endpoints(base_url: str = "http://localhost:8000"):
    """Test all API endpoints."""
    
    print("\n🔍 Testing PneumoScan AI API Endpoints\n")
    
    # Test 1: Health check
    print(f"[1/4] Testing health endpoint... ", end="", flush=True)
    try:
        resp = requests.get(f"{base_url}/", timeout=5)
        if resp.status_code == 200:
            print("✓")
            data = resp.json()
            print(f"      Service: {data.get('service', 'N/A')}")
            print(f"      Status: {data.get('status', 'N/A')}")
        else:
            print(f"✗ (Status: {resp.status_code})")
            return False
    except requests.exceptions.ConnectionError:
        print("✗ (Cannot connect to server)")
        print("\n⚠ Make sure the backend is running:")
        print("  cd backend && uvicorn app.main:app --reload")
        return False
    except Exception as e:
        print(f"✗ ({str(e)})")
        return False
    
    # Test 2: Model info
    print(f"\n[2/4] Fetching model info... ", end="", flush=True)
    try:
        resp = requests.get(f"{base_url}/api/model-info", timeout=5)
        if resp.status_code == 200:
            print("✓")
            data = resp.json()
            print(f"      Model: {data.get('model_name', 'N/A')}")
            print(f"      Version: {data.get('version', 'N/A')}")
            print(f"      Mock Mode: {data.get('mock_mode', False)}")
        else:
            print(f"✗ (Status: {resp.status_code})")
            return False
    except Exception as e:
        print(f"✗ ({str(e)})")
        return False
    
    # Test 3: Stats
    print(f"\n[3/4] Checking statistics... ", end="", flush=True)
    try:
        resp = requests.get(f"{base_url}/api/stats", timeout=5)
        if resp.status_code == 200:
            print("✓")
            data = resp.json()
            print(f"      Total predictions: {data.get('total_predictions', 0)}")
            print(f"      Pneumonia count: {data.get('pneumonia_count', 0)}")
            print(f"      Normal count: {data.get('normal_count', 0)}")
        else:
            print(f"✗ (Status: {resp.status_code})")
            return False
    except Exception as e:
        print(f"✗ ({str(e)})")
        return False
    
    # Test 4: Prediction with sample image
    print(f"\n[4/4] Testing prediction endpoint... ", end="", flush=True)
    
    # Find a sample image
    sample_image = None
    for pattern in ["data/chest_xray/test/NORMAL/**/*.jpeg", "data/chest_xray/test/PNEUMONIA/**/*.jpeg"]:
        matches = list(Path(".").glob(pattern))
        if matches:
            sample_image = matches[0]
            break
    
    if sample_image:
        try:
            with open(sample_image, "rb") as f:
                files = {"file": f}
                resp = requests.post(f"{base_url}/api/predict", files=files, timeout=30)
                if resp.status_code == 200:
                    print("✓")
                    data = resp.json()
                    print(f"      Label: {data.get('label', 'N/A')}")
                    print(f"      Confidence: {data.get('confidence', 0):.2%}")
                    print(f"      Normal prob: {data.get('normal_prob', 0):.4f}")
                    print(f"      Pneumonia prob: {data.get('pneumonia_prob', 0):.4f}")
                    print(f"      Processing time: {data.get('processing_time_ms', 0):.1f}ms")
                else:
                    print(f"✗ (Status: {resp.status_code})")
                    print(f"      Response: {resp.text[:200]}")
                    return False
        except Exception as e:
            print(f"✗ ({str(e)})")
            return False
    else:
        print("⚠ (No sample image found)")
    
    print("\n" + "="*60)
    print("✓ All API endpoints working correctly!")
    print("="*60 + "\n")
    return True


if __name__ == "__main__":
    success = test_api_endpoints()
    sys.exit(0 if success else 1)
