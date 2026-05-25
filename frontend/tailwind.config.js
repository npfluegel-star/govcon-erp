/** @type {import('tailwindcss').Config} */
export default {
  content: ["./index.html", "./src/**/*.{js,ts,jsx,tsx}"],
  darkMode: "class",
  theme: {
    extend: {
      colors: {
        brand: {
          50: "#f0f4ff",
          100: "#dbe4ff",
          500: "#4f6ef7",
          600: "#3b5bdb",
          700: "#2f4ac0",
          900: "#1a2a7a",
        },
        success: { 100: "#d3f9d8", 600: "#2f9e44", 700: "#237032" },
        warning: { 100: "#fff3bf", 600: "#f59f00", 700: "#e67700" },
        danger: { 100: "#ffe3e3", 600: "#e03131", 700: "#c92a2a" },
      },
    },
  },
  plugins: [],
}

