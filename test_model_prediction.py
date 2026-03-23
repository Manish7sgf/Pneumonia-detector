#!/usr/bin/env python
"""Quick test to verify model predictions on pneumonia images."""
import pathlib
from PIL import Image
import sys
sys.path.insert(0, 'backend')
from app.model import PneumoniaModel

model = PneumoniaModel()
model.load()

# Test with a PNEUMONIA image from dataset
pneumonia_img = next(pathlib.Path('data/chest_xray/train/PNEUMONIA').glob('*.jpeg'))
print(f'\n=== Testing PNEUMONIA image ===')
print(f'File: {pneumonia_img.name}')

img = Image.open(pneumonia_img).convert('L')
result = model.predict(img)
print(f'Predicted: {result["label"]} (confidence: {result["confidence"]:.2%})')
print(f'Normal: {result["normal_prob"]:.2%}')
print(f'Pneumonia: {result["pneumonia_prob"]:.2%}')

# Test with a NORMAL image from dataset
normal_img = next(pathlib.Path('data/chest_xray/train/NORMAL').glob('*.jpeg'))
print(f'\n=== Testing NORMAL image ===')
print(f'File: {normal_img.name}')

img2 = Image.open(normal_img).convert('L')
result2 = model.predict(img2)
print(f'Predicted: {result2["label"]} (confidence: {result2["confidence"]:.2%})')
print(f'Normal: {result2["normal_prob"]:.2%}')
print(f'Pneumonia: {result2["pneumonia_prob"]:.2%}')

# Test 5 more pneumonia images
print(f'\n=== Testing 5 more PNEUMONIA images ===')
pneumonia_imgs = list(pathlib.Path('data/chest_xray/train/PNEUMONIA').glob('*.jpeg'))[:5]
correct = 0
for pimg in pneumonia_imgs:
    img_test = Image.open(pimg).convert('L')
    res = model.predict(img_test)
    is_correct = res['label'] == 'PNEUMONIA'
    correct += is_correct
    status = '✓' if is_correct else '✗'
    print(f'{status} {pimg.name}: {res["label"]} ({res["pneumonia_prob"]:.1%})')

print(f'\nAccuracy: {correct}/5 correct')
