#!/usr/bin/env python
"""Check if model loads correctly from backend directory."""
import os
import sys
from app.model import PneumoniaModel

print(f'Current working directory: {os.getcwd()}')
print(f'MODEL_PATH env var: {os.getenv("MODEL_PATH", "(not set)")}')

model = PneumoniaModel()
print(f'Model path configured: {model.model_path}')
print(f'Model path exists: {os.path.exists(model.model_path)}')

model.load()
print(f'Model mock mode: {model.mock_mode}')
print(f'Model loaded successfully!' if not model.mock_mode else 'Model failed to load')
