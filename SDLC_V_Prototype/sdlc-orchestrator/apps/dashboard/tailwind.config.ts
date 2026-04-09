import type { Config } from 'tailwindcss';

export default {
  content: ['./index.html', './src/**/*.{ts,tsx}'],
  theme: {
    extend: {
      colors: {
        bg: '#0a0e1a',
        surface: '#13192b',
        card: '#1a2235',
        border: '#1e2d4a',
        accentBlue: '#00b4d8',
        accentGreen: '#06d6a0',
        accentRed: '#e94560',
        accentAmber: '#ffd166'
      }
    }
  },
  plugins: []
} satisfies Config;
