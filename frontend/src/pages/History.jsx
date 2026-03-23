import { useState, useEffect, useCallback, useRef } from 'react';
import { TrashIcon, EyeIcon, ClipboardIcon } from '../components/Icons';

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

export default function History() {
  const [history, setHistory] = useState([]);
  const [selectedItem, setSelectedItem] = useState(null);
  const modalRef = useRef(null);

  useEffect(() => {
    const syncHistory = () => setHistory(getHistory());
    const onStorage = (e) => {
      if (e.key === HISTORY_KEY) {
        syncHistory();
      }
    };

    syncHistory();
    window.addEventListener(HISTORY_UPDATED_EVENT, syncHistory);
    window.addEventListener('storage', onStorage);

    return () => {
      window.removeEventListener(HISTORY_UPDATED_EVENT, syncHistory);
      window.removeEventListener('storage', onStorage);
    };
  }, []);

  const clearHistory = useCallback(() => {
    localStorage.removeItem(HISTORY_KEY);
    setHistory([]);
    window.dispatchEvent(new CustomEvent(HISTORY_UPDATED_EVENT, { detail: [] }));
  }, []);

  useEffect(() => {
    if (!selectedItem || !modalRef.current) return;

    const modal = modalRef.current;
    const focusable = modal.querySelectorAll(
      'button, [href], input, select, textarea, [tabindex]:not([tabindex="-1"])'
    );
    const first = focusable[0];
    const last = focusable[focusable.length - 1];
    first?.focus();

    const handleKeyDown = (e) => {
      if (e.key === 'Escape') {
        setSelectedItem(null);
        return;
      }

      if (e.key === 'Tab' && focusable.length > 0) {
        if (e.shiftKey && document.activeElement === first) {
          e.preventDefault();
          last?.focus();
        } else if (!e.shiftKey && document.activeElement === last) {
          e.preventDefault();
          first?.focus();
        }
      }
    };

    document.addEventListener('keydown', handleKeyDown);
    return () => document.removeEventListener('keydown', handleKeyDown);
  }, [selectedItem]);

  const stats = {
    total: history.length,
    pneumonia: history.filter((h) => h.label === 'PNEUMONIA').length,
    normal: history.filter((h) => h.label === 'NORMAL').length,
    avgConfidence:
      history.length > 0
        ? (
            (history.reduce((sum, h) => sum + h.confidence, 0) / history.length) *
            100
          ).toFixed(1)
        : '0.0',
  };

  return (
    <div className="flex-1 px-6 py-6 max-w-7xl mx-auto w-full">
      {/* Header */}
      <div className="flex flex-col sm:flex-row sm:items-center sm:justify-between gap-3 mb-8">
        <div className="flex items-center gap-3">
          <div
            className="w-10 h-10 rounded-lg flex items-center justify-center"
            style={{
              background: 'linear-gradient(135deg, #00D4FF 0%, #00A8CC 100%)',
            }}
          >
            <ClipboardIcon size={20} color="#0B1120" />
          </div>
          <h1 className="text-2xl font-sans font-bold text-white">Scan History</h1>
        </div>
        {history.length > 0 && (
          <button
            onClick={clearHistory}
            className="text-sm font-sans px-4 py-2 rounded-lg transition-all duration-200 flex items-center gap-2 hover:scale-105"
            style={{
              backgroundColor: 'rgba(255, 59, 59, 0.1)',
              color: 'var(--red)',
              border: '1px solid rgba(255, 59, 59, 0.3)',
            }}
          >
            <TrashIcon size={16} color="var(--red)" />
            Clear History
          </button>
        )}
      </div>

      {/* Stats row */}
      {history.length > 0 && (
        <div
          className="rounded-lg p-4 mb-6 grid grid-cols-2 sm:grid-cols-4 gap-4"
          style={{
            backgroundColor: 'var(--navy-light)',
            border: '1px solid var(--border)',
          }}
        >
          {[
            { label: 'Total Scans', value: stats.total },
            { label: 'Pneumonia Detected', value: stats.pneumonia },
            { label: 'Normal', value: stats.normal },
            { label: 'Avg Confidence', value: `${stats.avgConfidence}%` },
          ].map((s) => (
            <div key={s.label} className="flex flex-col items-center">
              <span className="text-xs text-gray-400 font-sans uppercase tracking-wider">
                {s.label}
              </span>
              <span className="text-lg font-mono font-semibold" style={{ color: 'var(--cyan)' }}>
                {s.value}
              </span>
            </div>
          ))}
        </div>
      )}

      {/* Empty state */}
      {history.length === 0 && (
        <div
          className="rounded-lg p-12 flex flex-col items-center justify-center text-center"
          style={{
            backgroundColor: 'var(--navy-light)',
            border: '1px solid var(--border)',
          }}
        >
          <svg
            width="48"
            height="48"
            viewBox="0 0 48 48"
            fill="none"
            className="mb-3 opacity-20"
          >
            <rect x="6" y="10" width="36" height="28" rx="2" stroke="#9CA3AF" strokeWidth="2" />
            <path d="M6 18h36" stroke="#9CA3AF" strokeWidth="2" />
            <path d="M16 26h16M16 32h10" stroke="#9CA3AF" strokeWidth="2" strokeLinecap="round" />
          </svg>
          <p className="text-gray-400 font-sans text-sm">No scan history yet</p>
          <p className="text-gray-500 font-sans text-xs mt-1">
            Predictions will appear here after analysis
          </p>
        </div>
      )}

      {/* History table */}
      {history.length > 0 && (
        <div
          className="rounded-lg overflow-hidden"
          style={{
            backgroundColor: 'var(--navy-light)',
            border: '1px solid var(--border)',
          }}
        >
          <div className="overflow-x-auto">
            <table className="w-full text-sm">
              <thead>
                <tr style={{ borderBottom: '1px solid var(--border)' }}>
                  {['#', 'Date/Time', 'Result', 'Confidence', 'Actions'].map((header) => (
                    <th
                      key={header}
                      className="px-4 py-3 text-left text-xs text-gray-400 font-sans uppercase tracking-wider"
                    >
                      {header}
                    </th>
                  ))}
                </tr>
              </thead>
              <tbody>
                {history.map((item, idx) => (
                  <tr
                    key={idx}
                    className="transition-colors duration-100"
                    style={{ borderBottom: '1px solid var(--border)' }}
                  >
                    <td className="px-4 py-3 font-mono text-xs text-gray-400">
                      {history.length - idx}
                    </td>
                    <td className="px-4 py-3 font-mono text-xs text-gray-300">
                      {new Date(item.timestamp).toLocaleString()}
                    </td>
                    <td className="px-4 py-3">
                      <span
                        className="text-xs font-sans font-bold px-2.5 py-1 rounded"
                        style={{
                          backgroundColor:
                            item.label === 'PNEUMONIA'
                              ? 'rgba(255,59,59,0.12)'
                              : 'rgba(0,196,140,0.12)',
                          color:
                            item.label === 'PNEUMONIA' ? 'var(--red)' : 'var(--green)',
                        }}
                      >
                        {item.label}
                      </span>
                    </td>
                    <td className="px-4 py-3 font-mono text-xs" style={{ color: 'var(--cyan)' }}>
                      {(item.confidence * 100).toFixed(1)}%
                    </td>
                    <td className="px-4 py-3">
                      <button
                        onClick={() => setSelectedItem(item)}
                        className="text-xs font-sans px-3 py-2 rounded-lg transition-all duration-200 flex items-center gap-2 hover:scale-105"
                        style={{
                          backgroundColor: 'rgba(0,212,255,0.08)',
                          color: 'var(--cyan)',
                          border: '1px solid rgba(0,212,255,0.2)',
                        }}
                      >
                        <EyeIcon size={14} color="var(--cyan)" />
                        View
                      </button>
                    </td>
                  </tr>
                ))}
              </tbody>
            </table>
          </div>
        </div>
      )}

      {/* Detail Modal */}
      {selectedItem && (
        <div
          className="modal-overlay fixed inset-0 z-50 flex items-center justify-center p-4"
          onClick={() => setSelectedItem(null)}
        >
          <div
            ref={modalRef}
            className="rounded-lg p-6 w-full max-w-lg max-h-[90vh] overflow-y-auto"
            style={{
              backgroundColor: 'var(--navy-light)',
              border: '1px solid var(--border)',
            }}
            role="dialog"
            aria-modal="true"
            aria-labelledby="scan-details-title"
            onClick={(e) => e.stopPropagation()}
          >
            {/* Modal header */}
            <div className="flex items-center justify-between mb-4">
              <h2 id="scan-details-title" className="text-lg font-sans font-bold text-white">Scan Details</h2>
              <button
                onClick={() => setSelectedItem(null)}
                className="text-gray-400 hover:text-white text-lg font-mono"
                aria-label="Close scan details dialog"
              >
                ×
              </button>
            </div>

            {/* Result */}
            <div className="mb-4">
              <p className="text-xs text-gray-400 font-sans uppercase tracking-wider mb-1">
                Classification
              </p>
              <p
                className="text-2xl font-sans font-bold"
                style={{
                  color:
                    selectedItem.label === 'PNEUMONIA' ? 'var(--red)' : 'var(--green)',
                }}
              >
                {selectedItem.label}
              </p>
              <p className="font-mono text-3xl font-bold mt-1" style={{ color: 'var(--cyan)' }}>
                {(selectedItem.confidence * 100).toFixed(1)}%
              </p>
            </div>

            {/* Probabilities */}
            <div className="mb-4">
              <p className="text-xs text-gray-400 font-sans uppercase tracking-wider mb-2">
                Probabilities
              </p>
              <div className="grid grid-cols-2 gap-3">
                <div>
                  <span className="text-xs text-gray-300 font-sans">Normal</span>
                  <p className="font-mono text-sm" style={{ color: 'var(--green)' }}>
                    {(selectedItem.normal_prob * 100).toFixed(1)}%
                  </p>
                </div>
                <div>
                  <span className="text-xs text-gray-300 font-sans">Pneumonia</span>
                  <p className="font-mono text-sm" style={{ color: 'var(--red)' }}>
                    {(selectedItem.pneumonia_prob * 100).toFixed(1)}%
                  </p>
                </div>
              </div>
            </div>

            {/* Heatmap */}
            {selectedItem.heatmap_base64 && (
              <div className="mb-4">
                <p className="text-xs text-gray-400 font-sans uppercase tracking-wider mb-2">
                  Region Analysis (Grad-CAM)
                </p>
                <img
                  src={`data:image/png;base64,${selectedItem.heatmap_base64}`}
                  alt="Grad-CAM heatmap for this prediction"
                  className="w-full rounded"
                />
              </div>
            )}

            {/* Metadata */}
            <div
              className="rounded p-3 grid grid-cols-2 gap-3"
              style={{
                backgroundColor: 'var(--navy)',
                border: '1px solid var(--border)',
              }}
            >
              {selectedItem.filename && (
                <div>
                  <span className="text-xs text-gray-400 font-sans">File</span>
                  <p className="text-xs font-mono text-gray-300 truncate">
                    {selectedItem.filename}
                  </p>
                </div>
              )}
              <div>
                <span className="text-xs text-gray-400 font-sans">Time</span>
                <p className="text-xs font-mono text-gray-300">
                  {new Date(selectedItem.timestamp).toLocaleString()}
                </p>
              </div>
              <div>
                <span className="text-xs text-gray-400 font-sans">Processing</span>
                <p className="text-xs font-mono text-gray-300">
                  {selectedItem.processing_time_ms}ms
                </p>
              </div>
            </div>

            {/* Close button */}
            <button
              onClick={() => setSelectedItem(null)}
              className="w-full mt-4 py-2.5 rounded font-sans font-bold text-sm"
              style={{
                backgroundColor: 'var(--navy)',
                color: 'var(--cyan)',
                border: '1px solid var(--border)',
              }}
            >
              Close
            </button>
          </div>
        </div>
      )}
    </div>
  );
}
