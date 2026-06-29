const BASE = "http://localhost:5000/api";

async function post(endpoint, body) {
  const res = await fetch(`${BASE}${endpoint}`, {
    method:  "POST",
    headers: { "Content-Type": "application/json" },
    body:    JSON.stringify(body),
  });
  if (!res.ok) throw new Error(`API error ${res.status}`);
  return res.json();
}

async function get(endpoint) {
  const res = await fetch(`${BASE}${endpoint}`);
  if (!res.ok) throw new Error(`API error ${res.status}`);
  return res.json();
}

export const api = {
  analyze:   (code, language)        => post("/analyze",   { code, language }),
  reproduce: (code, language)        => post("/reproduce",  { code, language }),
  fix:       (code, language, bugs)  => post("/fix",        { code, language, bugs }),
  testgen:   (code, language)        => post("/testgen",    { code, language }),
  history:   (page = 1)              => get(`/history?page=${page}&limit=10`),
  deleteReport: async (id) => {
    const res = await fetch(`${BASE}/history/${id}`, { method: "DELETE" });
    if (!res.ok) throw new Error(`API error ${res.status}`);
    return res.json();
  },
};
