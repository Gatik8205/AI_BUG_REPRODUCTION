import { useState } from "react";
import AnalyzerPage from "./pages/AnalyzerPage";
import HistoryPage  from "./pages/HistoryPage";
import "./App.css";

const TABS = [
  { id: "analyzer", label: "Bug Analyzer" },
  { id: "history",  label: "History"      },
];

export default function App() {
  const [activeTab, setActiveTab] = useState("analyzer");

  return (
    <div className="app">
      <header className="app-header">
        <div className="header-inner">
          <div className="logo">
            <span className="logo-icon">⬡</span>
            <span className="logo-text">AI Bug Reproduction System</span>
          </div>
          <nav className="tabs">
            {TABS.map(tab => (
              <button
                key={tab.id}
                className={`tab-btn ${activeTab === tab.id ? "active" : ""}`}
                onClick={() => setActiveTab(tab.id)}
              >
                {tab.label}
              </button>
            ))}
          </nav>
        </div>
      </header>

      <main className="app-main">
        {activeTab === "analyzer" && <AnalyzerPage />}
        {activeTab === "history"  && <HistoryPage  />}
      </main>
    </div>
  );
}
