import { useState, useEffect } from 'react';
import { Link, useLocation } from 'react-router-dom';
import axios from 'axios';
import { LogoIcon } from './Icons';

export default function Navbar() {
  const location = useLocation();
  const [modelStatus, setModelStatus] = useState('offline');

  useEffect(() => {
    let interval;

    const checkHealth = async () => {
      try {
        const res = await axios.get('/api/model-info', { timeout: 5000 });
        if (!res.data) {
          setModelStatus('offline');
          return;
        }
        setModelStatus(res.data.mock_mode === false ? 'real' : 'mock');
      } catch {
        setModelStatus('offline');
      }
    };

    checkHealth();
    interval = setInterval(checkHealth, 30000);

    return () => clearInterval(interval);
  }, []);

  const isActive = (path) => location.pathname === path;

  const statusColor =
    modelStatus === 'real'
      ? 'var(--green)'
      : modelStatus === 'mock'
      ? 'var(--amber)'
      : 'var(--red)';
  const statusBorder =
    modelStatus === 'real'
      ? 'rgba(0, 196, 140, 0.3)'
      : modelStatus === 'mock'
      ? 'rgba(255, 176, 32, 0.3)'
      : 'rgba(255, 59, 59, 0.3)';
  const statusText =
    modelStatus === 'real'
      ? 'Model Ready'
      : modelStatus === 'mock'
      ? 'Mock Mode'
      : 'API Offline';

  return (
    <nav
      className="w-full px-4 sm:px-6 py-3 sm:py-4 flex flex-col sm:flex-row sm:items-center sm:justify-between gap-3 backdrop-blur-sm"
      style={{
        backgroundColor: 'rgba(11, 17, 32, 0.8)',
        borderBottom: '1px solid rgba(0, 212, 255, 0.1)',
      }}
    >
      {/* Logo & Brand */}
      <div className="flex items-center gap-3">
        <LogoIcon />
        <div className="flex flex-col">
          <span className="font-sans font-bold text-base text-white tracking-tight">
            PneumoScan
          </span>
          <span className="font-sans font-light text-xs text-gray-400 leading-none">
            Medical AI
          </span>
        </div>
        <div
          className="ml-2 px-2.5 py-1 rounded-full text-xs font-mono font-semibold"
          style={{
            backgroundColor: 'rgba(0, 196, 140, 0.1)',
            color: 'var(--green)',
            border: '1px solid rgba(0, 196, 140, 0.3)',
          }}
        >
          v1.0
        </div>
      </div>

      {/* Navigation & Status */}
      <div className="w-full sm:w-auto flex items-center justify-between sm:justify-end gap-4 sm:gap-8">
        {/* Nav Links */}
        <div className="flex items-center gap-4 sm:gap-6">
          <Link
            to="/"
            className="text-sm font-sans font-medium transition-all duration-200 relative"
            style={{
              color: isActive('/') ? 'var(--cyan)' : '#9CA3AF',
            }}
          >
            Dashboard
            {isActive('/') && (
              <div
                className="absolute bottom-0 left-0 right-0 h-0.5 rounded-full"
                style={{ backgroundColor: 'var(--cyan)' }}
              />
            )}
          </Link>
          <Link
            to="/history"
            className="text-sm font-sans font-medium transition-all duration-200 relative"
            style={{
              color: isActive('/history') ? 'var(--cyan)' : '#9CA3AF',
            }}
          >
            History
            {isActive('/history') && (
              <div
                className="absolute bottom-0 left-0 right-0 h-0.5 rounded-full"
                style={{ backgroundColor: 'var(--cyan)' }}
              />
            )}
          </Link>
        </div>

        {/* Status Badge */}
        <div
          className="flex items-center gap-2.5 px-3 py-2 rounded-lg"
          style={{
            backgroundColor: 'rgba(6, 182, 212, 0.08)',
            border: `1px solid ${statusBorder}`,
          }}
        >
          <div
            className="w-2.5 h-2.5 rounded-full animate-pulse"
            style={{
              backgroundColor: statusColor,
              boxShadow: `0 0 8px ${statusColor}`,
            }}
          />
          <span
            className="text-xs font-sans font-semibold"
            style={{ color: statusColor }}
          >
            {statusText}
          </span>
        </div>
      </div>
    </nav>
  );
}
