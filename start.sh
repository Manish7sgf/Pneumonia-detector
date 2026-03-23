#!/usr/bin/env bash
# Quick start script for PneumoScan AI

echo "🚀 PneumoScan AI - Pneumonia Detection System"
echo "=============================================="
echo ""

# Activate Python environment
echo "▶ Activating Python 3.10 environment..."
source .\.venv310\Scripts\activate

# Run both backend and frontend
echo "▶ Starting backend server..."
cd backend
echo "Backend running on http://localhost:8000"
echo "API docs available at http://localhost:8000/docs"
start uvicorn app.main:app --reload --port 8000

# Open frontend development server in another terminal
echo "▶ Starting frontend development server..."
cd ../frontend
npm run dev

echo ""
echo "✓ System started successfully!"
echo "  Backend:  http://localhost:8000"
echo "  Frontend: http://localhost:5173"
echo "  API Docs: http://localhost:8000/docs"
