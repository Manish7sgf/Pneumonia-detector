import { useState, useRef, useEffect, useCallback } from 'react';
import usePrediction from '../hooks/usePrediction';
import StatsBar from '../components/StatsBar';
import {
  ChestXRayIcon,
  AlertIcon,
  ChecklistIcon,
  RotateIcon,
  FileIcon,
  InfoIcon,
  AnalyzeIcon,
  CloseIcon,
  RetryIcon,
} from '../components/Icons';

export default function Dashboard() {
  const { predict, prediction, loading, error, file, setFile, clearPrediction } =
    usePrediction();
  const fileInputRef = useRef(null);
  const [preview, setPreview] = useState(null);
  const [dragOver, setDragOver] = useState(false);

  // Keyboard shortcut: 'U' to focus file input
  useEffect(() => {
    const handleKey = (e) => {
      if (
        e.key === 'u' &&
        !e.ctrlKey &&
        !e.metaKey &&
        !e.altKey &&
        document.activeElement?.tagName !== 'INPUT' &&
        document.activeElement?.tagName !== 'TEXTAREA'
      ) {
        fileInputRef.current?.click();
      }
    };
    window.addEventListener('keydown', handleKey);
    return () => window.removeEventListener('keydown', handleKey);
  }, []);

  const handleFileChange = useCallback(
    (selectedFile) => {
      if (!selectedFile) return;
      setFile(selectedFile);
      const reader = new FileReader();
      reader.onloadend = () => setPreview(reader.result);
      reader.readAsDataURL(selectedFile);
    },
    [setFile]
  );

  const handleDrop = useCallback(
    (e) => {
      e.preventDefault();
      setDragOver(false);
      const droppedFile = e.dataTransfer.files?.[0];
      if (droppedFile) handleFileChange(droppedFile);
    },
    [handleFileChange]
  );

  const handleAnalyze = () => {
    if (file) predict(file);
  };

  const isPneumonia = prediction?.label === 'PNEUMONIA';
  const diagnosisColor = isPneumonia ? 'var(--red)' : 'var(--green)';
  const diagnosisBg = isPneumonia ? 'rgba(255, 59, 59, 0.08)' : 'rgba(0, 196, 140, 0.08)';
  const diagnosisBorder = isPneumonia ? 'var(--red)' : 'var(--green)';

  const formatSize = (bytes) => {
    if (bytes < 1024) return `${bytes} B`;
    if (bytes < 1024 * 1024) return `${(bytes / 1024).toFixed(1)} KB`;
    return `${(bytes / (1024 * 1024)).toFixed(1)} MB`;
  };

  return (
    <div className="flex flex-col w-full">
      <StatsBar />

      <div className="flex-1 px-6 py-6">
        <div className="grid grid-cols-1 lg:grid-cols-5 gap-6 max-w-7xl mx-auto">
          {/* LEFT COLUMN — Upload */}
          <div className="lg:col-span-2 flex flex-col gap-4">
            {/* Upload zone */}
            <div
              className={`upload-zone rounded-lg p-6 flex flex-col items-center justify-center text-center cursor-pointer min-h-[220px] ${
                dragOver ? 'drag-over' : ''
              }`}
              role="button"
              tabIndex={0}
              aria-label="Upload chest X-ray image"
              onClick={() => fileInputRef.current?.click()}
              onKeyDown={(e) => {
                if (e.key === 'Enter' || e.key === ' ') {
                  e.preventDefault();
                  fileInputRef.current?.click();
                }
              }}
              onDragOver={(e) => {
                e.preventDefault();
                setDragOver(true);
              }}
              onDragLeave={() => setDragOver(false)}
              onDrop={handleDrop}
            >
              <input
                ref={fileInputRef}
                type="file"
                accept="image/jpeg,image/png"
                className="hidden"
                onChange={(e) => handleFileChange(e.target.files?.[0])}
              />

              {preview ? (
                <img
                  src={preview}
                  alt="Uploaded chest X-ray preview"
                  className="max-h-[280px] w-full object-contain rounded"
                />
              ) : (
                <>
                  <div className="mb-4">
                    <ChestXRayIcon size={56} color="var(--cyan)" />
                  </div>
                  <p className="text-sm text-gray-300 font-sans font-semibold">
                    Click or drag &amp; drop a chest X-ray
                  </p>
                  <p className="text-xs text-gray-400 font-sans mt-2">
                    JPEG or PNG, max 10MB
                  </p>
                  <p className="text-xs text-gray-500 font-mono mt-3">
                    Press <kbd className="px-2 py-0.5 rounded text-xs font-semibold" style={{ backgroundColor: 'var(--navy)', border: '1px solid rgba(0,212,255,0.2)', color: 'var(--cyan)' }}>U</kbd> to upload
                  </p>
                </>
              )}
            </div>

            {/* Analyze button */}
            <button
              onClick={handleAnalyze}
              disabled={!file || loading}
              className="w-full py-3 px-4 rounded-lg font-sans font-bold text-sm transition-all duration-200 disabled:opacity-40 disabled:cursor-not-allowed flex items-center justify-center gap-2 shadow-lg hover:shadow-xl"
              style={{
                background: 'linear-gradient(135deg, var(--cyan) 0%, #00A8CC 100%)',
                color: 'var(--navy)',
              }}
            >
              {loading ? (
                <>
                  <span className="spinner" />
                  <span>Analyzing...</span>
                </>
              ) : (
                <>
                  <AnalyzeIcon size={18} color="currentColor" />
                  <span>Analyze X-Ray</span>
                </>
              )}
            </button>

            {file && (
              <button
                onClick={() => {
                  clearPrediction();
                  setPreview(null);
                }}
                className="w-full py-2.5 rounded-lg font-sans font-medium text-sm transition-all duration-200 flex items-center justify-center gap-2"
                style={{
                  backgroundColor: 'transparent',
                  color: '#9CA3AF',
                  border: '1px solid rgba(0,212,255,0.2)',
                }}
              >
                <CloseIcon size={16} color="currentColor" />
                Clear Selection
              </button>
            )}

            {/* File info */}
            {file && (
              <div
                className="rounded px-4 py-3 flex flex-col gap-1"
                style={{
                  backgroundColor: 'var(--navy-light)',
                  border: '1px solid var(--border)',
                }}
              >
                <div className="flex justify-between text-xs text-gray-400 font-sans">
                  <span>Filename</span>
                  <span className="font-mono text-white truncate ml-2 max-w-[200px]">
                    {file.name}
                  </span>
                </div>
                <div className="flex justify-between text-xs text-gray-400 font-sans">
                  <span>Size</span>
                  <span className="font-mono text-white">{formatSize(file.size)}</span>
                </div>
                <div className="flex justify-between text-xs text-gray-400 font-sans">
                  <span>Upload time</span>
                  <span className="font-mono text-white">
                    {new Date().toLocaleTimeString()}
                  </span>
                </div>
              </div>
            )}

            {/* Tip cards (before prediction) */}
            {!prediction && !error && (
              <div className="flex flex-col gap-3">
                {[
                  { icon: ()=> <ChecklistIcon size={18} color="var(--cyan)" />, text: 'Use PA (Posteroanterior) chest X-rays for best results' },
                  { icon: ()=> <RotateIcon size={18} color="var(--cyan)" />, text: 'Ensure image is not rotated or skewed' },
                  { icon: ()=> <FileIcon size={18} color="var(--cyan)" />, text: 'Supported formats: JPEG or PNG (max 10MB)' },
                ].map((tip, i) => (
                  <div
                    key={i}
                    className="rounded-lg px-4 py-3 flex items-center gap-3 bg-gradient-to-r transition-all duration-200 hover:border-cyan-400/50"
                    style={{
                      backgroundColor: 'rgba(6, 182, 212, 0.05)',
                      border: '1px solid rgba(6, 182, 212, 0.2)',
                    }}
                  >
                    <div className="flex-shrink-0 flex items-center">
                      {tip.icon()}
                    </div>
                    <span className="text-xs font-sans text-gray-300">{tip.text}</span>
                  </div>
                ))}
              </div>
            )}
          </div>

          {/* RIGHT COLUMN — Results */}
          <div className="lg:col-span-3 flex flex-col gap-4">
            {/* Error state */}
            {error && (
              <div
                className="rounded-lg p-5 text-sm font-sans result-enter"
                style={{
                  backgroundColor: 'rgba(255, 59, 59, 0.08)',
                  border: '1px solid var(--red)',
                  color: 'var(--red)',
                }}
              >
                <p className="font-bold mb-1">Analysis Error</p>
                <p className="mb-4">{error}</p>
                <div className="flex flex-wrap gap-2">
                  <button
                    onClick={handleAnalyze}
                    disabled={!file || loading}
                    className="px-4 py-2 rounded-lg text-sm font-semibold transition-all duration-200 flex items-center gap-2 disabled:opacity-50 hover:scale-105"
                    style={{ backgroundColor: 'var(--red)', color: '#fff' }}
                  >
                    <RetryIcon size={16} color="currentColor" />
                    Retry
                  </button>
                  <button
                    onClick={() => {
                      clearPrediction();
                      setPreview(null);
                    }}
                    className="px-4 py-2 rounded-lg text-sm font-semibold transition-all duration-200 flex items-center gap-2 hover:scale-105"
                    style={{ border: '1px solid var(--red)', color: 'var(--red)' }}
                  >
                    <CloseIcon size={16} color="currentColor" />
                    Reset
                  </button>
                </div>
              </div>
            )}

            {/* Empty state */}
            {!prediction && !error && (
              <div
                className="rounded-lg p-12 flex flex-col items-center justify-center text-center min-h-[400px]"
                style={{
                  backgroundColor: 'var(--navy-light)',
                  border: '1px solid var(--border)',
                }}
              >
                <ChestXRayIcon size={64} color="#9CA3AF" className="mb-4 opacity-20" />
                <p className="text-gray-400 font-sans text-sm">
                  Upload an X-ray to begin analysis
                </p>
              </div>
            )}

            {/* Prediction results */}
            {prediction && !error && (
              <>
                {/* Result card */}
                <div
                  className="rounded-lg p-6 result-enter"
                  style={{
                    backgroundColor: diagnosisBg,
                    border: `1px solid ${diagnosisBorder}`,
                  }}
                >
                  <div className="flex items-start justify-between mb-4">
                    <div>
                      <p className="text-xs text-gray-500 font-sans uppercase tracking-wider">
                        Clinical Diagnosis
                      </p>
                      <div
                        className="inline-flex items-center gap-2 px-2 py-1 rounded mt-2"
                        style={{ backgroundColor: 'rgba(11, 17, 32, 0.45)', border: `1px solid ${diagnosisBorder}` }}
                      >
                        <span className="inline-block w-2 h-2 rounded-full" style={{ backgroundColor: diagnosisColor }} />
                        <span className="text-[11px] uppercase tracking-wide font-semibold" style={{ color: diagnosisColor }}>
                          {isPneumonia ? 'High Risk' : 'No Significant Pneumonia Pattern'}
                        </span>
                      </div>
                      <p
                        className="text-3xl font-sans font-bold tracking-wide mt-1"
                        style={{ color: diagnosisColor }}
                      >
                        {prediction.label}
                      </p>
                    </div>
                    {/* Medical confidence badge */}
                    <div
                      className="px-4 py-3 rounded-lg text-center"
                      style={{
                        backgroundColor: prediction.confidence > 0.8 ? 'rgba(16, 185, 129, 0.1)' : 'rgba(251, 146, 60, 0.1)',
                        border: `1px solid ${prediction.confidence > 0.8 ? 'var(--green)' : 'var(--orange)'}`,
                      }}
                    >
                      <p
                        className="font-mono font-bold"
                        style={{ fontSize: '36px', color: 'var(--cyan)' }}
                      >
                        {(prediction.confidence * 100).toFixed(1)}%
                      </p>
                      <p className="text-xs text-gray-400 font-sans mt-1">Confidence</p>
                    </div>
                  </div>
                  <div className="grid grid-cols-1 sm:grid-cols-2 gap-2 mt-3">
                    <div
                      className="rounded px-3 py-2"
                      style={{
                        backgroundColor: 'rgba(0, 196, 140, 0.08)',
                        border: '1px solid rgba(0, 196, 140, 0.4)',
                      }}
                    >
                      <p className="text-[11px] text-gray-300 uppercase tracking-wide">Normal Confidence</p>
                      <p className="text-base font-mono font-semibold" style={{ color: 'var(--green)' }}>
                        {(prediction.normal_prob * 100).toFixed(1)}%
                      </p>
                    </div>
                    <div
                      className="rounded px-3 py-2"
                      style={{
                        backgroundColor: 'rgba(255, 59, 59, 0.08)',
                        border: '1px solid rgba(255, 59, 59, 0.4)',
                      }}
                    >
                      <p className="text-[11px] text-gray-300 uppercase tracking-wide">Pneumonia Confidence</p>
                      <p className="text-base font-mono font-semibold" style={{ color: 'var(--red)' }}>
                        {(prediction.pneumonia_prob * 100).toFixed(1)}%
                      </p>
                    </div>
                  </div>
                  {prediction.confidence < 0.7 && (
                    <div className="flex items-start gap-3 text-xs text-gray-300 font-sans mt-3 pt-3 border-t border-gray-700">
                      <AlertIcon size={16} color="var(--red)" />
                      <span>Low confidence detection. Recommend manual review by qualified medical professional.</span>
                    </div>
                  )}
                </div>

                {/* Probability bars */}
                <div
                  className="rounded-lg p-5 result-enter"
                  style={{
                    backgroundColor: 'var(--navy-light)',
                    border: '1px solid var(--border)',
                  }}
                >
                  <p className="text-xs text-gray-400 font-sans uppercase tracking-wider mb-4">
                    Probability Distribution
                  </p>
                  <div className="flex flex-col gap-4">
                    {/* Normal bar */}
                    <div className="flex-1">
                      <div className="flex justify-between items-baseline mb-2">
                        <span className="text-xs font-sans text-gray-300">Normal</span>
                        <span className="text-sm font-mono" style={{ color: 'var(--green)' }}>
                          {(prediction.normal_prob * 100).toFixed(1)}%
                        </span>
                      </div>
                      <div
                        className="w-full h-3 rounded-sm overflow-hidden"
                        style={{ backgroundColor: 'var(--navy)' }}
                      >
                        <div
                          className="h-full rounded-sm"
                          style={{
                            width: `${prediction.normal_prob * 100}%`,
                            backgroundColor: 'var(--green)',
                          }}
                        />
                      </div>
                    </div>
                    {/* Pneumonia bar */}
                    <div className="flex-1">
                      <div className="flex justify-between items-baseline mb-2">
                        <span className="text-xs font-sans text-gray-300">Pneumonia</span>
                        <span className="text-sm font-mono" style={{ color: 'var(--red)' }}>
                          {(prediction.pneumonia_prob * 100).toFixed(1)}%
                        </span>
                      </div>
                      <div
                        className="w-full h-3 rounded-sm overflow-hidden"
                        style={{ backgroundColor: 'var(--navy)' }}
                      >
                        <div
                          className="h-full rounded-sm"
                          style={{
                            width: `${prediction.pneumonia_prob * 100}%`,
                            backgroundColor: 'var(--red)',
                          }}
                        />
                      </div>
                    </div>
                  </div>
                </div>

                {/* Grad-CAM section */}
                {prediction.heatmap_base64 && (
                  <div
                    className="rounded-lg p-5 result-enter"
                    style={{
                      backgroundColor: 'var(--navy-light)',
                      border: '1px solid var(--border)',
                    }}
                  >
                    <div className="flex items-center justify-between mb-3">
                      <div>
                        <p className="text-xs text-gray-500 font-sans uppercase tracking-wider">
                          Attention Map (Grad-CAM)
                        </p>
                        <p className="text-xs text-gray-400 font-sans mt-1">
                          AI model attention regions for diagnosis
                        </p>
                      </div>
                      <InfoIcon size={20} color="var(--cyan)" />
                    </div>
                    <img
                      src={`data:image/png;base64,${prediction.heatmap_base64}`}
                      alt="Grad-CAM heatmap showing areas of clinical attention for diagnosis"
                      className="w-full max-h-[300px] object-contain rounded border border-gray-700"
                    />
                    <div className="flex items-center gap-3 mt-3 p-3 rounded" style={{ backgroundColor: 'rgba(6, 182, 212, 0.05)' }}>
                      <div className="flex items-center gap-2">
                        <span
                          className="inline-block w-4 h-4 rounded-sm"
                          style={{ backgroundColor: 'rgba(255, 0, 0, 0.7)' }}
                        />
                        <span className="text-xs text-gray-300 font-sans">High attention (red)</span>
                      </div>
                      <div className="flex items-center gap-2">
                        <span
                          className="inline-block w-4 h-4 rounded-sm"
                          style={{ backgroundColor: 'rgba(255, 255, 0, 0.5)' }}
                        />
                        <span className="text-xs text-gray-300 font-sans">Medium attention (yellow)</span>
                      </div>
                    </div>
                  </div>
                )}

                {/* Metadata row */}
                <div
                  className="rounded-lg p-4 flex flex-wrap gap-6 result-enter"
                  style={{
                    backgroundColor: 'var(--navy-light)',
                    border: '1px solid var(--border)',
                  }}
                >
                  <div className="flex flex-col">
                    <span className="text-xs text-gray-500 font-sans">Processing Time</span>
                    <span className="text-xs font-mono text-gray-300">
                      {prediction.processing_time_ms}ms
                    </span>
                  </div>
                  <div className="flex flex-col">
                    <span className="text-xs text-gray-500 font-sans">Timestamp</span>
                    <span className="text-xs font-mono text-gray-300">
                      {new Date(prediction.timestamp).toLocaleString()}
                    </span>
                  </div>
                  <div className="flex flex-col">
                    <span className="text-xs text-gray-500 font-sans">Model Version</span>
                    <span className="text-xs font-mono text-gray-300">v1.0.0</span>
                  </div>
                </div>

                {/* Disclaimer */}
                <div
                  className="rounded-lg p-5 text-xs font-sans result-enter"
                  style={{
                    backgroundColor: 'rgba(255, 176, 32, 0.08)',
                    border: '1px solid rgba(255, 176, 32, 0.4)',
                    color: 'var(--amber)',
                  }}
                >
                  <div className="flex items-start gap-3">
                    <AlertIcon size={16} color="var(--amber)" />
                    <div>
                      <p className="font-bold mb-1">Clinical Disclaimer</p>
                      <p className="text-gray-300">
                        This tool is for educational purposes only and should not be used for clinical diagnosis. 
                        Always consult a qualified radiologist for professional medical assessment.
                      </p>
                    </div>
                  </div>
                </div>
              </>
            )}
          </div>
        </div>
      </div>
    </div>
  );
}
