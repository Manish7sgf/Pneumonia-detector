/** @type {import('tailwindcss').Config} */
export default {
  content: [
    './index.html',
    './src/**/*.{js,ts,jsx,tsx}',
  ],
  theme: {
    extend: {
      colors: {
        navy: {
          DEFAULT: 'var(--navy)',
          light: 'var(--navy-light)',
        },
        cyan: {
          DEFAULT: 'var(--cyan)',
        },
        red: {
          DEFAULT: 'var(--red)',
        },
        green: {
          DEFAULT: 'var(--green)',
        },
        border: 'var(--border)',
      },
      fontFamily: {
        mono: ['"IBM Plex Mono"', 'monospace'],
        sans: ['"DM Sans"', 'sans-serif'],
      },
    },
  },
  plugins: [],
};
