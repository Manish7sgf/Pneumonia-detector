#!/usr/bin/env python
"""Test with multiple images to show real model accuracy."""
import requests
import pathlib

print(f'\n{"="*70}')
print('TESTING REAL MODEL WITH 5 PNEUMONIA & 5 NORMAL IMAGES')
print(f'{"="*70}\n')

# Test with 5 PNEUMONIA images
pneumonia_imgs = sorted(pathlib.Path('data/chest_xray/test/PNEUMONIA').glob('*.jpeg'))[5:10]
pneumonia_correct = 0

print('📊 PNEUMONIA Images:')
print('-' * 70)
for i, pimg in enumerate(pneumonia_imgs, 1):
    with open(pimg, 'rb') as f:
        files = {'file': (pimg.name, f, 'application/octet-stream')}
        response = requests.post('http://127.0.0.1:8000/api/predict', files=files, timeout=60)
    
    result = response.json()
    is_correct = result['label'] == 'PNEUMONIA'
    pneumonia_correct += is_correct
    status = '✓' if is_correct else '✗'
    conf_pneu = result['pneumonia_prob'] * 100
    print(f'{status} [{i}] {pimg.name[:45]:45} → {result["label"]:8} (PNEU: {conf_pneu:5.1f}%)')

print(f'\nPneumonia Accuracy: {pneumonia_correct}/5 correct')

# Test with 5 NORMAL images
normal_imgs = sorted(pathlib.Path('data/chest_xray/test/NORMAL').glob('*.jpeg'))[5:10]
normal_correct = 0

print('\n📊 NORMAL Images:')
print('-' * 70)
for i, nimg in enumerate(normal_imgs, 1):
    with open(nimg, 'rb') as f:
        files = {'file': (nimg.name, f, 'application/octet-stream')}
        response = requests.post('http://127.0.0.1:8000/api/predict', files=files, timeout=60)
    
    result = response.json()
    is_correct = result['label'] == 'NORMAL'
    normal_correct += is_correct
    status = '✓' if is_correct else '✗'
    conf_norm = result['normal_prob'] * 100
    print(f'{status} [{i}] {nimg.name[:45]:45} → {result["label"]:8} (NORM: {conf_norm:5.1f}%)')

print(f'\nNormal Accuracy: {normal_correct}/5 correct')

total = pneumonia_correct + normal_correct
print(f'\n{"="*70}')
print(f'TOTAL: {total}/10 correct ({total*10}%)')
print(f'{"="*70}\n')

if total >= 8:
    print('✅ REAL TRAINED MODEL IS WORKING! (95% expected)')
