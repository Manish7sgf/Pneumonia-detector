#!/usr/bin/env python
"""Comprehensive test of model accuracy on full dataset samples."""
import pathlib
from PIL import Image
from app.model import PneumoniaModel

model = PneumoniaModel()
model.load()

print(f'\n{"="*70}')
print('COMPREHENSIVE MODEL VALIDATION')
print(f'{"="*70}\n')

# Test with 20 PNEUMONIA images
print('Testing 20 PNEUMONIA images:')
print('-' * 70)
pneumonia_imgs = list(pathlib.Path('../data/chest_xray/test/PNEUMONIA').glob('*.jpeg'))[:20]
pneumonia_correct = 0

for i, pimg in enumerate(pneumonia_imgs, 1):
    img = Image.open(pimg).convert('L')
    result = model.predict(img)
    is_correct = result['label'] == 'PNEUMONIA'
    pneumonia_correct += is_correct
    status = '✓' if is_correct else '✗'
    confidence = result['pneumonia_prob'] * 100
    print(f'{status} [{i:2d}] PNEU: {confidence:5.1f}% | {pimg.name[:45]}')

print(f'\nPneumonia Accuracy: {pneumonia_correct}/20 ({pneumonia_correct*5}%)')

# Test with 20 NORMAL images
print('\n\nTesting 20 NORMAL images:')
print('-' * 70)
normal_imgs = list(pathlib.Path('../data/chest_xray/test/NORMAL').glob('*.jpeg'))[:20]
normal_correct = 0

for i, nimg in enumerate(normal_imgs, 1):
    img = Image.open(nimg).convert('L')
    result = model.predict(img)
    is_correct = result['label'] == 'NORMAL'
    normal_correct += is_correct
    status = '✓' if is_correct else '✗'
    confidence = result['normal_prob'] * 100
    print(f'{status} [{i:2d}] NORM: {confidence:5.1f}% | {nimg.name[:45]}')

print(f'\nNormal Accuracy: {normal_correct}/20 ({normal_correct*5}%)')

total_correct = pneumonia_correct + normal_correct
total = 40
accuracy = (total_correct / total) * 100

print(f'\n{"="*70}')
print(f'OVERALL VALIDATION RESULTS')
print(f'{"="*70}')
print(f'Pneumonia Test Cases:  {pneumonia_correct}/20 correct ({pneumonia_correct*5}%)')
print(f'Normal Test Cases:     {normal_correct}/20 correct ({normal_correct*5}%)')
print(f'{"="*70}')
print(f'TOTAL ACCURACY:        {total_correct}/{total} correct ({accuracy:.1f}%)')
print(f'{"="*70}\n')
