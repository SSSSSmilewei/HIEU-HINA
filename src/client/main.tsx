import "./styles/fonts.css";
import "./styles/tokens.css";
import "./styles/ui.css";
import "./styles/editor.css";
import "./styles/palettes.css";
import "./styles/md-palettes.css";
import "./styles/material.css";
import "./styles/rail.css";
import "./styles/home.css";
import "./styles/pixel.css";
import "./styles/handoff.css";
import "./styles/motion.css";
import "./styles/reader.css";
import "katex/dist/katex.min.css";
import { StrictMode } from "react";
import { createRoot } from "react-dom/client";
import { App } from "./App";
import { PaletteMigrationNotice, applyPrefs, readPrefs } from "./prefs";
import { RouterProvider } from "./router";
import { ConfirmProvider, ToastProvider } from "./ui";

applyPrefs(readPrefs());

createRoot(document.getElementById("root") as HTMLElement).render(
  <StrictMode>
    <RouterProvider>
      <ToastProvider>
        <ConfirmProvider>
          <PaletteMigrationNotice />
          <App />
        </ConfirmProvider>
      </ToastProvider>
    </RouterProvider>
  </StrictMode>,
);
