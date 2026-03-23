import { useState, useEffect } from 'react';
import axios from 'axios';

export default function Footer() {
  const [modelVersion, setModelVersion] = useState('--');

  useEffect(() => {
    const fetchModelInfo = async () => {
      try {
        const res = await axios.get('/api/model-info', { timeout: 5000 });
        setModelVersion(res.data?.version || '--');
      } catch {
        setModelVersion('--');
      }
    };

    fetchModelInfo();
  }, []);

  return (
    <footer
      className="w-full px-6 py-4 flex flex-col sm:flex-row items-center justify-between gap-2"
      style={{
        backgroundColor: 'var(--navy-light)',
        borderTop: '1px solid var(--border)',
      }}
    >
      <p className="text-xs text-gray-500 font-sans text-center sm:text-left">
        PneumoScan AI &bull; For educational purposes only &bull; Not for clinical use
      </p>
      <div className="flex items-center gap-4">
        <span className="text-xs text-gray-500 font-mono">
          Model v{modelVersion}
        </span>
        <a
          href="https://github.com"
          target="_blank"
          rel="noopener noreferrer"
          className="text-xs font-sans transition-colors duration-200"
          style={{ color: '#9CA3AF' }}
          onMouseEnter={(e) => (e.target.style.color = 'var(--cyan)')}
          onMouseLeave={(e) => (e.target.style.color = '#9CA3AF')}
        >
          GitHub
        </a>
      </div>
    </footer>
  );
}
