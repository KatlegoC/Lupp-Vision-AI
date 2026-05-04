import type { Config } from "tailwindcss";

export default {
  darkMode: ["class"],
  content: ["./index.html", "./src/**/*.{js,ts,jsx,tsx}"],
  theme: {
    extend: {
      keyframes: {
        slideDown: {
          from: { opacity: "0", transform: "translateY(-10px)" },
          to: { opacity: "1", transform: "translateY(0)" },
        },
        bboxJitter: {
          "0%, 100%": { transform: "translate(0, 0)" },
          "33%": { transform: "translate(0.4px, -0.8px)" },
          "66%": { transform: "translate(-0.5px, 0.5px)" },
        },
        pulseCyan: {
          "0%, 100%": { boxShadow: "0 0 18px rgba(34, 211, 238, 0.38)" },
          "50%": { boxShadow: "0 0 30px rgba(34, 211, 238, 0.62)" },
        },
      },
      animation: {
        slideDown: "slideDown 0.3s ease-out both",
        bboxJitter: "bboxJitter 2.8s ease-in-out infinite",
        pulseCyan: "pulseCyan 2.8s ease-in-out infinite",
      },
    },
  },
  plugins: [],
} satisfies Config;
