/** @type {import('tailwindcss').Config} */
module.exports = {
  darkMode: 'class',
  content: [
    './templates/**/*.html',
    './apps/downloader/seo.py',
    './static/js/**/*.js',
  ],
  theme: {
    extend: {
      fontFamily: {
        sans: ['Poppins', 'system-ui', '-apple-system', 'sans-serif'],
      },
      colors: {
        zyn: {
          bg: '#0b0b0f',
          surface: '#13131b',
          card: '#191924',
          border: '#272738',
          pink: '#ec4899',
          violet: '#8b5cf6',
        },
      },
    },
  },
  plugins: [],
};
