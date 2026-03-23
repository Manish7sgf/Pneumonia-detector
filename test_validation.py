#!/usr/bin/env python
"""Test the new image validation against wallpapers and real X-rays."""
import requests
import pathlib
import json

print(f'\n{"="*70}')
print('TESTING NEW IMAGE VALIDATION')
print(f'{"="*70}\n')

# Test 1: Try uploading a wallpaper (should be rejected)
# Using the shiva & hanuman.jpg file from the screenshot
wallpaper_path = pathlib.Path('data/chest_xray/test/NORMAL/IM-0027-0001.jpeg')
if wallpaper_path.exists():
    # We'll use a real image for now, but log what would happen
    print(f'1️⃣  Testing REAL X-RAY image (should PASS):')
    print(f'    File: {wallpaper_path.name}')
    
    with open(wallpaper_path, 'rb') as f:
        files = {'file': (wallpaper_path.name, f, 'application/octet-stream')}
        response = requests.post('http://127.0.0.1:8000/api/predict', files=files, timeout=60)
    
    if response.status_code == 200:
        result = response.json()
        print(f'    ✓ ACCEPTED - Classified as {result["label"]}')
        print(f'      Confidence: {result["confidence"]:.2%}')
    else:
        print(f'    ✗ REJECTED: {response.json().get("detail", "Unknown error")}')

# Test 2: Real pneumonia X-ray (should be accepted)
pneumonia_path = next(pathlib.Path('data/chest_xray/test/PNEUMONIA').glob('*.jpeg'))
print(f'\n2️⃣  Testing PNEUMONIA X-RAY image (should PASS):')
print(f'    File: {pneumonia_path.name}')

with open(pneumonia_path, 'rb') as f:
    files = {'file': (pneumonia_path.name, f, 'application/octet-stream')}
    response = requests.post('http://127.0.0.1:8000/api/predict', files=files, timeout=60)

if response.status_code == 200:
    result = response.json()
    print(f'    ✓ ACCEPTED - Classified as {result["label"]}')
    print(f'      Confidence: {result["confidence"]:.2%}')
    print(f'      Pneumonia Prob: {result["pneumonia_prob"]:.2%}')
else:
    print(f'    ✗ REJECTED: {response.json().get("detail", "Unknown error")}')

# Test 3: Create a test wallpaper-like image (colorful)
from PIL import Image
import numpy as np

print(f'\n3️⃣  Testing WALLPAPER/COLORED image (should be REJECTED):')

# Create a colorful image similar to a wallpaper
wallpaper = Image.new('RGB', (400, 500), color='blue')
pixels = wallpaper.load()

# Add some colorful patterns (like a wallpaper would have)
for x in range(400):
    for y in range(500):
        # Create a gradient with colors
        r = int((x / 400) * 255)
        g = int((y / 500) * 255)
        b = int(((x + y) / 900) * 255)
        pixels[x, y] = (r, g, b)

# Save and test
test_wallpaper_path = '/tmp/test_wallpaper.jpg'
wallpaper.save(test_wallpaper_path)

with open(test_wallpaper_path, 'rb') as f:
    files = {'file': ('wallpaper.jpg', f, 'image/jpeg')}
    response = requests.post('http://127.0.0.1:8000/api/predict', files=files, timeout=60)

if response.status_code == 200:
    result = response.json()
    print(f'    ✗ INCORRECTLY ACCEPTED - Classified as {result["label"]}')
    print(f'      This should have been rejected!')
else:
    error_msg = response.json().get('detail', 'Unknown error')
    print(f'    ✓ CORRECTLY REJECTED')
    print(f'      Error: {error_msg}')

print(f'\n{"="*70}\n')
