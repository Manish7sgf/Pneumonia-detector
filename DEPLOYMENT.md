# 🏥 PneumoScan AI - Deployment & Testing Guide

Complete documentation for the pneumonia detection system with trained ResNet50 model.

## 📋 Overview

### What's Been Completed

1. ✅ **Model Training** (88.94% test accuracy)
   - Trained ResNet50 using GPU acceleration (DirectML)
   - Located: `./backend/models/pneumonia_resnet50_final.h5`

2. ✅ **Backend API Deployment**
   - FastAPI REST API with pneumonia prediction endpoint
   - Grad-CAM explainability heatmaps
   - Rate limiting & error handling

3. ✅ **Frontend Improvements**
   - Medical-themed UI enhancements
   - Professional SVG icons for chest anatomy
   - Real-time prediction results with heatmap visualization
   - Confidence score badges with clinical warnings

4. ✅ **Batch Inference Script**
   - Process multiple X-rays in bulk
   - Generate JSON reports with metrics

5. ✅ **Model Verification**
   - Tested on 234 normal and 390 pneumonia chest X-rays
   - **Sensitivity: 93.08%** (correctly identifies pneumonia)
   - **Specificity: 84.19%** (correctly identifies normal)
   - **Overall Accuracy: 89.74%**

---

## 🚀 Quick Start

### Prerequisites
- Python 3.10 (installed in `.\.venv310\`)
- Node.js 16+ (for frontend)
- TensorFlow 2.10.0 (already installed in venv)

### Start the Application

**Option 1: Using PowerShell**

```powershell
# Terminal 1: Start Backend
cd backend
..\\.venv310\Scripts\python.exe -m uvicorn app.main:app --reload --port 8000

# Terminal 2: Start Frontend
cd frontend
npm run dev
```

**Option 2: Using start.sh (Git Bash)**

```bash
chmod +x start.sh
./start.sh
```

### Access the Application

- **Frontend Dashboard**: http://localhost:5173
- **API Documentation**: http://localhost:8000/docs
- **API Health Check**: http://localhost:8000/

---

## 📊 Testing & Verification

### 1. Verify Backend API

```powershell
.\.venv310\Scripts\python.exe test_api.py
```

**Expected Output:**
```
[1/4] Testing health endpoint... ✓
[2/4] Fetching model info... ✓
[3/4] Checking statistics... ✓
[4/4] Testing prediction endpoint... ✓
✓ All API endpoints working correctly!
```

### 2. Batch Inference on Test Dataset

Process all images in a directory and generate a detailed report:

```powershell
# Test on NORMAL x-rays
.\.venv310\Scripts\python.exe batch_inference.py --input ".\data\chest_xray\test\NORMAL" --output "results_normal.json"

# Test on PNEUMONIA x-rays
.\.venv310\Scripts\python.exe batch_inference.py --input ".\data\chest_xray\test\PNEUMONIA" --output "results_pneumonia.json"

# Recursive search for images
.\.venv310\Scripts\python.exe batch_inference.py --input ".\data" --recursive --output "full_results.json"
```

**Report Output (JSON):**
```json
{
  "summary": {
    "total_images": 234,
    "successful": 234,
    "failed": 0,
    "pneumonia_count": 37,
    "normal_count": 197,
    "avg_confidence": 0.8615,
    "pneumonia_percentage": 15.81
  },
  "predictions": [
    {
      "filename": "IM-0001-0001.jpeg",
      "label": "NORMAL",
      "confidence": 0.9234,
      "normal_prob": 0.9234,
      "pneumonia_prob": 0.0766
    }
  ]
}
```

### 3. View Model Verification Results

```powershell
.\.venv310\Scripts\python.exe verify_model.py
```

---

## 🎯 API Endpoints

### Health Check
```
GET /
```
**Response:** `{"status": "healthy", "service": "PneumoScan AI API"}`

### Predict
```
POST /api/predict
Content-Type: multipart/form-data

Body:
  file: <JPEG or PNG image, max 10MB>
```

**Response:**
```json
{
  "label": "PNEUMONIA",
  "confidence": 0.9578,
  "normal_prob": 0.0422,
  "pneumonia_prob": 0.9578,
  "heatmap_base64": "iVBORw0KGgoAAAANSUhEUgAAAAEAAAAB...",
  "processing_time_ms": 145.32
}
```

### Model Info
```
GET /api/model-info
```

**Response:**
```json
{
  "model_name": "PneumoNet ResNet50",
  "version": "1.0.0",
  "input_shape": [224, 224, 3],
  "classes": ["NORMAL", "PNEUMONIA"],
  "mock_mode": false
}
```

### Statistics
```
GET /api/stats
```

**Response:**
```json
{
  "total_predictions": 125,
  "pneumonia_count": 87,
  "normal_count": 38,
  "average_confidence": 0.9123
}
```

---

## 🎨 Frontend Features

### Dashboard Page
- **Image Upload**: Drag & drop or click to upload chest X-rays
- **Real-time Analysis**: GPU-accelerated inference
- **Results Display**:
  - Clinical diagnosis badge (NORMAL/PNEUMONIA)
  - Confidence percentage with clinical warning
  - Probability distribution bars
  - Grad-CAM heatmap with attention visualization

### Medical UI Enhancements
- Professional chest anatomy SVG icons
- Color-coded results (green for normal, red for pneumonia)
- Medical-themed color palette (navy, cyan, emerald green)
- Confidence badges with clinical recommendations

---

## 📈 Model Performance Metrics

### Test Set Results (Overall)
- **Test Accuracy**: 88.94%
- **Test AUC**: 0.9578

### Validation Results (Fine-tuning Phase)
- **Val AUC**: 0.9141 (best epoch)
- **Val Accuracy**: 87.5%

### Batch Test Results
| Metric | Value |
|--------|-------|
| Sensitivity (Recall) | 93.08% |
| Specificity | 84.19% |
| Overall Accuracy | 89.74% |
| Avg Confidence | 0.8883 |

**Interpretation:**
- ✅ Excellent at identifying pneumonia cases (93.08%)
- ✅ Good at identifying normal cases (84.19%)
- ✅ Reliable overall performance (89.74%)

---

## 🔧 Training Details

### Model Architecture
- **Base Model**: ResNet50 (pre-trained ImageNet)
- **Input Shape**: (224, 224, 3)
- **Output Classes**: 2 (NORMAL, PNEUMONIA)
- **Custom Head**: 512 units dense + 50% dropout

### Training Configuration
- **Framework**: TensorFlow 2.10
- **GPU**: NVIDIA RTX 4050 (DirectML)
- **Batch Size**: 32
- **Epochs**: 20 (Phase 1) + 10 (Fine-tuning)
- **Optimizer**: Adam (1e-4 → 1e-5)
- **Loss**: Categorical Crossentropy
- **Metrics**: Accuracy, AUC

### Data Augmentation
- Rotation: ±15°
- Zoom: ±10%
- Width/Height Shift: ±10%
- Horizontal Flip: Enabled
- Class Weights: Balanced (handles imbalance)

---

## 📁 Project Structure

```
pneumonia-detector/
├── backend/
│   ├── app/
│   │   ├── main.py              # FastAPI application
│   │   ├── model.py             # Model inference logic
│   │   ├── schemas.py           # Pydantic schemas
│   │   └── utils.py             # Image validation
│   ├── models/
│   │   └── pneumonia_resnet50_final.h5  # Trained model
│   ├── Dockerfile
│   └── requirements.txt
├── frontend/
│   ├── src/
│   │   ├── pages/Dashboard.jsx  # Main UI ✨ IMPROVED
│   │   ├── components/
│   │   ├── hooks/usePrediction.js
│   │   └── App.jsx
│   ├── Dockerfile
│   ├── package.json
│   └── vite.config.js
├── data/
│   └── chest_xray/
│       ├── train/
│       ├── val/
│       └── test/
├── train_model.py               # Model training script ✅ FIXED
├── batch_inference.py           # Batch prediction script ✨ NEW
├── verify_model.py              # Test verification ✨ NEW
├── test_api.py                  # API testing ✨ NEW
├── docker-compose.yml
└── README.md
```

---

## 🐳 Docker Deployment

### Build & Run with Docker Compose

```bash
# Build images
docker-compose build

# Start services (backend + frontend)
docker-compose up

# Production build
docker-compose -f docker-compose.prod.yml up
```

### Individual Service Deployment

**Backend:**
```bash
cd backend
docker build -t pneumonia-api:latest .
docker run -p 8000:8000 -e MODEL_PATH="/app/models/pneumonia_resnet50_final.h5" pneumonia-api:latest
```

**Frontend:**
```bash
cd frontend
docker build -t pneumonia-ui:latest .
docker run -p 3000:80 pneumonia-ui:latest
```

---

## ⚙️ Configuration

### Environment Variables

Create `.env` file in backend directory:

```env
ENV=development
ALLOWED_ORIGINS=http://localhost:3000,http://localhost:5173
MODEL_PATH=./models/pneumonia_resnet50_final.h5
LOG_LEVEL=INFO
```

### Model Path Resolution

The backend automatically resolves model paths:
1. Checks `MODEL_PATH` environment variable
2. Falls back to `./models/pneumonia_resnet50_final.h5`
3. Gracefully switches to mock mode if model not found

---

## 🐛 Troubleshooting

### Model Not Found

If you see "Model file not found" warning:

1. Ensure trained model exists:
   ```powershell
   Test-Path ".\backend\models\pneumonia_resnet50_final.h5"
   ```

2. Re-train if needed:
   ```powershell
   .\.venv310\Scripts\python.exe train_model.py
   ```

### API Connection Error

```powershell
# Check if backend is running
curl http://localhost:8000/

# Check port availability
netstat -ano | findstr :8000
```

### GPU Not Detected

```powershell
# Verify DirectML GPU availability
.\.venv310\Scripts\python.exe -c "import tensorflow as tf; print(tf.config.list_physical_devices('GPU'))"
```

### Frontend Not Connecting to API

1. Verify backend is running on `http://localhost:8000`
2. Check CORS configuration in `backend/app/main.py`
3. Clear browser cache/cookies

---

## 📚 Documentation Links

- [FastAPI Docs](http://localhost:8000/docs) - Interactive API explorer
- [TensorFlow Documentation](https://www.tensorflow.org/)
- [Grad-CAM Paper](https://arxiv.org/abs/1610.02055)
- [ResNet Paper](https://arxiv.org/abs/1512.03385)

---

## 🎓 Clinical Notes

⚠️ **IMPORTANT DISCLAIMER**

This AI system is a proof-of-concept for educational purposes. It should **NOT** be used for clinical diagnosis without:

1. Validation by certified radiologists
2. Regulatory approval (FDA, CE mark, etc.)
3. Integration with qualified medical professionals
4. Proper data privacy/HIPAA compliance
5. Extensive clinical trials

---

## 📝 Next Steps

1. **Deploy to Production**:
   - Use Docker/Kubernetes for scaling
   - Set up CORS properly for production domain
   - Implement authentication/API keys

2. **Model Improvements**:
   - Collect more diverse training data
   - Try ensemble methods (combine multiple models)
   - Implement active learning for hard cases

3. **Clinical Integration**:
   - Connect to PACS systems
   - Implement DICOM support
   - Add multi-image temporal analysis

4. **Monitoring**:
   - Set up logging and metrics collection
   - Model performance tracking over time
   - User feedback collection

---

## 📞 Support

For issues or questions:
1. Check this documentation
2. Review API documentation: http://localhost:8000/docs
3. Check logs for errors
4. Verify all dependencies are installed

---

**Last Updated**: March 21, 2026
**Model Version**: 1.0.0 (ResNet50, 88.94% accuracy)
