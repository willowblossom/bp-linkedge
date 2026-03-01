import React from "react";
import ReactDOM from "react-dom/client";
import App from "./App";
import "./styles.css";

// Entry point for mounting the React app in the browser.
ReactDOM.createRoot(document.getElementById("root")).render(
  <React.StrictMode>
    <App />
  </React.StrictMode>
);
