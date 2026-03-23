import { useState, useCallback } from 'react';
import axios from 'axios';

const MAX_HISTORY = 50;
const HISTORY_KEY = 'pneumoscan_history';
const HISTORY_UPDATED_EVENT = 'pneumoscan:history-updated';

function getHistory() {
  try {
    const raw = localStorage.getItem(HISTORY_KEY);
    return raw ? JSON.parse(raw) : [];
  } catch {
    return [];
  }
}

function saveHistory(history) {
  const nextHistory = history.slice(0, MAX_HISTORY);
  localStorage.setItem(HISTORY_KEY, JSON.stringify(nextHistory));
  // Notify same-tab listeners; storage events do not fire in the same document.
  window.dispatchEvent(new CustomEvent(HISTORY_UPDATED_EVENT, { detail: nextHistory }));
}

function sleep(ms) {
  return new Promise((resolve) => setTimeout(resolve, ms));
}

export default function usePrediction() {
  const [file, setFile] = useState(null);
  const [prediction, setPrediction] = useState(null);
  const [loading, setLoading] = useState(false);
  const [error, setError] = useState(null);

  const predict = useCallback(async (selectedFile) => {
    if (!selectedFile) {
      setError('No file selected. Please choose an X-ray image.');
      return;
    }

    setLoading(true);
    setError(null);
    setPrediction(null);

    const formData = new FormData();
    formData.append('file', selectedFile);

    try {
      let response;
      try {
        response = await axios.post('/api/predict', formData, {
          headers: { 'Content-Type': 'multipart/form-data' },
          timeout: 30000,
        });
      } catch (firstErr) {
        // Handle short backend restarts/reloads by retrying once.
        if (!firstErr.response) {
          await sleep(800);
          response = await axios.post('/api/predict', formData, {
            headers: { 'Content-Type': 'multipart/form-data' },
            timeout: 30000,
          });
        } else {
          throw firstErr;
        }
      }

      const result = {
        ...response.data,
        filename: selectedFile.name,
        fileSize: selectedFile.size,
        timestamp: new Date().toISOString(),
      };

      setPrediction(result);

      // Save to localStorage history
      const history = getHistory();
      history.unshift(result);
      saveHistory(history);

      return result;
    } catch (err) {
      let errorMessage = 'An unexpected error occurred. Please try again.';

      if (err.response) {
        if (err.response.status === 429) {
          errorMessage = 'Rate limit exceeded. Please wait a moment and try again.';
        } else if (err.response.data?.detail) {
          errorMessage = err.response.data.detail;
        }
      } else if (err.code === 'ECONNABORTED') {
        errorMessage = 'Request timed out. Please check your connection and try again.';
      } else if (!err.response) {
        errorMessage = 'Unable to connect to the server. Please ensure the backend is running.';
      }

      setPrediction(null);
      setError(errorMessage);
      return null;
    } finally {
      setLoading(false);
    }
  }, []);

  const clearPrediction = useCallback(() => {
    setPrediction(null);
    setError(null);
    setFile(null);
  }, []);

  return {
    predict,
    prediction,
    loading,
    error,
    file,
    setFile,
    clearPrediction,
  };
}
