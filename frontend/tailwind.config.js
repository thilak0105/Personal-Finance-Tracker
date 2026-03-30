/** @type {import('tailwindcss').Config} */
export default {
  content: ["./index.html", "./src/**/*.{js,jsx,ts,tsx}"],
  theme: {
    extend: {
      fontFamily: {
        display: ["'Space Grotesk'", "sans-serif"],
        body: ["'Plus Jakarta Sans'", "sans-serif"],
      },
      colors: {
        ink: "#0b0f1a",
        midnight: "#0b1324",
        slateblue: "#1b2742",
        sun: "#f8b84b",
        teal: "#1ce1c7",
        coral: "#ff8a5b",
      },
      boxShadow: {
        glow: "0 0 40px rgba(28, 225, 199, 0.18)",
      },
      backgroundImage: {
        "grid-glow": "radial-gradient(circle at top, rgba(28, 225, 199, 0.18), transparent 55%)",
      },
    },
  },
  plugins: [],
}
