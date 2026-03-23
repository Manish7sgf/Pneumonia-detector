#!/usr/bin/env python
"""Test actual model predictions from backend."""
import pathlib
from PIL import Image
from app.model import PneumoniaModel

model = PneumoniaModel()
model.load()

print(f'\n{"="*60}')
print('TESTING REAL MODEL PREDICTIONS')
print(f'{"="*60}\n')

# Test with PNEUMONIA images
print('📊 PNEUMONIA Dataset Tests:')
print('-' * 60)
pneumonia_imgs = list(pathlib.Path('../data/chest_xray/train/PNEUMONIA').glob('*.jpeg'))[:5]
pneumonia_correct = 0

for i, pimg in enumerate(pneumonia_imgs, 1):
    img = Image.open(pimg).convert('L')
    result = model.predict(img)
    is_correct = result['label'] == 'PNEUMONIA'
    pneumonia_correct += is_correct
    status = '✓ PASS' if is_correct else '✗ FAIL'
    print(f'{status} | {pimg.name[:35]:35} | PRED: {result["label"]:8} | PNEU: {result["pneumonia_prob"]:5.1%}')

print(f'\nPneumonia Accuracy: {pneumonia_correct}/5 correct')

# Test with NORMAL images
print('\n📊 NORMAL Dataset Tests:')
print('-' * 60)
normal_imgs = list(pathlib.Path('../data/chest_xray/train/NORMAL').glob('*.jpeg'))[:5]
normal_correct = 0

for i, nimg in enumerate(normal_imgs, 1):
    img = Image.open(nimg).convert('L')
    result = model.predict(img)
    is_correct = result['label'] == 'NORMAL'
    normal_correct += is_correct
    status = '✓ PASS' if is_correct else '✗ FAIL'
    print(f'{status} | {nimg.name[:35]:35} | PRED: {result["label"]:8} | NORM: {result["normal_prob"]:5.1%}')

print(f'\nNormal Accuracy: {normal_correct}/5 correct')

total_correct = pneumonia_correct + normal_correct
print(f'\n{"="*60}')
print(f'OVERALL ACCURACY: {total_correct}/10 correct ({total_correct*10}%)')
print(f'{"="*60}\n')
