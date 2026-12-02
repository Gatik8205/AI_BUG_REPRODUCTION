import { useState, useEffect } from "react";
import { api } from "../api/client";

const SAMPLE_BUGGY_CODE = {
  python: `def calculate_average(numbers=[]):
    total = 0
    for n in numbers:
        total = total + n
    average = total / len(numbers)
    return average
    print("Done")  # unreachable

result = calculate_average()
print(result == None)`,

  java: `public class Main {
    public static void main(String[] args) {
        String name = new String("Alice");   // forces a new object
        if (name == "Alice") {
            System.out.println("Hello Alice");
        } else {
            System.out.println("Bug! == failed for strings");
        }
    }
}`,
"c++": `#include <iostream>
using namespace std;

int divide(int a,int b) {
    return a/b;
}

int main() {
    int* arr = new int[5];
    for(int i=0;i<5;i++) {
        arr[i] = i*10;
    }
        cout<<divide(20,0)<<endl;
        cout << arr[5] << endl;
        return 0;
}`,
"c": `#include <stdio.h>
#include<stdlib.h>

int divide(int a ,int b) {
    return a/b;
}

int main(){
int* arr= malloc(5*sizeof(int));
for(int i=0;i<5;i++){
    arr[i]=i*10;
}
printf("%d\n",divide(10,0));
printf("%d\n",arr[5]);
return 0;
}` 
};

const LANGUAGES = ["python", "java", "c++","c"];
const OUTPUT_TABS = ["bugs", "output", "fix", "tests"];

export default function AnalyzerPage() {
  const [code,          setCode]          = useState(SAMPLE_BUGGY_CODE.python);
  const [language,      setLanguage]      = useState("python");
  const [selectedModel, setSelectedModel] = useState("llama3");
  const [modelsList,    setModelsList]    = useState(["llama3", "codellama", "deepseek-coder"]);
  const [ollamaOnline,  setOllamaOnline]  = useState(false);
  const [loading,       setLoading]       = useState({});   // { analyze, reproduce, fix, testgen }
  const [results,       setResults]       = useState({});   // { bugs, output, fix, tests }
  const [activeOut,     setActiveOut]     = useState("bugs");
  const [error,         setError]         = useState(null);

  // ── fetch available models ────────────────────────────────────────────────
  useEffect(() => {
    api.models()
      .then(data => {
        if (data.models?.length) setModelsList(data.models);
        if (data.default) setSelectedModel(data.default);
        setOllamaOnline(!!data.ollama_online);
      })
      .catch(() => {
        setOllamaOnline(false);
      });
  }, []);

  // ── helpers ──────────────────────────────────────────────────────────────
  const setLoad = (key, val) => setLoading(l => ({ ...l, [key]: val }));
  const setRes  = (key, val) => setResults(r => ({ ...r, [key]: val }));

  // ── actions ──────────────────────────────────────────────────────────────
  async function handleAnalyze() {
    setError(null);
    setLoad("analyze", true);
    try {
      const data = await api.analyze(code, language);
      setRes("bugs", data);
      setActiveOut("bugs");
    } catch (e) {
      setError("Could not reach the backend. Is Flask running on port 5000?");
    } finally {
      setLoad("analyze", false);
    }
  }

  async function handleReproduce() {
    setError(null);
    setLoad("reproduce", true);
    try {
      const data = await api.reproduce(code, language);
      setRes("output", data);
      setActiveOut("output");
    } catch (e) {
      setError("Reproduce failed. Is Flask running?");
    } finally {
      setLoad("reproduce", false);
    }
  }

  async function handleFix() {
    setError(null);
    setLoad("fix", true);
    const bugs = results.bugs?.bugs || [];
    try {
      const data = await api.fix(code, language, bugs, selectedModel);
      setRes("fix", data);
      setActiveOut("fix");
    } catch (e) {
      setError("Fix failed. Is Flask running?");
    } finally {
      setLoad("fix", false);
    }
  }

  async function handleTestGen() {
    setError(null);
    setLoad("testgen", true);
    try {
      const data = await api.testgen(code, language, selectedModel);
      setRes("tests", data);
      setActiveOut("tests");
    } catch (e) {
      setError("Test generation failed.");
    } finally {
      setLoad("testgen", false);
    }
  }

  function applyFix() {
    if (results.fix?.fixed_code) setCode(results.fix.fixed_code);
  }

  // ── render ────────────────────────────────────────────────────────────────
  return (
    <div>
      {error && (
        <div style={{
          background: "rgba(248,113,113,0.1)", border: "1px solid rgba(248,113,113,0.3)",
          borderRadius: "8px", padding: "10px 14px", marginBottom: "16px",
          color: "#f87171", fontSize: "13px"
        }}>
          ⚠ {error}
        </div>
      )}

      <div className="two-col">
        {/* LEFT — code input */}
        <div>
          <div className="card">
            <div style={{ display: "flex", alignItems: "center", justifyContent: "space-between", marginBottom: 12, flexWrap: "wrap", gap: 8 }}>
              <span className="card-title" style={{ marginBottom: 0 }}>Code Input</span>
              <div style={{ display: "flex", gap: 8, alignItems: "center", flexWrap: "wrap" }}>
                {/* Model Selector */}
                <div style={{ display: "flex", alignItems: "center", gap: 4 }}>
                  <span title={ollamaOnline ? "Ollama Online" : "Ollama Offline (fallback active)"} style={{ fontSize: 10 }}>
                    {ollamaOnline ? "🟢" : "🟡"}
                  </span>
                  <select
                    className="lang-select"
                    style={{ fontSize: 12, padding: "6px 8px" }}
                    value={selectedModel}
                    onChange={e => setSelectedModel(e.target.value)}
                    title="Select AI Model"
                  >
                    {modelsList.map(m => <option key={m} value={m}>🤖 {m}</option>)}
                  </select>
                </div>

                {/* Language Selector */}
                <select
                  className="lang-select"
                  value={language}
                  onChange={e => {
                    setLanguage(e.target.value);
                    setCode(SAMPLE_BUGGY_CODE[e.target.value] || "");
                  }}
                >
                  {LANGUAGES.map(l => <option key={l} value={l}>{l}</option>)}
                </select>
                <button
                  className="btn btn-secondary"
                  style={{ fontSize: 12, padding: "6px 12px" }}
                  onClick={() => setCode(SAMPLE_BUGGY_CODE[language] || "")}
                >
                  Load sample
                </button>
              </div>
            </div>

            <textarea
              className="code-textarea"
              value={code}
              onChange={e => setCode(e.target.value)}
              spellCheck={false}
              placeholder="Paste your code here..."
            />

            <div style={{ display: "flex", gap: 8, marginTop: 14, flexWrap: "wrap" }}>
              <button
                className="btn btn-primary"
                onClick={handleAnalyze}
                disabled={loading.analyze || !code.trim()}
              >
                {loading.analyze ? <span className="spinner" /> : "🔍"} Analyze
              </button>
              <button
                className="btn btn-secondary"
                onClick={handleReproduce}
                disabled={loading.reproduce || !code.trim()}
              >
                {loading.reproduce ? <span className="spinner" /> : "▶"} Run
              </button>
              <button
                className="btn btn-secondary"
                onClick={handleFix}
                disabled={loading.fix || !code.trim()}
              >
                {loading.fix ? <span className="spinner" /> : "✨"} AI Fix
              </button>
              <button
                className="btn btn-secondary"
                onClick={handleTestGen}
                disabled={loading.testgen || !code.trim()}
              >
                {loading.testgen ? <span className="spinner" /> : "🧪"} Gen Tests
              </button>
            </div>
          </div>
        </div>

        {/* RIGHT — output panels */}
        <div>
          <div className="card" style={{ minHeight: 400 }}>
            {/* Output tab bar */}
            <div style={{ display: "flex", gap: 4, marginBottom: 16, borderBottom: "1px solid var(--border)", paddingBottom: 10 }}>
              {OUTPUT_TABS.map(t => (
                <button
                  key={t}
                  onClick={() => setActiveOut(t)}
                  style={{
                    padding: "4px 12px", borderRadius: 6, border: "none",
                    background: activeOut === t ? "var(--bg3)" : "transparent",
                    color: activeOut === t ? "var(--text)" : "var(--muted)",
                    cursor: "pointer", fontSize: 12, fontWeight: 500, textTransform: "capitalize"
                  }}
                >
                  {t}
                  {t === "bugs" && results.bugs?.bugs?.length > 0 && (
                    <span style={{
                      marginLeft: 6, background: "var(--high)",
                      color: "#fff", borderRadius: "10px",
                      padding: "1px 6px", fontSize: 10
                    }}>
                      {results.bugs.bugs.length}
                    </span>
                  )}
                </button>
              ))}
            </div>

            {/* Bugs tab */}
            {activeOut === "bugs" && (
              results.bugs
                ? <BugsPanel data={results.bugs} />
                : <EmptyState icon="🔍" text="Click Analyze to detect bugs" />
            )}

            {/* Output tab */}
            {activeOut === "output" && (
              results.output
                ? <OutputPanel data={results.output} />
                : <EmptyState icon="▶" text="Click Run to execute code in sandbox" />
            )}

            {/* Fix tab */}
            {activeOut === "fix" && (
              results.fix
                ? <FixPanel data={results.fix} onApply={applyFix} />
                : <EmptyState icon="✨" text="Click AI Fix to get a corrected version" />
            )}

            {/* Tests tab */}
            {activeOut === "tests" && (
              results.tests
                ? <TestsPanel data={results.tests} />
                : <EmptyState icon="🧪" text="Click Gen Tests to auto-generate unit tests" />
            )}
          </div>
        </div>
      </div>
    </div>
  );
}

// ── Sub-components ─────────────────────────────────────────────────────────────

function BugsPanel({ data }) {
  const bugs = data?.bugs || [];
  const summary = data?.summary || data?.error || "Analysis completed.";
  return (
    <div>
      <div className="summary-bar">
        <span>{summary}</span>
      </div>
      {bugs.length === 0
        ? <div style={{ color: "var(--low)", fontSize: 13, padding: "8px 0" }}>✓ No issues found!</div>
        : (
          <div className="bug-list">
            {bugs.map((b, i) => (
              <div key={i} className={`bug-item ${b.severity || "info"}`}>
                <div className="bug-meta">
                  <span className={`badge badge-${b.severity || "info"}`}>{b.severity || "info"}</span>
                  <span className="bug-type">{b.type}</span>
                  {b.line > 0 && <span className="bug-line">Line {b.line}</span>}
                </div>
                <div className="bug-msg">{b.message}</div>
              </div>
            ))}
          </div>
        )
      }
    </div>
  );
}

function OutputPanel({ data }) {
  const hasError = data.exit_code !== 0 || data.timed_out;
  return (
    <div>
      <div style={{ display: "flex", gap: 8, marginBottom: 10, flexWrap: "wrap" }}>
        <span className={`badge ${hasError ? "badge-high" : "badge-low"}`}>
          exit {data.exit_code}
        </span>
        <span className="badge badge-info">{data.execution_time_ms}ms</span>
        {data.timed_out && <span className="badge badge-high">timed out</span>}
      </div>

      {data.stdout && (
        <>
          <div className="card-title">stdout</div>
          <div className="output-block success">{data.stdout || "(empty)"}</div>
        </>
      )}
      {data.stderr && (
        <>
          <div className="card-title" style={{ marginTop: 12 }}>stderr</div>
          <div className="output-block error">{data.stderr}</div>
        </>
      )}
    </div>
  );
}

function FixPanel({ data, onApply }) {
  return (
    <div>
      {data.explanation && (
        <div style={{
          background: "var(--bg3)", borderRadius: 6, padding: "10px 12px",
          fontSize: 13, color: "var(--muted)", marginBottom: 12, lineHeight: 1.6
        }}>
          {data.explanation}
        </div>
      )}
      {data.changes?.length > 0 && (
        <ul style={{ margin: "0 0 12px 16px", color: "var(--muted)", fontSize: 12 }}>
          {data.changes.map((c, i) => <li key={i}>{c}</li>)}
        </ul>
      )}
      {data.fixed_code && (
        <>
          <pre className="output-block" style={{ 
            marginBottom: 10, 
            whiteSpace: "pre-wrap",
            wordBreak: "break-word",
            fontFamily: "'Fira Code','Cascadia Code',monospace",
            fontSize:"12px",
          }}>
            {data.fixed_code}
          </pre>
          <button className="btn btn-primary" onClick={onApply} style={{ fontSize: 12 }}>
            ← Apply fix to editor
          </button>
        </>
      )}
    </div>
  );
}

function TestsPanel({ data }) {
  return (
    <div>
      <div style={{ marginBottom: 8 }}>
        <span className="badge badge-info">{data.framework}</span>
      </div>
      <div className="output-block">{data.tests}</div>
    </div>
  );
}

function EmptyState({ icon, text }) {
  return (
    <div className="empty-state">
      <div className="icon">{icon}</div>
      <p>{text}</p>
    </div>
  );
}
