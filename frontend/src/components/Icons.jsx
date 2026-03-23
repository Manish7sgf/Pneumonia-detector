import React from 'react';

const baseProps = (size, color, className = '') => ({
  width: size,
  height: size,
  viewBox: '0 0 24 24',
  xmlns: 'http://www.w3.org/2000/svg',
  className,
});

// Chest X-Ray Icon - Professional solid medical imaging
export const ChestXRayIcon = ({ size = 56, color = '#06B6D4', className = '' }) => (
  <svg {...baseProps(size, color, className)}>
    <defs>
      <linearGradient id="xrayGrad" x1="0%" y1="0%" x2="100%" y2="100%">
        <stop offset="0%" style={{ stopColor: color, stopOpacity: 0.95 }} />
        <stop offset="100%" style={{ stopColor: color, stopOpacity: 0.6 }} />
      </linearGradient>
    </defs>
    <rect x="2" y="1" width="20" height="22" rx="2.5" fill="url(#xrayGrad)" />
    <circle cx="12" cy="6" r="2.8" fill="rgba(255,255,255,0.35)" />
    <ellipse cx="9" cy="14" rx="2.2" ry="2.8" fill="rgba(255,255,255,0.25)" />
    <ellipse cx="15" cy="14" rx="2.2" ry="2.8" fill="rgba(255,255,255,0.25)" />
    <path d="M9 18c2-2 3-2 6-2s4 2 6 2" stroke="rgba(255,255,255,0.4)" strokeWidth="1.8" fill="none" strokeLinecap="round" />
  </svg>
);

// Analyze Icon - Solid magnifying glass with gradient
export const AnalyzeIcon = ({ size = 18, color = 'currentColor', className = '' }) => (
  <svg {...baseProps(size, color, className)}>
    <defs>
      <linearGradient id="analyzeGrad" x1="0%" y1="0%" x2="100%" y2="100%">
        <stop offset="0%" style={{ stopColor: color, stopOpacity: 1 }} />
        <stop offset="100%" style={{ stopColor: color, stopOpacity: 0.8 }} />
      </linearGradient>
    </defs>
    <circle cx="9" cy="9" r="6.5" fill="url(#analyzeGrad)" />
    <path d="M15 15l5 5" stroke={color} strokeWidth="2.4" fill="none" strokeLinecap="round" />
    <path d="M7 6v6M4 9h6" stroke="white" strokeWidth="1.4" fill="none" strokeLinecap="round" strokeLinejoin="round" />
  </svg>
);

// Close Icon - Solid dismiss button
export const CloseIcon = ({ size = 16, color = 'currentColor', className = '' }) => (
  <svg {...baseProps(size, color, className)}>
    <circle cx="12" cy="12" r="10.5" fill={color} opacity="0.12" />
    <path d="M15.5 8.5L8.5 15.5M8.5 8.5l7 7" stroke={color} strokeWidth="2.3" fill="none" strokeLinecap="round" strokeLinejoin="round" />
  </svg>
);

// Retry Icon - Solid refresh
export const RetryIcon = ({ size = 16, color = 'currentColor', className = '' }) => (
  <svg {...baseProps(size, color, className)}>
    <defs>
      <linearGradient id="retryGrad" x1="0%" y1="0%" x2="100%" y2="100%">
        <stop offset="0%" style={{ stopColor: color, stopOpacity: 1 }} />
        <stop offset="100%" style={{ stopColor: color, stopOpacity: 0.75 }} />
      </linearGradient>
    </defs>
    <path d="M19.5 3v5h-5M4.5 21v-5h5" fill="url(#retryGrad)" />
    <path d="M18.8 9A7.8 7.8 0 005.2 15" stroke={color} strokeWidth="2" fill="none" strokeLinecap="round" />
  </svg>
);

// Info Icon - Solid info circle
export const InfoIcon = ({ size = 20, color = '#06B6D4', className = '' }) => (
  <svg {...baseProps(size, color, className)}>
    <circle cx="12" cy="12" r="10" fill={color} opacity="0.15" />
    <circle cx="12" cy="12" r="10" fill="none" stroke={color} strokeWidth="1.6" />
    <path d="M12 8v4M12 15h.01" stroke={color} strokeWidth="2.1" fill="none" strokeLinecap="round" strokeLinejoin="round" />
  </svg>
);

// Clipboard Icon - Solid with gradient
export const ClipboardIcon = ({ size = 20, color = '#0B1120', className = '' }) => (
  <svg {...baseProps(size, color, className)}>
    <defs>
      <linearGradient id="clipGrad" x1="0%" y1="0%" x2="100%" y2="100%">
        <stop offset="0%" style={{ stopColor: color, stopOpacity: 0.25 }} />
        <stop offset="100%" style={{ stopColor: color, stopOpacity: 0.1 }} />
      </linearGradient>
    </defs>
    <rect x="8" y="4" width="9" height="14" rx="1.5" fill="url(#clipGrad)" />
    <rect x="8.5" y="3" width="7" height="2" rx="0.8" fill={color} opacity="0.4" />
    <line x1="10.5" y1="8" x2="14.5" y2="8" stroke={color} strokeWidth="1.2" strokeLinecap="round" />
    <line x1="10.5" y1="11" x2="14.5" y2="11" stroke={color} strokeWidth="1.2" strokeLinecap="round" />
  </svg>
);

// Empty History Icon - Solid empty state
export const EmptyHistoryIcon = ({ size = 48, color = '#9CA3AF', className = '' }) => (
  <svg {...baseProps(size, color, className)}>
    <defs>
      <linearGradient id="emptyGrad" x1="0%" y1="0%" x2="100%" y2="100%">
        <stop offset="0%" style={{ stopColor: color, stopOpacity: 0.25 }} />
        <stop offset="100%" style={{ stopColor: color, stopOpacity: 0.08 }} />
      </linearGradient>
    </defs>
    <circle cx="12" cy="12" r="10" fill="url(#emptyGrad)" />
    <circle cx="12" cy="12" r="10" fill="none" stroke={color} strokeWidth="1.4" />
    <line x1="7.5" y1="12" x2="16.5" y2="12" stroke={color} strokeWidth="2.2" strokeLinecap="round" />
  </svg>
);

// Logo Icon - Solid medical cross gradient
export const LogoIcon = ({ size = 32, className = '' }) => (
  <svg
    width={size}
    height={size}
    viewBox="0 0 32 32"
    xmlns="http://www.w3.org/2000/svg"
    className={className}
  >
    <defs>
      <linearGradient id="logGrad" x1="0%" y1="0%" x2="100%" y2="100%">
        <stop offset="0%" style={{ stopColor: '#00D4FF', stopOpacity: 1 }} />
        <stop offset="100%" style={{ stopColor: '#0088BB', stopOpacity: 1 }} />
      </linearGradient>
    </defs>
    <rect width="32" height="32" rx="8" fill="url(#logGrad)" />
    <path d="M16 8v16M8 16h16" stroke="white" strokeWidth="2.8" fill="none" strokeLinecap="round" strokeLinejoin="round" />
  </svg>
);

// Checklist Icon - Solid with checks
export const ChecklistIcon = ({ size = 20, color = '#06B6D4', className = '' }) => (
  <svg {...baseProps(size, color, className)}>
    <rect x="3" y="3" width="18" height="18" rx="2.2" fill={color} opacity="0.12" />
    <rect x="3" y="3" width="18" height="18" rx="2.2" fill="none" stroke={color} strokeWidth="1.4" />
    <path d="M7 9.5l2 2 3.5-3.5" stroke={color} strokeWidth="2" fill="none" strokeLinecap="round" strokeLinejoin="round" />
    <path d="M7 16l2 2 3.5-3.5" stroke={color} strokeWidth="2" fill="none" strokeLinecap="round" strokeLinejoin="round" />
  </svg>
);

// Rotate Icon - Solid arrow rotation
export const RotateIcon = ({ size = 20, color = '#06B6D4', className = '' }) => (
  <svg {...baseProps(size, color, className)}>
    <defs>
      <linearGradient id="rotGrad" x1="0%" y1="0%" x2="100%" y2="100%">
        <stop offset="0%" style={{ stopColor: color, stopOpacity: 1 }} />
        <stop offset="100%" style={{ stopColor: color, stopOpacity: 0.75 }} />
      </linearGradient>
    </defs>
    <path d="M3 7v5h5M22 12a8.8 8.8 0 11-1.6-8.8" fill="none" stroke="url(#rotGrad)" strokeWidth="1.8" strokeLinecap="round" />
  </svg>
);

// File Icon - Solid document
export const FileIcon = ({ size = 20, color = '#06B6D4', className = '' }) => (
  <svg {...baseProps(size, color, className)}>
    <defs>
      <linearGradient id="fileGrad" x1="0%" y1="0%" x2="100%" y2="100%">
        <stop offset="0%" style={{ stopColor: color, stopOpacity: 0.2 }} />
        <stop offset="100%" style={{ stopColor: color, stopOpacity: 0.08 }} />
      </linearGradient>
    </defs>
    <path d="M14 2H7a2 2 0 00-2 2v16a2 2 0 002 2h10a2 2 0 002-2V8z" fill="url(#fileGrad)" />
    <path d="M14 2v5h5" fill={color} opacity="0.3" />
    <line x1="9" y1="13" x2="15" y2="13" stroke={color} strokeWidth="1.5" strokeLinecap="round" />
    <line x1="9" y1="17" x2="15" y2="17" stroke={color} strokeWidth="1.5" strokeLinecap="round" />
  </svg>
);

// Alert Icon - Solid warning
export const AlertIcon = ({ size = 20, color = '#FF3B3B', className = '' }) => (
  <svg {...baseProps(size, color, className)}>
    <path d="M12 2l9.5 17H2.5L12 2z" fill={color} opacity="0.18" />
    <path d="M12 9v4M12 16h.01" stroke={color} strokeWidth="2" fill="none" strokeLinecap="round" strokeLinejoin="round" />
  </svg>
);

// Clock Icon - Solid time
export const ClockIcon = ({ size = 16, color = '#9CA3AF', className = '' }) => (
  <svg {...baseProps(size, color, className)}>
    <defs>
      <linearGradient id="clockGrad" x1="0%" y1="0%" x2="100%" y2="100%">
        <stop offset="0%" style={{ stopColor: color, stopOpacity: 0.2 }} />
        <stop offset="100%" style={{ stopColor: color, stopOpacity: 0.08 }} />
      </linearGradient>
    </defs>
    <circle cx="12" cy="12" r="9.5" fill="url(#clockGrad)" />
    <circle cx="12" cy="12" r="9.5" fill="none" stroke={color} strokeWidth="1.4" />
    <path d="M12 6v6l3.5 2" stroke={color} strokeWidth="1.6" fill="none" strokeLinecap="round" strokeLinejoin="round" />
  </svg>
);

// Calendar Icon - Solid date
export const CalendarIcon = ({ size = 16, color = '#9CA3AF', className = '' }) => (
  <svg {...baseProps(size, color, className)}>
    <rect x="3" y="4.5" width="18" height="17" rx="2" fill={color} opacity="0.1" />
    <rect x="3" y="4.5" width="18" height="17" rx="2" fill="none" stroke={color} strokeWidth="1.4" />
    <line x1="16" y1="2" x2="16" y2="5.5" stroke={color} strokeWidth="1.4" strokeLinecap="round" />
    <line x1="8" y1="2" x2="8" y2="5.5" stroke={color} strokeWidth="1.4" strokeLinecap="round" />
    <line x1="3" y1="9.5" x2="21" y2="9.5" stroke={color} strokeWidth="1.1" />
  </svg>
);

// Download Icon - Solid arrow
export const DownloadIcon = ({ size = 16, color = '#06B6D4', className = '' }) => (
  <svg {...baseProps(size, color, className)}>
    <path d="M20.5 14.5v3.5a2 2 0 01-2 2h-13a2 2 0 01-2-2v-3.5" fill="none" stroke={color} strokeWidth="1.5" />
    <path d="M12 3v11M7 10l5 5 5-5" fill="none" stroke={color} strokeWidth="1.8" strokeLinecap="round" strokeLinejoin="round" />
  </svg>
);

// Trash Icon - Solid delete
export const TrashIcon = ({ size = 16, color = '#FF3B3B', className = '' }) => (
  <svg {...baseProps(size, color, className)}>
    <path d="M3 6.5h18M9 6.5V4a1.5 1.5 0 011.5-1.5h3A1.5 1.5 0 0115 4v2.5m-1 0a1.5 1.5 0 01-1.5 1.5h-4A1.5 1.5 0 018 9v9a1.5 1.5 0 001.5 1.5h5A1.5 1.5 0 0016 18v-9" fill={color} opacity="0.15" />
    <line x1="3" y1="6.5" x2="21" y2="6.5" stroke={color} strokeWidth="1.4" />
    <path d="M10 10v6M14 10v6" stroke={color} strokeWidth="1.4" fill="none" strokeLinecap="round" />
  </svg>
);

// Eye Icon - Solid visibility
export const EyeIcon = ({ size = 16, color = '#06B6D4', className = '' }) => (
  <svg {...baseProps(size, color, className)}>
    <path d="M1 12s3.5-7.5 11-7.5 11 7.5 11 7.5-3.5 7.5-11 7.5-11-7.5-11-7.5z" fill={color} opacity="0.12" />
    <circle cx="12" cy="12" r="3" fill={color} />
    <path d="M1 12s3.5-7.5 11-7.5 11 7.5 11 7.5-3.5 7.5-11 7.5-11-7.5-11-7.5z" fill="none" stroke={color} strokeWidth="1.3" />
  </svg>
);

// Check Mark Icon - Solid checkmark
export const CheckMarkIcon = ({ size = 16, color = '#00C48C', className = '' }) => (
  <svg {...baseProps(size, color, className)}>
    <circle cx="12" cy="12" r="10" fill={color} opacity="0.15" />
    <path d="M7 12l3.5 3.5 6.5-7" stroke={color} strokeWidth="2" fill="none" strokeLinecap="round" strokeLinejoin="round" />
  </svg>
);

// Zoom Icon - Solid magnify search
export const ZoomIcon = ({ size = 16, color = '#06B6D4', className = '' }) => (
  <svg {...baseProps(size, color, className)}>
    <defs>
      <linearGradient id="zoomGrad" x1="0%" y1="0%" x2="100%" y2="100%">
        <stop offset="0%" style={{ stopColor: color, stopOpacity: 1 }} />
        <stop offset="100%" style={{ stopColor: color, stopOpacity: 0.75 }} />
      </linearGradient>
    </defs>
    <circle cx="9.5" cy="9.5" r="6.5" fill="url(#zoomGrad)" />
    <path d="M15 15l4 4" stroke={color} strokeWidth="2" fill="none" strokeLinecap="round" />
    <circle cx="9.5" cy="9.5" r="6.5" fill="none" stroke="white" strokeWidth="0.9" opacity="0.3" />
  </svg>
);
