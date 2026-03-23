#!/usr/bin/env python
"""Comprehensive model validation and performance metrics."""
import requests
import pathlib
import json
import time
import numpy as np
import os
from collections import defaultdict

print(f'\n{"="*80}')
print('COMPREHENSIVE PNEUMONIA DETECTION MODEL VALIDATION')
print(f'{"="*80}\n')

# Test with 50 pneumonia and 50 normal images
pneumonia_imgs = sorted(pathlib.Path('data/chest_xray/test/PNEUMONIA').glob('*.jpeg'))[:50]
normal_imgs = sorted(pathlib.Path('data/chest_xray/test/NORMAL').glob('*.jpeg'))[:50]

# Metrics
pneumonia_stats = defaultdict(list)
normal_stats = defaultdict(list)
pneumonia_correct = 0
normal_correct = 0
misclassified = []

# Add delays to respect rate limiting (10 requests per 60 seconds = 1 req per 6 seconds)
REQUEST_DELAY = float(os.getenv('VALIDATION_REQUEST_DELAY', '1.0'))

print('📊 TESTING 50 PNEUMONIA IMAGES')
print('-' * 80)

for i, pimg in enumerate(pneumonia_imgs, 1):
    time.sleep(REQUEST_DELAY)  # Rate limit friendly
    
    with open(pimg, 'rb') as f:
        files = {'file': (pimg.name, f, 'application/octet-stream')}
        response = requests.post('http://127.0.0.1:8000/api/predict', files=files, timeout=60)
    
    if response.status_code != 200:
        print(f'✗ [{i:2d}] ERROR: {response.status_code}')
        continue
    
    result = response.json()
    is_correct = result['label'] == 'PNEUMONIA'
    pneumonia_correct += is_correct
    
    pneumonia_stats['confidence'].append(result['confidence'])
    pneumonia_stats['pneumonia_prob'].append(result['pneumonia_prob'])
    pneumonia_stats['normal_prob'].append(result['normal_prob'])
    
    if not is_correct:
        misclassified.append({
            'file': pimg.name,
            'actual': 'PNEUMONIA',
            'predicted': result['label'],
            'confidence': result['confidence'],
            'pneumonia_prob': result['pneumonia_prob']
        })
    
    # Print every 10th result
    if i % 10 == 0:
        status = '✓' if is_correct else '✗'
        print(f'{status} [{i:2d}] Pneumonia Prob: {result["pneumonia_prob"]:5.1%} → {result["label"]}')

print(f'\nPneumonia Test Accuracy: {pneumonia_correct}/50 ({pneumonia_correct*2}%)')

print('\n📊 TESTING 50 NORMAL IMAGES')
print('-' * 80)

for i, nimg in enumerate(normal_imgs, 1):
    time.sleep(REQUEST_DELAY)  # Rate limit friendly
    
    with open(nimg, 'rb') as f:
        files = {'file': (nimg.name, f, 'application/octet-stream')}
        response = requests.post('http://127.0.0.1:8000/api/predict', files=files, timeout=60)
    
    if response.status_code != 200:
        print(f'✗ [{i:2d}] ERROR: {response.status_code}')
        continue
    
    result = response.json()
    is_correct = result['label'] == 'NORMAL'
    normal_correct += is_correct
    
    normal_stats['confidence'].append(result['confidence'])
    normal_stats['pneumonia_prob'].append(result['pneumonia_prob'])
    normal_stats['normal_prob'].append(result['normal_prob'])
    
    if not is_correct:
        misclassified.append({
            'file': nimg.name,
            'actual': 'NORMAL',
            'predicted': result['label'],
            'confidence': result['confidence'],
            'normal_prob': result['normal_prob']
        })
    
    # Print every 10th result
    if i % 10 == 0:
        status = '✓' if is_correct else '✗'
        print(f'{status} [{i:2d}] Normal Prob: {result["normal_prob"]:5.1%} → {result["label"]}')

print(f'\nNormal Test Accuracy: {normal_correct}/50 ({normal_correct*2}%)')

# Calculate detailed metrics
true_positives = pneumonia_correct  # Pneumonia cases correctly identified
false_negatives = 50 - pneumonia_correct  # Pneumonia missed
true_negatives = normal_correct  # Normal cases correctly identified
false_positives = 50 - normal_correct  # Normal misclassified as pneumonia

sensitivity = true_positives / (true_positives + false_negatives) if (true_positives + false_negatives) > 0 else 0
specificity = true_negatives / (true_negatives + false_positives) if (true_negatives + false_positives) > 0 else 0
accuracy = (true_positives + true_negatives) / 100

print(f'\n{"="*80}')
print('DETAILED PERFORMANCE METRICS')
print(f'{"="*80}')
print(f'\nConfusion Matrix:')
print(f'  True Positives (Pneumonia correctly detected): {true_positives}')
print(f'  False Negatives (Pneumonia missed): {false_negatives}')
print(f'  True Negatives (Normal correctly identified): {true_negatives}')
print(f'  False Positives (Normal misclassified as pneumonia): {false_positives}')

print(f'\nKey Metrics:')
print(f'  Sensitivity (Recall): {sensitivity:.1%}  - Ability to detect pneumonia')
print(f'  Specificity: {specificity:.1%}  - Ability to identify normal cases')
print(f'  Overall Accuracy: {accuracy:.1%}')

print(f'\nConfidence Statistics:')
if pneumonia_stats['confidence']:
    pneu_conf_mean = np.mean(pneumonia_stats['confidence'])
    pneu_conf_std = np.std(pneumonia_stats['confidence'])
    print(f'  Pneumonia predictions: {pneu_conf_mean:.1%} ± {pneu_conf_std:.1%}')

if normal_stats['confidence']:
    norm_conf_mean = np.mean(normal_stats['confidence'])
    norm_conf_std = np.std(normal_stats['confidence'])
    print(f'  Normal predictions: {norm_conf_mean:.1%} ± {norm_conf_std:.1%}')

if misclassified:
    print(f'\n⚠️  MISCLASSIFIED CASES ({len(misclassified)} total):')
    print('-' * 80)
    for case in misclassified:
        print(f'  {case["file"][:50]:50} | Actual: {case["actual"]:10} | Pred: {case["predicted"]:10} | Conf: {case["confidence"]:5.1%}')
else:
    print(f'\n✅ PERFECT! No misclassified cases!')

print(f'\n{"="*80}')
print('RECOMMENDATION:')
if accuracy >= 0.95:
    print('✅ Model is EXCELLENT - Ready for production')
elif accuracy >= 0.90:
    print('✅ Model is GOOD - Production ready with monitoring')
elif accuracy >= 0.85:
    print('⚠️  Model is FAIR - Monitor performance in production')
else:
    print('❌ Model needs improvement')
print(f'{"="*80}\n')
