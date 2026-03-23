#!/usr/bin/env python
"""Test the API with both pneumonia and normal images."""
import requests
import pathlib
import json

print(f'\n{"="*70}')
print('TESTING REAL MODEL WITH PNEUMONIA & NORMAL IMAGES')
print(f'{"="*70}\n')

# Test with PNEUMONIA image
pneumonia_img = next(pathlib.Path('data/chest_xray/test/PNEUMONIA').glob('*.jpeg'))
print(f'1️⃣  Testing PNEUMONIA image: {pneumonia_img.name}')

with open(pneumonia_img, 'rb') as f:
    files = {'file': (pneumonia_img.name, f, 'application/octet-stream')}
    response = requests.post('http://127.0.0.1:8000/api/predict', files=files, timeout=60)

result_pneumonia = response.json()
print(f'   Prediction: {result_pneumonia["label"]}')
print(f'   Confidence: {result_pneumonia["confidence"]:.2%}')
print(f'   Pneumonia Prob: {result_pneumonia["pneumonia_prob"]:.2%}')
print(f'   ✓ CORRECT!' if result_pneumonia["label"] == "PNEUMONIA" else '   ✗ WRONG!')

# Test with NORMAL image
normal_img = next(pathlib.Path('data/chest_xray/test/NORMAL').glob('*.jpeg'))
print(f'\n2️⃣  Testing NORMAL image: {normal_img.name}')

with open(normal_img, 'rb') as f:
    files = {'file': (normal_img.name, f, 'application/octet-stream')}
    response = requests.post('http://127.0.0.1:8000/api/predict', files=files, timeout=60)

result_normal = response.json()
print(f'   Prediction: {result_normal["label"]}')
print(f'   Confidence: {result_normal["confidence"]:.2%}')
print(f'   Normal Prob: {result_normal["normal_prob"]:.2%}')
print(f'   ✓ CORRECT!' if result_normal["label"] == "NORMAL" else '   ✗ WRONG!')

# Summary
print(f'\n{"="*70}')
pneumonia_correct = result_pneumonia["label"] == "PNEUMONIA"
normal_correct = result_normal["label"] == "NORMAL"

if pneumonia_correct and normal_correct:
    print('✅ BOTH PREDICTIONS CORRECT - REAL MODEL IS WORKING!')
else:
    print('⚠️  Some predictions incorrect')
print(f'{"="*70}\n')
