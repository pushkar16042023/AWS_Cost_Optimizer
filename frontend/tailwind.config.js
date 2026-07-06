/** @type {import('tailwindcss').Config} */
export default {
  content: [
    "./index.html",
    "./src/**/*.{js,jsx,ts,tsx}",
  ],
  theme: {
    extend: {
      colors: {
        brand: {
          purple: "#7C3AED",
          "purple-light": "#F5F3FF",
          "purple-soft": "#EDE9FE",
          orange: "#F97316",
          "orange-light": "#FFF7ED",
          "orange-soft": "#FFEDD5",
        },
      },
      boxShadow: {
        card: "0 1px 3px rgba(0,0,0,0.06), 0 4px 12px rgba(124,58,237,0.06)",
        "card-orange": "0 1px 3px rgba(0,0,0,0.06), 0 4px 12px rgba(249,115,22,0.08)",
      },
    },
  },
  plugins: [],
};
