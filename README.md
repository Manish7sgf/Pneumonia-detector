```
 ____                                 ____                      _    ___ 
|  _ \ _ __   ___ _   _ _ __ ___   / ___|  ___ __ _ _ __     / \  |_ _|
| |_) | '_ \ / _ \ | | | '_ ` _ \ | |  _ / __|/ _` | '_ \  / _ \  | | 
|  __/| | | |  __/ |_| | | | | | || |_| |\__ \ (_| | | | |/ ___ \ | | 
|_|   |_| |_|\___|\__,_|_| |_| |_| \____||___/\__,_|_| |_/_/   \_\___|
```

# PneumoScan AI — Pneumonia Detection System

![Python 3.11](https://img.shields.io/badge/Python-3.11-blue?logo=python)
![React 18](https://img.shields.io/badge/React-18-61DAFB?logo=react)
![FastAPI](https://img.shields.io/badge/FastAPI-0.104-009688?logo=fastapi)
![Docker](https://img.shields.io/badge/Docker-Compose-2496ED?logo=docker)
![AWS](https://img.shields.io/badge/AWS-EC2-FF9900?logo=amazonaws)
![TensorFlow](https://img.shields.io/badge/TensorFlow-2.13-FF6F00?logo=tensorflow)

AI-powered chest X-ray analysis for pneumonia detection. Upload a chest X-ray image and get an instant classification with Grad-CAM heatmap visualization showing regions of interest.

> **⚠️ Disclaimer:** This tool is for educational purposes only. Not for clinical use. Always consult a qualified radiologist.

---

## Quick Start

```bash
# Clone the repository
git clone https://github.com/your-username/pneumonia-detector.git
cd pneumonia-detector

# Start with Docker
docker-compose up --build

# Open in browser
# → http://localhost:3000
```

The app works out of the box in **mock mode** (random predictions). Place your trained `.h5` model in `backend/models/` for real predictions.

---

## Architecture

```
┌─────────────────┐     HTTP/REST     ┌──────────────────┐
│                 │  ──────────────►  │                  │
│    React SPA    │    /api/predict    │   FastAPI + TF   │
│   (Vite/Nginx)  │  ◄──────────────  │   (Uvicorn)      │
│    Port 3000    │    JSON response   │    Port 8000     │
│                 │                    │                  │
└─────────────────┘                    └────────┬─────────┘
                                                │
                                       ┌────────▼─────────┐
                                       │  ResNet50 Model   │
                                       │  (.h5 file)       │
                                       │  + Grad-CAM       │
                                       └──────────────────┘
```

---

## Features

- **Real-time Analysis** — Upload chest X-rays for instant pneumonia classification
- **Grad-CAM Heatmaps** — Visual explanation of model attention regions  
- **Mock Mode** — Runs without a model file for development/demo
- **Scan History** — Local storage with up to 50 past predictions
- **Live Statistics** — Server-side prediction stats, auto-refreshing
- **Rate Limiting** — 10 requests/minute per IP
- **Docker Ready** — One-command deployment with Docker Compose
- **AWS Deployment** — Automated EC2 deployment script included

---

## API Endpoints

| Method | Endpoint | Description | Request | Response |
|--------|----------|-------------|---------|----------|
| `GET` | `/` | Health check | — | `{ status, service, version }` |
| `POST` | `/api/predict` | Analyze X-ray | `multipart/form-data` (file) | `{ label, confidence, normal_prob, pneumonia_prob, heatmap_base64, processing_time_ms }` |
| `GET` | `/api/stats` | Prediction stats | — | `{ total_predictions, pneumonia_count, normal_count, average_confidence }` |
| `GET` | `/api/model-info` | Model information | — | `{ model_name, version, input_shape, classes, mock_mode }` |

---

## Project Structure

```
pneumonia-detector/
├── backend/
│   ├── app/
│   │   ├── main.py          # FastAPI app, routes, middleware
│   │   ├── model.py         # PneumoniaModel, Grad-CAM, mock mode
│   │   ├── schemas.py       # Pydantic request/response models
│   │   └── utils.py         # Image validation, base64 utilities
│   ├── models/              # Place .h5 model file here
│   ├── requirements.txt
│   └── Dockerfile
├── frontend/
│   ├── src/
│   │   ├── components/      # Navbar, StatsBar, Footer
│   │   ├── pages/           # Dashboard, History
│   │   ├── hooks/           # usePrediction custom hook
│   │   └── styles/          # globals.css with design tokens
│   ├── nginx.conf           # Production nginx config
│   ├── Dockerfile           # Multi-stage (dev + prod)
│   └── package.json
├── aws/                     # AWS deployment scripts
├── .github/workflows/       # CI/CD pipeline
├── docker-compose.yml       # Development
└── docker-compose.prod.yml  # Production
```

---

## Adding Your Trained Model

1. Train a ResNet50 model on a pneumonia chest X-ray dataset (e.g., [Kaggle Chest X-Ray](https://www.kaggle.com/paultimothymooney/chest-xray-pneumonia))
2. Save the model as `pneumonia_resnet50_final.h5`
3. Place it in `backend/models/`
4. Restart the backend — it will auto-detect and load the model

**Expected model input:** 224×224 RGB image, normalized to [0, 1]  
**Expected output:** 2 classes — `[NORMAL, PNEUMONIA]`

### Advanced Training (Recommended)

The training script now supports:

- stronger augmentation to improve generalization
- threshold tuning to reduce false positives while preserving sensitivity
- optional cross-validation
- optional external dataset merging for more diverse X-ray data

Run from repository root:

```bash
python train_model.py --cross-val-folds 5 --cv-epochs 5 --target-sensitivity 0.95
```

Add external datasets (comma-separated):

```bash
# Linux/macOS
EXTRA_DATASET_DIRS="/path/source1,/path/source2" python train_model.py --cross-val-folds 5

# Windows PowerShell
$env:EXTRA_DATASET_DIRS="E:/datasets/source1,E:/datasets/source2"
python train_model.py --cross-val-folds 5
```

Supported external dataset layouts:

1. split layout: `<root>/train|val|test/NORMAL|PNEUMONIA`
2. unsplit layout: `<root>/NORMAL|PNEUMONIA` (auto-split 80/10/10)

After training, the script saves:

- model: `backend/models/pneumonia_resnet50_final.h5`
- tuned threshold: `backend/models/decision_threshold.json`

The backend loads this threshold automatically to reduce false positives at inference time.

---

## Tech Stack

| Layer | Technology | Purpose |
|-------|-----------|---------|
| Frontend | React 18 + Vite | SPA with hot reload |
| Styling | TailwindCSS | Utility-first CSS |
| API | FastAPI + Uvicorn | Async Python API |
| ML | TensorFlow 2.13 | Model inference + Grad-CAM |
| Containerization | Docker + Compose | Dev & prod environments |
| Reverse Proxy | Nginx | Static serving + API proxy |
| CI/CD | GitHub Actions | Auto-deploy on push |
| Cloud | AWS EC2 (Free Tier) | Production hosting |

---

## Deployment

See the [AWS Deployment Guide](./aws/README.md) for deploying to EC2 using the automated script.

```bash
chmod +x aws/deploy.sh
./aws/deploy.sh
```

---

## Development

### Backend only
```bash
cd backend
pip install -r requirements.txt
uvicorn app.main:app --reload --port 8000
```

### Frontend only
```bash
cd frontend
npm install
npm run dev
```

---

## License

This project is for educational purposes. See [LICENSE](./LICENSE) for details.
