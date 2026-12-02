import { useState, useEffect } from "react";
import { api } from "../api/client";

export default function HistoryPage() {
  const [data,    setData]    = useState(null);
  const [page,    setPage]    = useState(1);
  const [loading, setLoading] = useState(true);
  const [error,   setError]   = useState(null);

  async function load(p = 1) {
    setLoading(true);
    setError(null);
    try {
      const result = await api.history(p);
      setData(result);
      setPage(p);
    } catch {
      setError("Could not load history. Is Flask running?");
    } finally {
      setLoading(false);
    }
  }

  useEffect(() => { load(1); }, []);

  async function handleDelete(id) {
    try {
      await api.deleteReport(id);
      load(page);
    } catch {
      alert("Delete failed");
    }
  }

  if (loading) return (
    <div style={{ display: "flex", justifyContent: "center", padding: 60 }}>
      <span className="spinner" style={{ width: 28, height: 28 }} />
    </div>
  );

  if (error) return (
    <div style={{
      background: "rgba(248,113,113,0.1)", border: "1px solid rgba(248,113,113,0.3)",
      borderRadius: 8, padding: "14px 16px", color: "#f87171", fontSize: 13,
      display: "flex", justifyContent: "space-between", alignItems: "center"
    }}>
      <span>⚠ {error}</span>
      <button className="btn btn-secondary" onClick={() => load(page)} style={{ fontSize: 12, padding: "4px 10px" }}>
        Retry
      </button>
    </div>
  );

  if (!data?.reports?.length) return (
    <div className="empty-state">
      <div className="icon">📂</div>
      <p>No bug reports yet. Analyze some code first!</p>
    </div>
  );

  const totalPages = Math.ceil((data.total || 0) / 10);

  const formatDate = (dateStr) => {
    if (!dateStr) return "";
    const isoStr = dateStr.includes(" ") ? dateStr.replace(" ", "T") + "Z" : dateStr;
    const parsed = new Date(isoStr);
    return isNaN(parsed.getTime()) ? dateStr : parsed.toLocaleString();
  };

  return (
    <div>
      <div style={{ display: "flex", justifyContent: "space-between", alignItems: "center", marginBottom: 16 }}>
        <span style={{ color: "var(--muted)", fontSize: 13 }}>{data.total} report(s) total</span>
      </div>

      <div style={{ display: "flex", flexDirection: "column", gap: 12 }}>
        {data.reports.map(report => (
          <div key={report.id} className="card">
            <div style={{ display: "flex", justifyContent: "space-between", alignItems: "flex-start" }}>
              <div style={{ display: "flex", gap: 8, alignItems: "center" }}>
                <span className="badge badge-info">{report.language}</span>
                <span style={{ color: "var(--muted)", fontSize: 12 }}>
                  {formatDate(report.created_at)}
                </span>
                {report.bugs?.length > 0 && (
                  <span className="badge badge-high">{report.bugs.length} bug(s)</span>
                )}
              </div>
              <button
                onClick={() => handleDelete(report.id)}
                style={{
                  background: "none", border: "none", color: "var(--muted)",
                  cursor: "pointer", fontSize: 16, lineHeight: 1
                }}
                title="Delete"
              >
                ✕
              </button>
            </div>

            <div style={{ marginTop: 12 }}>
              <div className="card-title">Code</div>
              <div className="output-block" style={{ maxHeight: 120 }}>
                {report.code}
              </div>
            </div>

            {report.bugs?.length > 0 && (
              <div style={{ marginTop: 10 }}>
                <div className="card-title">Bugs detected</div>
                <div className="bug-list">
                  {report.bugs.slice(0, 3).map((b, i) => (
                    <div key={i} className={`bug-item ${b.severity}`}>
                      <div className="bug-meta">
                        <span className={`badge badge-${b.severity}`}>{b.severity}</span>
                        <span className="bug-type">{b.type}</span>
                      </div>
                      <div className="bug-msg">{b.message}</div>
                    </div>
                  ))}
                  {report.bugs.length > 3 && (
                    <span style={{ fontSize: 12, color: "var(--muted)" }}>
                      +{report.bugs.length - 3} more
                    </span>
                  )}
                </div>
              </div>
            )}
          </div>
        ))}
      </div>

      {/* Pagination */}
      {totalPages > 1 && (
        <div style={{ display: "flex", justifyContent: "center", gap: 8, marginTop: 20 }}>
          <button className="btn btn-secondary" onClick={() => load(page - 1)} disabled={page === 1}>
            ← Prev
          </button>
          <span style={{ padding: "8px 14px", color: "var(--muted)", fontSize: 13 }}>
            {page} / {totalPages}
          </span>
          <button className="btn btn-secondary" onClick={() => load(page + 1)} disabled={page === totalPages}>
            Next →
          </button>
        </div>
      )}
    </div>
  );
}
