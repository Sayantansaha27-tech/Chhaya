import type { Config } from "tailwindcss";

const config: Config = {
  content: ["./app/**/*.{ts,tsx}", "./components/**/*.{ts,tsx}", "./lib/**/*.{ts,tsx}"],
  theme: {
    extend: {
      colors: {
        ink: "#071016",
        panel: "#0d1a22",
        panelSoft: "#112631",
        line: "#254553",
        steel: "#9eb3bd",
        frost: "#e7f3f7",
        signal: "#6ee7f2",
        amber: "#f7c56b",
        violet: "#b8a5ff"
      },
      boxShadow: {
        command: "0 24px 80px rgba(0, 0, 0, 0.35)"
      }
    }
  },
  plugins: []
};

export default config;
