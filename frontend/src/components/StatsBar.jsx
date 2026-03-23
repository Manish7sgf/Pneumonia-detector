import { useState, useEffect } from 'react';
import axios from 'axios';

export default function StatsBar() {
  const [stats, setStats] = useState({
    total_predictions: 0,
    pneumonia_count: 0,
    normal_count: 0,
    average_confidence: 0,
  });

  useEffect(() => {
    let interval;

    const fetchStats = async () => {
      try {
        const res = await axios.get('/api/stats', { timeout: 5000 });
        setStats(res.data);
      } catch {
        // Silently fail — stats are non-critical
      }
    };

    fetchStats();
    interval = setInterval(fetchStats, 10000);

    return () => clearInterval(interval);
  }, []);

  const statItems = [
    { label: 'Total Scans', value: stats.total_predictions },
    { label: 'Pneumonia Detected', value: stats.pneumonia_count },
    { label: 'Normal', value: stats.normal_count },
    {
      label: 'Avg Confidence',
      value: `${(stats.average_confidence * 100).toFixed(1)}%`,
    },
  ];

  return (
    <div
      className="w-full px-4 sm:px-6 py-3"
      style={{
        backgroundColor: 'var(--navy-light)',
        borderBottom: '1px solid var(--border)',
      }}
    >
      <div className="grid grid-cols-2 lg:grid-cols-4 gap-3 lg:gap-0">
        {statItems.map((item) => (
          <div key={item.label} className="flex flex-col items-center">
            <span className="text-xs text-gray-400 font-sans uppercase tracking-wider">
              {item.label}
            </span>
            <span
              className="text-lg font-mono font-semibold"
              style={{ color: 'var(--cyan)' }}
            >
              {item.value}
            </span>
          </div>
        ))}
      </div>
    </div>
  );
}
